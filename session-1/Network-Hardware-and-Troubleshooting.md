# Session 1: Network Hardware and Connectivity Troubleshooting

## Aim
To identify standard network hardware components such as Network Interface Cards (NICs), switches, routers, and cables, and to use network configuration and diagnostic commands to troubleshoot connectivity issues in a small office network.

## 1. Network Hardware Components

### Network Interface Card (NIC)
A Network Interface Card is the hardware interface that allows a computer or other device to connect to a network. It may provide a wired Ethernet or wireless connection. Each network interface has a MAC address used for communication on the local network.

### Switch
A switch connects multiple devices within the same Local Area Network (LAN). It learns MAC addresses and forwards Ethernet frames to the appropriate port, helping reduce unnecessary network traffic.

### Router
A router connects different networks and forwards packets between them. In a small office, it commonly connects the office LAN to the internet. It may also provide Network Address Translation (NAT), DHCP, and basic firewall functions.

### Network Cables
Ethernet cables, commonly Cat5e or Cat6 twisted-pair cables, connect computers and other wired devices to switches or routers. Loose connectors, damaged cables, or faulty ports can cause poor or lost connectivity.

### Modem / Optical Network Terminal (ONT)
A modem or ONT provides the connection to the Internet Service Provider (ISP). The router usually connects to this device through its WAN/Internet port.

### Wireless Access Point (AP)
An access point provides Wi-Fi connectivity and connects wireless devices to the wired LAN. Some small-office routers have a built-in wireless access point.

## 2. Example Small Office Network
A typical small office network can be arranged as:

```text
Internet
   |
Modem / ONT
   |
Router
   |
Network Switch
   |-------- Desktop PCs
   |-------- Network Printer
   |-------- File Server
   |
Wireless Access Point
   |-------- Laptops and Phones
```

The modem/ONT connects to the router's WAN port. The router's LAN port connects to a switch. Computers, printers, and servers connect to the switch using Ethernet cables. Wireless devices connect through the access point.

## 3. Network Configuration Commands

| Command | Purpose | Example |
|---|---|---|
| `ipconfig` | Displays IPv4/IPv6 configuration on Windows. | `ipconfig` |
| `ipconfig /all` | Displays detailed adapter configuration, including MAC address, DHCP, gateway, and DNS. | `ipconfig /all` |
| `ipconfig /release` | Releases the current DHCP IPv4 address. | `ipconfig /release` |
| `ipconfig /renew` | Requests a new DHCP IPv4 address. | `ipconfig /renew` |
| `ipconfig /flushdns` | Clears the local DNS resolver cache. | `ipconfig /flushdns` |
| `getmac /v` | Displays MAC addresses of network adapters. | `getmac /v` |
| `ip addr` | Displays interface addresses on Linux. | `ip addr` |
| `ip route` | Displays the routing table on Linux. | `ip route` |

## 4. Network Diagnostic Commands

| Command | Purpose | Example |
|---|---|---|
| `ping` | Tests reachability and measures round-trip time. | `ping 192.168.1.1` |
| `tracert` (Windows) / `traceroute` (Linux) | Shows the network hops taken to reach a destination. | `tracert example.com` |
| `nslookup` | Queries DNS to check whether a domain resolves to an IP address. | `nslookup example.com` |
| `arp -a` | Displays the local ARP cache, mapping IPv4 addresses to MAC addresses. | `arp -a` |
| `netstat -ano` | Displays network connections, listening ports, and process IDs on Windows. | `netstat -ano` |
| `pathping` | Combines route tracing with packet-loss statistics on Windows. | `pathping example.com` |

## 5. Step-by-Step Troubleshooting Procedure

1. **Check physical connections:** Ensure devices are powered on, Ethernet connectors are firmly inserted, and link/activity lights are on.
2. **Check the NIC:** Verify that the network adapter is enabled and recognized by the operating system.
3. **Check IP configuration:** Run `ipconfig /all` on Windows. Verify the IP address, subnet mask, default gateway, and DNS server.
4. **Test the local TCP/IP stack:** Run `ping 127.0.0.1`.
5. **Test the local device address:** Ping the computer's own IP address.
6. **Test LAN connectivity:** Ping another local device and then the default gateway, for example `ping 192.168.1.1`.
7. **Test internet reachability:** Ping a known public IP address. If this works but domain names do not, investigate DNS.
8. **Test DNS resolution:** Run `nslookup example.com` and check whether a DNS server returns an address.
9. **Trace the route:** Use `tracert` or `traceroute` to identify where packets stop progressing.
10. **Apply and verify the fix:** Correct the identified issue, repeat the relevant tests, and record the result.

## 6. Common Problems and Solutions

| Problem | Possible solution |
|---|---|
| No link light or cable disconnected | Reseat both ends, try a known-good Ethernet cable, and check the switch/router port. |
| Windows shows an address beginning with `169.254` | The device may not have received a DHCP lease. Check the DHCP server/router and try `ipconfig /renew`. |
| Incorrect IP address or subnet | Check DHCP settings or correct the static IP address, subnet mask, and gateway. |
| Local devices are reachable but the internet is not | Check the default gateway, router WAN status, modem/ONT, and ISP connection. |
| Public IP addresses work but domain names do not | Check DNS settings and test with `nslookup`; flush the DNS cache if appropriate. |
| Connection is slow or intermittent | Inspect cables and ports, check Wi-Fi signal/interference, review switch/router load, and compare wired and wireless results. |

## 7. Precautions

- Do not disconnect network equipment while others depend on it unless the change is approved.
- Record the original IP configuration before changing network settings.
- Avoid assigning duplicate static IP addresses.
- Do not expose passwords or sensitive network details in screenshots or reports.
- Run diagnostic commands only on networks you are authorized to troubleshoot.

## 8. Result
The standard components of a small office network were identified. Network configuration and diagnostic commands were studied as a systematic way to isolate physical, local-network, routing, internet, and DNS connectivity problems.
