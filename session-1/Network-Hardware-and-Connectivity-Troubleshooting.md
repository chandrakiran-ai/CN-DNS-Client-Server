# Session 1: Network Hardware and Connectivity Troubleshooting

## 1. Aim
To identify standard network hardware components such as Network Interface Cards (NICs), switches, routers, and cables, and to use network configuration and diagnostic commands to troubleshoot connectivity issues in a small office network.

## 2. Network Hardware Components

### Network Interface Card (NIC)
A NIC is the hardware interface that allows a computer or other device to connect to a network. It may provide a wired Ethernet or wireless connection. Each network interface has a MAC address used for local network communication.

### Switch
A switch connects multiple devices within the same local area network (LAN). It learns MAC addresses and forwards Ethernet frames to the appropriate port.

### Router
A router connects different networks and forwards packets between them. In a small office, it commonly connects the office LAN to the internet and may provide NAT, DHCP, and firewall services.

### Network Cables
Ethernet cables, commonly twisted-pair Cat5e or Cat6, connect devices to switches or routers. A damaged cable, loose connector, or faulty port can cause connectivity problems.

### Modem / ONT
A modem or optical network terminal (ONT) provides the connection to the internet service provider. The router usually connects to this device on its WAN side.

### Wireless Access Point
An access point provides Wi-Fi connectivity and bridges wireless devices to the wired LAN.

## 3. Example Small Office Network
A typical setup is:

`Internet → Modem/ONT → Router → Switch → PCs / Printer / Server`

A wireless access point can connect to the switch or router to provide Wi-Fi to laptops and phones.

## 4. Network Configuration Commands

| Command | Purpose | Example |
|---|---|---|
| `ipconfig` | Displays Windows IP configuration | `ipconfig /all` |
| `ipconfig /release` | Releases the current DHCP IPv4 address | `ipconfig /release` |
| `ipconfig /renew` | Requests a new DHCP address | `ipconfig /renew` |
| `ipconfig /flushdns` | Clears the DNS resolver cache | `ipconfig /flushdns` |
| `getmac` | Displays MAC addresses | `getmac /v` |
| `ip addr` | Displays interface addresses on Linux | `ip addr` |
| `ip route` | Displays the Linux routing table | `ip route` |

## 5. Network Diagnostic Commands

| Command | Purpose | Example |
|---|---|---|
| `ping` | Tests reachability and round-trip time | `ping 192.168.1.1` |
| `tracert` / `traceroute` | Shows network hops to a destination | `tracert example.com` |
| `nslookup` | Checks DNS name resolution | `nslookup example.com` |
| `arp -a` | Displays the local ARP cache | `arp -a` |
| `netstat` | Displays connections and listening ports | `netstat -ano` |
| `pathping` | Traces route and measures packet loss on Windows | `pathping example.com` |

## 6. Step-by-Step Troubleshooting
1. Check that devices are powered on and Ethernet cables are firmly connected. Check link/activity LEDs.
2. Confirm that the NIC is enabled and detected by the operating system.
3. Run `ipconfig /all` on Windows. Verify the IP address, subnet mask, default gateway, and DNS server.
4. Test the local TCP/IP stack with `ping 127.0.0.1`.
5. Ping the computer's own IP address.
6. Ping another local device and then the default gateway (for example, `ping 192.168.1.1`).
7. Test internet reachability by pinging a known public IP address.
8. If public IP access works but domain names fail, check DNS using `nslookup example.com`.
9. Use `tracert` or `traceroute` to identify where packets stop progressing.
10. Apply the appropriate fix, repeat the tests, and record the result.

## 7. Common Problems and Solutions

| Problem | Possible solution |
|---|---|
| No link light or cable disconnected | Reseat both ends, try a known-good cable, and check the switch/router port. |
| Windows shows a 169.254.x.x address | Check DHCP service/router and try `ipconfig /renew`. |
| Wrong IP address or subnet | Verify DHCP settings or correct the static IP, subnet mask, and gateway. |
| Local devices work but internet does not | Check the default gateway, router WAN status, modem/ONT, and ISP connection. |
| Public IP works but domain names fail | Check DNS settings and test with `nslookup`. |
| Intermittent or slow connection | Inspect cables and ports, Wi-Fi signal/interference, and router/switch load. |

## 8. Precautions
- Record the original IP configuration before changing settings.
- Avoid assigning duplicate static IP addresses.
- Do not unplug network equipment while it is in use unless the change is approved.
- Do not expose passwords or sensitive network details in screenshots or reports.
- Troubleshoot only networks you are authorized to manage.

## 9. Result
The standard components of a small office network were identified. Network configuration and diagnostic commands were studied as a systematic way to isolate physical, LAN, routing, internet, and DNS connectivity problems.
