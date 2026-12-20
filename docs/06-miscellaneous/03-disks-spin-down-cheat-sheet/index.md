---
icon: lucide/hard-drive
comments: true
---

# Disks spin down cheat sheet

Common commands to check and manage the spin down of the hard disks of the
server. The spin down is set up in the
[Power saving](../../03-software/03-power-saving/index.md#spin-down-the-disks)
page.

In the commands below, `<disk>` is the path of the disk in `/dev/disk/by-id/`
(see [Storage](../../02-hardware/02-storage/index.md)):

| Disk    | Path                                                        |
| ------- | ----------------------------------------------------------- |
| Storage | `/dev/disk/by-id/ata-WDC_WUH721818ALE6L4_3FGALXET`          |
| Backups | `/dev/disk/by-id/ata-WDC_WD2003FYYS-18W0B0_WD-WCAY00334366` |

and `<sdX>` its name given by Linux (for example, `sda`), as displayed by
`basename "$(readlink -f <disk>)"`.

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

# Display the APM level of a disk (expected: 254, see the Power saving page)
sudo hdparm -B <disk>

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

## Manage hd-idle

```bash
# Display the status and the options of hd-idle
systemctl status hd-idle
cat /etc/default/hd-idle

# Display the spin downs and spin ups of the disks (a spinup line is an access)
journalctl --unit hd-idle --since today

# Display the spin cycles, with how long each disk was running and stopped (a
# line is written at each spin up)
cat /var/log/hd-idle.log

# Restart hd-idle after a change of its options
sudo systemctl restart hd-idle

# Test a short delay of 5 minutes for a disk (Ctrl+C to stop, then start the
# service again)
sudo systemctl stop hd-idle
sudo hd-idle -i 0 -c ata -a <disk> -i 300
sudo systemctl start hd-idle
```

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

## Use the delay of the disk instead of hd-idle

The disks also have their own spin down delay, set with `hdparm -S`. It needs no
service, but depends on the disk: some ignore it, forget it, or need an APM
level of 127 or lower, which can make them spin down or park their heads very
often. SMART checks also restart it on many disks. Use only one of the two for a
disk: remove it from `/etc/default/hd-idle` first.

```bash
# Set the spin down delay of a disk until the next boot (0 = never, 1 to 240 =
# multiples of 5 seconds, 241 to 251 = multiples of 30 minutes: 241 = 30
# minutes, 242 = 1 hour)
sudo hdparm -S 241 <disk>

# Allow the disk to spin down on its own, if its own delay is ignored (until
# the next boot)
sudo hdparm -B 127 <disk>
```

To apply them at boot and each time the disk appears, add a block for the disk
to `/etc/hdparm.conf`:

```text
<disk> {
    apm = 127
    spindown_time = 241
}
```

## Troubleshooting

| Symptom | Likely cause | Action |
| --- | --- | --- |
| hd-idle never logs `spindown` for a disk | The path of the disk is wrong, or something accesses the disk. | Check the options (`systemctl status hd-idle`), then [find what wakes the disk up](#find-what-wakes-a-disk-up). |
| hd-idle logs `spindown`, but the disk keeps spinning | The disk does not accept the command. | Check that the options contain `-c ata`, and that `sudo hdparm -y <disk>` spins the disk down. |
| The disk spins down a few seconds after an access | A leftover test delay or APM level, another tool, or the disk itself. | See [Find what spins the disks down too early](../../03-software/03-power-saving/index.md#find-what-spins-the-disks-down-too-early). |
| The disk wakes up every few minutes | Applications, file shares, SMART checks of the disk in standby. | [Find what wakes the disk up](#find-what-wakes-a-disk-up). |
| The disk keeps spinning after a SMART check woke it up | hd-idle only spins a disk down after a read or a write. | Expected: the disk spins down after its next access. |
| The disk is in standby right after a read | The read was served from the memory (page cache). | Read with `dd ... iflag=direct` (see [Spin down a disk](#spin-down-a-disk)). |
| `hdparm -I` does not show `Power Management feature set` | The disk or the controller does not support it. | The disk cannot be spun down by Linux. |
| `Load_Cycle_Count` grows by hundreds per day | The APM level is too aggressive: the disk parks its heads very often. | Set the APM level back to 254 (`sudo hdparm -B 254 <disk>`), and remove any `apm` line from `/etc/hdparm.conf`. |

## Undo the spin down

```bash
# Stop spinning down a disk: remove its `-a <disk> -i <seconds>` options, then
# restart hd-idle
sudoedit /etc/default/hd-idle
sudo systemctl restart hd-idle

# Stop spinning down all the disks
sudo systemctl disable --now hd-idle
```
