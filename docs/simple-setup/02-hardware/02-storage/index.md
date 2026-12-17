---
icon: lucide/hard-drive
comments: true
---

# Storage

The server has a 4 bays 3.5" SATA HDD + 2 bays M.2 NVMe SSD storage.

The HDDs are used for data storage, while the SSDs are used for the operating
system and its services.

In the current setup, the server is configured in the following way:

- 1 x 512 GB M.2 NVMe SSD for the operating system and its services.
- 1 x 18 TB HDD for data storage.
- 1 x 2 TB HDD for backing up the most important data.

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
        sudo find /home /srv/apps /srv/backups -maxdepth 1 -type d -printf '%p/\n'
        sudo find /srv/storage -maxdepth 3 -type d -printf '%p/\n'
    } | sed 's#^/##' | tree --fromfile --dirsfirst -A -F -a .
    ```

    New users and applications appear automatically. The command may wake the hard
    disks up.

``` text
/                                     512 GB NVMe SSD (system disk)
├── etc/luks/                         Key files and header backups of the additional disks
├── home/                             Homes of the users (configuration files only)
│   ├── debian/
│   ├── heaspery/
│   └── ludelafo/
├── var/lib/docker/                   Docker images, containers and networks
└── srv/
    ├── apps/                         Data of the applications
    │   └── <application>/            One directory per application (database, configuration, etc.)
    ├── backups/                      2 TB HDD (backups_crypt)
    │   ├── heaspery/                 Backup repository of heaspery (resticprofile)
    │   └── ludelafo/                 Backup repository of ludelafo (resticprofile)
    └── storage/                      18 TB HDD (storage_crypt)
        ├── private/                  Private Samba share
        │   ├── heaspery/             Private directory of heaspery (backed up)
        │   │   └── data/             Files synchronized by Syncthing
        │   └── ludelafo/             Private directory of ludelafo (backed up)
        │       └── data/             Files synchronized by Syncthing
        └── public/                   Public Samba share, qBittorrent downloads
            └── media/
                └── listening/        Music library of Navidrome
```

The data of the applications (databases, configurations, certificates) is small
and accessed all the time: on the system disk, it does not keep the hard disks
awake (see
[Spin down the disks](../../03-software/02-operating-system/index.md#spin-down-the-disks)),
and it is not reachable from the Samba shares. The hard disks only hold the
large files of the users, and are only woken up when these files are used.

Each user has a `~/storage` link to their private directory (see
[Users and groups](../../03-software/06-users-and-groups/index.md){data-preview}). The
configuration files that do not change at runtime (for example, the
configuration of Traefik, Gatus or Dynacat) are not stored on the disks: they
are deployed from the
[Git repository](../../01-prerequisites/03-git-repository/index.md){data-preview}. The paths
of each application are set in the deployment configuration of the server
(`apps/doco-cd/.doco-cd.nas.yaml`).
