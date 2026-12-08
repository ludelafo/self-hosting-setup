---
icon: lucide/server-cog
---

# BIOS/UEFI

The BIOS/UEFI settings are important for configuring the server's hardware and ensuring that it runs optimally. In this section, I will explain how to access and configure the BIOS/UEFI settings on the UGREEN NASync DXP4800 Plus server.

!!! tip

    The following resource was helpful for this topic: [Reddit - Trying to modify BIOS to lower power consumption](https://www.reddit.com/r/UgreenNASync/comments/1e83h8l/trying_to_modify_bios_to_lower_power_consumption/).

## Access the BIOS/UEFI

To access the BIOS/UEFI settings, you need to connect a monitor and a keyboard to the server. Then, you need to press the <kbd>Ctrl + F12</kbd> keys during the boot process.

## Disable the watchdog

The NAS has a watchdog that reboots the server if it detects that the operating system is not responding. It is, however, only compatible with the pre-installed operating system. Therefore, it is necessary to disable the watchdog in the BIOS/UEFI settings.

TODO

## Enable advanced options

In order to access the advanced options in the BIOS/UEFI settings, you need to press the <kbd>Ctrl + F1</kbd> keys once in the BIOS/UEFI interface.

This will unlock additional settings that are not available in the standard BIOS/UEFI interface.

## Enable power saving features

The following settings are recommended to enable power saving features in the BIOS/UEFI settings:

!!! note

    I have used a watt-meter to measure the power consumption of the server and found that enabling these settings reduces the power consumption by a few watts:

    - Before: TODO.
    - After: TODO.

!!! tip

    You can tick the following checkboxes to follow your own progress if you are configuring the same server.

- [ ] `Advanced` > `Power Settings` > `Deep S5(Eup)` : `[Enabled]`.
- [ ] `Advanced` > `RC ACPI Settings` > `Native ASPM` : `[Auto]`.
- [ ] `Advanced` > `Power & Performance` > `CPU - Power Management Control` > `C states` : `[Enabled]`.
- [ ] `Advanced` > `Power Settings` > `Enable ACPI Auto Configuration` : `[Enabled]`.
- [ ] `PCI Subsystem Settings` > `PCI Express Settings` > `ASPM Support` : `[Auto]`.
- [ ] `Chipset` > `eMMEC 5.1 Controller` : `[Enabled]`.
- [ ] `Chipset` > `M2-KEYM1` : `[Disabled]`.
- [ ] `Chipset` > `M2-KEYM3` : `[Disabled]`.
- [ ] `Chipset` > `Rear USB 3.0` : `[Disabled]`.
- [ ] `Chipset` > `Rear USB 2.0-1` : `[Disabled]`.
- [ ] `Chipset` > `Rear USB 2.0-2` : `[Disabled]`.
- [ ] `Chipset` > `WIFI` : `[Disabled]`.
- [ ] `Chipset` > `Bluetooth` : `[Disabled]`.
