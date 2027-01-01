# Databasus

> Databasus is a free, open source and self-hosted tool to backup databases
> (PostgreSQL, MySQL, MariaDB, MongoDB and SQLite), with different storages and
> notifications.
>
> <https://databasus.com>

## Table of contents

- [Table of contents](#table-of-contents)
- [Pre-configuration](#pre-configuration)
  - [Set the environment variables](#set-the-environment-variables)
  - [Create the directories](#create-the-directories)
- [Post-configuration](#post-configuration)
- [Additional resources](#additional-resources)

## Pre-configuration

### Set the environment variables

Refer to [Doco-CD](../doco-cd/README.md) documentation to set the environment
variables.

### Create the directories

The directories must belong to the user of Databasus:

```bash
sudo mkdir -p /srv/apps/databasus/data /srv/backups/databasus
sudo chown 2010:2010 /srv/apps/databasus/data /srv/backups/databasus
```

## Post-configuration

On first start, create the administrator account. Then, for each database:

- Connect through an SSH tunnel rather than opening the port of the database to
  the internet.
- Use a dedicated user of the database, with read-only permissions.
- Enable the notifications, then restore a backup to check that it works.

The backups are encrypted with the key stored in
`/srv/apps/databasus/data/secret.key`. **Without this key, the backups cannot be
restored**: keep a copy of it outside of the server.

## Additional resources

- [Databasus](https://databasus.com)
- [Databasus - Advanced config](https://databasus.com/advanced-config/)
- [Databasus - Security](https://databasus.com/security/)
