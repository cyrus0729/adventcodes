import os
import re

import numpy as np
from z3 import z3

txt = open(f"{os.getcwd()}/data.txt").readlines()

goal_states = []  # list of goal states
button_combs = []  # list of button combinations
joltage_stuff = []  # list of joltage info

# function to get largest number in a string
def largestNumber(in_str):
    l = [int(x) for x in in_str.split() if x.isdigit()]
    return max(l) if l else None

# parse input
for x in txt:
    goal_states.append([v for v in re.search(r"\[(.*?)\]", x).group(1)])
    button_combs.append(re.findall(r"\((.*?)\)", x))
    joltage_stuff.append(re.search(r"\{(.*?)\}", x).group(1))

for x in range(len(goal_states)):
    for v in range(len(goal_states[x])):
        if goal_states[x][v] == "#":
            goal_states[x][v] = 1
        elif goal_states[x][v] == ".":
            goal_states[x][v] = 0

joltage_stuff = [[int(i) for i in s.split(',')] for s in joltage_stuff]

print("Goal States:", goal_states)
print("Joltages:", joltage_stuff)

# convert button combinations to list of ints
for i in range(len(button_combs)):
    button_combs[i] = [list(map(int, v.split(','))) for v in button_combs[i]]

# prepare GF(2) matrices
gf2_matrices = []

for i in range(len(button_combs)):
    num_combinations = len(button_combs[i])
    num_goals = len(goal_states[i])  # assuming goal states are sequences
    matrix = []

    for comb in button_combs[i]:
        row = [0] * num_goals
        for x in comb:
            if x < num_goals:
                row[x] = 1
        matrix.append(row)

    gf2_matrices.append(matrix)

def solve(input_matrix, target_vector_sum):
    rows = len(input_matrix)
    cols = len(input_matrix[0])

    col_vars = [z3.Int(f'col_{j}') for j in range(cols)]

    opt = z3.Optimize()

    for j in range(cols):
        opt.add(col_vars[j] >= 0)

    for i in range(rows):
        sum_expr = None
        for j in range(cols):
            if input_matrix[i][j] == 1:
                if sum_expr is None:
                    sum_expr = col_vars[j]
                else:
                    sum_expr = sum_expr + col_vars[j]
        if sum_expr is None:
            opt.add(target_vector_sum[i] == 0)
        else:
            # sum of toggles should equal target sum for this row
            opt.add(sum_expr == target_vector_sum[i])

    # objective: minimize total toggles
    total_toggles = z3.Sum(col_vars)
    opt.minimize(total_toggles)

    if opt.check() == z3.sat:
        model = opt.model()
        toggled_columns = [model.evaluate(var).as_long() for var in col_vars]
        return toggled_columns
    else:
        return None

def solve_gf2_systems(vectors, target, joltage):

    vectors_transpose = vectors.T
    print(vectors_transpose, joltage)

    matrix = solve(vectors_transpose, joltage)
    print(matrix)
    return matrix

t = 0
for x in range(len(gf2_matrices)):
    matrix =  solve_gf2_systems(np.array(gf2_matrices[x]), np.array(goal_states[x]), np.array(joltage_stuff[x]))
    t += sum(matrix)

print(t)
# just make it work for 0 then we can keep going