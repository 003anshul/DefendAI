# auto subnet detection
import nmap
import socket
import json
import os
import psutil

def get_local_subnet():
    addrs = psutil.net_if_addrs()
    for iface in addrs:
        for addr in addrs[iface]:
            if addr.family.name == 'AF_INET' and not addr.address.startswith('127.'):
                ip = addr.address
                netmask = addr.netmask
                ip_parts = ip.split('.')
                return f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"
    return None

subnet = get_local_subnet()
if subnet is None or subnet.startswith("169.254"):
    print("Could not auto-detect a valid subnet.")
    subnet = input("Please enter the subnet to scan (e.g., 192.168.1.0/24): ").strip()
    if not subnet:
        print("No subnet provided. Exiting.")
        exit(1)
else:
    print(f"Auto-detected subnet: {subnet}")

print(f"Scanning the network: {subnet} ...")
nm = nmap.PortScanner()
nm.scan(hosts=subnet, arguments='-sn -T4')  

devices = []
for host in nm.all_hosts():
    mac = nm[host]['addresses'].get('mac', 'N/A')
    device_info = {
        "ip": nm[host]['addresses'].get('ipv4', 'N/A'),
        "mac": mac,
        "hostname": nm[host].hostname(),
        "status": nm[host].state()
    }
    devices.append(device_info)

# Save results
with open("network_scan.json", "w") as f:
    json.dump(devices, f, indent=4)

print(f"\nScan complete. {len(devices)} devices found.")
print("Results saved to network_scan.json")
