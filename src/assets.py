# =============================================================
#  assets.py  —  Génération des images du jeu
# =============================================================
#
#  PRINCIPE :
#    Toutes les images sont créées avec pygame.draw (dessin vectoriel).
#    Aucun fichier PNG externe n'est requis → le jeu fonctionne partout.
#
#  POUR LE PLAY STORE :
#    Remplacer chaque fonction _draw_xxx() par :
#        return pygame.image.load("assets/images/xxx.png").convert_alpha()
#
#  PATTERN UTILISÉ → Cache (Flyweight) :
#    Les images sont générées UNE seule fois puis stockées dans _cache.
#    Appels suivants : on retourne l'image existante (très rapide).
#
#        get("tree")  →  _cache["tree"]  (déjà généré)
#                     →  _generate("tree")  (première fois)
#
#  IMAGES DISPONIBLES :
#    "tree"    →  🌳 Arbre (case WALL  = 0)
#    "path"    →  🟫 Chemin sableux (case PATH = 1)
#    "banana"  →  🍌 Banane (objectif)
#    "bomb"    →  💣 Bombe
#    "shield"  →  🛡 Bouclier (power-up)
#    "speed"   →  ⚡ Vitesse  (power-up)
#    "life"    →  ❤  Vie extra (power-up)
#
# =============================================================

import pygame
import random
from src.constants import TILE, BROWN, YELLOW, WHITE, BLACK, BLUE, RED, ORANGE

# ── Cache global ──────────────────────────────────────────────
_cache: dict = {}


def get(name: str) -> pygame.Surface:
    """
    Retourne l'image demandée.
    Génère et met en cache si premier appel.
    """
    if name not in _cache:
        _cache[name] = _generate(name)
    return _cache[name]


def _generate(name: str) -> pygame.Surface:
    """Aiguillage vers la bonne fonction de dessin."""
    fns = {
        "tree":   _tree,
        "path":   _path,
        "banana": _banana,
        "bomb":   _bomb,
        "shield": _shield,
        "speed":  _speed,
        "life":   _life,
    }
    if name not in fns:
        raise ValueError(f"Image inconnue : '{name}'")
    return fns[name]()


# ─────────────────────────────────────────────────────────────
#  🌳 ARBRE  (case WALL = 0)
#  Représente un obstacle infranchissable dans la matrice.
#  Dessin : fond vert sombre + feuillage 3 cercles + tronc marron
# ─────────────────────────────────────────────────────────────
def _tree() -> pygame.Surface:
    s = pygame.Surface((TILE, TILE))
    s.fill((20, 55, 20))                                      # fond forêt
    # Tronc
    pygame.draw.rect(s, BROWN, (TILE//2 - 3, TILE//2 + 2, 6, TILE//2 - 2))
    # Feuillage (3 cercles superposés = volume)
    pygame.draw.circle(s, ( 0, 110,  0), (TILE//2,     TILE//2 - 2), TILE//3)
    pygame.draw.circle(s, ( 0, 140,  0), (TILE//2 - 5, TILE//2    ), TILE//5)
    pygame.draw.circle(s, (30, 160, 30), (TILE//2 + 4, TILE//2 - 4), TILE//6)
    # Bordure sombre
    pygame.draw.rect(s, (10, 35, 10), (0, 0, TILE, TILE), 1)
    return s


# ─────────────────────────────────────────────────────────────
#  🟫 CHEMIN  (case PATH = 1)
#  Zone navigable. Texture sable + petits cailloux.
#  seed=42 → même texture à chaque lancement (reproductible).
# ─────────────────────────────────────────────────────────────
def _path() -> pygame.Surface:
    s = pygame.Surface((TILE, TILE))
    s.fill((185, 155, 105))                                   # sable
    rng = random.Random(42)                                   # seed fixe
    for _ in range(6):
        x = rng.randint(3, TILE - 5)
        y = rng.randint(3, TILE - 5)
        pygame.draw.circle(s, (160, 130, 80), (x, y), 2)     # caillou
    pygame.draw.rect(s, (155, 125, 75), (0, 0, TILE, TILE), 1)
    return s


# ─────────────────────────────────────────────────────────────
#  🍌 BANANE  (case BANANA = 3)
#  Objectif final. Halo jaune + forme courbe + tige.
#  Transparence via SRCALPHA (canal alpha).
# ─────────────────────────────────────────────────────────────
def _banana() -> pygame.Surface:
    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    # Halo lumineux
    pygame.draw.circle(s, (255, 235, 50, 90), (TILE//2, TILE//2), TILE//2 - 2)
    # Corps de la banane (arc épais = forme courbe)
    pygame.draw.arc(s, YELLOW,          (TILE//2-10, TILE//2-8, 20, 16), 0.2, 3.0, 7)
    pygame.draw.arc(s, (200, 160,   0), (TILE//2-8,  TILE//2-6, 16, 12), 0.2, 3.0, 3)
    # Tige
    pygame.draw.line(s, BROWN, (TILE//2, TILE//4), (TILE//2+4, TILE//4-4), 2)
    return s


# ─────────────────────────────────────────────────────────────
#  💣 BOMBE
#  Sphère noire + reflet + mèche orange + étincelle jaune.
# ─────────────────────────────────────────────────────────────
def _bomb() -> pygame.Surface:
    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    cx, cy, r = TILE//2, TILE//2 + 2, TILE//2 - 7
    pygame.draw.circle(s, BLACK,        (cx, cy), r)          # corps
    pygame.draw.circle(s, (55, 55, 55), (cx-r//4, cy-r//4), r//4)  # reflet
    pygame.draw.line  (s, ORANGE, (cx, cy-r), (cx+5, cy-r-8), 2)   # mèche
    pygame.draw.circle(s, YELLOW, (cx+5, cy-r-8), 3)          # étincelle
    return s


# ─────────────────────────────────────────────────────────────
#  🛡 BOUCLIER  (power-up)
#  Polygone hexagonal bleu avec contour blanc.
# ─────────────────────────────────────────────────────────────
def _shield() -> pygame.Surface:
    s  = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    cx, cy, r = TILE//2, TILE//2, TILE//2 - 5
    pygame.draw.circle(s, (0, 100, 255, 80), (cx, cy), r+4)   # halo
    pts = [(cx, cy-r), (cx+r-2, cy-r//2), (cx+r-2, cy+r//3),
           (cx, cy+r-2), (cx-r+2, cy+r//3), (cx-r+2, cy-r//2)]
    pygame.draw.polygon(s, BLUE,  pts)
    pygame.draw.polygon(s, WHITE, pts, 2)
    return s


# ─────────────────────────────────────────────────────────────
#  ⚡ VITESSE  (power-up)
#  Cercle doré + éclair jaune.
# ─────────────────────────────────────────────────────────────
def _speed() -> pygame.Surface:
    s  = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    cx, cy, r = TILE//2, TILE//2, TILE//2 - 5
    pygame.draw.circle(s, (200, 160, 0, 80), (cx, cy), r+4)   # halo
    pygame.draw.circle(s, (200, 150, 0),     (cx, cy), r)
    bolt = [(cx+3, cy-r+3), (cx-3, cy), (cx+4, cy), (cx-3, cy+r-3)]
    pygame.draw.lines(s, YELLOW, False, bolt, 3)
    return s


# ─────────────────────────────────────────────────────────────
#  ❤ VIE EXTRA  (power-up)
#  Deux cercles + triangle = silhouette de cœur.
# ─────────────────────────────────────────────────────────────
def _life() -> pygame.Surface:
    s  = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    cx, cy, r = TILE//2, TILE//2, TILE//2 - 5
    pygame.draw.circle(s, (200, 0, 0, 80), (cx, cy), r+4)     # halo
    # Deux demi-cercles + triangle = cœur
    pygame.draw.circle (s, RED, (cx-r//3, cy-r//5), r//3)
    pygame.draw.circle (s, RED, (cx+r//3, cy-r//5), r//3)
    pygame.draw.polygon(s, RED, [(cx-r*2//3, cy-r//5),
                                  (cx+r*2//3, cy-r//5),
                                  (cx, cy+r*2//3)])
    return s
