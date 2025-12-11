import os

# wee i LOVE parsing
data = open(f"{os.getcwd()}/data.txt").readlines()
data = [x.split() for x in data]
values = [x[1:] for x in data]
keys = [x[0].strip(":") for x in data]

lookup = dict(zip(keys,values))
print(lookup)

def go(point):
    global lookup
    paths = lookup[point]

    if 'out' in paths: return 1    
    
    return sum(map(go,paths))

print(go('you'))
