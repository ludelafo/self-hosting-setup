---
icon: lucide/users
comments: true
---

# Users and groups

The server is used by two people. Each of them has their own user, so their
files and access stay separate. The `debian` user, created during the
[installation of Debian](../02-operating-system/index.md), is the only one that
can administer the server with `sudo`.

| User       | UID    | Groups                              | SSH keys                              |
| ---------- | ------ | ----------------------------------- | ------------------------------------- |
| `debian`   | `1000` | `debian`, `docker`, `sudo`, `users` | `ludelafo` and `heaspery` GitHub keys |
| `ludelafo` | `1001` | `ludelafo`, `users`                 | `ludelafo` GitHub keys                |
| `heaspery` | `1002` | `heaspery`, `users`                 | `heaspery` GitHub keys                |

## Create the users

All the users are members of the `users` group (GID `100`), which exists by
default on Debian. It is used to share files between the users.

The `docker` group, created when
[installing Docker](../06-containerization/index.md), allows its members to use
Docker without `sudo`. As controlling Docker gives full access to the server (a
container can mount any file of the host as `root`), only the `debian` user is a
member of it.

The `debian` user already exists: it is only added to the groups.

```bash
# Add the groups to the `debian` user
sudo usermod --append --groups docker,sudo,users debian
```

The other users are created with the `add_user` function below, which:

- creates the user, with a fixed UID and a group of the same name;
- creates their private directory, with a link in their home;
- adds the public SSH keys of their GitHub account.

The homes of the users stay in `/home`, on the system disk. They only hold
configuration files (such as the SSH keys and the shell history), which are read
and written at each login: on the system disk, a login does not wake the storage
disk up (see
[Spin down the disks](../03-power-saving/index.md#spin-down-the-disks)), and
still works if the storage disk fails.

The files of each user are stored in their private directory on the storage
disk, `/srv/storage/private/<user>`, which only they can access. This is the
directory of the user that is backed up (see
[Backups](../../04-services/07-backups/index.md)): the homes are not, so files
worth keeping belong in the private directory. A `~/storage` link in the home of
each user gives a quick access to it, and only wakes the storage disk up when it
is opened.

Like the `debian` user (see [SSH](../04-ssh/index.md)), each user logs in with
the public SSH keys of their GitHub account.

```bash
# Create a user, with their private directory and SSH keys
# Usage: add_user <user> <uid> <comment> <github_user>
add_user() (
  set -euo pipefail

  user="$1"
  uid="$2"
  comment="$3"
  github_user="$4"

  # Create the user, with a group of the same name
  sudo groupadd --gid "$uid" "$user"
  sudo useradd --create-home --uid "$uid" --gid "$user" --groups users --comment "$comment" --shell /bin/bash "$user"

  # Create the private directory, with a link in the home
  sudo install --directory --mode 0700 --owner "$user" --group "$user" "/srv/storage/private/$user"
  sudo ln --symbolic "/srv/storage/private/$user" "/home/$user/storage"

  # Add the SSH keys of the GitHub account
  sudo install --directory --mode 0700 --owner "$user" --group "$user" "/home/$user/.ssh"
  curl --fail --silent --show-error "https://github.com/$github_user.keys" | sudo tee --append "/home/$user/.ssh/authorized_keys" > /dev/null
  sudo chown "$user:$user" "/home/$user/.ssh/authorized_keys"
  sudo chmod 0600 "/home/$user/.ssh/authorized_keys"
)

# Create the `ludelafo` user
add_user ludelafo 1001 "Ludovic" ludelafo

# Create the `heaspery` user
add_user heaspery 1002 "Mathilde" heaspery
```

The function stops at the first error: if the user already exists, it does not
go on. To only add the private directory or the SSH keys of an existing user,
run the matching commands of the function.

To check, `id debian`, `id ludelafo` and `id heaspery` display the right UIDs
and groups, `ls -l ~/storage` displays the private directory of each user, and
each user can log in with SSH.

## Users of the applications

The applications that can run without `root` run with their own user, which has
no account on the server: a UID and a GID of their own, from `2001`. This way,
an application that is compromised cannot read or change the files of the other
applications, and never runs as a user of the server. In particular, an
application never runs as `debian` (UID `1000`), which can control Docker and so
the whole server.

| Application | UID:GID     | Data directory on the NAS      |
| ----------- | ----------- | ------------------------------ |
| FrankenPHP  | `2001:2001` | none (not deployed)            |
| Gatus       | `2002:2002` | `/srv/apps/gatus/data`         |
| Dynacat     | `2003:2003` | none                           |
| Beszel hub  | `2004:2004` | `/srv/apps/beszel/beszel_data` |
| Navidrome   | `2005:2005` | `/srv/apps/navidrome/config`   |
| Traefik     | `2006:2006` | `/srv/apps/traefik/data`       |
| Pocket ID   | `2007:2007` | `/srv/apps/pocket-id/data`     |
| qBittorrent | `2008:100`  | `/srv/apps/qbittorrent/config` |
| Minecraft   | `2009:2009` | none (not deployed)            |
| Databasus   | `2010:2010` | `/srv/apps/databasus/data`     |
| QobuzDLX    | `2011:100`  | `/srv/apps/qobuzdlx/config`    |

The UID and GID of each application are set in the deployment configuration file
of the server (e.g. `GATUS_UID` and `GATUS_GID`, see
[Deployment configuration files](../../04-services/01-configuration-management/index.md#deployment-configuration-files)).
qBittorrent has the `users` group as main group, and writes its downloads in the
public share with the umask `002`: the users can move or delete them. QobuzDLX
does the same with a default ACL on its downloads directory.

Syncthing is the exception: it synchronizes the files of a user, so it runs as
this user (e.g. `ludelafo`, `1001:100`).

The data directory of an application must belong to its user. Give it to the
user before deploying the application for the first time, or before deploying it
with a new user:

```bash
# Give the data directory of an application to its user
# Usage: sudo chown --recursive <uid>:<gid> <data directory>
sudo chown --recursive 2002:2002 /srv/apps/gatus/data
```

The other applications run as `root` inside their container, with only the
permissions they need (see [Containerization](../06-containerization/index.md)).
