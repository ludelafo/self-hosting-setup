---
icon: lucide/brick-wall
comments: true
---

# Firewall

The NAS is protected by two firewalls:

- The firewall of the [router](../../02-hardware/03-network/index.md#firewall),
  which blocks everything coming from the internet, except the ports forwarded
  to the NAS (only WireGuard, see
  [Port forwarding](../../02-hardware/03-network/index.md#port-forwarding)).
- The firewall of the NAS, which only accepts the services that must be
  reachable from the local network.

## Choose the firewall

The firewall is [ufw](https://launchpad.net/ufw) (Uncomplicated Firewall). It is
simple to configure and creates its rules with `iptables`, which is the only way
supported by Docker (see [Containerization](../05-containerization/index.md)).

The firewall of the NAS does not filter everything, as the services are reached
in two ways:

| Reached through               | Services                                                                   | Filtered by ufw |
| ----------------------------- | -------------------------------------------------------------------------- | --------------- |
| The network of the NAS (host) | SSH, AdGuard Home (DNS, DHCP and web interface), Samba                     | Yes             |
| A port published by Docker    | Traefik (80, 443 and 25565), WireGuard (51820/udp), qBittorrent, Syncthing | No              |

!!! warning

    The ports published by Docker bypass the rules of ufw: they are reachable from the local network even if ufw seems to block them. From the internet, they are only reachable if the router forwards them. To limit who can reach a container, do not publish its port and expose it through Traefik instead.

## Configure the firewall

The rules only accept the services of the NAS from the local network
(`192.168.1.0/24`) and from the Docker networks (`172.16.0.0/12`), which are
used by the containers to reach the services of the host:

- The containers (WireGuard clients included, as their traffic goes through the
  WireGuard container) use AdGuard Home as their DNS server.
- Traefik reaches the web interface of AdGuard Home on port `8053`.

!!! warning

    The SSH rule must be added before ufw is enabled. Keep the current SSH session open until the firewall is checked from a second session. If something is wrong, it can still be fixed from the first one.

```bash
# Install ufw
sudo apt install --yes ufw

# Refuse all incoming connections, except the ones allowed below, and allow all
# outgoing connections
sudo ufw default deny incoming
sudo ufw default allow outgoing

# SSH, from the local network only
sudo ufw allow from 192.168.1.0/24 to any port 22 proto tcp comment 'SSH'

# DNS (TCP and UDP), from the local network and the containers
sudo ufw allow from 192.168.1.0/24 to any port 53 comment 'DNS (AdGuard Home)'
sudo ufw allow from 172.16.0.0/12 to any port 53 comment 'DNS (AdGuard Home) from the containers'

# Web interface of AdGuard Home, from Traefik only
sudo ufw allow from 172.16.0.0/12 to any port 8053 proto tcp comment 'AdGuard Home web interface (Traefik)'

# DHCP, on the local network interface (the devices have no IP address yet)
sudo ufw allow in on nic0 proto udp from any port 68 to any port 67 comment 'DHCPv4 (AdGuard Home)'
sudo ufw allow in on nic0 proto udp from any port 546 to any port 547 comment 'DHCPv6 (AdGuard Home)'

# Samba, from the local network only
sudo ufw allow from 192.168.1.0/24 to any port 445 proto tcp comment 'Samba'

# Enable ufw now and on boot (`--force` skips the confirmation)
sudo ufw --force enable
```

To check:

- `sudo ufw status verbose` displays `Status: active`, the default policies
  (`deny (incoming), allow (outgoing)`) and the rules above.
- A new SSH session to the NAS works, the devices of the network still get an IP
  address and resolve domain names, and <https://adguard.m3w.ch> displays the
  web interface of AdGuard Home.

??? tip "Useful ufw commands"

    ``` bash
    # List the rules with their number
    sudo ufw status numbered

    # Delete a rule by its number
    sudo ufw delete <number>

    # Display the blocked connections
    sudo journalctl --dmesg --grep 'UFW BLOCK'

    # Disable ufw (the rules are kept)
    sudo ufw disable
    ```

??? info "Resources"

    - <https://manpages.debian.org/trixie/ufw/ufw.8.en.html>
    - <https://wiki.debian.org/Uncomplicated%20Firewall%20%28ufw%29>
    - <https://docs.docker.com/engine/network/packet-filtering-firewalls/>
