---
icon: lucide/key-round
comments: true
---

# Add an application with OpenID Connect

Some applications support OpenID Connect (OIDC): they can delegate their login
to an identity provider. In this setup, the identity provider is Pocket ID (see
[Authentication and authorization](../../04-services/05-authentication/index.md)):
the users log in once, with their passkey, and the application knows who they
are.

This page describes the steps to add to
[Add an application without authentication](../01-add-an-application-without-authentication/index.md),
with [Beszel](https://beszel.dev/) (server monitoring) as an example.

## Create a client in Pocket ID

Each application has its own OIDC client in Pocket ID. In the administration of
Pocket ID (<https://auth.m3w.ch>), create a new OIDC client with:

- The name of the application (e.g. `Beszel`).
- The callback URL of the application, given by its documentation.

Pocket ID then gives the client ID and the client secret of the application.

## Configure the application

The application is configured with:

- The issuer URL of Pocket ID: `https://auth.m3w.ch`. If the application asks
  for each URL (authorization, token, user information, etc.), they are listed
  at <https://auth.m3w.ch/.well-known/openid-configuration>.
- The client ID and the client secret, stored in the secrets of the application
  (`<application>.secrets.env`, encrypted with SOPS) when the application reads
  them from environment variables.

Beszel is configured in its administration panel (`https://beszel.m3w.ch/_/`),
with an OpenID Connect provider. Its other settings are in `beszel.env`, to let
the users of Pocket ID log in and to disable the passwords:

```bash
# Enables automatic user creation for OAuth2 / OIDC.
USER_CREATION=true

# Disables password authentication.
DISABLE_PASSWORD_AUTH=true
```

## Restrict the access

By default, every user of Pocket ID can log in. To restrict an application to
some users, create a group in Pocket ID, add the users to it and allow only this
group on the OIDC client of the application.

The rest of the steps (dashboard, monitoring, backups and deployment) are the
same as in
[Add an application without authentication](../01-add-an-application-without-authentication/index.md).
