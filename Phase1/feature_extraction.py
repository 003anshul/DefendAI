
import networkx as nx
import random
import pandas as pd

NW = nx.erdos_renyi_graph(n=20, p=0.3)

for node in NW.nodes:
    NW.nodes[node]['status'] = 'safe'
    NW.nodes[node]['risk_score'] = 0.0

initial_breach = random.choice(list(NW.nodes))
NW.nodes[initial_breach]['status'] = 'infected'
NW.nodes[initial_breach]['risk_score'] = 1.0

def attack_propagation():
    infected_nodes = [n for n in NW.nodes if NW.nodes[n]['status'] == 'infected']
    for node in infected_nodes:
        for neighbor in NW.neighbors(node):
            if NW.nodes[neighbor]['status'] == 'safe' and random.random() < 0.4:
                NW.nodes[neighbor]['status'] = 'at_risk'
                NW.nodes[neighbor]['risk_score'] = 0.7

# storing feature data
log_data = []

for timestep in range(5):
    attack_propagation()
    for node in NW.nodes:
        neighbors = list(NW.neighbors(node))
        infected_neighbors = sum(1 for n in neighbors if NW.nodes[n]['status'] == 'infected')
        safe_neighbors = sum(1 for n in neighbors if NW.nodes[n]['status'] == 'safe')
        log_data.append({                                    #logging all these features  to attack_dataset.csv
            'node': node,
            'risk_score': NW.nodes[node]['risk_score'],
            'num_neighbors': len(neighbors),
            'num_infected_neighbors': infected_neighbors,
            'num_safe_neighbors': safe_neighbors,
            'status': NW.nodes[node]['status']
        })

df = pd.DataFrame(log_data)
df.to_csv("attack_dataset.csv", index=False)
print("attack_dataset.csv saved.")
