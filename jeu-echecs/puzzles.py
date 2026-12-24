"""Problèmes d'échecs : chaque solution est la ligne principale en notation UCI
(coups du joueur et réponses de l'adversaire en alternance).
Sur le dernier coup, tout coup qui fait mat est accepté.

Les 11 premiers problèmes sont faits à la main ; les autres ont été trouvés dans des parties
entre bots et vérifiés par le moteur (outils/generer_problemes.py, outils/choisir_problemes.py).
Tous sont triés du plus facile au plus difficile et se font dans l'ordre."""

import json
import os

from engine import Board

_ORIGINAL = [
    # ------------------------------------------------------------ mat en 1
    {"title": "Le mat du couloir", "mate_in": 1,
     "fen": "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1",
     "solution": ["a1a8"],
     "hint": "Le roi noir est enfermé derrière ses propres pions."},
    {"title": "Le coup du berger", "mate_in": 1,
     "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4",
     "solution": ["h5f7"],
     "hint": "La case f7 n'est défendue que par le roi."},
    {"title": "Le mat du sot", "mate_in": 1,
     "fen": "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq g3 0 2",
     "solution": ["d8h4"],
     "hint": "Les Noirs jouent. La diagonale e1-h4 est grande ouverte."},
    {"title": "Le mat étouffé", "mate_in": 1,
     "fen": "6rk/6pp/8/6N1/8/8/8/6K1 w - - 0 1",
     "solution": ["g5f7"],
     "hint": "Le roi noir est entouré par ses propres pièces."},
    {"title": "Le mat arabe", "mate_in": 1,
     "fen": "7k/p7/5N2/8/8/8/8/1K4R1 w - - 0 1",
     "solution": ["g1g8"],
     "hint": "Le cavalier contrôle h7 et g8."},
    # ------------------------------------------------------------ mat en 2
    {"title": "L'escalier", "mate_in": 2,
     "fen": "4k3/8/8/8/8/8/1R6/R5K1 w - - 0 1",
     "solution": ["b2b7", "e8f8", "a1a8"],
     "hint": "Une tour coupe une rangée, l'autre donne le mat."},
    {"title": "Sacrifice de dame", "mate_in": 2,
     "fen": "r6k/6pp/7N/8/2Q5/8/6PP/6K1 w - - 0 1",
     "solution": ["c4g8", "a8g8", "h6f7"],
     "hint": "Forcez la tour noire à boucher la case g8."},
    {"title": "Tours doublées", "mate_in": 2,
     "fen": "3r2k1/5ppp/1q6/8/8/8/3R1PPP/3R2K1 w - - 0 1",
     "solution": ["d2d8", "b6d8", "d1d8"],
     "hint": "Deux tours valent mieux qu'une sur la colonne ouverte."},
    {"title": "Les Noirs contre-attaquent", "mate_in": 2,
     "fen": "3r2k1/3r1ppp/8/8/8/1Q6/5PPP/3R2K1 b - - 0 1",
     "solution": ["d7d1", "b3d1", "d8d1"],
     "hint": "Les Noirs jouent. La première rangée blanche est faible."},
    # ------------------------------------------------------------ mat en 3
    {"title": "Le legs de Philidor", "mate_in": 3,
     "fen": "5rk1/5Npp/8/8/2Q5/8/6PP/6K1 w - - 0 1",
     "solution": ["f7h6", "g8h8", "c4g8", "f8g8", "h6f7"],
     "hint": "Échec double, sacrifice, puis mat étouffé."},
    {"title": "Le mat d'Anastasie", "mate_in": 3,
     "fen": "5rk1/5ppp/8/3N3Q/8/4R3/5PPP/6K1 w - - 0 1",
     "solution": ["d5e7", "g8h8", "h5h7", "h8h7", "e3h3"],
     "hint": "Le cavalier chasse le roi dans le coin, la dame se sacrifie."},
]


# identifiants des 11 problèmes des premières versions (dans leur ordre d'origine)
ORIGINAL_PUZZLE_IDS = [p["fen"] for p in _ORIGINAL]

# Ces thèmes sont enseignés dans les leçons (souvent avec la même position) : on ne les garde pas
# comme problèmes, pour que les problèmes soient toujours des exercices nouveaux.
_TAUGHT_IN_LESSONS = {"Le mat du couloir", "Le coup du berger", "Le mat étouffé", "L'escalier",
                      "Sacrifice de dame", "Le legs de Philidor"}
HANDMADE = [p for p in _ORIGINAL if p["title"] not in _TAUGHT_IN_LESSONS]


def lesson_positions():
    """Toutes les positions vues dans les leçons (y compris pendant les séquences de coups)."""
    from lessons import LESSONS
    seen = set()
    for lesson in LESSONS:
        for step in lesson["steps"]:
            b = Board(step["fen"])
            seen.add(b.fen().split()[0])
            goal = step["goal"]
            if isinstance(goal, dict) and "line" in goal:
                for entry in goal["line"]:
                    u = entry[0] if isinstance(entry, list) else entry
                    m = b.from_uci(u)
                    if m is None:
                        break
                    b.push(m)
                    seen.add(b.fen().split()[0])
    return seen

GENERATED_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "problemes_generes.json")

_PIECE_NAMES = {"K": "ton roi", "Q": "ta dame", "R": "une de tes tours", "B": "un de tes fous",
                "N": "un de tes cavaliers", "P": "un de tes pions"}


def _hint(p):
    """Indice automatique : quelle pièce joue, et s'agit-il d'un échec ou d'une capture ?"""
    b = Board(p["fen"])
    m = b.from_uci(p["solution"][0])
    piece = b.board[m.frm].upper()
    capture = b.board[m.to] is not None
    b.push(m)
    check = b.in_check()
    text = "Le premier coup est joué par %s." % _PIECE_NAMES[piece]
    if capture:
        text += " C'est une capture."
    if check:
        text += " Il donne échec."
    elif p["mate_in"] > 1:
        text += " Attention : ce n'est PAS un échec !"
    return text


def _difficulty(p):
    b = Board(p["fen"])
    m = b.from_uci(p["solution"][0])
    quiet = b.board[m.to] is None
    b.push(m)
    if not b.in_check() and quiet:
        quiet_bonus = 40
    else:
        quiet_bonus = 0
    sacrifice = 25 if b.attacked(m.to, b.turn) else 0
    pieces = sum(1 for x in b.board if x)
    return p["mate_in"] * 1000 + quiet_bonus + sacrifice + pieces


def _load():
    puzzles = [dict(p, id=p["fen"]) for p in HANDMADE]
    try:
        with open(GENERATED_FILE, encoding="utf-8") as f:
            generated = json.load(f)
    except (OSError, ValueError):
        generated = []
    for p in generated:
        q = dict(p, id=p["fen"])
        q.setdefault("hint", _hint(q))
        puzzles.append(q)
    puzzles.sort(key=_difficulty)
    seen = lesson_positions()         # jamais la même position qu'une leçon
    result = []
    for p in puzzles:
        key = p["fen"].split()[0]
        if key not in seen:
            seen.add(key)
            result.append(p)
    for n, p in enumerate(result, 1):
        p.setdefault("title", "Mat en %d" % p["mate_in"])
        if not p["title"] or p["title"].startswith("Mat en"):
            p["title"] = "Problème n°%d — mat en %d" % (n, p["mate_in"])
    return result


PUZZLES = _load()
