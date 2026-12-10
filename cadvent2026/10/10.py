import itertools
from collections import deque
import heapq
import math

txt = open("./I10.txt").read().split("\n")

PD4 = [(0, 1), (1, 0), (-1, 0), (0, -1)]

def parse_mazes(text):
    mazes = []
    current = []

    for line in text:
        line = line.strip()
        if line:
            current.append(line)
        elif current:
            mazes.append(current)
            current = []

    if current:
        mazes.append(current)

    parsed = []

    for maze in mazes:
        print(mazes)
        cells = {
            (x, y): char
            for y, row in enumerate(maze)
            for x, char in enumerate(row)
        }
        # ok the boring part done

        graph = {}
        for (x, y), cell_type in cells.items():
            if cell_type == '#': continue
            neighbors = frozenset(
                (x + dx, y + dy) for dx, dy in PD4 if (x + dx, y + dy) in cells and cells[x + dx, y + dy] != "#")
            graph[(x, y)] = {
                "type": cell_type,
                "adj": neighbors,
            }

        parsed.append(graph)

    return parsed

mazes = parse_mazes(txt)

"""
    standard bfs algorithm, nothing that noteworthy
"""
# def shortest_path(graph, start, goals):  # BFSing so hard rnn
#     queue = deque([start])
#     previous = {start: None}
#
#     while queue:  # havent visited everything yet
#         current = queue.popleft()  # remove node n and push neighbors into q
#         # print(f"visiting {current}")
#
#         if current in set(goals):
#             path = []
#             while current is not None:
#                 path.append(current)
#                 current = previous[current]
#             #print(f"found {path[1:]} for {_s}")
#             return path[1:]  # okay this is the best path
#
#         for neighbor in graph[current]["adj"]:
#             # print(f"neighbors {repr(neighbor)}")
#             # print(current,_g[current],neighbor)
#             if neighbor not in previous:  # not already visited
#                 previous[neighbor] = current
#                 queue.append(neighbor)  # push into q
#
#     return None  # damn you suck at this lol

"""
    part 1 fix
    use A* instead, its better anyway
"""


"""
    extend part 1's BFS algoritm to search state space instead of individual paths
    nevermind, too slow
    use A* with heuristic h=max([q1,q2,q3...]) where qn is the length of the shortest found path (which can still be found with bfs)
"""


"""
this essentially just is modified

function reconstruct_path(came_from, current)
    total_path := {current}
    while current in came_from.keys:
        current := came_from[current]
        total_path.prepend(current)
    return total_path

// from wikipedia
// A* finds a path from _s to goal.
// h is the heuristic function. h(n) estimates the cost to reach goal from node n.
function a_star(_s, goal, h)
    // The set of discovered nodes that may need to be (re-)expanded.
    // Initially, only the _s node is known.
    // This is usually implemented as a min-heap or priority queue rather than a hash-set.
    open_set := {_s}

    // For node n, came_from[n] is the node immediately preceding it on the cheapest path from the _s
    // to n currently known.
    came_from := an empty map

    // For node n, g_score[n] is the currently known cost of the cheapest path from _s to n.
    g_score := map with default value of Infinity
    g_score[_s] := 0

    // For node n, f_score[n] := g_score[n] + h(n). f_score[n] represents our current best guess as to
    // how cheap a path could be from _s to finish if it goes through n.
    f_score := map with default value of Infinity
    f_score[_s] := h(_s)

    while open_set is not empty
        // This operation can occur in O(Log(N)) time if open_set is a min-heap or a priority queue
        current := the node in open_set having the lowest f_score[] value
        if current = goal
            return reconstruct_path(came_from, current)

        open_set.remove(current)
        for each neighbor of current
            // d(current,neighbor) is the weight of the edge from current to neighbor
            // tentative_g_score is the distance from _s to the neighbor through current
            tentative_g_score := g_score[current] + d(current, neighbor)
            if tentative_g_score < g_score[neighbor]
                // This path to neighbor is better than any previous one. Record it!
                came_from[neighbor] := current
                g_score[neighbor] := tentative_g_score
                f_score[neighbor] := tentative_g_score + h(neighbor)
                if neighbor not in open_set
                    open_set.add(neighbor)

    // Open set is empty but goal was never reached
    return failure
"""

def dscore_goal(graph, goal):
    distances = {goal: 0}
    queue = deque([goal])

    while queue:
        pos = queue.popleft()
        for neighbor in graph[pos]["adj"]:
            if neighbor not in distances:
                distances[neighbor] = distances[pos] + 1
                queue.append(neighbor)

    return distances

def astar(graph: dict,start: tuple, goal: tuple, h_dist_goal: dict):
    def heuristic(pos: tuple) -> float:
        return h_dist_goal.get(pos, math.inf)

    counter = itertools.count()
    queue = [(heuristic(start), 0, next(counter), start)]  # open set
    previous = {start: None}
    g_score = {start: 0}  # for node n, g_score[n] is the currently known cost of the cheapest path from _s to n

    while queue:
        _, queued_g, _, current = heapq.heappop(queue)

        if queued_g != g_score[current]:
            continue

        if current == goal:
            path = []
            while current is not None:
                path.append(current)
                current = previous[current]
            return path[::-1]

        for dx, dy in PD4:
            neighbor = (current[0] + dx, current[1] + dy)

            if neighbor not in graph[current]["adj"]:
                continue

            tentative_g = queued_g + 1

            if tentative_g < g_score.get(neighbor, math.inf):
                g_score[neighbor] = tentative_g
                previous[neighbor] = current
                f_score = tentative_g + heuristic(neighbor)
                heapq.heappush(
                    queue,
                    (f_score, tentative_g, next(counter), neighbor),
                )

    return None

# h is the heuristic function. h(n) estimates the cost to reach goal from node n
def astar_multi(start, graph, h_dist_goal):
    def heuristic(state):
        # h_dist_goal[i] maps agent i's positions to distances from its goal
        return max(
            h_dist_goal[i].get(pos, math.inf)
            for i, pos in enumerate(state)
        )

    counter = itertools.count()
    queue = [(heuristic(start), 0, next(counter), start)] # open set
    previous = {start: None}
    g_score = {start: 0} # for node n, g_score[n] is the currently known cost of the cheapest path from _s to n

    # == while open_set is not empty
    while queue:
        _, queued_g, _, current = heapq.heappop(queue) # open_set.remove(current)

        if queued_g != g_score[current]: # ngl idk how this will happen but just in case
            continue

        if all(current[i] == goals[i] for i in range(len(starts))): # win state
            path = []
            while current is not None:
                path.append(current)
                current = previous[current]
            print("found path", path[::-1])
            return path[::-1]

        for dx, dy in PD4: # i love list comprehension (not)
            next_state = tuple(
                (x + dx, y + dy)
                if (x + dx, y + dy) in graph[(x, y)]["adj"]
                else (x, y)
                for x, y in current
            )

            ten_g = queued_g + 1 # tentative g_score, all distances = 1 so why bother calculating
            if ten_g < g_score.get(next_state, math.inf):
                g_score[next_state] = ten_g # g_score updating
                previous[next_state] = current # came_form
                f = ten_g + heuristic(next_state) # f_score
                # for node n, f_score[n] := g_score[n] + h(n)
                # f_score[n] represents our current best guess as to how cheap a path could be from start to finish if it goes through n
                #heapq is scary
                heapq.heappush(queue, (f, ten_g, next(counter), next_state)) # add neighbor to open set

    return None # yeah no input's fucked

part = 1

if part == 1:
    s = []
    for i, _g in enumerate(mazes, start=1):
        s2 = 0
        starts = tuple(k for k in _g if _g[k]['type'] == "S")
        goals = tuple(k for k in _g if _g[k]['type'] == "@")
        dist_to_goal = [
            dscore_goal(_g, goal)
            for goal in goals
        ]

        for _s in range(len(starts)):
            path = astar(_g,starts[_s], goals[_s], dist_to_goal[_s])
            if path is None:
                print(f"{_s}: impossible")
            else:
                print(f"{_s}: {len(path) - 1}")
                s2 += len(path) - 1
        s.append(s2)
    print(s,"ans:",math.prod(s))
else:
    s = []
    for i, _g in enumerate(mazes, start=1):
        s2 = 0
        starts = tuple(k for k in _g if _g[k]['type'] == "@")
        goals = tuple(k for k in _g if _g[k]['type'] == "S")

        print('starts',starts,"\n",'goals',goals)

        dist_to_goal = [
            dscore_goal(_g, goal)
            for goal in goals
        ]

        path = astar_multi(starts, _g, dist_to_goal)
        if path is None:
            print(f"impossible")
        else:
            print(f"{len(path) - 1}")
            s2 += len(path) - 1
        s.append(s2)
    print(s,"ans:",math.prod(s))