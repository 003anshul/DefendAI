import pandas as pd
import joblib
import networkx as nx
import json
import matplotlib.pyplot as plt

# Load trained model
model = joblib.load("../Models/infection_predictor_model.pkl")

# Load features
features_df = pd.read_csv("live_features.csv")

# Check for required columns
required_cols = ['risk_score', 'num_neighbors', 'num_infected_neighbors', 'num_safe_neighbors']
missing_cols = [col for col in required_cols if col not in features_df.columns]
if missing_cols:
    raise ValueError(f"Missing columns in live_features.csv: {missing_cols}")

# Prepare input features
X = features_df[required_cols]

# Make predictions
try:
    predictions = model.predict(X)
    features_df['predicted_status'] = predictions
except Exception as e:
    raise RuntimeError(f"Prediction failed: {e}")

# Map numeric prediction to labels
status_map = {0: 'at_risk', 1: 'infected', 2: 'safe'}
features_df['predicted_label'] = features_df['predicted_status'].map(status_map)

# Save updated CSV with predictions (optional)
features_df.to_csv("live_features.csv", index=False)

# Print predictions
print("\nPrediction Results:")
print(features_df[['ip', 'predicted_label']])

# Load scanned network
with open("network_scan.json") as f:
    scan_data = json.load(f)

# Create graph
G = nx.Graph()
for device in scan_data:
    ip = device.get("ip")
    G.add_node(ip)

# Fully connect nodes (for visualization)
ips = list(G.nodes)
for i in range(len(ips)):
    for j in range(i + 1, len(ips)):
        G.add_edge(ips[i], ips[j])

# Assign node colors based on predicted status
color_map = []
for node in G.nodes:
    match = features_df[features_df['ip'] == node]
    if not match.empty:
        label = match.iloc[0]['predicted_label']
        if label == 'infected':
            color_map.append('red')
        elif label == 'at_risk':
            color_map.append('yellow')
        elif label == 'safe':
            color_map.append('green')
    else:
        color_map.append('gray')

# Show graph
plt.figure(figsize=(12, 8))
nx.draw(G, with_labels=True, node_color=color_map, node_size=800, font_size=10, font_weight='bold')
plt.title("Live Network - Predicted Infection Risk")
plt.show()

