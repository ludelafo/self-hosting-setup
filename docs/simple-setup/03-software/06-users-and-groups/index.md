---
icon: lucide/users
---

# Users and groups

The server is used by two people. Each of them has their own user, so their
files and access stay separate. The `debian` user, created during the
[installation of Debian](../02-operating-system/index.md), is the only
one that can administer the server with `sudo`.

| User       | UID    | Groups                              | SSH keys                              |
| ---------- | ------ | ----------------------------------- | ------------------------------------- |
| `debian`   | `1000` | `debian`, `docker`, `sudo`, `users` | `ludelafo` and `heaspery` GitHub keys |
| `ludelafo` | `1001` | `ludelafo`, `users`                 | `ludelafo` GitHub keys                |
| `heaspery` | `1002` | `heaspery`, `users`                 | `heaspery` GitHub keys                |

## Create the users

All the users are members of the `users` group (GID `100`), which exists by
default on Debian. It is used to share files between the users.

The `docker` group, created when [installing Docker](../05-containerization/index.md),
allows its members to use Docker without `sudo`. As controlling Docker gives
full access to the server (a container can mount any file of the host as
`root`), only the `debian` user is a member of it.

The `debian` user already exists: it is only added to the groups.

``` bash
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
[Spin down the disks](../02-operating-system/index.md#spin-down-the-disks)), and
still works if the storage disk fails.

The files of each user are stored in their private directory on the storage
disk, `/srv/storage/private/<user>`, which only they can access. This is the
directory of the user that is backed up (see
[Backups](../../04-services/07-backups/index.md)): the homes are not, so files
worth keeping belong in the private directory. A `~/storage` link in the home of
each user gives a quick access to it, and only wakes the storage disk up when it
is opened.

Like the `debian` user (see [SSH](../03-ssh/index.md)), each user logs in with
the public SSH keys of their GitHub account.

``` bash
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
