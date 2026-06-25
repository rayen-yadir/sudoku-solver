"""Optional matplotlib rendering of a grid. Requires: pip install matplotlib

    python visualize.py            # render the project puzzle + solution
    python visualize.py hardest
"""

import sys

import matplotlib.pyplot as plt

import puzzles
from sudoku_solver import solve, is_solved_cell


def draw(ax, grid, clues, title):
    ax.set_title(title)
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 9)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_aspect("equal")

    for k in range(10):
        lw = 2.5 if k % 3 == 0 else 0.6
        ax.plot([k, k], [0, 9], color="black", linewidth=lw)
        ax.plot([0, 9], [k, k], color="black", linewidth=lw)

    for r in range(9):
        for c in range(9):
            cell = grid[r][c]
            if is_solved_cell(cell):
                given = clues[r][c] != 0
                ax.text(
                    c + 0.5, 8.5 - r, str(cell),
                    ha="center", va="center",
                    fontsize=16,
                    fontweight="bold" if given else "normal",
                    color="black" if given else "#1565c0",
                )


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "project"
    puzzle = getattr(puzzles, arg.upper())
    solution = solve(puzzle)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    draw(ax1, puzzle, puzzle, "Puzzle")
    draw(ax2, solution, puzzle, "Solution")
    plt.tight_layout()
    plt.savefig("solution.png", dpi=120)
    print("Saved solution.png")


if __name__ == "__main__":
    main()
