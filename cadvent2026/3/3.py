import os
txt = open(f"{os.getcwd()}/I3.txt").read()
lines = txt.split("\n")


from itertools import product

class solver:
    def __init__(self,lines):
        self.res = list(filter(lambda x: x[1] < len(lines[x[0]]) and lines[x[0]][x[1]] == '#',
                  map(lambda x: (x[0], x[1]), product(range(len(lines)), range(max(len(s) for s in lines))))))
        print(self.res)
        return


    def solve1(self):
        points = set(self.res)
        squares = set()

        for ax, ay in points:
            for bx, by in points:
                if by != ay or bx <= ax:
                    continue

                s = bx - ax # get the line
                if (ax, ay + s) in points and (bx, ay + s) in points:
                    squares.add((ax, ay, s))

        return len(squares)

    def rotate90(self,midpoint, point):
        mx, my = midpoint
        x, y = point
        return (mx - (y - my), my + (x - mx))

    def midpoint(self,p1, p2):
        return (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2

    def solve2(self):
        points = set(self.res)
        squares = set()

        for ax, ay in points:
            for bx, by in points:
                midpoint = self.midpoint((ax, ay), (bx, by))
                other1 = self.rotate90(midpoint, (ax, ay))
                other2 = self.rotate90(midpoint, (bx, by))

                if other1 in points and other2 in points:
                    key = tuple(sorted({(ax, ay), (bx, by), other1, other2}))
                    print(key)
                    if len(key) == 4:
                        squares.add(key)

        return len(squares)

print(solver(lines).solve2())
