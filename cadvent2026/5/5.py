import os
from itertools import product
from functools import cache

txt = open(f"{os.getcwd()}/I5.txt").read()
lines = txt.split("\n")

class solver:
    def __init__(self):
        self.sum = 0
        self.buttons = txt.split()
        return

    def press(self, value: int, button: str) -> int | None:
        button = button.strip()

        if button == "[oct]":
            return int(oct(value)[2:])

        if button == "[bksp]":
            return value // 10

        if button.startswith("[*") and button.endswith("]"):
            factor = int(button[2:-1])
            return value * factor

        if button.startswith("[/") and button.endswith("]"):
            divisor = int(button[2:-1])
            return value // divisor

        if "->" in button:
            old, new = map(int, button[1:-1].split("->"))
            return int(str(value).replace(str(old), str(new)))

        if button.startswith("[") and button.endswith("]"):
            digit = int(button[1:-1])
            return (value * 10) + digit
        return None

    def press_truncate(self,value, button):
        return self.press(value,button) > 9999 and value or self.press(value,button)

    def solve1(self):
        total = list(product(self.buttons,repeat=3))
        nums = set()
        nums.add(0) # nothing lol
        for a in total:
            count = 0
            for button in a:
                count = self.press(count, button)
            nums.add(count)
        return sum(nums)

    @cache
    def solve2(self):
        seen = {0}
        stack = [0]

        while stack:
            current = stack.pop() # consume path

            for button in self.buttons: # enumerate all possible paths
                next_number = self.press_truncate(current, button)
                if next_number not in seen: # okay something new
                    seen.add(next_number) # seen
                    stack.append(next_number) # queue it up

        return sum(seen)

solver = solver()
print(solver.solve2())