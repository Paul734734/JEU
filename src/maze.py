# =============================================================
#  maze.py  —  Labyrinthe par matrices 0 / 1
# =============================================================
#
#  ┌─────────────────────────────────────────────────────────┐
#  │  REPRÉSENTATION PAR MATRICE                             │
#  │                                                         │
#  │  grid[r][c]  =  0  →  WALL   (arbre, infranchissable)  │
#  │  grid[r][c]  =  1  →  PATH   (chemin vide, praticable) │
#  │  grid[r][c]  =  3  →  BANANA (objectif final)          │
#  │                                                         │
#  │  Exemple visuel (5×5) :                                 │
#  │    [0, 0, 0, 0, 0]   ← bordure = murs                  │
#  │    [0, 1, 1, 1, 0]   ← routes intérieures              │
#  │    [0, 1, 0, 1, 0]   ← 0 = arbre au milieu             │
#  │    [0, 1, 1, 3, 0]   ← 3 = banane en bas droite        │
#  │    [0, 0, 0, 0, 0]   ← bordure = murs                  │
#  └─────────────────────────────────────────────────────────┘


import random
import sys
from collections import deque
from src.constants import ROWS, COLS, WALL, PATH, BANANA


# ──────────────────────────────────────────────────────────────
#  MATRICES PRÉDÉFINIES (Niveaux 1 et 2)
#  Plusieurs routes disponibles → joueur peut choisir son chemin
# ──────────────────────────────────────────────────────────────

LEVEL_1 = [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,1,1,1,1,1,0,1,1,1,1,1,1,1,0,1,1,1,1,0],
    [0,1,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0,0,1,0],
    [0,1,0,1,1,1,1,1,1,0,1,1,0,1,1,1,1,0,1,0],
    [0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0],
    [0,1,1,1,1,1,1,0,1,1,1,1,1,1,1,0,1,1,1,0],
    [0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0],
    [0,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1,1,0],
    [0,1,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0],
    [0,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,0],
    [0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,1,0],
    [0,1,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1,0],
    [0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,1,0,1,0],
    [0,1,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1,1,1,0],
]

LEVEL_2 = [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,1,1,1,0,1,1,1,1,1,1,1,1,1,0,1,1,1,1,0],
    [0,1,0,1,0,1,0,0,0,0,0,0,0,1,0,1,0,0,1,0],
    [0,1,0,1,1,1,1,0,1,1,1,0,0,1,1,1,0,0,1,0],
    [0,1,0,0,0,0,1,0,1,0,1,0,1,0,0,0,1,0,1,0],
    [0,1,1,1,1,0,1,1,1,0,1,1,1,0,1,0,1,1,1,0],
    [0,0,0,0,1,0,0,0,0,0,0,0,1,0,1,0,0,0,1,0],
    [0,1,1,0,1,1,1,1,1,0,1,0,1,1,1,1,1,0,1,0],
    [0,1,1,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0],
    [0,1,0,1,1,1,1,0,1,1,1,1,1,1,1,0,1,0,1,0],
    [0,1,0,1,0,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0],
    [0,1,0,1,0,1,1,1,1,1,1,1,0,0,1,1,1,0,1,0],
    [0,1,0,0,0,1,0,0,0,0,0,1,0,1,0,0,1,0,1,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
]


class Maze:
    """
    Gère la grille du labyrinthe courant.

    Attributs publics :
        grid        → matrice 2D  (ROWS × COLS)
        banana_pos  → (row, col) de la banane
    """

    def __init__(self, level: int):
        self.level      = level
        self.grid       = self._load(level)
        self.banana_pos = self._place_banana()

    # ── Chargement ────────────────────────────────────────
    def _load(self, level: int) -> list:
        if level == 1:
            return [r[:] for r in LEVEL_1]     # copie profonde
        elif level == 2:
            return [r[:] for r in LEVEL_2]
        else:
            return self._generate_dfs(level)

    # ── Génération DFS ────────────────────────────────────
    def _generate_dfs(self, level: int) -> list:
        """
        Algorithme DFS récursif.
        Plus level est grand, moins on creuse → moins de routes.
        """
        sys.setrecursionlimit(5000)
        grid = [[WALL] * COLS for _ in range(ROWS)]

        # Probabilité de creuser : diminue avec le niveau
        prob = 1.0 - (level - 3) * 0.15   # 0.95 / 0.80 / 0.65

        def carve(r, c):
            grid[r][c] = PATH
            dirs = [(0,2),(0,-2),(2,0),(-2,0)]
            random.shuffle(dirs)
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 1 <= nr < ROWS-1 and 1 <= nc < COLS-1:
                    if grid[nr][nc] == WALL and random.random() < prob:
                        grid[r + dr//2][c + dc//2] = PATH   # mur intermédiaire
                        carve(nr, nc)

        carve(1, 1)
        # Garantit que l'arrivée est accessible
        grid[ROWS-2][COLS-2] = PATH
        grid[ROWS-2][COLS-3] = PATH
        grid[ROWS-3][COLS-2] = PATH
        return grid

    # ── Placement de la banane ────────────────────────────
    def _place_banana(self) -> tuple:
        """Place la banane sur la première case PATH en partant du coin bas-droit."""
        for r in range(ROWS-2, 0, -1):
            for c in range(COLS-2, 0, -1):
                if self.grid[r][c] == PATH:
                    self.grid[r][c] = BANANA
                    return (r, c)
        return (ROWS-2, COLS-2)

    # ── Accesseurs ────────────────────────────────────────
    def is_walkable(self, r: int, c: int) -> bool:
        """True si la case (r,c) est praticable (PATH ou BANANA)."""
        if 0 <= r < ROWS and 0 <= c < COLS:
            return self.grid[r][c] != WALL
        return False

    def get_cell(self, r: int, c: int) -> int:
        """Retourne la valeur de la cellule (WALL si hors limites)."""
        if 0 <= r < ROWS and 0 <= c < COLS:
            return self.grid[r][c]
        return WALL

    def get_empty_cells(self) -> list:
        """Retourne toutes les positions (r,c) avec PATH."""
        return [(r, c) for r in range(ROWS) for c in range(COLS)
                if self.grid[r][c] == PATH]

    def random_empty(self, exclude: list = None) -> tuple:
        """Case PATH aléatoire, en excluant les positions données."""
        ex    = exclude or []
        cells = [c for c in self.get_empty_cells() if c not in ex]
        return random.choice(cells) if cells else (1, 1)

    # ── BFS Pathfinding ───────────────────────────────────
    def find_path(self, start: tuple, end: tuple) -> list:
        """
        BFS : chemin le plus court entre start et end.
        Retourne la liste de cases à traverser (start exclu).
        """
        if start == end:
            return []
        queue   = deque([start])
        visited = {start: None}          # cellule → parent
        while queue:
            cur = queue.popleft()
            if cur == end:               # chemin trouvé !
                path = []
                while cur:
                    path.append(cur)
                    cur = visited[cur]
                path.reverse()
                return path[1:]          # exclure start
            r, c = cur
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                nb = (r+dr, c+dc)
                if nb not in visited and self.is_walkable(*nb):
                    visited[nb] = cur
                    queue.append(nb)
        return []                        # aucun chemin
