# =============================================================
#  player.py  —  King Kong (le personnage du joueur)
# =============================================================
#
#  ┌─────────────────────────────────────────────────────────┐
#  │  MOUVEMENT PAR GRILLE                                   │
#  │                                                         │
#  │  Le joueur se déplace CASE PAR CASE (pas pixel/pixel).  │
#  │  Quand une touche est pressée :                         │
#  │    1. Calcul de la case cible (row+dr, col+dc)          │
#  │    2. maze.is_walkable() → True = on peut aller         │
#  │    3. progress 0→1 = animation fluide entre les cases   │
#  │    4. À progress=1 : on "snap" sur la case cible        │
#  └─────────────────────────────────────────────────────────┘
#
#  ┌─────────────────────────────────────────────────────────┐
#  │  TÉLÉPORTATION FORCÉE  (mécanique clé demandée)         │
#  │                                                         │
#  │  Si TOUTES les directions voisines sont des murs :      │
#  │    → le singe est "piégé" sans route                    │
#  │    → il disparaît (téléportation)                       │
#  │    → réapparaît sur une case vide aléatoire             │
#  │    → perd TELEPORT_COST vie(s)                          │
#  │    → invincibilité activée (pour ne pas perdre 2 fois)  │
#  │                                                         │
#  │  Animation : flash bleu pendant 40 frames               │
#  └─────────────────────────────────────────────────────────┘
#


import pygame
from src.constants import (
    TILE, HUD_H, PLAYER_LIVES, INVINCIBLE_TIME, TELEPORT_COST,
    SHIELD_DUR, SPEED_DUR, BANANA,
    BROWN, WHITE, BLACK, YELLOW, BLUE, RED
)


class Player:
    """King Kong — personnage contrôlé par le joueur."""

    def __init__(self, row: int = 1, col: int = 1):
        # ── Position dans la grille ────────────────────────
        self.row         = row
        self.col         = col
        self.target_row  = row
        self.target_col  = col

        # ── Position en pixels (pour le dessin fluide) ─────
        self.px = col * TILE
        self.py = row * TILE + HUD_H

        # ── État général ───────────────────────────────────
        self.lives        = PLAYER_LIVES
        self.score        = 0
        self.alive        = True
        self.won          = False           # a atteint la banane

        # ── Mouvement fluide (interpolation 0 → 1) ─────────
        self.progress     = 0.0
        self.base_speed   = 5              # pixels/frame

        # ── Invincibilité ──────────────────────────────────
        self.invincible   = False
        self.inv_timer    = 0
        self.blink        = 0

        # ── Téléportation flash ────────────────────────────
        self.teleporting  = False
        self.tele_timer   = 0

        # ── Power-ups ──────────────────────────────────────
        self.shield_on    = False
        self.shield_timer = 0
        self.speed_on     = False
        self.speed_timer  = 0

        # ── Animation du personnage ─────────────────────────
        self.anim         = 0              # frame 0-3
        self.anim_t       = 0

    # ── Lecture du clavier ────────────────────────────────
    def handle_input(self, maze):
        """
        Lit les touches fléchées / ZQSD.
        Ne traite l'input que si le mouvement précédent est fini.
        Si toutes directions bloquées → téléportation forcée.
        """
        if self.progress > 0:
            return                         # encore en déplacement

        keys = pygame.key.get_pressed()
        dr = dc = 0
        if   keys[pygame.K_UP]    or keys[pygame.K_w]: dr = -1
        elif keys[pygame.K_DOWN]  or keys[pygame.K_s]: dr =  1
        elif keys[pygame.K_LEFT]  or keys[pygame.K_a]: dc = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]: dc =  1
        else:
            return

        nr, nc = self.row + dr, self.col + dc
        if maze.is_walkable(nr, nc):
            # Mouvement normal
            self.target_row = nr
            self.target_col = nc
            self.progress   = 0.01
        else:
            # Vérifie si TOUTES les directions sont bloquées
            all_blocked = all(
                not maze.is_walkable(self.row + r, self.col + c)
                for r, c in [(-1,0),(1,0),(0,-1),(0,1)]
            )
            if all_blocked:
                self._teleport(maze)       # route disparue → téléportation !

    # ── Mise à jour ────────────────────────────────────────
    def update(self, maze):
        """Anime le déplacement et met à jour tous les timers."""

        # Mouvement fluide
        if self.progress > 0:
            speed = self.base_speed * (1.6 if self.speed_on else 1.0)
            self.progress += speed / TILE
            if self.progress >= 1.0:
                # Arrivée sur la case cible
                self.progress = 0
                self.row, self.col = self.target_row, self.target_col
                self.px = self.col * TILE
                self.py = self.row * TILE + HUD_H
                self._check_cell(maze)
            else:
                # Interpolation linéaire entre case courante et cible
                self.px = int(self.col*TILE + (self.target_col-self.col)*TILE*self.progress)
                self.py = int(self.row*TILE + HUD_H + (self.target_row-self.row)*TILE*self.progress)

        # Invincibilité
        if self.invincible:
            self.inv_timer -= 1
            self.blink     += 1
            if self.inv_timer <= 0:
                self.invincible = False

        # Flash téléportation
        if self.teleporting:
            self.tele_timer -= 1
            if self.tele_timer <= 0:
                self.teleporting = False

        # Power-ups
        if self.shield_on:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.shield_on = False
        if self.speed_on:
            self.speed_timer  -= 1
            if self.speed_timer  <= 0:
                self.speed_on  = False

        # Animation (cycle de 4 frames)
        self.anim_t += 1
        if self.anim_t >= 10:
            self.anim_t = 0
            self.anim   = (self.anim + 1) % 4

    def _check_cell(self, maze):
        """Vérifie si on vient d'arriver sur la banane."""
        if maze.get_cell(self.row, self.col) == BANANA:
            self.won = True

    # ── Téléportation forcée ──────────────────────────────
    def _teleport(self, maze):
        """
        Téléporte le singe sur une case vide aléatoire.
        Coûte TELEPORT_COST vie + déclenche l'invincibilité.
        """
        pos          = maze.random_empty(exclude=[(self.row, self.col)])
        self.row     = self.target_row = pos[0]
        self.col     = self.target_col = pos[1]
        self.px      = self.col * TILE
        self.py      = self.row * TILE + HUD_H
        self.progress = 0
        self.take_damage(TELEPORT_COST)
        self.teleporting = True
        self.tele_timer  = 40

    # ── Dégâts ─────────────────────────────────────────────
    def take_damage(self, amount: int = 1):
        """
        Retire `amount` vies.
        Ignoré si invincible.
        Si bouclier actif → bouclier brisé, dégâts annulés.
        """
        if self.invincible:
            return
        if self.shield_on:
            self.shield_on    = False
            self.shield_timer = 0
            return                         # bouclier absorbe le coup
        self.lives -= amount
        if self.lives <= 0:
            self.lives = 0
            self.alive = False
        else:
            self.invincible = True
            self.inv_timer  = INVINCIBLE_TIME
            self.blink      = 0

    # ── Collecte power-up ──────────────────────────────────
    def collect_powerup(self, ptype: str):
        if ptype == "shield":
            self.shield_on    = True
            self.shield_timer = SHIELD_DUR
        elif ptype == "speed":
            self.speed_on     = True
            self.speed_timer  = SPEED_DUR
        elif ptype == "life":
            self.lives = min(self.lives + 1, PLAYER_LIVES + 2)

    # ── Dessin ─────────────────────────────────────────────
    def draw(self, screen: pygame.Surface):
        """Dessine King Kong avec animations."""

        # Clignotement quand invincible
        if self.invincible and (self.blink // 5) % 2 == 0:
            return

        cx = self.px + TILE // 2
        cy = self.py + TILE // 2
        r  = TILE // 2 - 3

        # Flash de téléportation (halo bleu)
        if self.teleporting:
            glow = pygame.Surface((TILE*3, TILE*3), pygame.SRCALPHA)
            alpha = int(200 * (self.tele_timer / 40))
            pygame.draw.circle(glow, (80, 180, 255, alpha),
                               (TILE*3//2, TILE*3//2), TILE)
            screen.blit(glow, (self.px - TILE, self.py - TILE))

        # Anneau bouclier
        if self.shield_on:
            pygame.draw.circle(screen, BLUE, (cx, cy), r+7, 3)

        # Corps du singe (marron)
        pygame.draw.circle(screen, BROWN, (cx, cy), r)
        # Ventre (ovale plus clair)
        pygame.draw.ellipse(screen, (200,160,100), (cx-r//2, cy-r//3, r, r*2//3))
        # Oreilles
        pygame.draw.circle(screen, BROWN, (cx-r, cy-r//3), r//3)
        pygame.draw.circle(screen, BROWN, (cx+r, cy-r//3), r//3)
        # Yeux blancs + pupilles
        ey = cy - r//3
        pygame.draw.circle(screen, WHITE, (cx-r//3, ey), r//5)
        pygame.draw.circle(screen, WHITE, (cx+r//3, ey), r//5)
        pygame.draw.circle(screen, BLACK, (cx-r//3, ey), r//8)
        pygame.draw.circle(screen, BLACK, (cx+r//3, ey), r//8)
        # Bouche (ouverte / fermée selon anim)
        bx, by = cx - r//4, cy + r//4
        if self.anim in (1, 3):
            pygame.draw.arc(screen, BLACK, (bx, by,   r//2, r//4), 3.14, 0, 2)
        else:
            pygame.draw.arc(screen, BLACK, (bx, by-3, r//2, r//4), 3.14, 0, 2)

        # Couronne dorée si boost de vitesse actif
        if self.speed_on:
            pts = [(cx-r//2, cy-r), (cx-r//4, cy-r-9), (cx, cy-r-13),
                   (cx+r//4, cy-r-9), (cx+r//2, cy-r)]
            pygame.draw.polygon(screen, YELLOW, pts)

    # ── Propriétés utiles ──────────────────────────────────
    @property
    def rect(self) -> pygame.Rect:
        """Rectangle de collision (légèrement réduit)."""
        m = 5
        return pygame.Rect(self.px+m, self.py+m, TILE-m*2, TILE-m*2)

    @property
    def pos(self) -> tuple:
        """Position dans la grille (row, col)."""
        return (self.row, self.col)
