# resticprofile, with `sqlite3` and the scripts to back up the SQLite databases
FROM creativeprojects/resticprofile:0.35.0@sha256:760084b909483dd02597c65b4aa6a6ea75a20b2361845f8b8b78db07f5029917

RUN apk add --no-cache sqlite

COPY --chmod=755 scripts /usr/local/bin
