"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles from the single .in file in
$MAKEFUN_INPUT_DIR (default /input) and writes the solved grids to the
matching .out file in $MAKEFUN_OUTPUT_DIR (default /output).  When no
input directory/file is present it falls back to stdin -> stdout, which
is handy for the public sample.

Method: each cell keeps a bitmask of its possible values.  A work queue
propagates every shrink: a cell reduced to one value removes that value
from its row and column, and each inequality a < b trims a below b's
largest remaining value and b above a's smallest remaining value, so
bounds travel through still-empty cells.  Once propagation settles,
hidden singles are placed too: a value that fits in only one cell of a
row or column goes there, which then propagates again.  Only when
neither rule fires does the search branch on the undecided cell with
the fewest values left (MRV), copying the masks for each guess.
"""

import os
import sys

# BELOW[v]: bits for values < v.  ABOVE[v]: bits for values > v.
# Bit (v - 1) stands for value v.
BELOW = [0] * 10
ABOVE = [0] * 10
for _v in range(1, 10):
    BELOW[_v] = (1 << (_v - 1)) - 1
    ABOVE[_v] = ~((1 << _v) - 1)

# VALUE_STR[mask.bit_length()] for a singleton mask is its digit.
VALUE_STR = ("", "1", "2", "3", "4", "5", "6", "7", "8")

_LAYOUT = {}


def layout_for(n):
    """(peers, units) for an n x n grid, cached: peers[i] is cell i's
    row/column neighbours, units are the rows and columns themselves."""
    layout = _LAYOUT.get(n)
    if layout is None:
        peers = []
        for r in range(n):
            for c in range(n):
                cell_peers = [r * n + cc for cc in range(n) if cc != c]
                cell_peers += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(cell_peers))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        layout = (peers, units)
        _LAYOUT[n] = layout
    return layout


def propagate(dom, queue, peers, ineq):
    """Propagate domain shrinks.  Returns False on a contradiction.

    dom[i] is the bitmask of values cell i can still take.  queue holds
    cells whose mask just shrank (initially: every cell).  ineq[i] holds
    (j, i_is_smaller) for each inequality touching cell i.
    """
    below = BELOW
    above = ABOVE
    push = queue.append
    pop = queue.pop
    while queue:
        i = pop()
        m = dom[i]
        if not m:
            return False
        if m & (m - 1) == 0:
            # Singleton: its value leaves the row and column.
            not_m = ~m
            for p in peers[i]:
                pm = dom[p]
                if pm & m:
                    pm &= not_m
                    if not pm:
                        return False
                    dom[p] = pm
                    push(p)
        for j, i_smaller in ineq[i]:
            jm = dom[j]
            if i_smaller:
                # i < j: j must exceed i's smallest, i stay below j's largest.
                new_j = jm & above[(m & -m).bit_length()]
                if new_j != jm:
                    if not new_j:
                        return False
                    dom[j] = new_j
                    push(j)
                    jm = new_j
                new_i = m & below[jm.bit_length()]
            else:
                # j < i: i must exceed j's smallest, j stay below i's largest.
                new_j = jm & below[m.bit_length()]
                if new_j != jm:
                    if not new_j:
                        return False
                    dom[j] = new_j
                    push(j)
                    jm = new_j
                new_i = m & above[(jm & -jm).bit_length()]
            if new_i != m:
                if not new_i:
                    return False
                dom[i] = new_i
                m = new_i
                push(i)
    return True


def hidden_singles(dom, units):
    """(cell, bit) pairs for values with a single home in a row/column.

    For each unit, `once` collects values seen in some cell and `twice`
    values seen in at least two; once & ~twice, minus values already
    placed as singletons, are the hidden singles.
    """
    found = []
    for unit in units:
        once = 0
        twice = 0
        placed = 0
        for i in unit:
            m = dom[i]
            twice |= once & m
            once |= m
            if m & (m - 1) == 0:
                placed |= m
        singles = once & ~twice & ~placed
        while singles:
            bit = singles & -singles
            singles ^= bit
            for i in unit:
                if dom[i] & bit:
                    found.append((i, bit))
                    break
    return found


def search(dom, peers, units, ineq, degrees):
    """Place hidden singles, then branch on the MRV cell; dom is already
    propagated.  Returns the solved masks, or None."""
    while True:
        singles = hidden_singles(dom, units)
        if not singles:
            break
        queue = []
        for i, bit in singles:
            if dom[i] == bit:
                continue
            if not dom[i] & bit:
                return None
            dom[i] = bit
            queue.append(i)
        if not queue:
            break
        if not propagate(dom, queue, peers, ineq):
            return None
    # MRV, ties broken toward the cell tied into the most inequalities:
    # guessing there constrains the grid the most either way.
    best = -1
    best_count = 99
    best_degree = -1
    best_mask = 0
    for i, m in enumerate(dom):
        if m & (m - 1):
            count = m.bit_count()
            if count < best_count or (
                count == best_count and degrees[i] > best_degree
            ):
                best_count = count
                best_degree = degrees[i]
                best = i
                best_mask = m
    if best < 0:
        return dom
    m = best_mask
    while m:
        bit = m & -m
        m ^= bit
        child = dom[:]
        child[best] = bit
        if propagate(child, [best], peers, ineq):
            solved = search(child, peers, units, ineq, degrees)
            if solved is not None:
                return solved
    return None


def solve_puzzle(n, givens, inequalities):
    full = (1 << n) - 1
    dom = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    ineq = [[] for _ in range(n * n)]
    for a, b in inequalities:
        ineq[a].append((b, True))
        ineq[b].append((a, False))
    peers, units = layout_for(n)
    degrees = [len(cell_ineq) for cell_ineq in ineq]
    if not propagate(dom, list(range(n * n)), peers, ineq):
        return dom
    solved = search(dom, peers, units, ineq, degrees)
    return solved if solved is not None else dom


def solve_batch(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        cells = n * n
        givens = nums[pos:pos + cells]
        pos += cells
        inequalities = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            inequalities.append((r1 * n + c1, r2 * n + c2))
        dom = solve_puzzle(n, givens, inequalities)
        for r in range(n):
            row = dom[r * n:(r + 1) * n]
            out_lines.append(
                " ".join(VALUE_STR[m.bit_length()] for m in row))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    in_name = None
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                in_name = name
                break
    if in_name is not None:
        with open(os.path.join(in_dir, in_name), "rb") as f:
            data = f.read()
        result = solve_batch(data)
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        os.makedirs(out_dir, exist_ok=True)
        out_name = in_name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as f:
            f.write(result)
    else:
        data = sys.stdin.buffer.read()
        if data.split():
            sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
