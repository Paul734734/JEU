# =============================================================
#  constants.py  —  Toutes les constantes du jeu King Kong
# =============================================================
#
#  PRINCIPE :
#    Centraliser TOUTES les valeurs fixes ici.
#    Modifier une seule valeur l'applique partout dans le projet.
#    On appelle cela le principe DRY (Don't Repeat Yourself).
#
#  UTILISATION :
#    from src.constants import TILE, ROWS, ...
#
# =============================================================

# ── Fenêtre ──────────────────────────────────────────────────
SCREEN_W  = 800          # largeur en pixels
SCREEN_H  = 640          # hauteur en pixels
TITLE     = "King Kong — Labyrinthe"
FPS       = 60           # images par seconde

# ── Grille ───────────────────────────────────────────────────
TILE      = 40           # taille d'une case en pixels
HUD_H     = 80           # hauteur du bandeau d'infos (en haut)
COLS      = SCREEN_W // TILE                   # 20 colonnes
ROWS      = (SCREEN_H - HUD_H) // TILE         # 14 lignes

# ── Valeurs de la matrice ─────────────────────────────────────
#   La grille est une liste de listes d'entiers :
#     0  =  WALL   → arbre / mur     (le singe NE passe PAS)
#     1  =  PATH   → chemin vide     (le singe PEUT passer)
#     3  =  BANANA → banane / but    (case spéciale PATH)
WALL   = 0
PATH   = 1
BANANA = 3

# ── Joueur ────────────────────────────────────────────────────
PLAYER_LIVES    = 3      # vies de départ
INVINCIBLE_TIME = 90     # frames d'invincibilité après un coup
TELEPORT_COST   = 1      # vies perdues lors d'une téléportation forcée

# ── Ennemis ───────────────────────────────────────────────────
BASE_MOVE_DELAY = 18     # frames entre deux déplacements ennemi
DETECT_RANGE    = 6      # distance (en cases) de détection du joueur

# ── Bombes ────────────────────────────────────────────────────
BOMB_COUNT    = 5        # bombes placées par niveau
BLAST_RADIUS  = 2        # cases touchées autour de la bombe
FUSE_TIME     = 50       # frames entre déclenchement et explosion
EXPLODE_TIME  = 40       # frames d'animation de l'explosion

# ── Power-ups ─────────────────────────────────────────────────
SHIELD_DUR  = 300        # frames pendant lesquelles le bouclier tient
SPEED_DUR   = 180        # frames pendant lesquelles la vitesse est boostée
PU_CHANCE   = 0.12       # probabilité (12 %) qu'une case vide ait un bonus

# ── Scores ────────────────────────────────────────────────────
SCORE_BANANA  = 200      # points pour atteindre la banane
SCORE_LEVEL   = 500      # bonus de fin de niveau
SCORE_POWERUP = 20       # points pour ramasser un power-up

# ── Niveaux ───────────────────────────────────────────────────
MAX_LEVELS = 5

# ── Palette de couleurs (R, G, B) ─────────────────────────────
BLACK   = (  0,   0,   0)
WHITE   = (255, 255, 255)
RED     = (220,  50,  50)
GREEN   = ( 34, 139,  34)
LIME    = (144, 238, 144)
BROWN   = (101,  67,  33)
YELLOW  = (255, 215,   0)
ORANGE  = (255, 140,   0)
BLUE    = ( 30, 144, 255)
PURPLE  = (148,   0, 211)
GRAY    = ( 80,  80,  80)
GOLD    = (255, 200,   0)
DARK    = ( 15,  15,  15)
HUD_BG  = ( 20,  20,  20)
