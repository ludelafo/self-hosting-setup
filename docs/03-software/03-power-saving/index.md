---
icon: lucide/plug-zap
comments: true
---

# Power saving

The server runs 24/7, so every watt saved at idle counts. This page enables the
power saving features of the hardware, checks that they are active, spins down
the hard disks when they are not used, monitors the wear it causes, and measures
the result.

!!! tip

    The following resource was helpful for this topic: [Reddit - Trying to modify BIOS to lower power consumption](https://www.reddit.com/r/UgreenNASync/comments/1e83h8l/trying_to_modify_bios_to_lower_power_consumption/).

## Enable power saving features

The following settings are recommended to enable power saving features in the
BIOS/UEFI settings (see
[Access the BIOS/UEFI](../01-bios-uefi/index.md#access-the-biosuefi) and
[Enable advanced options](../01-bios-uefi/index.md#enable-advanced-options)):

!!! note

    Measured with a watt-meter, enabling these settings reduces the power consumption of the server by a few watts:

    - Before: TODO.
    - After: TODO.

    You can tick the checkbox(es) to follow your own progress if you are configuring the same server.

- [ ] `Advanced` > `Power Settings` > `Deep S5(Eup)` : `[Enabled]`.
- [ ] `Advanced` > `RC ACPI Settings` > `Native ASPM` : `[Auto]`.
- [ ] `Advanced` > `Power & Performance` > `CPU - Power Management Control` >
  `C states` : `[Enabled]`.
- [ ] `Advanced` > `Power & Performance` > `CPU - Power Management Control` >
  `Package C State Limit` : `[Auto]`.
- [ ] `Advanced` > `Power Settings` > `Enable ACPI Auto Configuration` :
  `[Enabled]`.
- [ ] `Advanced` > `PCI Subsystem Settings` > `PCI Express Settings` >
  `ASPM Support` : `[Auto]`.
- [ ] `Chipset` > `eMMC 5.1 Controller` : `[Enabled]`.
- [ ] `Chipset` > `M2-KEYM1` : `[Disabled]`.
- [ ] `Chipset` > `M2-KEYM2` : `[Enabled]`.
- [ ] `Chipset` > `M2-KEYM3` : `[Disabled]`.
- [ ] `Chipset` > `Onboard Lan 2` : `[Disabled]`.
- [ ] `Chipset` > `Front USB Type-c` : `[Enabled]`.
- [ ] `Chipset` > `Front USB 3.0` : `[Enabled]`.
- [ ] `Chipset` > `Rear USB 3.0` : `[Disabled]`.
- [ ] `Chipset` > `Rear USB 2.0-1` : `[Disabled]`.
- [ ] `Chipset` > `Rear USB 2.0-2` : `[Disabled]`.
- [ ] `Chipset` > `WIFI` : `[Disabled]`.
- [ ] `Chipset` > `Bluetooth` : `[Disabled]`.
- [ ] `Chipset` > `System Agent (SA) Configuration` >
  `PCI Express Configuration` > `PCI Express Root Port 1` > `ASPM`:
  `[L0sL1]`.
- [ ] `Chipset` > `System Agent (SA) Configuration` >
  `PCI Express Configuration` > `PCI Express Root Port 2` > `ASPM`:
  `[L0sL1]`.
- [ ] `Chipset` > `System Agent (SA) Configuration` >
  `PCI Express Configuration` > `PCI Express Root Port 3` > `ASPM`:
  `[L0sL1]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 1` > `ASPM`: `[Auto]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 1` > `L1 Substates`: `[L1.1 & L1.2]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 5` > `ASPM`: `[Auto]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 5` > `L1 Substates`: `[L1.1 & L1.2]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 9` > `ASPM`: `[Auto]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 9` > `L1 Substates`: `[L1.1 & L1.2]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 11` > `ASPM`: `[Auto]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 11` > `L1 Substates`: `[L1.1 & L1.2]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 12` > `ASPM`: `[Auto]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port 12` > `L1 Substates`: `[L1.1 & L1.2]`.

## Check the power saving features

Once the operating system is installed, the following steps check that the
power saving features enabled in the BIOS/UEFI are active.
They only read the current state and do not change anything.

Install the required tools:

``` bash
sudo apt install --yes nvme-cli pciutils powertop
```

### Check that Linux can manage ASPM

Active State Power Management (ASPM) puts the PCI Express links to sleep when
they are idle. Check that the BIOS/UEFI lets Linux manage it:

``` bash
sudo dmesg | grep -iE 'aspm|_osc'
```

The `OS now controls` line must contain `PCIeCapability`, and there must be no
line saying `FADT indicates ASPM is unsupported`.

### Check that ASPM is enabled

``` bash
sudo lspci -vvv | grep -E '^[0-9a-f]{2}:|LnkCap:|LnkCtl:|L1SubCtl1:'
```

- `LnkCap` shows what the device supports.
- `LnkCtl` shows what is enabled.
- `L1SubCtl1` shows which L1 substates (deeper sleep states) are enabled, marked
  with a `+`.

ASPM must be supported by both ends of a link: the root port (`00:1c.x` and
`00:1d.x`) and the device behind it. On this server, the expected results are:

| Device                   | `LnkCtl`              | ASPM L1 substates |
| ------------------------ | --------------------- | ----------------- |
| Phison NVMe SSD          | `ASPM L1 Enabled`     | L1.1 and L1.2     |
| ASMedia ASM1164 (SATA)   | `ASPM L0s L1 Enabled` | Not supported     |
| Intel I226-V (2.5 GbE)   | `ASPM L1 Enabled`     | L1.1 only         |
| Aquantia AQC113 (10 GbE) | `ASPM Disabled`       | No effect         |

If a root port shows `ASPM not supported` in `LnkCap`, its `ASPM` setting is
disabled in the BIOS/UEFI.

!!! note

    The AQC113 network controller reports `ASPM not supported`, so its link stays active whatever the BIOS/UEFI settings are.

### Check the power management of the SATA links

Like the PCI Express links, the SATA links between the controller and the hard
disks can go to a low-power state when they are idle. Display the policy of each
link:

``` bash
cat /sys/class/scsi_host/host*/link_power_management_policy
```

| Policy                | Effect                                                                                                                |
| --------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `max_performance`     | The links never go to a low-power state.                                                                              |
| `medium_power`        | The controller puts the links to a low-power state when they are idle.                                                |
| `med_power_with_dipm` | Same, and the disks can request it as well (Device Initiated Power Management, DIPM). This is the recommended policy. |
| `min_power`           | The deepest low-power state, which some controllers and disks do not handle well.                                     |

If the policy is not `med_power_with_dipm`, apply it now and at each boot:

``` bash
# Apply the policy now
echo med_power_with_dipm | sudo tee /sys/class/scsi_host/host*/link_power_management_policy

# Apply the policy at each boot
sudo tee /etc/udev/rules.d/60-sata-link-power.rules > /dev/null << 'EOF'
ACTION=="add", SUBSYSTEM=="scsi_host", KERNEL=="host*", ATTR{link_power_management_policy}="med_power_with_dipm"
EOF
```

!!! warning

    Some SATA controllers handle the low-power states badly. If a disk disappears or the logs show link errors (`sudo dmesg | grep -i ata`), delete the udev rule and set the policy back to `max_performance`.

### Check the power states of the NVMe SSD

The NVMe SSD (the system disk) manages its power on its own: with Autonomous
Power State Transition (APST), it switches to lower power states after a short
time without activity. Linux enables APST by default. Check that it is enabled:

``` bash
# List the power states of the SSD, from the highest to the lowest power
sudo nvme id-ctrl /dev/nvme0 | grep -E '^ps '

# Display whether APST is enabled (expected: "Enabled")
sudo nvme get-feature /dev/nvme0 --feature-id 0x0c --human-readable | grep -i 'APSTE'
```

If APST is disabled, check the maximum latency that Linux accepts to leave a
power state (`0` disables APST, the default is `100000`):

``` bash
cat /sys/module/nvme_core/parameters/default_ps_max_latency_us
```

### Check that the processor reaches deep sleep states

Leave the server idle for a few minutes, then run:

``` bash
sudo powertop
```

In the `Idle stats` tab, look at the package (`Pkg`) column. The server should
spend most of its idle time in `C6` or deeper. If it stays in `C2` or `C3`, a
device is keeping the processor awake.

## Spin down the disks

The hard disks spin down when they are not used, which saves a few watts per
disk and reduces their noise and heat. The system disk (NVMe SSD) manages its
power on its own (see
[Check the power states of the NVMe SSD](#check-the-power-states-of-the-nvme-ssd)).

Spinning down has a cost: the first access to a disk in standby waits for it to
spin up (around 10 seconds), and each spin-up wears the disk a little. What
wears the disk is the number of spin-ups, not the delay itself: the delay is
chosen to avoid spinning a disk up and down several times during a period of
use.

| Disk    | Delay      | `spindown_time` | Reason                                                        |
| ------- | ---------- | --------------- | ------------------------------------------------------------- |
| Storage | 1 hour     | `242`           | Used at any time of the day, often in several short sessions. |
| Backups | 30 minutes | `241`           | Only used by the backups, twice a day.                        |

The `spindown_time` values from 1 to 240 are multiples of 5 seconds (60 = 5
minutes), and the values from 241 to 251 are multiples of 30 minutes (241 = 30
minutes, 242 = 1 hour). `0` disables the spin down.

``` bash
# Install hdparm (to configure the disks) and smartmontools (SMART checks)
sudo apt install --yes hdparm smartmontools
```

In the commands below, `<disk>` is the disk, for example
`/dev/disk/by-id/<disk ID>` (see
[Add and encrypt additional disks](../02-operating-system/index.md#add-and-encrypt-additional-disks)).
Use these stable names rather than `/dev/sdX`: the letters can change from one
boot to the next.

### Check the capabilities of the disks

Check which power management features each disk supports:

``` bash
# Display the power management features of a disk (a `*` means enabled)
sudo hdparm -I <disk> | grep -i -E 'power management|standby|advanced power'
```

| Line                                    | Meaning                                                         |
| --------------------------------------- | --------------------------------------------------------------- |
| `Power Management feature set`          | The disk can be spun down, with a command or after a delay.     |
| `Standby timer values`                  | The disk supports a spin down delay (`hdparm -S`).              |
| `Advanced Power Management feature set` | The disk supports Advanced Power Management (APM, `hdparm -B`). |
| `Advanced power management level`       | The current APM level, if the disk supports APM.                |

If a disk does not support APM, nothing else is needed. Otherwise, its APM
level decides whether it is allowed to spin down:

| APM level  | Effect                                                                              |
| ---------- | ----------------------------------------------------------------------------------- |
| 1 to 127   | The disk is allowed to spin down. The lowest levels also park the heads very often. |
| 128 to 254 | The disk is not allowed to spin down: it can ignore its delay.                      |
| 255        | APM is disabled.                                                                    |

If the level is between 128 and 254, set it to 127: add `apm = 127` to the
block of the disk in `/etc/hdparm.conf` (see the next section), and apply it now
with `sudo hdparm -B 127 <disk>`. Avoid the lowest levels: parking the heads
very often wears the disk (see
[Monitor the wear of the disks](#monitor-the-wear-of-the-disks)).

### Configure the spin down delay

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

Then, call the function for each disk:

``` bash
# Spin down the storage disk after 1 hour
spin_down_disk storage /dev/disk/by-id/<storage disk ID> 242

# Spin down the backups disk after 30 minutes
spin_down_disk backups /dev/disk/by-id/<backups disk ID> 241
```

To check, `cat /etc/hdparm.conf` displays a block for each disk.

### Avoid waking up the disks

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

- The front panel LEDs: their interval is set to 2 hours in
  [Front panel LEDs](../02-operating-system/index.md#front-panel-leds). They
  skip the disks in standby.
- The Beszel agent of the
  [monitoring](../../04-services/06-monitoring/index.md): its interval is set to
  24 hours (`BESZEL_AGENT_SMART_INTERVAL=24h`). It skips the disks in standby,
  except for its first reading of each disk after it starts (for example, after
  a reboot or an update of its container), which wakes the disk up once.
- The wear log (see
  [Monitor the wear of the disks](#monitor-the-wear-of-the-disks)): it reads the
  disks every 6 hours and skips the disks in standby.

The checks of all these tools add up: two tools that each check every 2 hours
can still check a disk more often than every hour. If the disks do not spin
down, stop the tools one by one to find the one that keeps them awake (see the
[Disks spin down cheat sheet](../../06-miscellaneous/03-disks-spin-down-cheat-sheet/index.md#find-what-wakes-a-disk-up)).

### Test the spin down

Test the configuration step by step, from a manual spin down to the full delay.
The commands below display the power state with `hdparm -C`, which never wakes
the disk up nor restarts its delay. It displays `standby` once the disk is spun
down, and `active/idle` or `unknown` while it spins (`unknown` is a light idle
state that `hdparm` does not know, see the
[Disks spin down cheat sheet](../../06-miscellaneous/03-disks-spin-down-cheat-sheet/index.md#check-the-power-state)).

First, check that the disk spins down and up on demand:

``` bash
# Spin down the disk now (expected state: standby)
sudo hdparm -y <disk>
sudo hdparm -C <disk>

# Wake the disk up by reading 1 MB directly from it (expected state:
# active/idle or unknown)
sudo dd if=<disk> of=/dev/null bs=1M count=1 iflag=direct
sudo hdparm -C <disk>
```

!!! note

    Reading a file to wake a disk up is not reliable: recently read files are served from the memory (the page cache) and do not reach the disk. `dd` with `iflag=direct` bypasses the cache.

Then, check that the disk spins down on its own. To avoid waiting for the full
delay, set a 5-minute delay until the next boot, and display the power state
every 30 seconds:

``` bash
# Spin down the disk after 5 minutes without activity (until the next boot)
sudo hdparm -S 60 <disk>

# Display the power state every 30 seconds (Ctrl+C to stop)
while true; do
    echo "$(date +%T) $(sudo hdparm -C <disk> | awk '/drive state/ {print $NF}')"
    sleep 30
done
```

The disk must spin for about 5 minutes after the last access, then switch to
`standby` and stay in standby until the next access:

- If the disk never spins down, something accesses it (see
  [Find what wakes the disks up](#find-what-wakes-the-disks-up)).
- If the disk spins down a few seconds after an access, another tool spins it
  down, or the disk manages it on its own (see the
  [Disks spin down cheat sheet](../../06-miscellaneous/03-disks-spin-down-cheat-sheet/index.md#troubleshooting)).

Set the final delay again afterwards (for example, `sudo hdparm -S 242 <disk>`
for the storage disk), or reboot.

Finally, leave the server idle for more than the full delay (1 hour), then
display the power state of the disks with `smartctl`, which also displays the
light idle states:

``` bash
# Display the power state of a disk ("STANDBY" once spun down)
sudo smartctl --info -n standby <disk> | grep -i -E "power mode|standby"
```

### Find what wakes the disks up

If a disk does not spin down, find what accesses it:

``` bash
# Display the processes that access the files of the storage disk
sudo apt install --yes fatrace
cd /srv/storage && sudo fatrace --current-mount --timestamp

# Display the number of reads and writes of a disk, one minute apart: if they
# change, something accesses the disk (<sdX> is the name of the disk given by
# Linux, as displayed by lsblk)
cat /sys/block/<sdX>/stat; sleep 60; cat /sys/block/<sdX>/stat
```

`fatrace` only sees the accesses to files. The read and write counters also see
the accesses below the filesystem, such as the SMART checks and the filesystem
itself.

The usual suspects are:

- the SMART checks (see [Avoid waking up the disks](#avoid-waking-up-the-disks));
- the applications whose data is on the disk, for example a library scan or a
  folder rescan;
- the clients of the file shares (Samba), which can list folders regularly;
- the access times of the files (`atime`): with the default `relatime` mount
  option, reading a file can write its access time, at most once a day.

!!! note

    After its creation, an ext4 filesystem keeps initializing in the background
    (the `ext4lazyinit` kernel thread), which can keep a large disk busy for
    hours. The disk spins down once it is done.

    Some disks ignore the delay set by `hdparm`. For them, the
    [hd-idle](https://github.com/adelolmo/hd-idle) package spins the disks down
    itself (see the
    [Disks spin down cheat sheet](../../06-miscellaneous/03-disks-spin-down-cheat-sheet/index.md#use-hd-idle-instead-of-the-delay-of-the-disk)).

## Monitor the wear of the disks

Each spin-up wears the motor and the bearings of the disk a little, and some
disks also park their heads very often when they are allowed to save power. The
SMART attributes of the disk count both:

``` bash
# Display the wear counters of a disk, without waking it up
sudo smartctl --attributes -n standby <disk> | grep -E 'Start_Stop_Count|Load_Cycle_Count|Power_Cycle_Count|Spin_Retry_Count|Power_On_Hours'
```

| Attribute (ID)           | What it counts                                                       | Why it matters                                            |
| ------------------------ | -------------------------------------------------------------------- | --------------------------------------------------------- |
| `Start_Stop_Count` (4)   | The spin-ups (after a standby or a power on).                        | The main wear counter of the spin down.                   |
| `Load_Cycle_Count` (193) | The head parkings.                                                   | Grows quickly with a too aggressive APM level.            |
| `Power_Cycle_Count` (12) | The power cycles (boots, power outages).                             | Not related to the spin down.                             |
| `Spin_Retry_Count` (10)  | The failed spin-ups.                                                 | Must stay at 0: any increase is a sign of a failing disk. |
| `Power_On_Hours` (9)     | The hours the disk was powered (in standby included, on most disks). | Gives the age of the disk, to compute the rates.          |

Read the `RAW_VALUE` column (the last one): the other columns are values
normalized by the manufacturer, not counts.

The datasheet of the disk gives the number of cycles it is rated for (search for
its model, displayed by `sudo smartctl --info <disk>`). As an order of
magnitude, desktop disks are rated for about 50,000 start/stop cycles and
300,000 load/unload cycles, and NAS disks for about 600,000 load/unload cycles
(their start/stop rating is often not given).

### Log the counters

A single reading says little: what matters is how fast the counters grow. The
following script records the counters of each hard disk in a CSV file. It skips
the disks in standby, so it never wakes them up: a skipped reading only makes
the next interval longer.

``` bash
# Create the script that logs the wear counters of the hard disks
sudo tee /usr/local/sbin/disk-wear-log > /dev/null << 'EOF'
#!/usr/bin/env bash
# Log the wear counters of the hard disks, without waking them up
set -uo pipefail

log=/var/log/disk-wear.csv

# Display the raw value of a SMART attribute
# Usage: raw_value <attribute> <attributes>
raw_value() {
    awk -v name="$1" '$2 == name {print $10}' <<< "$2"
}

[ -f "$log" ] || echo "epoch,date,disk,start_stop,load_cycle,power_cycle,power_on_hours" > "$log"

for disk in /dev/disk/by-id/ata-*; do
    [[ "$disk" == *-part* ]] && continue

    # Skip the disks in standby
    attributes=$(smartctl --attributes -n standby "$disk")
    grep -q STANDBY <<< "$attributes" && continue

    start_stop=$(raw_value Start_Stop_Count "$attributes")
    load_cycle=$(raw_value Load_Cycle_Count "$attributes")
    power_cycle=$(raw_value Power_Cycle_Count "$attributes")
    power_on_hours=$(raw_value Power_On_Hours "$attributes")

    # Skip the disks without these attributes (SSDs)
    [ -n "$start_stop" ] || continue

    echo "$(date +%s),$(date --iso-8601=seconds),$(basename "$disk"),$start_stop,$load_cycle,$power_cycle,$power_on_hours" >> "$log"
done
EOF
sudo chmod +x /usr/local/sbin/disk-wear-log

# Run the script every 6 hours
sudo tee /etc/systemd/system/disk-wear-log.service > /dev/null << 'EOF'
[Unit]
Description=Log the wear counters of the hard disks

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/disk-wear-log
EOF

sudo tee /etc/systemd/system/disk-wear-log.timer > /dev/null << 'EOF'
[Unit]
Description=Log the wear counters of the hard disks every 6 hours

[Timer]
OnCalendar=*-*-* 00/6:00:00
Persistent=true

[Install]
WantedBy=timers.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now disk-wear-log.timer

# Log the counters now, and display the log
sudo systemctl start disk-wear-log.service
cat /var/log/disk-wear.csv
```

### Report the wear

The following script computes, for each disk, the number of cycles per day
since the first reading, and the number of years left before it reaches its
ratings:

``` bash
# Create the script that reports the wear of the hard disks
sudo tee /usr/local/sbin/disk-wear-report > /dev/null << 'EOF'
#!/usr/bin/env bash
# Report the wear of the hard disks from their log
# Usage: disk-wear-report [start_stop_rating] [load_cycle_rating]
set -euo pipefail

start_stop_rating="${1:-50000}"
load_cycle_rating="${2:-300000}"
log=/var/log/disk-wear.csv

awk -F, -v ssr="$start_stop_rating" -v lcr="$load_cycle_rating" '
NR == 1 { next }
{
    d = $3
    if (!(d in t0)) { t0[d] = $1; s0[d] = $4; l0[d] = $5 }
    t1[d] = $1; s1[d] = $4; l1[d] = $5
}
END {
    printf "%-45s %6s %10s %10s %10s %12s %12s\n", "disk", "days", "ss/day", "lc/day", "ss_now", "years_ss", "years_lc"
    for (d in t0) {
        days = (t1[d] - t0[d]) / 86400
        if (days < 0.5) { printf "%-45s not enough data yet (12 hours at least)\n", d; continue }
        ssd = (s1[d] - s0[d]) / days
        lcd = (l1[d] - l0[d]) / days
        ys = (ssd > 0) ? (ssr - s1[d]) / ssd / 365 : -1
        yl = (lcd > 0) ? (lcr - l1[d]) / lcd / 365 : -1
        printf "%-45s %6.1f %10.1f %10.1f %10d %12s %12s\n", d, days, ssd, lcd, s1[d],
            (ys < 0 ? "n/a" : sprintf("%.1f", ys)), (yl < 0 ? "n/a" : sprintf("%.1f", yl))
    }
}' "$log"
EOF
sudo chmod +x /usr/local/sbin/disk-wear-report
```

After a week, run the report with the ratings of the disks (start/stop cycles,
then load/unload cycles):

``` bash
sudo disk-wear-report 50000 600000
```

| Measure                    | Fine         | To investigate                                     |
| -------------------------- | ------------ | -------------------------------------------------- |
| Start/stop cycles per day  | 10 or fewer  | More than 30, or fewer years left than expected    |
| Load/unload cycles per day | 200 or fewer | More than 500 (usually a too aggressive APM level) |
| `Spin_Retry_Count`         | 0            | Any increase                                       |
| Years left                 | More than 10 | Fewer than 5                                       |

If a disk spins up too often, find what wakes it up (see
[Find what wakes the disks up](#find-what-wakes-the-disks-up)), increase its
delay, or stop spinning it down. If a disk parks its heads too often while it
rarely spins up, raise its APM level (128 or higher) and let
[hd-idle](../../06-miscellaneous/03-disks-spin-down-cheat-sheet/index.md#use-hd-idle-instead-of-the-delay-of-the-disk)
spin it down.

## Measure the power consumption

The software tools (such as `powertop`) only estimate the consumption. A
watt-meter between the server and the wall socket is the only reliable measure.

Measure each state for at least 15 minutes and note the average, with the same
services running:

| State                  | How to get there                                                            | Consumption |
| ---------------------- | --------------------------------------------------------------------------- | ----------- |
| Idle, disks spinning   | Wake the disks up (see [Test the spin down](#test-the-spin-down)) and wait. | TODO        |
| Idle, disks in standby | Spin the disks down with `sudo hdparm -y <disk>`.                           | TODO        |

The difference between the two states is what the spin down saves. As an order
of magnitude, a 3.5" hard disk uses 5 to 8 W when it spins idle, and around 1 W
in standby. A spin-up uses about the energy of 10 to 30 seconds of spinning, so
spinning a disk down only pays off if it stays in standby for several minutes or
more. A disk woken up every 10 to 20 minutes saves little energy and wears
faster: it is better not to spin it down.

Measure again after each change (BIOS/UEFI settings, a new disk, a new
application), to check that the consumption at idle did not increase.
