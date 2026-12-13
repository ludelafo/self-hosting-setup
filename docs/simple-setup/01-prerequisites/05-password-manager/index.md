---
icon: lucide/key-round
comments: true
---

# Password manager

A password manager (required) stores the secrets of the setup. Most of them are
needed to recover the data if the server is lost, so they must be stored outside
of the server:

- The password of the `debian` user (see
  [Operating system](../../03-software/02-operating-system/index.md)).
- The LUKS passphrase of the system disk, and the passphrases of the additional
  disks (see
  [Add and encrypt additional disks](../../03-software/02-operating-system/index.md#add-and-encrypt-additional-disks)).
- The archive of the key files and the header backups of the additional disks
  (`/etc/luks`).
- The private age key used to decrypt the secrets of the Git repository (see
  [Configuration management](../../04-services/01-configuration-management/index.md#create-the-age-keys)).
- The passwords of the backup repositories (see
  [Backups](../../04-services/07-backups/index.md)).

!!! abstract "To write"

    Which password manager to choose, and how to organize the secrets of the setup in it.
