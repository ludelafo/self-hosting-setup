---
icon: lucide/hard-drive
comments: true
---

# Disks spin down cheat sheet

Common commands to check and manage the spin down of the hard disks of the
server. The spin down is set up in the
[Power saving](../../03-software/03-power-saving/index.md#spin-down-the-disks)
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

# Wake a disk up by reading 1 MB directly from it (reading a file can be served
# from the memory and not reach the disk)
sudo dd if=<disk> of=/dev/null bs=1M count=1 iflag=direct

# Display the power state of a disk every 30 seconds, without waking it up
# (Ctrl+C to stop)
while true; do
    echo "$(date +%T) $(sudo hdparm -C <disk> | awk '/drive state/ {print $NF}')"
    sleep 30
done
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

# Display the processes that read or write on the disks, with their total
sudo apt install --yes iotop
sudo iotop --only --processes --accumulated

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

```bash
# Display the log of the wear counters (recorded every 6 hours)
cat /var/log/disk-wear.csv

# Report the cycles per day and the years left, with the ratings of the disks
# (start/stop cycles, then load/unload cycles)
sudo disk-wear-report 50000 600000
```

See
[Monitor the wear of the disks](../../03-software/03-power-saving/index.md#monitor-the-wear-of-the-disks)
to judge the numbers.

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

## Use hd-idle instead of the delay of the disk

Some disks ignore the delay set by `hdparm`, forget it after a spin up, or spin
down on their own a few seconds after an access. For them,
[hd-idle](https://github.com/adelolmo/hd-idle) watches the accesses to the disks
and spins them down itself. Use only one of the two for a disk: disable its
delay first.

```bash
# Disable the delay of the disk (and remove its block from /etc/hdparm.conf)
sudo hdparm -S 0 <disk>

# Install hd-idle
sudo apt install --yes hd-idle

# Check the options of the installed version (the way to name a disk with -a
# changes from one version to another)
hd-idle -h
```

Then, in `/etc/default/hd-idle`, spin down only the given disks (`-i 0` first
disables the spin down for all the other disks), with the ATA command, and log
the spin downs and spin ups:

```bash
START_HD_IDLE=true
HD_IDLE_OPTS="-i 0 -a <disk> -i 3600 -c ata -l /var/log/hd-idle.log"
```

```bash
# Enable and start hd-idle, then follow its log
sudo systemctl enable --now hd-idle
tail -f /var/log/hd-idle.log
```

## Troubleshooting

| Symptom                                                    | Likely cause                                                        | Action                                                                                                                       |
| ---------------------------------------------------------- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `hdparm -y` works, but the disk never spins down on its own | The APM level does not allow it, or something accesses the disk.     | Check the APM level (`sudo hdparm -B <disk>`, set 127 if 128 to 254), then [find what wakes the disk up](#find-what-wakes-a-disk-up). |
| The disk spins down a few seconds after an access          | Another tool spins it down, or the disk manages it on its own.      | Look for other tools (`ps aux \| grep -E 'hd-idle\|hdparm'`, `grep -ri hdparm /etc /lib/udev`), test with `sudo hdparm -S 0 <disk>`. |
| The delay is lost after a spin up or a reboot              | The disk resets its settings.                                       | Check `/etc/hdparm.conf`, or use [hd-idle](#use-hd-idle-instead-of-the-delay-of-the-disk).                                  |
| The disk wakes up every few minutes                        | SMART checks, applications, file shares.                            | [Find what wakes the disk up](#find-what-wakes-a-disk-up).                                                                   |
| The disk is in standby right after a read                  | The read was served from the memory (page cache).                   | Read with `dd ... iflag=direct` (see [Spin down a disk](#spin-down-a-disk)).                                                 |
| `hdparm -I` does not show `Power Management feature set`   | The disk or the controller does not support it.                     | The disk cannot be spun down by Linux.                                                                                       |
| `Load_Cycle_Count` grows by hundreds per day               | The APM level is too aggressive: the disk parks its heads very often. | Raise the APM level (128 or higher) and use [hd-idle](#use-hd-idle-instead-of-the-delay-of-the-disk).                       |

## Undo the spin down

```bash
# Disable the delay of a disk until the next boot
sudo hdparm -S 0 <disk>

# Remove the block of the disk from the configuration applied at boot
sudoedit /etc/hdparm.conf

# Stop hd-idle, if used
sudo systemctl disable --now hd-idle
```
