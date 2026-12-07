# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# SPDX-License-Identifier: AGPL-3.0-only
# Copied unchanged from bee-superposition-microtubule v0.1.2 (square.py).
"""The square lattice: the discriminating geometry test, v0.1.1.

A regular square tiling. Each cell has 4 neighbours, one per shared
edge, at 90-degree steps, at distance 1. The interior angle is 90
degrees; a path that changes direction at a cell turns by 90 degrees.

This lattice is NOT a microtubule claim and NOT bee geometry. It is
here for one purpose: the phase rule of the toy says the geometric
phase per turn is the turn angle itself, so on a square lattice the
phase per turn is pi/2 (not pi/3 as on the honeycomb). The visibility
curve of a straight path superposed with an m-turn path must then
have its minimum at turn-count difference 2 (phase difference pi)
and its full return at difference 4 (phase difference 2*pi) --
where the honeycomb's minimum is at 3 and its return at 6. If the
minimum and the return move with the lattice angle, the wrap is
geometry, not a honeycomb artefact; if they do not move, the phase
rule itself is wrong. That is the discriminating test of v0.1.1.

The square lattice is bipartite by checkerboard colouring
((x + y) mod 2): every step changes colour, like the honeycomb's
two sublattices. A 3x3 patch has 9 cells, 5 of one colour, 4 of
the other.

Paths have the same shape as the honeycomb paths (a sequence of
cells, each step to a neighbour), so the same superposition
machinery applies with PHASE_PER_TURN = pi/2 and the square turn
count. Straight and zigzag paths through the same barrier have the
same number of barrier links and differ only in turns.
"""

from __future__ import annotations

import math

# Neighbour offsets in order of increasing direction angle
# (0, 90, 180, 270 deg).
NEIGHBOUR_OFFSETS = ((1, 0), (0, 1), (-1, 0), (0, -1))
N_NEIGHBOURS = 4
NEIGHBOUR_DISTANCE = 1.0  # cell centres one unit apart
INTERIOR_ANGLE_DEG = 90.0
TURN_ANGLE_DEG = 90.0  # direction change at a cell
PHASE_PER_TURN = math.pi / 2.0  # geometric phase per 90-degree turn (designed)


def cell_center(x: int, y: int) -> tuple[float, float]:
    """Pixel position of a cell centre (the cell itself)."""
    return (float(x), float(y))


def neighbours(x: int, y: int) -> list[tuple[int, int]]:
    """The 4 neighbour cells of (x, y), in direction-angle order."""
    return [(x + dx, y + dy) for dx, dy in NEIGHBOUR_OFFSETS]


def direction_angle(direction: tuple[int, int]) -> float:
    """Angle in degrees of a neighbour direction (0..360)."""
    if direction not in NEIGHBOUR_OFFSETS:
        raise ValueError(f"not a neighbour direction: {direction!r}")
    x, y = direction
    return math.degrees(math.atan2(y, x)) % 360.0


def manhattan_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    """Shortest path length in edges between two cells."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def checkerboard_patch(n: int = 3) -> dict:
    """Checkerboard colouring of an n x n cell patch.

    Every step changes colour, so the cell graph is bipartite.
    A 3x3 patch has 9 cells: 5 even, 4 odd.
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    even = sum(1 for x in range(n) for y in range(n) if (x + y) % 2 == 0)
    odd = n * n - even
    bipartite = True
    for x in range(n):
        for y in range(n):
            for dx, dy in NEIGHBOUR_OFFSETS:
                nx, ny = x + dx, y + dy
                if 0 <= nx < n and 0 <= ny < n:
                    if (nx + ny) % 2 == (x + y) % 2:
                        bipartite = False
    return {"bipartite": bipartite, "n_cells": n * n,
            "even": even, "odd": odd}


def _step(cell: tuple[int, int], direction: tuple[int, int]) -> tuple[int, int]:
    return (cell[0] + direction[0], cell[1] + direction[1])


def straight_path(direction: tuple[int, int], n_steps: int,
                  start: tuple[int, int] = (0, 0)) -> list[tuple[int, int]]:
    """n_steps in one neighbour direction. 0 turns."""
    if direction not in NEIGHBOUR_OFFSETS:
        raise ValueError(f"not a neighbour direction: {direction!r}")
    if n_steps < 0:
        raise ValueError("n_steps must be >= 0")
    path = [start]
    for _ in range(n_steps):
        path.append(_step(path[-1], direction))
    return path


def zigzag_path(n_steps: int, dir_a: tuple[int, int] = (1, 0),
                dir_b: tuple[int, int] = (0, 1),
                start: tuple[int, int] = (0, 0)) -> list[tuple[int, int]]:
    """Alternating two adjacent neighbour directions. A turn at every step
    after the first: n_steps - 1 turns for n_steps steps."""
    idx_a = NEIGHBOUR_OFFSETS.index(dir_a)
    idx_b = NEIGHBOUR_OFFSETS.index(dir_b)
    if (idx_b - idx_a) % 4 not in (1, 3):
        raise ValueError("zigzag directions must be adjacent (90 deg apart)")
    path = [start]
    for i in range(n_steps):
        d = dir_a if i % 2 == 0 else dir_b
        path.append(_step(path[-1], d))
    return path


def path_with_turns(n_steps: int, n_turns: int,
                    dir_a: tuple[int, int] = (1, 0),
                    dir_b: tuple[int, int] = (0, 1),
                    start: tuple[int, int] = (0, 0)) -> list[tuple[int, int]]:
    """n_steps split into n_turns + 1 straight segments alternating two
    adjacent directions, as evenly as possible. Exactly n_turns turns
    (each segment junction is a 90-degree turn), same edge count as a
    straight path of n_steps."""
    if n_turns < 0 or n_turns > max(0, n_steps - 1):
        raise ValueError(f"n_turns must be in [0, {max(0, n_steps - 1)}]")
    idx_a = NEIGHBOUR_OFFSETS.index(dir_a)
    idx_b = NEIGHBOUR_OFFSETS.index(dir_b)
    if (idx_b - idx_a) % 4 not in (1, 3):
        raise ValueError("turn directions must be adjacent (90 deg apart)")
    n_segments = n_turns + 1
    base, extra = divmod(n_steps, n_segments)
    path = [start]
    for seg in range(n_segments):
        d = dir_a if seg % 2 == 0 else dir_b
        for _ in range(base + (1 if seg < extra else 0)):
            path.append(_step(path[-1], d))
    return path


def directions(path: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """The step direction of each link of the path."""
    return [(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1])
            for i in range(len(path) - 1)]


def edge_count(path: list[tuple[int, int]]) -> int:
    """Number of square edges crossed = number of links."""
    return len(path) - 1


def turn_count(path: list[tuple[int, int]]) -> int:
    """Number of 90-degree direction changes."""
    dirs = directions(path)
    return sum(1 for i in range(1, len(dirs)) if dirs[i] != dirs[i - 1])


def barrier_links(path: list[tuple[int, int]], width: int) -> list[int]:
    """Indices of the barrier links: a block of `width` consecutive links,
    centred on the path. The wave tunnels through exactly these links."""
    n = edge_count(path)
    if width < 0:
        raise ValueError("width must be >= 0")
    w = min(width, n)
    start = (n - w) // 2
    return list(range(start, start + w))
