import networkx as nx
import random
import matplotlib.pyplot as plt

NW = nx.erdos_renyi_graph(n=20, p=0.3)  # 20 nodes 30% chance of edge 

# Initializing all nodes as safe
for node in NW.nodes:
    NW.nodes[node]['status'] = 'safe'
    NW.nodes[node]['risk_score'] = 0.0

# Choosing the initial access point
initial_breach = random.choice(list(NW.nodes))
NW.nodes[initial_breach]['status'] = 'infected'
NW.nodes[initial_breach]['risk_score'] = 1.0

# attack propagation
def attack_propagation():
    infected_nodes = [node for node in NW.nodes if NW.nodes[node]['status'] == 'infected']
    for node in infected_nodes:
        for neighbor in NW.neighbors(node):
            if NW.nodes[neighbor]['status'] == 'safe':
                if random.random() < 0.4:  # 40% chance of infecting neighbor
                    NW.nodes[neighbor]['status'] = 'at_risk'
                    NW.nodes[neighbor]['risk_score'] = 0.7

for _ in range(5):
    attack_propagation()

# Assignning colors based on status
node_colors = []
for node in NW.nodes:
    if NW.nodes[node]['status'] == 'safe':
        node_colors.append('green')
    elif NW.nodes[node]['status'] == 'infected':
        node_colors.append('red')
    else:
        node_colors.append('yellow')

plt.figure(figsize=(10, 7))
nx.draw(NW, with_labels=True, node_size=500, node_color=node_colors, font_weight='bold', font_size=12)
plt.title('Lateral Movement Simulation')
plt.show()

print("\nNode Status Report:")
for node in NW.nodes(data=True):
    print(f"Node {node[0]}: Status = {node[1]['status']}, Risk Score = {node[1]['risk_score']}")
