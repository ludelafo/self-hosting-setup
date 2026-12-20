---
icon: lucide/hard-drive
comments: true
---

# Storage

The server has a 4 bays 3.5" SATA HDD + 3 bays M.2 NVMe SSD storage.

The HDDs are used for data storage, while the SSDs are used for the operating
system and its services.

In the current setup, the server is configured in the following way:

| Disk    | Use                                       | Model                                        | Size   | Serial number        | Path                                                     |
| ------- | ----------------------------------------- | -------------------------------------------- | ------ | -------------------- | -------------------------------------------------------- |
| System  | Operating system and its services         | YSO128GTLCW (M.2 NVMe SSD, Phison E13)       | 128 GB | `511250206196000312` | `/dev/disk/by-id/nvme-YSO128GTLCW-E3C-2_511250206196000312` |
| Storage | Data storage                              | WD Ultrastar DC HC550 (`WUH721818ALE6L4`)    | 18 TB  | `3FGALXET`           | `/dev/disk/by-id/ata-WDC_WUH721818ALE6L4_3FGALXET`        |
| Backups | Backups of the most important data        | WD RE4 (`WD2003FYYS`)                        | 2 TB   | `WD-WCAY00334366`    | `/dev/disk/by-id/ata-WDC_WD2003FYYS-18W0B0_WD-WCAY00334366` |

The paths in `/dev/disk/by-id/` never change, unlike the names given by Linux
(`/dev/sda`, `/dev/sdb`, ...), which can change from one boot to the next. To
list them:

```bash
# List the disks with their size, model and serial number
lsblk --nodeps --output NAME,SIZE,MODEL,SERIAL

# List the stable paths of the disks
ls -l /dev/disk/by-id/ | grep -v -e -part -e dm- -e lvm-
```

## Filesystem tree

The system disk holds the operating system, the homes of the users, Docker and
the data of the applications. The two additional disks are encrypted and mounted
in `/srv` (see
[Add and encrypt additional disks](../../03-software/02-operating-system/index.md#add-and-encrypt-additional-disks){data-preview}):

??? tip "How to display this tree?"

    The following command displays the current tree of the server, without the
    descriptions. `find` lists the directories, each to its own depth, and `tree`
    draws them:

    ``` bash
    # Display the filesystem tree
    {
        sudo find /etc/luks /var/lib/docker -maxdepth 0 -type d -printf '%p/\n'
        sudo find /home /srv/apps /srv/backups /srv/storage/private -maxdepth 1 -type d -printf '%p/\n'
        sudo find /srv/storage/public -maxdepth 4 -type d -printf '%p/\n'
    } | sed 's#^/##' | LC_ALL=C tree --fromfile --dirsfirst -A -F -a .
    ```

    New users and applications appear automatically. The command may wake the hard
    disks up.

```text
./
├── etc/
│   └── luks/
├── home/
│   ├── debian/
│   ├── heaspery/
│   └── ludelafo/
├── srv/
│   ├── apps/
│   │   ├── adguard-home/
│   │   ├── beszel/
│   │   ├── doco-cd/
│   │   ├── gatus/
│   │   ├── pocket-id/
│   │   ├── samba/
│   │   ├── syncthing-ludelafo/
│   │   ├── traefik/
│   │   └── wg-easy/
│   ├── backups/
│   │   ├── heaspery/
│   │   └── ludelafo/
│   └── storage/
│       ├── private/
│       │   ├── debian/
│       │   ├── heaspery/
│       │   ├── ludelafo/
│       │   └── shared/
│       └── public/
│           ├── media/
│           │   ├── listening/
│           │   │   ├── audiobooks/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── audiobooks/
│           │   │   ├── music/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── music/
│           │   │   ├── podcasts/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── podcasts/
│           │   │   └── soundtracks/
│           │   │       ├── .to\ sort/
│           │   │       ├── soundtracks/
│           │   ├── playing/
│           │   │   ├── apple/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── generic\ apple\ games/
│           │   │   │   ├── mac\ os\ x-based-specific\ (2001)/
│           │   │   │   └── macos-based-specific\ (2016)/
│           │   │   ├── linux/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── android-based-specific\ (2008)/
│           │   │   │   ├── debian-based-specific\ (1993)/
│           │   │   │   ├── generic\ linux\ games/
│           │   │   │   ├── pacman-based-specific\ (2002)/
│           │   │   │   ├── rpm-based-specific\ (1995)/
│           │   │   │   └── slackware-based-specific\ (1993)/
│           │   │   ├── microsoft/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── generic\ microsoft\ games/
│           │   │   │   ├── ms-dos-based-specific\ (1981)/
│           │   │   │   ├── windows\ 3x-based-specific\ (1990)/
│           │   │   │   ├── windows\ 9x-based-specific\ (1995)/
│           │   │   │   ├── windows\ nt-based-specific\ (1995)/
│           │   │   │   ├── xbox\ (2001)/
│           │   │   │   ├── xbox\ 360\ (2005)/
│           │   │   │   └── xbox\ series\ s-x\ (2020)/
│           │   │   ├── nintendo/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── game\ boy\ advance\ (multiboot)\ (2001)/
│           │   │   │   ├── gameboy\ (1989)/
│           │   │   │   ├── gameboy\ advance\ (2001)/
│           │   │   │   ├── gameboy\ color\ (1998)/
│           │   │   │   ├── hacks\ and\ remakes/
│           │   │   │   ├── new\ nintendo\ 3ds\ (2014)/
│           │   │   │   ├── nintendo\ 3ds\ (2011)/
│           │   │   │   ├── nintendo\ 3ds\ eshop\ (2011)/
│           │   │   │   ├── nintendo\ 64\ (1996)/
│           │   │   │   ├── nintendo\ ds\ (2004)/
│           │   │   │   ├── nintendo\ dsi\ (2008)/
│           │   │   │   ├── nintendo\ dsiware\ (2008)/
│           │   │   │   ├── nintendo\ entertainment\ system\ (1983)/
│           │   │   │   ├── nintendo\ gamecube\ (2001)/
│           │   │   │   ├── nintendo\ switch\ (2017)/
│           │   │   │   ├── pokemon\ mini\ (2001)/
│           │   │   │   ├── super\ nintendo\ entertainment\ system\ (1990)/
│           │   │   │   ├── virtual\ boy\ (1995)/
│           │   │   │   ├── wii\ (2006)/
│           │   │   │   └── wii\ u\ (2012)/
│           │   │   └── sony/
│           │   │       ├── .to\ sort/
│           │   │       ├── playstation\ (1994)/
│           │   │       ├── playstation\ 2\ (2000)/
│           │   │       ├── playstation\ 3\ (2006)/
│           │   │       ├── playstation\ 4\ (2013)/
│           │   │       ├── playstation\ 5\ (2020)/
│           │   │       ├── playstation\ portable\ (2004)/
│           │   │       └── playstation\ vita\ (2011)/
│           │   ├── reading/
│           │   │   ├── bandes\ dessinees/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── bandes\ dessinees/
│           │   │   ├── comics/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── comics/
│           │   │   ├── fiction/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── fiction/
│           │   │   ├── magazines/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── magazines/
│           │   │   ├── manga/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── manga/
│           │   │   ├── non-fiction/
│           │   │   │   ├── .to\ sort/
│           │   │   │   └── non-fiction/
│           │   │   └── poetry/
│           │   │       ├── .to\ sort/
│           │   │       └── poetry/
│           │   └── watching/
│           │       ├── movies/
│           │       │   ├── .to\ sort/
│           │       │   └── movies/
│           │       ├── tv\ shows/
│           │       │   ├── .to\ sort/
│           │       │   └── tv\ shows/
│           │       ├── wallpapers/
│           │       │   ├── .to\ sort/
│           │       │   └── wallpapers/
│           │       └── youtube/
│           │           ├── .to\ sort/
│           │           └── youtube/
│           ├── software/
│           │   ├── operating\ systems/
│           │   │   ├── apple/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── mac\ os\ x-based\ (2001)/
│           │   │   │   ├── macos-based\ (2016)/
│           │   │   │   └── other\ apple\ operating\ systems/
│           │   │   ├── linux/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── android-based\ (2008)/
│           │   │   │   ├── debian-based\ (1993)/
│           │   │   │   ├── other\ linux\ operating\ systems/
│           │   │   │   ├── pacman-based\ (2002)/
│           │   │   │   ├── rpm-based\ (1995)/
│           │   │   │   └── slackware-based\ (1993)/
│           │   │   └── microsoft/
│           │   │       ├── .to\ sort/
│           │   │       ├── ms-dos-based\ (1981)/
│           │   │       ├── other\ microsoft\ operating\ systems/
│           │   │       ├── windows\ 3x-based\ (1990)/
│           │   │       ├── windows\ 9x-based\ (1995)/
│           │   │       └── windows\ nt-based\ (1995)/
│           │   ├── software/
│           │   │   ├── apple/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── generic\ apple\ software/
│           │   │   │   ├── mac\ os\ x-based-specific\ (2001)/
│           │   │   │   └── macos-based-specific\ (2016)/
│           │   │   ├── linux/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── android-based-specific\ (2008)/
│           │   │   │   ├── debian-based-specific\ (1993)/
│           │   │   │   ├── generic\ linux\ software/
│           │   │   │   ├── pacman-based-specific\ (2002)/
│           │   │   │   ├── rpm-based-specific\ (1995)/
│           │   │   │   └── slackware-based-specific\ (1993)/
│           │   │   ├── microsoft/
│           │   │   │   ├── .to\ sort/
│           │   │   │   ├── generic\ microsoft\ software/
│           │   │   │   ├── ms-dos-based-specific\ (1981)/
│           │   │   │   ├── windows\ 3x-based-specific\ (1990)/
│           │   │   │   ├── windows\ 9x-based-specific\ (1995)/
│           │   │   │   └── windows\ nt-based-specific\ (1995)/
│           │   │   └── nintendo/
│           │   │       └── gameboy\ advance\ (2001)/
│           │   └── updates\ and\ firmware/
│           │       ├── apple/
│           │       │   ├── generic\ apple\ updates/
│           │       │   ├── mac\ os\ x-based-specific\ (2001)/
│           │       │   └── macos-based-specific\ (2016)/
│           │       ├── e-readers/
│           │       │   └── kobo/
│           │       ├── linux/
│           │       │   ├── android-based-specific\ (2008)/
│           │       │   ├── debian-based-specific\ (1993)/
│           │       │   ├── generic\ linux\ updates/
│           │       │   ├── pacman-based-specific\ (2002)/
│           │       │   ├── rpm-based-specific\ (1995)/
│           │       │   └── slackware-based-specific\ (1993)/
│           │       ├── microsoft/
│           │       │   ├── generic\ microsoft\ updates/
│           │       │   ├── ms-dos-based-specific\ (1981)/
│           │       │   ├── windows\ 3x-based-specific\ (1990)/
│           │       │   ├── windows\ 9x-based-specific\ (1995)/
│           │       │   ├── windows\ nt-based-specific\ (1995)/
│           │       │   ├── xbox\ (2001)/
│           │       │   ├── xbox\ 360\ (2005)/
│           │       │   └── xbox\ series\ s-x\ (2020)/
│           │       ├── nintendo/
│           │       │   ├── game\ boy\ advance\ (multiboot)\ (2001)/
│           │       │   ├── gameboy\ (1989)/
│           │       │   ├── gameboy\ advance\ (2001)/
│           │       │   ├── gameboy\ color\ (1998)/
│           │       │   ├── new\ nintendo\ 3ds\ (2014)/
│           │       │   ├── nintendo\ 3ds\ (2011)/
│           │       │   ├── nintendo\ 3ds\ eshop\ (2011)/
│           │       │   ├── nintendo\ 64\ (1996)/
│           │       │   ├── nintendo\ ds\ (2004)/
│           │       │   ├── nintendo\ dsi\ (2008)/
│           │       │   ├── nintendo\ dsiware\ (2008)/
│           │       │   ├── nintendo\ entertainment\ system\ (1983)/
│           │       │   ├── nintendo\ gamecube\ (2001)/
│           │       │   ├── nintendo\ switch\ (2017)/
│           │       │   ├── pokemon\ mini\ (2001)/
│           │       │   ├── super\ nintendo\ entertainment\ system\ (1990)/
│           │       │   ├── virtual\ boy\ (1995)/
│           │       │   ├── wii\ (2006)/
│           │       │   └── wii\ u\ (2012)/
│           │       └── sony/
│           │           ├── playstation\ (1994)/
│           │           ├── playstation\ 2\ (2000)/
│           │           ├── playstation\ 3\ (2006)/
│           │           ├── playstation\ 4\ (2013)/
│           │           ├── playstation\ 5\ (2020)/
│           │           ├── playstation\ portable\ (2004)/
│           │           └── playstation\ vita\ (2011)/
│           └── temp/
└── var/
    └── lib/
        └── docker/
```

The data of the applications (databases, configurations, certificates) is small
and accessed all the time: on the system disk, it does not keep the hard disks
awake (see
[Spin down the disks](../../03-software/03-power-saving/index.md#spin-down-the-disks)),
and it is not reachable from the Samba shares. The hard disks only hold the
large files of the users, and are only woken up when these files are used.

Each user has a `~/storage` link to their private directory (see
[Users and groups](../../03-software/07-users-and-groups/index.md){data-preview}).
The configuration files that do not change at runtime (for example, the
configuration of Traefik, Gatus or Dynacat) are not stored on the disks: they
are deployed from the
[Git repository](../../01-getting-started/03-git-repository/index.md){data-preview}.
The paths of each application are set in the deployment configuration of the
server (`apps/doco-cd/.doco-cd.nas.yaml`).
