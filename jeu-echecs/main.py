"""Jeu d'échecs — interface Pygame.

Lancer :  python3 main.py
"""

import json
import math
import os
import random
import sys
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame  # noqa: E402

import plateforme  # noqa: E402
from engine import Board, START_FEN  # noqa: E402
from ai import choose_move, LEVELS, forced_mate, _defender_lost  # noqa: E402
from puzzles import PUZZLES, ORIGINAL_PUZZLE_IDS  # noqa: E402
from skins import SKINS, SKIN_BY_ID, DEFAULT_SKIN, board_surface, draw_frame  # noqa: E402
import animations  # noqa: E402
from animations import ANIMATIONS, ANIM_BY_ID, DEFAULT_ANIM  # noqa: E402
from offres import PREMIUM_TIERS, TIER_BY_ID, GOLD_PACKS, gold_multiplier, PAYMENT_AVAILABLE, PAYMENT_MESSAGE  # noqa: E402
import tournoi  # noqa: E402
import bilan  # noqa: E402
from lessons import LESSONS, ORIGINAL_TITLES  # noqa: E402
from bots import (create_pool, bot_decision, simulate_activity, record_result, migrate_player,  # noqa: E402
                  CATEGORIES, CATEGORY_INFO,
                  find_opponent, preview, rating_change, k_factor, draw_response,  # noqa: E402
                  START_RATING, MIN_RATING, RATING_RANGE)

# Elo « équivalent » des niveaux de l'ordinateur, pour décider s'il accepte une nulle
LEVEL_RATING = {"Débutant": 500, "Intermédiaire": 1000, "Avancé": 1500}

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRESS_FILE = os.path.join(HERE, "progression.json")

# ------------------------------------------------------------------ mise en page
W, H = 1120, 760
SQ = 80
BX, BY = 50, 60                     # coin haut-gauche de l'échiquier
PX, PW = BX + 8 * SQ + 50, 330      # panneau latéral
PLAYER_H = 76                       # hauteur des cadres joueur
RANKED_HIST_H = 150                 # partie classée : historique plus court pour laisser la place au chat
CHAT_Y = BY + PLAYER_H + 14 + RANKED_HIST_H + 36
CHAT_H = 80

# ------------------------------------------------------------------ couleurs bois
BG = (43, 28, 18)
FRAME = (92, 58, 33)
FRAME_DARK = (62, 38, 21)
GOLD = (214, 172, 96)
LIGHT = (238, 214, 176)
DARK = (176, 126, 84)
PANEL = (64, 42, 27)
PANEL_2 = (82, 55, 36)
TEXT = (246, 233, 210)
TEXT_DIM = (196, 174, 142)
GREEN = (120, 190, 110)
RED = (222, 96, 80)
BTN = (110, 74, 46)
BTN_HOVER = (138, 95, 60)
BTN_SEL = (178, 132, 72)
BTN_OFF = (78, 58, 44)

GLYPH_OUTLINE = {"K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙"}
GLYPH_FILLED = {"K": "♚", "Q": "♛", "R": "♜", "B": "♝", "N": "♞", "P": "♟"}

# Valeur des pièces pour le score matériel affiché (+1, +3…)
PIECE_POINTS = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 0}
START_COUNT = {"P": 8, "N": 2, "B": 2, "R": 2, "Q": 1}


def material_points(board, color):
    """Total des points des pièces de `color` encore sur l'échiquier."""
    upper = color == "w"
    return sum(PIECE_POINTS[p.upper()] for p in board.board if p is not None and p.isupper() == upper)


def captured_by(board, color):
    """Pièces adverses capturées par `color`, de la plus forte à la plus faible (ex. ['q', 'n', 'p'])."""
    opp_upper = color != "w"
    on_board = {}
    for p in board.board:
        if p is not None and p.isupper() == opp_upper:
            on_board[p.upper()] = on_board.get(p.upper(), 0) + 1
    res = []
    for t in "QRBNP":
        missing = START_COUNT[t] - on_board.get(t, 0)
        res += [t if opp_upper else t.lower()] * max(0, missing)
    return res


TIME_CONTROLS = [
    ("Sans pendule", None),
    ("1 min", (60, 0)),
    ("3 min + 2 s", (180, 2)),
    ("5 min", (300, 0)),
    ("10 min", (600, 0)),
    ("15 min + 10 s", (900, 10)),
]


# ====================================================================== outils
def load_font(size, bold=False):
    if plateforme.WEB:
        return pygame.font.Font(plateforme.police(bold), size)
    for path in ("/System/Library/Fonts/Palatino.ttc",
                 "/System/Library/Fonts/Supplemental/Georgia.ttf"):
        if os.path.exists(path):
            f = pygame.font.Font(path, size)
            f.set_bold(bold)
            return f
    return pygame.font.SysFont("georgia,palatino,times,serif", size, bold)


def load_piece_font(size):
    if plateforme.WEB:
        return pygame.font.Font(plateforme.police_pieces(), size)
    for path in ("/Library/Fonts/Arial Unicode.ttf",
                 "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
                 "/System/Library/Fonts/Apple Symbols.ttf"):
        if os.path.exists(path):
            return pygame.font.Font(path, size)
    return pygame.font.SysFont("dejavusans,segoeuisymbol,freeserif", size)


def wrap(text, font, width):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word).strip()
            if font.size(t)[0] <= width:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fmt_clock(t):
    t = max(0.0, t)
    if t < 10:
        return "%d:%04.1f" % (int(t) // 60, t % 60)
    t = int(math.ceil(t))
    return "%d:%02d" % (t // 60, t % 60)


def color_name(c):
    return "Blancs" if c == "w" else "Noirs"


def other(c):
    return "b" if c == "w" else "w"


CREATOR_PSEUDO = "Goldsword" if plateforme.WEB else "Gold"          # le créateur du jeu : badge « CRÉATEUR » à côté de son pseudo


def is_creator(name):
    return bool(name) and name.strip().lower() == CREATOR_PSEUDO.lower()


def load_progress():
    try:
        with open(PROGRESS_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    raw = data.get("elo", {})
    old_format = "rating" in raw
    if old_format:                    # ancien format : un seul Elo, qui devient l'Elo rapide
        raw = {"rapide": raw}
    elo = {}
    for cat in CATEGORIES:
        st = {"rating": START_RATING, "games": 0, "wins": 0, "draws": 0, "losses": 0, "history": []}
        st.update(raw.get(cat, {}))
        if old_format and st["games"] == 0:
            st["rating"] = START_RATING
        st.setdefault("peak", st["rating"])
        elo[cat] = st
    # Demande du créateur : son compte passe à 800 dans les trois cadences (une seule fois)
    if is_creator(data.get("pseudo")) and not data.get("creator_800"):
        for st in elo.values():
            st["rating"] = 800
            st["peak"] = max(st.get("peak", 0), 800)
        data["creator_800"] = True
    players = [migrate_player(p) for p in (data.get("players") or [])]
    lessons = set()
    for x in data.get("lessons", []):      # anciennes versions : numéros ; maintenant : titres
        if isinstance(x, int):
            if 0 <= x < len(ORIGINAL_TITLES):
                lessons.add(ORIGINAL_TITLES[x])
        else:
            lessons.add(x)
    puzzles = set()
    for x in data.get("puzzles", []):      # anciennes versions : numéros ; maintenant : identifiants
        if isinstance(x, int):
            if 0 <= x < len(ORIGINAL_PUZZLE_IDS):
                puzzles.add(ORIGINAL_PUZZLE_IDS[x])
        else:
            puzzles.add(x)
    return {"puzzles": puzzles, "lessons": lessons, "elo": elo,
            "pseudo": data.get("pseudo"), "players": players, "last_seen": data.get("last_seen"),
            "creator_800": data.get("creator_800", False), "daily": data.get("daily"),
            "gold": int(data.get("gold", 0)),
            "skins": sorted(set(data.get("skins", [])) | {DEFAULT_SKIN}),
            "skin": data.get("skin") if data.get("skin") in SKIN_BY_ID else DEFAULT_SKIN,
            "premium": data.get("premium"),
            "premium_gifts": list(data.get("premium_gifts", [])),
            "anims": sorted(set(a for a in data.get("anims", []) if a in ANIM_BY_ID) | {DEFAULT_ANIM}),
            "anim": data.get("anim") if data.get("anim") in ANIM_BY_ID else DEFAULT_ANIM}


def taken_names(progress, include_me=True):
    """Pseudos déjà utilisés (en minuscules) : joueurs de la communauté, le créateur, et toi."""
    names = {p["name"].lower() for p in progress["players"]}
    if not is_creator(progress.get("pseudo")):
        names.add(CREATOR_PSEUDO.lower())        # pseudo réservé au créateur
    if include_me and progress.get("pseudo"):
        names.add(progress["pseudo"].lower())
    return names


LEADERBOARD_SIZE = 10


def leaderboard(progress, cat="rapide"):
    """Top 10 d'une cadence. Uniquement de vrais joueurs : les bots n'y figurent jamais.
    Pour l'instant il n'y a que toi ; avec le jeu en ligne, ce sera le top 10 mondial."""
    elo = progress["elo"][cat]
    keys = ("rating", "games", "wins", "draws", "losses", "peak")
    rows = [dict({k: elo.get(k, elo["rating"]) for k in keys}, name=progress.get("pseudo") or "Toi", me=True)]
    rows.sort(key=lambda p: (-p["rating"], p["name"].lower()))
    return rows[:LEADERBOARD_SIZE]


def draw_creator_badge(screen, assets, x, centery):
    """Petit badge doré « CRÉATEUR ». Renvoie sa largeur."""
    t = assets.f_badge.render("CRÉATEUR", True, (45, 28, 10))
    r = pygame.Rect(x, 0, t.get_width() + 14, t.get_height() + 4)
    r.centery = centery
    pygame.draw.rect(screen, GOLD, r, border_radius=r.h // 2)
    pygame.draw.rect(screen, (250, 220, 150), r, 1, border_radius=r.h // 2)
    screen.blit(t, t.get_rect(center=r.center))
    return r.w


def lesson_done(progress, i):
    return LESSONS[i]["title"] in progress["lessons"]


def first_lesson_todo(progress):
    return next((i for i in range(len(LESSONS)) if not lesson_done(progress, i)), len(LESSONS))


def lesson_unlocked(progress, i):
    """Les leçons se font dans l'ordre : une leçon s'ouvre quand TOUTES les précédentes sont terminées
    (celles déjà terminées restent rejouables)."""
    return lesson_done(progress, i) or i <= first_lesson_todo(progress)


def lesson_playable(progress, i):
    """Peut-on JOUER la leçon (et pas seulement la regarder) ?"""
    if lesson_done(progress, i) or is_creator(progress.get("pseudo")):
        return True
    return lesson_unlocked(progress, i) and can_start_new(progress, "lessons")


def puzzle_unlocked(progress, i):
    """Pareil pour les problèmes. Le créateur a accès à tous les problèmes, dans n'importe quel ordre."""
    return is_creator(progress.get("pseudo")) or puzzle_done(progress, i) or i <= next_puzzle(progress)


def puzzle_playable(progress, i):
    """Peut-on JOUER le problème ? Sinon il reste consultable en aperçu (grisé)."""
    if puzzle_done(progress, i) or is_creator(progress.get("pseudo")):
        return True
    return puzzle_unlocked(progress, i) and can_start_new(progress, "puzzles")


def next_puzzle(progress):
    return next((i for i in range(len(PUZZLES)) if not puzzle_done(progress, i)), len(PUZZLES) - 1)


def puzzle_done(progress, i):
    return PUZZLES[i]["id"] in progress["puzzles"]


def puzzles_solved(progress):
    return sum(1 for i in range(len(PUZZLES)) if puzzle_done(progress, i))


DAILY_LIMITS = {"puzzles": 5, "lessons": 2}       # sauf pour le créateur
DAILY_NAMES = {"puzzles": "problèmes", "lessons": "leçons"}


def daily(progress):
    """Compteur du jour (remis à zéro chaque jour)."""
    today = time.strftime("%Y-%m-%d")
    d = progress.get("daily")
    if not d or d.get("date") != today:
        d = {"date": today, "puzzles": 0, "lessons": 0}
        progress["daily"] = d
    d.setdefault("tournaments", 0)
    d.setdefault("reviews", 0)
    return d


# bilans de partie par jour selon l'abonnement (None = illimité)
DAILY_REVIEWS = {None: 2, "essentiel": 4, "avance": 6, "plus": 10, "pro": 20, "elite": None}


def reviews_limit(progress):
    if is_creator(progress.get("pseudo")):
        return None
    return DAILY_REVIEWS.get(premium_tier(progress), 2)


def reviews_left(progress):
    """Bilans encore possibles aujourd'hui (None = illimité)."""
    limit = reviews_limit(progress)
    return None if limit is None else max(0, limit - daily(progress)["reviews"])


def tournaments_limit(progress):
    """Tournois autorisés par jour (None = illimité)."""
    if is_creator(progress.get("pseudo")):
        return None
    return tournoi.DAILY_TOURNAMENTS.get(premium_tier(progress), 3)


def can_join_tournament(progress):
    limit = tournaments_limit(progress)
    return limit is None or daily(progress)["tournaments"] < limit


def premium_tier(progress):
    """Abonnement Premium en cours (id) ou None. Il sera rempli quand le paiement réel sera branché."""
    if is_creator(progress.get("pseudo")):
        return "elite"                       # tout est gratuit pour le créateur
    p = progress.get("premium") or {}
    if p.get("tier") and p.get("until", "") >= time.strftime("%Y-%m-%d"):
        return p["tier"]
    return None


def equipped_skin(progress):
    """Skin équipé (un skin réservé au créateur redevient le bois classique pour les autres)."""
    skin = SKIN_BY_ID.get(progress.get("skin"), SKIN_BY_ID[DEFAULT_SKIN])
    if skin.get("creator_only") and not is_creator(progress.get("pseudo")):
        return SKIN_BY_ID[DEFAULT_SKIN]
    return skin


def opponent_anim(name, rating):
    """Animation de victoire d'un adversaire : chacun a la sienne (toujours la même pour un pseudo),
    et les joueurs forts ont souvent des animations plus chères."""
    rnd = random.Random(sum(map(ord, name)) * 31 + 7)
    budget = max(150, rating * 2.5)
    pool = [x for x in ANIMATIONS if not x.get("creator_only") and x["price"] <= budget]
    return rnd.choices([x["id"] for x in pool], [x["price"] + 150 for x in pool])[0]


def equipped_anim(progress):
    an = ANIM_BY_ID.get(progress.get("anim"), ANIM_BY_ID[DEFAULT_ANIM])
    if an.get("creator_only") and not is_creator(progress.get("pseudo")):
        return DEFAULT_ANIM
    return an["id"]


def activate_premium(progress, tier_id, days=30):
    """À appeler quand un paiement est confirmé. Active le pass et, la première fois que ce pass
    est acheté, offre son skin de plateau (ou sa valeur en gold si le skin est déjà possédé).
    Renvoie un message pour le joueur."""
    tier = TIER_BY_ID[tier_id]
    progress["premium"] = {"tier": tier_id,
                           "until": time.strftime("%Y-%m-%d", time.localtime(time.time() + days * 86400))}
    msg = "%s activé !" % tier["name"]
    gifts = progress.setdefault("premium_gifts", [])
    if tier_id not in gifts:
        gifts.append(tier_id)
        for item, key, kind in ((SKIN_BY_ID[tier["gift_skin"]], "skins", "Skin"),
                                (ANIM_BY_ID[tier["gift_anim"]], "anims", "Animation")):
            if item["id"] in progress[key]:
                progress["gold"] = progress.get("gold", 0) + item["price"]
                msg += " Tu as déjà « %s » : +%d gold à la place." % (item["name"], item["price"])
            else:
                progress[key] = sorted(set(progress[key]) | {item["id"]})
                msg += " %s « %s » offert%s !" % (kind, item["name"], "e" if kind == "Animation" else "")
    save_progress(progress)
    return msg


def can_start_new(progress, kind):
    return (is_creator(progress.get("pseudo")) or premium_tier(progress) is not None
            or daily(progress)[kind] < DAILY_LIMITS[kind])


def count_done_today(progress, kind):
    daily(progress)[kind] += 1


def limit_message(kind):
    return "Limite du jour atteinte : %d %s par jour. Reviens demain !" % (DAILY_LIMITS[kind], DAILY_NAMES[kind])


def daily_text(progress, kind):
    if is_creator(progress.get("pseudo")):
        return "Créateur : %s illimité%s" % (DAILY_NAMES[kind], "es" if kind == "lessons" else "s")
    return "Aujourd'hui : %d / %d %s" % (daily(progress)[kind], DAILY_LIMITS[kind], DAILY_NAMES[kind])


def draw_lock(screen, center, color=(150, 125, 95)):
    x, y = center
    pygame.draw.rect(screen, color, (x - 7, y - 2, 14, 11), border_radius=2)
    pygame.draw.arc(screen, color, (x - 5, y - 10, 10, 14), 0, math.pi, 2)


def save_progress(progress):
    try:
        with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
            json.dump({k: sorted(v) if isinstance(v, set) else v for k, v in progress.items()},
                      f, ensure_ascii=False, indent=1)
        plateforme.apres_sauvegarde(PROGRESS_FILE)
    except OSError:
        pass


def draw_trophy(screen, center, color=GOLD):
    x, y = center
    pygame.draw.polygon(screen, color, [(x - 12, y - 13), (x + 12, y - 13), (x + 8, y + 2), (x - 8, y + 2)])
    pygame.draw.circle(screen, color, (x, y + 1), 8)
    pygame.draw.arc(screen, color, (x - 19, y - 12, 12, 13), 1.4, 4.8, 3)
    pygame.draw.arc(screen, color, (x + 7, y - 12, 12, 13), -1.7, 1.7, 3)
    pygame.draw.rect(screen, color, (x - 2, y + 6, 4, 7))
    pygame.draw.rect(screen, color, (x - 9, y + 12, 18, 4), border_radius=2)


def draw_cat_icon(screen, cat, center, color=GOLD, r=22):
    """Bullet : une balle ; blitz : un éclair ; rapide : une horloge."""
    x, y = center
    if cat == "bullet":
        body = pygame.Rect(x - r * 0.75, y - r * 0.32, r * 0.95, r * 0.64)
        pygame.draw.rect(screen, color, body)
        pygame.draw.circle(screen, color, (int(body.right), y), int(r * 0.32))
        pygame.draw.ellipse(screen, color, (body.right - r * 0.32, y - r * 0.32, r * 0.95, r * 0.64))
        for k in range(3):
            xx = x - r * 1.05 - k * r * 0.28
            pygame.draw.line(screen, color, (xx, y - r * 0.18 + k * 6 - 6), (xx - r * 0.25, y - r * 0.18 + k * 6 - 6), 2)
    elif cat == "blitz":
        pts = [(x + r * 0.15, y - r), (x - r * 0.55, y + r * 0.1), (x - r * 0.05, y + r * 0.1),
               (x - r * 0.2, y + r), (x + r * 0.55, y - r * 0.15), (x + r * 0.05, y - r * 0.15)]
        pygame.draw.polygon(screen, color, pts)
    else:
        pygame.draw.circle(screen, color, (x, y), int(r * 0.9), 3)
        pygame.draw.line(screen, color, (x, y), (x, y - r * 0.6), 3)
        pygame.draw.line(screen, color, (x, y), (x + r * 0.45, y + r * 0.1), 3)
        pygame.draw.circle(screen, color, (x, y), 3)


# Gold gagnés en partie classée : (victoire, nulle, défaite)
GOLD_REWARDS = {"rapide": (10, 3, 0), "blitz": (5, 2, 0), "bullet": (2, 1, 0)}


def gold_reward(cat, score):
    win, draw, loss = GOLD_REWARDS[cat]
    return win if score == 1.0 else (draw if score == 0.5 else loss)


def draw_coin(screen, center, r=11):
    """Pièce de monnaie « gold »."""
    x, y = center
    pygame.draw.circle(screen, (120, 80, 20), (x, y + 2), r)
    pygame.draw.circle(screen, (232, 188, 72), (x, y), r)
    pygame.draw.circle(screen, (250, 222, 140), (x, y), r, 2)
    pygame.draw.circle(screen, (196, 150, 50), (x, y), int(r * 0.6), 2)


def draw_gold_amount(screen, assets, x, centery, amount, font=None):
    """Pièce + montant. Renvoie la largeur dessinée."""
    font = font or assets.f_small_b
    draw_coin(screen, (x + 11, centery))
    t = font.render("%d gold" % amount, True, GOLD)
    screen.blit(t, t.get_rect(midleft=(x + 28, centery)))
    return 28 + t.get_width()


def draw_gold_pill(screen, assets, amount):
    """Solde de gold dans une pastille, en haut à gauche de l'écran."""
    pill = pygame.Rect(14, 8, 28 + assets.f_small_b.size("%d gold" % amount)[0] + 26, 32)
    pygame.draw.rect(screen, (18, 10, 5), pill.move(0, 3), border_radius=16)
    pygame.draw.rect(screen, PANEL_2, pill, border_radius=16)
    pygame.draw.rect(screen, GOLD, pill, 2, border_radius=16)
    draw_gold_amount(screen, assets, pill.x + 8, pill.centery, amount)


def draw_podium(screen, center, color=GOLD):
    x, y = center
    pygame.draw.rect(screen, color, (x - 5, y - 10, 10, 22))
    pygame.draw.rect(screen, color, (x - 16, y - 3, 10, 15))
    pygame.draw.rect(screen, color, (x + 6, y + 2, 10, 10))


def medal_color(rank):
    return {1: (232, 190, 70), 2: (200, 200, 210), 3: (205, 127, 70)}.get(rank)


def draw_check(screen, center, r=9, color=GREEN):
    pygame.draw.circle(screen, color, center, r)
    x, y = center
    pygame.draw.lines(screen, (30, 40, 25), False,
                      [(x - r * 0.45, y), (x - r * 0.1, y + r * 0.4), (x + r * 0.5, y - r * 0.4)], 3)


# ====================================================================== rendu
class Assets:
    def __init__(self):
        self.f_title = load_font(72, bold=True)
        self.f_big = load_font(34, bold=True)
        self.f_med = load_font(24)
        self.f_med_b = load_font(24, bold=True)
        self.f_small = load_font(19)
        self.f_small_b = load_font(19, bold=True)
        self.f_tiny = load_font(15)
        self.f_tiny_b = load_font(15, bold=True)
        self.f_badge = load_font(12, bold=True)
        self.f_clock = load_font(40, bold=True)
        self.piece_font = load_piece_font(int(SQ * 0.82))
        self.pieces = {p: self._piece(p, SQ) for p in "KQRBNPkqrbnp"}
        self.pieces_small = {p: self._piece(p, 34) for p in "KQRBNPkqrbnp"}
        self.pieces_tiny = {p: self._piece(p, 26) for p in "QRBNPqrbnp"}
        self.board_surface = self._board()
        self.check_glow = self._glow((235, 60, 40))

    def _piece(self, p, size):
        font = self.piece_font if size == SQ else load_piece_font(int(size * 0.85))
        t = p.upper()
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        filled = GLYPH_FILLED[t]
        if p.isupper():
            body = font.render(filled, True, (250, 246, 236))
            line = font.render(GLYPH_OUTLINE[t], True, (25, 20, 15))
        else:
            body = font.render(filled, True, (28, 24, 22))
            line = font.render(GLYPH_OUTLINE[t], True, (8, 6, 5))
        shadow = font.render(filled, True, (0, 0, 0))
        shadow.set_alpha(70)
        r = body.get_rect(center=(size // 2, size // 2 + int(size * 0.02)))
        surf.blit(shadow, r.move(2, 3))
        surf.blit(body, r)
        surf.blit(line, r)
        return surf

    @staticmethod
    def _wood(color, size, rnd, vertical):
        surf = pygame.Surface((size, size))
        surf.fill(color)
        for _ in range(16):
            y0 = rnd.uniform(-4, size + 4)
            amp = rnd.uniform(0.8, 3.5)
            freq = rnd.uniform(0.02, 0.07)
            phase = rnd.uniform(0, 6.3)
            shade = rnd.choice((-1, 1)) * rnd.randint(4, 13)
            c = tuple(max(0, min(255, v + shade)) for v in color)
            pts = [(x, y0 + amp * math.sin(x * freq + phase)) for x in range(0, size + 5, 4)]
            if vertical:
                pts = [(y, x) for x, y in pts]
            pygame.draw.lines(surf, c, False, pts, rnd.choice((1, 1, 2)))
        return surf

    def _board(self):
        rnd = random.Random(7)
        surf = pygame.Surface((8 * SQ, 8 * SQ))
        for row in range(8):
            for col in range(8):
                light = (row + col) % 2 == 0
                tile = self._wood(LIGHT if light else DARK, SQ, rnd, vertical=(col % 2 == 1))
                surf.blit(tile, (col * SQ, row * SQ))
        return surf

    @staticmethod
    def _glow(color):
        s = pygame.Surface((SQ, SQ), pygame.SRCALPHA)
        for i in range(SQ // 2, 0, -1):
            a = int(200 * (1 - i / (SQ / 2)) ** 0.8)
            pygame.draw.circle(s, color + (a,), (SQ // 2, SQ // 2), i)
        return s


class Button:
    def __init__(self, rect, label, action, enabled=True, selected=False, font=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.enabled = enabled
        self.selected = selected
        self.font = font

    def draw(self, screen, assets):
        hover = self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())
        if not self.enabled:
            col = BTN_OFF
        elif self.selected:
            col = BTN_SEL
        else:
            col = BTN_HOVER if hover else BTN
        pygame.draw.rect(screen, (25, 15, 8), self.rect.move(0, 3), border_radius=8)
        pygame.draw.rect(screen, col, self.rect, border_radius=8)
        pygame.draw.rect(screen, GOLD if (hover or self.selected) else (150, 110, 70),
                         self.rect, 2, border_radius=8)
        font = self.font or assets.f_small_b
        txt = font.render(self.label, True, TEXT if self.enabled else (140, 120, 100))
        screen.blit(txt, txt.get_rect(center=self.rect.center))

    def handle(self, ev):
        if (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.enabled
                and self.rect.collidepoint(ev.pos)):
            self.action()
            return True
        return False


PSEUDO_MIN, PSEUDO_MAX = 3, 16
PSEUDO_CHANGE_COST = 100          # gold : changer de pseudo est payant (le premier choix est gratuit)


def pseudo_error(text):
    """Message d'erreur si le pseudo n'est pas valide, sinon None."""
    text = text.strip()
    if len(text) < PSEUDO_MIN:
        return "Ton pseudo doit faire au moins %d caractères." % PSEUDO_MIN
    if len(text) > PSEUDO_MAX:
        return "Ton pseudo doit faire au plus %d caractères." % PSEUDO_MAX
    return None


class TextField:
    """Champ de saisie simple (clic pour activer, clavier, retour arrière)."""

    def __init__(self, rect, text="", max_len=PSEUDO_MAX, placeholder="", allow_space=False, active=False):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.max_len = max_len
        self.placeholder = placeholder
        self.allow_space = allow_space
        self.active = active

    def _allowed(self, ch):
        return ch.isalnum() or ch in "_-." or (self.allow_space and ch == " ")

    def handle(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.active = self.rect.collidepoint(ev.pos)
            return self.active
        if not self.active:
            return False
        if ev.type == pygame.TEXTINPUT:
            for ch in ev.text:
                if len(self.text) < self.max_len and self._allowed(ch):
                    self.text += ch
            return True
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
            return True
        return False

    def draw(self, screen, assets, font=None):
        font = font or assets.f_med_b
        pygame.draw.rect(screen, (30, 19, 11), self.rect, border_radius=10)
        pygame.draw.rect(screen, GOLD if self.active else (120, 85, 52), self.rect, 2, border_radius=10)
        if self.text:
            t = font.render(self.text, True, TEXT)
        else:
            t = font.render(self.placeholder, True, (120, 100, 80))
        r = t.get_rect(midleft=(self.rect.x + 16, self.rect.centery))
        screen.blit(t, r)
        if self.active and int(time.time() * 2) % 2 == 0:
            x = r.right + 3 if self.text else self.rect.x + 16
            pygame.draw.line(screen, GOLD, (x, self.rect.centery - 14), (x, self.rect.centery + 14), 2)


class ChatField(TextField):
    """Champ du chat de partie : tous les caractères, Entrée pour envoyer."""

    def __init__(self, rect):
        super().__init__(rect, max_len=80, placeholder="Écris ici, Entrée pour envoyer", allow_space=True)

    def _allowed(self, ch):
        return ch.isprintable()

    def draw(self, screen, assets, font=None):
        font = assets.f_small
        pygame.draw.rect(screen, (30, 19, 11), self.rect, border_radius=8)
        pygame.draw.rect(screen, GOLD if self.active else (120, 85, 52), self.rect, 2, border_radius=8)
        room = self.rect.w - 24
        text = self.text
        while text and font.size(text)[0] > room:      # texte trop long : on montre la fin
            text = text[1:]
        t = font.render(text, True, TEXT) if text else font.render(self.placeholder, True, (120, 100, 80))
        r = t.get_rect(midleft=(self.rect.x + 10, self.rect.centery))
        screen.blit(t, r)
        if self.active and int(time.time() * 2) % 2 == 0:
            x = r.right + 2 if text else self.rect.x + 10
            pygame.draw.line(screen, GOLD, (x, self.rect.centery - 9), (x, self.rect.centery + 9), 2)


# ================================================================ échiquier
class BoardView:
    def __init__(self, app, board):
        self.app = app
        self.board = board
        self.flipped = False
        self.movable = set()        # couleurs que l'utilisateur peut déplacer
        self.on_move = None         # callback(move)
        self.marks = []
        self.hint = None
        self.flash = None           # (case, instant de fin)
        self.reset_selection()

    def reset_selection(self):
        self.selected = None
        self.targets = {}
        self.dragging = False
        self.promo = None

    def set_board(self, board):
        self.board = board
        self.reset_selection()
        self.hint = None
        self.flash = None

    # coordonnées
    def rect_of(self, s):
        f, r = s % 8, s // 8
        col, row = (7 - f, r) if self.flipped else (f, 7 - r)
        return pygame.Rect(BX + col * SQ, BY + row * SQ, SQ, SQ)

    def square_at(self, pos):
        x, y = pos[0] - BX, pos[1] - BY
        if not (0 <= x < 8 * SQ and 0 <= y < 8 * SQ):
            return None
        col, row = x // SQ, y // SQ
        return row * 8 + (7 - col) if self.flipped else (7 - row) * 8 + col

    def _can_move(self, s):
        p = self.board.board[s]
        if p is None:
            return False
        c = "w" if p.isupper() else "b"
        return c == self.board.turn and c in self.movable

    def _select(self, s):
        self.selected = s
        self.targets = {}
        for m in self.board.legal_moves():
            if m.frm == s:
                self.targets.setdefault(m.to, []).append(m)

    def _try_move(self, to):
        moves = self.targets.get(to)
        if not moves:
            return False
        if len(moves) > 1:  # promotion : on demande la pièce
            self.promo = moves
            self.dragging = False
            return True
        self._emit(moves[0])
        return True

    def _emit(self, m):
        self.reset_selection()
        self.hint = None
        if self.on_move:
            self.on_move(m)

    def wrong(self, s):
        self.flash = (s, time.time() + 0.6)

    def handle(self, ev):
        if self.promo:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for rect, m in self._promo_rects():
                    if rect.collidepoint(ev.pos):
                        self._emit(m)
                        return True
                self.reset_selection()
                return True
            return False
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            s = self.square_at(ev.pos)
            if s is None:
                return False
            if self.selected is not None and s in self.targets:
                self._try_move(s)
            elif self._can_move(s):
                self._select(s)
                self.dragging = True
            else:
                self.reset_selection()
            return True
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self.dragging:
            self.dragging = False
            s = self.square_at(ev.pos)
            if s is not None and s != self.selected and s in self.targets:
                self._try_move(s)
            return True
        return False

    def _promo_rects(self):
        to = self.promo[0].to
        base = self.rect_of(to)
        d = 1 if base.y < BY + 4 * SQ else -1
        order = "QRBN"
        res = []
        for i, pc in enumerate(order):
            m = next(mv for mv in self.promo if mv.promo == pc)
            res.append((base.move(0, d * i * SQ), m))
        return res

    def _overlay(self, screen, s, color):
        surf = pygame.Surface((SQ, SQ), pygame.SRCALPHA)
        surf.fill(color)
        screen.blit(surf, self.rect_of(s))

    def draw(self, screen):
        a = self.app.assets
        # cadre
        skin = equipped_skin(self.app.progress)
        draw_frame(screen, skin, pygame.Rect(BX - 30, BY - 30, 8 * SQ + 60, 8 * SQ + 60))
        # cases (la rotation à 180° garde une case claire en bas à droite)
        screen.blit(board_surface(skin["id"], 8 * SQ), (BX, BY))
        # coordonnées
        for i in range(8):
            f = 7 - i if self.flipped else i
            r = i if self.flipped else 7 - i
            t = a.f_tiny.render("abcdefgh"[f], True, skin["trim"])
            screen.blit(t, t.get_rect(center=(BX + i * SQ + SQ // 2, BY + 8 * SQ + 16)))
            t = a.f_tiny.render(str(r + 1), True, skin["trim"])
            screen.blit(t, t.get_rect(center=(BX - 16, BY + i * SQ + SQ // 2)))
        b = self.board
        lm = b.last_move
        if lm:
            self._overlay(screen, lm.frm, (235, 225, 90, 95))
            self._overlay(screen, lm.to, (235, 225, 90, 120))
        for s in self.marks:
            r = self.rect_of(s).inflate(-6, -6)
            pygame.draw.rect(screen, (70, 140, 220), r, 4, border_radius=6)
        if self.hint:
            for s in (self.hint.frm, self.hint.to):
                self._overlay(screen, s, (90, 200, 110, 120))
        if self.selected is not None:
            self._overlay(screen, self.selected, (120, 170, 90, 150))
        if self.flash and time.time() < self.flash[1]:
            self._overlay(screen, self.flash[0], (230, 60, 50, 150))
        if b.in_check():
            k = b.king_square(b.turn)
            if k is not None:
                screen.blit(a.check_glow, self.rect_of(k))
        # pièces
        mouse = pygame.mouse.get_pos()
        for s, p in enumerate(b.board):
            if p is None or (self.dragging and s == self.selected):
                continue
            screen.blit(a.pieces[p], self.rect_of(s))
        # coups possibles
        for to in self.targets:
            r = self.rect_of(to)
            surf = pygame.Surface((SQ, SQ), pygame.SRCALPHA)
            if b.board[to] is not None or (b.board[self.selected] in "Pp" and to == b.ep):
                pygame.draw.circle(surf, (40, 40, 30, 90), (SQ // 2, SQ // 2), SQ // 2 - 2, 6)
            else:
                pygame.draw.circle(surf, (40, 40, 30, 90), (SQ // 2, SQ // 2), SQ // 7)
            screen.blit(surf, r)
        if self.dragging and self.selected is not None:
            p = b.board[self.selected]
            screen.blit(a.pieces[p], a.pieces[p].get_rect(center=mouse))
        if self.promo:
            shade = pygame.Surface((8 * SQ, 8 * SQ), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 120))
            screen.blit(shade, (BX, BY))
            white = b.board[self.promo[0].frm].isupper()
            for rect, m in self._promo_rects():
                pygame.draw.rect(screen, (245, 235, 215), rect)
                pygame.draw.rect(screen, GOLD, rect, 3)
                pc = m.promo if white else m.promo.lower()
                screen.blit(a.pieces[pc], rect)


# ===================================================================== scènes
class Scene:
    def __init__(self, app):
        self.app = app
        self.buttons = []

    def handle(self, ev):
        for b in list(self.buttons):
            if b.handle(ev):
                return True
        return False

    def update(self, dt):
        pass

    def draw(self, screen):
        for b in self.buttons:
            b.draw(screen, self.app.assets)

    def panel(self, screen, rect, color=PANEL):
        rect = pygame.Rect(rect)
        pygame.draw.rect(screen, (22, 13, 7), rect.move(0, 4), border_radius=10)
        pygame.draw.rect(screen, color, rect, border_radius=10)
        pygame.draw.rect(screen, (120, 85, 52), rect, 2, border_radius=10)
        return rect


# ---------------------------------------------------------------- menu
TIPS = [
    "Contrôle le centre avec tes pions dès le début de la partie.",
    "Développe tes cavaliers et tes fous avant de sortir ta dame.",
    "Roque tôt pour mettre ton roi à l'abri.",
    "Avant chaque coup, demande-toi ce que menace ton adversaire.",
    "Une tour sur une colonne ouverte est souvent très forte.",
    "En finale, le roi devient une pièce d'attaque : active-le !",
    "Échecs, prises, menaces : regarde-les toujours en premier.",
    "Deux fous ensemble valent souvent plus qu'un fou et un cavalier.",
]


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        a = app.assets
        self.items = [
            ("Q", "Partie classée", "Bullet, blitz ou rapide contre la communauté",
             lambda: app.go(RankedScene(app)), True),
            ("N", "Contre l'ordinateur", "Trois niveaux, de débutant à avancé",
             lambda: app.go(SetupScene(app, "ai")), True),
            ("K", "Deux joueurs", "Sur le même écran, entre amis", lambda: app.go(SetupScene(app, "local")), True),
            ("B", "Problèmes", "Trouve le mat en 1, 2 ou 3 coups", lambda: app.go(PuzzleListScene(app)), True),
            ("P", "Leçons", "Apprends les règles et les tactiques", lambda: app.go(LessonListScene(app)), True),
            ("trophy", "Tournois", "16 joueurs, un tournoi toutes les 10 minutes",
             lambda: app.go(TournamentScene(app)), True),
            ("podium", "Classement", "Le top 10 des meilleurs joueurs",
             lambda: app.go(LeaderboardScene(app, back="menu")), True),
            ("R", "Jeu en ligne", "Bientôt disponible", None, False),
        ]
        self.cards = [pygame.Rect(600, 186 + i * 62, 460, 56) for i in range(len(self.items))]
        self.offsets = [0.0] * len(self.items)
        # cartes Elo (à gauche) : un clic lance le salon classé dans cette cadence
        self.elo_cards = [pygame.Rect(80, 196 + i * 150, 440, 134) for i in range(len(CATEGORIES))]
        self.elo_offsets = [0.0] * len(CATEGORIES)
        self.buttons = [            # sur le site, le pseudo se choisit seulement sur la page d'accueil
            *([] if plateforme.WEB else [Button((W - 152, 52, 92, 28), "Modifier",
                                                lambda: app.go(NameScene(app, first=False)), font=a.f_tiny_b)]),
            Button((80, H - 62, 140, 42), "Quitter", app.quit),
            Button((236, H - 62, 180, 42), "Boutique", lambda: app.go(ShopScene(app)), selected=True),
        ]
        self.tip = random.choice(TIPS)

    def draw_elo_cards(self, screen):
        a = self.app.assets
        prog = self.app.progress
        mouse = pygame.mouse.get_pos()
        for i, (rect, cat) in enumerate(zip(self.elo_cards, CATEGORIES)):
            info, st = CATEGORY_INFO[cat], prog["elo"][cat]
            hover = rect.collidepoint(mouse)
            self.elo_offsets[i] += ((6.0 if hover else 0.0) - self.elo_offsets[i]) * 0.25
            r = rect.move(int(self.elo_offsets[i]), 0)
            pygame.draw.rect(screen, (18, 10, 5), r.move(0, 5), border_radius=14)
            pygame.draw.rect(screen, PANEL_2 if hover else PANEL, r, border_radius=14)
            pygame.draw.rect(screen, GOLD if hover else (120, 85, 52), r, 2, border_radius=14)
            med = (r.x + 56, r.centery)
            pygame.draw.circle(screen, (36, 23, 14), med, 36)
            pygame.draw.circle(screen, GOLD, med, 36, 2)
            draw_cat_icon(screen, cat, med)
            screen.blit(a.f_med_b.render(info["name"], True, TEXT), (r.x + 112, r.y + 18))
            screen.blit(a.f_tiny.render(info["time"] + " par joueur", True, TEXT_DIM), (r.x + 112, r.y + 50))
            screen.blit(a.f_tiny.render("%d parties  ·  record %d" % (st["games"], st.get("peak", st["rating"])),
                                        True, TEXT_DIM), (r.x + 112, r.y + 92))
            val = a.f_title.render(str(st["rating"]), True, GOLD)
            if val.get_width() > 150:
                val = a.f_big.render(str(st["rating"]), True, GOLD)
            screen.blit(val, val.get_rect(midright=(r.right - 24, r.y + 58)))
            lab = a.f_tiny_b.render("Elo", True, TEXT_DIM)
            screen.blit(lab, lab.get_rect(midright=(r.right - 26, r.y + 112)))

    # --- interactions
    def handle(self, ev):
        if super().handle(ev):
            return True
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for rect, item in zip(self.cards, self.items):
                if rect.collidepoint(ev.pos) and item[4]:
                    item[3]()
                    return True
            for rect, cat in zip(self.elo_cards, CATEGORIES):
                if rect.collidepoint(ev.pos):
                    self.app.go(RankedScene(self.app, cat=cat))
                    return True
        return False

    def draw(self, screen):
        a = self.app.assets
        prog = self.app.progress
        # titre
        t = a.f_title.render("Échecs", True, GOLD)
        screen.blit(t, (80, 42))
        pygame.draw.line(screen, GOLD, (84, 128), (300, 128), 2)
        pygame.draw.circle(screen, GOLD, (310, 128), 4)
        sub = a.f_small.render("Joue, résous des problèmes et progresse", True, TEXT_DIM)
        screen.blit(sub, (84, 136))
        # solde de gold, en haut à gauche
        draw_gold_pill(screen, a, prog.get("gold", 0))
        # classements Elo
        screen.blit(a.f_small_b.render("Tes classements", True, TEXT), (84, 166))
        self.draw_elo_cards(screen)
        # carte profil
        card = self.panel(screen, (600, 40, 460, 130), PANEL_2)
        pseudo = prog.get("pseudo") or "Joueur"
        center = (card.x + 58, card.centery)
        pygame.draw.circle(screen, (20, 12, 6), (center[0], center[1] + 3), 38)
        pygame.draw.circle(screen, GOLD, center, 38)
        pygame.draw.circle(screen, (120, 82, 40), center, 38, 3)
        ini = a.f_big.render(pseudo[0].upper(), True, (50, 30, 15))
        screen.blit(ini, ini.get_rect(center=center))
        screen.blit(a.f_tiny.render("Bienvenue,", True, TEXT_DIM), (card.x + 112, card.y + 20))
        name = a.f_big.render(pseudo, True, TEXT)
        if name.get_width() > 230:
            name = a.f_med_b.render(pseudo, True, TEXT)
        screen.blit(name, (card.x + 112, card.y + 38))
        if is_creator(pseudo):
            draw_creator_badge(screen, a, card.x + 122 + name.get_width(), card.y + 38 + name.get_height() // 2)
        games = sum(prog["elo"][c]["games"] for c in CATEGORIES)
        info = "%d parties classées · %d/%d problèmes · %d/%d leçons" % (
            games, puzzles_solved(prog), len(PUZZLES),
            sum(1 for i in range(len(LESSONS)) if lesson_done(prog, i)), len(LESSONS))
        screen.blit(a.f_tiny.render(info, True, GOLD), (card.x + 112, card.y + 90))
        # cartes du menu
        mouse = pygame.mouse.get_pos()
        for i, (rect, (icon, title, desc, _, enabled)) in enumerate(zip(self.cards, self.items)):
            hover = enabled and rect.collidepoint(mouse)
            self.offsets[i] += ((8.0 if hover else 0.0) - self.offsets[i]) * 0.25
            r = rect.move(int(self.offsets[i]), 0)
            col = PANEL_2 if hover else PANEL
            if not enabled:
                col = (52, 36, 25)
            pygame.draw.rect(screen, (18, 10, 5), r.move(0, 4), border_radius=12)
            pygame.draw.rect(screen, col, r, border_radius=12)
            pygame.draw.rect(screen, GOLD if hover else (110, 78, 48), r, 2, border_radius=12)
            if hover:
                pygame.draw.rect(screen, GOLD, (r.x, r.y + 10, 5, r.h - 20), border_radius=3)
            med = (r.x + 40, r.centery)
            pygame.draw.circle(screen, (36, 23, 14), med, 25)
            pygame.draw.circle(screen, GOLD if enabled else (100, 80, 60), med, 25, 2)
            if icon == "trophy":
                draw_trophy(screen, med)
            elif icon == "podium":
                draw_podium(screen, med)
            else:
                img = a.pieces_small[icon if enabled else icon.lower()]
                screen.blit(img, img.get_rect(center=med))
            tc = TEXT if enabled else (130, 110, 90)
            screen.blit(a.f_med_b.render(title, True, tc), (r.x + 80, r.y + 4))
            screen.blit(a.f_tiny.render(desc, True, TEXT_DIM if enabled else (110, 95, 80)), (r.x + 81, r.y + 33))
            if enabled:
                ax, ay = r.right - 28, r.centery
                pygame.draw.lines(screen, GOLD if hover else TEXT_DIM, False,
                                  [(ax - 6, ay - 9), (ax + 3, ay), (ax - 6, ay + 9)], 3)
            else:
                badge = pygame.Rect(r.right - 98, r.centery - 13, 80, 26)
                pygame.draw.rect(screen, (90, 64, 40), badge, border_radius=13)
                bt = a.f_tiny_b.render("Bientôt", True, GOLD)
                screen.blit(bt, bt.get_rect(center=badge.center))
        # astuce
        tip = a.f_tiny.render("Astuce : " + self.tip, True, TEXT_DIM)
        screen.blit(tip, (600, H - 50))
        super().draw(screen)


# ---------------------------------------------------------------- boutique
SHOP_TABS = [("skins", "Skins de plateau"), ("anims", "Animations"), ("premium", "Premium"), ("gold", "Gold")]


RESERVED_COLOR = (186, 140, 255)


def draw_reserved_badge(screen, assets, rect):
    """Badge violet et or « RÉSERVÉ AU CRÉATEUR » en haut d'une carte de la boutique."""
    tag = assets.f_badge.render("RÉSERVÉ AU CRÉATEUR", True, (255, 246, 220))
    tr = pygame.Rect(0, 0, tag.get_width() + 14, tag.get_height() + 4)
    tr.midtop = (rect.centerx, rect.y + 4)
    pygame.draw.rect(screen, (96, 52, 160), tr, border_radius=tr.h // 2)
    pygame.draw.rect(screen, GOLD, tr, 1, border_radius=tr.h // 2)
    screen.blit(tag, tag.get_rect(center=tr.center))


class ShopScene(Scene):
    """Boutique à quatre onglets : skins et animations de victoire (payés en gold), Premium et gold
    (argent réel)."""

    def __init__(self, app, tab="skins"):
        super().__init__(app)
        self.tab = tab
        self.confirm = None        # skin en attente de confirmation d'achat
        self.message = None
        self.build()

    # ------------------------------------------------------------ construction
    def build(self):
        a = self.app.assets
        self.buttons = [Button((W - 150, 14, 130, 38), "Retour", lambda: self.app.go(MenuScene(self.app)),
                               font=a.f_small_b)]
        tw, tg = 200, 14
        tx0 = (W - (len(SHOP_TABS) * tw + (len(SHOP_TABS) - 1) * tg)) // 2
        for i, (tab, label) in enumerate(SHOP_TABS):
            self.buttons.append(Button((tx0 + i * (tw + tg), 70, tw, 42), label,
                                       lambda t=tab: self.set_tab(t), selected=self.tab == tab,
                                       font=a.f_small_b))
        getattr(self, "build_" + self.tab)()

    def set_tab(self, tab):
        self.tab = tab
        self.confirm = None
        self.message = None
        self.build()

    # ---- skins : 6 colonnes x 2 rangées
    def skin_cards(self):
        cw, ch, gap = 172, 266, 10
        x0 = (W - (6 * cw + 5 * gap)) // 2
        return [(pygame.Rect(x0 + (i % 6) * (cw + gap), 130 + (i // 6) * (ch + gap), cw, ch), skin)
                for i, skin in enumerate(SKINS)]

    def build_skins(self):
        a = self.app.assets
        prog = self.app.progress
        for rect, skin in self.skin_cards():
            r = pygame.Rect(rect.x + 12, rect.bottom - 44, rect.w - 24, 34)
            if prog["skin"] == skin["id"]:
                b = Button(r, "Équipé", lambda: None, enabled=False)
            elif skin["id"] in prog["skins"] and not (skin.get("creator_only") and not is_creator(prog.get("pseudo"))):
                b = Button(r, "Équiper", lambda s=skin: self.equip(s))
            elif skin.get("creator_only") and not is_creator(prog.get("pseudo")):
                b = Button(r, "Réservé", lambda: None, enabled=False)
            elif is_creator(prog.get("pseudo")):
                b = Button(r, "Obtenir (gratuit)", lambda s=skin: self.buy(s), selected=True)
            elif self.confirm == skin["id"]:
                b = Button(r, "Confirmer ?", lambda s=skin: self.buy(s), selected=True)
            else:
                b = Button(r, "Acheter", lambda s=skin: self.ask(s), selected=prog.get("gold", 0) >= skin["price"])
            b.font = a.f_small_b
            self.buttons.append(b)

    def ask(self, skin):
        gold = self.app.progress.get("gold", 0)
        if skin.get("creator_only") and not is_creator(self.app.progress.get("pseudo")):
            self.message = ("« %s » est réservé au créateur." % skin["name"], RESERVED_COLOR)
            self.confirm = None
        elif gold < skin["price"]:
            self.message = ("Il te manque %d gold pour « %s »." % (skin["price"] - gold, skin["name"]), RED)
            self.confirm = None
        else:
            self.confirm = skin["id"]
            self.message = ("Acheter « %s » pour %d gold ? Clique sur « Confirmer ? »." % (skin["name"], skin["price"]),
                            GOLD)
        self.build()

    def buy(self, skin):
        prog = self.app.progress
        price = 0 if is_creator(prog.get("pseudo")) else skin["price"]      # gratuit pour le créateur
        if prog.get("gold", 0) < price or skin["id"] in prog["skins"]:
            return
        if skin.get("creator_only") and not is_creator(prog.get("pseudo")):
            return
        prog["gold"] -= price
        prog["skins"] = sorted(set(prog["skins"]) | {skin["id"]})
        prog["skin"] = skin["id"]
        save_progress(prog)
        self.confirm = None
        self.message = ("« %s » acheté et équipé !" % skin["name"], GREEN)
        self.build()

    def equip(self, skin):
        self.app.progress["skin"] = skin["id"]
        save_progress(self.app.progress)
        self.confirm = None
        self.message = ("« %s » équipé." % skin["name"], GREEN)
        self.build()

    # ---- animations de victoire : 6 colonnes x 2 rangées
    def anim_cards(self):
        cw, ch, gap = 172, 272, 10
        x0 = (W - (6 * cw + 5 * gap)) // 2
        return [(pygame.Rect(x0 + (i % 6) * (cw + gap), 150 + (i // 6) * (ch + gap), cw, ch), an)
                for i, an in enumerate(ANIMATIONS)]

    def build_anims(self):
        a = self.app.assets
        prog = self.app.progress
        for rect, an in self.anim_cards():
            r = pygame.Rect(rect.x + 10, rect.bottom - 42, rect.w - 20, 32)
            if prog["anim"] == an["id"]:
                b = Button(r, "Équipée", lambda: None, enabled=False)
            elif an["id"] in prog["anims"] and not (an.get("creator_only") and not is_creator(prog.get("pseudo"))):
                b = Button(r, "Équiper", lambda x=an: self.equip_anim(x))
            elif an.get("creator_only") and not is_creator(prog.get("pseudo")):
                b = Button(r, "Réservé", lambda: None, enabled=False)
            elif is_creator(prog.get("pseudo")):
                b = Button(r, "Obtenir (gratuit)", lambda x=an: self.buy_anim(x), selected=True)
            elif self.confirm == an["id"]:
                b = Button(r, "Confirmer ?", lambda x=an: self.buy_anim(x), selected=True)
            else:
                b = Button(r, "Acheter", lambda x=an: self.ask(x), selected=prog.get("gold", 0) >= an["price"])
            b.font = a.f_small_b
            self.buttons.append(b)

    def buy_anim(self, an):
        prog = self.app.progress
        price = 0 if is_creator(prog.get("pseudo")) else an["price"]      # gratuit pour le créateur
        if prog.get("gold", 0) < price or an["id"] in prog["anims"]:
            return
        if an.get("creator_only") and not is_creator(prog.get("pseudo")):
            return
        prog["gold"] -= price
        prog["anims"] = sorted(set(prog["anims"]) | {an["id"]})
        prog["anim"] = an["id"]
        save_progress(prog)
        self.confirm = None
        self.message = ("« %s » achetée et équipée : elle se jouera à ta prochaine victoire !" % an["name"], GREEN)
        self.build()

    def equip_anim(self, an):
        self.app.progress["anim"] = an["id"]
        save_progress(self.app.progress)
        self.confirm = None
        self.message = ("Animation « %s » équipée." % an["name"], GREEN)
        self.build()

    # ---- premium : 5 abonnements
    def premium_cards(self):
        n = len(PREMIUM_TIERS)
        cw, gap = 204, 12
        x0 = (W - (n * cw + (n - 1) * gap)) // 2
        return [(pygame.Rect(x0 + i * (cw + gap), 162, cw, 556), t) for i, t in enumerate(PREMIUM_TIERS)]

    def build_premium(self):
        a = self.app.assets
        creator = is_creator(self.app.progress.get("pseudo"))
        for rect, tier in self.premium_cards():
            if creator:
                self.buttons.append(Button((rect.x + 14, rect.bottom - 64, rect.w - 28, 46),
                                           "Inclus (créateur)", lambda: None, enabled=False, font=a.f_small_b))
                continue
            self.buttons.append(Button((rect.x + 14, rect.bottom - 64, rect.w - 28, 46),
                                       "S'abonner", self.pay,
                                       selected=tier.get("popular", False), font=a.f_small_b))

    # ---- gold : 5 packs
    def gold_cards(self):
        cw, gap = 196, 14
        x0 = (W - (5 * cw + 4 * gap)) // 2
        return [(pygame.Rect(x0 + i * (cw + gap), 170, cw, 400), p) for i, p in enumerate(GOLD_PACKS)]

    def build_gold(self):
        a = self.app.assets
        creator = is_creator(self.app.progress.get("pseudo"))
        for rect, pack in self.gold_cards():
            if creator:
                self.buttons.append(Button((rect.x + 20, rect.bottom - 64, rect.w - 40, 44), "Gratuit",
                                           lambda p=pack: self.free_gold(p), selected=True, font=a.f_med_b))
                continue
            self.buttons.append(Button((rect.x + 20, rect.bottom - 64, rect.w - 40, 44), pack["price"], self.pay,
                                       selected=True, font=a.f_med_b))

    def free_gold(self, pack):
        """Le créateur reçoit les packs de gold gratuitement."""
        self.app.progress["gold"] = self.app.progress.get("gold", 0) + pack["gold"]
        save_progress(self.app.progress)
        self.message = ("+%d gold ajoutés (gratuit pour le créateur)." % pack["gold"], GREEN)

    def pay(self):
        """Achat en argent réel : pas encore branché (il faudra un prestataire de paiement)."""
        if not PAYMENT_AVAILABLE:
            self.message = (PAYMENT_MESSAGE, GOLD)

    # ------------------------------------------------------------ événements
    def handle(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self.app.go(MenuScene(self.app))
            return True
        if super().handle(ev):
            return True
        if ev.type == pygame.MOUSEBUTTONDOWN and self.confirm:   # clic ailleurs : on annule la confirmation
            self.confirm = None
            self.message = None
            self.build()
        return False

    # ------------------------------------------------------------ dessin
    def draw(self, screen):
        a = self.app.assets
        draw_gold_pill(screen, a, self.app.progress.get("gold", 0))
        t = a.f_big.render("Boutique", True, GOLD)
        screen.blit(t, t.get_rect(center=(W // 2, 34)))
        getattr(self, "draw_" + self.tab)(screen)
        if self.message:
            t = a.f_small_b.render(self.message[0], True, self.message[1])
            screen.blit(t, t.get_rect(center=(W // 2, H - 26)))
        super().draw(screen)

    def draw_skins(self, screen):
        a = self.app.assets
        prog = self.app.progress
        mouse = pygame.mouse.get_pos()
        for rect, skin in self.skin_cards():
            equipped = prog["skin"] == skin["id"]
            owned = skin["id"] in prog["skins"]
            prestige = skin.get("prestige")
            reserved = skin.get("creator_only")
            col = PANEL_2 if rect.collidepoint(mouse) else PANEL
            pygame.draw.rect(screen, (18, 10, 5), rect.move(0, 4), border_radius=12)
            pygame.draw.rect(screen, col, rect, border_radius=12)
            border = GOLD if equipped else (RESERVED_COLOR if reserved else
                                            (skin["trim"] if prestige else (120, 85, 52)))
            pygame.draw.rect(screen, border, rect, 3 if (equipped or prestige or reserved) else 2, border_radius=12)
            size = 128
            px, py = rect.centerx - size // 2, rect.y + 16
            frame = pygame.Rect(px - 6, py - 6, size + 12, size + 12)
            pygame.draw.rect(screen, skin["frame"], frame, border_radius=6)
            pygame.draw.rect(screen, skin["trim"], frame.inflate(-8, -8), 1)
            screen.blit(pygame.transform.smoothscale(board_surface(skin["id"], 8 * SQ), (size, size)), (px, py))
            sq = size // 8
            for p, (c, r) in (("k", (4, 0)), ("q", (3, 0)), ("p", (3, 1)), ("p", (4, 1)),
                              ("K", (4, 7)), ("Q", (3, 7)), ("P", (4, 6)), ("N", (5, 5))):
                screen.blit(pygame.transform.smoothscale(a.pieces[p], (sq, sq)), (px + c * sq, py + r * sq))
            if prestige:
                tag = a.f_badge.render("PRESTIGE", True, (40, 24, 8))
                tr = pygame.Rect(0, 0, tag.get_width() + 12, tag.get_height() + 4)
                tr.midtop = (rect.centerx, rect.y + 4)
                pygame.draw.rect(screen, skin["trim"], tr, border_radius=tr.h // 2)
                screen.blit(tag, tag.get_rect(center=tr.center))
            if reserved:
                draw_reserved_badge(screen, a, rect)
            name = a.f_small_b.render(skin["name"], True, TEXT)
            if name.get_width() > rect.w - 12:
                name = a.f_tiny_b.render(skin["name"], True, TEXT)
            screen.blit(name, name.get_rect(center=(rect.centerx, rect.y + 168)))
            if reserved and not (owned and is_creator(prog.get("pseudo"))):
                t = a.f_tiny_b.render("Réservé au créateur", True, RESERVED_COLOR)
                screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 196)))
            elif skin["price"] == 0:
                t = a.f_small_b.render("Gratuit", True, GREEN)
                screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 196)))
            elif owned:
                t = a.f_small_b.render("Possédé", True, GREEN)
                screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 196)))
            elif is_creator(prog.get("pseudo")):
                t = a.f_small_b.render("Gratuit (créateur)", True, GREEN)
                screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 196)))
            else:
                w = 28 + a.f_small_b.size("%d gold" % skin["price"])[0]
                draw_gold_amount(screen, a, rect.centerx - w // 2, rect.y + 196, skin["price"])

    def draw_premium(self, screen):
        a = self.app.assets
        sub = a.f_small.render("Abonnements d'un mois, sans engagement. Un skin et une animation offerts au premier achat de chaque pass.", True, TEXT_DIM)
        screen.blit(sub, sub.get_rect(center=(W // 2, 132)))
        for rect, tier in self.premium_cards():
            pygame.draw.rect(screen, (18, 10, 5), rect.move(0, 5), border_radius=16)
            pygame.draw.rect(screen, PANEL_2 if tier.get("popular") else PANEL, rect, border_radius=16)
            pygame.draw.rect(screen, tier["color"], rect, 3, border_radius=16)
            if tier.get("popular"):
                tag = a.f_tiny_b.render("LE PLUS POPULAIRE", True, (40, 24, 8))
                tr = pygame.Rect(0, 0, tag.get_width() + 20, tag.get_height() + 8)
                tr.midtop = (rect.centerx, rect.y - 12)
                pygame.draw.rect(screen, GOLD, tr, border_radius=tr.h // 2)
                screen.blit(tag, tag.get_rect(center=tr.center))
            # couronne
            cx, cy = rect.centerx, rect.y + 50
            pts = [(cx - 30, cy + 18), (cx - 30, cy - 14), (cx - 15, cy + 2), (cx, cy - 22), (cx + 15, cy + 2),
                   (cx + 30, cy - 14), (cx + 30, cy + 18)]
            pygame.draw.polygon(screen, tier["color"], pts)
            t = a.f_tiny_b.render("PREMIUM", True, TEXT_DIM)
            screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 90)))
            t = a.f_med_b.render(tier["short"], True, TEXT)
            screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 115)))
            t = a.f_big.render(tier["price"], True, tier["color"])
            screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 164)))
            t2 = a.f_small.render("par mois", True, TEXT_DIM)
            screen.blit(t2, t2.get_rect(center=(rect.centerx, rect.y + 196)))
            y = rect.y + 218
            for perk in tier["perks"]:
                draw_check(screen, (rect.x + 24, y + 10), r=7)
                for k, line in enumerate(wrap(perk, a.f_small, rect.w - 56)):
                    screen.blit(a.f_small.render(line, True, TEXT), (rect.x + 40, y + k * 21))
                    last = k
                y += 21 * (last + 1) + 5
            self.draw_gift(screen, rect, tier)

    def draw_anims(self, screen):
        a = self.app.assets
        prog = self.app.progress
        sub = a.f_small.render("Elles se jouent sur l'échiquier quand tu gagnes une partie.", True, TEXT_DIM)
        screen.blit(sub, sub.get_rect(center=(W // 2, 132)))
        mouse = pygame.mouse.get_pos()
        now = pygame.time.get_ticks() / 1000.0
        board = board_surface(equipped_skin(prog)["id"], 8 * SQ)
        for i, (rect, an) in enumerate(self.anim_cards()):
            equipped = prog["anim"] == an["id"]
            owned = an["id"] in prog["anims"]
            prestige = an.get("prestige")
            reserved = an.get("creator_only")
            hover = rect.collidepoint(mouse)
            pygame.draw.rect(screen, (18, 10, 5), rect.move(0, 4), border_radius=12)
            pygame.draw.rect(screen, PANEL_2 if hover else PANEL, rect, border_radius=12)
            border = GOLD if equipped else (RESERVED_COLOR if reserved else
                                            ((232, 190, 70) if prestige else (120, 85, 52)))
            pygame.draw.rect(screen, border, rect, 3 if (equipped or prestige or reserved) else 2, border_radius=12)
            # aperçu animé sur un mini plateau (ton skin équipé), en boucle
            size = 110
            prev = pygame.Rect(rect.centerx - size // 2, rect.y + 14, size, size)
            pygame.draw.rect(screen, (20, 12, 6), prev.inflate(6, 6), border_radius=4)
            screen.blit(pygame.transform.smoothscale(board, prev.size), prev)
            animations.draw(screen, an["id"], prev, (now + i * 0.37) % (animations.duration(an["id"]) + 0.8))
            if prestige:
                tag = a.f_badge.render("PRESTIGE", True, (40, 24, 8))
                tr = pygame.Rect(0, 0, tag.get_width() + 12, tag.get_height() + 4)
                tr.midtop = (rect.centerx, rect.y + 4)
                pygame.draw.rect(screen, (232, 190, 70), tr, border_radius=tr.h // 2)
                screen.blit(tag, tag.get_rect(center=tr.center))
            if reserved:
                draw_reserved_badge(screen, a, rect)
            name = a.f_small_b.render(an["name"], True, TEXT)
            if name.get_width() > rect.w - 12:
                name = a.f_tiny_b.render(an["name"], True, TEXT)
            screen.blit(name, name.get_rect(center=(rect.centerx, rect.y + 140)))
            for k, line in enumerate(wrap(an["desc"], a.f_tiny, rect.w - 18)[:2]):
                t = a.f_tiny.render(line, True, TEXT_DIM)
                screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 161 + k * 16)))
            py = rect.bottom - 54
            if reserved and not (owned and is_creator(prog.get("pseudo"))):
                t = a.f_tiny_b.render("Réservée au créateur", True, RESERVED_COLOR)
                screen.blit(t, t.get_rect(center=(rect.centerx, py)))
            elif an["price"] == 0:
                t = a.f_small_b.render("Gratuite", True, GREEN)
                screen.blit(t, t.get_rect(center=(rect.centerx, py)))
            elif owned:
                t = a.f_small_b.render("Possédée", True, GREEN)
                screen.blit(t, t.get_rect(center=(rect.centerx, py)))
            elif is_creator(prog.get("pseudo")):
                t = a.f_small_b.render("Gratuite (créateur)", True, GREEN)
                screen.blit(t, t.get_rect(center=(rect.centerx, py)))
            else:
                w = 28 + a.f_small_b.size("%d gold" % an["price"])[0]
                draw_gold_amount(screen, a, rect.centerx - w // 2, py - 10, an["price"])

    def draw_gift(self, screen, rect, tier):
        """Encadré « offerts » au-dessus du bouton : aperçu du skin, son nom et l'animation offerte."""
        a = self.app.assets
        skin = SKIN_BY_ID[tier["gift_skin"]]
        anim = ANIM_BY_ID[tier["gift_anim"]]
        done = tier["id"] in self.app.progress.get("premium_gifts", [])
        box = pygame.Rect(rect.x + 10, rect.bottom - 128, rect.w - 20, 58)
        pygame.draw.rect(screen, (30, 20, 12), box, border_radius=10)
        pygame.draw.rect(screen, skin["trim"], box, 1, border_radius=10)
        thumb = pygame.Rect(box.x + 7, box.y + 8, 42, 42)
        pygame.draw.rect(screen, skin["frame"], thumb.inflate(4, 4), border_radius=3)
        screen.blit(pygame.transform.smoothscale(board_surface(skin["id"], 8 * SQ), thumb.size), thumb)
        animations.draw(screen, anim["id"], thumb, (pygame.time.get_ticks() / 1000.0) % (animations.DURATION + 0.8))
        x = thumb.right + 8
        top = a.f_tiny_b.render("DÉJÀ REÇUS" if done else "OFFERTS", True, TEXT_DIM if done else GREEN)
        screen.blit(top, (x, box.y + 4))
        room = box.right - x - 4
        for k, txt in enumerate((skin["name"], "+ " + anim["name"])):
            t = a.f_tiny_b.render(txt, True, TEXT)
            if t.get_width() > room:
                t = a.f_tiny.render(txt, True, TEXT)
            if t.get_width() > room:
                t = pygame.transform.smoothscale(t, (room, t.get_height()))
            screen.blit(t, (x, box.y + 21 + k * 17))

    def draw_gold(self, screen):
        a = self.app.assets
        sub = a.f_small.render("Achète des gold pour débloquer les skins plus vite.", True, TEXT_DIM)
        screen.blit(sub, sub.get_rect(center=(W // 2, 140)))
        for i, (rect, pack) in enumerate(self.gold_cards()):
            pygame.draw.rect(screen, (18, 10, 5), rect.move(0, 5), border_radius=14)
            pygame.draw.rect(screen, PANEL, rect, border_radius=14)
            pygame.draw.rect(screen, GOLD if i == len(GOLD_PACKS) - 1 else (120, 85, 52), rect, 2, border_radius=14)
            # pile de pièces : plus haute pour les gros packs
            n = 1 + i * 2
            for k in range(n):
                col, layer = k % 3, k // 3
                draw_coin(screen, (rect.centerx - 22 + col * 22, rect.y + 120 - layer * 14 - (col == 1) * 6), r=18)
            t = a.f_big.render("%d" % pack["gold"], True, GOLD)
            screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 200)))
            t = a.f_small.render("gold", True, TEXT_DIM)
            screen.blit(t, t.get_rect(center=(rect.centerx, rect.y + 236)))
            if pack["bonus"]:
                tag = a.f_small_b.render(pack["bonus"] + " offerts", True, (40, 24, 8))
                tr = pygame.Rect(0, 0, tag.get_width() + 18, tag.get_height() + 8)
                tr.center = (rect.centerx, rect.y + 278)
                pygame.draw.rect(screen, GREEN, tr, border_radius=tr.h // 2)
                screen.blit(tag, tag.get_rect(center=tr.center))


# ---------------------------------------------------------------- pseudo
class NameScene(Scene):
    """Choix du pseudo : obligatoire au premier lancement, modifiable ensuite."""

    def __init__(self, app, first=True):
        super().__init__(app)
        self.first = first
        self.field = TextField((W // 2 - 220, 380, 440, 60), app.progress.get("pseudo") or "",
                               placeholder="Ton pseudo", active=True)
        self.error = None
        a = app.assets
        if first:
            self.buttons = [Button((W // 2 - 110, 520, 220, 54), "C'est parti !", self.validate,
                                   selected=True, font=a.f_med_b)]
        else:
            self.buttons = [
                Button((W // 2 - 270, 530, 220, 54), "Annuler", lambda: app.go(MenuScene(app)), font=a.f_med_b),
                Button((W // 2 - 30, 530, 300, 54),
                       "Changer (gratuit)" if is_creator(app.progress.get("pseudo"))
                       else "Payer %d gold et changer" % PSEUDO_CHANGE_COST,
                       self.validate, selected=True, font=a.f_small_b),
            ]

    def validate(self):
        self.error = pseudo_error(self.field.text)
        if self.error:
            return
        if self.field.text.strip().lower() in taken_names(self.app.progress, include_me=False):
            self.error = ("Ce pseudo est réservé au créateur du jeu." if is_creator(self.field.text)
                          else "Ce pseudo est déjà pris par un autre joueur.")
            return
        prog = self.app.progress
        new = self.field.text.strip()
        if not self.first and new != prog.get("pseudo") and not is_creator(prog.get("pseudo")):
            if prog.get("gold", 0) < PSEUDO_CHANGE_COST:
                self.error = "Il te faut %d gold pour changer de pseudo (tu en as %d)." % (
                    PSEUDO_CHANGE_COST, prog.get("gold", 0))
                return
            prog["gold"] -= PSEUDO_CHANGE_COST
        prog["pseudo"] = new
        save_progress(prog)
        self.app.go(MenuScene(self.app))

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.validate()
            return True
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE and not self.first:
            self.app.go(MenuScene(self.app))
            return True
        if self.field.handle(ev):
            self.error = None
            return True
        return super().handle(ev)

    def draw(self, screen):
        a = self.app.assets
        box = self.panel(screen, (W // 2 - 300, 130, 600, 500))
        row = "RNBQKBNR"
        for i, p in enumerate(row):
            img = a.pieces_small[p if i % 2 == 0 else p.lower()]
            screen.blit(img, (W // 2 - 4 * 42 + i * 42 + 4, 158))
        title = "Bienvenue !" if self.first else "Changer de pseudo"
        t = a.f_big.render(title, True, GOLD)
        screen.blit(t, t.get_rect(center=(W // 2, 245)))
        if not self.first:
            draw_gold_pill(screen, a, self.app.progress.get("gold", 0))
        if self.first:
            msg = "Avant de commencer, choisis le pseudo qui sera affiché pendant tes parties."
        elif is_creator(self.app.progress.get("pseudo")):
            msg = "Pour le créateur, changer de pseudo est gratuit."
        else:
            msg = ("Changer de pseudo coûte %d gold. Ton nouveau pseudo sera affiché pendant tes parties."
                   % PSEUDO_CHANGE_COST)
        for i, line in enumerate(wrap(msg, a.f_small, 480)):
            t = a.f_small.render(line, True, TEXT)
            screen.blit(t, t.get_rect(center=(W // 2, 296 + i * 26)))
        self.field.draw(screen, a)
        if self.error:
            t = a.f_small_b.render(self.error, True, RED)
        elif (not self.first and is_creator(self.app.progress.get("pseudo"))
              and not is_creator(self.field.text)):
            t = a.f_small_b.render("Attention : avec un autre pseudo, tu perds le badge CRÉATEUR.", True, GOLD)
        else:
            t = a.f_tiny.render("%d à %d caractères : lettres, chiffres, _ - ." % (PSEUDO_MIN, PSEUDO_MAX),
                                True, TEXT_DIM)
        screen.blit(t, t.get_rect(center=(W // 2, 468)))
        super().draw(screen)


# ---------------------------------------------------------------- réglages
class SetupScene(Scene):
    def __init__(self, app, mode):
        super().__init__(app)
        self.mode = mode
        self.color = 0           # 0 blancs, 1 noirs, 2 hasard
        self.level = 1
        self.tc = 0
        self.fields = []
        if mode == "local":
            self.fields = [
                TextField((260, 234, 300, 50), app.progress.get("pseudo") or "Joueur 1",
                          placeholder="Joueur 1", allow_space=True),
                TextField((580, 234, 300, 50), "Invité", placeholder="Joueur 2", allow_space=True),
            ]
        self.error = None
        self.build()

    def build(self):
        a = self.app.assets
        self.buttons = []
        y = 200
        self.labels = []
        if self.mode == "local":
            self.labels.append(("Noms des joueurs  (Blancs  /  Noirs)", y))
            y += 120
        if self.mode == "ai":
            self.labels.append(("Ta couleur", y))
            for i, name in enumerate(["Blancs", "Noirs", "Au hasard"]):
                self.buttons.append(Button((260 + i * 210, y + 34, 190, 46), name,
                                           lambda i=i: self.set("color", i), selected=self.color == i))
            y += 120
            self.labels.append(("Niveau de l'ordinateur", y))
            for i, name in enumerate(LEVELS):
                self.buttons.append(Button((260 + i * 210, y + 34, 190, 46), name,
                                           lambda i=i: self.set("level", i), selected=self.level == i))
            y += 120
        self.labels.append(("Cadence (pendule)", y))
        for i, (name, _) in enumerate(TIME_CONTROLS):
            col, row = i % 3, i // 3
            self.buttons.append(Button((260 + col * 210, y + 34 + row * 58, 190, 46), name,
                                       lambda i=i: self.set("tc", i), selected=self.tc == i))
        y += 180
        self.buttons.append(Button((W // 2 - 210, y + 20, 200, 54), "Retour",
                                   lambda: self.app.go(MenuScene(self.app)), font=a.f_med_b))
        self.buttons.append(Button((W // 2 + 10, y + 20, 200, 54), "Commencer", self.start,
                                   selected=True, font=a.f_med_b))

    def set(self, attr, v):
        setattr(self, attr, v)
        self.build()

    def start(self):
        tc = TIME_CONTROLS[self.tc][1]
        if self.mode == "ai":
            human = ["w", "b", random.choice("wb")][self.color]
            level = list(LEVELS)[self.level]
            self.app.go(GameScene(self.app, "ai", tc, human=human, level=level))
        else:
            names = [f.text.strip() for f in self.fields]
            for n in names:
                if pseudo_error(n):
                    self.error = "Chaque joueur doit avoir un nom de %d à %d caractères." % (PSEUDO_MIN, PSEUDO_MAX)
                    return
            if names[0].lower() == names[1].lower():
                self.error = "Les deux joueurs doivent avoir des noms différents."
                return
            community = taken_names(self.app.progress, include_me=False)
            for n in names:
                if n.lower() in community:
                    self.error = "« %s » est déjà le pseudo d'un autre joueur." % n
                    return
            self.app.go(GameScene(self.app, "local", tc, names={"w": names[0], "b": names[1]}))

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self.app.go(MenuScene(self.app))
            return True
        for f in self.fields:
            if f.handle(ev):
                self.error = None
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    for other_f in self.fields:
                        other_f.active = other_f is f
                return True
        return super().handle(ev)

    def draw(self, screen):
        a = self.app.assets
        title = "Partie contre l'ordinateur" if self.mode == "ai" else "Partie à deux joueurs"
        t = a.f_big.render(title, True, GOLD)
        screen.blit(t, t.get_rect(center=(W // 2, 110)))
        for label, y in self.labels:
            screen.blit(a.f_med_b.render(label, True, TEXT), (260, y))
        for f in self.fields:
            f.draw(screen, a, a.f_small_b)
        if self.error:
            t = a.f_small_b.render(self.error, True, RED)
            screen.blit(t, t.get_rect(center=(W // 2, H - 40)))
        super().draw(screen)


# ---------------------------------------------------------------- partie
class GameScene(Scene):
    def __init__(self, app, mode, tc, human="w", level="Intermédiaire", bot=None, names=None, tournament=None,
                 tiebreak=False):
        super().__init__(app)
        self.tournament = tournament         # match de tournoi (sinon None)
        self.tiebreak = tiebreak             # départage de tournoi (30 s) : ne compte pas pour l'Elo
        self.names = names or {"w": "Blancs", "b": "Noirs"}
        self.mode, self.tc, self.human, self.level = mode, tc, human, level
        self.bot = bot                       # adversaire classé (mode "ranked")
        self.cat = getattr(bot, "category", "rapide")
        self.vs_bot = mode in ("ai", "ranked")
        self.view = BoardView(app, Board())
        self.view.on_move = self.user_move
        self.new_game()

    # --- état
    def new_game(self):
        self.board = Board()
        self.view.set_board(self.board)
        self.view.flipped = self.vs_bot and self.human == "b"
        self.history = []
        self.result = None
        self.win_anim = None                 # (animation de victoire, instant de départ)
        self.clock = {"w": self.tc[0], "b": self.tc[0]} if self.tc else None
        self.ai_token = getattr(self, "ai_token", 0) + 1
        self.ai_result = None
        self.ai_thinking = False
        self.confirm_resign = False
        self.scroll = 0
        self.elo_change = None
        self.chat = []                       # [(auteur ou None pour un message système, texte)]
        self.chat_field = ChatField((PX, CHAT_Y + CHAT_H + 6, PW, 34)) if self.mode == "ranked" else None
        self.bot_offer = False               # le bot propose la nulle
        self.draw_pending = False            # le joueur a proposé la nulle, on attend la réponse
        self.draw_block_until = 0            # pas de nouvelle proposition avant ce nombre de demi-coups
        self.draw_token = getattr(self, "draw_token", 0) + 1
        self.draw_answer = None
        self.notice = None                   # (texte, instant de fin)
        self.pending_chat = []               # [(instant, auteur, texte)]
        if self.bot:
            hello = self.bot.greeting()
            if hello:
                self.pending_chat.append((time.time() + random.uniform(1.0, 4.0), self.bot.name, hello))
        self.update_movable()
        self.build_buttons()

    def build_buttons(self):
        a = self.app.assets
        x, y = PX, 528
        bw = (PW - 10) // 2
        self.buttons = [
            Button((x, y, bw, 40), "Retourner", self.flip),
            Button((x + bw + 10, y, bw, 40), "Confirmer ?" if self.confirm_resign else "Abandonner",
                   self.resign, enabled=self.result is None),
            Button((x, y + 48, bw, 40), "Nouvelle partie", self.new_game),
            Button((x + bw + 10, y + 48, bw, 40), "Menu", lambda: self.app.go(MenuScene(self.app))),
        ]
        if self.mode == "ranked" and self.tournament is not None:
            done = self.result is not None
            self.buttons[2] = Button((x, y + 48, PW, 40), "Continuer le tournoi",
                                     lambda: self.app.go(TournamentScene(self.app)), enabled=done, selected=done)
            del self.buttons[3]
        elif self.mode == "ranked":
            done = self.result is not None
            self.buttons[2] = Button((x, y + 48, bw, 40), "Nouvel adversaire",
                                     lambda: self.app.go(RankedScene(self.app, auto_search=True, cat=self.cat)),
                                     enabled=done,
                                     selected=done)
            self.buttons[3] = Button((x + bw + 10, y + 48, bw, 40), "Menu",
                                     lambda: self.app.go(MenuScene(self.app)), enabled=done)
        if self.vs_bot and self.result is None:
            if self.bot_offer:
                self.buttons.append(Button((x, y - 48, bw, 40), "Accepter la nulle", self.agree_draw,
                                           selected=True))
                self.buttons.append(Button((x + bw + 10, y - 48, bw, 40), "Refuser", self.decline_draw))
            else:
                can = not self.draw_pending and len(self.history) >= self.draw_block_until
                label = "Nulle proposée…" if self.draw_pending else "Proposer nulle"
                self.buttons.append(Button((x, y - 48, PW, 40), label, self.offer_draw, enabled=can))
        if self.mode == "local":
            self.buttons[0] = Button((x, y, bw, 40), "Nulle", self.agree_draw, enabled=self.result is None)
            if self.result is None or len(self.board.stack) < 2:
                self.buttons.append(Button((x, y - 48, PW, 40), "Retourner l'échiquier", self.flip))
            else:
                self.buttons[0] = Button((x, y, bw, 40), "Retourner", self.flip)
        if self.result is not None and len(self.board.stack) >= 2:
            left = reviews_left(self.app.progress)
            done = getattr(self, "review_cache", None) is not None
            if done or left is None:
                label = "Bilan de la partie"
            elif left > 0:
                label = "Bilan de la partie (%d restant%s)" % (left, "s" if left > 1 else "")
            else:
                label = "Plus de bilan aujourd'hui"
            self.buttons.append(Button((x, y - 48, PW, 40), label, self.open_review,
                                       enabled=done or left is None or left > 0, selected=True))
        for b in self.buttons:
            b.font = a.f_small_b

    def open_review(self):
        """Ouvre le bilan de la partie (compté une seule fois par partie dans la limite du jour)."""
        prog = self.app.progress
        if getattr(self, "review_cache", None) is None:
            left = reviews_left(prog)
            if left is not None and left <= 0:
                return
            daily(prog)["reviews"] += 1
            save_progress(prog)
            self.review_cache = {}
        ucis = [e[0].uci() for e in self.board.stack]
        human = self.human if self.vs_bot else None
        names = {c: self.player_label(c) for c in "wb"}
        text, winner = self.result
        if winner is None:
            res = "Partie nulle"
        elif human is None:
            res = "Victoire de %s" % names[winner]
        else:
            res = "Victoire" if winner == human else "Défaite"
        colors = {"GOLD": GOLD, "TEXT": TEXT, "TEXT_DIM": TEXT_DIM, "PANEL": PANEL, "PANEL_2": PANEL_2,
                  "BTN_SEL": BTN_SEL}
        self.build_buttons()
        self.app.go(bilan.ReviewScene(self.app, self, ucis, human, names, res, cache=self.review_cache,
                                      button_cls=Button, colors=colors))

    def update_movable(self):
        if self.result:
            self.view.movable = set()
        elif self.vs_bot:
            self.view.movable = {self.human}
        else:
            self.view.movable = {"w", "b"}

    # --- actions
    def flip(self):
        self.view.flipped = not self.view.flipped

    def resign(self):
        if not self.confirm_resign:
            self.confirm_resign = True
            self.build_buttons()
            return
        loser = self.human if self.vs_bot else self.board.turn
        if self.mode == "local":
            who = "%s abandonne." % self.names[loser]
        else:
            who = "Tu abandonnes." if self.mode == "ranked" else "%s abandonnent." % color_name(loser)
        self.finish(who, other(loser))

    def agree_draw(self):
        self.bot_offer = False
        self.finish("Nulle par accord mutuel.", None)

    def say(self, text, who=None):
        self.chat.append((who, text))
        self.notice = (text, time.time() + 4)

    def opponent_name(self):
        return self.bot.name if self.bot else "L'ordinateur"

    def decline_draw(self):
        self.bot_offer = False
        self.say("Tu refuses la nulle.")
        self.build_buttons()

    def offer_draw(self):
        if self.result or self.draw_pending or not self.vs_bot:
            return
        self.draw_pending = True
        self.say("Tu proposes la nulle.")
        self.draw_token += 1
        token = self.draw_token
        snapshot = self.board.copy()
        bot_color = other(self.human)
        bot_clock = self.clock[bot_color] if self.clock else None
        human_clock = self.clock[self.human] if self.clock else None
        bot, level = self.bot, self.level
        started = time.time()

        def fini(res):
            self.draw_answer = (token, res if bot else (res[0], res[1], None), started)

        rating = bot.rating if bot else LEVEL_RATING.get(level, 1000)
        plateforme.en_arriere_plan(draw_response, (snapshot, rating, bot_color, bot_clock, human_clock), fini)
        self.build_buttons()

    def _process_draw_answer(self):
        if not self.draw_answer:
            return
        token, (accept, delay, msg), started = self.draw_answer
        if token != self.draw_token:
            self.draw_answer = None
            return
        if time.time() - started < delay:
            return
        self.draw_answer = None
        self.draw_pending = False
        if msg and self.bot:
            self.chat.append((self.bot.name, msg))
        if accept:
            self.say("%s accepte la nulle." % self.opponent_name())
            self.finish("Nulle par accord mutuel.", None)
        else:
            self.say("%s refuse la nulle." % self.opponent_name())
            self.draw_block_until = len(self.history) + 1    # nouvelle proposition possible au coup suivant
            self.build_buttons()

    def finish(self, text, winner):
        self.result = (text, winner)
        self.bot_offer = False
        self.draw_pending = False
        self.confirm_resign = False
        self.ai_token += 1
        self.ai_thinking = False
        if self.mode == "ranked" and self.elo_change is None:
            self.apply_rating(winner)
            bot_color = other(self.human)
            res = "draw" if winner is None else ("win" if winner == bot_color else "loss")
            if "abandonne" in text and winner == self.human:
                res = "resign"
            msg = self.bot.farewell(res)
            if msg:
                self.pending_chat.append((time.time() + random.uniform(0.8, 3.0), self.bot.name, msg))
        if winner is not None:
            # l'animation du gagnant se joue pour les deux joueurs : si l'adversaire gagne,
            # tu vois SON animation de victoire
            if self.mode == "local" or winner == self.human:
                owner = None
                anim = equipped_anim(self.app.progress)
            else:
                owner = self.bot.name if self.mode == "ranked" else "L'ordinateur"
                anim = opponent_anim(owner, self.bot.rating if self.mode == "ranked" else
                                     LEVEL_RATING.get(self.level, 1000))
            self.win_anim = (anim, time.time(), owner)
        self.update_movable()
        self.build_buttons()

    def _tournament_report(self, score):
        t = self.tournament
        t.report({1.0: "win", 0.5: "draw", 0.0: "loss"}[score])
        if t.prize is not None and not getattr(t, "awarded", False):
            t.awarded = True
            self.app.progress["gold"] = self.app.progress.get("gold", 0) + t.prize

    def apply_rating(self, winner):
        elo = self.app.progress["elo"][self.cat]
        score = 0.5 if winner is None else (1.0 if winner == self.human else 0.0)
        if self.tournament is not None and self.tiebreak:
            self.gold_won = 0                # départage : pas d'Elo, seulement la qualification
            self._tournament_report(score)
            save_progress(self.app.progress)
            return
        before = elo["rating"]
        delta = rating_change(before, self.bot.rating, score, elo["games"])
        elo["rating"] = max(MIN_RATING, before + delta)
        elo["peak"] = max(elo.get("peak", before), elo["rating"])
        elo["games"] += 1
        key = {1.0: "wins", 0.5: "draws", 0.0: "losses"}[score]
        elo[key] += 1
        elo["history"].append({
            "opponent": self.bot.name, "country": self.bot.country, "opp_rating": self.bot.rating,
            "result": {1.0: "Victoire", 0.5: "Nulle", 0.0: "Défaite"}[score],
            "delta": elo["rating"] - before, "date": time.strftime("%d/%m/%Y"),
        })
        elo["history"] = elo["history"][-50:]
        if self.bot.record is not None:                    # l'adversaire gagne / perd aussi des points
            record_result(self.bot.record, self.cat, before, 1 - score)
        self.gold_won = int(round(gold_reward(self.cat, score) * gold_multiplier(premium_tier(self.app.progress))))
        if self.tournament is not None:
            self.gold_won = 0                # en tournoi, on gagne des gold selon la place finale
            self._tournament_report(score)
        self.app.progress["gold"] = self.app.progress.get("gold", 0) + self.gold_won
        elo["history"][-1]["gold"] = self.gold_won
        save_progress(self.app.progress)
        self.elo_change = (before, elo["rating"])

    def on_exit(self):
        """Fermeture de la fenêtre en pleine partie classée : compte comme un abandon."""
        if self.mode == "ranked" and self.result is None and len(self.history) >= 2:
            self.finish("Tu as quitté la partie.", other(self.human))

    def play(self, m):
        mover = self.board.turn
        self.history.append(self.board.san(m))
        self.board.push(m)
        self.view.reset_selection()
        if self.clock and len(self.history) > 1:
            self.clock[mover] += self.tc[1]
        self.scroll = 10 ** 6
        if self.confirm_resign:
            self.confirm_resign = False
            self.build_buttons()
        out = self.board.outcome()
        if out:
            reason, winner = out
            if reason == "mat":
                self.finish("Échec et mat !", winner)
            elif reason == "pat":
                self.finish("Pat : partie nulle.", None)
            else:
                self.finish("Partie nulle (%s)." % reason, None)

    def user_move(self, m):
        if self.result is None:
            if self.bot_offer:
                self.bot_offer = False
                self.say("Tu continues la partie.")
            self.play(m)
            self.build_buttons()

    def start_ai(self):
        self.ai_token += 1
        token = self.ai_token
        snapshot = self.board.copy()
        level = self.level
        self.ai_thinking = True
        self.ai_started = time.time()
        bot = self.bot
        bot_color = snapshot.turn
        clock_left = self.clock[bot_color] if self.clock else None
        inc = self.tc[1] if self.tc else 0
        opp_clock = self.clock[self.human] if self.clock else None
        base_time = self.tc[0] if self.tc else 600

        def fini(res):
            if bot:
                decision, memoire = res
                bot.__dict__.update(memoire)
            else:
                decision = {"move": res, "resign": False, "offer_draw": False, "delay": 0.35}
            self.ai_result = (token, decision)

        if bot:
            plateforme.en_arriere_plan(bot_decision, (bot, snapshot, clock_left, inc, opp_clock, base_time), fini)
        else:
            plateforme.en_arriere_plan(choose_move, (snapshot, level), fini)

    # --- boucle
    def update(self, dt):
        now = time.time()
        for item in [c for c in self.pending_chat if c[0] <= now]:
            self.pending_chat.remove(item)
            self.chat.append(item[1:])
        if self.result:
            return
        self._process_draw_answer()
        if self.result:
            return
        if self.clock:
            # la pendule tourne dès le début : pas de temps infini pour jouer le premier coup
            t = self.board.turn
            self.clock[t] -= min(dt, 0.25)       # un écran qui rame ne doit pas coûter de temps
            if self.clock[t] <= 0:
                self.clock[t] = 0
                opp = other(t)
                pieces = [p for p in self.board.board
                          if p and p not in "Kk" and (p.isupper() == (opp == "w"))]
                if not pieces:
                    self.finish("Temps écoulé, mais matériel insuffisant : nulle.", None)
                else:
                    self.finish("Temps écoulé !", opp)
                return
        if self.vs_bot and self.board.turn != self.human:
            if not self.ai_thinking:
                self.start_ai()
            elif self.ai_result and self.ai_result[0] == self.ai_token:
                decision = self.ai_result[1]
                if time.time() - self.ai_started >= decision["delay"]:
                    self.ai_result = None
                    self.ai_thinking = False
                    if decision["resign"]:
                        self.say("%s abandonne." % self.bot.name)
                        self.finish("%s abandonne." % self.bot.name, self.human)
                    elif decision["move"]:
                        self.play(decision["move"])
                        if decision.get("offer_draw") and self.result is None:
                            self.bot_offer = True
                            msg = self.bot.offer_message()
                            if msg:
                                self.chat.append((self.bot.name, msg))
                            self.say("%s propose la nulle." % self.bot.name)
                            self.build_buttons()

    def send_chat(self):
        text = self.chat_field.text.strip()
        self.chat_field.text = ""
        if not text:
            return
        self.chat.append((self.app.progress.get("pseudo") or "Toi", text))
        if any(c[1] == self.bot.name for c in self.pending_chat):
            return                           # il est déjà en train d'écrire
        reply = self.bot.chat_reply(text, game_over=self.result is not None)
        if reply:
            self.pending_chat.append((time.time() + random.uniform(1.2, 3.5), self.bot.name, reply))

    def handle(self, ev):
        field = self.chat_field
        if field is not None:
            if field.active and ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.send_chat()
                    return True
                if ev.key == pygame.K_ESCAPE:
                    field.active = False
                    return True
            if field.handle(ev):
                return True
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            if not (self.mode == "ranked" and self.result is None):
                self.app.go(MenuScene(self.app))
            return True
        if ev.type == pygame.MOUSEWHEEL:
            self.scroll -= ev.y * 30
            return True
        if super().handle(ev):
            return True
        if self.confirm_resign and ev.type == pygame.MOUSEBUTTONDOWN:
            self.confirm_resign = False
            self.build_buttons()
        return self.view.handle(ev)

    # --- dessin
    def player_label(self, c):
        me = self.app.progress.get("pseudo") or "Toi"
        if self.mode == "ranked":
            return me if c == self.human else self.bot.name
        if self.mode == "ai":
            return me if c == self.human else "Ordinateur"
        return self.names[c]

    def draw_player(self, screen, c, y):
        a = self.app.assets
        active = self.board.turn == c and not self.result
        rect = self.panel(screen, (PX, y, PW, PLAYER_H), PANEL_2 if active else PANEL)
        if active:
            pygame.draw.rect(screen, GOLD, rect, 2, border_radius=10)
        screen.blit(a.pieces_small["K" if c == "w" else "k"], (rect.x + 10, rect.y + 21))
        label = a.f_small_b.render(self.player_label(c), True, TEXT)
        if self.clock and label.get_width() > PW - 52 - 140:
            label = a.f_tiny_b.render(self.player_label(c), True, TEXT)
        ly = rect.y + 6 if label.get_height() > 20 else rect.y + 9
        screen.blit(label, (rect.x + 52, ly))
        if is_creator(self.player_label(c)):
            draw_creator_badge(screen, a, rect.x + 60 + label.get_width(), ly + label.get_height() // 2)
        if self.mode == "ranked":
            if c == self.human:
                sub = "%s · Elo %d" % (color_name(c), self.app.progress["elo"][self.cat]["rating"])
            else:
                sub = "%s · %s · Elo %d" % (color_name(c), self.bot.country, self.bot.rating)
        elif self.mode == "ai":
            sub = color_name(c) + ("" if c == self.human else " · " + self.level)
        else:
            sub = color_name(c) + (" · au trait" if active else "")
        if self.mode == "ai" and c != self.human and self.ai_thinking:
            sub = "réfléchit" + "." * (int(time.time() * 3) % 4)
        screen.blit(a.f_tiny.render(sub, True, TEXT_DIM), (rect.x + 52, rect.y + 30))
        self.draw_material(screen, c, rect.x + 52, rect.y + 50, rect.right - (140 if self.clock else 12))
        if self.clock:
            t = self.clock[c]
            box = pygame.Rect(rect.right - 130, rect.y + 13, 120, 50)
            low = t < 20
            pygame.draw.rect(screen, (245, 236, 220) if active else (48, 32, 21), box, border_radius=8)
            col = RED if low else ((30, 20, 12) if active else TEXT_DIM)
            txt = a.f_clock.render(fmt_clock(t), True, col)
            screen.blit(txt, txt.get_rect(center=box.center))

    def draw_material(self, screen, c, x, y, right):
        """Pièces capturées par `c` et, s'il mène, son avance en points (+2, +8…)."""
        a = self.app.assets
        pieces = captured_by(self.board, c)
        diff = material_points(self.board, c) - material_points(self.board, other(c))
        score = a.f_small_b.render("+%d" % diff, True, GREEN) if diff > 0 else None
        # espacement : serré entre pièces identiques, plus large entre types différents
        steps = [0] + [9 if pieces[i] == pieces[i - 1] else 15 for i in range(1, len(pieces))]
        room = right - x - (score.get_width() + 22 if score else 0)
        total = sum(steps) + 18
        if total > room and total > 0:
            k = max(0.3, room / float(total))
            steps = [s * k for s in steps]
        px = x - 4
        for p, s in zip(pieces, steps):
            px += s
            screen.blit(a.pieces_tiny[p], (int(px), y - 5))
        if score:
            sx = (px + 26) if pieces else x
            screen.blit(score, (int(sx), y - 2))

    def draw_history(self, screen, rect):
        a = self.app.assets
        rect = self.panel(screen, rect)
        screen.blit(a.f_small_b.render("Coups joués", True, GOLD), (rect.x + 14, rect.y + 10))
        inner = pygame.Rect(rect.x + 8, rect.y + 40, rect.w - 16, rect.h - 48)
        line_h = 26
        rows = [(i // 2 + 1, self.history[i], self.history[i + 1] if i + 1 < len(self.history) else "")
                for i in range(0, len(self.history), 2)]
        content_h = len(rows) * line_h
        self.scroll = max(0, min(self.scroll, max(0, content_h - inner.h)))
        clip = screen.get_clip()
        screen.set_clip(inner)
        for i, (n, w_, b_) in enumerate(rows):
            y = inner.y + i * line_h - self.scroll
            if i % 2 == 0:
                pygame.draw.rect(screen, (74, 50, 32), (inner.x, y, inner.w, line_h))
            screen.blit(a.f_small.render("%d." % n, True, TEXT_DIM), (inner.x + 8, y + 3))
            screen.blit(a.f_small_b.render(w_, True, TEXT), (inner.x + 60, y + 3))
            screen.blit(a.f_small_b.render(b_, True, TEXT), (inner.x + 175, y + 3))
        screen.set_clip(clip)
        if not rows:
            t = a.f_small.render("La partie n'a pas commencé.", True, TEXT_DIM)
            screen.blit(t, (inner.x + 8, inner.y + 4))

    def status_text(self):
        if self.result:
            text, winner = self.result
            if winner is None:
                return text, TEXT
            if self.mode == "ranked":
                return text + (" Tu as gagné !" if winner == self.human else " %s gagne." % self.bot.name), \
                    (GREEN if winner == self.human else RED)
            if self.mode == "ai":
                return text + (" Tu as gagné !" if winner == self.human else " L'ordinateur gagne."), \
                    (GREEN if winner == self.human else RED)
            return text + " Victoire de %s." % self.names[winner], GREEN
        if self.notice and time.time() < self.notice[1] and self.mode == "ai":
            return self.notice[0], GOLD
        if self.bot_offer:
            return "%s propose la nulle." % self.opponent_name(), GOLD
        if self.mode == "local":
            s = "À %s de jouer (%s)" % (self.names[self.board.turn], color_name(self.board.turn))
        else:
            s = "Aux %s de jouer" % color_name(self.board.turn)
        if self.board.in_check():
            s += " — échec !"
        return s, TEXT

    def draw(self, screen):
        a = self.app.assets
        self.view.draw(screen)
        top = "w" if self.view.flipped else "b"
        self.draw_player(screen, top, BY)
        self.draw_player(screen, other(top), BY + 8 * SQ - PLAYER_H)
        hist_h = {"ai": 239, "local": 239, "ranked": RANKED_HIST_H}[self.mode]
        self.draw_history(screen, (PX, BY + PLAYER_H + 14, PW, hist_h))
        text, col = self.status_text()
        y = BY + PLAYER_H + 14 + hist_h + 10
        n_status = 1 if self.mode == "ranked" else 2
        if self.mode == "ranked" and self.result:
            text = "Partie terminée."
        for i, line in enumerate(wrap(text, a.f_small_b, PW)[:n_status]):
            screen.blit(a.f_small_b.render(line, True, col), (PX, y + i * 22))
        if self.mode == "ranked":
            self.draw_chat(screen, pygame.Rect(PX, CHAT_Y, PW, CHAT_H))
            self.chat_field.draw(screen, a)
        super().draw(screen)
        win_anim = getattr(self, "win_anim", None)
        if win_anim:
            board_rect = pygame.Rect(BX, BY, 8 * SQ, 8 * SQ)
            if not animations.draw(screen, win_anim[0], board_rect, time.time() - win_anim[1]):
                self.win_anim = None
            elif len(win_anim) > 2 and win_anim[2]:
                # bandeau : à qui appartient l'animation
                txt = "Animation de victoire de %s : « %s »" % (win_anim[2], ANIM_BY_ID[win_anim[0]]["name"])
                t = a.f_small_b.render(txt, True, TEXT)
                band = pygame.Rect(0, 0, t.get_width() + 30, t.get_height() + 12)
                band.midtop = (board_rect.centerx, board_rect.y + 12)
                s = pygame.Surface(band.size, pygame.SRCALPHA)
                s.fill((20, 12, 6, 200))
                screen.blit(s, band)
                pygame.draw.rect(screen, GOLD, band, 1, border_radius=6)
                screen.blit(t, t.get_rect(center=band.center))
        if self.result:
            text, col = self.status_text()
            box = pygame.Rect(0, 0, 520, 126 if (self.elo_change or self.tournament is not None) else 90)
            box.center = (BX + 4 * SQ, BY + 4 * SQ)
            surf = pygame.Surface(box.size, pygame.SRCALPHA)
            surf.fill((30, 18, 10, 225))
            screen.blit(surf, box)
            pygame.draw.rect(screen, GOLD, box, 2, border_radius=6)
            lines = wrap(text, a.f_med_b, box.w - 30)[:2]
            cy = box.centery - (18 if (self.elo_change or self.tournament is not None) else 0)
            for i, line in enumerate(lines):
                t = a.f_med_b.render(line, True, col)
                screen.blit(t, t.get_rect(center=(box.centerx, cy + (i - (len(lines) - 1) / 2) * 30)))
            if self.tournament is not None and not self.elo_change:
                s = self.tournament_status()
                screen.blit(s, s.get_rect(center=(box.centerx, box.bottom - 26)))
            if self.elo_change:
                before, after = self.elo_change
                d = after - before
                dcol = GREEN if d > 0 else (RED if d < 0 else TEXT_DIM)
                t = a.f_med_b.render("Nouvel Elo : %d  (%+d)" % (after, d), True, dcol)
                gw = getattr(self, "gold_won", 0)
                mult = gold_multiplier(premium_tier(self.app.progress))
                g = a.f_med_b.render("+%d gold%s" % (gw, " (x%s)" % ("%g" % mult).replace(".", ",")
                                                       if mult != 1 and gw else ""), True, GOLD)
                if self.tournament is not None:
                    g = self.tournament_status()
                total = t.get_width() + 40 + 28 + g.get_width()
                x0 = box.centerx - total // 2
                screen.blit(t, t.get_rect(midleft=(x0, box.bottom - 26)))
                if self.tournament is None:
                    draw_coin(screen, (x0 + t.get_width() + 40 + 11, box.bottom - 26))
                screen.blit(g, g.get_rect(midleft=(x0 + t.get_width() + 40 + 28, box.bottom - 26)))

    def tournament_status(self):
        a = self.app.assets
        tour = self.tournament
        if getattr(tour, "last_result", None) == "draw" and tour.place is None:
            return a.f_med_b.render("Nulle : départage 30 s", True, GOLD)
        if tour.place is None:
            return a.f_med_b.render("Qualifié !", True, GREEN)
        if tour.place == 1:
            return a.f_med_b.render("Tournoi gagné !", True, GOLD)
        return a.f_med_b.render("Éliminé", True, RED)

    def draw_chat(self, screen, rect):
        a = self.app.assets
        pygame.draw.rect(screen, (36, 23, 14), rect, border_radius=8)
        if not self.chat:
            t = a.f_tiny.render("Chat de la partie", True, (120, 100, 80))
            screen.blit(t, (rect.x + 10, rect.y + 6))
            return
        me = self.app.progress.get("pseudo")
        for i, (who, msg) in enumerate(self.chat[-3:]):
            y = rect.y + 5 + i * 24
            if who is None:      # message système
                screen.blit(a.f_tiny_b.render(msg, True, TEXT_DIM), (rect.x + 10, y + 2))
                continue
            name = a.f_tiny.render(who + " :", True, (150, 200, 255) if who == me else GOLD)
            screen.blit(name, (rect.x + 10, y + 2))
            room = rect.w - 22 - name.get_width()
            while msg and a.f_small.size(msg)[0] > room:     # message trop long : coupé
                msg = msg[:-2] + "…"
            screen.blit(a.f_small.render(msg, True, TEXT), (rect.x + 16 + name.get_width(), y))


# ---------------------------------------------------------------- partie classée


class RankedScene(Scene):
    """Salon des parties classées : classement, historique, recherche d'adversaire."""

    def __init__(self, app, auto_search=False, cat=None):
        super().__init__(app)
        self.cat = cat or getattr(app, "ranked_cat", "rapide")
        app.ranked_cat = self.cat
        self.state = "idle"          # idle / searching / found
        self.build()
        if auto_search:
            self.search()

    def build(self):
        a = self.app.assets
        self.buttons = []
        if self.state == "idle":
            for i, cat in enumerate(CATEGORIES):
                info = CATEGORY_INFO[cat]
                self.buttons.append(Button((84 + i * 150, 504, 140, 52), "%s · %s" % (info["name"], info["time"]),
                                           lambda c=cat: self.set_cat(c), selected=self.cat == cat,
                                           font=a.f_tiny_b))
            self.buttons.append(Button((60, 600, 485, 56), "Chercher un adversaire", self.search,
                                       selected=True, font=a.f_med_b))
            self.buttons.append(Button((60, 676, 200, 46), "Menu", lambda: self.app.go(MenuScene(self.app))))
            self.buttons.append(Button((345, 676, 200, 46), "Classement",
                                       lambda: self.app.go(LeaderboardScene(self.app, back="ranked", cat=self.cat))))
        elif self.state == "searching":
            self.buttons.append(Button((W // 2 - 100, 520, 200, 48), "Annuler", self.cancel))
        else:
            self.buttons.append(Button((W // 2 - 210, 560, 200, 52), "Refuser", self.cancel))
            self.buttons.append(Button((W // 2 + 10, 560, 200, 52), "Jouer", self.start, selected=True,
                                       font=a.f_med_b))

    def set_cat(self, cat):
        self.cat = cat
        self.app.ranked_cat = cat
        self.build()

    def search(self):
        self.state = "searching"
        self.search_end = time.time() + random.uniform(1.5, 5.0)
        self.build()

    def cancel(self):
        self.state = "idle"
        self.build()

    def start(self):
        if self.state != "found":
            return
        human = random.choice("wb")
        self.app.go(GameScene(self.app, "ranked", CATEGORY_INFO[self.cat]["tc"], human=human, bot=self.bot))

    def update(self, dt):
        if self.state == "searching" and time.time() >= self.search_end:
            prog = self.app.progress
            self.bot = find_opponent(prog["elo"][self.cat]["rating"], prog["players"], taken_names(prog),
                                     self.cat)
            save_progress(prog)
            self.state = "found"
            self.start_at = time.time() + 8
            self.build()
        elif self.state == "found" and time.time() >= self.start_at:
            self.start()

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            if self.state == "idle":
                self.app.go(MenuScene(self.app))
            else:
                self.cancel()
            return True
        return super().handle(ev)

    def draw(self, screen):
        a = self.app.assets
        elo = self.app.progress["elo"][self.cat]
        rating = elo["rating"]
        t = a.f_big.render("Partie classée", True, GOLD)
        screen.blit(t, t.get_rect(center=(W // 2, 56)))
        if self.state == "idle":
            self.draw_lobby(screen, elo)
        elif self.state == "searching":
            box = self.panel(screen, (W // 2 - 300, 220, 600, 260))
            dots = "." * (int(time.time() * 2) % 4)
            t = a.f_med_b.render("Recherche d'un adversaire" + dots, True, TEXT)
            screen.blit(t, t.get_rect(center=(box.centerx, box.y + 70)))
            lo, hi = max(MIN_RATING, rating - RATING_RANGE), rating + RATING_RANGE
            info = CATEGORY_INFO[self.cat]
            t = a.f_small.render("%s %s  ·  Elo entre %d et %d" % (info["name"], info["time"], lo, hi), True, TEXT_DIM)
            screen.blit(t, t.get_rect(center=(box.centerx, box.y + 115)))
            # petite animation : un pion qui tourne
            ang = time.time() * 3
            for k in range(8):
                x = box.centerx + math.cos(ang + k * math.pi / 4) * 34
                y = box.y + 185 + math.sin(ang + k * math.pi / 4) * 34
                pygame.draw.circle(screen, GOLD, (int(x), int(y)), 3 + k // 2)
        else:
            self.draw_found(screen, rating, elo["games"])
        super().draw(screen)

    def draw_lobby(self, screen, elo):
        a = self.app.assets
        # carte du joueur
        card = self.panel(screen, (60, 110, 485, 312))
        screen.blit(a.f_small_b.render("Ton classement %s" % CATEGORY_INFO[self.cat]["name"].lower(), True, TEXT_DIM),
                    (card.x + 24, card.y + 20))
        draw_cat_icon(screen, self.cat, (card.right - 50, card.y + 36), r=18)
        rt = a.f_med_b.render("Record %d" % elo.get("peak", elo["rating"]), True, TEXT)
        screen.blit(rt, (card.right - 24 - rt.get_width(), card.y + 70))
        t = a.f_title.render(str(elo["rating"]), True, GOLD)
        screen.blit(t, (card.x + 24, card.y + 44))
        stats = [("Parties", elo["games"]), ("Victoires", elo["wins"]),
                 ("Nulles", elo["draws"]), ("Défaites", elo["losses"])]
        for i, (name, v) in enumerate(stats):
            x = card.x + 24 + i * 112
            screen.blit(a.f_med_b.render(str(v), True, TEXT), (x, card.y + 150))
            screen.blit(a.f_tiny.render(name, True, TEXT_DIM), (x, card.y + 182))
        info = ("Tes adversaires ont entre 100 points de moins et 100 points de plus que toi. "
                "Battre plus fort rapporte plus, perdre contre plus faible coûte plus. "
                "Coefficient K : %d pour toutes les parties." % k_factor())
        for i, line in enumerate(wrap(info, a.f_tiny, card.w - 48)):
            screen.blit(a.f_tiny.render(line, True, TEXT_DIM), (card.x + 24, card.y + 222 + i * 20))
        box = self.panel(screen, (60, 440, 485, 136))
        screen.blit(a.f_med_b.render("Cadence", True, TEXT), (box.x + 24, box.y + 16))
        win, draw, loss = GOLD_REWARDS[self.cat]
        hint = a.f_tiny_b.render("Gains : victoire +%d · nulle +%d · défaite %d" % (win, draw, loss),
                                 True, GOLD)
        hx = box.right - 24 - hint.get_width()
        screen.blit(hint, (hx, box.y + 22))
        draw_coin(screen, (hx - 14, box.y + 30), r=8)
        # historique
        hist = self.panel(screen, (575, 110, 485, 612))
        screen.blit(a.f_small_b.render("Dernières parties", True, GOLD), (hist.x + 20, hist.y + 18))
        games = list(reversed(elo["history"]))[:13]
        if not games:
            t = a.f_small.render("Aucune partie classée pour l'instant.", True, TEXT_DIM)
            screen.blit(t, (hist.x + 20, hist.y + 60))
        for i, g in enumerate(games):
            y = hist.y + 56 + i * 42
            if i % 2 == 0:
                pygame.draw.rect(screen, (74, 50, 32), (hist.x + 10, y - 4, hist.w - 20, 40), border_radius=6)
            col = {"Victoire": GREEN, "Défaite": RED}.get(g["result"], TEXT_DIM)
            screen.blit(a.f_small_b.render(g["opponent"], True, TEXT), (hist.x + 20, y))
            screen.blit(a.f_tiny.render("%s · %d · %s" % (g["country"], g["opp_rating"], g["date"]),
                                        True, TEXT_DIM), (hist.x + 20, y + 20))
            screen.blit(a.f_small_b.render(g["result"], True, col), (hist.x + 290, y + 8))
            d = a.f_small_b.render("%+d" % g["delta"], True, col)
            screen.blit(d, (hist.right - 24 - d.get_width(), y + 8))

    def draw_found(self, screen, rating, games):
        a = self.app.assets
        bot = self.bot
        box = self.panel(screen, (W // 2 - 300, 150, 600, 390))
        t = a.f_small_b.render("Adversaire trouvé !", True, GREEN)
        screen.blit(t, t.get_rect(center=(box.centerx, box.y + 34)))
        t = a.f_big.render(bot.name, True, TEXT)
        screen.blit(t, t.get_rect(center=(box.centerx, box.y + 90)))
        t = a.f_med.render("%s  ·  Elo %d" % (bot.country, bot.rating), True, GOLD)
        screen.blit(t, t.get_rect(center=(box.centerx, box.y + 135)))
        diff = bot.rating - rating
        txt = ("Il a %d points de plus que toi." % diff if diff > 0 else
               "Il a %d points de moins que toi." % -diff if diff < 0 else "Même niveau que toi.")
        t = a.f_small.render(txt, True, TEXT_DIM)
        screen.blit(t, t.get_rect(center=(box.centerx, box.y + 172)))
        win, draw, loss = preview(rating, bot.rating, games)
        labels = [("Victoire", win, GREEN), ("Nulle", draw, TEXT), ("Défaite", loss, RED)]
        for i, (name, v, col) in enumerate(labels):
            cx = box.x + 120 + i * 180
            t = a.f_big.render("%+d" % v, True, col)
            screen.blit(t, t.get_rect(center=(cx, box.y + 240)))
            t = a.f_tiny.render(name, True, TEXT_DIM)
            screen.blit(t, t.get_rect(center=(cx, box.y + 275)))
        gw, gd, gl = GOLD_REWARDS[self.cat]
        t = a.f_small_b.render("En gold : victoire +%d  ·  nulle +%d  ·  défaite %d" % (gw, gd, gl), True, GOLD)
        screen.blit(t, t.get_rect(center=(box.centerx + 10, box.y + 306)))
        draw_coin(screen, (box.centerx + 10 - t.get_width() // 2 - 16, box.y + 306), r=9)
        left = max(0, int(math.ceil(self.start_at - time.time())))
        info = CATEGORY_INFO[self.cat]
        t = a.f_small.render("%s %s  ·  la partie commence dans %d s" % (info["name"], info["time"], left),
                             True, TEXT_DIM)
        screen.blit(t, t.get_rect(center=(box.centerx, box.y + 340)))


# ---------------------------------------------------------------- tournois
class TournamentScene(Scene):
    """Tournois : programme, inscription, attente, tableau à élimination directe."""

    def __init__(self, app):
        super().__init__(app)
        self.message = None
        self.build()

    @property
    def t(self):
        return getattr(self.app, "tournament", None)

    # ------------------------------------------------------------ actions
    def build(self):
        a = self.app.assets
        prog = self.app.progress
        t = self.t
        self.buttons = []
        if t is None:
            self.buttons.append(Button((60, H - 70, 200, 46), "Menu", lambda: self.app.go(MenuScene(self.app))))
            self.buttons.append(Button((80, 548, 420, 54), "S'inscrire", self.register,
                                       selected=True, font=a.f_med_b, enabled=can_join_tournament(prog)))
        elif not t.started:
            self.buttons.append(Button((W // 2 - 110, 600, 220, 48), "Se désinscrire", self.unregister))
        else:
            m = t.my_match()
            if m is not None:
                label = "Jouer le départage (30 s)" if m.get("tiebreaks") else "Jouer mon match"
                self.buttons.append(Button((W - 330, H - 62, 300, 48), label, self.play_match,
                                           selected=True, font=a.f_med_b if not m.get("tiebreaks") else a.f_small_b))
            else:
                self.buttons.append(Button((W - 300, H - 62, 270, 48), "Terminer", self.close,
                                           selected=True, font=a.f_med_b))

    def next_start(self):
        return tournoi.upcoming_slots()[0]

    def register(self):
        prog = self.app.progress
        if not can_join_tournament(prog):
            self.message = ("Tu as fait tes %d tournois du jour. Reviens demain, ou passe Premium !"
                            % tournaments_limit(prog), RED)
            return
        # on s'inscrit toujours au prochain tournoi programmé : il démarre à l'heure pour tout le monde
        start = self.next_start()
        cat = tournoi.slot_cadence(start)
        me = prog.get("pseudo") or "Toi"
        t = tournoi.Tournament(cat, me, prog["elo"][cat]["rating"], start, prog["players"], taken_names(prog))
        t.registered_at = time.time()
        self.app.tournament = t
        daily(prog)["tournaments"] += 1
        save_progress(prog)
        self.build()

    def unregister(self):
        prog = self.app.progress
        daily(prog)["tournaments"] = max(0, daily(prog)["tournaments"] - 1)
        self.app.tournament = None
        save_progress(prog)
        self.build()

    def play_match(self):
        t = self.t
        m = t.my_match()
        if m is None:
            return
        tiebreak = bool(m.get("tiebreaks"))
        tc = tournoi.TIEBREAK_TC if tiebreak else CATEGORY_INFO[t.cat]["tc"]
        self.app.go(GameScene(self.app, "ranked", tc, human=t.my_color(m), bot=t.opponent_bot(m),
                              tournament=t, tiebreak=tiebreak))

    def close(self):
        self.app.tournament = None
        save_progress(self.app.progress)
        self.app.go(TournamentScene(self.app))

    def update(self, dt):
        t = self.t
        if t is not None and not t.started and time.time() >= t.start:
            t.begin()
            self.build()

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            if self.t is None or self.t.place is not None or not self.t.started:
                self.app.go(MenuScene(self.app))
            return True
        return super().handle(ev)

    # ------------------------------------------------------------ dessin
    def draw(self, screen):
        a = self.app.assets
        draw_gold_pill(screen, a, self.app.progress.get("gold", 0))
        t = self.t
        title = a.f_big.render("Tournois", True, GOLD)
        screen.blit(title, title.get_rect(center=(W // 2, 34)))
        if t is None:
            self.draw_lobby(screen)
        elif not t.started:
            self.draw_waiting(screen)
        else:
            self.draw_bracket(screen)
        if self.message:
            m = a.f_small_b.render(self.message[0], True, self.message[1])
            screen.blit(m, m.get_rect(center=(W // 2, H - 22)))
        super().draw(screen)

    def limit_text(self):
        prog = self.app.progress
        limit = tournaments_limit(prog)
        done = daily(prog)["tournaments"]
        if limit is None:
            return "Tournois aujourd'hui : %d  ·  illimités" % done
        return "Tournois aujourd'hui : %d / %d gratuits" % (done, limit)

    def draw_lobby(self, screen):
        a = self.app.assets
        prog = self.app.progress
        start = self.next_start()
        cat = tournoi.slot_cadence(start)
        rating = prog["elo"][cat]["rating"]
        card = self.panel(screen, (60, 80, 460, 460), PANEL_2)
        screen.blit(a.f_small_b.render("Prochain tournoi", True, TEXT_DIM), (card.x + 24, card.y + 18))
        when = time.strftime("%H:%M", time.localtime(start))
        if time.strftime("%Y%m%d", time.localtime(start)) != time.strftime("%Y%m%d"):
            when = "demain " + when
        screen.blit(a.f_title.render(when, True, GOLD), (card.x + 24, card.y + 40))
        left = int(start - time.time())
        screen.blit(a.f_small.render("départ dans %d min %02d s" % (left // 60, left % 60), True, TEXT),
                    (card.x + 26, card.y + 122))
        draw_cat_icon(screen, cat, (card.right - 60, card.y + 80), r=26)
        lines = [("Cadence", tournoi_cadence_name(cat)),
                 ("Ta tranche", tournoi.bracket_label(tournoi.bracket_of(rating))),
                 ("Format", "16 joueurs, élimination directe"),
                 ("En cas de nulle", "départage, 30 s chacun"),
                 ("Elo", "chaque partie compte pour ton Elo")]
        y = card.y + 164
        for k, v in lines:
            screen.blit(a.f_small.render(k, True, TEXT_DIM), (card.x + 26, y))
            screen.blit(a.f_small_b.render(v, True, TEXT), (card.x + 190, y))
            y += 32
        y += 8
        screen.blit(a.f_small_b.render("Gains", True, GOLD), (card.x + 26, y))
        y += 30
        for place, gain in ((1, 100), (2, 50), (3, 25), (5, 10)):
            screen.blit(a.f_small.render(tournoi.PLACE_NAMES[place], True, TEXT), (card.x + 26, y))
            draw_gold_amount(screen, a, card.x + 280, y + 11, tournoi.PRIZES[place])
            y += 26
        lt = a.f_tiny_b.render(self.limit_text(), True, GOLD if can_join_tournament(prog) else RED)
        screen.blit(lt, lt.get_rect(center=(290, 616)))
        # programme
        prog_box = self.panel(screen, (560, 80, 500, 600))
        screen.blit(a.f_small_b.render("Programme", True, GOLD), (prog_box.x + 22, prog_box.y + 18))
        screen.blit(a.f_tiny.render("Un tournoi toutes les 10 minutes, de 8 h 00 à 22 h 50", True, TEXT_DIM),
                    (prog_box.x + 22, prog_box.y + 46))
        for i, s in enumerate(tournoi.upcoming_slots(count=10)):
            yy = prog_box.y + 82 + i * 50
            if i % 2 == 0:
                pygame.draw.rect(screen, (74, 50, 32), (prog_box.x + 12, yy - 6, prog_box.w - 24, 44), border_radius=8)
            c = tournoi.slot_cadence(s)
            screen.blit(a.f_med_b.render(time.strftime("%H:%M", time.localtime(s)), True, GOLD if i == 0 else TEXT),
                        (prog_box.x + 24, yy + 2))
            draw_cat_icon(screen, c, (prog_box.x + 130, yy + 16), r=12)
            screen.blit(a.f_small_b.render(tournoi_cadence_name(c), True, TEXT), (prog_box.x + 156, yy + 4))
            br = tournoi.bracket_label(tournoi.bracket_of(prog["elo"][c]["rating"]))
            screen.blit(a.f_tiny.render(br, True, TEXT_DIM), (prog_box.x + 330, yy + 8))

    def draw_waiting(self, screen):
        a = self.app.assets
        t = self.t
        box = self.panel(screen, (W // 2 - 400, 90, 800, 490), PANEL_2)
        info = "%s  ·  %s  ·  départ à %s" % (t.cadence_name(), tournoi.bracket_label(t.bracket),
                                              time.strftime("%H:%M", time.localtime(t.start)))
        s = a.f_small_b.render("Tu es inscrit !  " + info, True, TEXT)
        screen.blit(s, s.get_rect(center=(W // 2, box.y + 30)))
        left = max(0, int(t.start - time.time()))
        c = a.f_title.render("%d:%02d" % (left // 60, left % 60), True, GOLD)
        screen.blit(c, c.get_rect(center=(W // 2, box.y + 100)))
        # les joueurs s'inscrivent petit à petit
        total = max(1.0, t.start - t.registered_at)
        n = min(tournoi.SIZE, 1 + int(15 * min(1.0, (time.time() - t.registered_at) / total * 1.15)))
        shown = [p for p in t.players if p.get("me")] + [p for p in t.players if not p.get("me")][:n - 1]
        s = a.f_small_b.render("Joueurs inscrits : %d / %d" % (n, tournoi.SIZE), True, TEXT)
        screen.blit(s, s.get_rect(center=(W // 2, box.y + 160)))
        for i, p in enumerate(shown):
            x = box.x + 40 + (i % 4) * 185
            y = box.y + 196 + (i // 4) * 64
            r = pygame.Rect(x, y, 175, 54)
            pygame.draw.rect(screen, (120, 86, 44) if p.get("me") else (74, 50, 32), r, border_radius=8)
            screen.blit(a.f_small_b.render(p["name"], True, GOLD if p.get("me") else TEXT), (r.x + 10, r.y + 6))
            screen.blit(a.f_tiny.render("Elo %d" % p["rating"], True, TEXT_DIM), (r.x + 10, r.y + 30))

    def draw_bracket(self, screen):
        a = self.app.assets
        t = self.t
        head = "%s  ·  %s" % (t.cadence_name(), tournoi.bracket_label(t.bracket))
        if t.place is None:
            head += "  ·  " + tournoi.ROUND_NAMES[t.round_index]
        s = a.f_small_b.render(head, True, TEXT)
        screen.blit(s, s.get_rect(center=(W // 2, 74)))
        col_x = [20, 295, 570, 845]
        bw, bh = 255, 52
        centers = [[118 + i * 66 + bh // 2 for i in range(8)]]
        for r in range(1, 4):
            prev = centers[-1]
            centers.append([(prev[2 * i] + prev[2 * i + 1]) // 2 for i in range(len(prev) // 2)])
        for r in range(4):
            name = a.f_tiny_b.render(tournoi.ROUND_NAMES[r], True, GOLD)
            screen.blit(name, (col_x[r] + 4, 96))
            for i, cy in enumerate(centers[r]):
                box = pygame.Rect(col_x[r], cy - bh // 2, bw, bh)
                if r > 0:   # traits vers les matchs précédents
                    for py in (centers[r - 1][2 * i], centers[r - 1][2 * i + 1]):
                        pygame.draw.line(screen, (110, 80, 50), (col_x[r - 1] + bw, py), (box.x - 10, py), 2)
                        pygame.draw.line(screen, (110, 80, 50), (box.x - 10, py), (box.x - 10, cy), 2)
                    pygame.draw.line(screen, (110, 80, 50), (box.x - 10, cy), (box.x, cy), 2)
                match = t.rounds[r][i] if r < len(t.rounds) else None
                mine = match is not None and (match["a"].get("me") or match["b"].get("me"))
                pygame.draw.rect(screen, (88, 62, 38) if mine else PANEL, box, border_radius=8)
                pygame.draw.rect(screen, GOLD if mine else (110, 80, 50), box, 2, border_radius=8)
                if match is None:
                    screen.blit(a.f_tiny.render("—", True, TEXT_DIM), (box.x + 10, box.y + 16))
                    continue
                for k, p in enumerate((match["a"], match["b"])):
                    won = match["winner"] is p
                    lost = match["winner"] is not None and not won
                    col = GOLD if p.get("me") else (TEXT if not lost else (120, 100, 80))
                    font = a.f_tiny_b if (won or p.get("me")) else a.f_tiny
                    yy = box.y + 6 + k * 22
                    screen.blit(font.render(p["name"], True, col), (box.x + 10, yy))
                    screen.blit(a.f_tiny.render(str(p["rating"]), True, TEXT_DIM), (box.right - 74, yy))
                    if won:
                        draw_check(screen, (box.right - 16, yy + 8), r=6)
        # bas de l'écran : résultat ou prochain match
        if t.place is not None:
            gain = tournoi.PRIZES[t.place]
            txt = "Tu termines %s" % tournoi.PLACE_NAMES[t.place].lower()
            if t.place == 1:
                txt = "Tu as gagné le tournoi !"
            s = a.f_med_b.render(txt, True, GOLD if t.place <= 2 else TEXT)
            screen.blit(s, (40, H - 66))
            if gain:
                draw_gold_amount(screen, a, 40 + s.get_width() + 20, H - 52, gain, a.f_med_b)
            champ = t.champion()
            if champ is not None and not champ.get("me"):
                screen.blit(a.f_tiny.render("Vainqueur : %s" % champ["name"], True, TEXT_DIM), (42, H - 30))
        else:
            m = t.my_match()
            if m is not None:
                opp = t.opponent(m)
                col = "Blancs" if t.my_color(m) == "w" else "Noirs"
                if m.get("tiebreaks"):
                    s = a.f_small_b.render("Nulle ! Départage contre %s : 30 secondes chacun, tu as les %s."
                                           % (opp["name"], col), True, GOLD)
                else:
                    s = a.f_small_b.render("Ton prochain match : contre %s (Elo %d), tu as les %s."
                                           % (opp["name"], opp["rating"], col), True, TEXT)
                screen.blit(s, (40, H - 52))


def tournoi_cadence_name(cat):
    info = CATEGORY_INFO[cat]
    return "%s %s" % (info["name"], info["time"])


# ---------------------------------------------------------------- classement
class LeaderboardScene(Scene):
    """Top 10 des vrais joueurs (les bots n'y apparaissent pas)."""
    ROW_H = 42

    def __init__(self, app, back="menu", cat=None):
        super().__init__(app)
        self.back = back
        self.set_cat(cat or getattr(app, "ranked_cat", "rapide"))

    def set_cat(self, cat):
        self.cat = cat
        self.rows = leaderboard(self.app.progress, cat)
        a = self.app.assets
        self.buttons = [Button((W // 2 - 90, H - 52, 180, 42), "Retour", self.go_back, font=a.f_small_b)]
        for i, c in enumerate(CATEGORIES):
            info = CATEGORY_INFO[c]
            self.buttons.append(Button((W // 2 - 255 + i * 175, 70, 160, 38), "%s · %s" % (info["name"], info["time"]),
                                       lambda c=c: self.set_cat(c), selected=c == cat))

    def go_back(self):
        self.app.go(RankedScene(self.app, cat=self.cat) if self.back == "ranked" else MenuScene(self.app))

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self.go_back()
            return True
        return super().handle(ev)

    def draw(self, screen):
        a = self.app.assets
        t = a.f_big.render("Top 10 mondial", True, GOLD)
        screen.blit(t, t.get_rect(center=(W // 2, 34)))
        box = self.panel(screen, (150, 140, 820, 508))
        cols = [("Rang", box.x + 24), ("Joueur", box.x + 100), ("Elo", box.x + 560), ("Parties", box.x + 690)]
        for name, x in cols:
            screen.blit(a.f_tiny_b.render(name, True, GOLD), (x, box.y + 16))
        pygame.draw.line(screen, (120, 85, 52), (box.x + 14, box.y + 42), (box.right - 14, box.y + 42), 1)
        for i in range(LEADERBOARD_SIZE):
            y = box.y + 50 + i * self.ROW_H
            row = pygame.Rect(box.x + 10, y, box.w - 20, self.ROW_H - 6)
            p = self.rows[i] if i < len(self.rows) else None
            if p and p.get("me"):
                pygame.draw.rect(screen, (120, 86, 44), row, border_radius=6)
                pygame.draw.rect(screen, GOLD, row, 2, border_radius=6)
            elif i % 2 == 0:
                pygame.draw.rect(screen, (74, 50, 32), row, border_radius=6)
            medal = medal_color(i + 1)
            if medal:
                pygame.draw.circle(screen, medal if p else (90, 70, 50), (box.x + 38, row.centery), 14)
                n = a.f_tiny_b.render(str(i + 1), True, (40, 25, 12))
            else:
                n = a.f_small.render(str(i + 1), True, TEXT_DIM)
            screen.blit(n, n.get_rect(center=(box.x + 38, row.centery)))
            if not p:
                screen.blit(a.f_small.render("Place libre", True, (120, 100, 80)), (box.x + 100, row.y + 8))
                continue
            col = GOLD if p.get("me") else TEXT
            nm = a.f_small_b.render(p["name"], True, col)
            screen.blit(nm, (box.x + 100, row.y + 8))
            x = box.x + 108 + nm.get_width()
            if is_creator(p["name"]):
                x += draw_creator_badge(screen, a, x, row.centery) + 8
            if p.get("me"):
                screen.blit(a.f_tiny.render("(toi)", True, TEXT_DIM), (x, row.y + 11))
            screen.blit(a.f_small_b.render(str(p["rating"]), True, col), (box.x + 560, row.y + 8))
            screen.blit(a.f_small.render(str(p["games"]), True, TEXT_DIM), (box.x + 690, row.y + 8))
        # ta position, même si tu n'es pas dans le top 10
        me = self.app.progress["elo"][self.cat]
        rank = 1 + sum(1 for p in self.rows if not p.get("me") and p["rating"] > me["rating"])
        bar = pygame.Rect(150, 660, 820, 40)
        pygame.draw.rect(screen, (18, 10, 5), bar.move(0, 3), border_radius=10)
        pygame.draw.rect(screen, (120, 86, 44), bar, border_radius=10)
        pygame.draw.rect(screen, GOLD, bar, 2, border_radius=10)
        screen.blit(a.f_small_b.render("Ta position : %de" % rank if rank > 1 else "Ta position : 1er",
                                       True, GOLD), (bar.x + 20, bar.y + 9))
        pseudo = self.app.progress.get("pseudo") or "Toi"
        nm = a.f_small_b.render(pseudo, True, TEXT)
        screen.blit(nm, (bar.x + 260, bar.y + 9))
        if is_creator(pseudo):
            draw_creator_badge(screen, a, bar.x + 268 + nm.get_width(), bar.centery)
        el = a.f_small_b.render("Elo %s : %d" % (CATEGORY_INFO[self.cat]["name"].lower(), me["rating"]), True, GOLD)
        screen.blit(el, (bar.right - 20 - el.get_width(), bar.y + 9))
        note = a.f_tiny.render("Seuls les vrais joueurs sont classés, pas les bots. "
                               "Avec le jeu en ligne, ce sera le top 10 du monde entier.", True, TEXT_DIM)
        screen.blit(note, note.get_rect(center=(W // 2, 126)))
        super().draw(screen)


# ---------------------------------------------------------------- listes
class PuzzleListScene(Scene):
    """Grille des problèmes : ils se font dans l'ordre (cadenas sur ceux qui ne sont pas encore ouverts)."""
    COLS = 10

    def __init__(self, app):
        super().__init__(app)
        a = app.assets
        size, gap = 44, 6
        rows = (len(PUZZLES) + self.COLS - 1) // self.COLS
        x0 = (W - (self.COLS * size + (self.COLS - 1) * gap)) // 2
        self.cards = [(pygame.Rect(x0 + (i % self.COLS) * (size + gap), 150 + (i // self.COLS) * (size + gap),
                                   size, size), i) for i in range(len(PUZZLES))]
        self.message = None
        self.buttons.append(Button((W // 2 - 230, H - 66, 220, 48), "Menu",
                                   lambda: app.go(MenuScene(app)), font=a.f_med_b))
        self.buttons.append(Button((W // 2 + 10, H - 66, 220, 48), "Continuer",
                                   lambda: self.open(next_puzzle(app.progress)),
                                   selected=True, font=a.f_med_b))

    def open(self, i):
        """Ouvre le problème : jouable, ou en aperçu (grisé) si la limite du jour ou l'ordre l'empêche."""
        self.app.go(PuzzleScene(self.app, i, preview=not puzzle_playable(self.app.progress, i)))

    def draw(self, screen):
        a = self.app.assets
        prog = self.app.progress
        t = a.f_big.render("Problèmes", True, GOLD)
        screen.blit(t, t.get_rect(center=(W // 2, 56)))
        sub = a.f_small.render("%d / %d résolus  ·  mat en 1, puis en 2, puis en 3" % (puzzles_solved(prog), len(PUZZLES)),
                               True, TEXT_DIM)
        screen.blit(sub, sub.get_rect(center=(W // 2, 100)))
        dt = a.f_tiny_b.render(daily_text(prog, "puzzles"), True, GOLD)
        screen.blit(dt, dt.get_rect(topright=(W - 30, 24)))
        if not can_start_new(prog, "puzzles"):
            self.message = limit_message("puzzles") + " Les problèmes restent consultables (grisés)."
        mouse = pygame.mouse.get_pos()
        hover_i = None
        for r, i in self.cards:
            unlocked = puzzle_unlocked(prog, i)
            playable = puzzle_playable(prog, i)
            solved = puzzle_done(prog, i)
            hover = r.collidepoint(mouse)
            if hover:
                hover_i = i
            if solved:
                col = (70, 96, 52) if not hover else (86, 116, 64)
            elif playable:
                col = BTN_SEL if not hover else (198, 152, 88)
            else:                                   # grisé : consultable, pas jouable
                col = (48, 33, 22) if not hover else (64, 46, 32)
            pygame.draw.rect(screen, (18, 10, 5), r.move(0, 3), border_radius=8)
            pygame.draw.rect(screen, col, r, border_radius=8)
            pygame.draw.rect(screen, GOLD if (playable and not solved) else (100, 75, 50), r, 2, border_radius=8)
            ncol = TEXT if solved else ((40, 24, 10) if playable else (120, 100, 80))
            n = a.f_small_b.render(str(i + 1), True, ncol)
            screen.blit(n, n.get_rect(center=(r.centerx - (5 if not unlocked else 0), r.centery)))
            if not unlocked:
                draw_lock(screen, (r.right - 9, r.y + 10), color=(110, 90, 70))
            # petites marques de difficulté (1 à 3 points)
            for k in range(PUZZLES[i]["mate_in"]):
                pygame.draw.circle(screen, (230, 210, 170) if unlocked else (90, 70, 50),
                                   (r.x + 8 + k * 6, r.bottom - 7), 2)
        if hover_i is not None:
            p = PUZZLES[hover_i]
            side = "les Blancs" if p["fen"].split()[1] == "w" else "les Noirs"
            info = "Problème %d  ·  mat en %d  ·  %s jouent" % (hover_i + 1, p["mate_in"], side)
            if not puzzle_playable(prog, hover_i):
                info += "  ·  aperçu seulement"
            t = a.f_small_b.render(info, True, TEXT)
            screen.blit(t, t.get_rect(center=(W // 2, 132)))
        if self.message:
            t = a.f_small_b.render(self.message, True, RED)
            screen.blit(t, t.get_rect(center=(W // 2, H - 90)))
        super().draw(screen)


class LessonListScene(Scene):
    """Leçons en trois colonnes ; elles se font dans l'ordre."""
    LEVELS = ("Débutant", "Intermédiaire", "Avancé")

    def __init__(self, app):
        super().__init__(app)
        a = app.assets
        self.cards = []
        counts = {lv: 0 for lv in self.LEVELS}
        for i, L in enumerate(LESSONS):
            col = self.LEVELS.index(L["level"])
            n = counts[L["level"]]
            counts[L["level"]] += 1
            self.cards.append((pygame.Rect(40 + col * 352, 140 + n * 37, 336, 33), i))
        self.message = None
        self.buttons.append(Button((W // 2 - 100, H - 62, 200, 46), "Menu",
                                   lambda: app.go(MenuScene(app)), font=a.f_med_b))

    def open(self, i):
        """Ouvre la leçon : jouable, ou en aperçu (grisée) si la limite du jour ou l'ordre l'empêche."""
        self.app.go(LessonScene(self.app, i, preview=not lesson_playable(self.app.progress, i)))

    def draw(self, screen):
        a = self.app.assets
        prog = self.app.progress
        t = a.f_big.render("Leçons", True, GOLD)
        screen.blit(t, t.get_rect(center=(W // 2, 50)))
        n_done = sum(1 for i in range(len(LESSONS)) if lesson_done(prog, i))
        sub = a.f_small.render("%d / %d terminées" % (n_done, len(LESSONS)), True, TEXT_DIM)
        screen.blit(sub, sub.get_rect(center=(W // 2, 86)))
        dt = a.f_tiny_b.render(daily_text(prog, "lessons"), True, GOLD)
        screen.blit(dt, dt.get_rect(topright=(W - 30, 24)))
        for col, name in enumerate(self.LEVELS):
            screen.blit(a.f_med_b.render(name, True, TEXT), (44 + col * 352, 104))
        mouse = pygame.mouse.get_pos()
        if not can_start_new(prog, "lessons"):
            self.message = limit_message("lessons") + " Les leçons restent consultables (grisées)."
        for r, i in self.cards:
            unlocked = lesson_playable(prog, i)
            done = lesson_done(prog, i)
            hover = r.collidepoint(mouse)
            col = ((52, 36, 25) if not hover else (64, 46, 32)) if not unlocked else (PANEL_2 if hover else PANEL)
            pygame.draw.rect(screen, (18, 10, 5), r.move(0, 3), border_radius=8)
            pygame.draw.rect(screen, col, r, border_radius=8)
            current = unlocked and not done
            pygame.draw.rect(screen, GOLD if current else (110, 78, 48), r, 2, border_radius=8)
            num = a.f_tiny_b.render("%d." % (i + 1), True, TEXT_DIM if unlocked else (110, 95, 80))
            screen.blit(num, (r.x + 10, r.y + 9))
            title = a.f_small_b.render(LESSONS[i]["title"], True, TEXT if unlocked else (120, 100, 80))
            screen.blit(title, (r.x + 40, r.y + 5))
            if done:
                draw_check(screen, (r.right - 18, r.centery), r=8)
            elif not lesson_unlocked(prog, i):
                draw_lock(screen, (r.right - 18, r.centery))
        if self.message:
            t = a.f_small_b.render(self.message, True, RED)
            screen.blit(t, t.get_rect(center=(W // 2, H - 86)))
        super().draw(screen)


# Les deux listes partagent le même gestionnaire de clic : on aiguille selon la scène.
def _list_handle(self, ev):
    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
        self.app.go(MenuScene(self.app))
        return True
    if Scene.handle(self, ev):
        return True
    if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
        for r, i in self.cards:
            if r.collidepoint(ev.pos):
                self.open(i)
                return True
    return False


PuzzleListScene.handle = _list_handle
LessonListScene.handle = _list_handle


# ---------------------------------------------------------------- problème
class PuzzleScene(Scene):
    def __init__(self, app, index, preview=False):
        super().__init__(app)
        self.index = index
        self.preview = preview          # aperçu : on voit le problème mais on ne peut pas jouer
        self.view = BoardView(app, Board())
        self.view.on_move = self.user_move
        self.load()

    def load(self):
        p = PUZZLES[self.index]
        self.p = p
        self.board = Board(p["fen"])
        self.player = self.board.turn
        self.view.set_board(self.board)
        self.view.flipped = self.player == "b"
        self.view.movable = {self.player}
        self.pos = 0
        self.remaining = p["mate_in"]
        self.free = False
        self.solved = False
        self.pending = None
        self.message = ("Les %s jouent et font mat en %d." % (color_name(self.player), p["mate_in"]), TEXT)
        self.show_hint = False
        if self.preview:
            self.view.movable = set()
            prog = self.app.progress
            if not puzzle_unlocked(prog, self.index):
                why = "Aperçu : résous d'abord le problème %d (les problèmes se font dans l'ordre)." % (
                    next_puzzle(prog) + 1)
            else:
                why = "Aperçu : " + limit_message("puzzles")
            self.message = (self.message[0] + " " + why, GOLD)
        self.build_buttons()

    def build_buttons(self):
        a = self.app.assets
        bw = (PW - 10) // 2
        x, y = PX, 470
        last = self.index == len(PUZZLES) - 1
        self.buttons = [
            Button((x, y, bw, 42), "Indice", self.hint, enabled=not self.solved and not self.preview),
            Button((x + bw + 10, y, bw, 42), "Solution", self.solution,
                   enabled=not self.solved and not self.preview),
            Button((x, y + 52, bw, 42), "Recommencer", self.load, enabled=not self.preview),
            Button((x + bw + 10, y + 52, bw, 42), "Suivant", self.next, enabled=not last,
                   selected=self.solved and not last),
            Button((x, y + 104, bw, 42), "Liste", lambda: self.app.go(PuzzleListScene(self.app))),
            Button((x + bw + 10, y + 104, bw, 42), "Menu", lambda: self.app.go(MenuScene(self.app))),
        ]
        for b in self.buttons:
            b.font = a.f_small_b

    def hint(self):
        self.show_hint = True

    def solution(self):
        if self.pending:
            return
        if not self.free and self.pos < len(self.p["solution"]):
            self.view.hint = self.board.from_uci(self.p["solution"][self.pos])
        else:
            self.view.hint = forced_mate(self.board, self.remaining)

    def next(self):
        if self.index < len(PUZZLES) - 1:
            PuzzleListScene(self.app).open(self.index + 1)

    def user_move(self, m):
        if self.preview or self.solved or self.pending or self.board.turn != self.player:
            return
        sol = self.p["solution"]
        expected = sol[self.pos] if (not self.free and self.pos < len(sol)) else None
        self.board.push(m)
        if self.board.is_checkmate():
            self.solved = True
            self.view.movable = set()
            self.message = ("Échec et mat ! Problème résolu, bravo !", GREEN)
            if self.p["id"] not in self.app.progress["puzzles"]:
                count_done_today(self.app.progress, "puzzles")
            self.app.progress["puzzles"].add(self.p["id"])
            save_progress(self.app.progress)
            self.build_buttons()
            return
        ok = False
        if expected and m.uci() == expected:
            ok = True
            self.pos += 1
        elif self.remaining == 2 and _defender_lost(self.board, 2):
            ok = True
            self.free = True
        if not ok:
            self.board.pop()
            self.view.wrong(m.to)
            self.message = ("Ce n'est pas le bon coup. Réessaie !", RED)
            return
        self.remaining -= 1
        self.message = ("Bon coup ! Continue…", GREEN)
        if self.free:
            reply = self.best_defense()
        else:
            reply = self.board.from_uci(sol[self.pos])
            self.pos += 1
        self.pending = (reply, time.time() + 0.6)

    def best_defense(self):
        best, best_k = None, -1
        for r in self.board.legal_moves():
            self.board.push(r, track=False)
            k = next((k for k in range(1, self.remaining + 1) if forced_mate(self.board, k)),
                     self.remaining + 1)
            self.board.pop()
            if k > best_k:
                best, best_k = r, k
        return best

    def update(self, dt):
        if self.pending and time.time() >= self.pending[1]:
            reply = self.pending[0]
            self.pending = None
            if reply:
                self.board.push(reply)

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            self.app.go(PuzzleListScene(self.app))
            return True
        if super().handle(ev):
            return True
        return self.view.handle(ev)

    def draw(self, screen):
        a = self.app.assets
        self.view.draw(screen)
        rect = self.panel(screen, (PX, BY, PW, 390))
        screen.blit(a.f_tiny.render("Problème %d / %d" % (self.index + 1, len(PUZZLES)), True, TEXT_DIM),
                    (rect.x + 16, rect.y + 14))
        y = rect.y + 38
        for line in wrap(self.p["title"], a.f_med_b, PW - 32):
            screen.blit(a.f_med_b.render(line, True, GOLD), (rect.x + 16, y))
            y += 30
        y += 10
        text, col = self.message
        for line in wrap(text, a.f_small_b, PW - 32):
            screen.blit(a.f_small_b.render(line, True, col), (rect.x + 16, y))
            y += 24
        if self.show_hint and not self.solved:
            y += 14
            screen.blit(a.f_small_b.render("Indice :", True, GOLD), (rect.x + 16, y))
            y += 24
            for line in wrap(self.p["hint"], a.f_small, PW - 32):
                screen.blit(a.f_small.render(line, True, TEXT), (rect.x + 16, y))
                y += 22
        if self.solved:
            draw_check(screen, (rect.right - 26, rect.y + 24), r=12)
        super().draw(screen)


# ---------------------------------------------------------------- leçon
class LessonScene(Scene):
    def __init__(self, app, index, preview=False):
        super().__init__(app)
        self.preview = preview          # aperçu : on lit la leçon mais on ne joue pas
        self.index = index
        self.lesson = LESSONS[index]
        self.step = 0
        self.view = BoardView(app, Board())
        self.view.on_move = self.user_move
        self.load_step()

    def load_step(self):
        s = self.lesson["steps"][self.step]
        self.s = s
        self.board = Board(s["fen"])
        self.view.set_board(self.board)
        self.view.flipped = self.board.turn == "b"
        self.view.marks = [self._sq(n) for n in s.get("marks", [])]
        self.done = s["goal"] is None
        self.view.movable = set() if self.done else {self.board.turn}
        self.feedback = None
        self.line_pos = 0              # séquences de coups : position dans la ligne
        self.pending = None            # réponse automatique de l'adversaire (coup, instant)
        self.player = self.board.turn
        if self.preview:
            self.view.movable = set()
            self.done = True                    # on peut feuilleter les étapes
            prog = self.app.progress
            why = (limit_message("lessons") if lesson_unlocked(prog, self.index)
                   else "Termine d'abord les leçons précédentes : elles se font dans l'ordre.")
            self.feedback = ("Aperçu seulement. " + why, GOLD)
        self.build_buttons()

    def update(self, dt):
        if self.pending and time.time() >= self.pending[1]:
            mv = self.board.from_uci(self.pending[0])
            self.pending = None
            if mv:
                self.board.push(mv)
            self.line_pos += 1
            self.view.movable = {self.player}

    @staticmethod
    def _accepted(entry):
        return entry if isinstance(entry, list) else [entry]

    def _line_move(self, m):
        """Exercice en plusieurs coups : on vérifie le coup attendu, puis l'adversaire répond."""
        line = self.s["goal"]["line"]
        last = self.line_pos == len(line) - 1
        ok = m.uci() in self._accepted(line[self.line_pos])
        self.board.push(m)
        if not ok and last and self.s["goal"].get("mate_end"):
            ok = self.board.is_checkmate()
        if not ok:
            self.board.pop()
            self.view.wrong(m.to)
            self.feedback = (self.s.get("hint") or "Ce n'est pas le coup attendu. Essaie encore !", RED)
            self.build_buttons()
            return
        self.line_pos += 1
        if self.line_pos >= len(line):
            self.done = True
            self.view.movable = set()
            self.view.marks = []
            self.feedback = (self.s.get("success", "Bravo !"), GREEN)
        else:
            self.view.movable = set()
            self.pending = (line[self.line_pos], time.time() + 0.7)
            self.feedback = ("Bon coup ! L'adversaire répond…", GREEN)
        self.build_buttons()

    @staticmethod
    def _sq(name):
        return (int(name[1]) - 1) * 8 + "abcdefgh".index(name[0])

    def build_buttons(self):
        a = self.app.assets
        bw = (PW - 10) // 2
        x, y = PX, 520
        last = self.step == len(self.lesson["steps"]) - 1
        self.buttons = [
            Button((x, y, bw, 42), "Précédent", self.prev, enabled=self.step > 0),
            Button((x + bw + 10, y, bw, 42), "Terminer" if last else "Suivant", self.next,
                   enabled=self.done, selected=self.done),
            Button((x, y + 52, bw, 42), "Recommencer", self.load_step),
            Button((x + bw + 10, y + 52, bw, 42), "Leçons", lambda: self.app.go(LessonListScene(self.app))),
        ]
        for b in self.buttons:
            b.font = a.f_small_b

    def prev(self):
        if self.step > 0:
            self.step -= 1
            self.load_step()

    def next(self):
        if not self.done:
            return
        if self.step < len(self.lesson["steps"]) - 1:
            self.step += 1
            self.load_step()
        elif self.preview:
            self.app.go(LessonListScene(self.app))
        else:
            if self.lesson["title"] not in self.app.progress["lessons"]:
                count_done_today(self.app.progress, "lessons")
            self.app.progress["lessons"].add(self.lesson["title"])
            save_progress(self.app.progress)
            lst = LessonListScene(self.app)
            nxt = self.index + 1
            if nxt < len(LESSONS) and lesson_playable(self.app.progress, nxt):
                lst.open(nxt)
            else:
                self.app.go(lst)                 # dernière leçon, ou limite du jour atteinte

    def user_move(self, m):
        if self.done or self.pending:
            return
        goal = self.s["goal"]
        if isinstance(goal, dict) and "line" in goal:
            self._line_move(m)
            return
        self.board.push(m)
        fail = "Ce n'est pas le coup attendu. Essaie encore !"
        if goal == "any":
            ok = True
        elif goal == "mate":
            ok = self.board.is_checkmate()
            if not ok and self.board.outcome() and self.board.outcome()[0] == "pat":
                fail = "Pat ! Le roi adverse ne peut plus bouger : ce serait nulle. Essaie encore !"
        elif goal == "no_mate":
            ok = not self._opponent_mates_in_one()
            if not ok:
                fail = "L'adversaire aurait encore un mat en un coup. Essaie encore !"
        elif isinstance(goal, dict) and "save" in goal:
            ok = self._piece_is_safe(self._sq(goal["save"]), m)
            if not ok:
                fail = "Ta pièce peut encore être prise. Essaie encore !"
        else:
            ok = m.uci() in goal
        if ok:
            self.done = True
            self.view.movable = set()
            self.view.marks = []
            self.feedback = (self.s.get("success", "Bravo !"), GREEN)
        else:
            self.board.pop()
            self.view.wrong(m.to)
            self.feedback = (fail, RED)
        self.build_buttons()

    def _opponent_mates_in_one(self):
        b = self.board
        for mv in b.legal_moves():
            b.push(mv, track=False)
            mate = b.is_checkmate()
            b.pop()
            if mate:
                return True
        return False

    def _piece_is_safe(self, square, move):
        """La pièce (qui était en `square`) ne peut plus être prise avec profit."""
        b = self.board
        where = move.to if move.frm == square else square
        piece = b.board[where]
        if piece is None:
            return False
        values = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 100}
        attackers = [values[b.board[mv.frm].upper()] for mv in b.legal_moves() if mv.to == where]
        if not attackers:
            return True
        defended = b.attacked(where, "w" if piece.isupper() else "b")
        return defended and min(attackers) >= values[piece.upper()]

    def handle(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                self.app.go(LessonListScene(self.app))
                return True
            if ev.key in (pygame.K_RIGHT, pygame.K_RETURN) and self.done:
                self.next()
                return True
            if ev.key == pygame.K_LEFT:
                self.prev()
                return True
        if super().handle(ev):
            return True
        return self.view.handle(ev)

    def draw(self, screen):
        a = self.app.assets
        self.view.draw(screen)
        rect = self.panel(screen, (PX, BY, PW, 440))
        info = "%s  ·  étape %d / %d" % (self.lesson["level"], self.step + 1, len(self.lesson["steps"]))
        screen.blit(a.f_tiny.render(info, True, TEXT_DIM), (rect.x + 16, rect.y + 14))
        y = rect.y + 38
        for line in wrap(self.lesson["title"], a.f_med_b, PW - 32):
            screen.blit(a.f_med_b.render(line, True, GOLD), (rect.x + 16, y))
            y += 30
        y += 8
        for line in wrap(self.s["text"], a.f_small, PW - 32):
            screen.blit(a.f_small.render(line, True, TEXT), (rect.x + 16, y))
            y += 23
        if self.feedback:
            y += 12
            text, col = self.feedback
            for line in wrap(text, a.f_small_b, PW - 32):
                screen.blit(a.f_small_b.render(line, True, col), (rect.x + 16, y))
                y += 23
        elif self.s["goal"] is not None:
            y += 12
            trait = "À toi de jouer (%s)." % color_name(self.board.turn)
            if isinstance(self.s["goal"], dict) and "line" in self.s["goal"]:
                n_player = (len(self.s["goal"]["line"]) + 1) // 2
                trait += "  Coup %d / %d." % (self.line_pos // 2 + 1, n_player)
            screen.blit(a.f_small_b.render(trait, True, GOLD), (rect.x + 16, y))
        # barre de progression
        n = len(self.lesson["steps"])
        bar = pygame.Rect(rect.x + 16, rect.bottom - 24, rect.w - 32, 8)
        pygame.draw.rect(screen, (40, 26, 16), bar, border_radius=4)
        filled = bar.copy()
        filled.w = int(bar.w * (self.step + (1 if self.done else 0)) / n)
        if filled.w:
            pygame.draw.rect(screen, GOLD, filled, border_radius=4)
        super().draw(screen)


# ======================================================================= app
class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Échecs")
        self.screen = pygame.display.set_mode((W, H))
        self.assets = Assets()
        pygame.display.set_icon(self.assets.pieces["N"])
        self.progress = load_progress()
        self._init_community()
        self.bg = self._background()
        pygame.key.start_text_input()
        self.scene = MenuScene(self) if self.progress.get("pseudo") else NameScene(self, first=True)
        self.running = True

    def _background(self):
        rnd = random.Random(3)
        surf = Assets._wood(BG, max(W, H), rnd, vertical=False)
        # vignette : bords assombris, centre légèrement éclairé
        surf = surf.subsurface(pygame.Rect(0, 0, W, H)).copy()
        vignette = pygame.Surface((W, H), pygame.SRCALPHA)
        cx, cy = W / 2.0, H / 2.0
        step = 8
        for y in range(0, H, step):
            for x in range(0, W, step):
                d = math.hypot((x - cx) / cx, (y - cy) / cy) / 1.42
                a = int(170 * max(0.0, d - 0.35) ** 1.6)
                if a:
                    vignette.fill((0, 0, 0, min(200, a)), (x, y, step, step))
        surf.blit(pygame.transform.smoothscale(
            pygame.transform.smoothscale(vignette, (W // 8, H // 8)), (W, H)), (0, 0))
        return surf

    def _init_community(self):
        """Crée la communauté au premier lancement, puis simule les parties jouées pendant ton absence."""
        prog = self.progress
        now = time.time()
        if not prog["players"]:
            mine = {prog["pseudo"].lower()} if prog.get("pseudo") else set()
            prog["players"] = create_pool(mine)
        elif prog.get("last_seen"):
            hours = max(0.0, (now - prog["last_seen"]) / 3600.0)
            simulate_activity(prog["players"], min(400, int(hours * 15)))
        prog["last_seen"] = now
        save_progress(prog)

    def go(self, scene):
        self.scene = scene

    def quit(self):
        self.running = False

    def frame(self, dt):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                if hasattr(self.scene, "on_exit"):
                    self.scene.on_exit()
                self.running = False
            else:
                self.scene.handle(ev)
        self.scene.update(dt)
        self.screen.blit(self.bg, (0, 0))
        self.scene.draw(self.screen)
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            self.frame(clock.tick(60) / 1000.0)
        pygame.quit()


if __name__ == "__main__":
    App().run()
