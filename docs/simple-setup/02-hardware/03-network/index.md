---
icon: lucide/network
comments: true
---

# Network

The ISP provides a
[yallo Home Fiber Box 2](https://support.yallo.ch/en/ZvauVBEAACUAgSSU-installation-home-fiber-box-2)
router with a dedicated 10 GbE port.

The local network is configured as follows:

- A single subnet with the `192.168.1.0/24` range.
- The router has a fixed `192.168.1.1` IP address.
- The server is connected to the router via the 2.5 GbE connection.[^why-2-5gbe]
- The server has a fixed `192.168.1.2` IP address.
- The server is configured to provide DHCP and DNS services for the local
  network from range `192.168.1.11` to `192.168.1.249` with a subnet mask of
  `255.255.255.0` and a default gateway of `192.168.1.1`. The DNS server for the
  local network is set with a primary DNS server of `192.168.1.2`.
- WiFi is enabled on the router.

!!! question

    Isolating some devices on a separate VLAN would be useful, but whether the router supports VLANs is still to be checked.

## Router settings

The following sections present the network settings that can be configured on
the router, and how they are configured.

One quirk about this router is that it does not allow you to configure all the
network settings.

### Wireless

#### Wireless signal

![Wireless Signal](images/wireless-signal.png){loading=lazy}

Channel optimization is set to automatic, so the channel does not have to be set
manually. The router will automatically select the best channel for the wireless
network given the current wireless environment.

#### Security

![Wireless Security](images/wireless-security.png){loading=lazy}

A strong password is set for the wireless network with latest WPA2 and WPA3
security.

#### Guest network

![Guest Network](images/guest-network.png){loading=lazy}

Guest network is disabled, as it is not needed.

#### WPS

![WPS](images/wps.png){loading=lazy}

WPS is disabled, as it is not needed and can be a security risk.

### Security

#### Firewall

![Firewall](images/firewall-settings.png){loading=lazy}

Firewall is enabled, whatever that means for this router.

#### MAC filtering

![MAC Filtering](images/mac-filtering.png){loading=lazy}

No MAC filtering is set, as it is not needed and can be spoofed.

#### IP and port filtering

![IP and Port Filtering](images/ip-and-port-filtering.png){loading=lazy}

No IP and port filtering is set, as it is not needed.

#### Port forwarding

![Port Forwarding](images/port-forwarding.png){loading=lazy}

Here, only WireGuard is allowed to pass through the firewall, as it is the only
service that needs to be accessed from the internet.

#### Port triggering

![Port Triggering](images/port-triggering.png){loading=lazy}

No port triggering is set, as it is not needed.

#### DMZ

![DMZ](images/dmz.png){loading=lazy}

No DMZ is set, as it is not needed and can be a security risk. Port forwarding
is used instead for the services that need to be accessed from the internet.

### DHCP

![DHCP](images/dhcp-settings.png){loading=lazy}

Here is one of the quirks of the router: it does not allow you to configure all
DHCP settings. You can only use the `192.168.0.0/16` range, and you cannot
change the subnet mask or the default gateway. This is not a big deal, as only
the server needs a static IP, but it is a bit annoying.

You cannot change the DNS servers either...

### UPnP

![UPnP](images/upnp.png){loading=lazy}

UPnP is disabled, as it is not needed and can be a security risk.

### DDNS

![DDNS](images/ddns.png){loading=lazy}

DDNS is disabled, as a custom domain name is used instead, with a CNAME record
pointing to the server's IP address. This is more flexible and gives the
services a custom domain name.

### LED light

![LED light](images/led-light.png){loading=lazy}

The LED light behaviour is set to manual with the intensity set to the minimum,
as the router status does not need to be visible from across the room.

### Info

![Info](images/info.png){loading=lazy}

The info page shows the current network settings of the router. The WAN IP
address is the public IP address assigned by the ISP, the default gateway, and
the DNS servers used by the router.

yallo can set an IPv6 DNS server that devices might use instead of the IPv4 one
set locally.

After a call with yallo support, they were able to remove the IPv6 DNS server
from the router, and now all devices on the local network use the DNS server
running on the server, using IPv4.

The info page was very helpful to troubleshoot this very specific issue.

<!-- Footnotes -->

[^why-2-5gbe]: The server is connected to the router via the 2.5 GbE connection to reduce power consumption and heat generation (see TODO). The bottleneck is the hard drives, which are connected via SATA capped at ~120 MB/s, and not the network so the 2.5 GbE connection is more than enough for the server's needs.
