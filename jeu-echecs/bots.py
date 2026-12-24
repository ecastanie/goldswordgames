"""Adversaires classés : bots au comportement « humain » et calcul du classement Elo."""

import json
import re
import math
import os
import random

from ai import search, MATE, VALUES

START_RATING = 400
MIN_RATING = 100
RATING_RANGE = 100   # les adversaires sont à ±100 points du joueur


# ====================================================================== Elo
def expected_score(rating, opponent):
    """Score attendu (entre 0 et 1) du joueur contre l'adversaire."""
    return 1.0 / (1.0 + 10 ** ((opponent - rating) / 400.0))


K_FACTOR = 20


def k_factor(games_played=0):
    """Coefficient K constant : chaque partie compte autant, de la première à la dernière."""
    return K_FACTOR


def rating_change(rating, opponent, score, games_played):
    """Variation Elo. score : 1 victoire, 0.5 nulle, 0 défaite."""
    k = k_factor(games_played)
    return int(round(k * (score - expected_score(rating, opponent))))


def preview(rating, opponent, games_played):
    """Gains/pertes possibles : (victoire, nulle, défaite)."""
    return tuple(rating_change(rating, opponent, s, games_played) for s in (1, 0.5, 0))


# ============================================================ force et calibration
CALIBRATION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calibration.json")


def strength_params(s):
    """Réglages de l'IA pour une force s entre 0 (débutant total) et 1 (le plus fort possible).
    La réflexion est limitée en nombre de positions calculées, pas en secondes :
    la force ne dépend donc pas de la charge de l'ordinateur."""
    s = max(0.0, min(1.0, s))
    return {
        "max_depth": 1 + int(round(4 * s)),
        "max_nodes": int(1500 + 300000 * s ** 2),
        "max_time": 8.0,                          # simple garde-fou
        "noise": int(350 * (1 - s) ** 1.6),
        "blunder": 0.5 * (1 - s) ** 2.2,
        "rnd": 0.25 * (1 - s) ** 3,
    }


def book_depth(s):
    return int(2 + 10 * max(0.0, min(1.0, s)))   # demi-coups joués « de mémoire »


def _load_calibration():
    """Table [(elo, force)] produite par calibration.py. Sans elle : échelle approximative."""
    try:
        with open(CALIBRATION_FILE, encoding="utf-8") as f:
            table = json.load(f)["table"]
        table = sorted((float(e), float(s)) for e, s in table)
        if len(table) >= 2:
            return table
    except (OSError, ValueError, KeyError):
        pass
    return [(300.0, 0.0), (2000.0, 1.0)]


CALIBRATION = _load_calibration()


def elo_to_strength(elo):
    """Force s qui correspond à un Elo, par interpolation dans la table de calibration."""
    t = CALIBRATION
    if elo <= t[0][0]:
        return t[0][1]
    if elo >= t[-1][0]:
        return t[-1][1]
    for (e1, s1), (e2, s2) in zip(t, t[1:]):
        if e1 <= elo <= e2:
            return s1 + (s2 - s1) * (elo - e1) / (e2 - e1)
    return t[-1][1]


def max_calibrated_elo():
    return int(CALIBRATION[-1][0])


# ================================================================== pseudos
_FIRST = ["lucas", "emma", "hugo", "lea", "nathan", "chloe", "tom", "ines", "yanis", "sarah",
          "max", "julien", "marco", "anna", "karim", "kenji", "pablo", "olga", "ivan", "sven",
          "noah", "jade", "theo", "lina", "enzo", "manon", "rayan", "camille", "louis", "zoe",
          "mehdi", "clara", "arthur", "nina", "sacha", "elias", "maya", "victor", "leo", "ana"]
_WORDS = ["knight", "pion", "fou", "rook", "tigre", "loup", "panda", "ninja", "gambit", "blitz",
          "pawn", "bishop", "castle", "zugzwang", "echec", "tour", "cavalier", "dame", "roque",
          "fianchetto", "endgame", "tempo", "sicilienne", "caro", "patzer", "queen", "mate", "stalemate"]
_ADJ = ["dark", "petit", "grand", "super", "mister", "lazy", "crazy", "silent", "rapide", "fast",
        "the", "le", "el", "sir", "lord", "captain", "dr", "mega", "tiny", "angry", "chill", "sneaky"]
_COUNTRIES = ["FR", "FR", "FR", "BE", "CA", "CH", "US", "DE", "ES", "IT", "IN", "BR", "MA",
              "SN", "NL", "PL", "GB", "PT", "TN", "DZ", "AR", "MX", "SE", "NO", "JP", "UA"]


def random_pseudo(rng=random):
    name = rng.choice(_FIRST)
    word = rng.choice(_WORDS)
    adj = rng.choice(_ADJ)
    year = str(rng.randint(1972, 2012))
    num = str(rng.randint(1, 99))
    patterns = [
        lambda: name + "_" + year[-2:],
        lambda: name + year,
        lambda: adj.capitalize() + word.capitalize(),
        lambda: adj.capitalize() + word.capitalize() + num,
        lambda: word + "_" + name,
        lambda: name + word.capitalize(),
        lambda: name.capitalize() + "." + word,
        lambda: word.upper() + num,
        lambda: name + "_" + word + "_" + num,
        lambda: "xX" + word.capitalize() + "Xx",
        lambda: name[:3] + word[:4] + num,
    ]
    weights = [14, 12, 10, 10, 8, 10, 6, 5, 8, 2, 6]
    while True:
        pseudo = rng.choices(patterns, weights)[0]()
        if len(pseudo) <= 16:
            return pseudo


# ========================================================= petit répertoire
# Clé : coups joués depuis le début (UCI, séparés par des espaces).
BOOK = {
    "": [("e2e4", 40), ("d2d4", 35), ("g1f3", 10), ("c2c4", 10), ("e2e3", 3), ("b1c3", 2)],
    "e2e4": [("e7e5", 35), ("c7c5", 30), ("e7e6", 12), ("c7c6", 10), ("d7d6", 5), ("d7d5", 5), ("g8f6", 3)],
    "d2d4": [("d7d5", 40), ("g8f6", 40), ("e7e6", 10), ("c7c5", 5), ("f7f5", 5)],
    "c2c4": [("e7e5", 30), ("g8f6", 35), ("c7c5", 20), ("e7e6", 15)],
    "g1f3": [("d7d5", 40), ("g8f6", 40), ("c7c5", 20)],
    "e2e4 e7e5": [("g1f3", 80), ("f1c4", 10), ("b1c3", 10)],
    "e2e4 e7e5 g1f3": [("b8c6", 80), ("g8f6", 12), ("d7d6", 8)],
    "e2e4 e7e5 g1f3 b8c6": [("f1b5", 40), ("f1c4", 40), ("d2d4", 20)],
    "e2e4 e7e5 g1f3 b8c6 f1c4": [("f8c5", 55), ("g8f6", 45)],
    "e2e4 e7e5 g1f3 b8c6 f1b5": [("a7a6", 70), ("g8f6", 30)],
    "e2e4 c7c5": [("g1f3", 70), ("b1c3", 20), ("c2c3", 10)],
    "e2e4 c7c5 g1f3": [("d7d6", 45), ("b8c6", 35), ("e7e6", 20)],
    "e2e4 e7e6": [("d2d4", 90), ("d2d3", 10)],
    "e2e4 e7e6 d2d4": [("d7d5", 100)],
    "e2e4 c7c6": [("d2d4", 90), ("b1c3", 10)],
    "e2e4 c7c6 d2d4": [("d7d5", 100)],
    "d2d4 d7d5": [("c2c4", 60), ("g1f3", 25), ("c1f4", 15)],
    "d2d4 d7d5 c2c4": [("e7e6", 40), ("c7c6", 40), ("d5c4", 20)],
    "d2d4 g8f6": [("c2c4", 60), ("g1f3", 30), ("c1f4", 10)],
    "d2d4 g8f6 c2c4": [("e7e6", 50), ("g7g6", 50)],
}

GREETINGS = ["salut", "bonne chance !", "hi", "gl hf", "bonne partie", "slt", "hello", "bjr"]
WIN_MSGS = ["gg", "gg wp", "merci pour la partie", "gg !", "bien joué quand même"]
LOSS_MSGS = ["gg", "bien joué", "gg wp", "wow bien joué", "ah j'ai craqué... gg", "gg, bien vu"]
DRAW_MSGS = ["gg", "nulle méritée", "gg, partie serrée", "ok gg"]
RESIGN_MSGS = ["gg", "j'abandonne, bien joué", "trop fort gg", "c'est fini, gg"]
ACCEPT_DRAW_MSGS = ["ok", "d'accord", "ok nulle", "ça marche", "oui gg"]
REFUSE_DRAW_MSGS = ["non merci", "on continue", "non", "pas encore", "je joue la gagne"]
OFFER_DRAW_MSGS = ["nulle ?", "on fait nulle ?", "draw ?", "nulle ? ça bouge plus trop"]


def _level(rating):
    return max(0.0, min(1.0, (rating - 300) / 1700.0))


def _is_endgame(board):
    material = sum(VALUES[p.upper()] for p in board.board if p is not None and p not in "PpKk")
    return material <= 2600   # environ une tour + une pièce mineure de chaque côté, ou moins


def draw_response(board, rating, bot_color, bot_clock=None, human_clock=None, rng=random):
    """Le bot accepte-t-il la nulle ? Renvoie (accepte, délai de réponse, message éventuel)."""
    score = search(board, 2, 0.6)[1]
    if board.turn != bot_color:
        score = -score                        # score du point de vue du bot
    move_no = board.fullmove
    endgame = _is_endgame(board)
    if score <= -300:                         # il est en train de perdre : il saute sur l'occasion
        p = 0.9
    elif score <= 80:                         # position équilibrée
        if move_no < 15:
            p = 0.08                          # trop tôt, on joue encore
        elif endgame or abs(score) <= 40:
            p = 0.75
        else:
            p = 0.35
    elif score <= 250:                        # un peu mieux : il refuse presque toujours
        p = 0.12 if rating < 900 else 0.03
    else:                                     # il gagne : il refuse
        p = 0.03 if rating < 600 else 0.0
    if bot_clock is not None and human_clock is not None:
        if bot_clock < 30 and human_clock > 2 * bot_clock and score < 300:
            p = max(p, 0.85)                  # il est en crise de temps
        if human_clock < 20 and bot_clock > 60:
            p *= 0.2                          # il espère gagner au temps
    accept = rng.random() < p
    delay = rng.uniform(1.5, 4.5)
    if accept:
        msg = rng.choice(ACCEPT_DRAW_MSGS) if rng.random() < 0.6 else None
    else:
        msg = rng.choice(REFUSE_DRAW_MSGS) if rng.random() < 0.5 else None
    return accept, delay, msg


def bot_decision(bot, *arguments):
    """Décision d'un bot + sa mémoire (séries de mauvaises positions…), pour un calcul fait ailleurs."""
    decision = bot.decide(*arguments)
    return decision, {k: getattr(bot, k) for k in ("bad_streak", "even_streak", "last_offer_ply")}


# ====================================================================== bot
class Bot:
    def __init__(self, rating, rng=random, name=None, country=None):
        self.rating = cap_bot_rating(rating)
        self.name = name or random_pseudo(rng)
        self.country = country or rng.choice(_COUNTRIES)
        self.record = None              # fiche du joueur dans la communauté (classement)
        if name:
            # même joueur = même personnalité d'une partie à l'autre
            rng = random.Random(name.lower())
        self.chatty = rng.random()      # propension à écrire dans le chat
        self.resigns = rng.random() < (0.35 + 0.5 * min(1.0, self.rating / 1500.0))
        # Plus le bot est fort, plus il joue vite (x1.5 à 300 Elo, x0.5 à 2000 Elo),
        # avec une petite variation personnelle.
        level = max(0.0, min(1.0, (self.rating - 300) / 1700.0))
        self.speed = (1.5 - 1.0 * level) * rng.uniform(0.85, 1.15)
        self.bad_streak = 0
        self.even_streak = 0
        self.last_offer_ply = -100
        # seuil d'abandon : un bot fort abandonne plus tôt (-600) qu'un faible (-1000)
        self.resign_threshold = -(1000 - 400 * _level(self.rating))
        self.set_strength(elo_to_strength(self.rating))

    def set_strength(self, s):
        self.strength = s
        self.params = strength_params(s)
        self.book_depth = book_depth(s)

    # -------------------------------------------------------------- choix
    def _book_move(self, board):
        if len(board.stack) >= self.book_depth or random.random() < 0.08:
            return None
        key = " ".join(entry[0].uci() for entry in board.stack)
        options = BOOK.get(key)
        if not options:
            return None
        uci = random.choices([o[0] for o in options], [o[1] for o in options])[0]
        return board.from_uci(uci)

    def decide(self, board, clock_left=None, increment=0, opp_clock=None, base_time=600):
        """Renvoie un dict : move (ou None), resign, offer_draw, delay (temps « humain » visé).
        base_time : temps initial de la cadence (60 bullet, 180 blitz, 600 rapide)."""
        self.base_time = base_time
        book = self._book_move(board)
        if book:
            return {"move": book, "resign": False, "offer_draw": False,
                    "delay": self._think_time(board, book, clock_left, increment, True)}
        params = dict(self.params)
        if clock_left is not None:
            # en bullet / blitz, le bot n'a pas le temps de tout calculer : comme un humain
            budget = clock_left / max(20, 40 - len(board.stack) // 2)
            params["max_time"] = max(0.15, min(params["max_time"], budget * 0.8))
        move, score = search(board, **params)
        if move is None:
            return {"move": None, "resign": False, "offer_draw": False, "delay": 0}
        if self._wants_to_resign(score, opp_clock):
            return {"move": None, "resign": True, "offer_draw": False, "delay": random.uniform(2.0, 6.0)}
        return {"move": move, "resign": False,
                "offer_draw": self._wants_draw(board, move, score, opp_clock),
                "delay": self._think_time(board, move, clock_left, increment, False)}

    def _wants_to_resign(self, score, opp_clock):
        """Abandon à un moment logique : position perdue depuis plusieurs coups, ou mat inévitable."""
        mated = score <= -MATE + 200
        if score <= self.resign_threshold:
            self.bad_streak += 1
        else:
            self.bad_streak = 0
        if not self.resigns:
            return False                      # certains jouent toujours jusqu'au mat
        if opp_clock is not None and opp_clock < 15:
            return False                      # l'adversaire peut encore perdre au temps
        if mated and self.rating >= 900:
            return random.random() < 0.7      # il voit le mat arriver
        return self.bad_streak >= 2 and random.random() < 0.45

    def _wants_draw(self, board, move, score, opp_clock):
        """Proposition de nulle quand la partie est équilibrée et ne bouge plus."""
        ply = len(board.stack)
        self.even_streak = self.even_streak + 1 if abs(score) <= 40 else 0
        if ply < 50 or ply - self.last_offer_ply < 20:
            return False                      # pas avant le 25e coup, ni deux fois de suite
        if opp_clock is not None and opp_clock < 30 and score > -100:
            return False                      # l'adversaire est presque au temps : on joue
        board.push(move)
        repeated = board.rep.get(board.key(), 0) >= 2
        board.pop()
        r = random.random()
        offer = ((repeated and score <= 30 and r < 0.6)
                 or (self.even_streak >= 4 and r < 0.3)
                 or (_is_endgame(board) and -250 <= score <= -60 and ply >= 70 and r < 0.15))
        if offer:
            self.last_offer_ply = ply
        return offer

    def draw_response(self, board, bot_color, bot_clock=None, human_clock=None):
        return draw_response(board, self.rating, bot_color, bot_clock, human_clock)

    def offer_message(self):
        return random.choice(OFFER_DRAW_MSGS) if random.random() < 0.5 + 0.4 * self.chatty else None

    def _think_time(self, board, move, clock_left, increment, in_book):
        n_moves = len(board.stack) // 2
        last = board.last_move
        recapture = last is not None and move.to == last.to and board.board[move.to] is not None
        if in_book:
            base = random.uniform(1.0, 3.0)
        elif len(board.legal_moves()) == 1:
            base = random.uniform(1.0, 2.0)
        else:
            base = random.lognormvariate(math.log(5.0), 0.55)   # ~5 s en médiane
            if n_moves < 8:
                base *= 0.6
            if recapture:
                base *= 0.5
            if random.random() < 0.07:      # de temps en temps, une longue réflexion
                base *= random.uniform(2.0, 3.0)
        if board.in_check():                # en échec, on réfléchit plus longtemps
            base *= random.uniform(1.4, 1.9)
        base *= self.speed
        # plus la cadence est courte, plus on joue vite (sans jouer instantanément)
        bt = getattr(self, "base_time", 600)
        base *= 0.32 if bt <= 60 else (0.6 if bt <= 180 else 1.0)
        if clock_left is not None:
            moves_left = max(15, 40 - n_moves)
            budget = clock_left / moves_left + 0.8 * increment
            base = min(base, budget * 1.6, clock_left * 0.12)
        bt = getattr(self, "base_time", 600)
        floor = self.speed * (0.45 if bt <= 60 else (0.6 if bt <= 180 else 0.6))
        return max(floor, base)

    # -------------------------------------------------------------- chat
    def greeting(self):
        return random.choice(GREETINGS) if random.random() < 0.25 + 0.5 * self.chatty else None

    def chat_reply(self, text, game_over=False, rng=random):
        """Réponse du bot à un message du joueur dans le chat (ou None : il ne répond pas toujours,
        comme un vrai joueur concentré sur sa partie)."""
        return chat_reply(text, self.chatty, game_over, rng)

    def farewell(self, bot_result):
        """bot_result : 'win', 'loss', 'draw' ou 'resign'."""
        if random.random() > 0.35 + 0.6 * self.chatty:
            return None
        pool = {"win": WIN_MSGS, "loss": LOSS_MSGS, "draw": DRAW_MSGS, "resign": RESIGN_MSGS}[bot_result]
        return random.choice(pool)


# réponses du chat : (mots-clés, réponses possibles), du plus précis au plus général
_CHAT_RULES = [
    (("bonne chance", "gl", "hf", "bonne partie"), ["merci, toi aussi", "gl hf", "merci !", "toi aussi"]),
    (("salut", "bonjour", "bjr", "slt", "hello", "coucou", "yo", "hey", "bonsoir", "hi"),
     ["salut", "slt", "bonjour !", "hello", "yo", "salut ça va ?"]),
    (("gg", "bien joué", "bien joue", "wp", "bravo"), ["gg", "merci !", "gg wp", "merci, toi aussi"]),
    (("merci",), ["de rien", "avec plaisir", "np"]),
    (("ça va", "ca va", "cv"), ["ça va et toi ?", "tranquille", "oui et toi ?", "ça va bien"]),
    (("lol", "mdr", "haha", "ptdr", "xd"), ["mdr", "haha", "lol", "^^"]),
    (("nulle", "draw"), ["utilise le bouton nulle", "propose avec le bouton", "on verra"]),
    (("vite", "dépêche", "depeche", "temps"), ["je réfléchis !", "deux secondes", "patience ^^"]),
    (("nul", "noob", "naze", "pourri"), ["...", "on verra à la fin", "ok"]),
    (("d'où", "d'ou", "pays", "tu viens"), ["de mon canapé ^^", "je dis pas", "loin"]),
    (("âge", "age"), ["je dis pas ^^", "assez vieux pour jouer"]),
    (("?",), ["je sais pas", "hmm", "peut-être", "aucune idée", "concentré là ^^"]),
]
_CHAT_FALLBACK = ["ok", "^^", "haha", "oui", "chut je réfléchis", "mdr", "concentré là"]


def chat_reply(text, chatty=0.5, game_over=False, rng=random):
    t = " %s " % text.lower()
    for keys, answers in _CHAT_RULES:
        for k in keys:
            # mots courts (gg, gl, yo…) : mot entier seulement, pour ne pas les trouver dans « yoga »
            hit = re.search(r"(?<!\w)%s(?!\w)" % re.escape(k), t) if k.isalpha() and len(k) <= 4 else k in t
            if hit:
                if rng.random() < 0.55 + 0.4 * chatty:
                    return rng.choice(answers)
                return None
    if rng.random() < (0.45 if game_over else 0.25) + 0.3 * chatty:
        return rng.choice(_CHAT_FALLBACK)
    return None


# ============================================================ communauté de joueurs
POOL_SIZE = 80


def unique_pseudo(taken, rng=random):
    """Pseudo qui n'est utilisé par personne (comparaison sans tenir compte des majuscules)."""
    while True:
        name = random_pseudo(rng)
        if name.lower() not in taken:
            taken.add(name.lower())
            return name


CATEGORIES = ["bullet", "blitz", "rapide"]
CATEGORY_INFO = {
    "bullet": {"name": "Bullet", "time": "1 min", "tc": (60, 0)},
    "blitz": {"name": "Blitz", "time": "3 min", "tc": (180, 0)},
    "rapide": {"name": "Rapide", "time": "10 min", "tc": (600, 0)},
}


# Niveau maximal réel de l'IA mesuré contre Stockfish (~1733) : les bots ne dépassent pas 1800 Elo,
# pour que l'Elo affiché corresponde toujours à leur vraie force.
BOT_MAX_RATING = 1800


def cap_bot_rating(r):
    return max(MIN_RATING, min(BOT_MAX_RATING, int(r)))


def empty_stats(rating=START_RATING):
    return {"rating": int(rating), "games": 0, "wins": 0, "draws": 0, "losses": 0}


def _fake_history(stats, rng):
    stats["games"] = rng.randint(3, 400)
    w = int(stats["games"] * rng.uniform(0.35, 0.55))
    d = int(stats["games"] * rng.uniform(0.02, 0.12))
    stats["wins"], stats["draws"], stats["losses"] = w, d, stats["games"] - w - d


def _category_ratings(base, rng):
    """Un même joueur n'a pas le même niveau dans chaque cadence."""
    return {"rapide": base,
            "blitz": base + rng.gauss(-20, 80),
            "bullet": base + rng.gauss(-50, 110)}


def new_player(rating, taken, rng=random, cat="rapide"):
    ratings = _category_ratings(rating, rng)
    shift = rating - ratings[cat]          # la cadence demandée a exactement l'Elo voulu
    stats = {c: empty_stats(cap_bot_rating(r + shift)) for c, r in ratings.items()}
    return {"name": unique_pseudo(taken, rng), "country": rng.choice(_COUNTRIES), "stats": stats}


def create_pool(taken, size=POOL_SIZE, rng=random):
    """Joueurs de la communauté : niveaux variés, de débutant à expert."""
    pool = []
    for _ in range(size):
        rating = max(150, min(BOT_MAX_RATING, int(rng.gauss(1000, 380))))
        player = new_player(rating, taken, rng)
        for st in player["stats"].values():
            _fake_history(st, rng)
        pool.append(player)
    return pool


def migrate_player(p, rng=random):
    """Anciennes fiches (un seul Elo) : l'Elo existant devient l'Elo rapide."""
    if "stats" in p:
        for st in p["stats"].values():
            st["rating"] = cap_bot_rating(st["rating"])
        return p
    rapide = {k: p.get(k, 0) for k in ("rating", "games", "wins", "draws", "losses")}
    ratings = _category_ratings(rapide["rating"], rng)
    rapide["rating"] = cap_bot_rating(rapide["rating"])
    stats = {"rapide": rapide}
    for c in ("blitz", "bullet"):
        stats[c] = empty_stats(cap_bot_rating(ratings[c]))
        _fake_history(stats[c], rng)
    return {"name": p["name"], "country": p["country"], "stats": stats}


def record_result(player, cat, opponent_rating, score):
    """Met à jour la fiche d'un joueur dans une cadence. score : 1, 0.5 ou 0."""
    st = player["stats"][cat]
    delta = rating_change(st["rating"], opponent_rating, score, st["games"])
    st["rating"] = cap_bot_rating(st["rating"] + delta)
    st["games"] += 1
    st[{1: "wins", 0.5: "draws", 0: "losses"}[score]] += 1
    return delta


def simulate_activity(pool, n_games, rng=random):
    """Parties jouées entre les autres joueurs pendant ton absence : le classement bouge."""
    if len(pool) < 2:
        return
    for _ in range(n_games):
        cat = rng.choice(CATEGORIES)
        a = rng.choice(pool)
        ra = a["stats"][cat]["rating"]
        near = [p for p in pool if p is not a and abs(p["stats"][cat]["rating"] - ra) <= 200] or \
            [p for p in pool if p is not a]
        b_ = rng.choice(near)
        rb = b_["stats"][cat]["rating"]
        if rng.random() < 0.08:
            sa = 0.5
        else:
            sa = 1 if rng.random() < expected_score(ra, rb) else 0
        record_result(a, cat, rb, sa)
        record_result(b_, cat, ra, 1 - sa)


def find_opponent(player_rating, pool, taken, cat="rapide", rng=random):
    """Adversaire de la communauté entre (Elo - 100) et (Elo + 100) dans la cadence choisie.
    S'il n'y en a aucun, un nouveau joueur (au pseudo unique) rejoint la communauté."""
    # au-delà de 1800, on affronte les meilleurs bots (1700 à 1800)
    ref = min(player_rating, BOT_MAX_RATING)
    lo = max(MIN_RATING, ref - RATING_RANGE)
    hi = min(BOT_MAX_RATING, ref + RATING_RANGE)
    candidates = [p for p in pool if lo <= p["stats"][cat]["rating"] <= hi]
    if candidates:
        record = rng.choice(candidates)
    else:
        record = new_player(rng.randint(lo, hi), taken, rng, cat)
        pool.append(record)
    bot = Bot(record["stats"][cat]["rating"], rng, name=record["name"], country=record["country"])
    bot.record = record
    bot.category = cat
    return bot
