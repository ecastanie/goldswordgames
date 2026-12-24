"""Animations de victoire vendues dans la boutique (payées en gold).

Chaque animation se joue par-dessus l'échiquier quand on gagne une partie.
Elles sont entièrement dessinées par le programme : draw(screen, anim_id, rect, t) dessine
l'image de l'instant t (en secondes) dans le rectangle `rect`. Les particules sont tirées une
fois pour toutes (graine fixe), donc l'animation est la même à chaque fois et ne coûte presque rien.
"""

import math
import random

import pygame

DURATION = 4.0          # durée d'une animation (secondes)
FADE = 0.7              # fondu de sortie

ANIMATIONS = [
    {"id": "confettis", "name": "Confettis", "price": 0,
     "desc": "Une pluie de confettis colorés."},
    {"id": "etoiles", "name": "Étoiles filantes", "price": 100,
     "desc": "Des étoiles filantes traversent le plateau."},
    {"id": "bulles", "name": "Bulles", "price": 150,
     "desc": "Des bulles irisées qui remontent."},
    {"id": "neige", "name": "Neige", "price": 200,
     "desc": "Des flocons tombent doucement."},
    {"id": "coeurs", "name": "Cœurs", "price": 250,
     "desc": "Des cœurs qui s'envolent en battant."},
    {"id": "feux", "name": "Feux d'artifice", "price": 400,
     "desc": "Des fusées qui éclatent en gerbes."},
    {"id": "pluie_or", "name": "Pluie de gold", "price": 600,
     "desc": "Des pièces d'or qui tombent en tournant."},
    {"id": "flammes", "name": "Flammes", "price": 1200,
     "desc": "Le plateau s'embrase."},
    {"id": "couronne", "name": "Couronne royale", "price": 2000, "prestige": True,
     "desc": "Une couronne d'or descend du ciel."},
    {"id": "galaxie", "name": "Galaxie", "price": 3500, "prestige": True,
     "desc": "Une galaxie qui tourbillonne."},
    {"id": "eclairs", "name": "Éclairs", "price": 5000, "prestige": True,
     "desc": "L'orage éclate : foudre et arcs électriques."},
    # réservée au créateur
    {"id": "createur", "name": "Apothéose du Créateur", "price": 0, "creator_only": True, "duration": 6.5,
     "desc": "Cercle runique et roi d'or ailé."},
]
ANIM_BY_ID = {x["id"]: x for x in ANIMATIONS}
DEFAULT_ANIM = "confettis"

_cache = {}


def duration(anim_id):
    """Durée de l'animation (la plupart durent DURATION, celle du créateur un peu plus)."""
    return ANIM_BY_ID.get(anim_id, {}).get("duration", DURATION)


def _particles(anim_id, n, make):
    key = (anim_id, n)
    if key not in _cache:
        rnd = random.Random(sum(map(ord, anim_id)) * 7919)
        _cache[key] = [make(rnd) for _ in range(n)]
    return _cache[key]


def _soft(surf, color, pos, r, alpha):
    """Disque translucide MÉLANGÉ à ce qui est dessous (dessiner directement remplacerait les pixels)."""
    r = max(1, int(r))
    if alpha <= 0:
        return
    layer = pygame.Surface((2 * r + 2, 2 * r + 2), pygame.SRCALPHA)
    pygame.draw.circle(layer, color + (min(255, int(alpha)),), (r + 1, r + 1), r)
    surf.blit(layer, (int(pos[0]) - r - 1, int(pos[1]) - r - 1))


def _glow_dot(surf, pos, r, color, alpha=255):
    """Point lumineux : halo doux + cœur brillant."""
    x, y = int(pos[0]), int(pos[1])
    for k in range(3, 0, -1):
        _soft(surf, color, (x, y), r * k, alpha * 0.18)
    pygame.draw.circle(surf, (255, 255, 255, alpha), (x, y), max(1, int(r * 0.6)))


def _night(surf, t, alpha=120, color=(8, 10, 32)):
    """Voile sombre qui s'installe : les effets lumineux ressortent même sur un plateau clair."""
    surf.fill(color + (int(alpha * min(1.0, t / 0.5)),))


def _heart(surf, color, cx, cy, s):
    r = s * 0.3
    pygame.draw.circle(surf, color, (int(cx - r), int(cy - r * 0.3)), max(1, int(r)))
    pygame.draw.circle(surf, color, (int(cx + r), int(cy - r * 0.3)), max(1, int(r)))
    pygame.draw.polygon(surf, color, [(cx - 2 * r, cy - r * 0.1), (cx + 2 * r, cy - r * 0.1), (cx, cy + s * 0.65)])


# ================================================================== les animations
def _confettis(surf, w, h, t, k):
    colors = [(255, 82, 82), (255, 202, 58), (76, 201, 120), (66, 165, 245), (186, 104, 200), (255, 138, 50)]
    parts = _particles("confettis", 140, lambda r: (r.random(), r.uniform(0, 1.2), r.uniform(0.25, 0.45),
                                                     r.uniform(0, 6.3), r.uniform(2, 7), r.choice(colors),
                                                     r.uniform(0.5, 1.2)))
    for x0, delay, speed, ph, spin, col, size in parts:
        tt = t - delay
        if tt < 0:
            continue
        y = (-0.05 + tt * speed) * h
        if y > h + 10:
            continue
        x = x0 * w + math.sin(tt * 2.5 + ph) * 18 * k
        a = tt * spin + ph
        cw, ch = 9 * k * size * abs(math.cos(a)) + 1, 5 * k * size
        ca, sa = math.cos(ph), math.sin(ph)
        pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca)
               for dx, dy in ((-cw, -ch), (cw, -ch), (cw, ch), (-cw, ch))]
        shade = 0.75 + 0.25 * math.cos(a)
        pygame.draw.polygon(surf, tuple(int(c * shade) for c in col) + (240,), pts)


def _etoiles(surf, w, h, t, k):
    _night(surf, t, 140)
    # petites étoiles qui scintillent en fond
    for x, y, ph in _particles("etoiles_fond", 50, lambda r: (r.random(), r.random(), r.uniform(0, 6.3))):
        a = int(110 + 110 * math.sin(t * 4 + ph))
        pygame.draw.circle(surf, (255, 255, 230, max(0, a)), (int(x * w), int(y * h)), max(1, int(2.2 * k)))
    streaks = _particles("etoiles", 26, lambda r: (r.uniform(0, 2.8), r.uniform(0.2, 1.3), r.uniform(-0.3, 0.5),
                                                   r.uniform(1.1, 1.7), r.uniform(0.55, 0.9)))
    for t0, x0, y0, speed, life in streaks:
        tt = t - t0
        if not 0 <= tt <= life:
            continue
        d = tt * speed
        hx, hy = (x0 - d * 0.8) * w, (y0 + d * 0.6) * h
        fade = 1 - tt / life
        for i in range(18):
            f = i / 18.0
            tx, ty = hx + f * 0.3 * w, hy - f * 0.225 * h
            pygame.draw.circle(surf, (255, 240, 200, int(230 * fade * (1 - f))), (int(tx), int(ty)),
                               max(1, int((5.5 - 4.5 * f) * k)))
        _glow_dot(surf, (hx, hy), 8 * k, (255, 230, 160), int(255 * fade))


def _bulles(surf, w, h, t, k):
    parts = _particles("bulles", 60, lambda r: (r.random(), r.uniform(0, 1.6), r.uniform(0.2, 0.42),
                                                 r.uniform(9, 28), r.uniform(0, 6.3), r.uniform(1.5, 3)))
    for x0, delay, speed, rad, ph, wob in parts:
        tt = t - delay
        if tt < 0:
            continue
        y = h * (1.05 - tt * speed)
        if y < -30:
            continue
        x = x0 * w + math.sin(tt * wob + ph) * 14 * k
        r = rad * k
        hue = (math.sin(tt * 2 + ph) + 1) / 2
        col = (int(150 + 100 * hue), int(210 + 40 * (1 - hue)), 255)
        pygame.draw.circle(surf, col + (90,), (int(x), int(y)), int(r))
        pygame.draw.circle(surf, (40, 90, 160, 220), (int(x), int(y)), int(r), max(1, int(3 * k)))
        pygame.draw.circle(surf, col + (255,), (int(x), int(y)), int(r) - max(1, int(2 * k)), max(1, int(2 * k)))
        pygame.draw.circle(surf, (255, 255, 255, 230), (int(x - r * 0.35), int(y - r * 0.4)), max(1, int(r * 0.22)))


def _neige(surf, w, h, t, k):
    _night(surf, t, 110, (20, 34, 70))
    parts = _particles("neige", 160, lambda r: (r.random(), r.uniform(0, 1.0), r.uniform(0.12, 0.3),
                                                 r.choice((2, 2, 3, 3, 4, 5, 5)), r.uniform(0, 6.3)))
    for x0, delay, speed, size, ph in parts:
        tt = t - delay
        if tt < 0:
            continue
        y = (-0.05 + tt * speed) * h
        if y > h + 10:
            continue
        x = x0 * w + math.sin(tt * 1.3 + ph) * 22 * k
        if size < 5:
            pygame.draw.circle(surf, (255, 255, 255, 220), (int(x), int(y)), max(1, int(size * k)))
        else:
            # grand flocon à six branches qui tourne
            r = 15 * k
            for i in range(6):
                a = tt * 0.8 + ph + i * math.pi / 3
                ex, ey = x + r * math.cos(a), y + r * math.sin(a)
                pygame.draw.line(surf, (255, 255, 255, 240), (x, y), (ex, ey), max(1, int(2.6 * k)))
                mx, my = x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a)
                for s in (-0.6, 0.6):
                    pygame.draw.line(surf, (255, 255, 255, 200), (mx, my),
                                     (mx + r * 0.3 * math.cos(a + s), my + r * 0.3 * math.sin(a + s)), max(1, int(k)))


def _coeurs(surf, w, h, t, k):
    colors = [(255, 82, 120), (255, 120, 160), (230, 40, 80), (255, 170, 200)]
    parts = _particles("coeurs", 38, lambda r: (r.random(), r.uniform(0, 1.8), r.uniform(0.22, 0.38),
                                                 r.uniform(14, 30), r.uniform(0, 6.3), r.choice(colors)))
    for x0, delay, speed, size, ph, col in parts:
        tt = t - delay
        if tt < 0:
            continue
        y = h * (1.08 - tt * speed)
        if y < -40:
            continue
        x = x0 * w + math.sin(tt * 2 + ph) * 20 * k
        beat = 1 + 0.15 * max(0.0, math.sin(tt * 9 + ph)) ** 4
        _heart(surf, col + (215,), x, y, size * k * beat)
        pygame.draw.circle(surf, (255, 255, 255, 150), (int(x - size * k * 0.32), int(y - size * k * 0.2)),
                           max(1, int(size * k * 0.09)))


def _feux(surf, w, h, t, k):
    _night(surf, t, 150)
    colors = [(255, 90, 90), (255, 210, 80), (110, 220, 255), (170, 120, 255), (120, 255, 150), (255, 140, 220)]
    rockets = _particles("feux", 10, lambda r: (r.uniform(0, 2.4), r.uniform(0.15, 0.85), r.uniform(0.15, 0.45),
                                               r.choice(colors), [(r.uniform(0, 6.3), r.uniform(0.6, 1.0))
                                                                  for _ in range(80)]))
    for t0, x0, yb, col, sparks in rockets:
        tt = t - t0
        if tt < 0:
            continue
        climb = 0.65
        bx, by = x0 * w, yb * h
        if tt < climb:
            f = tt / climb
            f = 1 - (1 - f) ** 2
            y = h + (by - h) * f
            for i in range(6):
                pygame.draw.circle(surf, (255, 220, 160, 200 - i * 30), (int(bx), int(y + i * 6 * k)),
                                   max(1, int((3 - i * 0.4) * k)))
            continue
        e = tt - climb
        life = 1.5
        if e > life:
            continue
        fade = 1 - e / life
        if e < 0.12:
            _soft(surf, (255, 255, 255), (bx, by), 40 * k, 200 * (1 - e / 0.12))
        for ang, sp in sparks:
            dist = (1 - math.exp(-e * 3)) * sp * 0.3 * w
            sx = bx + math.cos(ang) * dist
            sy = by + math.sin(ang) * dist + 0.06 * h * e * e
            if e > 0.9 and int(e * 20 + ang * 10) % 3 == 0:
                continue        # scintillement en fin de gerbe
            tail = 1 - 0.12 * math.exp(-e * 3)
            pygame.draw.line(surf, col + (int(120 * fade),), (bx + (sx - bx) * tail, by + (sy - by) * tail), (sx, sy),
                             max(1, int(2 * k)))
            pygame.draw.circle(surf, col + (int(240 * fade),), (int(sx), int(sy)), max(1, int(4.5 * k * fade + 1)))


def _pluie_or(surf, w, h, t, k):
    parts = _particles("pluie_or", 70, lambda r: (r.random(), r.uniform(0, 1.4), r.uniform(0.3, 0.55),
                                                   r.uniform(9, 16), r.uniform(0, 6.3), r.uniform(5, 10)))
    for x0, delay, speed, size, ph, spin in parts:
        tt = t - delay
        if tt < 0:
            continue
        y = (-0.06 + tt * speed) * h
        if y > h + 20:
            continue
        x = x0 * w
        r = size * k
        cw = max(2, abs(math.cos(tt * spin + ph)) * r * 2)
        rect = pygame.Rect(0, 0, int(cw), int(r * 2))
        rect.center = (int(x), int(y))
        pygame.draw.ellipse(surf, (176, 120, 20, 255), rect.move(0, 2))
        pygame.draw.ellipse(surf, (250, 200, 60, 255), rect)
        if cw > r:
            pygame.draw.ellipse(surf, (255, 228, 120, 255), rect.inflate(-cw * 0.35, -r * 0.7), max(1, int(k * 1.5)))
        pygame.draw.line(surf, (255, 255, 220, 230), (rect.x + cw * 0.3, rect.y + r * 0.4),
                         (rect.x + cw * 0.3, rect.y + r * 0.9), max(1, int(k * 1.5)))


def _bolt_path(r, x0, y0, x1, y1, steps, jag):
    pts = [(x0, y0)]
    for i in range(1, steps):
        f = i / float(steps)
        pts.append((x0 + (x1 - x0) * f + r.uniform(-jag, jag), y0 + (y1 - y0) * f + r.uniform(-jag * 0.3, jag * 0.3)))
    pts.append((x1, y1))
    return pts


def _bolt_tree(r, w, h, k, x0, x1):
    """Éclair principal + ramifications (+ sous-ramifications)."""
    trunk = _bolt_path(r, x0 * w, -10, x1 * w, h * r.uniform(0.72, 0.95), 16, 34 * k)
    paths = [(trunk, 1.0)]
    for _ in range(r.randint(3, 5)):
        i = r.randrange(2, 12)
        sx, sy = trunk[i]
        d = r.choice((-1, 1))
        ex, ey = sx + d * r.uniform(0.12, 0.3) * w, sy + r.uniform(0.12, 0.3) * h
        branch = _bolt_path(r, sx, sy, ex, ey, 8, 20 * k)
        paths.append((branch, 0.55))
        j = r.randrange(2, 6)
        bx, by = branch[j]
        paths.append((_bolt_path(r, bx, by, bx + d * r.uniform(0.05, 0.12) * w, by + r.uniform(0.06, 0.14) * h,
                                 5, 12 * k), 0.3))
    return paths, trunk[-1]


def _eclairs(surf, w, h, t, k):
    """La plus chère : orage, éclairs ramifiés, flashs, arcs électriques et étincelles."""
    _night(surf, t, 165, (8, 10, 30))
    # nuages d'orage qui roulent en haut du plateau (dessinés en petit puis agrandis : bords flous)
    lw, lh = max(8, w // 10), max(8, h // 10)
    clouds = pygame.Surface((lw, lh), pygame.SRCALPHA)
    for layer, col, al in (("eclairs_nuages", (34, 38, 64), 235), ("eclairs_nuages2", (72, 78, 115), 200)):
        for cx0, cy, rad, sp in _particles(layer, 18, lambda r: (r.random(), r.uniform(-0.05, 0.1),
                                                                 r.uniform(0.06, 0.13), r.uniform(-0.04, 0.04))):
            pygame.draw.circle(clouds, col + (al,), (int(((cx0 + sp * t) % 1.2 - 0.1) * lw), int(cy * lh)),
                               max(1, int(rad * lw)))
    surf.blit(pygame.transform.smoothscale(clouds, (w, h)), (0, 0))
    # pluie fine
    for x0, ph, sp in _particles("eclairs_pluie", 90, lambda r: (r.random(), r.random(), r.uniform(1.4, 2.0))):
        y = ((t * sp + ph) % 1.0) * h
        x = x0 * w - y * 0.15
        pygame.draw.line(surf, (160, 180, 230, 110), (x, y), (x - 4 * k, y + 16 * k), max(1, int(k * 1.4)))
    strikes = _particles("eclairs", 7, lambda r: (r.uniform(0.25, 3.1), r.uniform(0.15, 0.85), r.uniform(0.15, 0.85),
                                                  r.randrange(10 ** 6)))
    for t0, x0, x1, seed in strikes:
        tt = t - t0
        if not 0 <= tt <= 0.6:
            continue
        r = random.Random(seed)
        paths, (ix, iy) = _bolt_tree(r, w, h, k, x0, x1)
        flick = 1.0 if tt < 0.07 or 0.12 < tt < 0.18 else (0.5 if tt < 0.3 else 0.25 * (1 - (tt - 0.3) / 0.3))
        if tt < 0.2:   # flash du ciel
            flash = pygame.Surface((w, h), pygame.SRCALPHA)
            flash.fill((210, 225, 255, int(110 * flick * (1 - tt / 0.2))))
            surf.blit(flash, (0, 0))
        live = [(line, width) for line, width in paths if width >= 1 or tt <= 0.3]
        # halo : dessiné en petit puis agrandi, pour une lueur floue
        q = 6
        glow = pygame.Surface((max(4, w // q), max(4, h // q)), pygame.SRCALPHA)
        for line, width in live:
            pygame.draw.lines(glow, (110, 140, 255, int(150 * flick)), False, [(x / q, y / q) for x, y in line],
                              max(1, int(30 * k * width / q)))
        surf.blit(pygame.transform.smoothscale(glow, (w, h)), (0, 0))
        # cœur de l'éclair sur un calque à part (mélangé, pas « découpé » dans le voile)
        core = pygame.Surface((w, h), pygame.SRCALPHA)
        for line, width in live:
            pygame.draw.lines(core, (170, 195, 255, int(200 * flick)), False, line, max(1, int(9 * k * width)))
        for line, width in live:
            pygame.draw.lines(core, (255, 255, 255, int(255 * flick)), False, line, max(1, int(3 * k * width)))
        surf.blit(core, (0, 0))
        # impact : halo dégradé + étincelles projetées
        for ring in (1.0, 0.65, 0.35):
            _soft(surf, (180, 210, 255), (ix, iy), 70 * k * ring * (1 + tt), 70 * flick)
        for i in range(26):
            a = r.uniform(math.pi, 2 * math.pi)
            sp = r.uniform(0.1, 0.35) * w
            px = ix + math.cos(a) * sp * tt * 2
            py = iy + math.sin(a) * sp * tt * 2 + 0.5 * h * tt * tt
            pygame.draw.circle(surf, (255, 240, 180, int(255 * max(0.0, 1 - tt / 0.6))), (int(px), int(py)),
                               max(1, int(3 * k)))
    # arcs électriques qui courent entre les cases
    for t0, ax, ay, bx, by, seed in _particles("eclairs_arcs", 18, lambda r: (
            r.uniform(0.3, 3.3), r.random(), r.uniform(0.3, 1), r.random(), r.uniform(0.3, 1), r.randrange(10 ** 6))):
        tt = t - t0
        if not 0 <= tt <= 0.22:
            continue
        r = random.Random(seed + int(tt * 30))      # l'arc grésille : il change à chaque instant
        bx, by = ax + (bx - ax) * 0.35, ay + (by - ay) * 0.35
        line = _bolt_path(r, ax * w, ay * h, bx * w, by * h, 7, 10 * k)
        arc = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.lines(arc, (120, 200, 255, 130), False, line, max(1, int(8 * k)))
        pygame.draw.lines(arc, (230, 250, 255, 255), False, line, max(1, int(2 * k)))
        surf.blit(arc, (0, 0))
def _flammes(surf, w, h, t, k):
    grow = min(1.0, t / 0.8)
    parts = _particles("flammes", 220, lambda r: (r.random(), r.uniform(0, 1.0), r.uniform(0.6, 1.1),
                                                   r.uniform(10, 26), r.uniform(0, 6.3)))
    for x0, ph0, life, size, ph in parts:
        # chaque particule renaît en boucle, du bas vers le haut
        f = ((t / life) + ph0) % 1.0
        y = h * (1.02 - f * 0.55 * grow)
        x = x0 * w + math.sin(t * 5 + ph + f * 4) * 10 * k
        r = size * k * (1 - f) * (0.6 + 0.4 * grow)
        if r < 1:
            continue
        if f < 0.3:
            col = (255, 240, int(160 - 300 * f))
        elif f < 0.6:
            col = (255, int(200 - (f - 0.3) * 400), 30)
        else:
            col = (int(255 - (f - 0.6) * 300), int(80 - (f - 0.6) * 150), 20)
        pygame.draw.circle(surf, col + (int(190 * (1 - f) + 50),), (int(x), int(y)), int(r * 1.3))
    # braises qui s'envolent
    for x0, ph0, sp in _particles("braises", 40, lambda r: (r.random(), r.random(), r.uniform(0.25, 0.45))):
        f = (t * sp + ph0) % 1.0
        x = x0 * w + math.sin(t * 3 + ph0 * 9) * 25 * k
        pygame.draw.circle(surf, (255, 200, 80, int(255 * (1 - f))), (int(x), int(h * (1 - f))), max(1, int(2 * k)))


def _couronne(surf, w, h, t, k):
    cx, cy = w / 2, h / 2
    appear = min(1.0, t / 0.6)
    # rayons de lumière qui tournent
    R = max(w, h) * 0.8
    for i in range(14):
        a = t * 0.35 + i * 2 * math.pi / 14
        pts = [(cx, cy), (cx + R * math.cos(a - 0.09), cy + R * math.sin(a - 0.09)),
               (cx + R * math.cos(a + 0.09), cy + R * math.sin(a + 0.09))]
        pygame.draw.polygon(surf, (255, 220, 120, int(60 * appear)), pts)
    for r_, al in ((150, 40), (110, 60), (75, 80)):
        _soft(surf, (255, 230, 150), (cx, cy), r_ * k, al * appear)
    # la couronne descend puis rebondit
    d = min(1.0, t / 1.1)
    bounce = 1 - math.cos(d * math.pi * 2.5) * (1 - d) ** 1.5
    y = -0.2 * h + (cy + 0.2 * h) * min(1.0, bounce)
    s = 70 * k
    base = [(cx - s, y + s * 0.5), (cx - s, y - s * 0.35), (cx - s * 0.5, y + s * 0.05), (cx, y - s * 0.6),
            (cx + s * 0.5, y + s * 0.05), (cx + s, y - s * 0.35), (cx + s, y + s * 0.5)]
    pygame.draw.polygon(surf, (150, 95, 20, 255), [(px, py + 4 * k) for px, py in base])
    pygame.draw.polygon(surf, (250, 200, 60, 255), base)
    pygame.draw.polygon(surf, (255, 240, 170, 255), base, max(1, int(2 * k)))
    band = pygame.Rect(0, 0, int(2 * s), int(s * 0.28))
    band.midbottom = (int(cx), int(y + s * 0.5))
    pygame.draw.rect(surf, (220, 160, 40, 255), band)
    for i, col in enumerate(((220, 40, 60), (60, 120, 230), (220, 40, 60))):
        pygame.draw.circle(surf, col + (255,), (int(cx + (i - 1) * s * 0.6), band.centery), max(2, int(s * 0.09)))
    for px, py in (base[1], base[3], base[5]):
        pygame.draw.circle(surf, (255, 250, 220, 255), (int(px), int(py)), max(2, int(s * 0.08)))
    # étincelles
    for a0, r0, sp in _particles("couronne", 30, lambda r: (r.uniform(0, 6.3), r.uniform(0.25, 0.45), r.uniform(0.5, 1.5))):
        a = a0 + t * sp
        rr = r0 * w * (0.8 + 0.2 * math.sin(t * 3 + a0))
        tw = (math.sin(t * 8 + a0 * 5) + 1) / 2
        if tw > 0.4:
            _glow_dot(surf, (cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8), 3 * k, (255, 220, 120),
                      int(255 * tw * appear))


def _galaxie(surf, w, h, t, k):
    _night(surf, t, 170, (6, 4, 24))
    cx, cy = w / 2, h / 2
    grow = min(1.0, t / 1.5)
    colors = [(180, 120, 255), (120, 170, 255), (255, 140, 220), (255, 255, 255)]
    parts = _particles("galaxie", 750, lambda r: (r.randrange(3), r.random() ** 0.7, r.uniform(-0.35, 0.35),
                                                   r.choice(colors), r.uniform(1.5, 4.5)))
    for arm, rad, jitter, col, size in parts:
        rr = rad * 0.55 * w * grow
        a = arm * 2 * math.pi / 3 + rad * 4.2 + jitter + t * (1.6 - rad)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.72
        pygame.draw.circle(surf, col + (int(220 * (1 - rad * 0.6)),), (int(x), int(y)), max(1, int(size * k)))
    for r_, al in ((150, 30), (100, 50), (60, 90), (32, 160), (14, 240)):
        _soft(surf, (255, 200, 255), (cx, cy), r_ * k * (0.5 + grow / 2), al * grow * 0.7)


# ------------------------------------------------------------------ Apothéose du Créateur
def _ease_out_back(x):
    x = max(0.0, min(1.0, x))
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _rot(pts, a, cx, cy):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def _runes():
    """24 runes inventées : chacune est un petit assemblage de traits dans un carré [-1, 1]."""
    def make(r):
        strokes = []
        for _ in range(r.randint(2, 4)):
            kind = r.randrange(4)
            if kind == 0:
                x = r.choice((-0.6, 0, 0.6))
                strokes.append(("l", (x, -1), (x, 1)))
            elif kind == 1:
                strokes.append(("l", (r.choice((-1, 1)), -1), (r.choice((-1, 1)) * -1, r.choice((0, 1)))))
            elif kind == 2:
                y = r.choice((-0.5, 0, 0.5))
                strokes.append(("l", (-0.7, y), (0.7, y)))
            else:
                strokes.append(("c", (r.choice((-0.4, 0, 0.4)), r.choice((-0.5, 0.5))), 0.35))
        return strokes
    return _particles("createur_runes", 24, make)


def _king_shape(cx, cy, s):
    """Silhouette d'un roi d'échecs (liste de polygones), hauteur ~ s."""
    def P(pts):
        return [(cx + x * s, cy + y * s) for x, y in pts]
    return [
        P([(-0.05, -0.66), (0.05, -0.66), (0.05, -0.6), (0.12, -0.6), (0.12, -0.53), (0.05, -0.53),
           (0.05, -0.43), (-0.05, -0.43), (-0.05, -0.53), (-0.12, -0.53), (-0.12, -0.6), (-0.05, -0.6)]),
        P([(-0.17, -0.43), (0.17, -0.43), (0.24, -0.3), (0.2, -0.08), (-0.2, -0.08), (-0.24, -0.3)]),
        P([(-0.25, -0.1), (0.25, -0.1), (0.25, -0.03), (-0.25, -0.03)]),
        P([(-0.16, -0.03), (0.16, -0.03), (0.25, 0.3), (-0.25, 0.3)]),
        P([(-0.33, 0.3), (0.33, 0.3), (0.33, 0.39), (-0.33, 0.39)]),
        P([(-0.38, 0.39), (0.38, 0.39), (0.38, 0.47), (-0.38, 0.47)]),
    ]


def _wing(cx, cy, s, side, opening):
    """Aile faite de plumes en éventail. side = 1 (droite) ou -1 (gauche). Renvoie [(polygone, couche)]."""
    feathers = []
    for layer, (n, length, spread) in enumerate(((9, 0.95, 1.0), (7, 0.7, 0.9), (5, 0.45, 0.8))):
        for i in range(n):
            f = i / float(n - 1)
            ang = math.radians(-80 + 95 * f * spread) * opening + math.radians(10) * (1 - opening)
            L = s * length * (1 - 0.45 * f) * (0.35 + 0.65 * opening)
            W = s * 0.12 * (1 - 0.3 * f)
            # plume arrondie : large au milieu, bout arrondi
            pts = [(0, 0), (L * 0.25, -W * 0.8), (L * 0.6, -W), (L * 0.88, -W * 0.7), (L, -W * 0.15),
                   (L * 0.97, W * 0.2), (L * 0.6, W * 0.45), (L * 0.25, W * 0.35)]
            a = ang if side > 0 else math.pi - ang
            ox, oy = cx + side * s * 0.12, cy - s * 0.2
            feathers.append((_rot(pts if side > 0 else [(x, -y) for x, y in pts], a, ox, oy), layer))
    return feathers


def _createur(surf, w, h, t, k):
    cx, cy = w / 2.0, h / 2.0
    R = 0.36 * w
    gold, pale, deep = (246, 204, 96), (255, 244, 205), (150, 100, 30)
    # 1. la nuit tombe (violet profond)
    surf.fill((14, 6, 28, int(185 * _ease(t / 0.7))))
    # 2. rayons divins qui tournent derrière tout (après l'embrasement)
    rays_on = _ease((t - 2.0) / 0.6)
    if rays_on:
        rays = pygame.Surface((w, h), pygame.SRCALPHA)
        Rr = max(w, h)
        for i in range(18):
            a = t * 0.25 + i * 2 * math.pi / 18
            wd = 0.05 + 0.03 * math.sin(t * 2 + i)
            pygame.draw.polygon(rays, (255, 214, 120, int(48 * rays_on)),
                                [(cx, cy), (cx + Rr * math.cos(a - wd), cy + Rr * math.sin(a - wd)),
                                 (cx + Rr * math.cos(a + wd), cy + Rr * math.sin(a + wd))])
        surf.blit(rays, (0, 0))
    # 3. particules d'or qui convergent en spirale vers le cercle
    for a0, r0, delay, sz in _particles("createur_conv", 170, lambda r: (r.uniform(0, 6.3), r.uniform(0.6, 0.9),
                                                                         r.uniform(0, 0.6), r.uniform(1.5, 3.5))):
        f = (t - delay) / 1.1
        if f < 0 or f > 1.6:
            continue
        g = _ease(min(1.0, f))
        rr = (r0 * w) * (1 - g) + R * g
        a = a0 + 2.4 * g + (f - 1) * 1.5 * (f > 1)
        alpha = 255 if f < 1 else int(255 * max(0.0, 1 - (f - 1) / 0.6))
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        _glow_dot(surf, (x, y), sz * k, (255, 210, 110), alpha)
    # 4. cercle magique qui se dessine, runes, hexagramme
    draw_p = _ease((t - 0.8) / 1.3)
    if draw_p > 0:
        mag = pygame.Surface((w, h), pygame.SRCALPHA)
        spin = t * 0.35
        lw = max(1, int(3 * k))
        box = lambda r_: pygame.Rect(int(cx - r_), int(cy - r_), int(2 * r_), int(2 * r_))
        end = 2 * math.pi * draw_p
        for r_, wdt, sp in ((R, lw, 1), (R * 0.86, max(1, lw - 1), -1), (R * 0.5, max(1, lw - 1), 1)):
            pygame.draw.arc(mag, gold + (255,), box(r_), sp * spin, sp * spin + end, wdt)
        # graduations entre les deux anneaux extérieurs
        for i in range(72):
            if i / 72.0 > draw_p:
                break
            a = spin + i * 2 * math.pi / 72
            r1, r2 = R * (0.97 if i % 6 else 0.9), R
            pygame.draw.line(mag, gold + (200,), (cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                             (cx + r2 * math.cos(a), cy + r2 * math.sin(a)), max(1, int(k * (2 if i % 6 == 0 else 1))))
        # runes qui apparaissent une à une, entre les anneaux
        rs = R * 0.045
        for i, rune in enumerate(_runes()):
            if i / 24.0 > draw_p * 1.05 - 0.05:
                break
            a = -spin * 0.6 + i * 2 * math.pi / 24
            rx, ry = cx + R * 0.78 * math.cos(a), cy + R * 0.78 * math.sin(a)
            for st in rune:
                if st[0] == "l":
                    p1 = _rot([(st[1][0] * rs, st[1][1] * rs)], a + math.pi / 2, rx, ry)[0]
                    p2 = _rot([(st[2][0] * rs, st[2][1] * rs)], a + math.pi / 2, rx, ry)[0]
                    pygame.draw.line(mag, pale + (255,), p1, p2, max(1, int(1.6 * k)))
                else:
                    c = _rot([(st[1][0] * rs, st[1][1] * rs)], a + math.pi / 2, rx, ry)[0]
                    pygame.draw.circle(mag, pale + (255,), (int(c[0]), int(c[1])), max(1, int(st[2] * rs)),
                                       max(1, int(1.4 * k)))
        # hexagramme : deux triangles tracés trait par trait, qui tournent en sens inverse
        hex_p = _ease((t - 1.4) / 1.0)
        for tri in range(2):
            base = -spin * 1.3 + tri * math.pi / 3 - math.pi / 2
            corners = [(cx + R * 0.84 * math.cos(base + j * 2 * math.pi / 3),
                        cy + R * 0.84 * math.sin(base + j * 2 * math.pi / 3)) for j in range(4)]
            for j in range(3):
                seg = max(0.0, min(1.0, hex_p * 3 - j))
                if seg <= 0:
                    break
                (x1, y1), (x2, y2) = corners[j], corners[j + 1]
                pygame.draw.line(mag, gold + (230,), (x1, y1), (x1 + (x2 - x1) * seg, y1 + (y2 - y1) * seg),
                                 max(1, int(2 * k)))
        # halo flou du cercle (dessiné en petit puis agrandi) + le cercle net par-dessus
        q = 5
        glow = pygame.transform.smoothscale(pygame.transform.smoothscale(mag, (max(4, w // q), max(4, h // q))), (w, h))
        pulse = 0.75 + 0.25 * math.sin(t * 6)
        glow.set_alpha(int(255 * pulse))
        surf.blit(glow, (0, 0))
        surf.blit(glow, (0, 0))
        surf.blit(mag, (0, 0))
    # 5. embrasement : flash, ondes de choc, colonne de lumière
    burst = t - 2.2
    if 0 <= burst < 0.35:
        flash = pygame.Surface((w, h), pygame.SRCALPHA)
        flash.fill((255, 236, 180, int(170 * (1 - burst / 0.35))))
        surf.blit(flash, (0, 0))
    for d in (0.0, 0.25, 0.5):
        e = burst - d
        if 0 <= e < 1.2:
            rr = int(R * 0.3 + e * w * 0.7)
            ring = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.circle(ring, (255, 226, 150, int(200 * (1 - e / 1.2))), (int(cx), int(cy)), rr,
                               max(1, int(6 * k * (1 - e / 1.2) + 1)))
            surf.blit(ring, (0, 0))
    if burst >= 0:
        col_on = _ease(burst / 0.3) * (1 - _ease((t - 5.2) / 0.8))
        pw = (0.16 + 0.03 * math.sin(t * 9)) * w
        beam = pygame.Surface((max(1, int(pw)), h), pygame.SRCALPHA)
        bw = beam.get_width()
        for x in range(bw):
            f = 1 - abs(x - bw / 2.0) / (bw / 2.0)
            pygame.draw.line(beam, (255, 240, 200, int(150 * col_on * f ** 1.8)), (x, 0), (x, h))
        surf.blit(beam, (int(cx - bw / 2), 0))
    # 6. le roi d'or surgit, ailes qui se déploient
    king_p = _ease_out_back((t - 2.4) / 0.8)
    if king_p > 0:
        s = 0.42 * w * king_p
        ky = cy - (1 - min(1.0, king_p)) * 0.1 * h + math.sin(t * 2.2) * 4 * k
        opening = _ease((t - 2.8) / 0.9)
        wings = pygame.Surface((w, h), pygame.SRCALPHA)
        for side in (1, -1):
            for poly, layer in sorted(_wing(cx, ky, s, side, opening), key=lambda p: p[1]):
                col = ((255, 226, 140), (250, 208, 100), (236, 184, 70))[layer]
                pygame.draw.polygon(wings, col + (235,), poly)
                pygame.draw.polygon(wings, deep + (255,), poly, max(1, int(k)))
                # nervure de la plume
                pygame.draw.line(wings, pale + (200,), poly[0], poly[4], max(1, int(k)))
        q = 4
        wg = pygame.transform.smoothscale(pygame.transform.smoothscale(wings, (max(4, w // q), max(4, h // q))), (w, h))
        surf.blit(wg, (0, 0))
        surf.blit(wings, (0, 0))
        king = pygame.Surface((w, h), pygame.SRCALPHA)
        for poly in _king_shape(cx, ky, s):
            pygame.draw.polygon(king, deep + (255,), [(x + 2 * k, y + 3 * k) for x, y in poly])
        for poly in _king_shape(cx, ky, s):
            pygame.draw.polygon(king, gold + (255,), poly)
            # moitié gauche plus claire : volume
            left = [(min(x, cx), y) for x, y in poly]
            pygame.draw.polygon(king, (255, 230, 150, 255), left)
            pygame.draw.polygon(king, pale + (255,), poly, max(1, int(1.5 * k)))
        # joyau au centre de la couronne
        pygame.draw.circle(king, (220, 40, 70, 255), (int(cx), int(ky - 0.26 * s)), max(2, int(0.04 * s)))
        pygame.draw.circle(king, (255, 200, 210, 255), (int(cx - 0.012 * s), int(ky - 0.272 * s)),
                           max(1, int(0.013 * s)))
        surf.blit(king, (0, 0))
        # reflet qui balaie le roi
        sweep = (t - 3.2) / 0.7
        if 0 <= sweep <= 1:
            sx = cx - 0.4 * s + sweep * 0.8 * s
            shine = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.polygon(shine, (255, 255, 255, 150), [(sx - 0.05 * s, ky - 0.7 * s), (sx + 0.05 * s, ky - 0.7 * s),
                                                              (sx - 0.1 * s, ky + 0.5 * s), (sx - 0.2 * s, ky + 0.5 * s)])
            king_mask = pygame.mask.from_surface(king).to_surface(setcolor=(255, 255, 255, 255),
                                                                  unsetcolor=(0, 0, 0, 0))
            shine.blit(king_mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            surf.blit(shine, (0, 0))
    # 7. étincelles qui orbitent, scintillements en étoile, poussière d'or qui tombe
    if t > 2.3:
        on = _ease((t - 2.3) / 0.5)
        for a0, r0, sp, ph in _particles("createur_orb", 46, lambda r: (r.uniform(0, 6.3), r.uniform(0.2, 0.5),
                                                                        r.uniform(0.5, 1.6), r.uniform(0, 6.3))):
            a = a0 + t * sp
            rr = r0 * w
            tw = (math.sin(t * 7 + ph) + 1) / 2
            _glow_dot(surf, (cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.55), (1.5 + 2 * tw) * k,
                      (255, 220, 130), int(230 * on))
        for x0, y0, ph in _particles("createur_glint", 14, lambda r: (r.random(), r.random(), r.uniform(0, 6.3))):
            g = max(0.0, math.sin(t * 3 + ph)) ** 6
            if g > 0.05:
                L = 14 * k * g
                x, y = x0 * w, y0 * h
                for (dx, dy) in ((L, 0), (0, L)):
                    pygame.draw.line(surf, (255, 248, 220, int(255 * g * on)), (x - dx, y - dy), (x + dx, y + dy),
                                     max(1, int(1.5 * k)))
        for x0, ph, sp in _particles("createur_dust", 80, lambda r: (r.random(), r.random(), r.uniform(0.12, 0.25))):
            f = ((t - 2.3) * sp + ph) % 1.0
            x = x0 * w + math.sin(t * 2 + ph * 9) * 10 * k
            pygame.draw.circle(surf, (255, 214, 120, int(200 * on * (1 - f))), (int(x), int(f * h)), max(1, int(1.8 * k)))


_DRAW = {"confettis": _confettis, "etoiles": _etoiles, "bulles": _bulles, "neige": _neige, "coeurs": _coeurs,
         "feux": _feux, "pluie_or": _pluie_or, "eclairs": _eclairs, "flammes": _flammes,
         "couronne": _couronne, "galaxie": _galaxie, "createur": _createur}


def draw(screen, anim_id, rect, t):
    """Dessine l'animation `anim_id` à l'instant t (secondes) dans `rect`. Renvoie False quand elle est finie."""
    dur = duration(anim_id)
    if t >= dur or anim_id not in _DRAW:
        return False
    rect = pygame.Rect(rect)
    surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    _DRAW[anim_id](surf, rect.w, rect.h, t, max(0.42, rect.w / 640.0))   # aperçus : effets un peu grossis
    if t > dur - FADE:
        surf.set_alpha(int(255 * (dur - t) / FADE))
    prev = screen.get_clip()
    screen.set_clip(rect)
    screen.blit(surf, rect)
    screen.set_clip(prev)
    return True
