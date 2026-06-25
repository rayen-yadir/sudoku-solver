"""Sudoku solver combining human-style logical techniques with a
backtracking fallback so that any valid puzzle is solved.

Grid representation
-------------------
A grid is a 9x9 list of lists. Each cell is either:
  * an ``int`` in 1..9  -> the value is fixed/solved
  * a ``set`` of ints   -> the remaining candidates for an empty cell

A freshly read puzzle uses ``0`` for empty cells; :func:`init_candidates`
turns those zeros into candidate sets.

Logical techniques implemented (each works on every row, column and box):
  * naked single   -> a cell with a single candidate is placed
  * hidden single  -> a digit that fits only one cell of a unit is placed
  * naked pair      -> two cells sharing the same two candidates eliminate
                       those candidates elsewhere in the unit
  * naked triple    -> three cells whose candidates union to three values
  * hidden pair     -> two digits confined to the same two cells

When logic stalls, :func:`backtrack` guarantees a complete solution.
"""

from __future__ import annotations

import copy
from typing import List, Optional, Set, Tuple, Union

Cell = Union[int, Set[int]]
Grid = List[List[Cell]]
Coord = Tuple[int, int]

# --------------------------------------------------------------------------- #
# Geometry: units (rows, columns, boxes) and peers, computed once.            #
# --------------------------------------------------------------------------- #

def _build_units() -> List[List[Coord]]:
    units: List[List[Coord]] = []
    for r in range(9):                                   # rows
        units.append([(r, c) for c in range(9)])
    for c in range(9):                                   # columns
        units.append([(r, c) for r in range(9)])
    for br in range(0, 9, 3):                            # boxes
        for bc in range(0, 9, 3):
            units.append([(br + i, bc + j) for i in range(3) for j in range(3)])
    return units


ALL_UNITS: List[List[Coord]] = _build_units()


def _build_peers() -> dict[Coord, Set[Coord]]:
    peers: dict[Coord, Set[Coord]] = {}
    for r in range(9):
        for c in range(9):
            p: Set[Coord] = set()
            for cc in range(9):
                p.add((r, cc))
            for rr in range(9):
                p.add((rr, c))
            br, bc = 3 * (r // 3), 3 * (c // 3)
            for i in range(3):
                for j in range(3):
                    p.add((br + i, bc + j))
            p.discard((r, c))
            peers[(r, c)] = p
    return peers


PEERS: dict[Coord, Set[Coord]] = _build_peers()


# --------------------------------------------------------------------------- #
# Candidate bookkeeping                                                        #
# --------------------------------------------------------------------------- #

def is_solved_cell(cell: Cell) -> bool:
    return isinstance(cell, int) and cell != 0


def place(grid: Grid, r: int, c: int, digit: int) -> None:
    """Fix ``digit`` at ``(r, c)`` and remove it from every peer's candidates."""
    grid[r][c] = digit
    for (rr, cc) in PEERS[(r, c)]:
        cell = grid[rr][cc]
        if isinstance(cell, set):
            cell.discard(digit)


def init_candidates(grid: Grid) -> None:
    """Replace 0s by full candidate sets, then prune by the given clues."""
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                grid[r][c] = set(range(1, 10))
    for r in range(9):
        for c in range(9):
            if is_solved_cell(grid[r][c]):
                digit = grid[r][c]
                for (rr, cc) in PEERS[(r, c)]:
                    if isinstance(grid[rr][cc], set):
                        grid[rr][cc].discard(digit)


# --------------------------------------------------------------------------- #
# Logical techniques. Each returns True if it changed the grid.               #
# --------------------------------------------------------------------------- #

def naked_singles(grid: Grid) -> bool:
    changed = False
    for r in range(9):
        for c in range(9):
            cell = grid[r][c]
            if isinstance(cell, set) and len(cell) == 1:
                place(grid, r, c, next(iter(cell)))
                changed = True
    return changed


def hidden_singles(grid: Grid) -> bool:
    changed = False
    for unit in ALL_UNITS:
        for digit in range(1, 10):
            spots = [(r, c) for (r, c) in unit
                     if isinstance(grid[r][c], set) and digit in grid[r][c]]
            if len(spots) == 1:
                r, c = spots[0]
                place(grid, r, c, digit)
                changed = True
    return changed


def naked_pairs(grid: Grid) -> bool:
    changed = False
    for unit in ALL_UNITS:
        pairs = [(r, c) for (r, c) in unit
                 if isinstance(grid[r][c], set) and len(grid[r][c]) == 2]
        for a in range(len(pairs)):
            for b in range(a + 1, len(pairs)):
                (r1, c1), (r2, c2) = pairs[a], pairs[b]
                if grid[r1][c1] == grid[r2][c2]:
                    pair = grid[r1][c1]
                    for (r, c) in unit:
                        if (r, c) in ((r1, c1), (r2, c2)):
                            continue
                        cell = grid[r][c]
                        if isinstance(cell, set) and cell & pair:
                            cell -= pair
                            changed = True
    return changed


def naked_triples(grid: Grid) -> bool:
    changed = False
    for unit in ALL_UNITS:
        cells = [(r, c) for (r, c) in unit
                 if isinstance(grid[r][c], set) and 2 <= len(grid[r][c]) <= 3]
        n = len(cells)
        for a in range(n):
            for b in range(a + 1, n):
                for d in range(b + 1, n):
                    trio = (cells[a], cells[b], cells[d])
                    union = (grid[trio[0][0]][trio[0][1]]
                             | grid[trio[1][0]][trio[1][1]]
                             | grid[trio[2][0]][trio[2][1]])
                    if len(union) == 3:
                        for (r, c) in unit:
                            if (r, c) in trio:
                                continue
                            cell = grid[r][c]
                            if isinstance(cell, set) and cell & union:
                                cell -= union
                                changed = True
    return changed


def hidden_pairs(grid: Grid) -> bool:
    changed = False
    for unit in ALL_UNITS:
        positions = {
            digit: [(r, c) for (r, c) in unit
                    if isinstance(grid[r][c], set) and digit in grid[r][c]]
            for digit in range(1, 10)
        }
        candidates = [d for d in range(1, 10) if len(positions[d]) == 2]
        for i in range(len(candidates)):
            for j in range(i + 1, len(candidates)):
                d1, d2 = candidates[i], candidates[j]
                if positions[d1] == positions[d2]:
                    keep = {d1, d2}
                    for (r, c) in positions[d1]:
                        if grid[r][c] != keep:
                            grid[r][c] = set(keep)   # fresh set: no aliasing
                            changed = True
    return changed


TECHNIQUES = (
    naked_singles,
    hidden_singles,
    naked_pairs,
    naked_triples,
    hidden_pairs,
)


def propagate(grid: Grid) -> None:
    """Apply every technique until none changes the grid any further."""
    changed = True
    while changed:
        changed = any(technique(grid) for technique in TECHNIQUES)


# --------------------------------------------------------------------------- #
# Validation                                                                   #
# --------------------------------------------------------------------------- #

def is_complete(grid: Grid) -> bool:
    return all(is_solved_cell(grid[r][c]) for r in range(9) for c in range(9))


def is_valid(grid: Grid) -> bool:
    """No empty candidate set and no duplicate placed digit in any unit."""
    for r in range(9):
        for c in range(9):
            if isinstance(grid[r][c], set) and not grid[r][c]:
                return False
    for unit in ALL_UNITS:
        seen: Set[int] = set()
        for (r, c) in unit:
            if is_solved_cell(grid[r][c]):
                if grid[r][c] in seen:
                    return False
                seen.add(grid[r][c])
    return True


# --------------------------------------------------------------------------- #
# Backtracking fallback                                                        #
# --------------------------------------------------------------------------- #

def _select_cell(grid: Grid) -> Optional[Coord]:
    """Return the empty cell with the fewest candidates (MRV heuristic)."""
    best: Optional[Coord] = None
    best_len = 10
    for r in range(9):
        for c in range(9):
            cell = grid[r][c]
            if isinstance(cell, set):
                if len(cell) < best_len:
                    best, best_len = (r, c), len(cell)
    return best


def backtrack(grid: Grid) -> Optional[Grid]:
    """Depth-first search guided by candidate sets. Returns a solved grid."""
    if not is_valid(grid):
        return None
    cell = _select_cell(grid)
    if cell is None:
        return grid                      # no empty cell left -> solved
    r, c = cell
    for digit in sorted(grid[r][c]):
        trial = copy.deepcopy(grid)
        place(trial, r, c, digit)
        propagate(trial)
        result = backtrack(trial)
        if result is not None:
            return result
    return None


# --------------------------------------------------------------------------- #
# Public entry point                                                           #
# --------------------------------------------------------------------------- #

def solve(puzzle: Grid) -> Optional[Grid]:
    """Solve a puzzle (9x9 of ints, 0 = empty). Returns a new solved grid
    or ``None`` if the puzzle has no solution."""
    grid = copy.deepcopy(puzzle)
    init_candidates(grid)
    propagate(grid)
    if is_complete(grid):
        return grid
    return backtrack(grid)


# --------------------------------------------------------------------------- #
# Pretty printing                                                             #
# --------------------------------------------------------------------------- #

def format_grid(grid: Grid) -> str:
    lines = []
    for r in range(9):
        if r % 3 == 0 and r != 0:
            lines.append("------+-------+------")
        row = []
        for c in range(9):
            if c % 3 == 0 and c != 0:
                row.append("|")
            cell = grid[r][c]
            row.append(str(cell) if is_solved_cell(cell) else ".")
        lines.append(" ".join(row))
    return "\n".join(lines)


def print_grid(grid: Grid) -> None:
    print(format_grid(grid))
