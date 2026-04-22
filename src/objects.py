

import math
import pygame
from src.constants import (
    TILE, HUD_H, BLAST_RADIUS, FUSE_TIME, EXPLODE_TIME,
    BLACK, WHITE, RED, ORANGE, YELLOW, BLUE
)
import src.assets as A


# =============================================================
#  Bombe
# =============================================================
class Bomb:
    IDLE      = "idle"
    TRIGGERED = "triggered"
    EXPLODING = "exploding"
    DONE      = "done"

    def __init__(self, row: int, col: int):
        self.row, self.col = row, col
        self.state         = self.IDLE
        self.timer         = 0
        self.blast         = []          # cases touchées
        self.anim          = 0
        self.anim_t        = 0

    def trigger(self):
        """Déclenche la bombe si elle est inactive."""
        if self.state == self.IDLE:
            self.state = self.TRIGGERED
            self.timer = FUSE_TIME

    def update(self):
        """Avance la machine à états de la bombe."""
        # Animation cycle
        self.anim_t += 1
        if self.anim_t >= 8:
            self.anim_t = 0
            self.anim   = (self.anim + 1) % 4

        if self.state == self.TRIGGERED:
            self.timer -= 1
            if self.timer <= 0:
                self.state = self.EXPLODING
                self.timer = EXPLODE_TIME
                self._compute_blast()

        elif self.state == self.EXPLODING:
            self.timer -= 1
            if self.timer <= 0:
                self.state = self.DONE

    def _compute_blast(self):
        """Calcule les cases en croix touchées par l'explosion."""
        r, c = self.row, self.col
        self.blast = [(r, c)]
        for d in range(1, BLAST_RADIUS + 1):
            self.blast += [(r-d,c),(r+d,c),(r,c-d),(r,c+d)]

    def in_blast(self, row: int, col: int) -> bool:
        """True si la case (row,col) est dans la zone d'explosion."""
        return self.state == self.EXPLODING and (row, col) in self.blast

    def draw(self, screen: pygame.Surface):
        """Dessine la bombe selon son état courant."""
        if self.state == self.DONE:
            return

        cx = self.col * TILE + TILE//2
        cy = self.row * TILE + HUD_H + TILE//2
        r  = TILE//2 - 6

        if self.state == self.EXPLODING:
            self._draw_explosion(screen)

        elif self.state == self.TRIGGERED:
            # Corps rouge clignotant
            col = RED if (self.timer // 4) % 2 == 0 else BLACK
            pygame.draw.circle(screen, col, (cx, cy), r)
            # Compte à rebours
            fnt = pygame.font.Font(None, 20)
            txt = fnt.render(str(max(1, self.timer//15+1)), True, WHITE)
            screen.blit(txt, (cx-txt.get_width()//2, cy-txt.get_height()//2))

        else:
            # IDLE : image normale
            screen.blit(A.get("bomb"),
                        (self.col*TILE, self.row*TILE + HUD_H))

    def _draw_explosion(self, screen: pygame.Surface):
        """
        Animation d'explosion : cercles jaune→orange→rouge
        avec transparence croissante (SRCALPHA).
        progress 0→1 : taille et couleur évoluent.
        """
        prog = 1 - self.timer / EXPLODE_TIME
        for r, c in self.blast:
            surf = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
            # Rayon : grandit puis rétrécit
            rad = int(TILE//2 * (1 - abs(prog*2-1)))
            rad = max(3, rad)
            # Couleur selon progression
            col = YELLOW if prog < 0.3 else ORANGE if prog < 0.6 else RED
            a   = int(255 * (1 - prog*0.7))
            pygame.draw.circle(surf, (*col, a), (TILE//2, TILE//2), rad)
            screen.blit(surf, (c*TILE, r*TILE + HUD_H))


# =============================================================
#  Power-up
# =============================================================
class PowerUp:
    TYPES = ["shield", "speed", "life"]

    def __init__(self, row: int, col: int, ptype: str = None):
        import random
        self.row, self.col = row, col
        self.ptype = ptype or random.choice(self.TYPES)
        self.alive = True
        self.t     = 0                   # timer pour sinus

    def update(self):
        """Incrémente le timer d'animation."""
        self.t += 1

    def collect(self):
        """Marque le power-up comme ramassé → supprimé par game manager."""
        self.alive = False

    def draw(self, screen: pygame.Surface):
        if not self.alive:
            return
        # Flottement vertical = sinus
        offset = int(3 * math.sin(self.t * 0.1))
        screen.blit(A.get(self.ptype),
                    (self.col*TILE, self.row*TILE + HUD_H + offset))

    @property
    def pos(self) -> tuple:
        return (self.row, self.col)
