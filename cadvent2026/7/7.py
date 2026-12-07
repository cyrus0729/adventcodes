import os
import re

txt = open("./E7.txt").read()


class solver:
    def __init__(self):
        self.coordinates = {}
        self.offsets = {}
        self.mids = []
        for match in re.finditer(r"\b([A-Z]+)\s+is\s+at\s+(-?\d+)\s*,\s*(-?\d+)", txt):
            label, x, y = match.groups()
            self.coordinates[label] = (int(x), int(y))
        for match in re.finditer(
            r"\b([A-Z]+)\s+is\s+([+-]?\d+)\s*,\s*([+-]?\d+)\s+from\s+([A-Z]+)", txt
        ):
            label, dx, dy, reference = match.groups()
            self.offsets[label] = {"from": reference, "offset": (int(dx), int(dy))}
        for match in re.finditer(
            r"\b([A-Z]+)\s+is\s+between\s+([A-Z]+)\s+and\s+([A-Z]+)", txt
        ):
            label, first, second = match.groups()
            self.mids.append({"item": label, "endpoints": (first, second)})

    def midpoint(self, p1, p2):
        return ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)

    def get_coordinate(self, label):
        if label in self.coordinates:
            return self.coordinates[label]
        if label in self.mids:
            return self.midpoint([self.get_coordinate(x) for x in self.mids[label]])
        if label in self.offsets:
            return tuple(
                map(
                    sum,
                    self.get_coordinate(self.offsets[label]["from"]),
                    self.offsets[label]["offset"],
                )
            )

    def solve1(self):
        return self.get_coordinate("SHOVEL")


print(solver().solve1())
