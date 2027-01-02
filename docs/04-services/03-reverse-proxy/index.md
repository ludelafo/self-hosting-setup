---
icon: lucide/arrow-left-right
comments: true
---

# Reverse proxy

All the applications are reached through a single entry point: the reverse
proxy. It receives every request on ports `80` and `443` of the NAS, and
forwards it to the right application from its domain name (e.g.
`navidrome.m3w.ch` to Navidrome). The applications are never published on a port
of the NAS themselves.

The reverse proxy is [Traefik](https://traefik.io/). It reads the configuration
of each application from the labels of its container, so adding an application
only changes its own Compose file (see
[Extending the setup](../../05-extending-the-setup/01-add-an-application-without-authentication/index.md)).
It also gets the TLS certificates from [Let's Encrypt](https://letsencrypt.org/)
and renews them automatically, so every application uses HTTPS.

## Get the certificates

Traefik gets a single wildcard certificate for `m3w.ch` and its subdomains. It
proves the ownership of the domain with a DNS challenge: it creates a temporary
record in the DNS zone of `m3w.ch`, at its registrar,
[Infomaniak](https://www.infomaniak.com/). This way, Traefik gets certificates
without being reachable from the Internet.

Create an API token on Infomaniak (see the
[lego documentation](https://go-acme.github.io/lego/dns/infomaniak/)) and store
it in an encrypted secret file (`traefik.infomaniak-access-token.secret`), read
by Traefik with `INFOMANIAK_ACCESS_TOKEN_FILE` (see
[Manage the secrets](../01-configuration-management/index.md#manage-the-secrets)).

Traefik stores the certificates in an `acme.json` file, which must exist and
only be readable by the user of Traefik (UID `2006`, see
[Users of the applications](../../03-software/07-users-and-groups/index.md#users-of-the-applications))
before Traefik starts:

```bash
# Create the file of the certificates
sudo install --directory --owner 2006 --group 2006 /srv/apps/traefik/data
sudo install --mode 0600 --owner 2006 --group 2006 /dev/null /srv/apps/traefik/data/acme.json
```

## Configure Traefik

The configuration files of Traefik are written in its Compose file
(`apps/traefik/compose.yaml`), in the `configs` section. Docker Compose replaces
their `${...}` variables (the domain name, the email address, etc.) with the
values of the deployment configuration file of the server, so the files do not
depend on the domain name. A `$${...}` is kept as `${...}` in the file, for
Traefik or its plugins to replace at runtime (for example, the secrets of the
authentication plugin).

The static configuration (`traefik_static`) defines where the requests come in
and where the rest of the configuration is read:

```yaml
providers:
  # The applications, from the labels of their container, read through the
  # Docker socket proxy (see below)
  docker:
    endpoint: tcp://traefik-socket-proxy:2375
    exposedByDefault: false
    # No default network: each application sets the network to reach it with
    # the `traefik.docker.network` label
  # The rest of the configuration
  file:
    filename: /etc/traefik/traefik_dynamic.yaml
    watch: true

entryPoints:
  # HTTP: redirected to HTTPS
  web:
    address: ":80"
    http:
      redirections:
        entryPoint:
          to: websecure
          scheme: https
          permanent: true

  # HTTPS, with the wildcard certificate
  websecure:
    address: ":443"
    http:
      middlewares:
        - http-strict-transport-security-header@file
      tls:
        certResolver: letsencrypt
        domains:
          - main: "${TRAEFIK_DOMAIN}"
            sans:
              - "*.${TRAEFIK_DOMAIN}"

certificatesResolvers:
  letsencrypt:
    acme:
      email: ${TRAEFIK_ACME_EMAIL}
      storage: /var/lib/traefik/acme.json
      dnsChallenge:
        provider: infomaniak
        propagation:
          delayBeforeChecks: 30s
```

With `exposedByDefault: false`, only the containers with the
`traefik.enable=true` label are routed.

The dynamic configuration (`traefik_dynamic`) contains what is shared by all the
applications:

- The `http-strict-transport-security-header` middleware, which tells the
  browsers to always use HTTPS.
- The TLS options: TLS 1.2 or later, with modern ciphers only.
- The authentication middlewares (see
  [Authentication and authorization](../05-authentication/index.md)).
- The routes to the applications that are not containers on the network of
  Traefik, like AdGuard Home (see [DNS and DHCP](../02-dns-and-dhcp/index.md)).

!!! note

    The configuration files are written in the container when it is created.
    Docker Compose alone does not recreate the container when only their content
    changes: Doco-CD detects these changes and recreates the container, which
    restarts Traefik for a few seconds. The certificates are kept in
    `acme.json`.

## Access Docker through a socket proxy

Traefik reads the labels of the containers from the Docker API. The Docker
socket gives full control over the NAS, even when it is mounted read-only (`:ro`
only protects the file, not the API behind it), and Traefik receives the
requests of every client of the network and the VPN.

Traefik therefore does not mount the Docker socket: it reaches the Docker API
through [socket-proxy](https://github.com/wollomatic/socket-proxy), a small
proxy in the same Compose file that only allows the calls Traefik needs (list
and inspect the containers, follow the events). Everything else (create a
container, run a command in a container, read its files, etc.) is refused.

The proxy:

- Is only on a private network shared with Traefik
  (`traefik_socket_proxy_network`, `internal: true`), and only accepts
  connections from the `traefik` service (`-allowfrom=traefik`).
- Runs as an unprivileged user, member of the `docker` group of the NAS (GID
  `973`, `TRAEFIK_DOCKER_GID`) to read the socket, with a read-only file system
  and no capabilities.

Dynacat and the Beszel agent use the same proxy, each with its own instance and
allowlist (see [Monitoring](../06-monitoring/index.md)). Doco-CD keeps the
Docker socket: it creates and deletes containers, so a proxy would not limit it.

!!! tip

    A refused call is logged by the proxy (`docker logs traefik-socket-proxy`)
    with its method and path. Add it to the `-allow...` rules if Traefik needs
    it.

## Separate the applications

Each application has its own network, shared with Traefik only
(`traefik_<application>_network`): the applications cannot reach each other,
only Traefik can reach them. This matters because some applications rely on the
authentication of Traefik and have none of their own (qBittorrent, QobuzDLX,
Syncthing, see
[Add an application without OpenID Connect](../../05-extending-the-setup/03-add-an-application-without-openid-connect/index.md)):
on a network shared by all the applications, any of them could reach them
without logging in.

The networks are created by Traefik, which joins all of them. Each application
joins its network as `external`, and tells Traefik which network to use to reach
it with the `traefik.docker.network` label (see
[Add an application](../../05-extending-the-setup/01-add-an-application-without-authentication/index.md#create-the-application)).

The network of an application that does not need the outside (PlantUML,
LanguageTool, FrankenPHP, the web interface of WireGuard Easy) is
`internal: true`: the application can answer Traefik, but cannot reach the
internet. The others keep the access to the outside (to download artwork, check
for updates, send notifications, reach Pocket ID by its domain name, etc.).

Traefik itself reaches the outside (Let's Encrypt, its plugins, Pocket ID)
through its own network, `traefik_network`, which is its default gateway.

## Deploy Traefik

The Compose file of Traefik creates the networks of the applications, which they
join to be reached. Traefik must therefore be deployed before the other
applications.

```yaml
networks:
  # The access of Traefik to the outside
  traefik_network:
    name: traefik_network
  traefik_socket_proxy_network:
    internal: true
  # One network per application (the others are declared the same way)
  traefik_navidrome_network:
    name: traefik_navidrome_network
  traefik_plantuml_network:
    name: traefik_plantuml_network
    internal: true

services:
  traefik-socket-proxy:
    container_name: ${TRAEFIK_SOCKET_PROXY_CONTAINER_NAME}
    image: wollomatic/socket-proxy:1.14.0
    restart: unless-stopped
    user: 65534:${TRAEFIK_DOCKER_GID}
    read_only: true
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
    command:
      - -listenip=0.0.0.0
      - -allowfrom=traefik
      - -allowHEAD=/_ping
      - '-allowGET=(/v1\.[0-9]+)?/(_ping|version|events|containers/json|containers/[a-zA-Z0-9_.-]+/json)'
    networks:
      - traefik_socket_proxy_network
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro

  traefik:
    container_name: ${TRAEFIK_CONTAINER_NAME}
    image: traefik:v3.8
    command:
      - --configFile=/etc/traefik/traefik_static.yaml
    restart: unless-stopped
    # Its own user, without root (see Harden the containers)
    user: ${TRAEFIK_UID}:${TRAEFIK_GID}
    # Listen on ports 80 and 443 without root (only inside the container)
    sysctls:
      - net.ipv4.ip_unprivileged_port_start=0
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
    env_file:
      - traefik.secrets.env
    secrets:
      - infomaniak_access_token
    environment:
      - INFOMANIAK_ACCESS_TOKEN_FILE=/run/secrets/infomaniak_access_token
    # AdGuard Home first, then a public resolver as fallback: at boot, AdGuard
    # Home may not be started yet and Traefik must resolve `plugins.traefik.io`
    # to download its plugins (it does not retry afterwards)
    dns:
      - 192.168.1.2
      - 9.9.9.9
    depends_on:
      - traefik-socket-proxy
    networks:
      # Default gateway (access to the outside)
      traefik_network:
        gw_priority: 1
      traefik_socket_proxy_network:
      traefik_navidrome_network:
      traefik_plantuml_network:
      # ... one per application
    ports:
      - 80:80
      - 443:443
    volumes:
      - ${TRAEFIK_DATA_PATH}:/var/lib/traefik
    configs:
      - source: traefik_static
        target: /etc/traefik/traefik_static.yaml
      - source: traefik_dynamic
        target: /etc/traefik/traefik_dynamic.yaml

configs:
  traefik_static:
    content: |
      # The static configuration above
  traefik_dynamic:
    content: |
      # The dynamic configuration
```

```yaml
---
# Traefik
name: traefik
working_dir: apps/traefik
environment:
  TRAEFIK_FQDN: traefik.m3w.ch
  TRAEFIK_CONTAINER_NAME: traefik
  TRAEFIK_UID: "2006"
  TRAEFIK_GID: "2006"
  TRAEFIK_SOCKET_PROXY_CONTAINER_NAME: traefik-socket-proxy
  TRAEFIK_DOCKER_GID: "973"
  TRAEFIK_DATA_PATH: /srv/apps/traefik/data
  TRAEFIK_DOMAIN: m3w.ch
  TRAEFIK_ACME_EMAIL: notifications@m3w.ch
  TRAEFIK_OIDC_PROVIDER_FQDN: auth.m3w.ch
  TRAEFIK_ADGUARD_HOME_FQDN: adguard.m3w.ch
  TRAEFIK_ADGUARD_HOME_URL: http://192.168.1.2:8053
```

The dashboard of Traefik is available at <https://traefik.m3w.ch>, behind the
login of Pocket ID.

Ports `80` and `443` are not forwarded by the router: the applications are only
reachable from the local network, or from outside with the VPN (see
[Remote access](../04-remote-access/index.md)).

To check, <https://traefik.m3w.ch> displays the routers of all the applications,
and the browser shows a valid certificate for `*.m3w.ch`.

??? info "Resources"

    - [Traefik](https://traefik.io/)
    - <https://doc.traefik.io/traefik/https/acme/#providers>
    - <https://go-acme.github.io/lego/dns/infomaniak/>
