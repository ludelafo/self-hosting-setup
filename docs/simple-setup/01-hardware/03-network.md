---
icon: lucide/network
comments: true
---

# Network

The ISP provides a 10 Gbps fiber connection. They provide a
[yallo Home Fiber Box 2](https://support.yallo.ch/en/ZvauVBEAACUAgSSU-installation-home-fiber-box-2) router
with a dedicated 10 GbE port.

The local network is configured as follows:

- A single subnet with the `192.168.1.0/24` range.
- The router has a fixed `192.168.1.1` IP address.
- The server is connected to the router via the 10 GbE connection.
- The server has a fixed `192.168.1.2` IP address.
- The server is configured to provide DHCP and DNS services for the local
  network from range `192.168.1.11` to `192.168.1.249` with a subnet mask of
  `255.255.255.0` and a default gateway of `192.168.1.1`. The DNS server for the
  local network is set with a primary DNS server of `192.168.1.2`.
- WiFi is enabled on the router.

!!! question

    I would like to isolate some devices on a separate VLAN, but I have no experience with VLANs and I do not know if the router supports it. I will have to look into this.

## Router settings

The following sections present the network settings that can be configured on
the router, and how I configured them.

One quirk about this router is that it does not allow you to configure all the
network settings.

### Wireless

#### Wireless signal

![Wireless Signal](../../images/simple-setup/01-hardware/03-network/wireless-signal.png){loading=lazy}

Channel optimization is set to automatic, as I do not want to manually set the
channel. The router will automatically select the best channel for the wireless
network given the current wireless environment.

#### Security

![Wireless Security](../../images/simple-setup/01-hardware/03-network/wireless-security.png){loading=lazy}

A strong password is set for the wireless network with latest WPA2 and WPA3
security.

#### Guest network

![Guest Network](../../images/simple-setup/01-hardware/03-network/guest-network.png){loading=lazy}

Guest network is disabled, as it is not needed.

#### WPS

![WPS](../../images/simple-setup/01-hardware/03-network/wps.png){loading=lazy}

WPS is disabled, as it is not needed and can be a security risk.

### Security

#### Firewall

![Firewall](../../images/simple-setup/01-hardware/03-network/firewall-settings.png){loading=lazy}

Firewall is enabled, whatever that means for this router.

#### MAC filtering

![MAC Filtering](../../images/simple-setup/01-hardware/03-network/mac-filtering.png){loading=lazy}

No MAC filtering is set, as it is not needed and can be spoofed.

#### IP and port filtering

![IP and Port Filtering](../../images/simple-setup/01-hardware/03-network/ip-and-port-filtering.png){loading=lazy}

No IP and port filtering is set, as it is not needed.

#### Port forwarding

![Port Forwarding](../../images/simple-setup/01-hardware/03-network/port-forwarding.png){loading=lazy}

Here, only WireGuard is allowed to pass through the firewall, as it is the only
service that needs to be accessed from the internet.

#### Port triggering

![Port Triggering](../../images/simple-setup/01-hardware/03-network/port-triggering.png){loading=lazy}

No port triggering is set, as it is not needed.

#### DMZ

![DMZ](../../images/simple-setup/01-hardware/03-network/dmz.png){loading=lazy}

No DMZ is set, as it is not needed and can be a security risk. I prefer to use
port forwarding for the services that need to be accessed from the internet.

### DHCP

![DHCP](../../images/simple-setup/01-hardware/03-network/dhcp-settings.png){loading=lazy}

Here is one of the quirks I was talking about: the router does not allow you to
configure all DHCP settings. You can only use the `192.168.0.0/16` range, and
you cannot change the subnet mask or the default gateway. This is not a big
deal, as I only need to set a static IP for the server, but it is a bit
annoying.

You cannot change the DNS servers either...

### UPnP

![UPnP](../../images/simple-setup/01-hardware/03-network/upnp.png){loading=lazy}

UPnP is disabled, as it is not needed and can be a security risk.

### DDNS

![DDNS](../../images/simple-setup/01-hardware/03-network/ddns.png){loading=lazy}

DDNS is disabled as I will use my own domain name with a CNAME record pointing
to the server's IP address. This is more flexible and allows me to use a custom
domain name for my services.

### Info

![Info](../../images/simple-setup/01-hardware/03-network/info.png){loading=lazy}

The info page shows the current network settings of the router. The WAN IP
address is the public IP address assigned by the ISP, the default gateway, and
the DNS servers used by the router.

As I have found out, yallo can set an IPv6 DNS server that devices might use
instead of the IPv4 one I set locally.

After a call with yallo support, they were able to remove the IPv6 DNS server
from the router, and now all devices on the local network use the DNS server I
set on the server, using IPv4.

The info page was very helpful to troubleshoot this very specific issue.
