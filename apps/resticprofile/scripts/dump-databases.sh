#!/bin/sh
# Before the backup: copy the given SQLite databases from `/data/storage` to
# `/data/databases`, and check the copies.
#
# A live database must not be backed up as a file: it may change while it is
# read. SQLite makes the copies itself, which is safe while the applications are
# running.
#
# Usage: dump-databases.sh <path in /data/storage>...
set -eu

SOURCE_DIRECTORY=/data/storage
DESTINATION_DIRECTORY=/data/databases
# The live databases, for restic to skip them
EXCLUDE_FILE=/tmp/live-databases.exclude

fail() {
    echo "ERROR: $*" >&2
    exit 1
}

# In WAL mode, SQLite writes to a `-wal` file next to the database. Without this
# file, the application is stopped.
is_stopped() {
    # Read the 20th byte of the database, which is 2 in WAL mode (see
    # https://www.sqlite.org/fileformat.html)
    journal_mode="$(od -An -tu1 -j19 -N1 "$1" | tr -d ' ')"

    [ "${journal_mode}" = "2" ] && [ ! -e "$1-wal" ]
}

copy_database() {
    source="$1"
    destination="$2"

    if is_stopped "${source}"; then
        # SQLite would need to create the `-wal` file, which is impossible as the
        # storage is read-only: `immutable` reads the database as is
        sqlite3 -bail "file:${source}?immutable=1" ".backup '${destination}'"

        if ! is_stopped "${source}"; then
            fail "the application started during the copy of ${source}"
        fi
    else
        # The transaction keeps the same version of the database during all the
        # copy. It only starts at the first read, hence the `SELECT`, whose result
        # is not used. If the database is locked, wait for 30 seconds at most.
        sqlite3 -bail "file:${source}?mode=ro" \
            ".timeout 30000" \
            "BEGIN;" \
            "SELECT count(*) FROM sqlite_schema;" \
            ".backup '${destination}'" > /dev/null
    fi
}

check_database() {
    database="file:$1?immutable=1"

    # `|| true`: do not stop here on an error, as it is handled below
    result="$(sqlite3 "${database}" "PRAGMA integrity_check;" 2>&1)" || true
    expected_result="ok"

    # Navidrome sorts its data with a function of its own, which makes the full
    # check impossible: only read all its data instead. The last line is `COMMIT;`
    # if everything could be read.
    if echo "${result}" | grep -q "no such collation sequence"; then
        result="$(sqlite3 "${database}" ".dump" | tail -n 1)"
        expected_result="COMMIT;"
    fi

    if [ "${result}" != "${expected_result}" ]; then
        fail "$1 is corrupted: ${result}"
    fi
}

if [ "$#" -eq 0 ]; then
    fail "no database given"
fi

# Start with an empty list at each backup
truncate -s 0 "${EXCLUDE_FILE}"

for path in "$@"; do
    source="${SOURCE_DIRECTORY}/${path}"
    destination="${DESTINATION_DIRECTORY}/${path}"

    echo "Copying ${source} to ${destination}"

    if [ ! -f "${source}" ]; then
        fail "${source} does not exist"
    fi

    mkdir -p "$(dirname "${destination}")"

    copy_database "${source}" "${destination}"
    check_database "${destination}"

    # The database, and its temporary files (`-wal`, `-shm` and `-journal`)
    echo "${source}" >> "${EXCLUDE_FILE}"
    echo "${source}-*" >> "${EXCLUDE_FILE}"
done
