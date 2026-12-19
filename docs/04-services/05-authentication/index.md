---
icon: lucide/key-round
comments: true
---

# Authentication and authorization

Authentication checks who the user is; authorization decides what the user can
access. Instead of one account per application, the users have a single account
for all the applications, managed by an identity provider: they log in once, and
the identity provider tells the applications who they are, with
[OpenID Connect](https://openid.net/developers/how-connect-works/) (OIDC).

The identity provider is [Pocket ID](https://pocket-id.org/), a simple one that
only uses passkeys: there are no passwords to remember, reuse or steal. It is
available at <https://auth.m3w.ch>.

## Deploy Pocket ID

Pocket ID is behind the reverse proxy (`TRUST_PROXY=true`), and its data is
encrypted with a key stored in an encrypted secret file
(`pocket-id.encryption-key.secret`), which Pocket ID reads with
`ENCRYPTION_KEY_FILE`:

```bash
# Create the encryption key of Pocket ID, encrypted with SOPS
openssl rand -base64 32 | tr -d '\n' \
  | sops encrypt --filename-override apps/pocket-id/pocket-id.encryption-key.secret /dev/stdin \
  > apps/pocket-id/pocket-id.encryption-key.secret
```

```yaml
networks:
  traefik_pocket-id_network:
    external: true

secrets:
  encryption_key:
    file: pocket-id.encryption-key.secret

services:
  pocket-id:
    container_name: ${POCKET_ID_CONTAINER_NAME}
    image: ghcr.io/pocket-id/pocket-id:v3.2
    restart: unless-stopped
    # Its own user, without root (see Harden the containers)
    user: ${POCKET_ID_UID}:${POCKET_ID_GID}
    read_only: true
    tmpfs:
      - /tmp
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
    secrets:
      - encryption_key
    environment:
      - APP_URL=https://${POCKET_ID_FQDN}
      - TRUST_PROXY=true
      - ENCRYPTION_KEY_FILE=/run/secrets/encryption_key
    networks:
      - traefik_pocket-id_network
    expose:
      - 1411
    volumes:
      - ${POCKET_ID_DATA_PATH}:/app/data
      - ${POCKET_ID_CACHE_PATH}:/app/cache
```

```yaml
---
# Pocket ID
name: pocket-id
working_dir: apps/pocket-id
environment:
  POCKET_ID_FQDN: auth.m3w.ch
  POCKET_ID_CONTAINER_NAME: pocket-id
  POCKET_ID_UID: "2007"
  POCKET_ID_GID: "2007"
  POCKET_ID_DATA_PATH: /srv/apps/pocket-id/data
  POCKET_ID_CACHE_PATH: /srv/apps/pocket-id/cache
```

Pocket ID runs as its own user (UID `2007`, see
[Users of the applications](../../03-software/07-users-and-groups/index.md#users-of-the-applications))
and does not change the owner of its directories: they must belong to its user
before Pocket ID starts. Otherwise, Docker creates a missing directory as
`root`, and Pocket ID stops because it cannot write to it. The cache directory
holds the downloaded files (location database, default profile pictures); it
does not need a backup:

```bash
# Create the data and cache directories of Pocket ID
sudo install --directory --owner 2007 --group 2007 /srv/apps/pocket-id/data /srv/apps/pocket-id/cache
```

!!! note "Upgrade from Pocket ID v2"

    Pocket ID v3 upgrades the database of v2 on its first start, with a tool downloaded from GitHub (it needs Internet access). The tool runs from `/tmp`, or from the cache directory if `/tmp` does not allow running programs: this is the case here, as the `tmpfs` mounts of Docker are `noexec`. The cache directory must then be on a filesystem that allows running programs (`/srv/apps` is on the system disk).

    Before the upgrade, back up the data directory (going back to v2 is only possible by restoring it), and give the existing data directory to the user of Pocket ID:

    ```bash
    # Back up the data directory of Pocket ID (after stopping it)
    sudo cp --archive /srv/apps/pocket-id/data /srv/apps/pocket-id/data-v2-backup

    # Give the data directory to the user of Pocket ID
    sudo chown --recursive 2007:2007 /srv/apps/pocket-id/data
    ```

    The log of the first start shows `Upgrading to Pocket ID v3`, then `Upgraded to Pocket ID v3`. Until then, Pocket ID answers `503`.

## Create the users

On the first start, open <https://auth.m3w.ch/setup> to create the first account
and its passkey. Then, create the account of each user, with the same username
as on the server (`ludelafo`, `heaspery`): the reverse proxy uses these
usernames to decide who can access what.

## Protect the applications

The applications are protected in two ways, depending on whether they support
OpenID Connect:

- **With OpenID Connect**: the application has its own client in Pocket ID and
  logs the users in itself, like Beszel (see
  [Add an application with OpenID Connect](../../05-extending-the-setup/02-add-an-application-with-openid-connect/index.md)).
- **Without OpenID Connect**: the reverse proxy logs the users in before the
  requests reach the application, like qBittorrent or Syncthing (see
  [Add an application without OpenID Connect](../../05-extending-the-setup/03-add-an-application-without-openid-connect/index.md)).

For the second way, Traefik uses the
[traefik-oidc-auth](https://traefik-oidc-auth.sevensolutions.cc/) plugin, with
its own client in Pocket ID. Its client ID and secret are stored in the
encrypted secrets of Traefik (`traefik.secrets.env`). The middlewares are
defined in the dynamic configuration of Traefik (`traefik_dynamic` in
`apps/traefik/compose.yaml`):

```yaml
http:
  middlewares:
    # Any user authenticated with Pocket ID. Its settings are reused by the
    # per-user middlewares below with the `oidc-auth` YAML anchor.
    oidc-auth:
      plugin:
        traefik-oidc-auth:
          &oidc-auth # Replaced by the plugin, from the secrets of Traefik
          Secret: "$${OIDC_SECRET}"
          Provider:
            # Replaced by Docker Compose, from the deployment configuration
            Url: "https://${TRAEFIK_OIDC_PROVIDER_FQDN}"
            ClientId: "$${OIDC_CLIENT_ID}"
            ClientSecret: "$${OIDC_CLIENT_SECRET}"
            UsePkce: true
          Scopes: ["openid", "profile", "email"]

    # Only the `ludelafo` user
    oidc-auth-ludelafo:
      plugin:
        traefik-oidc-auth:
          <<: *oidc-auth
          Authorization:
            AssertClaims:
              - Name: preferred_username
                AnyOf: ["ludelafo"]
```

The secrets are written `$${...}`, so Docker Compose leaves them as `${...}` in
the file and the plugin replaces them with the secrets of Traefik at runtime.
Written `${...}`, Docker Compose would replace them with empty values, and the
authentication of all the applications would fail.

To check, <https://traefik.m3w.ch> redirects to the login of Pocket ID, then
displays the dashboard of Traefik once logged in.

??? info "Resources"

    - [Pocket ID](https://pocket-id.org/)
    - [traefik-oidc-auth](https://traefik-oidc-auth.sevensolutions.cc/)
