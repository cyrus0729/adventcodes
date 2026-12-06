import math
import os
from collections import defaultdict
from functools import cache

import networkx as nx

txt = open(f"{os.getcwd()}/input6.txt").read()
lines = txt.split("\n")

class solver:
    @cache
    def __init__(self):
        self.grid = []
        self.graph = {}
        g = {}
        for x in lines:
            node, connections = x.split("-", 1)
            node = int(node)
            connections = [int(value) for value in connections.split(",")]
            g[node] = connections

        connected = defaultdict(list)
        for node, neighbors in g.items():
            for neighbor in neighbors:
                if neighbor not in connected[node]:
                    connected[node].append(neighbor)
                if node not in connected[neighbor]:
                    connected[neighbor].append(node)


        self.graph = connected  # node -> neighbors
        self.size = math.isqrt(len(self.graph))
        print("nodes:", len(self.graph))
        print("size:", self.size)
        print("expected:", self.size * self.size)
        self.coords = self.recover_grid(self.graph, self.size, self.size)
        self.pos = {coord: node for node, coord in self.coords.items()}

    def recover_grid(self, adjacencies, rows, cols):
        G = nx.Graph()
        for node, neighbors in adjacencies.items():
            G.add_node(node)
            for neighbor in neighbors:
                G.add_edge(node, neighbor)

        # rectangular grid, with cells labeled (row, col)
        target = nx.grid_2d_graph(rows, cols)

        if G.number_of_nodes() != rows * cols:
            raise ValueError("root(node) != size")

        if G.number_of_edges() != target.number_of_edges():
            raise ValueError("not good edges")

        matcher = nx.algorithms.isomorphism.GraphMatcher(G, target)
        mapping = next(matcher.isomorphisms_iter(), None)

        if mapping is None:
            raise ValueError("not isomorphic ever")

        # node id -> (row, col)
        return mapping

    def solve1(self):
        center_row = self.size // 2
        center_col = center_row
        return self.pos[(center_row, center_col)]

    def solve2(self):

        def make_transform(src1, dst1, src2, dst2):
            # z' = a * conjugate(z) + b
            z1 = complex(*src1)
            z2 = complex(*src2)
            w1 = complex(*dst1)
            w2 = complex(*dst2)

            if z1 == z2:
                raise ValueError("sources must be different")

            a = (w2 - w1) / (z2.conjugate() - z1.conjugate())
            b = w1 - a * z1.conjugate()

            def transformZ(coord):
                z = complex(*coord)
                result = a * z.conjugate() + b
                return result.real, result.imag

            return transformZ

        sources = {
            1: self.coords[1],
            2: self.coords[2],
            3: self.coords[3]
        }

        targets = {
            1: (47, 30),
            2: (29, 59),
            3: (56, 35),
        }

        transform = make_transform(sources[1], targets[1], sources[2], targets[2])
        new_coord = transform(self.coords[2])

        # sanity check
        print("ID 2 calculated:", new_coord)
        print("ID 2 expected:  ", targets[2])

        return transform(self.coords[2026])

print(solver().solve2())