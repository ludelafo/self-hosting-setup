# QobuzDLX

> A self-hosted web application that searches Qobuz and downloads what your
> subscription gives you into a tidy, tagged library.
>
> <https://github.com/L-at-nnes/qobuzdlx.web>

## Table of contents

- [Table of contents](#table-of-contents)
- [Pre-configuration](#pre-configuration)
  - [Set the environment variables](#set-the-environment-variables)
  - [Create the required directories](#create-the-required-directories)
- [Post-configuration](#post-configuration)
  - [Sign in to Qobuz](#sign-in-to-qobuz)
  - [Configure the downloads](#configure-the-downloads)
- [Import the downloads in the music library](#import-the-downloads-in-the-music-library)
- [Additional resources](#additional-resources)

## Pre-configuration

### Set the environment variables

Refer to [Doco-CD](../doco-cd/README.md) documentation to set the environment
variables.

### Create the required directories

Create the following directories with the right permissions:

```bash
# Create the directories
sudo mkdir --parents /srv/apps/qobuzdlx/config /srv/storage/public/media/qobuz

# Give them to the user of the application
sudo chown 2011:100 /srv/apps/qobuzdlx/config /srv/storage/public/media/qobuz

# The configuration contains the Qobuz session
sudo chmod 700 /srv/apps/qobuzdlx/config

# Allow the `users` group to move and delete the downloads
sudo chmod 775 /srv/storage/public/media/qobuz
sudo setfacl --default --modify group::rwx /srv/storage/public/media/qobuz
```

## Post-configuration

The web interface has no password of its own: the reverse proxy asks for the
login with Pocket ID, and only lets in the user set in `OIDC_USER`.

### Sign in to Qobuz

A paid Qobuz subscription is required. Sign in with a token, so the password of
the Qobuz account is never given to the application:

1. Sign in to the [Qobuz web player](https://play.qobuz.com).
2. Open the developer tools of the browser (F12), then the local storage of
   `https://play.qobuz.com`.
3. Copy the value of `token` from the `localuser` entry.
4. Sign in to QobuzDLX with this token.

When the session expires, the queue waits until you sign in with a new token.

### Configure the downloads

In the settings:

- Keep `/downloads` as the download folder.
- Keep one folder per album, as Beets imports one album per folder.
- Keep the UPC tag enabled: Beets uses it to find the right release on
  MusicBrainz.

## Import the downloads in the music library

The downloads are not imported automatically. They are kept out of the music
library until they are imported with [Beets](../beets/README.md).

## Additional resources

- [QobuzDLX](https://github.com/L-at-nnes/qobuzdlx.web)
