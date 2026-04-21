import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd
import joblib
import random

# Load trained model and encoder
model = joblib.load('../Models/infection_predictor_model.pkl')
encoder = joblib.load('../Models/label_encoder.pkl')

# Generate a new random network
NW = nx.erdos_renyi_graph(n=20, p=0.3)

# Initialize node statuses
for node in NW.nodes:
    NW.nodes[node]['status'] = 'safe'
    NW.nodes[node]['risk_score'] = 0.0

# Infect one random node
initial_breach = random.choice(list(NW.nodes))
NW.nodes[initial_breach]['status'] = 'infected'
NW.nodes[initial_breach]['risk_score'] = 1.0

# Simulate infection spread
def attack_propagation():
    infected_nodes = [n for n in NW.nodes if NW.nodes[n]['status'] == 'infected']
    for node in infected_nodes:
        for neighbor in NW.neighbors(node):
            if NW.nodes[neighbor]['status'] == 'safe' and random.random() < 0.4:
                NW.nodes[neighbor]['status'] = 'at_risk'
                NW.nodes[neighbor]['risk_score'] = 0.7

# Run 3 timesteps of attack simulation
for timestep in range(3):
    attack_propagation()

# Prepare prediction and colors
node_colors = []
predictions = {}

# For each node, create a feature set and predict status
for node in NW.nodes:
    neighbors = list(NW.neighbors(node))
    features = pd.DataFrame([{
        'risk_score': NW.nodes[node]['risk_score'],
        'num_neighbors': len(neighbors),
        'num_infected_neighbors': sum(1 for n in neighbors if NW.nodes[n]['status'] == 'infected'),
        'num_safe_neighbors': sum(1 for n in neighbors if NW.nodes[n]['status'] == 'safe')
    }])

    # Make prediction
    prediction_encoded = model.predict(features)[0]
    prediction_label = encoder.inverse_transform([prediction_encoded])[0]
    predictions[node] = prediction_label

    # Color based on prediction
    if prediction_label == 'infected':
        node_colors.append('red')
    elif prediction_label == 'at_risk':
        node_colors.append('yellow')
    else:
        node_colors.append('green')

# Print predictions to terminal
print("\nPredicted Status for Each Node:")
for node, status in predictions.items():
    print(f"Node {node}: {status}")

# Visualize prediction graph
plt.figure(figsize=(10,7))
nx.draw(NW, with_labels=True, node_color=node_colors, node_size=500, font_size=10, font_weight='bold')
plt.title("Predicted Node Infection Status")
plt.show()