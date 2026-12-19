---
icon: lucide/globe
---

# DNS and DHCP

The DNS server translates the domain names (e.g. `navidrome.m3w.ch`) into IP
addresses. The DHCP server gives each device of the network its IP address, the
gateway and the DNS server to use.

Both are provided by [AdGuard Home](https://adguard.com/adguard-home.html),
which runs on the NAS. It resolves the domain names of the applications to the
NAS from the local network, and blocks the ads and trackers for every device of
the network, without installing anything on them.

| Setting      | Value                             |
| ------------ | --------------------------------- |
| DNS server   | `192.168.1.2` (the NAS)           |
| DHCP range   | `192.168.1.11` to `192.168.1.249` |
| Gateway      | `192.168.1.1` (the router)        |
| Local domain | `m3w.ch`                          |
| Interface    | <https://adguard.m3w.ch>          |

## Deploy AdGuard Home

AdGuard Home uses the network of the NAS directly (`network_mode: host`): the
DHCP server must receive the broadcasts of the devices, and the DNS server must
answer on port `53` of the NAS.

It runs as `root`, as it cannot listen on port `53` otherwise on the network of
the NAS, but with only the capabilities it needs: listen on the ports below
`1024` (`NET_BIND_SERVICE`) and receive the DHCP requests (`NET_RAW`).

```yaml
services:
  adguard-home:
    container_name: ${ADGUARD_HOME_CONTAINER_NAME}
    image: adguard/adguardhome:v1.0.2
    restart: unless-stopped
    read_only: true
    tmpfs:
      - /tmp
    cap_drop:
      - ALL
    cap_add:
      - NET_BIND_SERVICE
      - NET_RAW
    security_opt:
      - no-new-privileges:true
    mem_limit: 512m
    pids_limit: 256
    network_mode: host
    volumes:
      - ${ADGUARD_HOME_CONFIG_PATH}:/opt/adguardhome/conf
      - ${ADGUARD_HOME_DATA_PATH}:/opt/adguardhome/work/data
```

It is deployed by [Doco-CD](../01-configuration-management/index.md) with the
following entry of `apps/doco-cd/.doco-cd.nas.yaml`:

```yaml
---
# AdGuard Home
name: adguard-home
working_dir: apps/adguard-home
environment:
  ADGUARD_HOME_FQDN: adguard.m3w.ch
  ADGUARD_HOME_CONTAINER_NAME: adguard-home
  ADGUARD_HOME_CONFIG_PATH: /srv/apps/adguard-home/config
  ADGUARD_HOME_DATA_PATH: /srv/apps/adguard-home/data
```

On the first start, configure AdGuard Home from its web interface, at
`http://192.168.1.2:3000`. Set the port of the web interface to `8053`, so it
does not conflict with the reverse proxy on ports `80` and `443`.

As AdGuard Home is not on the network of the reverse proxy, the reverse proxy
reaches it with a route of its dynamic configuration (see
[Reverse proxy](../03-reverse-proxy/index.md)):

```yaml
http:
  routers:
    adguard-home:
      rule: "Host(`adguard.m3w.ch`)"
      entryPoints:
        - "websecure"
      service: adguard-home

  services:
    adguard-home:
      loadBalancer:
        servers:
          - url: "http://192.168.1.2:8053"
```

## Configure the DNS server

The rest of the configuration is set in the `AdGuardHome.yaml` file of the
configuration directory. AdGuard Home is stopped while the file is edited, as it
overwrites the file on exit:

```bash
docker stop adguard-home
sudo nano /srv/apps/adguard-home/config/AdGuardHome.yaml
docker start adguard-home
```

The custom filtering rules resolve `m3w.ch` and all its subdomains to the NAS,
so the applications are reached directly on the local network:

```yaml
user_rules:
  - "## m3w.ch"
  - "||m3w.ch^$dnsrewrite=192.168.1.2,dnstype=~CNAME|~NS|~SOA|~TXT"
  - "## PlayStation Network"
  - "||akadns.net^"
  - "||akamai.net^"
  - "||edgesuite.net^"
  - "||playstation.com^"
  - "||playstation.net^"
  - "||psndl.net^"
  - "## Sony PlayStation 5: resolve every domain to the NAS (served by
    FrankenPHP)"
  - "||*^$client='192.168.1.8',dnsrewrite=192.168.1.2"
```

Thanks to the first rule, a new application needs no change of the DNS server:
its subdomain already resolves to the NAS. The other rules block the PlayStation
Network and redirect every request of the PlayStation 5 to the NAS.

## Configure the DHCP server

Only one DHCP server must answer on the network: the DHCP server of the router
is disabled, and AdGuard Home gives the IP addresses instead. The configuration
matches the [network](../../02-hardware/03-network/index.md):

```yaml
dhcp:
  enabled: true
  interface_name: nic0
  local_domain_name: m3w.ch
  dhcpv4:
    gateway_ip: 192.168.1.1
    subnet_mask: 255.255.255.0
    range_start: 192.168.1.11
    range_end: 192.168.1.249
    lease_duration: 86400
    icmp_timeout_msec: 1000
    options:
      - 6 ips 192.168.1.2,192.168.1.2
  dhcpv6:
    range_start: ""
    lease_duration: 86400
    ra_slaac_only: false
    ra_allow_slaac: false
```

The option `6` sets the DNS server given to the devices
([RFC 2132](https://datatracker.ietf.org/doc/html/rfc2132#section-3.8)): the NAS
itself.

Once AdGuard Home runs, the NAS uses it as its own DNS server too (see
[Configure the network](../../03-software/02-operating-system/index.md#configure-the-network)).

To check, from a device of the network, `nslookup navidrome.m3w.ch` returns
`192.168.1.2`, and the device appears in the list of the DHCP clients of AdGuard
Home.

??? info "Resources"

    - <https://adguard.com/adguard-home.html>
    - <https://github.com/adguardTeam/adGuardHome/wiki/DHCP>
    - <https://datatracker.ietf.org/doc/html/rfc2132#section-3.8>
