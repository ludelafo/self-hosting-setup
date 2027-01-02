#!/bin/sh
# After the backup: check that the databases in the latest backup are identical to
# the copies made by `dump-databases.sh`.
#
# Usage: verify-databases.sh
set -eu

REPOSITORY=/data/backups
# All the files in this directory are the copies made by `dump-databases.sh` from
# its list of databases
COPIES_DIRECTORY=/data/databases

find "${COPIES_DIRECTORY}" -type f | while read -r copy; do
    echo "Verifying ${copy}"
    # Read the database from the backup, and compare it with the copy
    if ! restic --repo "${REPOSITORY}" --no-lock dump latest "${copy}" | cmp -s - "${copy}"; then
        echo "ERROR: ${copy} is different in the backup" >&2
        exit 1
    fi
done
