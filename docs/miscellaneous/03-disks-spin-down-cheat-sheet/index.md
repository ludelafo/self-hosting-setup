---
icon: lucide/hard-drive
---

# Disks spin down cheat sheet

Common commands to check and manage the spin down of the hard disks of the
server. The spin down is set up in the
[Operating system](../../simple-setup/03-software/02-operating-system/index.md#spin-down-the-disks)
page.

In the commands below, `<disk>` is the disk, for example
`/dev/disk/by-id/<disk ID>`, and `<sdX>` its name given by Linux (for example,
`sda`, as displayed by `lsblk`).

## Check the power state

None of these commands wakes a disk up.

```bash
# Display the power state of a disk ("STANDBY" once spun down, otherwise
# "ACTIVE or IDLE" or a light idle state such as "IDLE_A")
sudo smartctl --info -n standby <disk> | grep -i -E "power mode|standby"

# Display the power state of all the hard disks
for disk in /dev/disk/by-id/ata-*; do
    [[ "$disk" == *-part* ]] && continue
    echo "$disk: $(sudo smartctl --info -n standby "$disk" | grep -i -E "power mode|standby")"
done
```

!!! note

    `hdparm -C <disk>` also displays the power state, but only knows
    `active/idle` and `standby`. Recent disks have light idle states (`IDLE_A`,
    `IDLE_B`, `IDLE_C`, part of the Extended Power Conditions (EPC) feature),
    which `hdparm` displays as `unknown`. The disk still spins in these states.

The front panel LED of a disk in standby is blue (see the
[Front panel LEDs cheat sheet](../02-front-panel-leds-cheat-sheet/index.md)).

## Spin down a disk

```bash
# Spin down a disk now
sudo hdparm -y <disk>

# Set the spin down delay of a disk until the next boot (0 = never, 1 to 240 =
# multiples of 5 seconds, 241 to 251 = multiples of 30 minutes: 241 = 30
# minutes, 242 = 1 hour)
sudo hdparm -S 241 <disk>

# Display the spin down delays applied at boot
cat /etc/hdparm.conf
```

!!! warning

    Each spin up wears the disk a little. Do not spin the disks down more often
    than needed: the delays used (1 hour for the storage disk, 30 minutes for
    the backups disk) avoid spinning a disk up and down during a period of use.

## Find what wakes a disk up

```bash
# Display the processes that access the files of a disk (run from its mount
# point, then wait for the disk to wake up)
cd /srv/storage && sudo fatrace --current-mount --timestamp

# Display the number of reads and writes of a disk every minute: if the numbers
# change, something accesses the disk
watch --interval 60 "awk '{print \"reads:\", \$1, \"writes:\", \$5}' /sys/block/<sdX>/stat"

# Display the SMART checks of the SMART daemon (skipped disks in standby
# included)
journalctl --unit smartmontools --since today

# Display the SMART checks of the Beszel agent (in standby, skipped or woken up)
docker logs beszel-agent 2>&1 | grep -i smartctl

# Stop a tool for an hour to check whether it keeps the disks awake
sudo systemctl stop smartmontools          # SMART daemon
sudo systemctl stop ugreen-diskiomon       # front panel LEDs
docker stop beszel-agent                   # Beszel agent

# Start the tools again afterwards
sudo systemctl start smartmontools ugreen-diskiomon
docker start beszel-agent
```

## Check the wear of a disk

```bash
# Display the number of spin ups (Start_Stop_Count) and head parkings
# (Load_Cycle_Count) of a disk, without waking it up
sudo smartctl --attributes -n standby <disk> | grep -E 'Start_Stop_Count|Load_Cycle_Count|Power_On_Hours'
```

Compare the values from one day to the next: a few spin ups per day are fine,
dozens per day mean the disk is woken up too often.

## Manage the SMART daemon

```bash
# Display the status and the configuration of the SMART daemon
systemctl status smartmontools
cat /etc/smartd.conf
grep smartd_opts /etc/default/smartmontools

# Restart the SMART daemon after a change of its configuration
sudo systemctl restart smartmontools

# Run a SMART check of a disk now (wakes it up)
sudo smartctl --health <disk>
```
