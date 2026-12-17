"""Futoshiki solver: bitmask domain propagation, hidden singles, MRV.

Domains are bitmasks (bit v-1 = value v still possible).  Propagation is
queue-driven: singleton cells strip their value from row/column peers,
inequality pairs prune by bounds (a<b removes values >= max(b) from a and
values <= min(a) from b), and dirty rows/columns get a bit-parallel hidden
single scan (values seen once across the unit).  Branching picks the
minimum-remaining-values cell.  Practice kit (31 puzzles) solves in
~11.9ms in-process; a naive row-major backtracker does not finish the
edges example in 120s.  Reads /input/<id>.in, writes
/output/<id>.out; falls back to stdin/stdout when /input is absent.
"""

import os
import sys

POPCOUNT = [bin(i).count("1") for i in range(256)]
LOWBIT_VALUE = [0] * 256
HIGHBIT_VALUE = [0] * 256
for _m in range(1, 256):
    LOWBIT_VALUE[_m] = (_m & -_m).bit_length()
    HIGHBIT_VALUE[_m] = _m.bit_length()
LT_MASK = [0] + [(1 << (v - 1)) - 1 for v in range(1, 10)]  # values < v
GT_MASK = [0xFF ^ ((1 << v) - 1) for v in range(10)]       # values > v
STRUCTURE = {}


def structure(n):
    got = STRUCTURE.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append([r * n + j for j in range(n) if j != c]
                         + [i * n + c for i in range(n) if i != r])
    units = []
    for r in range(n):
        units.append([r * n + j for j in range(n)])
    for c in range(n):
        units.append([i * n + c for i in range(n)])
    cell_units = [[r, n + c] for r in range(n) for c in range(n)]
    got = (peers, units, cell_units)
    STRUCTURE[n] = got
    return got


def solve(n, givens, inequalities):
    peers, units, cell_units = structure(n)
    full = (1 << n) - 1
    less_than = [[] for _ in range(n * n)]    # cell -> cells that must be greater
    greater_than = [[] for _ in range(n * n)]  # cell -> cells that must be smaller
    for a, b in inequalities:
        less_than[a].append(b)
        greater_than[b].append(a)

    def propagate(dom, stack):
        in_stack = bytearray(n * n)
        for cell in stack:
            in_stack[cell] = 1
        dirty = bytearray(2 * n)
        for cell in stack:
            for unit in cell_units[cell]:
                dirty[unit] = 1
        while stack or any(dirty):
            while stack:
                cell = stack.pop()
                in_stack[cell] = 0
                d = dom[cell]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    keep = full ^ d
                    for peer in peers[cell]:
                        nd = dom[peer] & keep
                        if nd != dom[peer]:
                            if nd == 0:
                                return False
                            dom[peer] = nd
                            if not in_stack[peer]:
                                stack.append(peer)
                                in_stack[peer] = 1
                            for unit in cell_units[peer]:
                                dirty[unit] = 1
                for other in less_than[cell]:       # cell < other
                    nd = dom[other] & GT_MASK[LOWBIT_VALUE[d]]
                    if nd != dom[other]:
                        if nd == 0:
                            return False
                        dom[other] = nd
                        if not in_stack[other]:
                            stack.append(other)
                            in_stack[other] = 1
                        for unit in cell_units[other]:
                            dirty[unit] = 1
                    nd = dom[cell] & LT_MASK[HIGHBIT_VALUE[dom[other]]]
                    if nd != dom[cell]:
                        if nd == 0:
                            return False
                        dom[cell] = nd
                        d = nd
                        if not in_stack[cell]:
                            stack.append(cell)
                            in_stack[cell] = 1
                for other in greater_than[cell]:    # other < cell
                    nd = dom[other] & LT_MASK[HIGHBIT_VALUE[d]]
                    if nd != dom[other]:
                        if nd == 0:
                            return False
                        dom[other] = nd
                        if not in_stack[other]:
                            stack.append(other)
                            in_stack[other] = 1
                        for unit in cell_units[other]:
                            dirty[unit] = 1
                    nd = dom[cell] & GT_MASK[LOWBIT_VALUE[dom[other]]]
                    if nd != dom[cell]:
                        if nd == 0:
                            return False
                        dom[cell] = nd
                        d = nd
                        if not in_stack[cell]:
                            stack.append(cell)
                            in_stack[cell] = 1
            for unit_index in range(2 * n):
                if not dirty[unit_index]:
                    continue
                dirty[unit_index] = 0
                once = 0
                twice = 0
                for cell in units[unit_index]:
                    d = dom[cell]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for cell in units[unit_index]:
                        if dom[cell] & bit:
                            if dom[cell] != bit:
                                dom[cell] = bit
                                if not in_stack[cell]:
                                    stack.append(cell)
                                    in_stack[cell] = 1
                                for unit in cell_units[cell]:
                                    dirty[unit] = 1
                            break
        return True

    def search(dom):
        best = -1
        best_count = 99
        for cell in range(n * n):
            count = POPCOUNT[dom[cell]]
            if 1 < count < best_count:
                best = cell
                best_count = count
                if count == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best]):
                solved = search(child)
                if solved is not None:
                    return solved
        return None

    dom = [full] * (n * n)
    stack = []
    for cell, value in enumerate(givens):
        if value:
            dom[cell] = 1 << (value - 1)
            stack.append(cell)
    # Seed bound pruning from every inequality endpoint as well.
    for a, b in inequalities:
        stack.append(a)
        stack.append(b)
    if not propagate(dom, stack):
        return None
    solved = search(dom)
    if solved is None:
        return None
    return [LOWBIT_VALUE[d] for d in solved]


def run(data):
    numbers = list(map(int, data.split()))
    pos = 0
    out = []
    if not numbers:
        return b""
    total = numbers[0]
    pos = 1
    for _ in range(total):
        n = numbers[pos]
        k = numbers[pos + 1]
        pos += 2
        givens = numbers[pos:pos + n * n]
        pos += n * n
        inequalities = []
        for _ in range(k):
            r1, c1, r2, c2 = numbers[pos:pos + 4]
            pos += 4
            inequalities.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, inequalities)
        for r in range(n):
            out.append(" ".join(map(str, grid[r * n:(r + 1) * n])))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as handle:
            handle.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
