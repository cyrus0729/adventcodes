from collections import defaultdict
from scipy.cluster.hierarchy import DisjointSet

txt = open("./I9.txt").read().split("\n")

"""
    i didnt solve this on my own.  
    all attribution goes to tenth for their solution.
    my own ideas genuinely sucked so much
    kick me out of aoc already
"""


class solver:
    def __init__(self):
        self.dp = (NN, EE, SS, WW) = [(-1,0), (0,1), (1,0), (0,-1)]
        self.decode = defaultdict(set, {
            '|': {NN, SS},
            '-': {WW, EE},
            'F': {SS, EE},
            '7': {SS, WW},
            'L': {NN, EE},
            'J': {NN, WW},
        })
        self.encode = defaultdict(lambda: '.', {frozenset(deltas): ch for ch, deltas in self.decode.items()})
        #this runs a lambda function where self.encode(missing) = '.', anything else returns the character match of it
        """
            essentially this transforms into 
            self.encode = defaultdict(set, {
                {NN, SS}: '|',
                {WW, EE}: '-',
                {SS, EE}: 'F',
                {SS, WW}: '7',
                {NN, EE}: 'L',
                {NN, WW}: 'J',
                {all others}: '.'
            })
        """


        # set of all possibilities for all chars
        self.grid = self.make_grid()


    """
        2D array of sets containing character
        where . = ALL_TRACES else {n} unless # which in that case {0} later
        in practice this means . is the only thing that changes
    """

    def make_grid(self):
        return {(r, c): ch for r, line in enumerate(txt)for c, ch in enumerate(line) if ch != '#'}

    """
        the entire hard part is their idea
        i shouldve just gave up and accepted my loss
    """
    def solve(self, part):
        loop = {p: set() for p in self.grid} # a budget disjoint set that stores every single individual island of nodes?
        def add_edge(p, q):  # connects 2 nodes together
            dsu.merge(p, q)
            loop[p].add(q) # add q to p's loop
            loop[q].add(p) # add p to q's loop
            # eventually most loops will just be shared with eachother, so it doesnt really matter the order

        grid = self.grid
        adjacencies = {(r, c): set((r+dr, c+dc) for dr, dc in self.dp if (r+dr, c+dc) in grid) for (r, c) in grid}
        dsu = DisjointSet(grid) # connectivity, NOT the grid kthx

        for (row, col), char in grid.items():
            for delta_row, delta_col in self.decode[char]:
                add_edge((row, col), (row + delta_row, col + delta_col))
                # connect all nodes with edges that are given, i think its a wildcard aka 4 node connection for .s ?

        progress, new_progress = -1, 0 # -1 doesnt really matter, its just to kickstart the loop

        while new_progress > progress: # essentially a refined version of day 8's 'changed' boolean
            progress = new_progress # well that was fun
            for cell in grid:
                print(cell)
                # I STILL DONT FUCKING GET WHAT LOOP DOES ACTUALLY!!

                # if both edges are known, discard the others
                if len(loop[cell]) == 2:
                    for neighbor in adjacencies[cell] - loop[cell]: # ALL CELLS THAT ARE ADJACENT AND NOT IN THE LOOP OF THE CELL
                        adjacencies[neighbor].discard(cell) # connected, remove the potential edge
                    adjacencies[cell] = loop[cell]

                # if only two potential edges left, both must be used
                if len(adjacencies[cell]) == 2:
                    loop[cell] = adjacencies[cell]
                    for loop_cell in loop[cell]:
                        add_edge(cell, loop_cell)

                # (part 2) don't close the loop early
                new_connection = set(adjacencies[cell])  # new graph points?, all im seeing is all adjacent points of p
                for neighbor in adjacencies[cell] - loop[cell]:  # same as above, ALL CELLS THAT ARE ADJACENT AND NOT IN THE LOOP OF THE CELL
                    if part == 2 and dsu[cell] == dsu[neighbor] and len(dsu.subsets()) > 1:
                        # both points are in the same "cycle" yet there exists more than 1 "cycle",
                        new_connection.discard(neighbor)
                        adjacencies[neighbor].discard(cell)
                adjacencies[cell] = new_connection
            new_progress = sum(len(loop[n]) for n in loop) # how close are we to making a unified loop?
            print(new_progress,end='\r')

        # COST CALCULATION

        COSTS = defaultdict(int, zip('|-F7LJ', [2, 3, 5, 7, 11, 13]))
        s = 0
        for (r, c) in self.grid:
            deltaset = frozenset((nr - r, nc - c) for nr, nc in loop[r, c]) # match the edge data to the character via lookup table
            s += (1 + 1*r + 1000*c) * COSTS[self.encode[deltaset]] # sum based on rules
        return s

s = solver()
print(s.solve(2))