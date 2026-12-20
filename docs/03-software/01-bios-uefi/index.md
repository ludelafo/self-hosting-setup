---
icon: lucide/server-cog
comments: true
---

# BIOS/UEFI

The BIOS/UEFI settings are important for configuring the server's hardware and
ensuring that it runs optimally. This section explains how to access and
configure the BIOS/UEFI settings on the UGREEN NASync DXP4800 Plus server.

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

## Configure the startup

The following settings power the server on automatically after a power outage,
and boot it from the M.2 NVMe SSD holding the operating system (the third M.2
slot):

- [ ] `Chipset` > `PCH-IO Configuration` > `State After G3`: `[S0 State]` (Power
  on - `S5 State` means stay off).
- [ ] `Boot` > `M2-KEYM1 Boot Option`: `[Disabled]`.
- [ ] `Boot` > `M2-KEYM2 Boot Option` (the hidden one for the original boot drive): `[Disabled]`.
- [ ] `Boot` > `M2-KEYM3 Boot Option`: `[Enabled]`.
