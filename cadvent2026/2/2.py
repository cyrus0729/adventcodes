import os
txt = open(f"{os.getcwd()}/I2.txt").read()

class solver:
    def __init__(self):
        self.lists = {
            "r": 'oygbvr',
            "o": 'ygbvro',
            "y": 'gbvroy',
            "g": 'bvroyg',
            "b": 'vroygb',
            "v": 'roygbv',
        }

    def find(self,list,v):
        return list.index(v) if v in list else None

    def solve1(self,algo):
        s = 0
        cur = 'r'
        for v in algo:  # 1
            s += ((self.find(self.lists[cur],v)) + 1)
            cur = v
        return s

    def solve2(self,algo):
        priority = {'r': 0, 'v': 1, 'b': 2,'g': 3,'y': 4,'o': 5}
        new_algo = sorted(algo, key=lambda ch: priority[ch])
        return self.solve1(new_algo)

print(solver().solve2(list(txt)))