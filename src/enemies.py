

import pygame
import random
from src.constants import (
    TILE, HUD_H, BASE_MOVE_DELAY, DETECT_RANGE,
    WHITE, BLACK, RED, PURPLE, BLUE, YELLOW, ROWS, COLS
)


# =============================================================
#  Classe mère : Enemy
# =============================================================
class Enemy:
    """
    Base commune à tous les ennemis.
    Gère le mouvement fluide case à case (identique au joueur).
    La logique de déplacement est dans _decide() (à redéfinir).
    """

    def __init__(self, row: int, col: int, level: int = 1):
        self.row, self.col       = row, col
        self.target_row          = row
        self.target_col          = col
        self.px  = col * TILE
        self.py  = row * TILE + HUD_H
        self.progress            = 0.0

        self.speed      = 2.5 + (level - 1) * 0.5
        self.delay      = 0
        self.MAX_DELAY  = max(4, BASE_MOVE_DELAY - level * 2)

        self.alive      = True
        self.anim       = 0
        self.anim_t     = 0

    def update(self, maze, player_pos: tuple):
        """Met à jour l'animation et déclenche _decide()."""
        if not self.alive:
            return
        # Cycle d'animation
        self.anim_t += 1
        if self.anim_t >= 8:
            self.anim_t = 0
            self.anim   = (self.anim + 1) % 4
        # Mouvement fluide
        if self.progress > 0:
            self.progress += self.speed / TILE
            if self.progress >= 1.0:
                self.progress = 0
                self.row, self.col = self.target_row, self.target_col
                self.px = self.col * TILE
                self.py = self.row * TILE + HUD_H
            else:
                self.px = int(self.col*TILE + (self.target_col-self.col)*TILE*self.progress)
                self.py = int(self.row*TILE + HUD_H + (self.target_row-self.row)*TILE*self.progress)
        else:
            self.delay -= 1
            if self.delay <= 0:
                self.delay = self.MAX_DELAY
                self._decide(maze, player_pos)

    def _move(self, maze, dr: int, dc: int) -> bool:
        """Tente de bouger dans la direction (dr,dc). Retourne True si succès."""
        nr, nc = self.row + dr, self.col + dc
        if maze.is_walkable(nr, nc):
            self.target_row, self.target_col = nr, nc
            self.progress = 0.01
            return True
        return False

    def _decide(self, maze, player_pos: tuple):
        """Redéfinie dans chaque sous-classe (polymorphisme)."""
        pass

    def draw(self, screen: pygame.Surface):
        """Redéfinie dans chaque sous-classe."""
        pass

    def _draw_eyes(self, screen, cx, cy, r):
        """Yeux communs à tous les ennemis."""
        ey = cy - r // 3
        pygame.draw.circle(screen, WHITE, (cx-r//3, ey), r//5)
        pygame.draw.circle(screen, WHITE, (cx+r//3, ey), r//5)
        pygame.draw.circle(screen, BLACK, (cx-r//3, ey), r//8)
        pygame.draw.circle(screen, BLACK, (cx+r//3, ey), r//8)

    @property
    def rect(self) -> pygame.Rect:
        m = 6
        return pygame.Rect(self.px+m, self.py+m, TILE-m*2, TILE-m*2)

    @property
    def pos(self) -> tuple:
        return (self.row, self.col)


# =============================================================
#  🔴 Hunter — Chasseur (BFS)
# =============================================================
class Hunter(Enemy):
    """
    Calcule le chemin BFS vers le joueur.
    Recalcul toutes les 30 frames (économie CPU).
    """

    def __init__(self, row, col, level=1):
        super().__init__(row, col, level)
        self.path      = []
        self.path_tick = 0

    def update(self, maze, player_pos):
        # Recalcul BFS périodique
        self.path_tick += 1
        if self.path_tick >= 30:
            self.path_tick = 0
            self.path = maze.find_path(self.pos, player_pos)
        super().update(maze, player_pos)

    def _decide(self, maze, player_pos):
        if self.path:
            nxt = self.path.pop(0)
            dr  = nxt[0] - self.row
            dc  = nxt[1] - self.col
            if not self._move(maze, dr, dc):
                self.path = []           # chemin invalidé → recalcul prochain tick
        else:
            # Mouvement aléatoire en attendant le prochain chemin BFS
            dirs = [(-1,0),(1,0),(0,-1),(0,1)]
            random.shuffle(dirs)
            for d in dirs:
                if self._move(maze, *d):
                    break

    def draw(self, screen):
        cx, cy = self.px + TILE//2, self.py + TILE//2
        r      = TILE//2 - 4
        pygame.draw.circle(screen, RED, (cx, cy), r)
        # Cornes
        pygame.draw.polygon(screen, (160,0,0),
                            [(cx-r//2,cy-r),(cx-r//2-5,cy-r-11),(cx-r//4,cy-r)])
        pygame.draw.polygon(screen, (160,0,0),
                            [(cx+r//2,cy-r),(cx+r//2+5,cy-r-11),(cx+r//4,cy-r)])
        self._draw_eyes(screen, cx, cy, r)
        # Bouche agressive (arc vers le haut)
        pygame.draw.arc(screen, BLACK,
                        (cx-r//3, cy+r//5, r*2//3, r//3), 0, 3.14, 2)


# =============================================================
#  🟣 Patrol — Patrouilleur
# =============================================================
class Patrol(Enemy):
    """
    Va-et-vient dans une direction.
    Change de direction si obstacle ou joueur proche.
    """

    def __init__(self, row, col, level=1):
        super().__init__(row, col, level)
        self.dir = random.choice([(-1,0),(1,0),(0,-1),(0,1)])

    def _decide(self, maze, player_pos):
        dr, dc = self.dir
        # Si joueur à portée → s'oriente vers lui
        if abs(self.row-player_pos[0])+abs(self.col-player_pos[1]) <= DETECT_RANGE:
            if abs(player_pos[0]-self.row) > abs(player_pos[1]-self.col):
                dr, dc = (1 if player_pos[0]>self.row else -1), 0
            else:
                dr, dc = 0, (1 if player_pos[1]>self.col else -1)

        if not self._move(maze, dr, dc):
            # Demi-tour
            opts = [d for d in [(-1,0),(1,0),(0,-1),(0,1)] if d != self.dir]
            random.shuffle(opts)
            for d in opts:
                if self._move(maze, *d):
                    self.dir = d
                    break
        else:
            self.dir = (dr, dc)

    def draw(self, screen):
        cx, cy = self.px + TILE//2, self.py + TILE//2
        r      = TILE//2 - 4
        pygame.draw.circle(screen, PURPLE, (cx, cy), r)
        # Antennes
        pygame.draw.line(screen, (90,0,150), (cx-r//3,cy-r),(cx-r//2,cy-r-10), 2)
        pygame.draw.line(screen, (90,0,150), (cx+r//3,cy-r),(cx+r//2,cy-r-10), 2)
        pygame.draw.circle(screen, YELLOW, (cx-r//2, cy-r-10), 3)
        pygame.draw.circle(screen, YELLOW, (cx+r//2, cy-r-10), 3)
        self._draw_eyes(screen, cx, cy, r)


# =============================================================
#  🔵 Ghost — Fantôme  ★ CONCEPT BONUS ★
# =============================================================
class Ghost(Enemy):
    """
    ★ CONCEPT BONUS : Téléportation fantôme ★

    Machine à états interne :
        NORMAL (5 s) → déplacement classique
        GHOST  (3 s) → téléportation instantanée
                       directement à côté du joueur,
                       sans tenir compte des murs !

    Rend les niveaux avancés extrêmement imprévisibles.
    Rendu avec canal alpha (SRCALPHA) = semi-transparent.
    """

    NORMAL_DUR = 300    # 5 secondes à 60 FPS
    GHOST_DUR  = 180    # 3 secondes

    def __init__(self, row, col, level=1):
        super().__init__(row, col, level)
        self.ghost_mode  = False
        self.phase_timer = 0

    def update(self, maze, player_pos):
        # Alternance des phases
        self.phase_timer += 1
        if not self.ghost_mode and self.phase_timer >= self.NORMAL_DUR:
            self.ghost_mode  = True
            self.phase_timer = 0
        elif self.ghost_mode and self.phase_timer >= self.GHOST_DUR:
            self.ghost_mode  = False
            self.phase_timer = 0
            self._snap_to_path(maze)      # revient sur une case valide
        super().update(maze, player_pos)

    def _snap_to_path(self, maze):
        """Cherche la case PATH la plus proche pour se repositionner."""
        for dr in range(-3, 4):
            for dc in range(-3, 4):
                nr, nc = self.row+dr, self.col+dc
                if maze.is_walkable(nr, nc):
                    self.row, self.col = nr, nc
                    self.px, self.py   = nc*TILE, nr*TILE+HUD_H
                    return

    def _decide(self, maze, player_pos):
        if self.ghost_mode:
            # ★ TÉLÉPORTATION : placement direct à côté du joueur
            pr, pc = player_pos
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1),(0,0)]:
                nr, nc = pr+dr, pc+dc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    self.row = self.target_row = nr
                    self.col = self.target_col = nc
                    self.px  = nc * TILE
                    self.py  = nr * TILE + HUD_H
                    self.progress = 0
                    break
        else:
            # Déplacement normal vers le joueur
            pr, pc = player_pos
            if abs(pr-self.row) >= abs(pc-self.col):
                dr, dc = (1 if pr>self.row else -1), 0
            else:
                dr, dc = 0, (1 if pc>self.col else -1)
            if not self._move(maze, dr, dc):
                dirs = [(-1,0),(1,0),(0,-1),(0,1)]
                random.shuffle(dirs)
                for d in dirs:
                    if self._move(maze, *d):
                        break

    def draw(self, screen):
        cx, cy = self.px + TILE//2, self.py + TILE//2
        r      = TILE//2 - 4
        alpha  = 130 if self.ghost_mode else 225

        # Corps dessiné sur surface transparente
        surf = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        c    = (*BLUE, alpha)
        pygame.draw.circle(surf, c, (TILE//2, TILE//2-2), r)
        # Bas dentelé (style fantôme)
        for i in range(4):
            x = TILE//2 - r + i*(r*2//3)
            y = TILE//2 + r - (6 if i % 2 == 0 else 0)
            pygame.draw.circle(surf, c, (x, y), 4)
        screen.blit(surf, (self.px, self.py))

        # Yeux
        self._draw_eyes(screen, cx, cy-2, r)

        # Point indicateur (clignote quand fantôme actif)
        if self.ghost_mode and (self.phase_timer // 8) % 2 == 0:
            pygame.draw.circle(screen, (180, 230, 255), (cx, self.py-4), 4)
