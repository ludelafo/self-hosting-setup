---
icon: lucide/key-round
comments: true
---

# Unlocking the disks on boot

The system disk of the NAS is encrypted and asks for its passphrase on every
boot. To unlock it automatically, a [Tang server](#install-the-tang-server) runs
on a Raspberry Pi 3b with Alpine Linux, and [Clevis](#clevis) asks it for the
key when the NAS boots.

## Alpine Linux

The Raspberry Pi runs [Alpine Linux](https://www.alpinelinux.org/). It is a
lightweight and security-oriented Linux distribution that is well-suited for
embedded systems and low-resource devices.

Alpine Linux is less familiar than Debian, but this server is more a "set and
forget" type of server: it needs much less management than the NAS server.

### Installation

Alpine Linux runs in diskless mode on the Raspberry Pi: the system runs from RAM
and its configuration is saved to the microSD card with LBU (Alpine Local
Backup). This reduces the writes to the microSD card, which wear it out.

The Raspberry Pi has no screen and no keyboard. To install Alpine Linux without
them, a
[headless bootstrap overlay](https://github.com/macmpi/alpine-linux-headless-bootstrap)
is used: on the first boot, it connects the Raspberry Pi to the Wi-Fi and starts
an SSH server.

#### Prepare the microSD card

These steps are run on another computer, with the microSD card inserted. First,
identify the microSD card, here `/dev/sdb`:

``` bash
# List all disks to identify the microSD card
sudo fdisk --list
```

``` text
Disk /dev/sdb: 7.22 GiB, 7750025216 bytes, 15136768 sectors
Disk model: TS4 Card Reader
Units: sectors of 1 * 512 = 512 bytes
Sector size (logical/physical): 512 bytes / 512 bytes
I/O size (minimum/optimal): 512 bytes / 512 bytes
Disklabel type: dos
Disk identifier: 0xf2b2a287
```

!!! danger

    The following commands **erase the microSD card**. Make sure `/dev/sdb` is the microSD card before running them.

Unmount all its partitions and create a new partition table, with a 4 GiB FAT32
partition for Alpine Linux:

``` bash
# Unmount all the partitions of the microSD card
sudo umount --quiet /dev/sdb?*

# Start fdisk on the microSD card
sudo fdisk /dev/sdb
```

In `fdisk`, enter the following commands:

| Command  | Action                                         |
| -------- | ---------------------------------------------- |
| `o`      | Create a new empty MBR (DOS) partition table   |
| `n`      | Add a new partition                            |
| `p`      | Set the new partition as a primary partition   |
| `1`      | Set the partition number (default)             |
| `2048`   | Set the first sector (default)                 |
| `+4096M` | Set the last sector, for a size of 4096 MiB    |
| `t`      | Change the partition type                      |
| `0c`     | Select the partition type `W95 FAT32 (LBA)`    |
| `p`      | Print the partition table                      |
| `w`      | Write the partition table to the disk and exit |

``` text
Command (m for help): p
Disk /dev/sdb: 7.22 GiB, 7750025216 bytes, 15136768 sectors
Disk model: TS4 Card Reader
Units: sectors of 1 * 512 = 512 bytes
Sector size (logical/physical): 512 bytes / 512 bytes
I/O size (minimum/optimal): 512 bytes / 512 bytes
Disklabel type: dos
Disk identifier: 0x3fefab78

Device     Boot Start     End Sectors Size Id Type
/dev/sdb1        2048 8390655 8388608   4G  c W95 FAT32 (LBA)
```

Then, format the partition:

``` bash
# Format the root partition
sudo mkfs.msdos -F32 -n root /dev/sdb1
```

#### Extract Alpine Linux

Download the Alpine Linux image for the Raspberry Pi and extract it to the
partition, with the headless bootstrap overlay and the Wi-Fi configuration:

``` bash
# Log in as root
sudo su

# Move to a temporary directory
cd /tmp

# Download Alpine Linux (https://alpinelinux.org/downloads/)
wget https://dl-cdn.alpinelinux.org/alpine/v3.23/releases/aarch64/alpine-rpi-3.23.3-aarch64.tar.gz --output-document alpine-rpi.tar.gz

# Mount the root partition
mount /dev/sdb1 /media

# Extract Alpine Linux to the root partition
tar --extract --file alpine-rpi.tar.gz --directory /media

# Download the headless bootstrap overlay
wget https://github.com/macmpi/alpine-linux-headless-bootstrap/raw/a1320e476585e86a5ddfc3a81311f839d0cd3f93/headless.apkovl.tar.gz --output-document /media/headless.apkovl.tar.gz

# Create the Wi-Fi configuration (replace the SSID and the passphrase)
wpa_passphrase "<SSID>" "<passphrase>" > /media/wpa_supplicant.conf

# Remove the clear passphrase from the Wi-Fi configuration
sed -i '/#psk="/d' /media/wpa_supplicant.conf

# Set the static IP address of the Wi-Fi interface
tee /media/interfaces > /dev/null << 'EOF'
auto lo
iface lo inet loopback

auto wlan0
iface wlan0 inet static
   address 192.168.1.254
   netmask 255.255.255.0
   gateway 192.168.1.1
EOF

# Unmount the root partition
umount /dev/sdb1

# Log out of root
exit
```

#### First boot

Insert the microSD card in the Raspberry Pi and start it. The headless bootstrap
overlay connects it to the Wi-Fi with the static IP address `192.168.1.254` and
starts an SSH server. Log in to it as `root`:

``` bash
ssh root@192.168.1.254
```

### Configuration

!!! warning

    In diskless mode, every change is lost at reboot, unless it is saved with `lbu commit`. The `/etc` directory is saved by default, other paths must be added with `lbu include <path>`.

#### Set up Alpine Linux

Alpine Linux is configured with `setup-alpine`. It sets the keyboard, the
hostname, the network, the DNS servers, the timezone, the repositories, the SSH
server and an `alpine` user that can use `doas` (the Alpine Linux equivalent of
`sudo`).

The DNS servers are public ones ([Quad9](https://quad9.net/)), not AdGuard Home:
the Raspberry Pi runs the Tang server used to unlock the NAS at boot, so it must
not depend on the NAS.

The configuration can be given with an answer file or entered with each setup
command:

=== "With an answer file"

    ``` bash
    # Create the answer file
    cat > /tmp/answers << 'EOF'
    # Set up keyboard
    KEYMAPOPTS="us us"

    # Set up LBU
    LBUOPTS="mmcblk0p1"

    # Set up hostname
    HOSTNAMEOPTS=raspberry.m3w.ch

    # Set up network
    INTERFACESOPTS="auto lo
    iface lo inet loopback

    auto wlan0
    iface wlan0 inet static
       address 192.168.1.254
       netmask 255.255.255.0
       gateway 192.168.1.1
    "

    # Set up DNS
    DNSOPTS="-d m3w.ch 9.9.9.9 149.112.112.112"

    # Set up HTTP/FTP proxy
    PROXYOPTS=none

    # Set up disk
    DISKOPTS=none

    # Set up timezone
    TIMEZONEOPTS="-i UTC"

    # Set up NTP
    NTPOPTS="busybox"

    # Set up repositories
    APKREPOSOPTS="-c -1"

    # Set up user
    USEROPTS="-a -k https://github.com/ludelafo.keys alpine"

    # Set up SSH
    SSHDOPTS="openssh"

    # Set up APK cache
    APKCACHEOPTS="/media/LABEL=root/cache"
    EOF

    # Set up Alpine Linux with the answer file
    setup-alpine -f /tmp/answers
    ```

=== "With each setup command"

    ``` bash
    # Set up keyboard
    setup-keymap us us

    # Set up hostname
    setup-hostname raspberry.m3w.ch

    # Set up LBU
    setup-lbu mmcblk0p1
    lbu commit

    # Set up network (Wi-Fi on wlan0, IP 192.168.1.254, netmask 255.255.255.0, gateway 192.168.1.1)
    setup-interfaces -r

    # Set up DNS
    setup-dns -d m3w.ch 9.9.9.9 149.112.112.112

    # Set up timezone
    setup-timezone -i UTC

    # Set up NTP
    setup-ntp busybox

    # Set up APK repositories
    setup-apkrepos -c -1

    # Set up APK cache
    setup-apkcache /media/mmcblk0p1/cache

    # Set up SSH
    setup-sshd openssh

    # Set up the `alpine` user with the SSH keys of the GitHub account
    setup-user -a -k https://github.com/ludelafo.keys alpine
    ```

Then, finish the setup, remove the headless bootstrap overlay and reboot:

``` bash
# Update the packages
apk update
apk upgrade

# Save the home of the `alpine` user
lbu include /home/alpine

# Set the password of the `alpine` user
passwd alpine

# Disable the `root` login
passwd -l root

# Remove the headless bootstrap overlay
mount -o remount,rw /media/mmcblk0p1
rm /media/mmcblk0p1/headless.apkovl.tar.gz
rm /media/mmcblk0p1/interfaces
rm /media/mmcblk0p1/wpa_supplicant.conf

# Save the changes and reboot
lbu commit -d
reboot
```

From now on, log in as `alpine` with SSH:

``` bash
ssh alpine@192.168.1.254
```

#### Configure the system

Install a few utilities and configure the hosts and the DNS servers:

``` bash
# Install the utilities
doas apk add ncdu vim

# Add the hostname to /etc/hosts
doas sed -i '/^127\.0\.1\.1/d' /etc/hosts
echo "127.0.1.1 raspberry.m3w.ch raspberry" | doas tee -a /etc/hosts

# Use public DNS servers (independent of the NAS)
doas tee /etc/resolv.conf > /dev/null << 'EOF'
domain m3w.ch
nameserver 9.9.9.9
nameserver 149.112.112.112
EOF
```

The swap partition of the microSD card is enabled at boot:

``` bash
# Enable the swap partition
echo "UUID=091eaa6e-ab8e-4abd-9d87-f8513c451217 none swap defaults 0 0" | doas tee -a /etc/fstab
doas rc-update add swap

# Save the changes
doas lbu commit
```

To check, after a reboot, `free` displays the swap.

#### Install the Tang server

The Tang server is used to unlock the system disk of the NAS at boot (see
[Clevis](#clevis)). It is only available in the `testing` repository of Alpine
Linux (edge).

``` bash
# Add the testing repository
echo "@testing http://dl-cdn.alpinelinux.org/alpine/edge/testing" | doas tee -a /etc/apk/repositories

# Install Tang
doas apk add tang@testing

# Listen on all network interfaces, on port 8080
doas tee /etc/conf.d/tang > /dev/null << 'EOF'
# Tang server configuration

# Listen on all network interfaces
tang_address="0.0.0.0"

# Use default port
tang_port="8080"
EOF

# Enable and start Tang
doas rc-update add tang
doas service tang start

# Save the Tang keys and the changes
doas lbu include /var/lib/tang
doas lbu commit
```

To check, `tang-show-keys 8080` displays the keys.

#### Install the Beszel agent

The Beszel agent sends the metrics of the Raspberry Pi to the Beszel Hub
(<https://beszel.m3w.ch>). Add a new system in the Hub to get the key and the
token of the agent.

``` bash
# Install the Beszel agent
doas apk add beszel-agent

# Create its data directory
doas mkdir /var/lib/beszel-agent
doas chown beszel-agent:beszel-agent /var/lib/beszel-agent

# Create the service
doas tee /etc/init.d/beszel-agent > /dev/null << 'EOF'
#!/sbin/openrc-run

name="beszel-agent"
description="Beszel Agent Service"
command="/usr/bin/beszel-agent"
command_user="beszel-agent"
command_background="yes"
pidfile="/run/${RC_SVCNAME}.pid"
output_log="/var/log/beszel-agent/beszel-agent.log"
error_log="/var/log/beszel-agent/beszel-agent.err"

start_pre() {
    checkpath -f -p -m 0644 -o beszel-agent:beszel-agent "$output_log" "$error_log"
    checkpath --directory -o beszel-agent:beszel-agent ${pidfile%/*}

    export PORT="$PORT"
    export KEY="$KEY"
    export HUB_URL="$HUB_URL"
    export TOKEN="$TOKEN"
    export EXCLUDE_SMART="$EXCLUDE_SMART"
    export DISABLE_SSH="$DISABLE_SSH"
}

depend() {
    need net
    after firewall
}
EOF
doas chmod 0755 /etc/init.d/beszel-agent

# Configure the service (replace the key and the token with the ones of the Hub)
doas tee /etc/conf.d/beszel-agent > /dev/null << 'EOF'
# URL of the Hub.
HUB_URL="https://beszel.m3w.ch"

# Public SSH key(s) to use for authentication. Provided in Hub.
KEY="<key>"

# WebSocket registration token. Provided in Hub.
TOKEN="<token>"

# Exclude S.M.A.R.T. devices from being monitored.
EXCLUDE_SMART=true

# Disable the SSH server completely (WebSocket connection only).
DISABLE_SSH=true
EOF

# Enable and start the Beszel agent
doas rc-update add beszel-agent
doas service beszel-agent start

# Save the changes
doas lbu include /var/lib/beszel-agent
doas lbu commit
```

To check, the Raspberry Pi is displayed as up in Beszel.

#### Improve the Wi-Fi stability

The roaming and power-saving features of the Wi-Fi driver of the Raspberry Pi
can drop the connection. Disable them:

``` bash
# Disable the roaming and power-saving features of the Wi-Fi driver
echo "options brcmfmac roamoff=1 feature_disable=0x282000" | doas tee /etc/modprobe.d/brcmfmac.conf

# Save the changes
doas lbu commit
```

The change is applied at the next reboot.

#### Install the watchdog

The watchdog reboots the Raspberry Pi when it hangs, or when the router
(`192.168.1.1`) cannot be reached on the Wi-Fi anymore.

``` bash
# Install the watchdog
doas apk add watchdog

# Configure the watchdog
doas tee /etc/conf.d/watchdog > /dev/null << 'EOF'
WATCHDOG_DEV="/dev/watchdog"
EOF

doas tee /etc/watchdog.conf > /dev/null << 'EOF'
watchdog-device = /dev/watchdog
watchdog-timeout = 60
realtime = yes
priority = 1
ping = 192.168.1.1
ping-count = 3
interface = wlan0
EOF

# Enable and start the watchdog
doas rc-update add watchdog
doas service watchdog start

# Save the changes
doas lbu commit
```

To check, `doas service watchdog status` displays `started`.

??? info "Resources"

    - <https://wiki.alpinelinux.org/wiki/Installation_on_a_headless_host>
    - <https://wiki.alpinelinux.org/wiki/OpenRC>
    - <https://wiki.alpinelinux.org/wiki/Repositories#Edge>
    - <https://gitlab.alpinelinux.org/alpine/aports/-/tree/master/community/beszel>
    - <https://github.com/raspberrypi/bookworm-feedback/issues/220>
    - <https://github.com/raspberrypi/trixie-feedback/issues/25>
    - <https://www.dzombak.com/blog/2023/12/maintaining-a-solid-wifi-connection-on-raspberry-pi/>
    - <https://www.dzombak.com/blog/2023/12/mitigating-hardware-firmware-driver-instability-on-the-raspberry-pi/>

## Clevis

The additional disks are unlocked at boot with their key files, as soon as the
system disk is unlocked. The system disk, however, asks for its passphrase on
every boot, which is not convenient for a server without a screen.

To unlock it automatically, [Clevis](https://github.com/latchset/clevis) and
[Tang](https://github.com/latchset/tang) are used. The
[Tang server](#install-the-tang-server) runs on the Raspberry Pi
(`192.168.1.254`). At boot, Clevis asks the Tang server for the key of the
system disk: the disk is only unlocked automatically when the server is on the
local network. If the server is stolen, it cannot reach the Tang server and the
passphrase is needed.

Clevis needs the network before the system disk is unlocked, so the network must
be configured in the initramfs too:

``` bash
# Configure the network at boot, before the system disk is unlocked
sudo sed --in-place 's/^GRUB_CMDLINE_LINUX=.*/GRUB_CMDLINE_LINUX="ifname=nic0:6c:1f:f7:56:2f:72 ip=192.168.1.2::192.168.1.1:255.255.255.0:nas:nic0:none:192.168.1.2"/' /etc/default/grub
```

Then, install Clevis and bind the system disk to the Tang server:

``` bash
# Install Clevis
sudo apt install --yes clevis clevis-luks clevis-initramfs

# Bind the system disk to the Tang server
sudo clevis luks bind -d /dev/nvme0n1p3 tang '{"url": "http://192.168.1.254:8080"}'
```

Clevis displays the key advertised by the Tang server and asks to trust it. To
make sure it is the right one, compare it with the output of the following
command on the Raspberry Pi:

``` bash
tang-show-keys 8080
```

Finally, apply the boot configuration and reboot:

``` bash
# Apply the GRUB configuration (network at boot)
sudo update-grub

# Apply the network, disks and Clevis configuration to the initramfs
sudo update-initramfs -u -k all

# Reboot
sudo reboot
```

To check, the server boots without asking for the passphrase, `ip address`
displays `nic0` with `192.168.1.2`, and the disks are mounted (`lsblk --fs`).

To list, test or remove the Clevis bindings, see the
[LUKS and Clevis cheat sheet](../../06-miscellaneous/01-luks-and-clevis-cheat-sheet/index.md).

??? info "Resources"

    - <https://github.com/latchset/clevis>
    - <https://github.com/latchset/tang>
    - <https://www.ogselfhosting.com/index.php/2023/12/25/tang-clevis-for-a-luks-encrypted-debian-server/>
    - <https://blog.haschek.at/2020/the-encrypted-homelab.html>
    - <https://manpages.debian.org/trixie/initramfs-tools-core/initramfs-tools.7.en.html>
    - <https://www.kernel.org/doc/Documentation/filesystems/nfs/nfsroot.txt>
