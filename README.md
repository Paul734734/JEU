# KING KONG — Labyrinthe
## Documentation complète du projet

---

## Structure des fichiers

```
kingkong/
│
├── main.py                  ← Point d'entrée : lance le jeu
├── requirements.txt         ← Dépendances (pygame)
│
├── src/
│   ├── __init__.py
│   ├── constants.py         ← Toutes les constantes (DRY)
│   ├── assets.py            ← Génération des images (cache)
│   ├── maze.py              ← Matrice 0/1 + DFS + BFS
│   ├── player.py            ← King Kong + téléportation
│   ├── enemies.py           ← 3 ennemis (héritage)
│   ├── objects.py           ← Bombes + Power-ups
│   ├── renderer.py          ← Affichage Pygame (SRP)
│   └── game.py              ← Boucle + machine à états
│
└── docs/
    └── README.md            ← Ce fichier
```

---

## Installation et lancement

```bash
pip install pygame
python main.py
```

---

## Contrôles

| Touche         | Action            |
|----------------|-------------------|
| Flèches / ZQSD | Déplacer King Kong |
| P / ÉCHAP      | Pause             |
| ENTRÉE         | Valider menu      |

---

## Le principe de la matrice 0 / 1

Le labyrinthe est une **liste de listes** (matrice 2D) :

```
grid[ligne][colonne] = valeur
```

| Valeur | Constante | Signification         | Image affichée |
|--------|-----------|-----------------------|----------------|
| `0`    | `WALL`    | Arbre / mur           | 🌳 vert sombre  |
| `1`    | `PATH`    | Chemin vide           | 🟫 sable        |
| `3`    | `BANANA`  | Banane (objectif)     | 🍌 jaune        |

**Exemple de matrice 5×5 :**
```python
grid = [
  [0, 0, 0, 0, 0],   # bordure
  [0, 1, 1, 1, 0],   # routes
  [0, 1, 0, 1, 0],   # arbre au centre
  [0, 1, 1, 3, 0],   # banane
  [0, 0, 0, 0, 0],   # bordure
]
```

---

## Génération des niveaux

### Niveaux 1–2 : Matrices prédéfinies
Dessinées manuellement. Beaucoup de routes. Idéales pour apprendre.

### Niveaux 3–5 : Algorithme DFS (Depth-First Search)

```
PRINCIPE DFS :
  1. Tout est WALL au départ
  2. On part de (1,1) et on creuse récursivement
  3. Pour chaque voisin à distance 2 :
       si c'est un mur ET random() < probabilité :
         → creuser le mur intermédiaire
         → creuser le voisin
         → appel récursif

PROBABILITÉ DE CREUSER :
  Niveau 3 → 95%   (beaucoup de routes)
  Niveau 4 → 80%   (routes moyennes)
  Niveau 5 → 65%   (peu de routes = difficile)
```

---

## Les 3 ennemis

### Héritage (POO)
```
Enemy (classe mère)
 ├── Hunter  🔴  (redéfinit _decide → BFS)
 ├── Patrol  🟣  (redéfinit _decide → va-et-vient)
 └── Ghost   🔵  (redéfinit _decide → téléportation)
```

### 🔴 Hunter — BFS Pathfinding
```
Toutes les 30 frames :
  path = maze.find_path(ma_position, position_joueur)

BFS garantit le chemin le plus court.
Le plus dangereux de tous.
```

### 🟣 Patrol — Patrouilleur
```
Va tout droit → demi-tour si mur.
Si joueur à ≤ 6 cases : s'oriente vers lui.
Prévisible mais bloque les couloirs.
```

### 🔵 Ghost — ★ Concept bonus : Téléportation fantôme
```
Machine à états interne :

  NORMAL (5s) → déplacement classique
  GHOST  (3s) → TÉLÉPORTATION directe à côté du joueur
                Ignore complètement les murs !

Rendu semi-transparent (SRCALPHA alpha=130).
Indicateur bleu clignotant quand actif.
Imprévisible et redoutable aux niveaux avancés.
```

---

## Bombes — Machine à états

```
IDLE ──(joueur dessus)──► TRIGGERED ──(50f)──► EXPLODING ──(40f)──► DONE
```

| État       | Description                         |
|------------|-------------------------------------|
| IDLE       | Posée, visible, inactive            |
| TRIGGERED  | Compte à rebours affiché, clignote  |
| EXPLODING  | Zone de feu en croix (rayon 2 cases)|
| DONE       | Supprimée par le game manager       |

**Zone d'explosion (croix) :**
```
        [r-2,c]
        [r-1,c]
[r,c-2] [r,c-1] [r,c] [r,c+1] [r,c+2]
        [r+1,c]
        [r+2,c]
```

---

## Power-ups

| Icône | Type    | Effet                         | Durée      |
|-------|---------|-------------------------------|------------|
| 🛡    | shield  | Absorbe le prochain coup      | 1 coup     |
| ⚡    | speed   | Vitesse × 1.6                 | 180 frames |
| ❤    | life    | +1 vie (max 5)                | Permanent  |

Animation flottante : `y = sin(t × 0.1) × 3 pixels`

---

## Téléportation forcée

```python
# Si toutes les 4 directions sont des murs :
if all(not maze.is_walkable(row+dr, col+dc)
       for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]):
    player._teleport(maze)
    # → réapparaît sur case vide aléatoire
    # → perd 1 vie
    # → invincibilité 90 frames
    # → flash bleu 40 frames
```

---

## Machine à états du jeu

```
     MENU ──────────────────────────────────► PLAYING
      └──► INSTRUCTIONS                          │
                                         ┌───────┴───────┐
                                       PAUSE         (reprend)
                                         └──────────────┘
                                       PLAYING
                                        ├──► GAMEOVER   (vies = 0)
                                        └──► LEVEL_CLEAR (banane)
                                                  │
                                        (level > MAX) ──► VICTORY
```

---

## Score

| Action               | Points |
|----------------------|--------|
| Atteindre la banane  | +200   |
| Terminer un niveau   | +500   |
| Ramasser un power-up | +20    |

---

## Images (assets.py)

Toutes les images sont **dessinées avec pygame.draw** (pas de PNG).
- Fonctionnent sans aucun fichier externe
- Pattern **Cache** : générées une fois, réutilisées

**Pour le Play Store**, remplacer dans `assets.py` :
```python
# Avant (procédural) :
def _tree():
    s = pygame.Surface((TILE, TILE))
    ...

# Après (vraies images) :
def _tree():
    return pygame.image.load("assets/images/tree.png").convert_alpha()
```

---

## Concepts informatiques utilisés

| Concept                  | Fichier       | Description                              |
|--------------------------|---------------|------------------------------------------|
| Matrice 2D               | maze.py       | `grid[r][c]` = 0 ou 1                   |
| DFS récursif             | maze.py       | Génération procédurale du labyrinthe     |
| BFS                      | maze.py       | Chemin le plus court (ennemis)           |
| Héritage POO             | enemies.py    | Enemy → Hunter/Patrol/Ghost              |
| Polymorphisme            | enemies.py    | `_decide()` redéfini par sous-classe     |
| Machine à états          | game.py       | MENU/PLAYING/PAUSE/GAMEOVER…             |
| Machine à états (bombe)  | objects.py    | IDLE→TRIGGERED→EXPLODING→DONE            |
| Pattern Cache/Flyweight  | assets.py     | Images générées une seule fois           |
| SRP                      | renderer.py   | Séparation affichage / logique           |
| DRY                      | constants.py  | Valeurs centralisées                     |
| Interpolation linéaire   | player.py     | Mouvement fluide pixel par pixel         |
| SRCALPHA / transparence  | objects.py    | Explosions et fantôme semi-transparents  |
| Fonction sinus           | objects.py    | Animation flottante des power-ups        |
| Game Loop                | game.py       | events → update → draw → tick           |
| Collision rectangulaire  | game.py       | `rect.colliderect()`                     |

---

## Publication Play Store (Buildozer)

```bash
pip install buildozer
buildozer init
# Éditer buildozer.spec :
#   title = King Kong Labyrinthe
#   package.name = kingkong
#   source.include_exts = py,png,ogg
buildozer android debug deploy run
```
