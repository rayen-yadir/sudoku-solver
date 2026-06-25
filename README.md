# Sudoku Solver

Un solveur de Sudoku en Python qui combine des **techniques de résolution humaines**
(logique pure) avec un **backtracking** en filet de sécurité. Toute grille valide
est donc résolue, même les plus difficiles.

```
Puzzle:                         Solution:
5 6 . | . . . | 2 3 9           5 6 7 | 8 4 1 | 2 3 9
. 3 9 | 6 2 . | . . .           8 3 9 | 6 2 5 | 7 1 4
. . . | 9 . . | 6 . 8           1 4 2 | 9 3 7 | 6 5 8
------+-------+------    --->    ------+-------+------
2 9 . | . 8 . | . . 7           2 9 6 | 1 8 3 | 5 4 7
7 . 1 | 4 . . | 9 6 .           7 8 1 | 4 5 2 | 9 6 3
. 5 . | 7 . . | . . .           3 5 4 | 7 6 9 | 8 2 1
------+-------+------           ------+-------+------
4 7 8 | . . . | 3 9 2           4 7 8 | 5 1 6 | 3 9 2
. . . | . . . | . 7 .           6 1 3 | 2 9 8 | 4 7 5
. . . | . 7 4 | . 8 .           9 2 5 | 3 7 4 | 1 8 6
```

## Principe

Chaque case de la grille est soit un **entier** (valeur fixée), soit un
**ensemble de candidats** (les chiffres encore possibles). Le solveur applique en
boucle des techniques logiques jusqu'à stabilisation, puis bascule sur le
backtracking si la logique seule ne suffit pas.

Les 27 unités du Sudoku (9 lignes, 9 colonnes, 9 boîtes) sont traitées de manière
uniforme : chaque technique s'applique automatiquement aux trois types d'unité.

### Techniques implémentées

| Technique        | Effet                                                              |
|------------------|-------------------------------------------------------------------|
| Naked single     | Une case n'a qu'un seul candidat → on le place                    |
| Hidden single    | Un chiffre n'a qu'une place possible dans l'unité → on le place   |
| Naked pair       | Deux cases partagent les deux mêmes candidats → élimination       |
| Naked triple     | Trois cases dont l'union des candidats fait trois chiffres        |
| Hidden pair      | Deux chiffres confinés aux deux mêmes cases → on réduit ces cases |
| Backtracking     | Recherche en profondeur (heuristique MRV) si la logique stagne    |

## Installation

Le cœur du solveur ne dépend que de la bibliothèque standard de Python (3.9+).
La visualisation est optionnelle.

```bash
git clone https://github.com/<ton-utilisateur>/sudoku-solver.git
cd sudoku-solver
pip install -r requirements.txt   # uniquement pour visualize.py (matplotlib)
```

## Utilisation

```bash
python main.py                # résout la grille du projet
python main.py easy           # grille facile (logique seule)
python main.py hardest        # grille "la plus dure du monde"
echo "53..7....6..195...." | python main.py -   # depuis stdin (81 caractères)
```

En tant que bibliothèque :

```python
from sudoku_solver import solve, print_grid

puzzle = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    # ... 8 autres lignes (0 = case vide)
]
solution = solve(puzzle)   # renvoie une nouvelle grille, ou None si insoluble
print_grid(solution)
```

Visualisation (génère `solution.png`) :

```bash
python visualize.py project
```

## Tests

```bash
python tests.py        # ou : python -m pytest
```

## Structure

```
sudoku-solver/
├── sudoku_solver.py   # cœur : techniques logiques + backtracking
├── puzzles.py         # grilles d'exemple
├── main.py            # interface en ligne de commande
├── visualize.py       # rendu matplotlib (optionnel)
├── tests.py           # suite de tests
├── requirements.txt
└── README.md
```

## Licence

MIT
