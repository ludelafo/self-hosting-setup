# resticprofile

> Configuration profiles manager and scheduler for restic backup.
>
> <https://resticprofile.dev>

The application is deployed once per user:

- `ludelafo` and `heaspery`: the private directory of the user.
- `debian`: the data of the applications (`/srv/apps`), with their SQLite
  databases.

## Table of contents

- [Table of contents](#table-of-contents)
- [Pre-configuration](#pre-configuration)
  - [Set the environment variables](#set-the-environment-variables)
  - [Create the secrets](#create-the-secrets)
  - [Create the directories](#create-the-directories)
- [Check the configuration](#check-the-configuration)
- [Manual backups](#manual-backups)
- [Restore an application](#restore-an-application)
- [Additional resources](#additional-resources)

## Pre-configuration

### Set the environment variables

Refer to [Doco-CD](../doco-cd/README.md) documentation to set the environment
variables.

### Create the secrets

Refer to the
[SOPS and age cheat sheet](../../docs/06-miscellaneous/05-sops-and-age-cheat-sheet/index.md)
to use SOPS. From the root of the repository, for a new user (e.g. `debian`):

1. Generate a password for the restic repository and a token for Gatus (see the
   [Passwords cheat sheet](../../docs/06-miscellaneous/06-passwords-cheat-sheet/index.md)):

   ```bash
   # Password. Keep a copy of it outside of the server: the backups cannot be
   # restored without it.
   pwgen --secure 32 1

   # Token
   pwgen --secure 64 1
   ```

2. Save the password, alone in its file:

   ```bash
   sops edit apps/resticprofile/resticprofile.debian.restic-password.secret
   ```

3. Save the token for resticprofile, as `GATUS_RESTICPROFILE_TOKEN=<token>`:

   ```bash
   sops edit apps/resticprofile/resticprofile.debian.secrets.env
   ```

4. Add the same token for Gatus, as `GATUS_RESTICPROFILE_DEBIAN_TOKEN=<token>`:

   ```bash
   sops edit apps/gatus/gatus.secrets.env
   ```

### Create the directories

```bash
sudo mkdir -p /srv/backups/debian /srv/apps/resticprofile-debian/cache
sudo chmod 700 /srv/backups/debian /srv/apps/resticprofile-debian
```

## Check the configuration

Replace `<user>` with the user of the instance (e.g. `ludelafo`):

```bash
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml show
```

## Manual backups

```bash
# Run a backup
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml backup

# Only print the restic commands that would be run
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml --dry-run backup

# Scan the files and show what would be backed up, without writing anything
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml backup --dry-run
```

## Restore an application

Refer to the
[documentation](../../docs/04-services/07-backups/index.md#restore-an-application).

## Additional resources

- [resticprofile](https://resticprofile.dev)
