import os
import re

def create_tile(tile_data):
    tile = t.Tile()
    tile.tile = tile_data
    return tile

import os
txt = open(f"{os.getcwd()}/data.txt").read()

hell = re.findall(r"\d:\n[#.]{3}\n[#.]{3}\n[#.]{3}\n",txt)
help = re.findall(r"(\d+)x(\d+):\s((?:\d+\s){5}\d+)",txt)

result = [
    [[int(char == '#') for char in line] for line in block]
    for block in [x.split("\n")[1:4] for x in hell]
]

result2 = [
    (
        int(match[0]),  # first number
        int(match[1]),  # second number
        list(map(int, match[2].split()))  # list of 6 integers
    )
    for match in help
]

# WHAT THE FUCK IS THIS BULLSHIT
t = 0
for x in result2:
    if x[0]*x[1] >= sum(x[2])*9:
        t += 1

print(t)

