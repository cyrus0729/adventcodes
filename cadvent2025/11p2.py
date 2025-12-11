import os
from functools import cache

# wee i LOVE parsing
data = open(f"{os.getcwd()}/data.txt").readlines()
data = [x.split() for x in data]
values = [x[1:] for x in data]
keys = [x[0].strip(":") for x in data]

lookup = dict(zip(keys,values))

print(lookup)

print("go")

@cache
def go(node, dac = False, fft = False):
    global paths
    if node == "out": return dac and fft
    if node == "dac": dac = True
    if node == "fft": fft = True
    return sum(go(nex, dac, fft) for nex in lookup[node])

print(go('svr'))