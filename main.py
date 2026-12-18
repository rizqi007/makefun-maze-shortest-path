#!/usr/bin/env python3
"""Shortest path through grid mazes.

Reads one or more mazes from the single ``*.in`` file inside ``/input``
and writes answers to the matching ``*.out`` file in ``/output``.
If no such input file exists, falls back to stdin/stdout for testing.

Input format: mazes separated by exactly one empty line, no count line.
Each maze is R lines of C characters: '#' wall, '.' open, 'S' start
(exactly one), 'E' exit (exactly one).  Moves are 4-directional.

Output: one integer per maze, the fewest moves from S to E, or -1
if the exit is unreachable.
"""

import os
import sys


def solve_maze(lines):
    """Return fewest 4-directional moves from S to E, or -1."""
    rows = len(lines)
    if rows == 0:
        return -1
    cols = max(len(line) for line in lines)
    # Flat grid of bytes: 1 = wall, 0 = open.  Padding short rows with
    # walls keeps ragged input safe.
    grid = bytearray(rows * cols)
    start = -1
    target = -1
    for r, line in enumerate(lines):
        base = r * cols
        for c, ch in enumerate(line):
            if ch == '#':
                grid[base + c] = 1
            elif ch == 'S':
                start = base + c
            elif ch == 'E':
                target = base + c
        for c in range(len(line), cols):
            grid[base + c] = 1
    if start < 0 or target < 0:
        return -1
    if start == target:
        return 0

    # Level-by-level BFS: a plain list as the queue with a head index
    # (cheaper than deque.popleft at this scale), a bytearray for the
    # visited set, and no per-cell distance array -- the level counter
    # is the distance.  Walls are pre-marked visited so the neighbour
    # test is a single bytearray lookup.  Early exit as soon as the
    # target is first reached, which BFS guarantees is optimal.
    visited = bytearray(grid)
    visited[start] = 1
    queue = [start]
    append = queue.append
    head = 0
    depth = 0
    last_row_start = (rows - 1) * cols
    while head < len(queue):
        depth += 1
        level_end = len(queue)
        while head < level_end:
            pos = queue[head]
            head += 1
            c = pos % cols
            # Up
            if pos >= cols:
                nb = pos - cols
                if not visited[nb]:
                    if nb == target:
                        return depth
                    visited[nb] = 1
                    append(nb)
            # Down
            if pos < last_row_start:
                nb = pos + cols
                if not visited[nb]:
                    if nb == target:
                        return depth
                    visited[nb] = 1
                    append(nb)
            # Left
            if c > 0:
                nb = pos - 1
                if not visited[nb]:
                    if nb == target:
                        return depth
                    visited[nb] = 1
                    append(nb)
            # Right
            if c < cols - 1:
                nb = pos + 1
                if not visited[nb]:
                    if nb == target:
                        return depth
                    visited[nb] = 1
                    append(nb)
    return -1


def solve_text(text):
    """Solve every maze in *text* and return the output string."""
    answers = []
    current = []
    for raw in text.split('\n'):
        line = raw.rstrip('\r')
        if line == '':
            if current:
                answers.append(str(solve_maze(current)))
                current = []
        else:
            current.append(line)
    if current:
        answers.append(str(solve_maze(current)))
    return '\n'.join(answers) + ('\n' if answers else '')


def main():
    in_dir = '/input'
    in_name = None
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if name.endswith('.in'):
                in_name = name
                break
    if in_name is not None:
        with open(os.path.join(in_dir, in_name), 'r') as fh:
            text = fh.read()
        out_name = in_name[:-3] + '.out'
        os.makedirs('/output', exist_ok=True)
        with open(os.path.join('/output', out_name), 'w') as fh:
            fh.write(solve_text(text))
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == '__main__':
    main()
