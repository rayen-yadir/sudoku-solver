"""Command-line runner.

Usage:
    python main.py                # solves the bundled project puzzle
    python main.py easy           # solves a named bundled puzzle
    python main.py hardest
    echo "<81 digits>" | python main.py -   # solve a puzzle from stdin
"""

import sys

import puzzles
from sudoku_solver import solve, print_grid, is_valid, is_complete


def parse_string(text: str):
    """Parse 81 characters (digits, '0' or '.' for blanks) into a grid."""
    chars = [ch for ch in text if ch.isdigit() or ch == "."]
    if len(chars) != 81:
        raise ValueError(f"expected 81 cells, got {len(chars)}")
    flat = [0 if ch in "0." else int(ch) for ch in chars]
    return [flat[i * 9:(i + 1) * 9] for i in range(9)]


def load_puzzle(arg: str):
    if arg == "-":
        return parse_string(sys.stdin.read())
    name = arg.upper()
    if hasattr(puzzles, name):
        return getattr(puzzles, name)
    raise SystemExit(f"unknown puzzle '{arg}' "
                     f"(try: project, easy, hardest, or '-' for stdin)")


def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else "project"
    puzzle = load_puzzle(arg)

    print("Puzzle:")
    print_grid(puzzle)

    solution = solve(puzzle)
    print("\nSolution:")
    if solution is None:
        print("No solution exists for this puzzle.")
        return
    print_grid(solution)

    ok = is_complete(solution) and is_valid(solution)
    print(f"\nValid and complete: {ok}")


if __name__ == "__main__":
    main()
