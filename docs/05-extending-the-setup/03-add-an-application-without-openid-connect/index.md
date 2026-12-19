---
icon: lucide/shield
comments: true
---

# Add an application without OpenID Connect

Some applications do not support OpenID Connect: they have their own login, or
no login at all. To still protect them with Pocket ID (see
[Authentication and authorization](../../04-services/05-authentication/index.md)),
the reverse proxy asks for the login before the requests reach the application.

This page describes the steps to add to
[Add an application without authentication](../01-add-an-application-without-authentication/index.md),
with [qBittorrent](https://www.qbittorrent.org/) (BitTorrent client) as an
example.

## Protect it with the reverse proxy

Traefik logs the users in with Pocket ID through middlewares, defined in the
dynamic configuration of Traefik (`traefik_dynamic` in
[`apps/traefik/compose.yaml`](https://github.com/ludelafo/self-hosting-setup/blob/main/apps/traefik/compose.yaml)):

| Middleware              | Who can access the application    |
| ----------------------- | --------------------------------- |
| `oidc-auth@file`        | Any user logged in with Pocket ID |
| `oidc-auth-<user>@file` | Only the given user               |

The middleware is added to the router of the application, with a label:

```yaml
labels:
  ## Traefik
  - traefik.enable=true
  # Router
  - traefik.http.routers.${QBITTORRENT_CONTAINER_NAME}.entryPoints=websecure
  - traefik.http.routers.${QBITTORRENT_CONTAINER_NAME}.rule=Host(`${QBITTORRENT_FQDN}`)
  # Service
  - traefik.http.services.${QBITTORRENT_CONTAINER_NAME}.loadbalancer.server.port=8080
  ## Pocket ID
  - traefik.http.routers.${QBITTORRENT_CONTAINER_NAME}.middlewares=oidc-auth@file
```

An application used by only one user, like Syncthing (one instance per user),
uses the middleware of this user. The user is a variable of the Compose file,
set in the deployment configuration file:

```yaml
## Pocket ID
- traefik.http.routers.${SYNCTHING_CONTAINER_NAME}.middlewares=oidc-auth-${OIDC_USER}@file
```

## Disable the login of the application

As the reverse proxy already checks who the user is, the login of the
application only asks for a second password. When the application allows it,
disable it.

For qBittorrent, in "Tools" > "Options" > "Web UI":

- "Bypass authentication for clients in whitelisted IP subnets" is set to
  `0.0.0.0/0`.
- "Enable Cross-Site Request Forgery (CSRF) protection" is disabled.

!!! warning

    The application must only be reachable through the reverse proxy: it is not published on a port of the server, only exposed to its own network, shared with Traefik only (see [Separate the applications](../../04-services/03-reverse-proxy/index.md#separate-the-applications)). Otherwise, anyone (or any other application) could reach it without logging in.

## Add a new user

To protect an application for a new user, add a middleware for this user in the
dynamic configuration of Traefik (`traefik_dynamic` in
`apps/traefik/compose.yaml`), with the `oidc-auth` anchor:

```yaml
oidc-auth-<user>:
  plugin:
    traefik-oidc-auth:
      <<: *oidc-auth
      Authorization:
        AssertClaims:
          - Name: preferred_username
            AnyOf: ["<user>"]
```

The rest of the steps (dashboard, monitoring, backups and deployment) are the
same as in
[Add an application without authentication](../01-add-an-application-without-authentication/index.md).
