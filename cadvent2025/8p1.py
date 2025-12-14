import matplotlib.pyplot as plt
import numpy as np
import os
import networkx as nx
from scipy.spatial import KDTree

txt = open(f"{os.getcwd()}/data.txt").readlines()

data = np.array([list(map(int, line.split(','))) for line in txt])

tree = KDTree(data)

G = nx.Graph()

edges = []

for x in data:
    x_tuple = tuple(x)
    G.add_node(x_tuple)


for x in data:
    x_tuple = tuple(x)
    distances, indices = tree.query(x, k=len(data))
    for dist, idx in zip(distances, indices):
        y = tuple(data[idx])
        if x_tuple != y:
            G.add_edge(x_tuple, y, weight=dist)
            edges.append((dist, x_tuple, y))


edges_sorted = sorted(edges, key=lambda e: e[0])

edges_to_remove = edges_sorted[10:]  # All edges after the first 10


for dist, u, v in edges_to_remove:
    if G.has_edge(u, v):
        G.remove_edge(u, v)

lens = []

for i, c in enumerate(nx.connected_components(G)):
    print(f"Island {i+1}: {c}")
    lens.append(len(c))

print(np.prod(sorted(lens)[:3]))

#
# pos = nx.spring_layout(G, k=4)
# nx.draw(G, pos=pos, with_labels=True, node_size=30, node_color='yellow', edge_color='gray')
#
# plt.title("Graph with Top 10 shortest edges")
# plt.show()