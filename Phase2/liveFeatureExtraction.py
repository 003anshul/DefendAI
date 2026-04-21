
import networkx as nx
import pandas as pd
import json
import random
import matplotlib.pyplot as plt
import subprocess
import os

# Set base directory to current script's directory
base_dir = os.path.dirname(os.path.abspath(__file__))

# Load network scan
network_scan_path = os.path.join(base_dir, "network_scan.json")
with open(network_scan_path) as f:
    scan_data = json.load(f)

# Build graph
NW = nx.Graph()
for device in scan_data:
    ip = device.get("ip")
    ports = device.get("ports", [])
    
    # Basic risk scoring
    base_risk = len(ports) * 0.1  # more open ports → higher risk
    high_risk_ports = {22, 23, 3389}
    critical_risk = sum(1 for p in ports if p in high_risk_ports) * 0.2
    neighbor_factor = 0.0  # will calculate later
    
    NW.add_node(ip, status="safe", open_ports=len(ports), risk_score=base_risk + critical_risk)

ips = list(NW.nodes)
for i in range(len(ips)):
    for j in range(i + 1, len(ips)):
        NW.add_edge(ips[i], ips[j])

# Update neighbor factor in risk score
for node in NW.nodes:
    num_neighbors = len(list(NW.neighbors(node)))
    NW.nodes[node]['risk_score'] = min(1.0, NW.nodes[node]['risk_score'] + (num_neighbors * 0.05))

# Ask for simulation
simulate = input("Do you want to simulate a lateral movement? (yes/no): ").strip().lower()


feature_data = []
color_map = []
size_map = []
labels = {}

if simulate == "yes":
    # Infect a random node
    infected_node = random.choice(ips)
    NW.nodes[infected_node]['status'] = 'infected'
    NW.nodes[infected_node]['risk_score'] = 1.0
    # Update neighbors
    for neighbor in NW.neighbors(infected_node):
        NW.nodes[neighbor]['status'] = 'at_risk'
        NW.nodes[neighbor]['risk_score'] = min(1.0, NW.nodes[neighbor]['risk_score'] + 0.3)

# Now build feature_data, color_map, size_map, and labels for all nodes
for node in NW.nodes:
    risk = round(NW.nodes[node]['risk_score'], 2)
    num_neighbors = len(list(NW.neighbors(node)))
    if simulate == "yes":
        status = NW.nodes[node]['status']
        num_infected = sum(1 for n in NW.neighbors(node) if NW.nodes[n]['status'] == 'infected')
        num_safe = sum(1 for n in NW.neighbors(node) if NW.nodes[n]['status'] == 'safe')
        feature_data.append({
            'ip': node,
            'risk_score': risk,
            'num_neighbors': num_neighbors,
            'num_infected_neighbors': num_infected,
            'num_safe_neighbors': num_safe
        })
        # Visualization
        if status == "infected":
            color_map.append('red')
        elif status == "at_risk":
            color_map.append('yellow')
        else:
            color_map.append('green')
        labels[node] = f"{node}\n{status.capitalize()}"
    else:
        feature_data.append({
            'ip': node,
            'risk_score': risk,
            'num_neighbors': num_neighbors,
            'num_infected_neighbors': 0,
            'num_safe_neighbors': num_neighbors
        })
        color_map.append('skyblue')
        labels[node] = f"{node}\nRisk: {risk}"
    size_map.append(500 + risk * 1500)

# Save features for predictor
live_features_path = os.path.join(base_dir, "live_features.csv")
pd.DataFrame(feature_data).to_csv(live_features_path, index=False)

# Run Auto Defender if simulation
if simulate == "yes":
    auto_defender_path = os.path.join(base_dir, "autoDefender.py")
    subprocess.run(["python", auto_defender_path])

# Draw graph
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(NW)
nx.draw(NW, pos, with_labels=False, node_color=color_map, node_size=size_map)
nx.draw_networkx_labels(NW, pos, labels, font_size=8, font_weight='bold')
plt.title("Network Risk Map" if simulate == "no" else "Lateral Movement Simulation")
plt.show()

print("Feature extraction complete. Saved as live_features.csv")
