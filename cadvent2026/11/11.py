import re
from cmath import inf

txt = open("./I11.txt").read().split("\n")

class accumulator():
    def __init__(self):
        self.steps = None
        self.val = 0
        self.intervals = set()
    # silver

    @staticmethod
    def merge(ranges):
        result = []
        for lo, hi in sorted(ranges):
            if not result or lo > result[-1][1] + 1:
                result.append((lo, hi))
            else:
                result[-1] = (result[-1][0], max(result[-1][1], hi))
        return set(result)

    @staticmethod
    def intersect(a, b):
        lo = max(a[0], b[0])
        hi = min(a[1], b[1])
        return (lo, hi) if lo <= hi else None

    def intersect_m(self, ranges, allowed):
        result = set()
        for r in ranges:
            for a in allowed:
                overlap = self.intersect(r, a)
                if overlap is not None:
                    result.add(overlap)
        return self.merge(result)

    def subtract_m(self, ranges, removed):
        result = set()

        for lo, hi in ranges:
            pieces = [(lo, hi)]
            for rlo, rhi in removed:
                next_pieces = []
                for a, b in pieces:
                    if rhi < a or rlo > b:
                        next_pieces.append((a, b))
                    else:
                        if a < rlo:
                            next_pieces.append((a, rlo - 1))
                        if rhi < b:
                            next_pieces.append((rhi + 1, b))
                pieces = next_pieces
            result.update(pieces)

        return self.merge(result)

    @staticmethod
    def truthy(compare):
        _, op, n = compare
        if op == "<":
            return {(-inf, n - 1)}
        if op == ">":
            return {(n + 1, inf)}
        return None

    @staticmethod
    def applies(acc, compare):
        if compare is None:
            return True

        _, op, n = compare
        tests = {
            "<": acc < n,
            ">": acc > n,
        }

        return tests[op]

    def forward(self, start, instructions):
        acc = start
        for step in instructions:
            compute = next(op for op in step if op[0] == "compute")
            compare = next((op for op in step if op[0] == "compare"), None)

            if not self.applies(acc, compare):
                continue

            _, op, c = compute
            if op == "+":
                acc += c
            elif op == "-":
                acc = -c - acc
            else:
                raise ValueError(f"Unsupported computation: {compute}")

        return acc

    @staticmethod
    def preimage(target, compute):
        lo, hi = target
        _, op, c = compute

        if op == "+":
            return (lo - c, hi - c)
        if op == "-":
            return (-c - hi, -c - lo)
        raise ValueError(f"Unsupported computation: {compute}")

    def reverse_step(self, target_ranges, step):
        compute = next(op for op in step if op[0] == "compute")
        compare = next((op for op in step if op[0] == "compare"), None)

        if compare is None:
            return self.merge(self.preimage(r, compute) for r in target_ranges)

        condition = self.truthy(compare)
        assigned = {
            self.preimage(r, compute)
            for r in target_ranges
        }
        assigned = self.intersect_m(assigned, condition)

        false_condition = self.subtract_m({(-inf, inf)}, condition)
        unchanged = self.intersect_m(target_ranges, false_condition)

        return self.merge(assigned | unchanged)

    def backward(self, target, instructions):
        ranges = {(target, target)}
        for step in reversed(instructions):
            ranges = self.reverse_step(ranges, step)
        return ranges


class solver():
    def __init__(self):
        self.insts = self.read()
        self.acc = accumulator()
        self.acc.steps = self.insts
        pass

    # bronze
    @staticmethod
    def read():
        PATTERN = re.compile(
            r"^\s*acc\s*=\s*(.*?)"
            r"(?:\s+if\s+(acc\s*[<>]\s*-?\d+))?\s*$"
        )

        def parse_line(line):
            match = PATTERN.fullmatch(line)
            if not match:
                raise ValueError(f"Invalid assignment: {line!r}")

            expression_text, condition_text = match.groups()
            result = []

            compute_match = re.fullmatch(
                r"acc\s*([+-])\s*(-?\d+)",
                expression_text,
            )
            if compute_match:
                operator, number = compute_match.groups()
                number = int(number)

                # acc + n  -> acc + n
                # acc - n  -> acc + (-n)
                result.append(("compute", "+", number if operator == "+" else -number))
            else:
                compute_match = re.fullmatch(r"(-?\d+)\s*-\s*acc", expression_text)
                if not compute_match:
                    raise ValueError(f"Invalid expression: {expression_text!r}")

                number = int(compute_match.group(1))

                # n - acc -> -acc - (-n)
                result.append(("compute", "-", -number))

            if condition_text:
                compare_match = re.fullmatch(
                    r"acc\s*([<>])\s*(-?\d+)",
                    condition_text.strip(),
                )
                if not compare_match:
                    raise ValueError(f"Invalid condition: {condition_text!r}")

                operator, number = compare_match.groups()
                result.append(("compare", operator, int(number)))



            return result

        parsed = [parse_line(line) for line in txt if line.strip()]
        return parsed

    def solve1(self):
        acc = accumulator()
        end_value = acc.forward(start=2026, instructions=self.insts)
        print(end_value)
    def solve2(self):
        acc = accumulator()
        starting_ranges = acc.backward(target=2026, instructions=self.insts)
        print(starting_ranges)
        print("intervals:", sum(hi - lo + 1 for lo, hi in starting_ranges))
solver().solve1()
solver().solve2()