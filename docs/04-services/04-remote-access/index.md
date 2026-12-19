---
icon: lucide/lock
comments: true
---

# Remote access

The applications are only reachable from the local network: the router does not
forward the ports of the reverse proxy. To use them from outside the home, the
devices connect to the home network with a VPN (Virtual Private Network). This
is safer than exposing the applications to the Internet: only the VPN is
reachable, and only the devices with a key can connect to it.

The VPN is [WireGuard](https://www.wireguard.com/), a fast and simple VPN, with
[WireGuard Easy](https://github.com/wg-easy/wg-easy), which adds a web interface
to manage the clients (one per device), at <https://wireguard.m3w.ch>.

## Forward the port of the VPN

WireGuard listens on the UDP port `51820` of the NAS. It is the only port
forwarded by the router to the NAS (see
[Port forwarding](../../02-hardware/03-network/index.md#port-forwarding)).

## Deploy WireGuard Easy

WireGuard Easy needs to manage the network interfaces and the firewall rules of
the container (`NET_ADMIN`, and `NET_RAW` for the legacy `iptables` of the
image) and to forward the traffic of the clients (`ip_forward`). It joins two
networks: its own, used as the default route of the clients, and a network
shared with the reverse proxy only, for its web interface.

```yaml
networks:
  wg_easy_network:
    name: wg_easy_network
  # Network shared with Traefik only, for the web interface (no access to the
  # outside), created by Traefik
  traefik_wg-easy_network:
    external: true

services:
  wg-easy:
    container_name: ${WG_EASY_CONTAINER_NAME}
    image: ghcr.io/wg-easy/wg-easy:15.5
    restart: unless-stopped
    environment:
      - INSECURE=false
    networks:
      # https://github.com/wg-easy/wg-easy/issues/2208#issuecomment-3398654919
      wg_easy_network:
        interface_name: eth0
        gw_priority: 1
      traefik_wg-easy_network:
        interface_name: eth1
        gw_priority: 0
    ports:
      - 51820:51820/udp
    expose:
      - 51821
    read_only: true
    tmpfs:
      - /tmp
      - /run
    cap_drop:
      - ALL
    cap_add:
      - NET_ADMIN
      - NET_RAW
    security_opt:
      - no-new-privileges:true
    mem_limit: 256m
    pids_limit: 256
    sysctls:
      - net.ipv4.ip_forward=1
      - net.ipv4.conf.all.src_valid_mark=1
      - net.ipv6.conf.all.disable_ipv6=0
      - net.ipv6.conf.all.forwarding=1
      - net.ipv6.conf.default.forwarding=1
    volumes:
      - ${WG_EASY_CONFIG_PATH}:/etc/wireguard
```

The container cannot load the kernel modules of the NAS (no `SYS_MODULE`): the
NAS loads the `wireguard` module on boot instead.

```bash
# Load the module on boot
echo wireguard | sudo tee /etc/modules-load.d/wireguard.conf

# Load the module now
sudo modprobe wireguard
```

```yaml
---
# WireGuard Easy
name: wg-easy
working_dir: apps/wg-easy
environment:
  WG_EASY_FQDN: wireguard.m3w.ch
  WG_EASY_CONTAINER_NAME: wg-easy
  WG_EASY_CONFIG_PATH: /srv/apps/wg-easy/config
```

## Configure the VPN

On the first start, configure WireGuard Easy from its web interface
(<https://wireguard.m3w.ch>): create the administrator account and set the
public address of the home network, which the clients connect to.

Then, create one client per device. On a phone, the WireGuard application scans
the QR code of the client; on a computer, it imports its configuration file.

To check, with the VPN enabled on a phone connected to the mobile network,
<https://m3w.ch> opens the dashboard of the setup.

??? info "Resources"

    - [WireGuard](https://www.wireguard.com/)
    - [WireGuard Easy](https://github.com/wg-easy/wg-easy)
