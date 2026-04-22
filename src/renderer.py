

import pygame
from src.constants import (
    SCREEN_W, SCREEN_H, TILE, HUD_H, ROWS, COLS,
    WALL, PATH, BANANA,
    BLACK, WHITE, RED, LIME, BROWN, YELLOW,
    ORANGE, BLUE, PURPLE, GRAY, GOLD, HUD_BG
)
import src.assets as A


class Renderer:
    """Gère tout l'affichage du jeu."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.f = {
            "huge":   pygame.font.Font(None, 80),
            "title":  pygame.font.Font(None, 64),
            "large":  pygame.font.Font(None, 38),
            "medium": pygame.font.Font(None, 26),
            "small":  pygame.font.Font(None, 20),
        }

    # ── Grille ────────────────────────────────────────────
    def draw_maze(self, maze):
        """
        Parcourt la matrice et dessine chaque case.
        C'est ici que les valeurs 0/1/3 se transforment en images.
        """
        for r in range(ROWS):
            for c in range(COLS):
                x, y = c * TILE, r * TILE + HUD_H
                v    = maze.grid[r][c]
                if   v == WALL:   self.screen.blit(A.get("tree"),   (x, y))
                elif v == PATH:   self.screen.blit(A.get("path"),   (x, y))
                elif v == BANANA:
                    self.screen.blit(A.get("path"),   (x, y))
                    self.screen.blit(A.get("banana"), (x, y))

    # ── HUD ───────────────────────────────────────────────
    def draw_hud(self, player, level: int):
        """Affiche le bandeau d'informations en haut de l'écran."""
        pygame.draw.rect(self.screen, HUD_BG, (0, 0, SCREEN_W, HUD_H))
        pygame.draw.line(self.screen, (50,50,50), (0,HUD_H), (SCREEN_W,HUD_H), 2)

        # Titre
        self._txt("large", "KING KONG", YELLOW, (10, 10))

        # Vies (cœurs pleins + vides)
        for i in range(player.lives):
            self._heart(40 + i*26, 47, 9, RED)
        for i in range(player.lives, 5):
            self._heart(40 + i*26, 47, 9, GRAY)

        # Score (centré)
        t = self.f["medium"].render(f"Score: {player.score}", True, WHITE)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, 14))

        # Niveau
        self._txt("medium", f"Niveau {level}", LIME, (SCREEN_W-110, 14))

        # Barres power-ups actifs
        if player.shield_on:
            w = int(70 * player.shield_timer / 300)
            pygame.draw.rect(self.screen, BLUE,   (SCREEN_W-110, 42, w, 9))
            self._txt("small", "Bouclier", BLUE,  (SCREEN_W-110, 53))
        if player.speed_on:
            w = int(70 * player.speed_timer  / 180)
            pygame.draw.rect(self.screen, YELLOW, (SCREEN_W-110, 64, w, 8))

    def _txt(self, size, text, color, pos):
        t = self.f[size].render(text, True, color)
        self.screen.blit(t, pos)

    def _heart(self, cx, cy, r, col):
        """Dessine un petit cœur (vies)."""
        pygame.draw.circle(self.screen, col, (cx-r//3, cy-r//4), r//3)
        pygame.draw.circle(self.screen, col, (cx+r//3, cy-r//4), r//3)
        pygame.draw.polygon(self.screen, col,
                            [(cx-r*2//3, cy-r//4),
                             (cx+r*2//3, cy-r//4),
                             (cx, cy+r*2//3)])

    # ── MENU ──────────────────────────────────────────────
    def draw_menu(self, selected: int):
        self.screen.fill(BLACK)
        # Fond forêt (grille d'arbres)
        for r in range(ROWS):
            for c in range(COLS):
                self.screen.blit(A.get("tree"), (c*TILE, r*TILE + HUD_H))
        # Overlay sombre
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((0,0,0,160))
        self.screen.blit(ov, (0,0))
        # Titre avec ombre
        for color, off in [(BROWN,(3,3)), (YELLOW,(0,0))]:
            t = self.f["huge"].render("KING KONG", True, color)
            self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2 + off[0],
                                  90 + off[1]))
        t = self.f["large"].render("Labyrinthe de la Forêt", True, LIME)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, 175))
        # Options
        for i, label in enumerate(["Jouer", "Instructions", "Quitter"]):
            col = YELLOW if i == selected else WHITE
            pre = "► " if i == selected else "  "
            t   = self.f["large"].render(pre + label, True, col)
            self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, 290+i*60))
        # Aide navigation
        t = self.f["small"].render("↑ ↓ naviguer  ·  ENTRÉE sélectionner", True, GRAY)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, SCREEN_H-35))

    # ── INSTRUCTIONS ──────────────────────────────────────
    def draw_instructions(self):
        self.screen.fill((10, 22, 10))
        lines = [
            ("INSTRUCTIONS",                          YELLOW,  "large"),
            ("",                                      None,    None),
            ("OBJECTIF",                              LIME,    "medium"),
            ("Guide King Kong jusqu'a la banane",     WHITE,   "medium"),
            ("",                                      None,    None),
            ("CONTROLES",                             LIME,    "medium"),
            ("Fleches ou ZQSD : Se deplacer",         WHITE,   "medium"),
            ("P / ECHAP : Pause",                     WHITE,   "medium"),
            ("",                                      None,    None),
            ("ENNEMIS",                               LIME,    "medium"),
            ("Rouge  - Chasseur BFS (plus court chemin)", RED,    "medium"),
            ("Violet - Patrouilleur (allee-retour)", PURPLE,  "medium"),
            ("Bleu   - Fantome (se teleporte !)",     BLUE,    "medium"),
            ("",                                      None,    None),
            ("OBJETS",                                LIME,    "medium"),
            ("Bombe   : explose en croix",            ORANGE,  "medium"),
            ("Bouclier: absorbe 1 coup",              BLUE,    "medium"),
            ("Eclair  : vitesse x1.6 pendant 3s",     YELLOW,  "medium"),
            ("Coeur   : +1 vie",                      RED,     "medium"),
            ("",                                      None,    None),
            ("TELEPORTATION",                         LIME,    "medium"),
            ("Routes bloquees = teleportation (-1 vie)", WHITE,"medium"),
            ("",                                      None,    None),
            ("← RETOUR  (ECHAP ou ENTREE)",           GRAY,    "medium"),
        ]
        y = 28
        for text, col, size in lines:
            if not text:
                y += 7; continue
            t = self.f[size].render(text, True, col)
            self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, y))
            y += 25

    # ── PAUSE ─────────────────────────────────────────────
    def draw_pause(self):
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((0,0,0,155))
        self.screen.blit(ov, (0,0))
        t = self.f["huge"].render("PAUSE", True, WHITE)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, SCREEN_H//2 - 50))
        s = self.f["medium"].render("P ou ECHAP pour reprendre", True, GRAY)
        self.screen.blit(s, (SCREEN_W//2 - s.get_width()//2, SCREEN_H//2 + 30))

    # ── GAME OVER ─────────────────────────────────────────
    def draw_gameover(self, score: int):
        self.screen.fill((25, 0, 0))
        t = self.f["huge"].render("GAME OVER", True, RED)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, 190))
        s = self.f["large"].render(f"Score : {score}", True, WHITE)
        self.screen.blit(s, (SCREEN_W//2 - s.get_width()//2, 310))
        r = self.f["medium"].render("ENTREE : Rejouer   ECHAP : Menu", True, YELLOW)
        self.screen.blit(r, (SCREEN_W//2 - r.get_width()//2, 420))

    # ── NIVEAU RÉUSSI ─────────────────────────────────────
    def draw_level_clear(self, level: int, score: int):
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((0,0,0,175))
        self.screen.blit(ov, (0,0))
        t = self.f["huge"].render("NIVEAU REUSSI !", True, GOLD)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, 190))
        s = self.f["large"].render(f"Score : {score}", True, WHITE)
        self.screen.blit(s, (SCREEN_W//2 - s.get_width()//2, 320))
        n = self.f["medium"].render("ENTREE : Niveau suivant", True, LIME)
        self.screen.blit(n, (SCREEN_W//2 - n.get_width()//2, 415))

    # ── VICTOIRE ──────────────────────────────────────────
    def draw_victory(self, score: int):
        self.screen.fill((0, 25, 0))
        t = self.f["huge"].render("VICTOIRE !", True, GOLD)
        self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, 160))
        s = self.f["large"].render("King Kong a tout mange !", True, YELLOW)
        self.screen.blit(s, (SCREEN_W//2 - s.get_width()//2, 280))
        sc = self.f["large"].render(f"Score final : {score}", True, WHITE)
        self.screen.blit(sc, (SCREEN_W//2 - sc.get_width()//2, 350))
        m = self.f["medium"].render("ENTREE : Menu principal", True, LIME)
        self.screen.blit(m, (SCREEN_W//2 - m.get_width()//2, 440))
