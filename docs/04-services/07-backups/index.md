---
icon: lucide/database-backup
comments: true
---

# Backups

The data stored on the NAS must survive a disk failure, a mistake or a
ransomware. It is backed up with [restic](https://restic.net/), which makes
encrypted and deduplicated snapshots, and
[resticprofile](https://resticprofile.dev), which runs restic on a schedule from
a configuration file.

Each user has their own resticprofile instance, with their own password, so the
backups of each user stay separate. Twice a day, at 08:00 and 20:00, it backs up
the private directory of the user, on the storage disk, to the backups disk:

| User       | Backed up                       | Backup repository       |
| ---------- | ------------------------------- | ----------------------- |
| `heaspery` | `/srv/storage/private/heaspery` | `/srv/backups/heaspery` |
| `ludelafo` | `/srv/storage/private/ludelafo` | `/srv/backups/ludelafo` |

At the same times, the instance of `debian`, the administrator of the server,
backs up the data of the applications, in `/srv/apps`, to `/srv/backups/debian`
(see [Back up the applications](#back-up-the-applications)).

!!! note

    The copy of the backups on the offsite server, outside of the home, is not set up yet.

The databases of the applications hosted outside of the home are backed up with
[Databasus](https://databasus.com), at <https://databasus.m3w.ch>, in
`/srv/backups/databasus`. Its settings are made in its web interface, not in the
repository. Its backups are encrypted with the key stored in
`/srv/apps/databasus/data/secret.key`: keep a copy of it outside of the NAS, as
the backups cannot be restored without it.

## Configure the backups

The configuration of each user is stored in the repository, in
`apps/resticprofile/config/<user>/profiles.yaml`. The password of the repository
is stored in the encrypted secrets of the user
(`resticprofile.<user>.restic-password.secret`, read by restic with
`RESTIC_PASSWORD_FILE`).

```yaml
default:
  repository: local:/data/backups
  initialize: true

  # Keep 24 hourly, 7 daily, 4 weekly, 12 monthly and 1 yearly snapshots
  retention:
    after-backup: true
    keep-hourly: 24
    keep-daily: 7
    keep-weekly: 4
    keep-monthly: 12
    keep-yearly: 1
    prune: true

  backup:
    source:
      - /data/storage
    exclude-caches: true
    one-file-system: true
    schedule: "08,20:00:00"
    schedule-permission: system
    check-before: true
    exclude:
      - "*~"
      - ".DS_Store"
      - "Thumbs.db"
      - "[Dd]esktop.ini"

    # Report the result to Gatus
    send-after:
      - url: "https://gatus.m3w.ch/api/v1/endpoints/internal_resticprofile-(ludelafo)/external?success=true"
        <<: *gatus-authentication
    send-after-fail:
      - url: "https://gatus.m3w.ch/api/v1/endpoints/internal_resticprofile-(ludelafo)/external?success=false&error=${ERROR}"
        <<: *gatus-authentication
```

After each backup, resticprofile reports the result to Gatus, with the token
stored in its secrets (`GATUS_RESTICPROFILE_TOKEN`). Gatus sends an alert when a
backup fails, or when no backup is reported for 24 hours (see
[Monitoring](../06-monitoring/index.md)).

## Deploy resticprofile

The same Compose file is deployed once per user. The private directory of the
user is mounted read-only, and the schedule is run by `crond` in the container.
It runs as `root`, with only the capabilities it needs: read all the files of
the user, whatever their permissions (`DAC_READ_SEARCH`), and start the backups
from `crond` (`SETGID`, `SETUID`). The cache of restic is kept
on disk (`RESTICPROFILE_CACHE_PATH`), for the repositories that are not local
(e.g. a future remote copy), which would be downloaded again at every run
otherwise.

The image is built by Doco-CD from the `Dockerfile` of the application, which
adds `sqlite3` and the scripts to back up the databases to the image of
resticprofile. The name of the host is fixed, as
restic keeps the backups of each host separately: otherwise, each new container
would be a new host, and its old backups would never be removed.

```yaml
services:
  resticprofile:
    container_name: ${RESTICPROFILE_CONTAINER_NAME}
    hostname: ${RESTICPROFILE_CONTAINER_NAME}
    build: .
    pull_policy: build
    entrypoint: "/bin/ash"
    command:
      - "-c"
      - "touch /etc/crontabs/root && resticprofile schedule --all && crond -f"
    restart: unless-stopped
    read_only: true
    tmpfs:
      - /tmp
      - /etc/crontabs
      - /data/databases:size=1g,mode=0700
    cap_drop:
      - ALL
    cap_add:
      - DAC_READ_SEARCH
      - SETGID
      - SETUID
    security_opt:
      - no-new-privileges:true
    mem_limit: 2g
    pids_limit: 256
    env_file:
      - resticprofile.${RESTICPROFILE_USER}.secrets.env
    secrets:
      - restic_password
    environment:
      - RESTIC_PASSWORD_FILE=/run/secrets/restic_password
      - RESTIC_CACHE_DIR=/data/cache
    volumes:
      - ./config/${RESTICPROFILE_USER}:/etc/resticprofile:ro
      - ${RESTICPROFILE_STORAGE_PATH}:/data/storage:ro
      - ${RESTICPROFILE_BACKUPS_PATH}:/data/backups
      - ${RESTICPROFILE_CACHE_PATH}:/data/cache
```

```yaml
---
# resticprofile (ludelafo)
name: resticprofile-ludelafo
working_dir: apps/resticprofile
environment:
  RESTICPROFILE_USER: ludelafo
  RESTICPROFILE_CONTAINER_NAME: resticprofile-ludelafo
  RESTICPROFILE_STORAGE_PATH: /srv/storage/private/ludelafo
  RESTICPROFILE_BACKUPS_PATH: /srv/backups/ludelafo
  RESTICPROFILE_CACHE_PATH: /srv/apps/resticprofile-ludelafo/cache
```

## Run and check the backups

Replace `<user>` with the user of the instance (e.g. `ludelafo`):

```bash
# Display the configuration
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml show

# Run a backup now
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml backup

# Only print the restic commands that would be run
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml --dry-run backup

# Scan the files and show what would be backed up, without writing anything
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml backup --dry-run

# List the snapshots
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml snapshots
```

A backup is only useful if it can be restored. The files to back up are mounted
read-only in the container: restic sends the restored files to the server as an
archive, extracted there with their owner and permissions:

```bash
# Restore the latest snapshot in the given directory
mkdir restore
docker exec resticprofile-<user> restic -r /data/backups dump latest /data/storage \
  | sudo tar --extract --numeric-owner --strip-components 2 --directory restore
```

## Back up the applications

Most of the applications store their data in a SQLite database. Such a file must
not be backed up while the application is running: it may change while restic
reads it, and the backup would be corrupted. The `debian` instance of
resticprofile makes the backup in three steps, with the scripts in
`apps/resticprofile/scripts`:

1. Copy the SQLite databases listed in `config/debian/profiles.yaml` with the
   backup function of SQLite, which is safe while the application is running.
   Each copy is checked. If a copy fails, no backup is made. The copies are not
   encrypted: they are kept in memory (`/data/databases`, 1 GB at most), and
   removed at the end.
2. Back up the files of the applications and the copies with restic. The live
   databases are excluded.
3. Read the databases back from the new backup, and check that they are identical
   to the copies.

The result is reported to Gatus, which sends an alert if a step fails or if no
backup is made. The applications are mounted read-only.

The files of a new application are backed up without any configuration, but its
SQLite databases must be added to the list (`run-before`), with their path in
`/srv/apps`. Otherwise, they are backed up as normal files, and may be corrupted
in the backup without any alert. To find the SQLite databases on the server:

```bash
sudo find /srv/apps -type f -size +0 -exec sh -c \
  'head -c 15 "$1" | grep -q "SQLite format 3" && echo "$1"' _ {} \;
```

Not included: the PostgreSQL database of Databasus (only its encryption key is
backed up), the data of Doco-CD, which comes from the Git repository, and the
index of Syncthing, which is made again when it starts.

### Restore an application

For example, for Pocket ID:

```bash
# List the backups (replace `latest` below to restore an older one)
docker exec resticprofile-debian restic -r /data/backups snapshots

# Stop the application, and keep its current data aside
docker stop pocket-id
sudo mv /srv/apps/pocket-id /srv/apps/pocket-id.before-restore

# Restore the files, then the databases
docker exec resticprofile-debian restic -r /data/backups dump latest /data/storage/pocket-id \
  | sudo tar --extract --numeric-owner --strip-components 2 --directory /srv/apps
docker exec resticprofile-debian restic -r /data/backups dump latest /data/databases/pocket-id \
  | sudo tar --extract --no-overwrite-dir --strip-components 2 --directory /srv/apps

# Give the databases to the user of the application
sudo chown --recursive 2007:2007 /srv/apps/pocket-id/data

docker start pocket-id
```

The user of each application is listed in
[Users of the applications](../../03-software/07-users-and-groups/index.md#users-of-the-applications).
Syncthing runs as the user whose files it synchronizes. The applications that
are not listed run as `root`: skip the `chown` command.

Never put a database back in the current directory of the application: SQLite
would apply the `-wal` file left by the previous database to the restored one,
and corrupt it.

Once the application works, remove the previous data, which would be backed up as
well otherwise:

```bash
sudo rm --recursive /srv/apps/pocket-id.before-restore
```

??? info "Resources"

    - [restic](https://restic.net/)
    - [resticprofile](https://resticprofile.dev)
