---
icon: lucide/terminal
---

# Operating system

The NAS server runs runs
[Debian 13 (Trixie)](https://www.debian.org/releases/trixie/). It is a stable
and reliable Linux distribution that is well-suited for server environments.

Debian is also a familiar distribution, which makes the server easier to manage
and maintain.

## USB drive preparation

[Ventoy](https://www.ventoy.net/en/index.html) is used to create a bootable USB
drive with the Debian installer. Ventoy can create a bootable USB drive with
multiple ISO files, which is useful for testing different operating systems.

Download the Debian 13 (Trixie) ISO file (the `netinst` image) from the
[Debian website](https://www.debian.org/distrib/) and copy it to the Ventoy USB
drive.

To avoid installing Debian on the wrong disk, disconnect all the other drives
from the server before starting the installation.

Then, boot the server from the Ventoy USB drive and select the Debian 13
(Trixie) ISO file to start the installation.

TODO: Secure boot?

## Installation

??? tip "How were the screenshots taken?"

    The screenshots were taken using a virtual machine running Debian 13 (Trixie) in [Virtual Machine Manager](https://virt-manager.org/).

    To set the resolution of the installer to 1024x768, run the following commands in the Debian UEFI installer menu by pressing <kbd>C</kbd>:

    ``` bash
    set gfxmode=1024x768
    set gfxpayload=keep
    terminal_output console
    terminal_output gfxterm
    ```

    Then, edit the boot parameters of the installer by pressing <kbd>E</kbd> on the boot menu "Install" and adding the following parameter to the end of the line that starts with `linux`:

    ``` bash
    video=1024x768
    ```

    To have a network connection during the installation, edit the `/etc/libvirt/network.conf` file on the host machine and set the `firewall_backend` to `iptables` instead of `nftables`:

    ``` text
    # Master configuration file for the network driver.
    # All settings described here are optional - if omitted, sensible
    # defaults are used.

    # firewall_backend:
    #
    #   determines which subsystem to use to setup firewall packet
    #   filtering rules for virtual networks.
    #
    #   Supported settings:
    #
    #     iptables - use iptables commands to construct the firewall
    #     nftables - use nft commands to construct the firewall
    #
    #   If firewall_backend isn't configured, libvirt will choose the
    #   first available backend from the following list:
    #
    #     [nftables, iptables]
    #
    #   If no backend is available on the host, then the network driver
    #   will fail to start, and an error will be logged.
    #
    #   (NB: switching from one backend to another while there are active
    #   virtual networks *is* supported. The change will take place the
    #   next time that libvirtd/virtnetworkd is restarted - all existing
    #   virtual networks will have their old firewalls removed, and then
    #   reloaded using the new backend.)
    #
    firewall_backend = "iptables"
    ```

    Once the changes are made, restart the libvirt service on the host machine:

    ``` bash
    sudo systemctl restart libvirtd
    ```

    The installer then has an internet connection, and the installation can continue.

### Debian UEFI installer

![Debian installation 01](images/debian-installation-01.png){loading=lazy}

### Language and locale settings

The keyboard layout is American English.

![Debian installation 02](images/debian-installation-02.png){loading=lazy}

![Debian installation 03](images/debian-installation-03.png){loading=lazy}

![Debian installation 04](images/debian-installation-04.png){loading=lazy}

![Debian installation 05](images/debian-installation-05.png){loading=lazy}

![Debian installation 06](images/debian-installation-06.png){loading=lazy}

### Keyboard settings

![Debian installation 07](images/debian-installation-07.png){loading=lazy}

### Network settings

As DHCP is disabled on the router, the server is configured with a static IP address. The hostname is set to `nas` and the domain name to `m3w.ch`.

For the time being, the DNS server is set to the router, as AdGuard Home is not running yet.

![Debian installation 08](images/debian-installation-08.png){loading=lazy}

![Debian installation 09](images/debian-installation-09.png){loading=lazy}

![Debian installation 10](images/debian-installation-10.png){loading=lazy}

![Debian installation 11](images/debian-installation-11.png){loading=lazy}

![Debian installation 12](images/debian-installation-12.png){loading=lazy}

![Debian installation 13](images/debian-installation-13.png){loading=lazy}

![Debian installation 14](images/debian-installation-14.png){loading=lazy}

![Debian installation 15](images/debian-installation-15.png){loading=lazy}

![Debian installation 16](images/debian-installation-16.png){loading=lazy}

### Users and passwords settings

If you do not set a root password, the first user you create will be granted
root privileges via `sudo`.

This is easier, as there is no separate root password to remember.

![Debian installation 17](images/debian-installation-17.png){loading=lazy}

![Debian installation 18](images/debian-installation-18.png){loading=lazy}

![Debian installation 19](images/debian-installation-19.png){loading=lazy}

![Debian installation 20](images/debian-installation-20.png){loading=lazy}

![Debian installation 21](images/debian-installation-21.png){loading=lazy}

![Debian installation 22](images/debian-installation-22.png){loading=lazy}

### Partitioning settings

The entire disk is encrypted with LUKS, and LVM manages the partitions. This
gives a secure and flexible partitioning scheme.

![Debian installation 23](images/debian-installation-23.png){loading=lazy}

![Debian installation 24](images/debian-installation-24.png){loading=lazy}

![Debian installation 25](images/debian-installation-25.png){loading=lazy}

![Debian installation 26](images/debian-installation-26.png){loading=lazy}

![Debian installation 27](images/debian-installation-27.png){loading=lazy}

![Debian installation 28](images/debian-installation-28.png){loading=lazy}

![Debian installation 29](images/debian-installation-29.png){loading=lazy}

![Debian installation 30](images/debian-installation-30.png){loading=lazy}

![Debian installation 31](images/debian-installation-31.png){loading=lazy}

![Debian installation 32](images/debian-installation-32.png){loading=lazy}

![Debian installation 33](images/debian-installation-33.png){loading=lazy}

![Debian installation 34](images/debian-installation-34.png){loading=lazy}

![Debian installation 35](images/debian-installation-35.png){loading=lazy}

![Debian installation 36](images/debian-installation-36.png){loading=lazy}

![Debian installation 37](images/debian-installation-37.png){loading=lazy}

![Debian installation 38](images/debian-installation-38.png){loading=lazy}

![Debian installation 39](images/debian-installation-39.png){loading=lazy}

![Debian installation 40](images/debian-installation-40.png){loading=lazy}

![Debian installation 41](images/debian-installation-41.png){loading=lazy}

![Debian installation 42](images/debian-installation-42.png){loading=lazy}

![Debian installation 43](images/debian-installation-43.png){loading=lazy}

![Debian installation 44](images/debian-installation-44.png){loading=lazy}

![Debian installation 45](images/debian-installation-45.png){loading=lazy}

![Debian installation 46](images/debian-installation-46.png){loading=lazy}

![Debian installation 47](images/debian-installation-47.png){loading=lazy}

![Debian installation 48](images/debian-installation-48.png){loading=lazy}

![Debian installation 49](images/debian-installation-49.png){loading=lazy}

![Debian installation 50](images/debian-installation-50.png){loading=lazy}

![Debian installation 51](images/debian-installation-51.png){loading=lazy}

![Debian installation 52](images/debian-installation-52.png){loading=lazy}

![Debian installation 53](images/debian-installation-53.png){loading=lazy}

![Debian installation 54](images/debian-installation-54.png){loading=lazy}

![Debian installation 55](images/debian-installation-55.png){loading=lazy}

![Debian installation 56](images/debian-installation-56.png){loading=lazy}

![Debian installation 57](images/debian-installation-57.png){loading=lazy}

![Debian installation 58](images/debian-installation-58.png){loading=lazy}

![Debian installation 59](images/debian-installation-59.png){loading=lazy}

![Debian installation 60](images/debian-installation-60.png){loading=lazy}

![Debian installation 61](images/debian-installation-61.png){loading=lazy}

![Debian installation 62](images/debian-installation-62.png){loading=lazy}

![Debian installation 63](images/debian-installation-63.png){loading=lazy}

![Debian installation 64](images/debian-installation-64.png){loading=lazy}

![Debian installation 65](images/debian-installation-65.png){loading=lazy}

### Package manager settings

![Debian installation 66](images/debian-installation-66.png){loading=lazy}

![Debian installation 67](images/debian-installation-67.png){loading=lazy}

![Debian installation 68](images/debian-installation-68.png){loading=lazy}

![Debian installation 69](images/debian-installation-69.png){loading=lazy}

### Software selection

As this installation is for a server, no desktop environment is needed.
Therefore, deselect the "Debian desktop environment" option and only keep the
"SSH server" and "standard system utilities" options selected. This will install
a minimal set of packages that are necessary for the server to function.

![Debian installation 70](images/debian-installation-70.png){loading=lazy}

![Debian installation 71](images/debian-installation-71.png){loading=lazy}

### Finish the installation

Once the installation is complete, remove the USB drive and reboot the server.
The server should now boot into the newly installed Debian 13 (Trixie) operating
system.

On boot, the server will ask for the LUKS passphrase to unlock the encrypted
disk. After entering the passphrase, the server will continue to boot into the
Debian operating system.

![Debian installation 72](images/debian-installation-72.png){loading=lazy}

## Configuration

Once Debian is installed, login to the server locally or via
[SSH](../03-ssh/index.md) and configure it.

### Update the system

Update the package lists and upgrade all the packages to the latest version:

``` bash
# Update the package lists
sudo apt update

# Upgrade all packages
sudo apt upgrade --yes

# Remove unused packages
sudo apt autoremove --yes

# Clean up the local repository of retrieved package files
sudo apt autoclean
```

### Install additional packages

Some packages are recommended to configure the server:

``` bash
# Install the additional packages
sudo apt install --yes \
    curl \
    git \
    neovim \
    rsync \
    tmux \
    tree
```

### Set timezone

The server and its hardware clock use UTC, so the logs and the scheduled tasks
are not affected by daylight saving time:

``` bash
# Set the timezone and the hardware clock to UTC
sudo timedatectl set-timezone UTC
sudo timedatectl set-local-rtc 0
```

To check, `timedatectl` displays `Time zone: UTC` and `RTC in local TZ: no`.

### Configure the automatic updates

All the packages are upgraded, then `unattended-upgrades` installs the updates
automatically every day. Only the Debian and Debian security updates are
installed, including the kernel. When an update needs a reboot, the server
reboots automatically at 02:00.

``` bash
# Install and enable unattended-upgrades
sudo apt install --yes unattended-upgrades

# Update the package lists and install the updates every day, clean up every 30 days
sudo tee /etc/apt/apt.conf.d/22auto-upgrades-local > /dev/null << 'EOF'
// Update the package lists (`apt update`) every day
APT::Periodic::Update-Package-Lists "1";

// Install the available updates with unattended-upgrades every day
APT::Periodic::Unattended-Upgrade "1";

// Remove the outdated downloaded packages (`apt autoclean`) every 30 days
APT::Periodic::AutocleanInterval "30";
EOF

# Configure what is upgraded and when to reboot
sudo tee /etc/apt/apt.conf.d/52unattended-upgrades-local > /dev/null << 'EOF'
// Upgrade the Debian and Debian security packages
Unattended-Upgrade::Origins-Pattern {
    "origin=Debian,codename=${distro_codename},label=Debian";
    "origin=Debian,codename=${distro_codename},label=Debian-Security";
    "origin=Debian,codename=${distro_codename}-security,label=Debian-Security";

    // Uncomment to also upgrade the urgent non-security fixes published
    // between the point releases (`trixie-updates`)
    //"origin=Debian,codename=${distro_codename}-updates";

    // Uncomment to also upgrade Docker. Upgrading Docker restarts all the
    // containers. Check the origin and label with `apt-cache policy docker-ce`
    //"origin=Docker,label=Docker CE";
};

// Upgrade the kernel as well, as it receives security fixes. To upgrade it
// manually instead (`sudo apt upgrade`, then a reboot), uncomment the following
// lines: each entry is a regular expression matched against the start of the
// package names.
//Unattended-Upgrade::Package-Blacklist {
//    "linux-image-";
//    "linux-headers-";
//};

// Split the upgrade into small steps, so a shutdown can interrupt it
Unattended-Upgrade::MinimalSteps "true";

// Remove the unused kernels and dependencies after the upgrade
Unattended-Upgrade::Remove-Unused-Kernel-Packages "true";
Unattended-Upgrade::Remove-New-Unused-Dependencies "true";
Unattended-Upgrade::Remove-Unused-Dependencies "true";

// Reboot without confirmation at 02:00 when an update needs it
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "02:00";
EOF

sudo systemctl restart unattended-upgrades
```

To check, `sudo unattended-upgrades --dry-run --debug` lists the allowed origins
and does not report errors.

### Configure the network

The server has two network interfaces. They are renamed from their MAC address,
so their names never change:

!!! tip

    To find the MAC address of the network interfaces, run `ip link` or `ip addr`. The MAC address is the value after `link/ether`.

| Interface | Speed      | MAC address         | Configuration                               |
| --------- | ---------- | ------------------- | ------------------------------------------- |
| `nic0`    | 2.5 Gbit/s | `6c:1f:f7:56:2f:72` | Static IP `192.168.1.2`                     |
| `nic1`    | 10 Gbit/s  | `6c:1f:f7:56:2f:71` | Disabled in the BIOS[^disabled-in-the-bios] |

``` bash
# Rename the network interfaces from their MAC address
sudo tee /etc/systemd/network/10-nic0-persistent-link.link > /dev/null << 'EOF'
[Match]
MACAddress=6c:1f:f7:56:2f:72

[Link]
Name=nic0
EOF

sudo tee /etc/systemd/network/11-nic1-persistent-link.link > /dev/null << 'EOF'
[Match]
MACAddress=6c:1f:f7:56:2f:71

[Link]
Name=nic1
EOF
```

The main interface has a static IP address, so the server can always be found at
the same address:

!!! tip

    To find the netmask of the network, run `ip addr`: the netmask is given by
    the prefix length after the IP address (for example, `192.168.1.2/24`
    means a netmask of `255.255.255.0`). To find the gateway, run `ip route`:
    the gateway is the value after `default via`.

``` bash
# Configure the static IP address of `nic0`
sudo tee /etc/network/interfaces > /dev/null << 'EOF'
# This file describes the network interfaces available on your system
# and how to activate them. For more information, see interfaces(5).

source /etc/network/interfaces.d/*

# The loopback network interface
auto lo
iface lo inet loopback

# The primary network interface
auto nic0
iface nic0 inet static
        address 192.168.1.2
        netmask 255.255.255.0
        gateway 192.168.1.1
EOF
```

The DNS server of the network is AdGuard Home, which runs on the server itself.
As it is not running yet, the server uses the router as its DNS server for now:

``` bash
# Use the router as DNS server until AdGuard Home runs
sudo tee /etc/resolv.conf > /dev/null << 'EOF'
search m3w.ch
nameserver 192.168.1.1
EOF

# Configure the hostname
echo "nas" | sudo tee /etc/hostname > /dev/null

# Configure the hosts
sudo tee /etc/hosts > /dev/null << 'EOF'
127.0.0.1       localhost
192.168.1.2     nas.m3w.ch      nas

# The following lines are desirable for IPv6 capable hosts
::1     localhost ip6-localhost ip6-loopback
ff02::1 ip6-allnodes
ff02::2 ip6-allrouters
EOF
```

!!! note

    Once AdGuard Home runs on the server (see [DNS and DHCP](../../04-services/02-dns-and-dhcp/index.md)), switch the server to it:

    ``` bash
    # Use AdGuard Home as DNS server
    sudo sed --in-place 's/^nameserver .*/nameserver 192.168.1.2/' /etc/resolv.conf
    ```

    To check, `getent hosts debian.org` returns an address.

Reboot the server to apply the changes:

``` bash
sudo reboot
```

Check the network configuration with `ip addr` and `ip route`.

### Add and encrypt additional disks

The server has two additional disks for the data. Like the system disk, they are
encrypted with LUKS. Each disk is unlocked at boot with a key file stored on the
system disk, which is itself encrypted. A passphrase is also added to each disk,
as a second way to unlock it, for example from another computer if the system
disk is lost:

| LUKS name       | Key file                | Label     | Mount point    |
| --------------- | ----------------------- | --------- | -------------- |
| `storage_crypt` | `/etc/luks/storage.key` | `storage` | `/srv/storage` |
| `backups_crypt` | `/etc/luks/backups.key` | `backups` | `/srv/backups` |

The names given by Linux to the disks (`/dev/sda`, `/dev/sdb`, etc.) can change
from one boot to another, depending on the order in which the disks are
detected. To always use the right disk, each disk is selected with its ID, which
is based on its model and serial number and never changes:

``` bash
# List the disks with their size, model and serial number
lsblk --nodeps --output NAME,SIZE,MODEL,SERIAL

# List the disks with their ID (without the partitions and the dm-/lvm- entries)
ls -l /dev/disk/by-id/ | grep -v -e -part -e dm- -e lvm-
```

The first command identifies each disk by its size and model. The second one
gives the matching ID, such as `ata-<model>_<serial>` for a SATA disk or
`nvme-<model>_<serial>` for an NVMe SSD. The ID is used rather than the `wwn-`
alias of the same disk, as it contains the serial number printed on the label of
the disk, which helps to find the right disk in the server.

The ID is only used to set up the disk. At boot, the disks are then found with
the UUID of their LUKS header.

!!! tip

    Virtual disks (for example, in a QEMU virtual machine used to test these
    steps) may have no ID, as they report no serial number. Either set a serial
    number on the virtual disk (`<serial>storage</serial>` with libvirt, or
    `serial=storage` with QEMU), which then appears as `virtio-storage`, or use
    the name of the disk directly (for example, `/dev/vdb`).

!!! danger

    The `cryptsetup luksFormat` and `mkfs.ext4` commands **erase the disk**. Only run the function below on a new disk. For a disk that already has data, do not use it: only add the disk to `/etc/crypttab` and `/etc/fstab`, with its existing key file. The passphrase, the header backup and the immutable mount point can still be added with the matching commands of the function.

``` bash
# Create the directory of the key files
sudo install --directory --mode 0700 /etc/luks
```

??? info "Why back up the LUKS header?"

    The data on a disk is not encrypted with the key file or the passphrase, but
    with a random key created by LUKS: the master key. The master key is stored
    at the start of the disk, in the LUKS header, once for each way to unlock
    the disk: one copy locked by the key file, another locked by the
    passphrase. Unlocking the disk means using the key file or the passphrase
    to get the master key back.

    If the header is damaged (bad sectors, or a tool that writes to the wrong
    disk), the master key is lost with it: neither the key file nor the
    passphrase can unlock the disk anymore, and the data is lost. Restoring a
    backup of the header with `cryptsetup luksHeaderRestore` makes the disk
    unlockable again.

    The backup is a copy of the header at the time it is made: it accepts the
    key file and the passphrase that were valid at that time. After changing a
    passphrase, make a new backup and delete the old one.

Both disks are set up the same way, so the steps are grouped in a function. It
runs in a subshell with `set -e`, so it stops at the first error (for example,
if the confirmation of `cryptsetup luksFormat` is not given):

``` bash
# Encrypt, format and mount a data disk (ERASES THE DISK)
# Usage: add_encrypted_disk <name> <disk>
add_encrypted_disk() (
    set -euo pipefail

    name="$1"
    disk="$2"
    key="/etc/luks/$name.key"

    # Create the key file
    sudo dd if=/dev/urandom of="$key" bs=512 count=8
    sudo chmod 0400 "$key"

    # Encrypt the disk with the key file (ERASES THE DISK)
    sudo cryptsetup luksFormat "$disk" "$key"

    # Add a passphrase as a second way to unlock the disk
    sudo cryptsetup luksAddKey --key-file "$key" "$disk"

    # Save a copy of the LUKS header, to restore it if it gets damaged
    sudo cryptsetup luksHeaderBackup "$disk" --header-backup-file "/etc/luks/$name.header"
    sudo chmod 0400 "/etc/luks/$name.header"

    # Open the encrypted disk
    sudo cryptsetup open --key-file "$key" --allow-discards "$disk" "${name}_crypt"

    # Create the filesystem (ERASES THE DISK)
    sudo mkfs.ext4 -L "$name" "/dev/mapper/${name}_crypt"

    # Unlock the disk at boot, identified by its LUKS UUID
    echo "${name}_crypt UUID=$(sudo cryptsetup luksUUID "$disk") $key luks,discard,x-initrd.attach" | sudo tee --append /etc/crypttab

    # Create the mount point and make it immutable, so nothing can be written
    # to the system disk if the disk is not mounted
    sudo mkdir --parents "/srv/$name"
    sudo chattr +i "/srv/$name"

    # Mount the disk at boot and now
    echo "/dev/mapper/${name}_crypt /srv/$name ext4 defaults,noatime 0 0" | sudo tee --append /etc/fstab
    sudo systemctl daemon-reload
    sudo mount "/srv/$name"
)
```

Then, call the function for each disk, with its ID from the list above:

``` bash
# Add the storage disk
add_encrypted_disk storage /dev/disk/by-id/<storage disk ID>

# Add the backups disk
add_encrypted_disk backups /dev/disk/by-id/<backups disk ID>
```

To check, `lsblk --fs` displays `storage_crypt` mounted on `/srv/storage` and
`backups_crypt` mounted on `/srv/backups`, and `sudo cryptsetup luksDump <disk>`
lists two key slots for each disk (the key file and the passphrase).

Some configuration files must also select a disk, such as the Docker Compose
files that give the disks to a container (see
[Monitoring](../../04-services/06-monitoring/index.md)). These files are stored
in the Git repository, which may be public: to keep the model and serial number
of the disks out of it, a udev rule gives each disk a fixed name, such as
`/dev/disk/nas/storage`. The rule is stored on the server, in
`/etc/udev/rules.d/99-nas-disks.rules`, and selects the disk with its serial
number:

``` bash
# Give a fixed name to a disk (/dev/disk/nas/<name>)
# Usage: name_disk <name> <disk>
name_disk() (
    set -euo pipefail

    name="$1"
    disk="$2"
    serial="$(udevadm info --query=property --property=ID_SERIAL --value "$disk")"

    # Without a serial number, the rule would match every disk without one
    if [[ -z "$serial" ]]; then
        echo "No serial number found for $disk" >&2
        exit 1
    fi

    # Add the rule of the disk
    echo "SUBSYSTEM==\"block\", ENV{DEVTYPE}==\"disk\", ENV{ID_SERIAL}==\"$serial\", SYMLINK+=\"disk/nas/$name\"" \
        | sudo tee --append /etc/udev/rules.d/99-nas-disks.rules
)

# Name the storage disk
name_disk storage /dev/disk/by-id/<storage disk ID>

# Name the backups disk
name_disk backups /dev/disk/by-id/<backups disk ID>

# Apply the rules
sudo udevadm control --reload
sudo udevadm trigger --subsystem-match=block
sudo udevadm settle

# Check the names
ls -l /dev/disk/nas/
```

Each name points to the matching disk (for example, `storage -> ../../sda`), and
is created again at each boot, whatever the order in which the disks are
detected.

!!! warning

    The passphrases, the key files and the header backups only help if they
    survive the loss of the server. Store the passphrases in a password manager,
    and copy the content of `/etc/luks` outside of the server (for example, in
    the password manager too). Anyone with a header backup and a passphrase that
    was valid when it was made can unlock the disk, so keep them as safe as the
    passphrases.

    ``` bash
    # Archive the key files and the header backups to copy them off the server
    sudo tar --create --gzip --file luks.tar.gz --directory /etc luks
    sudo chown "$USER": luks.tar.gz

    # Once copied (for example, with scp), delete the archive from the server
    rm luks.tar.gz
    ```

Reboot the server to check that the disks are unlocked and mounted automatically
at boot.

To open a disk from another computer, test a passphrase or restore a header, see
the
[LUKS and Clevis cheat sheet](../../../miscellaneous/01-luks-and-clevis-cheat-sheet/index.md).

### Spin down the disks

The hard disks spin down when they are not used, which saves a few watts per
disk and reduces their noise and heat. The system disk (NVMe SSD) manages its
power on its own.

Spinning down has a cost: the first access to a disk in standby waits for it to
spin up (around 10 seconds), and each spin-up wears the disk a little. What
wears the disk is the number of spin-ups, not the delay itself: the delay is
chosen to avoid spinning a disk up and down several times during a period of
use.

| Disk    | Delay      | `spindown_time` | Reason                                                        |
| ------- | ---------- | --------------- | ------------------------------------------------------------- |
| Storage | 1 hour     | `242`           | Used at any time of the day, often in several short sessions. |
| Backups | 30 minutes | `241`           | Only used by the backups, twice a day.                        |

The `spindown_time` values from 241 to 251 are multiples of 30 minutes (241 = 30
minutes, 242 = 1 hour).

``` bash
# Install hdparm (to configure the disks) and smartmontools (SMART checks)
sudo apt install --yes hdparm smartmontools
```

Both disks are configured the same way, so the steps are grouped in a function:

``` bash
# Spin down a disk after a delay without activity
# Usage: spin_down_disk <name> <disk> <spindown_time>
spin_down_disk() (
    set -euo pipefail

    name="$1"
    disk="$2"
    spindown_time="$3"

    # Apply the delay at boot and each time the disk is connected
    sudo tee --append /etc/hdparm.conf > /dev/null << EOF

# Spin down the $name disk after a delay without activity
$disk {
    spindown_time = $spindown_time
}
EOF

    # Apply the delay now, without rebooting
    sudo hdparm -S "$spindown_time" "$disk"
)
```

Then, call the function for each disk, with its ID (see
[Add and encrypt additional disks](#add-and-encrypt-additional-disks)):

``` bash
# Spin down the storage disk after 1 hour
spin_down_disk storage /dev/disk/by-id/<storage disk ID> 242

# Spin down the backups disk after 30 minutes
spin_down_disk backups /dev/disk/by-id/<backups disk ID> 241
```

To check, `cat /etc/hdparm.conf` displays a block for each disk.

A disk only spins down if nothing accesses it during the delay. The SMART checks
are such accesses: on many disks, a SMART command restarts the delay, and on a
disk in standby, it spins the disk up. Every tool that checks SMART must then:

- skip the disks in standby;
- check less often than the longest delay (1 hour), otherwise an idle disk never
  reaches the delay.

The SMART daemon (`smartd`, installed with smartmontools) checks all the disks
every 30 minutes by default, which keeps them awake. It is configured to check
every 2 hours, and to skip the disks in standby, unless they were skipped 12
times in a row (about a day), so the disks are still checked at least once a
day:

``` bash
# Check all the disks, except the ones in standby (at most 12 times in a row),
# and report the problems to root
sudo tee /etc/smartd.conf > /dev/null << 'EOF'
DEVICESCAN -d removable -n standby,12,q -m root -M exec /usr/share/smartmontools/smartd-runner
EOF

# Check the disks every 2 hours, instead of every 30 minutes
sudo sed --in-place 's/^#\?smartd_opts=.*/smartd_opts="--interval=7200"/' /etc/default/smartmontools

# Apply the configuration
sudo systemctl restart smartmontools
```

Other tools check SMART as well:

- The front panel LEDs: their interval is set to 2 hours in the
  [next section](#front-panel-leds). They skip the disks in standby.
- The Beszel agent of the
  [monitoring](../../04-services/06-monitoring/index.md): its interval is set to
  24 hours (`BESZEL_AGENT_SMART_INTERVAL=24h`). It skips the disks in standby,
  except for its first reading of each disk after it starts (for example, after
  a reboot or an update of its container), which wakes the disk up once.

The checks of all these tools add up: two tools that each check every 2 hours
can still check a disk more often than every hour. If the disks do not spin
down, stop the tools one by one to find the one that keeps them awake (see the
[Disks spin down cheat sheet](../../../miscellaneous/03-disks-spin-down-cheat-sheet/index.md)).

To check, leave the server idle for more than 1 hour, then display the power
state of the disks. Checking the power state does not wake the disks up:

``` bash
# Display the power state of a disk ("STANDBY" once spun down)
sudo smartctl --info -n standby /dev/disk/by-id/<disk ID> | grep -i -E "power mode|standby"
```

`hdparm -C` can display `unknown` on recent disks: it does not know their light
idle states (see the
[Disks spin down cheat sheet](../../../miscellaneous/03-disks-spin-down-cheat-sheet/index.md#check-the-power-state)).

After a week, check the number of spin-ups of each disk (`Start_Stop_Count`, see
the
[Disks spin down cheat sheet](../../../miscellaneous/03-disks-spin-down-cheat-sheet/index.md#check-the-wear-of-a-disk)):
a few per day are fine. If a disk spins up dozens of times per day, find what
wakes it up, or increase its delay.

If a disk does not spin down, find what accesses it:

``` bash
# Display the processes that access the files of the storage disk
sudo apt install --yes fatrace
cd /srv/storage && sudo fatrace --current-mount
```

!!! note

    After its creation, an ext4 filesystem keeps initializing in the background
    (the `ext4lazyinit` kernel thread), which can keep a large disk busy for
    hours. The disk spins down once it is done.

    Some disks ignore the delay set by `hdparm`. For them, the
    [hd-idle](https://github.com/adelolmo/hd-idle) package (`sudo apt install
    hd-idle`) spins the disks down itself.

### Front panel LEDs

The front panel has six LEDs: power, network, and one for each of the four disk
bays. Debian does not support them out of the box: they are controlled by a chip
on the I2C bus, for which UGREEN provides no driver outside of UGOS.

The [ugreen_leds_controller](https://github.com/miskcoo/ugreen_leds_controller)
project provides a kernel module (`led-ugreen`) that exposes the LEDs in
`/sys/class/leds`, and scripts that use them:

- `ugreen-probe-leds` detects the LEDs at boot.
- `ugreen-diskiomon` blinks the LED of a disk on activity, and changes its color
  when the disk is in standby, unavailable or fails its SMART check.
- `ugreen-netdevmon` blinks the network LED on network activity.
- `ugreen-power-led` sets the color and brightness of the power LED.

!!! note

    The project is unofficial. The DXP4800 Plus is in its list of tested models.
    Another project,
    [ugreen-led-control](https://github.com/Damien91070/ugreen-led-control),
    packages it for Debian 13, but it is only tested on a DXP6800 Pro and ships
    precompiled binaries: the original project is used instead.

The kernel module is installed with DKMS, which rebuilds it automatically on
each kernel update. DKMS needs the headers of each kernel to build the module
for it: `linux-headers-amd64` always installs the headers of the latest kernel,
and `linux-headers-$(uname -r)` the ones of the running kernel.

!!! warning

    If a newer kernel was installed since the last boot (for example, by the
    automatic updates), the headers of the running kernel may no longer be
    available. Reboot first, so the latest kernel runs: `uname -r` then matches
    the newest version listed by `ls /boot/vmlinuz-*`.

``` bash
# Install the dependencies
sudo apt install --yes git dkms linux-headers-amd64 "linux-headers-$(uname -r)" i2c-tools smartmontools g++

# Download the project
git clone https://github.com/miskcoo/ugreen_leds_controller.git
cd ugreen_leds_controller

# Install the kernel module with DKMS, with the version of its dkms.conf
VERSION=$(sed -n 's/^PACKAGE_VERSION="\(.*\)"/\1/p' kmod/dkms.conf)
sudo cp -r kmod "/usr/src/led-ugreen-$VERSION"
sudo dkms install -m led-ugreen -v "$VERSION"

# Load the modules at boot, and now
sudo tee /etc/modules-load.d/ugreen-leds.conf > /dev/null << 'EOF'
i2c-dev
led-ugreen
ledtrig-oneshot
ledtrig-netdev
EOF
sudo systemctl restart systemd-modules-load.service
```

!!! warning "Secure Boot"

    With Secure Boot enabled, the kernel only loads signed modules. DKMS signs
    the module with its own key (`/var/lib/dkms/mok.pub`), which must be
    enrolled once with `sudo mokutil --import /var/lib/dkms/mok.pub`, then
    confirmed on the next boot.

To check, `sudo i2cdetect -l` lists an `SMBus I801 adapter`, and
`ls /sys/class/leds` lists `power`, `netdev`, `disk1` to `disk4`.

Then, install the scripts, their configuration and their services. The disk
activity is checked every 0.1 second by default: the two optional helpers,
written in C++, do the checks with less CPU usage than the shell scripts, which
helps the CPU to stay in its power saving states.

``` bash
# Install the scripts
sudo install --mode 0755 scripts/ugreen-{detect-disks,detect-network,diskiomon,netdevmon,netdevmon-multi,power-led,probe-leds} /usr/bin/

# Compile and install the helpers
g++ -std=c++17 -O2 scripts/blink-disk.cpp -o ugreen-blink-disk
g++ -std=c++17 -O2 scripts/check-standby.cpp -o ugreen-check-standby
sudo install --mode 0755 ugreen-blink-disk ugreen-check-standby /usr/bin/

# Install the configuration and the services
sudo install --mode 0644 scripts/ugreen-leds.conf /etc/ugreen-leds.conf
sudo install --mode 0644 scripts/systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload

# Enable and start the probing service only, which makes the LEDs available
sudo systemctl enable --now ugreen-probe-leds
```

#### Test the LEDs

Before enabling the other services, test the LEDs manually, to see how the
colors and brightness levels look on the front panel:

``` bash
# Turn all the LEDs on, in white, at full brightness
for led in power netdev disk1 disk2 disk3 disk4; do
    echo "none" | sudo tee /sys/class/leds/$led/blink_type > /dev/null
    echo "255 255 255" | sudo tee /sys/class/leds/$led/color > /dev/null
    echo 255 | sudo tee /sys/class/leds/$led/brightness > /dev/null
done

# Try the colors on an LED (red, green, blue, yellow)
echo "255 0 0" | sudo tee /sys/class/leds/disk1/color
echo "0 255 0" | sudo tee /sys/class/leds/disk1/color
echo "0 0 255" | sudo tee /sys/class/leds/disk1/color
echo "255 255 0" | sudo tee /sys/class/leds/disk1/color

# Try the brightness levels on an LED (lowest, low, full)
echo 1 | sudo tee /sys/class/leds/disk1/brightness
echo 32 | sudo tee /sys/class/leds/disk1/brightness
echo 255 | sudo tee /sys/class/leds/disk1/brightness

# Try the blinking on an LED (on and off durations, in milliseconds), then stop
echo "blink 100 100" | sudo tee /sys/class/leds/disk1/blink_type
echo "none" | sudo tee /sys/class/leds/disk1/blink_type

# Turn all the LEDs off
for led in power netdev disk1 disk2 disk3 disk4; do
    echo 0 | sudo tee /sys/class/leds/$led/brightness > /dev/null
done
```

Check in particular that the colors can still be told apart at a low brightness.
At the lowest brightness (`1`), the LEDs are barely visible and the colors are
hard to tell apart: a brightness of `32` is used in the configuration below,
which is discreet while keeping the colors distinct.

#### Configure the LEDs

The LEDs are configured to be as discreet as possible:

- The power LED is always on, at a low brightness, to show that the server is
  on, even without any disk.
- The disk LEDs are lit at a low brightness, and turn off briefly on activity.
  Their color shows the state of the disk: white when healthy, blue in standby,
  and red when the disk fails its SMART check or is unavailable.
- The network LED is lit at a low brightness while the link is up, and turns off
  briefly on activity. Its color shows the link speed.

The configuration is in `/etc/ugreen-leds.conf`. The main options are:

| Option                  | Default       | Value used    | Description                                                                         |
| ----------------------- | ------------- | ------------- | ----------------------------------------------------------------------------------- |
| `MAPPING_METHOD`        | `ata`         | `ata`         | How disks are matched to their LED (`ata`, `hctl` or `serial`).                     |
| `LED_INVERT`            | `1`           | `1`           | `1`: disk LEDs lit when idle, off on activity. `0`: the opposite.                   |
| `LED_REFRESH_INTERVAL`  | `0.1`         | `0.1`         | Seconds between two disk activity checks.                                           |
| `CHECK_SMART`           | `true`        | `true`        | Turn the LED of a disk red when its SMART check fails.                              |
| `CHECK_SMART_INTERVAL`  | `360`         | `7200`        | Seconds between two SMART checks (see [Spin down the disks](#spin-down-the-disks)). |
| `COLOR_DISK_HEALTH`     | `255 255 255` | `255 255 255` | Color of a healthy disk (RGB).                                                      |
| `COLOR_DISK_STANDBY`    | `0 0 255`     | `0 0 255`     | Color of a disk in standby (RGB).                                                   |
| `COLOR_SMART_FAIL`      | `255 0 0`     | `255 0 0`     | Color of a disk that fails its SMART check (RGB).                                   |
| `BRIGHTNESS_DISK_LEDS`  | `255`         | `32`          | Brightness of the disk LEDs (1 to 255).                                             |
| `CHECK_LINK_SPEED`      | `false`       | `true`        | Set the color of the network LED from the link speed.                               |
| `COLOR_NETDEV_LINK_*`   | (see below)   | (see below)   | Color of the network LED for each link speed (RGB).                                 |
| `BRIGHTNESS_NETDEV_LED` | `255`         | `32`          | Brightness of the network LED (1 to 255).                                           |
| `BRIGHTNESS_POWER`      | `255`         | `32`          | Brightness of the power LED (0 turns it off).                                       |

The colors of the network LED for each link speed are:

| Link speed | Option                    | Default               | Value used            |
| ---------- | ------------------------- | --------------------- | --------------------- |
| 100 Mbit/s | `COLOR_NETDEV_LINK_100`   | `0 255 0` (green)     | `255 255 0` (yellow)  |
| 1 Gbit/s   | `COLOR_NETDEV_LINK_1000`  | `0 0 255` (blue)      | `255 255 255` (white) |
| 2.5 Gbit/s | `COLOR_NETDEV_LINK_2500`  | `255 255 0` (yellow)  | `0 255 0` (green)     |
| 10 Gbit/s  | `COLOR_NETDEV_LINK_10000` | `255 255 255` (white) | `0 0 255` (blue)      |

`nic0` is a 2.5 Gbit/s interface, so the network LED is green when the link runs
at full speed.

``` bash
# Low brightness for all the LEDs, SMART checks every 2 hours (to let the disks
# spin down), and color of the network LED from the link speed
sudo sed --in-place \
    --expression 's/^BRIGHTNESS_DISK_LEDS=.*/BRIGHTNESS_DISK_LEDS="32"/' \
    --expression 's/^BRIGHTNESS_NETDEV_LED=.*/BRIGHTNESS_NETDEV_LED="32"/' \
    --expression 's/^BRIGHTNESS_POWER=.*/BRIGHTNESS_POWER=32/' \
    --expression 's/^CHECK_SMART_INTERVAL=.*/CHECK_SMART_INTERVAL=7200/' \
    --expression 's/^CHECK_LINK_SPEED=.*/CHECK_LINK_SPEED=true/' \
    --expression 's/^COLOR_NETDEV_LINK_100=.*/COLOR_NETDEV_LINK_100="255 255 0"/' \
    --expression 's/^COLOR_NETDEV_LINK_1000=.*/COLOR_NETDEV_LINK_1000="255 255 255"/' \
    --expression 's/^COLOR_NETDEV_LINK_2500=.*/COLOR_NETDEV_LINK_2500="0 255 0"/' \
    --expression 's/^COLOR_NETDEV_LINK_10000=.*/COLOR_NETDEV_LINK_10000="0 0 255"/' \
    /etc/ugreen-leds.conf

# Enable and start the services (the network LED follows `nic0`)
sudo systemctl enable --now ugreen-diskiomon ugreen-netdevmon@nic0 ugreen-power-led
```

To check, all the LEDs are dimly lit, the disk and network LEDs turn off briefly
on activity, and the network LED is green (2.5 Gbit/s link).

The disk LEDs are kept lit when idle (`LED_INVERT=1`, the default), so a red LED
(failed SMART check, or unavailable disk) is always visible. The LEDs are only a
hint, though: rely on the [monitoring](../../04-services/06-monitoring/index.md)
to be notified of disk failures.

After a change of the configuration, restart the services with
`sudo systemctl restart ugreen-diskiomon ugreen-netdevmon@nic0 ugreen-power-led`.

The helpers are used automatically when they are installed. The SMART check
skips the disks in standby, so it does not wake them up.

To check that each disk is matched to the right LED, read from one disk and
check that the LED of its bay blinks:

``` bash
# Read 2 GB from a disk (replace with its ID)
sudo dd if=/dev/disk/by-id/<disk ID> of=/dev/null bs=1M count=2000 iflag=direct
```

To update the project, run `git pull` in its directory and repeat the steps
above (they replace `/etc/ugreen-leds.conf` with the new default configuration,
then apply the settings again). If the version of the kernel module changed,
remove the previous one with
`sudo dkms remove led-ugreen/<previous version> --all`.

To control the LEDs manually, check the services or rebuild the kernel module,
see the
[Front panel LEDs cheat sheet](../../../miscellaneous/02-front-panel-leds-cheat-sheet/index.md).

??? info "Resources"

    - <https://github.com/miskcoo/ugreen_leds_controller>
    - <https://github.com/Damien91070/ugreen-led-control>
    - <https://gist.github.com/Kerryliu/c380bb6b3b69be5671105fc23e19b7e8>

<!-- Footnotes -->

[^disabled-in-the-bios]: To reduce power consumption and heat generation, as mentioned in the [BIOS/UEFI](../01-bios-uefi/index.md) section.
