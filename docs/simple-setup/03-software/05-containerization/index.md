---
icon: lucide/container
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

    Docker only supports firewall rules created with `iptables` (`iptables-nft` or `iptables-legacy`) and added to the `DOCKER-USER` chain. Rules created directly with `nft` are not supported once Docker is installed. See [Firewall](../04-firewall/index.md) and the [Docker documentation](https://docs.docker.com/engine/network/packet-filtering-firewalls/).

## Send the logs to journald

By default, Docker stores the logs of the containers in its own files. They are
sent to journald instead, so the logs of the containers and of the system are in
the same place:

```bash
# Send the containers logs to journald
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{
  "log-driver": "journald"
}
EOF

# Enable and start Docker
sudo systemctl enable docker
sudo systemctl restart docker
```

To check, `docker info --format '{{.LoggingDriver}}'` displays `journald`.
