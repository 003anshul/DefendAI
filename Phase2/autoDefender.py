
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import json
import os


# Set base directory to current script's directory
base_dir = os.path.dirname(os.path.abspath(__file__))

# Load feature data
live_features_path = os.path.join(base_dir, "live_features.csv")
df = pd.read_csv(live_features_path)

if 'predicted_label' not in df.columns and 'status' not in df.columns:
    # If neither column exists, assign all as 'safe' and proceed
    print("Warning: No predicted_label or status found. Assigning all devices as 'safe'.")
    df['predicted_label'] = 'safe'
elif 'predicted_label' not in df.columns and 'status' in df.columns:
    df['predicted_label'] = df['status']

# Load the scanned network to rebuild topology
network_scan_path = os.path.join(base_dir, "network_scan.json")
with open(network_scan_path) as f:
    scan_data = json.load(f)

# Build the graph
G = nx.Graph()
for device in scan_data:
    ip = device.get("ip")
    G.add_node(ip, status="safe")

ips = list(G.nodes)
for i in range(len(ips)):
    for j in range(i + 1, len(ips)):
        G.add_edge(ips[i], ips[j])

# Step 1: Quarantine infected devices automatically
for index, row in df.iterrows():
    ip = row['ip']
    label = row['predicted_label']
    if label.lower() == 'infected':
        if ip in G.nodes:
            G.nodes[ip]['status'] = 'quarantined'
            for neighbor in list(G.neighbors(ip)):
                G.remove_edge(ip, neighbor)

# Step 2: Ask user about quarantining at-risk devices
for index, row in df.iterrows():
    ip = row['ip']
    label = row['predicted_label']
    if label.lower() == 'at_risk':
        choice = input(f"Device {ip} is AT RISK. Do you wish to quarantine it? (yes/no): ").strip().lower()
        if choice == 'yes':
            G.nodes[ip]['status'] = 'quarantined'
            for neighbor in list(G.neighbors(ip)):
                G.remove_edge(ip, neighbor)

# Step 3: Visualize final graph
color_map = []
for node in G.nodes(data=True):
    status = node[1].get('status', 'safe')
    if status == 'quarantined':
        color_map.append('red')
    else:
        color_map.append('green')

plt.figure(figsize=(10, 7))
nx.draw(G, with_labels=True, node_color=color_map, node_size=700, font_size=9)
plt.title("Network After Automated & Manual Quarantine")
plt.show()

print("AutoDefender actions completed.")


