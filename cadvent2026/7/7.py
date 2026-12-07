import math
import re
from collections import defaultdict

import networkx as nx
import matplotlib.pyplot as plt
import sympy as sp

txt = open("./I7.txt").read()

"""
    HELLO 2025 DAY 10 AGAIN NICE TO FUCKING SEE YOU (not)
    solve time: 14:25->00:31 (10 hours)
"""

class solver:
    def __init__(self):
        self.groups = defaultdict(set)
        self.uf_parent = {}

        #equivalence solutions
        self.g = nx.MultiGraph() # multigraphs prevent parallel edges from being voided
        self.passes = 0

        """
            the block of regex matching
        """

        coordinates = {}
        offsets = {}
        mids = {}
        for match in re.finditer(r"\b([A-Z]+)\s+is\s+at\s+(-?\d+)\s*,\s*(-?\d+)", txt):
            n, x, y = match.groups() # only defined once
            coordinates[n] = {'x': int(x),'y': int(y)} #

        for match in re.finditer(r"\b([A-Z]+)\s+is\s+([+-]?\d+)\s*,\s*([+-]?\d+)\s+from\s+([A-Z]+)", txt):
            n, dx, dy, parent = match.groups() # parent/offset pair
            if n in offsets:
                offsets[n].append((parent,{'x': int(dx),'y': int(dy)}))
            else:
                offsets[n] = [(parent, {'x': int(dx), 'y': int(dy)})]

        for match in re.finditer( # node, side A, side B
            r"\b([A-Z]+)\s+is\s+between\s+([A-Z]+)\s+and\s+([A-Z]+)", txt):
            n, a, b = match.groups()
            if n in mids:
                mids[n].append((a,b))
            else:
                mids[n] = [(a, b)]

        """
            time to make the actual graph!
            link every node's relationships together, ignoring offset and midpoint coordinates for now
        """

        for n,pos in coordinates.items(): # =>N
            self.g.add_node(n,pos=pos)

        """
            child = parent+dp (delta position)
        """
        for n, parent_offsets in offsets.items():
            for parent, dp in parent_offsets:
                self.g.add_node(n)
                self.g.add_node(parent)
                self.g.add_edge(n, parent,type="offset",child=n,parent=parent,dp=dp) # feels dumb storing 2 of the same things lol

        """
            link n->a, n->b where a->n->b = a->b
        """
        for n, sides in mids.items():
            for a, b in sides:
                for side in (a, b): # what the hell?
                    self.g.add_edge(n, side, type="mid", mid=n, pair=(a, b))

        """
            this is literal hell!
        """
        self.propagate()
        return

    """
        propagate via BFS
        details seen below
    """
    def propagate(self):
        print("start propagation!!")
        self.passes = 0

        while self.passes < 500:
            print(f"pass: {self.passes}", flush=True)

            changed = False
            changed |= self.propagate_offsets()
            changed |= self.propagate_midpoints()
            changed |= self.propagate_equalities()

            self.passes += 1
            if not changed:
                break
        else:
            raise RuntimeError(
                f"propagation did not converge after {self.passes} passes, probably an infinite loop"
            )

        self.add_visual_edges()
        print("done")

    def build_aliases(self):
        changed = False

        groups = defaultdict(set) #each new key automatically gets an empty set.
        midpoint_pairs = defaultdict(list)

        """
            collect and compress constraints using current canonical representatives
            
            if several offset edges have the same canonical parent and the same x and y, their children end up together in groups
            A+dp = B, A+dp = C => B=C
            
            if a canonical pair is A, B,
            then an edge describing the pair (B, A) goes into the same "mid" group as one describing (A, B).
            the group stores the original data["mid"];
            the second dictionary uses the canonical midpoint as its key
            -----------------------------------------------------------------------------
            let A-B, c(e)=(min(A,B),max(A,B))
            therefore c(AB)=c(BA)
            
            for each canonical pair p, c(pA,pB)=c(pB,pA), group together the original midpoint values [pA+pB/2] of all edges with that pair:
            
            groups["mid": c(e)]=p.
    
            also, use the canonical midpoint m(p) as a key in midpoint_pairs:
            midpoint_pairs[m(p)]=c(m(p)).
            
            so the pair determines which edges belong together, while the canonical midpoint determines the key used by midpoint_pairs
            e.g
            A → B + C    original mid: B    canonical mid: X
            A → C + D    original mid: D    canonical mid: X
            
            midpoint_pairs = {
                X: [
                    ("A -> B + C", B),
                    ("A -> B + D", D),
                ]
            }
        """
        for _, _, data in list(self.g.edges(data=True)):
            kind = data.get("type")

            if kind == "offset":
                parent = self.canonical(data["parent"])
                dp = data["dp"]
                signature = ("offset", parent, dp["x"], dp["y"]) #(type, canonical_parent, dx, dy)
                groups[signature].add(data["child"])

            elif kind == "mid":
                a, b = data["pair"]
                a, b = self.canonical(a), self.canonical(b)
                midpoint = self.canonical(data["mid"])

                groups[("mid", frozenset((a, b)))].add(data["mid"])
                midpoint_pairs[midpoint].append((a, b))

        """
            same midpoint and one shared endpoint imply the other endpoints are equal
            e.g 
            A = between B,C
            A = between D,C
            implies B=D by elimination
        """
        for pairs in midpoint_pairs.values():
            for i, (a, b) in enumerate(pairs):
                for c, d in pairs[i + 1:]:
                    shared = {a, b} & {c, d}
                    if len(shared) == 1:
                        common = next(iter(shared))
                        # figure out the not commons
                        other1 = b if a == common else a
                        other2 = d if c == common else c
                        changed |= self.union(other1, other2)

        # merge all nodes that are considered equal
        for nodes in groups.values():
            nodes = list(nodes)
            if nodes:
                first = nodes[0] # mark a "reference" node
                for node in nodes[1:]:
                    print(f"made {node}={first}")
                    changed |= self.union(first, node)

        return groups, changed

    def union(self, a, b):
        ra, rb = self.canonical(a), self.canonical(b)
        if ra == rb: # U(a,a) = 0
            return False

        """
            stable representative, so repeated passes won't flip the alias forever
            #god man i fuckin hate this shit #why is day 7 so hard
        """
        rep, other = sorted((ra, rb), key=str)
        self.uf_parent[other] = rep
        return True

    def canonical(self, node):
        parent = self.uf_parent.setdefault(node, node)
        if parent != node:
            self.uf_parent[node] = self.canonical(parent)
        return self.uf_parent[node]

    """
        i dont really like the fact that i have to use tolerance but hey it works i guess
    """
    def samepos(self, p, q):
        return (
                math.isclose(p["x"], q["x"], rel_tol=1e-9, abs_tol=1e-9)
                and math.isclose(p["y"], q["y"], rel_tol=1e-9, abs_tol=1e-9)
        )

    """
        'propagation' of equal nodes, essentially simplifying many nodes to a single canonical node
        cant really fix "bad" structures as those have infinite solutions (diamond, three point tree)
    """
    def propagate_equalities(self):
        print("propagating equalities", flush=True)

        # canonicalize fucknig everything!!
        print("building aliases", flush=True)
        _, aliases_changed = self.build_aliases()
        print("done building aliases", flush=True)

        classes = defaultdict(set)
        for node in self.g.nodes:
            classes[self.canonical(node)].add(node)

        changed = aliases_changed

        for nodes in classes.values():
            # e.g [('A',(10606,13707)] from A is at "10606,13707" etc etc
            known_positions = [
                (n, self.g.nodes[n]["pos"])
                for n in nodes
                if self.g.nodes[n].get("pos") is not None
            ]

            # damn, nothing?
            if not known_positions:
                continue

            source, known_pos = known_positions[0]

            for n, pos in known_positions[1:]:
                if not self.samepos(pos,known_pos):
                    raise ValueError(
                        f"contradiction in equality class {nodes}: "
                        f"{source} has {known_pos}, but {n} has {pos}"
                    )
                # oops, contradiction!

            for n in nodes:
                if self.g.nodes[n].get("pos") is None:
                    # reference all the rest of the nodes to the known position
                    changed |= self.set_value(n, "pos", known_pos)

        print(f"done propagating equalities: changed={changed}", flush=True)
        return changed

    """
        propagate offsets between nodes, simpler than most
        given A is ±x,±y from B
        B = Ax+dx, Ay+dy
        A = Bx-dx, By-dy
    """
    def propagate_offsets(self):
        print("propagating offsets")
        changed = False
        for _, _, data in self.g.edges(data=True):
            if data.get("type") != "offset": # what are you doing man get outta here
                continue

            child = self.canonical(data["child"])
            parent = self.canonical(data["parent"])
            dp = data["dp"]

            child_pos = self.g.nodes[child].get("pos")
            parent_pos = self.g.nodes[parent].get("pos")

            if dp["x"] == 0 and dp["y"] == 0:
                print(f"no offset, {parent}={child}")
                self.groups[("zero-offset",)].update((parent, child))

            if parent_pos is not None and child_pos is None: # defer child from parent
                print(f"defer {child} from {parent}")
                changed |= self.set_value(child, "pos", {
                    "x": parent_pos["x"] + dp["x"],
                    "y": parent_pos["y"] + dp["y"],
                })
            elif child_pos is not None and parent_pos is None: # defer parent from child
                print(f"defer {parent} from {child}")
                changed |= self.set_value(parent, "pos", {
                    "x": child_pos["x"] - dp["x"],
                    "y": child_pos["y"] - dp["y"],
                })
            elif parent_pos is not None and child_pos is not None:
                expected = {
                    "x": parent_pos["x"] + dp["x"],
                    "y": parent_pos["y"] + dp["y"],
                }
                if not self.samepos(child_pos, expected):
                    raise ValueError(
                        f"offset contradiction for {child}: "
                        f"has {child_pos}, but {parent} + {dp} implies {expected}"
                    )
        print(f"done propogating offsets: changed-{changed}")
        return changed

    """
        propagate all midpoints given:
        A,B => MID = A+B/2
        MID,A => B = 2MID-A
        MID,B => A = 2MID-B
    """
    def propagate_midpoints(self):
        print("propagating midpoints")
        changed = False

        for _, _, data in self.g.edges(data=True):
            if data.get("type") != "mid":
                continue

            mid = self.canonical(data["mid"])
            a, b = (self.canonical(n) for n in data["pair"])

            p_mid = self.g.nodes[mid].get("pos")
            p_a = self.g.nodes[a].get("pos")
            p_b = self.g.nodes[b].get("pos")

            if p_mid is None and p_a is not None and p_b is not None:
                print(f"{mid} not found, calculating midpoint")
                changed |= self.set_value(mid, "pos", self.midpoint(p_a, p_b))

            elif p_mid is not None and p_a is not None and p_b is None:
                print(f"{b} not found, calculating b")
                changed |= self.set_value(b, "pos", {
                    "x": 2 * p_mid["x"] - p_a["x"],
                    "y": 2 * p_mid["y"] - p_a["y"],
                })
            elif p_mid is not None and p_b is not None and p_a is None:
                print(f"{a} not found, calculating a")
                changed |= self.set_value(a, "pos", {
                    "x": 2 * p_mid["x"] - p_b["x"],
                    "y": 2 * p_mid["y"] - p_b["y"],
                })
            elif p_mid is not None and p_a is not None and p_b is not None:
                expected = self.midpoint(p_a, p_b)
                if not self.samepos(p_mid, expected):
                    raise ValueError(
                        f"midpoint contradiction for {mid}: "
                        f"has {p_mid}, but {a} and {b} imply {expected}"
                    )
        print(f"done propogating midpoints: changed-{changed}")
        return changed

    """
    HELPER FUNCTION
    """
    def set_value(self, node, attr, value):
        existing = self.g.nodes[node].get(attr)

        if existing is not None:
            same = (
                    math.isclose(existing["x"], value["x"], rel_tol=1e-9, abs_tol=1e-9)
                    and math.isclose(existing["y"], value["y"], rel_tol=1e-9, abs_tol=1e-9)
            )
            if not same:
                raise ValueError(
                    f"contradiction for {node}: existing {existing}, implied {value}"
                )
            return False

        self.g.nodes[node][attr] = {"x": value["x"], "y": value["y"]}
        return True

    """
    HELPER FUNCTION
    """
    # A is between B and C
    def midpoint(self, p1, p2):
        return {'x': (p1['x'] + p2['x']) / 2, 'y': (p1['y'] + p2['y']) / 2}

    def solve1(self):
        return nx.get_node_attributes(self.g, "pos")["SHOVEL"]

    def solve2(self):
        """
             hey so what if the entire thing was mathematically impossible to figure out without linear algebra

             on that note i give up on pure graph analysis, time to pull out the hydrogen bomb
        """
        def im_giving_up(g):
            # the s_ doesnt really do anything other than not shadow the outside
            s_nodes = list(g.nodes)
            s_idx = {n: i for i, n in enumerate(s_nodes)}
            s_xs = sp.symbols(f"x0:{len(s_nodes)}")
            s_ys = sp.symbols(f"y0:{len(s_nodes)}")

            equs = []
            seen_midpoints = set()

            for _, _, data in g.edges(data=True):
                kind = data.get("type")

                if kind == "offset": # A = B-dp vice versa
                    child = data["child"]
                    parent = data["parent"]
                    dp = data["dp"]

                    # A-B-dp
                    equs.append(s_xs[s_idx[child]] - s_xs[s_idx[parent]] - dp["x"])
                    equs.append(s_ys[s_idx[child]] - s_ys[s_idx[parent]] - dp["y"])

                elif kind == "mid": # (A-B)/2 = S
                    mid = data["mid"]
                    a, b = data["pair"]
                    signature = (mid, frozenset((a, b)))

                    if signature in seen_midpoints: # ignore duplicate equs
                        continue
                    seen_midpoints.add(signature)

                    equs.append(2 * s_xs[s_idx[mid]] - s_xs[s_idx[a]] - s_xs[s_idx[b]])
                    equs.append(2 * s_ys[s_idx[mid]] - s_ys[s_idx[a]] - s_ys[s_idx[b]])

            # anchors (given positions directly)
            for n in s_nodes:
                print(n)
                pos = self.g.nodes[n].get("pos")
                if pos is not None:
                    equs.append(s_xs[s_idx[n]] - pos["x"])
                    equs.append(s_ys[s_idx[n]] - pos["y"])

            return s_nodes, s_idx, s_xs, s_ys, equs

        nodes, idx, xs, ys, eqs = im_giving_up(self.g)
        print("NODES")
        print(*nodes, sep='\n')
        print("XS")
        print(*xs, sep='\n')
        print("YS")
        print(*ys, sep='\n')
        print("EQUATIONS")
        print(*eqs, sep='\n')
        print(len(eqs))
        print("solving the biggest fucking lineq you get")
        solution = sp.linsolve(eqs, (*xs, *ys))
        sol = next(iter(solution))
        print()
        x = sol[idx["X"]]
        y = sol[len(nodes) + idx["X"]]
        self.g.nodes["X"]["pos"] = {"x": float(x), "y": float(y)}

        if not (self.g.nodes["X"]["pos"]) is None:
            print("we got a winner", self.g.nodes["X"]["pos"])

    """
        all of this below is for visualization
    """
    def add_visual_edges(self):
        for node, rep in list(self.uf_parent.items()):
            if node != rep and not self.g.has_edge(node, rep):
                self.g.add_edge(node, rep, type="visual")

    def draw(self):
        fig, ax = plt.subplots()

        # i dont really give a fuck about nonconnected nodes they contribute nothing
        connected = nx.node_connected_component(self.g.to_undirected(), 'X')

        node_colors = [
            "lightgray" if n not in connected else
            "lightblue" if self.g.nodes[n].get("pos") is not None else
            "green" if n == "X" else
            "pink"
            for n in self.g.nodes
        ]

        edge_colors = [
            "lightgray" if u not in connected or v not in connected else
            {"offset": "red", "mid": "green", "visual": "blue"}.get(
                data.get("type"), "pink"
            )
            for u, v, data in self.g.edges(data=True)
        ]

        # expand layout (doesnt really work ngl)
        layout_pos = nx.spring_layout(
            self.g,
            seed=7,
            k=4 / (len(self.g) ** 0.5),
            iterations=200,
            scale=8,
        )

        nx.draw(
            self.g,
            layout_pos,
            ax=ax,
            with_labels=True,
            font_size=6,
            node_color=node_colors,
            edge_color=edge_colors,
            node_size=180,
            arrows=False,
        )

        #why do i have to draw these seperately man
        offset_arrows = nx.DiGraph()
        mid_arrows = nx.DiGraph()

        offset_arrows.add_nodes_from(self.g.nodes)
        mid_arrows.add_nodes_from(self.g.nodes)

        for _, _, data in self.g.edges(data=True):
            if data.get("type") == "offset":
                offset_arrows.add_edge(data["parent"], data["child"])
            elif data.get("type") == "mid":
                a, b = data["pair"]
                m = data["mid"]
                mid_arrows.add_edge(a, m)
                mid_arrows.add_edge(b, m)

        # draw parent-> child offset arrows
        nx.draw_networkx_edges(
            offset_arrows, layout_pos, ax=ax,
            arrows=True, arrowstyle="-|>", arrowsize=22,
            node_size=300, edge_color="red",
        )

        # draw sides->mid offset arrows
        nx.draw_networkx_edges(
            mid_arrows, layout_pos, ax=ax,
            arrows=True, arrowstyle="-|>", arrowsize=22,
            node_size=300, edge_color="green",
        )

        ax.set_aspect("equal")
        plt.show()

        return fig, ax, layout_pos # this is not that useful but hey

solver().solve1() # winner!!
solver().solve2() # winner!!