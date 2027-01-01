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

!!! note

    The following backups are not set up yet:

    - The data of the applications, in `/srv/apps`.
    - A copy of the backups on the offsite server, outside of the home.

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
from `crond` (`SETGID`, `SETUID`). The cache of restic is kept on disk
(`RESTICPROFILE_CACHE_PATH`), for the repositories that are not local (e.g. a
future remote copy), which would be downloaded again at every run otherwise:

```yaml
services:
  resticprofile:
    container_name: ${RESTICPROFILE_CONTAINER_NAME}
    image: creativeprojects/resticprofile:0.35.0
    entrypoint: "/bin/ash"
    command:
      - "-c"
      - "touch /etc/crontabs/root && resticprofile schedule --all && crond -f"
    restart: unless-stopped
    read_only: true
    tmpfs:
      - /tmp
      - /etc/crontabs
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

A backup is only useful if it can be restored. To restore the latest snapshot,
restore it in the container, then copy it out:

```bash
# Restore the latest snapshot in the container
docker exec -it resticprofile-<user> \
  resticprofile --config /etc/resticprofile/profiles.yaml restore latest --target /tmp/restore

# Copy the restored files out of the container
docker cp resticprofile-<user>:/tmp/restore ./restore
```

??? info "Resources"

    - [restic](https://restic.net/)
    - [resticprofile](https://resticprofile.dev)
