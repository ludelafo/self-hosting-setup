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

- [ ] `Advanced` > `Power Settings` > `Deep S5(Eup)`: `[Enabled]`.
- [ ] `Advanced` > `RC ACPI Settings` > `Native ASPM`: `[Auto]`.
- [ ] `Advanced` > `Power & Performance` > `CPU - Power Management Control` >
  `C states`: `[Enabled]`.
- [ ] `Advanced` > `Power & Performance` > `CPU - Power Management Control` >
  `Package C State Limit`: `[Auto]`.
- [ ] `Advanced` > `Power Settings` (yes, there are two Power Settings entries) > `Enable ACPI Auto Configuration` :
  `[Enabled]`.
- [ ] `Advanced` > `PCI Subsystem Settings` > `PCI Express Settings` >
  `ASPM Support`: `[Auto]`.
- [ ] `Chipset` > `eMMC 5.1 Controller`: `[Enabled]`.
- [ ] `Chipset` > `M2-KEYM1`: `[Disabled]`.
- [ ] `Chipset` > `M2-KEYM2` (the hidden one for the original boot drive): `[Disabled]`.
- [ ] `Chipset` > `M2-KEYM3`: `[Enabled]`.
- [ ] `Chipset` > `Onboard Lan 1` (the 10 Gbit/s link): `[Disabled]`[^10gbit-disabled].
- [ ] `Chipset` > `Onboard Lan 2` (the 2.5 Gbit/s link): `[Enabled]`.
- [ ] `Chipset` > `Front USB Type-c`: `[Enabled]`.
- [ ] `Chipset` > `Front USB 3.0`: `[Enabled]`.
- [ ] `Chipset` > `Rear USB 3.0`: `[Disabled]`.
- [ ] `Chipset` > `Rear USB 2.0-1`: `[Disabled]`.
- [ ] `Chipset` > `Rear USB 2.0-2`: `[Disabled]`.
- [ ] `Chipset` > `WIFI`: `[Disabled]`.
- [ ] `Chipset` > `Bluetooth`: `[Disabled]`.
- [ ] `Chipset` > `System Agent (SA) Configuration` >
  `PCI Express Configuration` > `PCI Express Root Port N` (each root port)[^if-root-port-disabled] > `ASPM`:
  `[L0sL1]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port N` (each root port)[^if-root-port-disabled] > `ASPM`: `[Auto]`.
- [ ] `Chipset` > `PCH-IO Configuration` > `PCI Express Configuration` >
  `PCI Express Root Port N` (each root port)[^if-root-port-disabled] > `L1 Substates`: `[L1.1 & L1.2]`.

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
# Display the kernel messages of the current boot about ASPM
sudo journalctl --dmesg --boot | grep -iE 'aspm|_osc'
```

!!! note

    These messages are only printed at boot. `dmesg` displays the kernel messages from a buffer of limited size, which can already be full of newer messages: the journal keeps all the messages of the boot.

On this server, the output is:

``` text
acpi PNP0A08:00: _OSC: OS supports [ExtendedConfig ASPM ClockPM Segments MSI HPX-Type3]
acpi PNP0A08:00: _OSC: platform does not support [AER]
acpi PNP0A08:00: _OSC: OS now controls [PCIeHotplug SHPCHotplug PME PCIeCapability LTR]
```

The `OS now controls` line must contain `PCIeCapability`, and there must be no
line saying `FADT indicates ASPM is unsupported`. The `platform does not support
[AER]` line is not related to ASPM: AER reports the errors of the PCI Express
links.

### Check that ASPM is enabled

``` bash
sudo lspci -vvv | grep -E '^[0-9a-f]{2}:|LnkCap:|LnkCtl:|L1SubCtl1:'
```

- `LnkCap` shows what the device supports.
- `LnkCtl` shows what is enabled.
- `L1SubCtl1` shows which L1 substates (deeper sleep states) are enabled, marked
  with a `+`. It is only displayed for the devices that support them: the root
  ports of the processor (`00:06.x`) do not.

ASPM must be supported by both ends of a link: the root port (`00:06.x` and
`00:1d.x`) and the device behind it. On this server, the expected
results are:

| Device                 | `LnkCtl`              | ASPM L1 substates                          |
| ---------------------- | --------------------- | ------------------------------------------ |
| Phison NVMe SSD        | `ASPM L1 Enabled`     | Not supported by its root port (`00:06.0`) |
| ASMedia ASM1164 (SATA) | `ASPM L0s L1 Enabled` | Not supported                              |
| Intel I226-V (2.5 GbE) | `ASPM L1 Enabled`     | L1.1 only                                  |

If a root port shows `ASPM not supported` in `LnkCap`, its `ASPM` setting is
disabled in the BIOS/UEFI.

### Check the power management of the SATA links

Like the PCI Express links, the SATA links between the controller and the hard
disks can go to a low-power state when they are idle. Display the policy of each
link:

``` bash
cat /sys/class/scsi_host/host*/link_power_management_policy
```

| Policy                   | Effect                                                                                                                |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| `keep_firmware_settings` | Linux keeps the settings of the controller set by the BIOS/UEFI. This is the default for most SATA controllers.       |
| `max_performance`        | The links never go to a low-power state.                                                                              |
| `medium_power`           | The controller puts the links to a low-power state when they are idle.                                                |
| `med_power_with_dipm`    | Same, and the disks can request it as well (Device Initiated Power Management, DIPM). This is the recommended policy. |
| `min_power`              | The deepest low-power state, which some controllers and disks do not handle well.                                     |

On this server, the four links of the SATA controller (one per disk bay) show
`keep_firmware_settings`: Linux does not manage their power. To check which
low-power states the controller supports, display its capabilities, printed at
boot:

``` bash
# Display the capabilities of the SATA controller (`part` and `slum` are the
# low-power states of the links)
sudo journalctl --dmesg --boot | grep -i 'ahci.*flags'
```

On this server, the output is:

``` text
ahci 0000:04:00.0: flags: 64bit ncq sntf stag pm led only pio sxs deso sadm sds apst
```

The ASM1164 controller lists neither `part` nor `slum` (nor `alpm`, the
automatic management of these states): its links cannot go to a low-power state,
and there is nothing to change. The `sadm` and `sds` flags are about DevSleep, a
low-power state that only some SSDs support, not hard disks.

With another controller, if the policy is not `med_power_with_dipm` and the
controller supports `part` and `slum`, apply the policy now and at each boot:

``` bash
# Apply the policy now
echo med_power_with_dipm | sudo tee /sys/class/scsi_host/host*/link_power_management_policy

# Apply the policy at each boot
sudo tee /etc/udev/rules.d/60-sata-link-power.rules > /dev/null << 'EOF'
ACTION=="add", SUBSYSTEM=="scsi_host", KERNEL=="host*", ATTR{link_power_management_policy}="med_power_with_dipm"
EOF
```

!!! warning

    Some SATA controllers handle the low-power states badly. If a disk disappears or the logs show link errors (`sudo dmesg | grep -i ata`), delete the udev rule and reboot to go back to the default policy.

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

On this server, the power states of the SSD are:

``` text
ps      0: mp:4.50W operational enlat:0 exlat:0 rrt:0 rrl:0
ps      1: mp:2.70W operational enlat:0 exlat:0 rrt:1 rrl:1
ps      2: mp:2.16W operational enlat:0 exlat:0 rrt:2 rrl:2
ps      3: mp:0.0700W non-operational enlat:1000 exlat:1000 rrt:3 rrl:3
ps      4: mp:0.0050W non-operational enlat:5000 exlat:50000 rrt:4 rrl:4
```

- `mp` is the maximum power of the state.
- `operational` states process requests; `non-operational` states are the
  idle states, where APST saves power.
- `enlat` and `exlat` are the time to enter and to leave the state, in
  microseconds.

APST only uses the states whose entry and exit times add up to less than the
maximum latency accepted by Linux (`100000` microseconds by default). Here, both
idle states are used: `ps 3` (2 ms, 0.07 W) and `ps 4` (55 ms, 0.005 W).

If APST is disabled, or does not use the deepest state, check the maximum
latency accepted by Linux (`0` disables APST):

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

| Disk    | Delay      | Reason                                                        |
| ------- | ---------- | ------------------------------------------------------------- |
| Storage | 1 hour     | Used at any time of the day, often in several short sessions. |
| Backups | 30 minutes | Only used by the backups, twice a day.                        |

The disks are spun down by [hd-idle](https://github.com/adelolmo/hd-idle), a
service that watches the reads and writes of each disk, and spins the disk down
once it has been idle for its delay. The disks also have their own spin down
delay (set with `hdparm -S`), but it is not used here:

| | hd-idle | Delay of the disk (`hdparm -S`) |
| --- | --- | --- |
| Behavior | The same on all the disks. | Depends on the disk: some ignore their delay, forget it, or spin down much earlier. |
| APM level | Any: the factory level is kept. | Often needs a level of 127 or lower, which can let the disk spin down or park its heads on its own, very often. |
| SMART checks | Not counted as an activity: they do not restart the delay. | Restart the delay on many disks. |
| Delay | Any number of seconds. | Coded values only (multiples of 5 seconds, then of 30 minutes). |
| Log | Each spin down and spin up. | None. |

``` bash
# Install hd-idle (to spin down the disks), hdparm (to check and test the
# disks) and smartmontools (SMART checks)
sudo apt install --yes hd-idle hdparm smartmontools
```

In the commands below, `<disk>` is the path of the disk in `/dev/disk/by-id/`
(see [Storage](../../02-hardware/02-storage/index.md)):

| Disk    | Path                                                        |
| ------- | ----------------------------------------------------------- |
| Storage | `/dev/disk/by-id/ata-WDC_WUH721818ALE6L4_3FGALXET`          |
| Backups | `/dev/disk/by-id/ata-WDC_WD2003FYYS-18W0B0_WD-WCAY00334366` |

Use these stable paths rather than `/dev/sdX`: the letters can change from one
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
| `Standby timer values`                  | The disk supports its own spin down delay (`hdparm -S`).        |
| `Advanced Power Management feature set` | The disk supports Advanced Power Management (APM, `hdparm -B`). |
| `Advanced power management level`       | The current APM level, if the disk supports APM.                |

The `Power Management feature set` is the one needed: hd-idle spins the disk
down with a command. The APM level decides what the disk does on its own:

| APM level  | Effect                                                                                                  |
| ---------- | ------------------------------------------------------------------------------------------------------- |
| 1 to 127   | The disk is allowed to spin down on its own. The lowest levels also park the heads very often.          |
| 128 to 254 | The disk does not spin down on its own. The highest levels favor performance: 254 is the maximum.       |
| 255        | APM is disabled.                                                                                        |

Keep a level between 128 and 254, so the disk does not spin down or park its
heads on its own, too often (see
[Monitor the wear of the disks](#monitor-the-wear-of-the-disks)). The command
sent by hd-idle spins the disk down at any level. On most disks, the level goes
back to its factory value at each power on: nothing needs to be configured if
this value is between 128 and 254.

On the server, the storage disk outputs:

```text
	Standby timer values: spec'd by Standard, no device specific minimum
	Advanced power management level: 254
	   *	Power Management feature set
	   *	Advanced Power Management feature set
	    	Power-Up In Standby feature set
	   *	Host-initiated interface power management
	    	Device-initiated interface power management
```

And the backups disk:

```text
	Standby timer values: spec'd by Standard, with device specific minimum
	Advanced power management level: 254
	   *	Power Management feature set
	   *	Advanced Power Management feature set
	    	Power-Up In Standby feature set
```

Both disks can be spun down, and their factory APM level of 254 is kept. The
other lines do not matter here:

- `Standby timer values`: the own delay of the disks is not used.
- `Power-Up In Standby feature set`: not enabled, so the disks spin up when the
  server starts, as expected.
- `Host-initiated interface power management` (storage disk): the disk supports
  SATA link power management, but the SATA controller does not (see
  [Check the power management of the SATA links](#check-the-power-management-of-the-sata-links)).

### Configure the spin down delay

The `hd-idle` package starts the service as soon as it is installed, with its
default configuration: it spins down all the disks after 10 minutes. Replace
the configuration right away:

``` bash
# Spin down the storage disk after 1 hour and the backups disk after 30
# minutes, and no other disk (-i 0 first: the default for the other disks),
# with the ATA command (-c ata, for SATA disks), and log the spin cycles
sudo tee /etc/default/hd-idle > /dev/null << 'EOF'
# Configuration of hd-idle (see `man hd-idle`)
START_HD_IDLE=true
HD_IDLE_OPTS="-i 0 -c ata -s 1 -l /var/log/hd-idle.log \
    -a /dev/disk/by-id/ata-WDC_WUH721818ALE6L4_3FGALXET -i 3600 \
    -a /dev/disk/by-id/ata-WDC_WD2003FYYS-18W0B0_WD-WCAY00334366 -i 1800"
EOF

# Apply the configuration
sudo systemctl enable hd-idle
sudo systemctl restart hd-idle
```

The options are:

- `-i 0`, before the first disk: the other disks (such as the system disk) are
  never spun down.
- `-c ata`: spin down with the ATA command, as `hdparm -y` does. The default
  SCSI command is meant for USB disks.
- `-s 1`: resolve the paths of the disks again if they did not exist when the
  service started.
- `-l /var/log/hd-idle.log`: log each cycle, with how long the disk was running
  and stopped. The log is on the system disk, so writing it does not wake the
  hard disks up.
- `-a <disk> -i <seconds>`: the delay of each disk.

To check, `systemctl status hd-idle` displays the service as `active (running)`
with the options above. The spin downs and spin ups are logged in the journal:

``` bash
# Display the spin downs and spin ups of the disks
journalctl --unit hd-idle --since today
```

### Avoid waking up the disks

hd-idle does not count the SMART checks as an activity: they do not restart its
delay. But a SMART check of a disk in standby spins the disk up, so every tool
that checks SMART must skip the disks in standby.

The SMART daemon (`smartd`, installed with smartmontools) checks all the disks
every 30 minutes by default. It is configured to check every 2 hours, and to
skip the disks in standby, unless they were skipped 12 times in a row (about a
day), so the disks are still checked at least once a day:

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

!!! note

    hd-idle only spins a disk down after it has seen a read or a write. A disk
    woken up by a SMART check only (the check of the SMART daemon after 12
    skips, or the first reading of the Beszel agent) keeps spinning until its
    next access, then spins down after its delay. As the disks are used every
    day (the backups disk twice a day, by the backups), this costs a few hours
    of spinning at most, rarely.

### Test the spin down

Test the configuration step by step, from a manual spin down to the full delay.
The commands below display the power state with `hdparm -C`, which never wakes
the disk up. It displays `standby` once the disk is spun down, and `active/idle`
or `unknown` while it spins (`unknown` is a light idle state that `hdparm` does
not know, see the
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

Then, check that hd-idle spins the disk down. To avoid waiting for the full
delay, stop the service and run hd-idle in the terminal, with a 5-minute delay
for the disk:

``` bash
# Stop the service, then spin down the disk after 5 minutes without activity
# (Ctrl+C to stop)
sudo systemctl stop hd-idle
sudo hd-idle -i 0 -c ata -a <disk> -i 300

# Start the service again afterwards
sudo systemctl start hd-idle
```

In a second terminal, wake the disk up (with the `dd` command above), then
display its power state every 30 seconds:

``` bash
# Display the power state every 30 seconds (Ctrl+C to stop)
while true; do
    echo "$(date +%T) $(sudo hdparm -C <disk> | awk '/drive state/ {print $NF}')"
    sleep 30
done
```

hd-idle must display a `spinup` line after the access, then a `spindown` line
about 5 minutes later, and the disk must switch to `standby` and stay in standby
until the next access:

- If the disk never spins down, something accesses it (see
  [Find what wakes the disks up](#find-what-wakes-the-disks-up)).
- If the disk spins down before hd-idle displays `spindown`, something else
  spins it down (see
  [Find what spins the disks down too early](#find-what-spins-the-disks-down-too-early)).

Finally, leave the server idle for more than the full delay (1 hour), then check
the journal of hd-idle and the power state of the disks with `smartctl`, which
also displays the light idle states:

``` bash
# Display the spin downs and spin ups of the disks
journalctl --unit hd-idle --since today

# Display the power state of a disk ("STANDBY" once spun down)
sudo smartctl --info -n standby <disk> | grep -i -E "power mode|standby"
```

### Find what wakes the disks up

If a disk does not spin down, or spins up often (each `spinup` line of the
journal of hd-idle is an access), find what accesses it:

``` bash
# Display the processes that access the files of the storage disk
sudo apt install --yes fatrace
cd /srv/storage && sudo fatrace --current-mount --timestamp

# Display the number of reads and writes of a disk, one minute apart: if they
# change, something accesses the disk (the name of the disk given by Linux, such
# as sda, is found from its stable path)
sdx=$(basename "$(readlink -f <disk>)")
cat "/sys/block/$sdx/stat"; sleep 60; cat "/sys/block/$sdx/stat"
```

`fatrace` only sees the accesses to files. The read and write counters also see
the accesses below the filesystem, such as the filesystem itself and the SMART
checks (which hd-idle ignores, but which spin up a disk in standby).

The usual suspects are:

- the SMART checks of a disk in standby (see
  [Avoid waking up the disks](#avoid-waking-up-the-disks));
- the applications whose data is on the disk, for example a library scan or a
  folder rescan;
- the clients of the file shares (Samba), which can list folders regularly;
- the access times of the files (`atime`): with the default `relatime` mount
  option, reading a file can write its access time, at most once a day.

!!! note

    After its creation, an ext4 filesystem keeps initializing in the background
    (the `ext4lazyinit` kernel thread), which can keep a large disk busy for
    hours. The disk spins down once it is done.

### Find what spins the disks down too early

A disk that spins down a few seconds or minutes after an access, well before its
delay, wears faster: each spin down and spin up counts in its
`Start_Stop_Count` (see
[Monitor the wear of the disks](#monitor-the-wear-of-the-disks)).

First, check which state the disk is really in, a few seconds after an access:

``` bash
# Wake the disk up, then display its power state every 5 seconds
sudo dd if=<disk> of=/dev/null bs=1M count=1 iflag=direct
for i in $(seq 1 24); do
    echo "$(date +%T) $(sudo smartctl --info -n standby <disk> | grep -i -E 'power mode|standby')"
    sleep 5
done
```

- `STANDBY`: the disk is spun down. Look for the cause below.
- `IDLE` (sometimes `IDLE_A`, `IDLE_B` or `IDLE_C`), or `unknown` with
  `hdparm -C`: the disk still spins, it only saves power, for example by parking
  its heads. This is not a spin down, but parking the heads every few seconds
  wears the disk as well: check that its `Load_Cycle_Count` does not grow by
  hundreds per day.

If the journal of hd-idle has no `spindown` line at that time, something else
spins the disk down. First, check the own delay and the APM level of the disk:
a test (`hdparm -S 60`, `hdparm -B 127`) leaves them set until the next boot.

``` bash
# Disable the own delay of the disk, and set its APM level back to 254 (both
# until the next boot)
sudo hdparm -S 0 -B 254 <disk>

# Display the APM level of the disk (expected: 254)
sudo hdparm -B <disk>
```

Then, look for another tool that spins the disk down:

``` bash
# Look for the processes that can spin a disk down
ps aux | grep -E 'hdparm|udisks' | grep -v grep

# Look for the configurations that set a delay or spin a disk down
# (without the commented lines)
grep -r -i -E 'hdparm|spindown|standby|apm' /etc/hdparm.conf /etc/udev/rules.d /etc/systemd /etc/cron* /etc/udisks2 2>/dev/null | grep -v -E ':\s*#'

# Look for the timers that could run such a tool
systemctl list-timers
```

`/etc/hdparm.conf` must not set a delay (`spindown_time`) nor an APM level
(`apm`): it is applied at boot and each time a disk appears (by the rule
`/lib/udev/rules.d/85-hdparm.rules`).

If no tool is found, the disk itself decides to spin down. Recent disks, such as
the storage disk (WD Ultrastar), may have their own timers, set with the
Extended Power Conditions (EPC) feature, that `hdparm` does not configure:

``` bash
# Display whether the disk supports EPC (a `*` means enabled)
sudo hdparm -I <disk> | grep -i 'extended power'
```

If EPC is enabled, its timers can be displayed and changed with
[openSeaChest](https://github.com/Seagate/openSeaChest) (it also works with the
disks of other brands), for example with
`sudo openSeaChest_PowerControl --device <disk> --showEPCSettings`. Its standby
timer (`Standby Z`) spins the disk down on its own.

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
        ys = (ssd > 0) ? (ssr - s1[d]) / ssd / 365: -1
        yl = (lcd > 0) ? (lcr - l1[d]) / lcd / 365: -1
        printf "%-45s %6.1f %10.1f %10.1f %10d %12s %12s\n", d, days, ssd, lcd, s1[d],
            (ys < 0 ? "n/a": sprintf("%.1f", ys)), (yl < 0 ? "n/a": sprintf("%.1f", yl))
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
rarely spins up, check that its APM level is between 128 and 254 (see
[Check the capabilities of the disks](#check-the-capabilities-of-the-disks)).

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

<!-- Footnotes -->

[^10gbit-disabled]: The 10 Gbit/s network controller (Aquantia AQC113) does not support ASPM: its link would always stay active. As it is not used, it is disabled in the BIOS/UEFI (`Onboard Lan 1`), so neither the controller nor its root port (`00:1c.0`) appears in the list. The bottleneck will always be the storage anyway, so the 10 Gbit/s link is not needed. Disabling it saves a few watts.
[^if-root-port-disabled]: If a root port is disabled in the BIOS/UEFI, it means it was disabled from a previous menu (e.g., `Chipset` > `Onboard Lan 1`), and it does not appear in the list of root ports. You might want to first disable the ports/interfaces you will not use, save the BIOS/UEFI settings, and reboot to see the remaining root ports. Then, set their ASPM and L1 substates.
