

import sys
import random
import pygame
from src.constants import (
    SCREEN_W, SCREEN_H, FPS, MAX_LEVELS,
    BOMB_COUNT, PU_CHANCE,
    SCORE_BANANA, SCORE_LEVEL, SCORE_POWERUP,
    BLACK
)
from src.maze     import Maze
from src.player   import Player
from src.enemies  import Hunter, Patrol, Ghost
from src.objects  import Bomb, PowerUp
from src.renderer import Renderer


class Game:
    # États possibles
    MENU         = "menu"
    INSTRUCTIONS = "instructions"
    PLAYING      = "playing"
    PAUSE        = "pause"
    LEVEL_CLEAR  = "level_clear"
    GAMEOVER     = "gameover"
    VICTORY      = "victory"

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock):
        self.screen   = screen
        self.clock    = clock
        self.renderer = Renderer(screen)

        self.state    = self.MENU
        self.menu_sel = 0
        self.level    = 1
        self.score    = 0

        # Objets de jeu (initialisés dans _load_level)
        self.maze     = None
        self.player   = None
        self.enemies  = []
        self.bombs    = []
        self.powerups = []

    # ──────────────────────────────────────────────────────
    #  BOUCLE PRINCIPALE
    # ──────────────────────────────────────────────────────
    def run(self):
        """Boucle infinie : events → update → draw → tick."""
        while True:
            self._events()
            self._update()
            self._draw()
            pygame.display.flip()
            self.clock.tick(FPS)

    # ──────────────────────────────────────────────────────
    #  ÉVÉNEMENTS
    # ──────────────────────────────────────────────────────
    def _events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if ev.type != pygame.KEYDOWN:
                continue
            k = ev.key

            if self.state == self.MENU:
                if   k == pygame.K_UP:     self.menu_sel = (self.menu_sel-1)%3
                elif k == pygame.K_DOWN:   self.menu_sel = (self.menu_sel+1)%3
                elif k == pygame.K_RETURN:
                    [self._start, self._show_instructions, self._quit][self.menu_sel]()

            elif self.state == self.INSTRUCTIONS:
                if k in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN):
                    self.state = self.MENU

            elif self.state == self.PLAYING:
                if k in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = self.PAUSE

            elif self.state == self.PAUSE:
                if k in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = self.PLAYING

            elif self.state == self.GAMEOVER:
                if   k == pygame.K_RETURN: self._start()
                elif k == pygame.K_ESCAPE: self.state = self.MENU

            elif self.state in (self.LEVEL_CLEAR, self.VICTORY):
                if k == pygame.K_RETURN:
                    self._next_level()

    def _show_instructions(self): self.state = self.INSTRUCTIONS
    def _quit(self): pygame.quit(); sys.exit()

    # ──────────────────────────────────────────────────────
    #  INITIALISATION
    # ──────────────────────────────────────────────────────
    def _start(self):
        """Nouvelle partie depuis le niveau 1."""
        self.level = 1
        self.score = 0
        self._load_level()

    def _next_level(self):
        """Passe au niveau suivant ou affiche la victoire."""
        if self.state == self.VICTORY:
            self.state = self.MENU
            return
        self.level += 1
        if self.level > MAX_LEVELS:
            self.state = self.VICTORY
        else:
            self._load_level()

    def _load_level(self):
        """Crée le labyrinthe, le joueur, les ennemis, bombes et power-ups."""
        self.maze     = Maze(self.level)
        self.player   = Player(1, 1)
        self.enemies  = []
        self.bombs    = []
        self.powerups = []
        self._spawn_enemies()
        self._spawn_bombs()
        self._spawn_powerups()
        self.state = self.PLAYING

    # ── Spawn ennemis ─────────────────────────────────────
    def _spawn_enemies(self):
        """Place les ennemis loin du joueur (distance > 6)."""
        occ = [(1,1)]

        def far_cell():
            """Cherche une case vide éloignée du joueur."""
            for _ in range(20):
                p = self.maze.random_empty(exclude=occ)
                if abs(p[0]-1) + abs(p[1]-1) > 6:
                    return p
            return self.maze.random_empty(exclude=occ)

        n_hunters = min(self.level, 3)
        n_patrols = min(self.level, 2)
        n_ghosts  = 1 if self.level >= 2 else 0

        for _ in range(n_hunters):
            p = far_cell(); occ.append(p)
            self.enemies.append(Hunter(p[0], p[1], self.level))

        for _ in range(n_patrols):
            p = far_cell(); occ.append(p)
            self.enemies.append(Patrol(p[0], p[1], self.level))

        for _ in range(n_ghosts):
            p = far_cell(); occ.append(p)
            self.enemies.append(Ghost(p[0], p[1], self.level))

    # ── Spawn bombes ──────────────────────────────────────
    def _spawn_bombs(self):
        """Place les bombes sur des cases vides (loin de (1,1) et banane)."""
        occ = [(1,1), self.maze.banana_pos]
        for _ in range(BOMB_COUNT + self.level):
            p = self.maze.random_empty(exclude=occ)
            occ.append(p)
            self.bombs.append(Bomb(p[0], p[1]))

    # ── Spawn power-ups ───────────────────────────────────
    def _spawn_powerups(self):
        """
        Parcourt les cases vides.
        Chaque case a PU_CHANCE (12%) de contenir un power-up.
        """
        occ = [(1,1), self.maze.banana_pos]
        occ += [(b.row, b.col) for b in self.bombs]
        for cell in self.maze.get_empty_cells():
            if cell not in occ and random.random() < PU_CHANCE:
                self.powerups.append(PowerUp(cell[0], cell[1]))
                occ.append(cell)

    # ──────────────────────────────────────────────────────
    #  MISE À JOUR (logique)
    # ──────────────────────────────────────────────────────
    def _update(self):
        """Appelée uniquement en état PLAYING."""
        if self.state != self.PLAYING:
            return

        p = self.player

        # Déplacements
        p.handle_input(self.maze)
        p.update(self.maze)
        for e  in self.enemies:   e.update(self.maze, p.pos)
        for b  in self.bombs:     b.update()
        for pu in self.powerups:  pu.update()

        # ── Collisions ────────────────────────────────────
        if p.alive:
            # Joueur ↔ Ennemis
            for e in self.enemies:
                if e.alive and p.rect.colliderect(e.rect):
                    p.take_damage(1)

            # Joueur ↔ Bombes
            for b in self.bombs:
                if (p.row, p.col) == (b.row, b.col):
                    b.trigger()                         # marche dessus
                if b.in_blast(p.row, p.col):
                    p.take_damage(1)                    # dans l'explosion

            # Joueur ↔ Power-ups
            for pu in self.powerups:
                if pu.alive and (p.row, p.col) == pu.pos:
                    p.collect_powerup(pu.ptype)
                    pu.collect()
                    self.score += SCORE_POWERUP

        # ── Nettoyage ─────────────────────────────────────
        self.bombs    = [b  for b  in self.bombs    if b.state != Bomb.DONE]
        self.powerups = [pu for pu in self.powerups if pu.alive]

        # ── Conditions de fin ─────────────────────────────
        if not p.alive:
            self.state = self.GAMEOVER

        elif p.won:
            self.score      += SCORE_BANANA + SCORE_LEVEL
            self.player.score = self.score
            self.state        = self.LEVEL_CLEAR

    # ──────────────────────────────────────────────────────
    #  DESSIN
    # ──────────────────────────────────────────────────────
    def _draw(self):
        self.screen.fill(BLACK)

        if self.state == self.MENU:
            self.renderer.draw_menu(self.menu_sel)
            return

        if self.state == self.INSTRUCTIONS:
            self.renderer.draw_instructions()
            return

        # Dans tous les autres états : on affiche le jeu en fond
        if self.maze:
            self.renderer.draw_maze(self.maze)
        for b  in self.bombs:    b.draw(self.screen)
        for pu in self.powerups: pu.draw(self.screen)
        for e  in self.enemies:  e.draw(self.screen)
        if self.player:
            self.player.draw(self.screen)
            self.renderer.draw_hud(self.player, self.level)

        # Overlay selon l'état
        if   self.state == self.PAUSE:       self.renderer.draw_pause()
        elif self.state == self.GAMEOVER:    self.renderer.draw_gameover(self.score)
        elif self.state == self.LEVEL_CLEAR: self.renderer.draw_level_clear(self.level, self.score)
        elif self.state == self.VICTORY:     self.renderer.draw_victory(self.score)
