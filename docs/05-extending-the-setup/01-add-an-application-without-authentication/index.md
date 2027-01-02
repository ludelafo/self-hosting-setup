---
icon: lucide/circle-plus
comments: true
---

# Add an application without authentication

Every application of the setup follows the same pattern. This page describes how
to add an application that anyone on the network can use without logging in,
from its Compose file to its deployment, with [PlantUML](https://plantuml.com/)
(diagrams from plain text descriptions) as an example.

The applications that need a login follow the same steps, plus the ones of
[Add an application with OpenID Connect](../02-add-an-application-with-openid-connect/index.md)
or
[Add an application without OpenID Connect](../03-add-an-application-without-openid-connect/index.md).

## Create the application

Each application has its own directory in
[`apps`](https://github.com/ludelafo/self-hosting-setup/tree/main/apps):

```text
apps/plantuml/
├── README.md       # How to configure the application
└── compose.yaml    # The Compose file
```

When the application needs a configuration or secrets, they are stored next to
the Compose file, in `<application>.env` and `<application>.secrets.env` files.
The secrets file is encrypted (see the
[SOPS and age cheat sheet](../../06-miscellaneous/05-sops-and-age-cheat-sheet/index.md)):

```bash
# Create or edit the secrets file
sops edit apps/<application>/<application>.secrets.env
```

The Compose file follows a few rules, so the same file can be deployed on any
server by [Doco-CD](../../04-services/01-configuration-management/index.md):

- All the values that depend on the server (container name, domain name, paths,
  etc.) are variables, without default values. They are set in the deployment
  configuration file of the server (see [Deploy it](#deploy-it)).
- The data is stored in absolute paths on the server, never next to the Compose
  file (e.g. `${<APPLICATION>_DATA_PATH}:/data`).
- The application is not published on a port of the server: it is only exposed
  to its own network, shared with the reverse proxy only
  (`traefik_<application>_network`, see
  [Create its network](#create-its-network)).
- The container only has the permissions the application needs: read-only file
  system, no Linux capabilities, no privilege escalation, limited memory and
  processes, and a user of its own when the application can run without `root`
  (see
  [Harden the containers](../../03-software/06-containerization/index.md#harden-the-containers)).

```yaml
networks:
  traefik_plantuml_network:
    external: true

services:
  plantuml:
    container_name: ${PLANTUML_CONTAINER_NAME}
    image: plantuml/plantuml-server:v1.2026.10
    restart: unless-stopped
    # PlantUML already runs as its own user (`jetty`) in its image
    read_only: true
    tmpfs:
      - /tmp
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
    mem_limit: 1g
    pids_limit: 256
    networks:
      - traefik_plantuml_network
    expose:
      - 8080
    labels:
      # The labels of the following sections
```

## Create its network

Each application has its own network, shared with the reverse proxy only, so the
applications cannot reach each other (see
[Separate the applications](../../04-services/03-reverse-proxy/index.md#separate-the-applications)).
The network is created by Traefik: add it to
[`apps/traefik/compose.yaml`](https://github.com/ludelafo/self-hosting-setup/blob/main/apps/traefik/compose.yaml),
in the `networks` section and in the networks of the `traefik` service:

```yaml
networks:
  traefik_plantuml_network:
    name: traefik_plantuml_network
    # PlantUML does not need the internet: remove this line otherwise
    internal: true

services:
  traefik:
    networks:
      traefik_plantuml_network:
```

The network must exist before the application is deployed. Doco-CD deploys the
stacks in parallel, so merge the change of Traefik first, then the application.

## Make it reachable

The [reverse proxy](../../04-services/03-reverse-proxy/index.md) (Traefik)
routes the requests to the application from its domain name, with HTTPS. It is
configured with the labels of the container:

```yaml
labels:
  ## Traefik
  - traefik.enable=true
  # The network to reach the application
  - traefik.docker.network=traefik_plantuml_network
  # Router
  - traefik.http.routers.${PLANTUML_CONTAINER_NAME}.entryPoints=websecure
  - traefik.http.routers.${PLANTUML_CONTAINER_NAME}.rule=Host(`${PLANTUML_FQDN}`)
  # Service
  - traefik.http.services.${PLANTUML_CONTAINER_NAME}.loadbalancer.server.port=8080
```

There is nothing to do on the
[DNS server](../../04-services/02-dns-and-dhcp/index.md): `m3w.ch` and all its
subdomains already resolve to the server.

## Add it to the dashboard

The dashboard of the setup (Dynacat, at <https://m3w.ch>) lists the applications
from the labels of their container:

```yaml
## Dynacat
- dynacat.name=PlantUML
# https://github.com/Panonim/dynacat/blob/main/docs/docs/configuration.md#icons
- dynacat.icon=di:plantuml
- dynacat.url=https://${PLANTUML_FQDN}
- dynacat.description=Diagrams from plain text descriptions.
- dynacat.category=tools
```

## Monitor it

[Gatus](../../04-services/06-monitoring/index.md) checks that the application is
up and sends an alert when it is not. Add an endpoint to
[`apps/gatus/config/internal.yaml`](https://github.com/ludelafo/self-hosting-setup/blob/main/apps/gatus/config/internal.yaml):

```yaml
- name: PlantUML
  url: https://plantuml.m3w.ch
  <<: *internal-defaults
  conditions:
    - "[STATUS] == 200"
```

The resources used by the application (CPU, memory, disks) are already followed
by Beszel, which monitors the whole server.

## Back it up

PlantUML stores no data, so there is nothing to back up. For the other
applications, the [backups](../../04-services/07-backups/index.md) are made by
resticprofile, for each user, from their private directory
(`/srv/storage/private/<user>`).

!!! note

    The data of the applications, in `/srv/apps/<application>`, is backed up twice a day. If the application uses a SQLite database, add it to the list of the databases to back up (see [Back up the applications](../../04-services/07-backups/index.md#back-up-the-applications)). Other databases (PostgreSQL, MySQL, etc.) need a backup of their own.

## Deploy it

Finally, add the application to the deployment configuration file of the server,
`apps/doco-cd/.doco-cd.nas.yaml` (see
[Deployment configuration files](../../04-services/01-configuration-management/index.md#deployment-configuration-files)),
with the values of the variables of its Compose file:

```yaml
---
# PlantUML
name: plantuml
working_dir: apps/plantuml
environment:
  PLANTUML_FQDN: plantuml.m3w.ch
  PLANTUML_CONTAINER_NAME: plantuml
```

Then, commit and push: Doco-CD deploys the application at the next poll. To try
it before merging, deploy the branch (see
[Test a branch](../../04-services/01-configuration-management/index.md#test-a-branch)).
