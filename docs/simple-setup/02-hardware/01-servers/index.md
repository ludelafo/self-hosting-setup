---
icon: lucide/server
comments: true
---

# Servers

The services were first hosted on a Raspberry Pi 2, then on a home-built server,
and finally on a
[UGREEN NASync DXP4800 Plus](https://ai.ugreen.com/products/ugreen-nasync-dxp4800-plus-nas-storage)
with the following specifications:

- CPU: Intel Pentium Gold 8505 5-core CPU.
- RAM: 32 GB (2 x 16 GB DDR5 4800 MHz), an upgrade from the original 8 GB.
- Storage: 4 bays 3.5" SATA HDD + 2 bays M.2 NVMe SSD.
- Network: 10 GbE + 2.5 GbE LAN.

!!! note "Why this server?"

    I chose this server because I wanted a low-power, low-noise server that could run 24/7 and powerful enough to handle my needs. In addition, any operating system can be installed on it.

    In retrospect, I would have taken the 2 bays version, as I do not need 4 bays.

A Raspberry Pi 3b is used as well, to
[unlock the disks on boot](../../03-software/07-unlocking-the-disks-on-boot/index.md).

An additional offsite server is used for backups. This server is hosted at a
very dear friend of mine (thanks you very much, you know who you are). I was
able to provide a hard drive to him, and he kindly agreed to host it for me.
