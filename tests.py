"""Tests for the Sudoku solver. Run with: python -m pytest  (or python tests.py)"""

import copy

import puzzles
from sudoku_solver import (
    solve, is_valid, is_complete, ALL_UNITS, init_candidates, propagate,
)


def _respects_clues(puzzle, solution):
    for r in range(9):
        for c in range(9):
            if puzzle[r][c] != 0 and puzzle[r][c] != solution[r][c]:
                return False
    return True


def _is_proper_solution(puzzle, solution):
    if solution is None or not is_complete(solution) or not is_valid(solution):
        return False
    if not _respects_clues(puzzle, solution):
        return False
    # every unit must contain 1..9 exactly once
    for unit in ALL_UNITS:
        if {solution[r][c] for (r, c) in unit} != set(range(1, 10)):
            return False
    return True


def test_project_puzzle():
    assert _is_proper_solution(puzzles.PROJECT, solve(puzzles.PROJECT))


def test_easy_puzzle():
    assert _is_proper_solution(puzzles.EASY, solve(puzzles.EASY))


def test_hardest_puzzle():
    assert _is_proper_solution(puzzles.HARDEST, solve(puzzles.HARDEST))


def test_easy_solved_by_logic_only():
    """The easy puzzle should not require backtracking."""
    grid = copy.deepcopy(puzzles.EASY)
    init_candidates(grid)
    propagate(grid)
    assert is_complete(grid) and is_valid(grid)


def test_solve_does_not_mutate_input():
    original = copy.deepcopy(puzzles.PROJECT)
    solve(puzzles.PROJECT)
    assert puzzles.PROJECT == original


def test_unsolvable_returns_none():
    bad = [row[:] for row in puzzles.PROJECT]
    bad[0][2] = 5          # duplicate 5 in the first row -> contradiction
    assert solve(bad) is None


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
        except AssertionError:
            failed += 1
            print(f"FAIL  {t.__name__}")
    print(f"\n{len(tests) - failed}/{len(tests)} tests passed")
    raise SystemExit(1 if failed else 0)
