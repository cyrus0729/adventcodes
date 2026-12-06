import os
from itertools import product, batched

txt = open(f"{os.getcwd()}/I4.txt").read()
lines = txt.split("\n")

class solver:
    def __init__(self):
        self.codes = lines

        self.lookup = {
            '?': 'r',
            'r': 'o',
            'o': 'y',
            'y': 'g',
            'g': 'b',
            'b': 'v',
            'v': 'r',
        }

        return

    def shortest_truncated_repetition(self, s: str) -> str:
        """shortest unit who forms s if repeated, allowing a partial last copy"""
        for length in range(1, len(s) + 1):
            unit = s[:length]
            if (unit * ((len(s) + length - 1) // length))[:len(s)] == s:
                return unit
        return s

    def solve1(self) -> int: # short enough, hope this doesnt bite me in the ass lol its like 2am i cba
        sum = 0
        choices = "roygbv"
        for x in self.codes:
            lowest = 100000000000000000
            pattern = x
            slots = pattern.count("?")

            # search space reduction
            if slots == 0:
               sum += len(self.shortest_truncated_repetition(pattern))
               continue
            if slots == len(pattern) or len(set(pattern)) < 3:
                sum += 1
                continue

            for i in range(1, len(x)+1):
                for letters in product(choices, repeat=i):
                    combo = "".join(letters)
                    if all(
                            char == "?" or char == combo[index % len(combo)]
                            for index, char in enumerate(pattern)
                    ):
                        lowest=i
                        break

            sum+=lowest

        return sum

    def nand(self,a, b):
        return ''.join('0' if x != '?' and y != '?' and x!=y else '1'
                       for x, y in zip(a, b))

    def solve2(self) -> int: # morning me. it did.
        pattern: str = "".join(self.codes)
        maxes = len(pattern)
        for i in range(1,maxes):
            substrs = ["".join(piece) for piece in batched(pattern, i)]
            lens = len(substrs)
            good = True
            for first in range(lens):
                if not good: break
                for second in range(first,lens):
                    if first == second: continue
                    if not good: break
                    a = substrs[first]
                    b = substrs[second]
                    if '0' in self.nand(a, b):
                        good = False
            if good:
                print(substrs, "works")
                return i
        return -11

solver = solver()
print(solver.solve2())