---
icon: lucide/server-cog
---

# BIOS/UEFI

The BIOS/UEFI settings are important for configuring the server's hardware and
ensuring that it runs optimally. This section explains how to access and
configure the BIOS/UEFI settings on the UGREEN NASync DXP4800 Plus server.

!!! tip

    The following resource was helpful for this topic: [Reddit - Trying to modify BIOS to lower power consumption](https://www.reddit.com/r/UgreenNASync/comments/1e83h8l/trying_to_modify_bios_to_lower_power_consumption/).

## Access the BIOS/UEFI

To access the BIOS/UEFI settings, you need to connect a monitor and a keyboard
to the server. Then, you need to press the <kbd>Ctrl + F12</kbd> keys during the
boot process.

## Disable the watchdog

The NAS has a watchdog that reboots the server if it detects that the operating
system is not responding. It is, however, only compatible with the pre-installed
operating system. Therefore, it is necessary to disable the watchdog in the
BIOS/UEFI settings.

!!! tip

    You can tick the checkbox(es) to follow your own progress if you are configuring the same server.

- [ ] `Advanced` > `WatchDog Settings` > `Watch Dog Control` : `[Disabled]`.

## Enable advanced options

In order to access the advanced options in the BIOS/UEFI settings, you need to
press the <kbd>Ctrl + F1</kbd> keys once in the BIOS/UEFI interface.

This will unlock additional settings that are not available in the standard
BIOS/UEFI interface.

## Enable power saving features

The following settings are recommended to enable power saving features in the
BIOS/UEFI settings:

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
- [ ] `Chipset` > `PCH-IO Configuration` > `State After G3`: `[S0 State]` (Power
      on - `S5 State` means stay off).
- [ ] `Boot` > `M2-KEYM1 Boot Option`: `[Disabled]`.
- [ ] `Boot` > `M2-KEYM2 Boot Option`: `[Enabled]`.
- [ ] `Boot` > `M2-KEYM3 Boot Option`: `[Disabled]`.

## Check the power saving features

Once the [operating system](../02-operating-system/index.md) is installed, the
following steps check that the power saving features are active. They only read
the current state and do not change anything.

Install the required tools:

```bash
sudo apt install pciutils powertop
```

### Check that Linux can manage ASPM

Active State Power Management (ASPM) puts the PCI Express links to sleep when
they are idle. Check that the BIOS/UEFI lets Linux manage it:

```bash
sudo dmesg | grep -iE 'aspm|_osc'
```

The `OS now controls` line must contain `PCIeCapability`, and there must be no
line saying `FADT indicates ASPM is unsupported`.

### Check that ASPM is enabled

```bash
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

### Check that the processor reaches deep sleep states

Leave the server idle for a few minutes, then run:

```bash
sudo powertop
```

In the `Idle stats` tab, look at the package (`Pkg`) column. The server should
spend most of its idle time in `C6` or deeper. If it stays in `C2` or `C3`, a
device is keeping the processor awake.

### Check the power consumption

Compare the idle consumption with a watt-meter before and after the changes,
with the same disks and services running. This is the only check that measures
the actual savings.
