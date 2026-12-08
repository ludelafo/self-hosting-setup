---
icon: lucide/terminal
---

# Operating systems

Two main operating systems are used in this setup: Debian 13 (Trixie) for the NAS server and Alpine Linux for the Raspberry Pi 3b server.

## NAS

I have chosen to use [Debian 13 (Trixie)](https://www.debian.org/releases/trixie/) as the operating system for this server. It is a stable and reliable Linux distribution that is well-suited for server environments.

I am also familiar with Debian, which makes it easier for me to manage and maintain this server.

### USB drive preparation

I use [Ventoy](https://www.ventoy.net/en/index.html) to create a bootable USB drive with the Debian installer. Ventoy allows me to create a bootable USB drive with multiple ISO files, which is useful for testing different operating systems.

I downloaded the Debian 13 (Trixie) ISO file (the `netinst` image) from the [Debian website](https://www.debian.org/distrib/) and copied it to the Ventoy USB drive.

To ensure I was not installing Debian on the wrong disk, I disconnected all other drives from the server before starting the installation.

I then booted the server from the Ventoy USB drive and selected the Debian 13 (Trixie) ISO file to start the installation.

TODO: Secure boot?

### Installation

??? tip "How did I take the screenshots?"

    I took the screenshots using a virtual machine running Debian 13 (Trixie) in GNOME Boxes.

    In order to set the resolution of the installer to 1024x768, I had to run the following commands in the installer terminal by pressing <kbd>C</kbd>:

    ``` bash
    set gfxmode=1024x768
    set gfxpayload=keep
    terminal_output console
    terminal_output gfxterm
    ```

    Then, I had to edit the boot parameters of the installer. I did this by pressing <kbd>E</kbd> on the boot menu "Install" and adding the following parameter to the end of the line that starts with `linux`:

    ``` bash
    video=1024x768
    ```

#### Debian UEFI installer

![Debian installation 01](../../images/simple-setup/02-software/02-operating-system/debian-installation-01.png){loading=lazy}

#### Language and locale settings

![Debian installation 02](../../images/simple-setup/02-software/02-operating-system/debian-installation-02.png){loading=lazy}

![Debian installation 03](../../images/simple-setup/02-software/02-operating-system/debian-installation-03.png){loading=lazy}

![Debian installation 04](../../images/simple-setup/02-software/02-operating-system/debian-installation-04.png){loading=lazy}

![Debian installation 05](../../images/simple-setup/02-software/02-operating-system/debian-installation-05.png){loading=lazy}

![Debian installation 06](../../images/simple-setup/02-software/02-operating-system/debian-installation-06.png){loading=lazy}

#### Keyboard settings

![Debian installation 07](../../images/simple-setup/02-software/02-operating-system/debian-installation-07.png){loading=lazy}

#### Network settings

![Debian installation 08](../../images/simple-setup/02-software/02-operating-system/debian-installation-08.png){loading=lazy}

#### Users and passwords settings

![Debian installation 09](../../images/simple-setup/02-software/02-operating-system/debian-installation-09.png){loading=lazy}

![Debian installation 10](../../images/simple-setup/02-software/02-operating-system/debian-installation-10.png){loading=lazy}

![Debian installation 11](../../images/simple-setup/02-software/02-operating-system/debian-installation-11.png){loading=lazy}

![Debian installation 12](../../images/simple-setup/02-software/02-operating-system/debian-installation-12.png){loading=lazy}

![Debian installation 13](../../images/simple-setup/02-software/02-operating-system/debian-installation-13.png){loading=lazy}

![Debian installation 14](../../images/simple-setup/02-software/02-operating-system/debian-installation-14.png){loading=lazy}

#### Partitioning settings

In this section, I encrypt the entire disk with LUKS and use LVM to manage the partitions. This allows me to have a secure and flexible partitioning scheme.

![Debian installation 15](../../images/simple-setup/02-software/02-operating-system/debian-installation-15.png){loading=lazy}

![Debian installation 16](../../images/simple-setup/02-software/02-operating-system/debian-installation-16.png){loading=lazy}

![Debian installation 17](../../images/simple-setup/02-software/02-operating-system/debian-installation-17.png){loading=lazy}

![Debian installation 18](../../images/simple-setup/02-software/02-operating-system/debian-installation-18.png){loading=lazy}

![Debian installation 19](../../images/simple-setup/02-software/02-operating-system/debian-installation-19.png){loading=lazy}

![Debian installation 20](../../images/simple-setup/02-software/02-operating-system/debian-installation-20.png){loading=lazy}

![Debian installation 21](../../images/simple-setup/02-software/02-operating-system/debian-installation-21.png){loading=lazy}

![Debian installation 22](../../images/simple-setup/02-software/02-operating-system/debian-installation-22.png){loading=lazy}

![Debian installation 23](../../images/simple-setup/02-software/02-operating-system/debian-installation-23.png){loading=lazy}

![Debian installation 24](../../images/simple-setup/02-software/02-operating-system/debian-installation-24.png){loading=lazy}

![Debian installation 25](../../images/simple-setup/02-software/02-operating-system/debian-installation-25.png){loading=lazy}

![Debian installation 26](../../images/simple-setup/02-software/02-operating-system/debian-installation-26.png){loading=lazy}

![Debian installation 27](../../images/simple-setup/02-software/02-operating-system/debian-installation-27.png){loading=lazy}

![Debian installation 28](../../images/simple-setup/02-software/02-operating-system/debian-installation-28.png){loading=lazy}

![Debian installation 29](../../images/simple-setup/02-software/02-operating-system/debian-installation-29.png){loading=lazy}

![Debian installation 30](../../images/simple-setup/02-software/02-operating-system/debian-installation-30.png){loading=lazy}

![Debian installation 31](../../images/simple-setup/02-software/02-operating-system/debian-installation-31.png){loading=lazy}

![Debian installation 32](../../images/simple-setup/02-software/02-operating-system/debian-installation-32.png){loading=lazy}

![Debian installation 33](../../images/simple-setup/02-software/02-operating-system/debian-installation-33.png){loading=lazy}

![Debian installation 34](../../images/simple-setup/02-software/02-operating-system/debian-installation-34.png){loading=lazy}

![Debian installation 35](../../images/simple-setup/02-software/02-operating-system/debian-installation-35.png){loading=lazy}

![Debian installation 36](../../images/simple-setup/02-software/02-operating-system/debian-installation-36.png){loading=lazy}

![Debian installation 37](../../images/simple-setup/02-software/02-operating-system/debian-installation-37.png){loading=lazy}

![Debian installation 38](../../images/simple-setup/02-software/02-operating-system/debian-installation-38.png){loading=lazy}

![Debian installation 39](../../images/simple-setup/02-software/02-operating-system/debian-installation-39.png){loading=lazy}

![Debian installation 40](../../images/simple-setup/02-software/02-operating-system/debian-installation-40.png){loading=lazy}

![Debian installation 41](../../images/simple-setup/02-software/02-operating-system/debian-installation-41.png){loading=lazy}

![Debian installation 42](../../images/simple-setup/02-software/02-operating-system/debian-installation-42.png){loading=lazy}

![Debian installation 43](../../images/simple-setup/02-software/02-operating-system/debian-installation-43.png){loading=lazy}

![Debian installation 44](../../images/simple-setup/02-software/02-operating-system/debian-installation-44.png){loading=lazy}

![Debian installation 45](../../images/simple-setup/02-software/02-operating-system/debian-installation-45.png){loading=lazy}

![Debian installation 46](../../images/simple-setup/02-software/02-operating-system/debian-installation-46.png){loading=lazy}

![Debian installation 47](../../images/simple-setup/02-software/02-operating-system/debian-installation-47.png){loading=lazy}

![Debian installation 48](../../images/simple-setup/02-software/02-operating-system/debian-installation-48.png){loading=lazy}

![Debian installation 49](../../images/simple-setup/02-software/02-operating-system/debian-installation-49.png){loading=lazy}

![Debian installation 50](../../images/simple-setup/02-software/02-operating-system/debian-installation-50.png){loading=lazy}

![Debian installation 51](../../images/simple-setup/02-software/02-operating-system/debian-installation-51.png){loading=lazy}

![Debian installation 52](../../images/simple-setup/02-software/02-operating-system/debian-installation-52.png){loading=lazy}

![Debian installation 53](../../images/simple-setup/02-software/02-operating-system/debian-installation-53.png){loading=lazy}

![Debian installation 54](../../images/simple-setup/02-software/02-operating-system/debian-installation-54.png){loading=lazy}

![Debian installation 55](../../images/simple-setup/02-software/02-operating-system/debian-installation-55.png){loading=lazy}

![Debian installation 56](../../images/simple-setup/02-software/02-operating-system/debian-installation-56.png){loading=lazy}

![Debian installation 57](../../images/simple-setup/02-software/02-operating-system/debian-installation-57.png){loading=lazy}

#### Package manager settings

![Debian installation 58](../../images/simple-setup/02-software/02-operating-system/debian-installation-58.png){loading=lazy}

![Debian installation 59](../../images/simple-setup/02-software/02-operating-system/debian-installation-59.png){loading=lazy}

![Debian installation 60](../../images/simple-setup/02-software/02-operating-system/debian-installation-60.png){loading=lazy}

![Debian installation 61](../../images/simple-setup/02-software/02-operating-system/debian-installation-61.png){loading=lazy}

#### Popularity contest settings

![Debian installation 62](../../images/simple-setup/02-software/02-operating-system/debian-installation-62.png){loading=lazy}

#### Software selection

![Debian installation 63](../../images/simple-setup/02-software/02-operating-system/debian-installation-63.png){loading=lazy}

#### Finish the installation

![Debian installation 64](../../images/simple-setup/02-software/02-operating-system/debian-installation-64.png){loading=lazy}

### Configuration

## Raspberry Pi 3b installation

I have chosen to use [Alpine Linux](https://www.alpinelinux.org/) as the operating system for this server. It is a lightweight and security-oriented Linux distribution that is well-suited for embedded systems and low-resource devices.

I am less familiar with Alpine Linux, but as this server is more a "set and forget" type of server, I don't need to manage it as much as the NAS server.

### Installation

### Configuration
