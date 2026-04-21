import psutil

for iface, addrs in psutil.net_if_addrs().items():
    for addr in addrs:
        if addr.family.name == 'AF_INET' and not addr.address.startswith('127.'):
            print(f"Interface: {iface}")
            print(f"IP Address: {addr.address}")
            print(f"Netmask: {addr.netmask}")
