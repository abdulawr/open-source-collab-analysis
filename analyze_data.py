import networkx as nx
import json
import matplotlib.pyplot as plt
import numpy as np
import matplotlib

# Import Louvain community detection (install with: pip install python-louvain)
import community as community_louvain

# Load preprocessed data
try:
    with open("preprocessed_edges.json", "r") as f:
        edges_data = json.load(f)
except FileNotFoundError:
    print("Error: preprocessed_edges.json not found. Run data collection/preprocessing first.")
    exit(1)

print("Loaded co_authorship entries:", len(edges_data["co_authorship"]))
print("Loaded pull_edges entries:", len(edges_data["pull_edges"]))

# Build the undirected collaboration network
G = nx.Graph()

# Add co-authorship edges
for author, collaborators in edges_data["co_authorship"].items():
    for collaborator in collaborators:
        G.add_edge(author, collaborator)

# Add pull request edges
for author, reviewer in edges_data["pull_edges"]:
    G.add_edge(author, reviewer)

# Basic stats
print(f"Nodes: {G.number_of_nodes()}")
print(f"Edges: {G.number_of_edges()}")

if G.number_of_nodes() == 0:
    print("Error: Network is empty. Check data.")
    exit(1)
elif G.number_of_nodes() < 400:
    print(f"Warning: Only {G.number_of_nodes()} nodes. Consider increasing data size.")

# Identify bot contributors (example: 'dependabot[bot]')
bots = [node for node in G.nodes if 'bot' in node.lower()]
print(f"Identified bot contributors: {bots}")

# Optionally analyze network with and without bots:
G_human = G.copy()
G_human.remove_nodes_from(bots)
print(f"Network size after removing bots: {G_human.number_of_nodes()} nodes, {G_human.number_of_edges()} edges")

# --- Analysis 1: Degree Distribution ---
degrees = [degree for node, degree in G.degree()]
plt.figure(figsize=(10, 8))
plt.hist(degrees, bins=20)
plt.title("Degree Distribution (500 Commits, 500 PRs)")
plt.xlabel("Degree")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("degree_distribution_high_quality.png", dpi=300, bbox_inches="tight")
plt.close()

# --- Analysis 2: Betweenness Centrality ---
centrality = nx.betweenness_centrality(G)
top_hubs = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:10]
print("Top 10 hubs by betweenness centrality:")
for node, cent in top_hubs:
    print(f"{node}: {cent:.4f}")

# --- Analysis 3: Clustering Coefficient ---
average_clustering = nx.average_clustering(G)
print(f"Average clustering coefficient: {average_clustering:.4f}")

# --- Analysis 4: Robustness Simulation (remove top hub) ---
if top_hubs:
    G_copy = G.copy()
    top_hub = top_hubs[0][0]
    G_copy.remove_node(top_hub)
    print(f"\nAfter removing top hub '{top_hub}':")
    print(f"Nodes: {G_copy.number_of_nodes()}")
    print(f"Edges: {G_copy.number_of_edges()}")
    components = nx.number_connected_components(G_copy)
    print(f"Number of connected components: {components}")
else:
    print("No hubs found for robustness simulation.")

# --- Analysis 5: Community Detection and Modularity ---
print("\nPerforming Louvain community detection...")
partition = community_louvain.best_partition(G)

modularity = community_louvain.modularity(partition, G)
print(f"Modularity of the network: {modularity:.4f}")

num_communities = len(set(partition.values()))
print(f"Number of communities detected: {num_communities}")

print("\nTop hubs and their community assignments:")
communities_of_hubs = set()
for node, cent in top_hubs:
    comm = partition[node]
    communities_of_hubs.add(comm)
    print(f"Node: {node}, Centrality: {cent:.4f}, Community: {comm}")

if len(communities_of_hubs) == 1:
    print("All important hubs belong to a single community, indicating a tightly-knit core group.")
else:
    print(f"Important hubs are distributed across {len(communities_of_hubs)} communities, indicating multiple influential groups.")

# --- Visualization: Network colored by community and sized by centrality ---
plt.figure(figsize=(14, 14))
pos = nx.spring_layout(G, k=0.3, iterations=50)

# Normalize centrality for node sizes
def normalize(values):
    min_val = min(values)
    max_val = max(values)
    if max_val == min_val:
        return [0.5 for _ in values]
    return [(v - min_val) / (max_val - min_val) for v in values]

nodes = list(G.nodes())
centrality_vals = [centrality[node] for node in nodes]
norm_cent = normalize(centrality_vals)
min_size, max_size = 50, 800
node_sizes = [min_size + (max_size - min_size)*c for c in norm_cent]

# Assign colors per community using updated matplotlib API
unique_communities = list(set(partition.values()))
community_color_map = matplotlib.colormaps['tab20'].resampled(len(unique_communities))
node_colors = [community_color_map(unique_communities.index(partition[node])) for node in nodes]

# Draw network
nx.draw(
    G,
    pos,
    with_labels=False,
    node_size=node_sizes,
    node_color=node_colors,
    edge_color="gray",
    alpha=0.6
)

# Add labels for top hubs
top_hub_nodes = [node for node, _ in top_hubs]
labels = {node: node if node in top_hub_nodes else "" for node in G.nodes()}
nx.draw_networkx_labels(G, pos, labels, font_size=8, font_color="black")

plt.title("GitHub Collaboration Network Colored by Community\nNode size ~ Betweenness Centrality")
plt.savefig("network_visualization_community_centrality.png", dpi=300, bbox_inches="tight")
plt.close()

# --- Save the network in GEXF format ---
nx.write_gexf(G, "github_network.gexf")
print("\nNetwork saved as 'github_network.gexf'")
