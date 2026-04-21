import json
import networkx as nx
import matplotlib.pyplot as plt
import random

with open("network_scan.json") as f: 
    data = json.load(f)

NW = nx.Graph()

for device in data:
    ip = device.get("ip")
    ports = device.get("ports", [])
    NW.add_node(ip, status="safe", risk_score=0.0, open_ports=len(ports))

ips = list(NW.nodes)
for i in range(len(ips)):
    for j in range(i + 1, len(ips)):
        NW.add_edge(ips[i], ips[j])

initial_breach = random.choice(ips)
NW.nodes[initial_breach]['status'] = 'infected'
NW.nodes[initial_breach]['risk_score'] = 1.0

color_map = []
for node in NW.nodes:
    status = NW.nodes[node]['status']
    if status == 'safe':
        color_map.append('green')
    elif status == 'infected':
        color_map.append('red')
    else:
        color_map.append('yellow')

plt.figure(figsize=(12, 8))
nx.draw(NW, with_labels=True, node_color=color_map, node_size=800, font_size=9, font_weight='bold')
plt.title("Live Network Graph from Scan")
plt.show()
