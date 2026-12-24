"""Skins d'échiquier vendus dans la boutique (payés en gold).

Chaque skin : couleurs des cases claires / foncées, style de texture, couleur du cadre et du liseré.
Les textures sont générées par le programme (aucune image à télécharger).
"""

import math
import random

import pygame

SKINS = [
    {"id": "bois", "name": "Bois classique", "price": 0, "style": "wood",
     "light": (238, 214, 176), "dark": (176, 126, 84), "frame": (92, 58, 33), "trim": (214, 172, 96),
     "desc": "Le plateau d'origine, chaleureux et intemporel."},
    {"id": "emeraude", "name": "Émeraude", "price": 80, "style": "felt",
     "light": (236, 236, 208), "dark": (112, 148, 82), "frame": (46, 70, 38), "trim": (200, 210, 150),
     "desc": "Les couleurs des tournois, sur un feutre doux."},
    {"id": "ocean", "name": "Océan", "price": 150, "style": "waves",
     "light": (212, 232, 240), "dark": (72, 128, 172), "frame": (28, 56, 84), "trim": (150, 200, 230),
     "desc": "Des cases bleues parcourues de vagues."},
    {"id": "marbre", "name": "Marbre", "price": 250, "style": "marble",
     "light": (238, 236, 230), "dark": (146, 144, 142), "frame": (84, 82, 80), "trim": (220, 218, 210),
     "desc": "Marbre blanc et gris veiné, comme dans un palais."},
    {"id": "nuit", "name": "Nuit étoilée", "price": 400, "style": "stars",
     "light": (150, 142, 190), "dark": (88, 78, 136), "frame": (28, 22, 50), "trim": (190, 170, 255),
     "desc": "Un ciel violet constellé d'étoiles."},
    {"id": "or", "name": "Or royal", "price": 750, "style": "metal",
     "light": (244, 218, 140), "dark": (150, 108, 48), "frame": (34, 24, 12), "trim": (255, 226, 130),
     "desc": "Or poli et bronze : le plateau des champions."},
    # ---------------------------------------------------------------- skins prestige
    {"id": "jade", "name": "Jade impérial", "price": 1000, "style": "jade",
     "light": (214, 236, 210), "dark": (70, 140, 98), "frame": (24, 60, 40), "trim": (230, 200, 120),
     "desc": "Jade sculpté et liseré d'or, digne d'un empereur.", "prestige": True},
    {"id": "diamant", "name": "Diamant", "price": 2000, "style": "crystal",
     "light": (236, 246, 252), "dark": (150, 190, 222), "frame": (40, 70, 100), "trim": (240, 250, 255),
     "desc": "Des cases taillées comme des diamants, qui scintillent.", "prestige": True},
    {"id": "rubis", "name": "Obsidienne et rubis", "price": 3500, "style": "gem",
     "light": (186, 178, 192), "dark": (156, 34, 56), "frame": (16, 12, 18), "trim": (230, 70, 90),
     "desc": "Pierre volcanique polie incrustée de rubis.", "prestige": True},
    {"id": "aurore", "name": "Aurore boréale", "price": 6000, "style": "aurora",
     "light": (200, 240, 220), "dark": (70, 120, 170), "frame": (10, 20, 36), "trim": (140, 255, 200),
     "desc": "Le ciel polaire en feu : le skin le plus rare du jeu.", "prestige": True},
    # ---------------------------------------------------------------- réservé au créateur
    {"id": "createur", "name": "Trône du Créateur", "price": 0, "style": "creator", "creator_only": True,
     "light": (206, 192, 166), "dark": (78, 44, 84), "frame": (30, 18, 30), "trim": (206, 166, 92),
     "desc": "Pierre de lune et velours pourpre brodé, sertis d'or patiné."},
]
SKIN_BY_ID = {s["id"]: s for s in SKINS}
DEFAULT_SKIN = "bois"


def _opaque(w, h):
    """Surface opaque (sans canal de transparence). Sur macOS, la fenêtre a un canal alpha :
    une surface créée sans format explicite en hérite et ses pixels deviennent transparents
    (donc noirs à l'écran). On impose donc un format RVB 24 bits."""
    return pygame.Surface((w, h), 0, 24)


def _shade(color, d):
    return tuple(max(0, min(255, int(v + d))) for v in color)


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ------------------------------------------------------------------ outils de texture
def _blur(surf, factor):
    """Flou doux : on réduit puis on agrandit (interpolation bilinéaire)."""
    w, h = surf.get_size()
    small = pygame.transform.smoothscale(surf, (max(1, w // factor), max(1, h // factor)))
    return pygame.transform.smoothscale(small, (w, h))


def _clouds(size, cell, rnd, c1, c2):
    """Bruit « nuageux » doux entre deux couleurs (deux octaves)."""
    out = _opaque(size, size)
    for octave, alpha in ((cell, 255), (max(2, cell // 3), 110)):
        n = size // octave + 2
        small = _opaque(n, n)
        for y in range(n):
            for x in range(n):
                small.set_at((x, y), _mix(c1, c2, rnd.random()))
        layer = pygame.transform.smoothscale(small, (size + 2 * octave, size + 2 * octave))
        layer = layer.subsurface((octave // 2, octave // 2, size, size)).copy()
        layer.set_alpha(alpha)
        out.blit(layer, (0, 0))
    return out


def _grain(surf, rnd, amount, spread):
    w, h = surf.get_size()
    for _ in range(int(w * h * amount)):
        x, y = rnd.randrange(w), rnd.randrange(h)
        surf.set_at((x, y), _shade(surf.get_at((x, y)), rnd.randint(-spread, spread)))


def _glow(surf, x, y, r, color, strength=120):
    g = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
    for k in range(r * 2, 0, -1):
        a = int(strength * (1 - k / (r * 2.0)) ** 2)
        pygame.draw.circle(g, color + (a,), (r * 2, r * 2), k)
    surf.blit(g, (x - r * 2, y - r * 2))


# ------------------------------------------------------------------ textures plein plateau
def _texture(style, color, size, rnd, light):
    """Texture continue sur tout le plateau pour une couleur de case."""
    surf = _opaque(size, size)
    surf.fill(color)
    if style == "wood":
        # fibres longues, nœuds, et variation de teinte d'une lame à l'autre
        base = _clouds(size, 160, rnd, _shade(color, -10), _shade(color, 8))
        surf.blit(base, (0, 0))
        for _ in range(140):
            y0 = rnd.uniform(-10, size + 10)
            amp, freq, phase = rnd.uniform(1, 5), rnd.uniform(0.004, 0.02), rnd.uniform(0, 6.3)
            c = _shade(color, rnd.choice((-1, 1)) * rnd.randint(5, 18))
            pts = [(x, y0 + amp * math.sin(x * freq + phase) + 2 * math.sin(x * 0.05 + phase))
                   for x in range(0, size + 8, 6)]
            pygame.draw.lines(surf, c, False, pts, rnd.choice((1, 1, 1, 2)))
        for _ in range(4):
            cx, cy = rnd.uniform(0, size), rnd.uniform(0, size)
            for k in range(6):
                rect = pygame.Rect(0, 0, 30 + k * 14, 8 + k * 5)
                rect.center = (cx, cy)
                pygame.draw.ellipse(surf, _shade(color, -14 + k), rect, 1)
        _grain(surf, rnd, 0.04, 6)
    elif style == "felt":
        surf.blit(_clouds(size, 90, rnd, _shade(color, -9), _shade(color, 7)), (0, 0))
        _grain(surf, rnd, 0.35, 7)
    elif style == "waves":
        deep, top = _shade(color, -22), _shade(color, 18)
        for y in range(size):
            pygame.draw.line(surf, _mix(top, deep, y / float(size)), (0, y), (size, y))
        waves = pygame.Surface((size, size), pygame.SRCALPHA)
        for k in range(60):
            y0 = rnd.uniform(0, size)
            pts = [(x, y0 + 5 * math.sin(x * 0.03 + k) + 2 * math.sin(x * 0.11 + k * 2)) for x in range(0, size + 6, 5)]
            pygame.draw.lines(waves, (255, 255, 255, rnd.randint(18, 45)), False, pts, rnd.choice((1, 2)))
        surf.blit(_blur(waves, 2), (0, 0))
        caust = pygame.Surface((size, size), pygame.SRCALPHA)
        for _ in range(90):
            x, y = rnd.uniform(0, size), rnd.uniform(0, size)
            pts = []
            for _ in range(5):
                pts.append((x, y))
                x += rnd.uniform(-22, 22)
                y += rnd.uniform(-22, 22)
            pygame.draw.lines(caust, (255, 255, 255, 34), False, pts, 1)
        surf.blit(_blur(caust, 2), (0, 0))
    elif style == "marble":
        surf.blit(_clouds(size, 150, rnd, _shade(color, -16), _shade(color, 12)), (0, 0))
        veins = pygame.Surface((size, size), pygame.SRCALPHA)
        # veines sombres sur le marbre clair, veines claires sur le marbre foncé
        vein = _shade(color, -60) if light else _shade(color, 70)
        for _ in range(7):
            x, y = rnd.uniform(-80, 0), rnd.uniform(-60, size + 60)
            ang = rnd.uniform(-0.5, 0.5)
            pts = []
            while -100 < x < size + 100 and -100 < y < size + 100 and len(pts) < 200:
                pts.append((x, y))
                ang += rnd.uniform(-0.12, 0.12)
                ang = max(-0.9, min(0.9, ang))
                x += math.cos(ang) * 8
                y += math.sin(ang) * 8
            if len(pts) > 2:
                pygame.draw.lines(veins, vein + (28,), False, pts, 9)
                pygame.draw.lines(veins, vein + (60,), False, pts, 3)
                for k in range(2):                 # filets secondaires qui suivent la veine
                    off = rnd.uniform(-14, 14)
                    sub = [(px, py + off + 4 * math.sin(i * 0.2 + k)) for i, (px, py) in enumerate(pts)]
                    pygame.draw.lines(veins, vein + (34,), False, sub, 1)
        surf.blit(_blur(veins, 3), (0, 0))
        thin = pygame.Surface((size, size), pygame.SRCALPHA)
        for _ in range(5):
            x, y = rnd.uniform(0, size), rnd.uniform(0, size)
            ang = rnd.uniform(0, 6.3)
            pts = []
            for _ in range(40):
                pts.append((x, y))
                ang += rnd.uniform(-0.2, 0.2)
                x += math.cos(ang) * 6
                y += math.sin(ang) * 6
            pygame.draw.lines(thin, vein + (70,), False, pts, 1)
        surf.blit(thin, (0, 0))
        _grain(surf, rnd, 0.02, 3)
    elif style == "stars":
        top, bottom = _shade(color, 18), _shade(color, -26)
        for y in range(size):
            pygame.draw.line(surf, _mix(top, bottom, y / float(size)), (0, y), (size, y))
        neb = _clouds(size, 140, rnd, (40, 20, 90), (200, 90, 200))
        neb.set_alpha(70 if light else 90)
        surf.blit(neb, (0, 0))
        for _ in range(260):
            x, y = rnd.randrange(size), rnd.randrange(size)
            r = rnd.random()
            if r < 0.04:
                _glow(surf, x, y, 6, (220, 210, 255), 140)
                pygame.draw.circle(surf, (255, 255, 255), (x, y), 2)
                pygame.draw.line(surf, (235, 230, 255), (x - 6, y), (x + 6, y))
                pygame.draw.line(surf, (235, 230, 255), (x, y - 6), (x, y + 6))
            else:
                surf.set_at((x, y), _mix(color, (255, 255, 255), rnd.uniform(0.4, 0.9)))
    elif style == "metal":
        for y in range(size):                       # métal brossé
            pygame.draw.line(surf, _shade(color, rnd.randint(-9, 9)), (0, y), (size, y))
        sheen = pygame.Surface((size, size), pygame.SRCALPHA)
        for k in range(size // 2, 0, -4):
            a = int(70 * (1 - k / (size / 2.0)))
            pygame.draw.ellipse(sheen, (255, 250, 220, max(0, a // 6)),
                                (size * 0.2 - k, size * 0.25 - k * 0.5, 2 * k, k))
        surf.blit(sheen, (0, 0))
    elif style == "jade":
        surf.blit(_clouds(size, 70, rnd, _shade(color, -24), _shade(color, 26)), (0, 0))
        spots = pygame.Surface((size, size), pygame.SRCALPHA)
        for _ in range(70):
            r = rnd.randint(8, 30)
            pygame.draw.circle(spots, (255, 255, 240, rnd.randint(12, 32)),
                               (rnd.randrange(size), rnd.randrange(size)), r)
        surf.blit(_blur(spots, 4), (0, 0))
        _grain(surf, rnd, 0.02, 5)
    elif style == "aurora":
        # ciel nocturne continu, rubans d'aurore lumineux, étoiles
        for y in range(size):
            pygame.draw.line(surf, _mix((38, 62, 112), (66, 86, 150), y / float(size)), (0, y), (size, y))
        ribbons = pygame.Surface((size, size), pygame.SRCALPHA)
        for col, y0, ph in (((80, 255, 170), size * 0.30, 0.0), ((60, 220, 230), size * 0.48, 1.7),
                            ((170, 110, 255), size * 0.66, 3.1)):
            for x in range(0, size, 2):
                yc = y0 + 60 * math.sin(x * 0.009 + ph) + 20 * math.sin(x * 0.031 + ph * 2)
                h = 70 + 40 * math.sin(x * 0.02 + ph)
                for k in range(int(h)):
                    a = int(150 * (1 - k / h) ** 1.6)
                    ribbons.set_at((x, int(yc - k)), col + (a,))
                    ribbons.set_at((x + 1, int(yc - k)), col + (a,))
        surf.blit(_blur(ribbons, 3), (0, 0))
        for _ in range(180):
            surf.set_at((rnd.randrange(size), rnd.randrange(size)), (230, 240, 255))
        veil = pygame.Surface((size, size), pygame.SRCALPHA)
        veil.fill((226, 240, 255, 150) if light else (10, 20, 50, 20))
        surf.blit(veil, (0, 0))
    elif style == "creator":
        _creator_texture(surf, color, size, rnd, light)
    return surf


def _creator_texture(surf, color, size, rnd, light):
    """Skin créateur : sobre et profond, sans reflets éblouissants."""
    if light:
        # pierre de lune : marbre champagne très doux, veines à peine visibles
        surf.blit(_clouds(size, 180, rnd, _shade(color, -10), _shade(color, 7)), (0, 0))
        veins = pygame.Surface((size, size), pygame.SRCALPHA)
        for _ in range(6):
            x, y = rnd.uniform(-60, 0), rnd.uniform(0, size)
            ang = rnd.uniform(-0.4, 0.4)
            pts = []
            while -80 < x < size + 80 and -80 < y < size + 80 and len(pts) < 160:
                pts.append((x, y))
                ang = max(-0.8, min(0.8, ang + rnd.uniform(-0.1, 0.1)))
                x += math.cos(ang) * 8
                y += math.sin(ang) * 8
            if len(pts) > 2:
                pygame.draw.lines(veins, (120, 100, 80, 22), False, pts, 6)
                pygame.draw.lines(veins, (110, 90, 70, 40), False, pts, 1)
        surf.blit(_blur(veins, 3), (0, 0))
        _grain(surf, rnd, 0.03, 3)
    else:
        # velours pourpre : matière douce
        surf.blit(_clouds(size, 120, rnd, _shade(color, -12), _shade(color, 8)), (0, 0))
        _grain(surf, rnd, 0.4, 5)


def _square_extra(style, surf, color, rnd, light):
    """Détails propres à chaque case (facettes, reflets de pierre précieuse…)."""
    size = surf.get_width()
    if style == "crystal":
        c = size // 2
        tris = [((0, 0), (size, 0), (c, c)), ((size, 0), (size, size), (c, c)),
                ((size, size), (0, size), (c, c)), ((0, size), (0, 0), (c, c))]
        for k, tri in enumerate(tris):
            facet = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.polygon(facet, ((255, 255, 255, 60), (255, 255, 255, 20),
                                        (0, 20, 60, 40), (0, 20, 60, 15))[k], tri)
            surf.blit(facet, (0, 0))
        inner = pygame.Rect(size * 0.28, size * 0.28, size * 0.44, size * 0.44)
        pygame.draw.rect(surf, _shade(color, 26), inner)
        pygame.draw.rect(surf, _shade(color, 45), inner, 1)
        for a, b in (((0, 0), inner.topleft), ((size, 0), inner.topright),
                     ((size, size), inner.bottomright), ((0, size), inner.bottomleft)):
            pygame.draw.line(surf, _shade(color, 40), a, b, 1)
        if rnd.random() < 0.35:
            x, y = rnd.randrange(10, size - 10), rnd.randrange(10, size - 10)
            _glow(surf, x, y, 5, (255, 255, 255), 170)
            pygame.draw.line(surf, (255, 255, 255), (x - 7, y), (x + 7, y))
            pygame.draw.line(surf, (255, 255, 255), (x, y - 7), (x, y + 7))
    elif style == "creator":
        gold = (176, 136, 70)
        m = max(3, size // 14)
        inner = pygame.Rect(m, m, size - 2 * m, size - 2 * m)
        line = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(line, gold + (110,), inner, 1)
        surf.blit(line, (0, 0))
        if not light:
            # broderie (damassé) en relief discret : losange et fleur à quatre pétales
            c = size / 2.0
            emb = pygame.Surface((size, size), pygame.SRCALPHA)
            for off, col in ((1, _shade(color, -18) + (150,)), (0, _shade(color, 24) + (150,))):
                d = size * 0.3
                pygame.draw.polygon(emb, col, [(c + off, c - d + off), (c + d + off, c + off),
                                               (c + off, c + d + off), (c - d + off, c + off)], 1)
                for k in range(4):
                    a = k * math.pi / 2
                    w, h = (size * 0.16, size * 0.08) if k % 2 == 0 else (size * 0.08, size * 0.16)
                    pr = pygame.Rect(0, 0, int(w), int(h))
                    pr.center = (int(c + math.cos(a) * size * 0.1 + off), int(c + math.sin(a) * size * 0.1 + off))
                    pygame.draw.ellipse(emb, col, pr, 1)
            surf.blit(emb, (0, 0))
            pygame.draw.circle(surf, (190, 150, 80), (int(c), int(c)), max(1, int(size * 0.02)))
    elif style == "gem":
        if light:     # obsidienne polie : reflet diagonal
            gloss = pygame.Surface((size, size), pygame.SRCALPHA)
            for i in range(size * 2):
                d = max(0.0, 1 - abs(i - size * 0.7) / (size * 0.3))
                if d:
                    pygame.draw.line(gloss, (255, 255, 255, int(55 * d)), (i, 0), (0, i))
            surf.blit(gloss, (0, 0))
        else:         # rubis taillé : cœur lumineux et facettes
            for k in range(size // 2, 0, -2):
                t = k / (size / 2.0)
                pygame.draw.rect(surf, _mix(_shade(color, 55), _shade(color, -25), t),
                                 (size // 2 - k, size // 2 - k, 2 * k, 2 * k))
            for a, b in (((0, 0), (size, size)), ((size, 0), (0, size))):
                pygame.draw.line(surf, _shade(color, 40), a, b, 1)
            _glow(surf, int(size * 0.35), int(size * 0.32), 6, (255, 200, 210), 110)


def _bevel(surf):
    """Relief léger : bord haut/gauche éclairé, bas/droite dans l'ombre, lumière douce au centre."""
    size = surf.get_width()
    shade = pygame.Surface((size, size), pygame.SRCALPHA)
    for k in range(3):
        a1, a2 = 46 - k * 14, 56 - k * 16
        pygame.draw.line(shade, (255, 255, 255, a1), (k, k), (size - 1 - k, k))
        pygame.draw.line(shade, (255, 255, 255, a1), (k, k), (k, size - 1 - k))
        pygame.draw.line(shade, (0, 0, 0, a2), (k, size - 1 - k), (size - 1 - k, size - 1 - k))
        pygame.draw.line(shade, (0, 0, 0, a2), (size - 1 - k, k), (size - 1 - k, size - 1 - k))
    surf.blit(shade, (0, 0))


_cache = {}


def board_surface(skin_id, size):
    """Surface de l'échiquier complet (8 x 8 cases) pour un skin, mise en cache."""
    key = (skin_id, size)
    if key in _cache:
        return _cache[key]
    if (skin_id, 640) in _cache and size != 640:
        _cache[key] = pygame.transform.smoothscale(_cache[(skin_id, 640)], (size, size))
        return _cache[key]
    skin = SKIN_BY_ID.get(skin_id, SKIN_BY_ID[DEFAULT_SKIN])
    rnd = random.Random(sum(map(ord, skin["id"])))
    sq = size // 8
    full = 8 * sq
    style = skin["style"]
    tex_style = {"crystal": "felt", "gem": "jade"}.get(style, style)
    tex = {True: _texture(tex_style, skin["light"], full, rnd, True),
           False: _texture(tex_style, skin["dark"], full, rnd, False)}
    surf = _opaque(full, full)
    for row in range(8):
        for col in range(8):
            light = (row + col) % 2 == 0
            rect = pygame.Rect(col * sq, row * sq, sq, sq)
            if style == "wood":
                # chaque case est une lame de bois différente, une sur deux tournée
                ox, oy = rnd.randrange(0, full - sq), rnd.randrange(0, full - sq)
                tile = tex[light].subsurface((ox, oy, sq, sq)).copy()
                if (row + col) % 2:
                    tile = pygame.transform.rotate(tile, 90)
            else:
                tile = tex[light].subsurface(rect).copy()
            _square_extra(style, tile, skin["light"] if light else skin["dark"], rnd, light)
            _bevel(tile)
            surf.blit(tile, rect)
    if style == "creator":
        # joints d'or entre les cases
        for i in range(9):
            p = min(full - 1, i * sq)
            for col, off in (((40, 22, 30), 1), ((168, 128, 64), 0)):
                pygame.draw.line(surf, col, (p + off, 0), (p + off, full), 1)
                pygame.draw.line(surf, col, (0, p + off), (full, p + off), 1)
    # reflet général, comme un vernis
    gloss = pygame.Surface((full, full), pygame.SRCALPHA)
    shine = 10 if style == "creator" else 26        # skin créateur : vernis satiné, pas brillant
    for i in range(0, full * 2, 2):
        a = int(shine * max(0.0, 1 - i / (full * 1.1)))
        if a:
            pygame.draw.line(gloss, (255, 255, 255, a), (i, 0), (0, i), 2)
    surf.blit(gloss, (0, 0))
    _cache[key] = surf
    return surf


def draw_frame(screen, skin, rect, radius=12):
    """Cadre du plateau : dégradé dans la couleur du skin, liserés et ornements aux coins."""
    base = skin["frame"]
    pygame.draw.rect(screen, (14, 8, 4), rect.move(0, 7), border_radius=radius)
    frame = pygame.Surface(rect.size, pygame.SRCALPHA)
    for y in range(rect.h):
        t = y / float(rect.h)
        pygame.draw.line(frame, _mix(_shade(base, 28), _shade(base, -22), t) + (255,), (0, y), (rect.w, y))
    mask = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
    frame.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    screen.blit(frame, rect)
    pygame.draw.rect(screen, _shade(base, -40), rect, 3, border_radius=radius)
    pygame.draw.rect(screen, _shade(base, 45), rect.inflate(-6, -6), 1, border_radius=radius - 2)
    trim = skin["trim"]
    inner = rect.inflate(-52, -52)
    pygame.draw.rect(screen, _shade(trim, -60), inner.inflate(6, 6), 1)
    pygame.draw.rect(screen, trim, inner.inflate(2, 2), 2)
    for cx, cy in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
        x = cx + (13 if cx == rect.left else -13)
        y = cy + (13 if cy == rect.top else -13)
        pygame.draw.polygon(screen, trim, [(x, y - 6), (x + 6, y), (x, y + 6), (x - 6, y)])
        pygame.draw.polygon(screen, _shade(trim, -70), [(x, y - 6), (x + 6, y), (x, y + 6), (x - 6, y)], 1)
    if skin.get("creator_only"):
        _creator_frame(screen, rect, trim)


def _star(screen, color, cx, cy, r, inner=0.4, n=4):
    pts = []
    for i in range(2 * n):
        a = -math.pi / 2 + i * math.pi / n
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    pygame.draw.polygon(screen, color, pts)


def _creator_frame(screen, rect, trim):
    """Cadre du skin créateur : double filet d'or, frise de points, étoiles et couronne."""
    dark = _shade(trim, -90)
    pygame.draw.rect(screen, trim, rect.inflate(-10, -10), 2, border_radius=9)
    pygame.draw.rect(screen, dark, rect.inflate(-14, -14), 1, border_radius=8)
    # frise de petits points dorés le long du cadre
    mid = rect.inflate(-32, -32)
    step = 14
    for x in range(mid.left + 20, mid.right - 18, step):
        for y in (rect.top + 15, rect.bottom - 15):
            pygame.draw.circle(screen, trim, (x, y), 1)
    for y in range(mid.top + 20, mid.bottom - 18, step):
        for x in (rect.left + 15, rect.right - 15):
            pygame.draw.circle(screen, trim, (x, y), 1)
    # étoiles aux coins et au milieu des côtés
    for cx, cy in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
        x = cx + (14 if cx == rect.left else -14)
        y = cy + (14 if cy == rect.top else -14)
        _star(screen, dark, x + 1, y + 1, 11)
        _star(screen, trim, x, y, 11)
        _star(screen, (255, 246, 210), x, y, 4)
    for x, y in ((rect.left + 14, rect.centery), (rect.right - 14, rect.centery),
                 (rect.centerx, rect.bottom - 14)):
        _star(screen, trim, x, y, 8)
    # couronne au milieu du bord haut
    cx, cy = rect.centerx, rect.top + 14
    s = 13
    pts = [(cx - s, cy + 6), (cx - s, cy - 5), (cx - s / 2, cy + 1), (cx, cy - 9), (cx + s / 2, cy + 1),
           (cx + s, cy - 5), (cx + s, cy + 6)]
    pygame.draw.polygon(screen, dark, [(px + 1, py + 1) for px, py in pts])
    pygame.draw.polygon(screen, trim, pts)
    for px, py in (pts[1], pts[3], pts[5]):
        pygame.draw.circle(screen, (255, 246, 210), (int(px), int(py)), 2)
