---
icon: lucide/container
comments: true
---

# Containerization

All the applications of the server run in containers with
[Docker](https://www.docker.com/) and its Compose plugin. Each application is
described in a Compose file, which makes it easy to install, update and remove
without affecting the rest of the server.

## Install Docker

Docker is installed from its official APT repository, which provides more recent
versions than the Debian repository.

```bash
# Download the Docker GPG key and check its checksum
sudo install --directory --mode 0755 /etc/apt/keyrings
sudo curl --fail --silent --show-error --location https://download.docker.com/linux/debian/gpg --output /etc/apt/keyrings/docker.asc
echo "1500c1f56fa9e26b9b8f42452a553675796ade0807cdce11975eb98170b3a570  /etc/apt/keyrings/docker.asc" | sha256sum --check
sudo chmod 0644 /etc/apt/keyrings/docker.asc

# Add the Docker APT repository for the current Debian version and architecture
# (run it again after upgrading Debian, to update `Suites`)
sudo tee /etc/apt/sources.list.d/docker.sources > /dev/null << EOF
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: $(. /etc/os-release && echo "$VERSION_CODENAME")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

# Install Docker with its Compose plugin
sudo apt update
sudo apt install --yes docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

To check, `cat /etc/apt/sources.list.d/docker.sources` displays the Debian
version (`Suites: trixie`) and the architecture (`Architectures: amd64`) of the
server, and the following commands work:

```bash
# Run a test container: it displays "Hello from Docker!", then is removed
sudo docker run --rm hello-world
sudo docker image rm hello-world

# Display the version of the Compose plugin
docker compose version
```

!!! warning "Docker and the firewall"

    Docker manages its own firewall rules to publish the ports of the containers. These ports bypass the rules of firewalls such as `ufw` or `firewalld`, so a published port is reachable even if the firewall seems to block it.

    Docker only supports firewall rules created with `iptables` (`iptables-nft` or `iptables-legacy`) and added to the `DOCKER-USER` chain. Rules created directly with `nft` are not supported once Docker is installed. See [Firewall](../05-firewall/index.md) and the [Docker documentation](https://docs.docker.com/engine/network/packet-filtering-firewalls/).

## Configure Docker

The configuration of Docker (`/etc/docker/daemon.json`) changes three defaults:

- `log-driver`: by default, Docker stores the logs of the containers in its own
  files. They are sent to journald instead, so the logs of the containers and of
  the system are in the same place.
- `no-new-privileges`: the processes of every container cannot gain more
  privileges (e.g. with `setuid` programs), including the containers started
  outside of the repository (e.g. the bootstrap of Doco-CD or a test container).
  The Compose files also set it for each application (see
  [Harden the containers](#harden-the-containers)).
- `live-restore`: the containers keep running while Docker restarts (e.g. during
  an update of Docker).

```bash
# Configure Docker
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{
  "log-driver": "journald",
  "no-new-privileges": true,
  "live-restore": true
}
EOF

# Enable and start Docker
sudo systemctl enable docker
sudo systemctl restart docker
```

To check, the following command displays `journald true` and the security
options, including `name=no-new-privileges`:

```bash
docker info --format '{{.LoggingDriver}} {{.LiveRestoreEnabled}} {{.SecurityOptions}}'
```

!!! note

    On a server that already runs containers, this restart of Docker still stops them: `live-restore` only applies from the next restart. They start again by themselves (`restart: unless-stopped`).

## Harden the containers

By default, a container runs as `root`, with a writable file system and a set of
Linux capabilities that it rarely needs. The Compose file of each application
removes what it does not need, so a compromised application can do as little as
possible:

```yaml
services:
  gatus:
    # A user of its own, without account on the server (see Users and groups)
    user: ${GATUS_UID}:${GATUS_GID}
    # The file system of the container is read-only: the application only
    # writes in its volumes, and in `tmpfs` directories (in memory) if needed
    read_only: true
    # No Linux capability: add back only the ones the application needs
    cap_drop:
      - ALL
    # The processes cannot gain more privileges (e.g. with `setuid` programs)
    security_opt:
      - no-new-privileges:true
    # Limit the memory and the number of processes, so an application cannot
    # exhaust the resources of the server
    mem_limit: 256m
    pids_limit: 256
```

Not every application supports all of them: an application that needs `root`
(AdGuard Home, Samba, WireGuard Easy, the Beszel agent, resticprofile and
Doco-CD) keeps it, with only the capabilities it needs. The users of the
applications are listed in
[Users and groups](../07-users-and-groups/index.md#users-of-the-applications).
Traefik has no read-only file system, as Docker Compose cannot write the
configuration files defined in a Compose file (`configs` with `content`) in a
read-only container; as it runs without `root` and without capabilities, it
cannot change the files of its image anyway. Samba has no read-only file system
either, as its image writes its configuration and its users in `/etc` on every
start.

When an application does not start after a change, its logs
(`docker logs <container>`) tell what is missing:

- `Permission denied`: the data directory does not belong to the user of the
  application (see
  [Users of the applications](../07-users-and-groups/index.md#users-of-the-applications)).
- `Read-only file system`: the application writes outside its volumes. Add the
  directory as a `tmpfs` (e.g. `tmpfs: [/tmp]`).
- `Operation not permitted`: a capability is missing. Add it with `cap_add`.
