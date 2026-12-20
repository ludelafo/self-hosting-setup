---
icon: lucide/lock-keyhole
comments: true
---

# LUKS and Clevis cheat sheet

Common commands to manage the encrypted disks of the server. The disks are set
up in the
[Operating system](../../03-software/02-operating-system/index.md#add-and-encrypt-additional-disks)
page, and the automatic unlocking with Clevis in the
[Unlocking the disks on boot](../../03-software/08-unlocking-the-disks-on-boot/index.md#clevis)
page.

In the commands below:

- `<disk>` is the encrypted disk or partition: `/dev/nvme0n1p3` for the system
  disk, or the path of an additional disk in `/dev/disk/by-id/` (see
  [Storage](../../02-hardware/02-storage/index.md)):

    | Disk    | Path                                                        |
    | ------- | ----------------------------------------------------------- |
    | Storage | `/dev/disk/by-id/ata-WDC_WUH721818ALE6L4_3FGALXET`          |
    | Backups | `/dev/disk/by-id/ata-WDC_WD2003FYYS-18W0B0_WD-WCAY00334366` |

- `<name>` is the name of the unlocked disk, for example `storage_crypt` (it
  then appears as `/dev/mapper/storage_crypt`).
- `<slot>` is the number of a key slot, as displayed by `cryptsetup luksDump`.

## Inspect

```bash
# List the disks, their filesystems and where they are mounted
lsblk --fs

# Display the LUKS header of a disk: its key slots and its tokens (Clevis)
sudo cryptsetup luksDump <disk>

# Display the status of an unlocked disk
sudo cryptsetup status <name>

# Display the disks unlocked at boot
cat /etc/crypttab
```

## Test a passphrase or a key file

These commands check a passphrase or a key file without unlocking the disk. With
`--verbose`, the number of the matching key slot is displayed.

```bash
# Test a passphrase
sudo cryptsetup open --test-passphrase --verbose <disk>

# Test a key file
sudo cryptsetup open --test-passphrase --verbose --key-file <key file> <disk>

# Test a passphrase against a specific key slot only
sudo cryptsetup open --test-passphrase --verbose --key-slot <slot> <disk>
```

## Manage the passphrases and key files

Each disk has up to 32 key slots: each one holds a passphrase or a key file.
Adding, changing or removing one asks for an existing passphrase, or uses
`--key-file` to authorize the change with an existing key file.

!!! danger

    Never remove the last key slot of a disk: without any key slot, the disk
    cannot be unlocked anymore, and its data is lost. Check with
    `cryptsetup luksDump` that another key slot remains before removing one.

```bash
# Add a passphrase (asks for an existing passphrase, then the new one)
sudo cryptsetup luksAddKey <disk>

# Add a passphrase, authorized with an existing key file
sudo cryptsetup luksAddKey --key-file <key file> <disk>

# Add a key file, authorized with an existing passphrase
sudo cryptsetup luksAddKey <disk> <new key file>

# Change a passphrase (asks for the current one, then the new one)
sudo cryptsetup luksChangeKey <disk>

# Remove a passphrase (asks for the passphrase to remove)
sudo cryptsetup luksRemoveKey <disk>

# Remove a key file
sudo cryptsetup luksRemoveKey <disk> <key file>

# Remove a key slot, for example for a forgotten passphrase (asks for another
# passphrase of the disk)
sudo cryptsetup luksKillSlot <disk> <slot>
```

After any of these changes, make a new
[backup of the header](#back-up-and-restore-the-header).

## Back up and restore the header

The LUKS header, at the start of the disk, holds the key slots. If it is
damaged, the disk cannot be unlocked anymore, even with the right passphrase or
key file. A backup of the header can be restored to fix it.

```bash
# Back up the header of a disk
sudo cryptsetup luksHeaderBackup <disk> --header-backup-file <name>.header

# Restore the header of a disk from its backup
sudo cryptsetup luksHeaderRestore <disk> --header-backup-file <name>.header
```

!!! warning

    A header backup accepts the passphrases and key files that were valid when
    it was made, even if they were changed or removed since. Store it as safely
    as the passphrases, and replace it after each change of the key slots.

## Clevis

```bash
# List the Clevis bindings of a disk (key slot and Tang server)
sudo clevis luks list -d <disk>

# Bind a disk to the Tang server (asks for an existing passphrase)
sudo clevis luks bind -d <disk> tang '{"url": "http://192.168.1.254:8080"}'

# Test the binding: get the key from the Tang server without unlocking the
# disk (fails if the Tang server cannot be reached)
sudo clevis luks pass -d <disk> -s <slot> > /dev/null && echo "OK"

# Update a binding after the keys of the Tang server were changed
sudo clevis luks regen -d <disk> -s <slot>

# Remove a binding (and its key slot)
sudo clevis luks unbind -d <disk> -s <slot>

# Check that Clevis is included in the initramfs
lsinitramfs "/boot/initrd.img-$(uname -r)" | grep "clevis"
```

## Open a disk manually

To read a disk from another Linux computer, for example in an external USB
enclosure, unlock it with its passphrase and mount it:

```bash
# Find the disk (for example, /dev/sdb)
lsblk --fs

# Unlock the disk with its passphrase
sudo cryptsetup open /dev/sdb storage_crypt

# Mount the disk (read-only, to avoid changing anything)
sudo mkdir --parents /mnt/storage
sudo mount -o ro /dev/mapper/storage_crypt /mnt/storage

# Once done, unmount and lock the disk
sudo umount /mnt/storage
sudo cryptsetup close storage_crypt
```

Desktop environments such as GNOME also ask for the passphrase when the disk is
plugged in.

??? info "Resources"

    - <https://manpages.debian.org/trixie/cryptsetup-bin/cryptsetup.8.en.html>
    - <https://gitlab.com/cryptsetup/cryptsetup/-/wikis/FrequentlyAskedQuestions>
    - <https://github.com/latchset/clevis>
