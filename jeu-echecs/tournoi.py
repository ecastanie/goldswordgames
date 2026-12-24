"""Tournois : un toutes les 10 minutes en journée, 16 joueurs, élimination directe.

- Tranches d'Elo de 500 points (on joue dans la tranche de son Elo pour la cadence du tournoi).
- La cadence tourne d'un créneau à l'autre : bullet, blitz, rapide.
- En cas de nulle : départage, une partie de 30 secondes chacun (couleurs inversées),
  rejouée jusqu'à ce qu'il y ait un vainqueur. Les départages ne comptent pas pour l'Elo.
- Gains en gold selon le classement final.
"""

import random
import time

from bots import BOT_MAX_RATING, Bot, CATEGORY_INFO, expected_score, new_player, record_result

SLOT_MINUTES = 10
FIRST_HOUR, LAST_HOUR = 8, 22            # premier tournoi 8 h 00, dernier 22 h 50
CADENCE_CYCLE = ["bullet", "blitz", "rapide"]
SIZE = 16
TIEBREAK_TC = (30, 0)                     # départage : 30 secondes chacun
# dernière tranche ouverte : les adversaires plafonnent à 1800 Elo (niveau max de l'IA)
BRACKETS = [(0, 499), (500, 999), (1000, 1499), (1500, 9999)]
ROUND_NAMES = ["Huitièmes de finale", "Quarts de finale", "Demi-finales", "Finale"]
# gain selon la place finale (1er, 2e, demi-finalistes = 3e, quarts = 5e, huitièmes = 9e)
PRIZES = {1: 100, 2: 50, 3: 25, 5: 10, 9: 0}
PLACE_NAMES = {1: "1er (vainqueur)", 2: "2e (finaliste)", 3: "Demi-finaliste", 5: "Quart de finaliste",
               9: "Huitième de finaliste"}
# tournois par jour selon l'abonnement (None = illimité)
DAILY_TOURNAMENTS = {None: 3, "essentiel": 6, "avance": 8, "plus": 10, "pro": 15, "elite": None}


def bracket_of(rating):
    for lo, hi in BRACKETS:
        if lo <= rating <= hi:
            return lo, hi
    return BRACKETS[-1]


def bracket_label(br):
    lo, hi = br
    if lo == 0:
        return "Moins de %d Elo" % (hi + 1)
    if hi >= 9999:
        return "%d Elo et plus" % lo
    return "%d à %d Elo" % (lo, hi)


def slot_cadence(start):
    """Cadence du tournoi qui commence à l'instant `start` (secondes depuis 1970)."""
    t = time.localtime(start)
    index = (t.tm_hour * 60 + t.tm_min) // SLOT_MINUTES
    return CADENCE_CYCLE[index % len(CADENCE_CYCLE)]


def upcoming_slots(now=None, count=6):
    """Prochains départs de tournoi (instants en secondes), uniquement en journée."""
    now = now or time.time()
    t = time.localtime(now)
    minute = (t.tm_min // SLOT_MINUTES + 1) * SLOT_MINUTES
    start = time.mktime((t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, 0, 0, 0, 0, -1)) + minute * 60
    slots = []
    while len(slots) < count:
        lt = time.localtime(start)
        if FIRST_HOUR <= lt.tm_hour <= LAST_HOUR:
            slots.append(start)
        start += SLOT_MINUTES * 60
    return slots


class Tournament:
    def __init__(self, cat, my_name, my_rating, start, pool, taken, rng=random):
        self.cat = cat
        self.start = start
        self.bracket = bracket_of(my_rating)
        self.rng = rng
        lo, hi = self.bracket
        # 15 adversaires de la communauté dans la tranche (de nouveaux joueurs arrivent s'il en manque)
        candidates = [p for p in pool if lo <= p["stats"][cat]["rating"] <= hi]
        rng.shuffle(candidates)
        chosen = candidates[:SIZE - 1]
        while len(chosen) < SIZE - 1:
            rec = new_player(rng.randint(max(100, lo), min(hi, lo + 499, BOT_MAX_RATING)), taken, rng, cat)
            pool.append(rec)
            chosen.append(rec)
        self.players = [{"name": my_name, "country": "", "rating": my_rating, "me": True}]
        for rec in chosen:
            self.players.append({"name": rec["name"], "country": rec["country"],
                                 "rating": rec["stats"][cat]["rating"], "record": rec})
        rng.shuffle(self.players)
        self.rounds = []          # liste de tours ; un tour = liste de matchs {a, b, white, winner}
        self.started = False
        self.place = None         # place finale du joueur (1, 2, 3, 5 ou 9)
        self.prize = None

    # ------------------------------------------------------------ déroulement
    def begin(self):
        self.started = True
        self._new_round(self.players)

    def _new_round(self, players):
        matches = []
        for i in range(0, len(players), 2):
            a, b = players[i], players[i + 1]
            matches.append({"a": a, "b": b, "white": self.rng.choice((a, b)), "winner": None})
        self.rounds.append(matches)

    @property
    def round_index(self):
        return len(self.rounds) - 1

    def my_match(self):
        """Match du joueur dans le tour en cours (None s'il est éliminé ou si tout est fini)."""
        if not self.rounds or self.place is not None:
            return None
        for m in self.rounds[-1]:
            if m["winner"] is None and (m["a"].get("me") or m["b"].get("me")):
                return m
        return None

    @staticmethod
    def opponent(m):
        return m["b"] if m["a"].get("me") else m["a"]

    def my_color(self, m):
        return "w" if m["white"].get("me") else "b"

    def opponent_bot(self, m):
        opp = self.opponent(m)
        bot = Bot(opp["rating"], self.rng, name=opp["name"], country=opp["country"])
        bot.record = opp.get("record")
        bot.category = self.cat
        return bot

    def report(self, my_result):
        """Résultat de mon match : 'win', 'draw' ou 'loss'. Les autres matchs du tour sont simulés."""
        m = self.my_match()
        me = m["a"] if m["a"].get("me") else m["b"]
        self.last_result = my_result
        if my_result == "draw":
            # nulle : on rejoue une partie de 30 secondes chacun, couleurs inversées
            m["tiebreaks"] = m.get("tiebreaks", 0) + 1
            m["white"] = m["b"] if m["white"] is m["a"] else m["a"]
            return
        winner = me if my_result == "win" else self.opponent(m)
        m["winner"] = winner
        if winner is not me:
            self.place = [9, 5, 3, 2][self.round_index]
        self._finish_round()
        if self.place is not None:
            # éliminé : on simule la fin du tournoi pour connaître le vainqueur
            while len(self.rounds[-1]) > 1 or self.rounds[-1][0]["winner"] is None:
                self._finish_round()
        self.prize = PRIZES[self.place] if self.place is not None else None

    def _simulate(self, m):
        a, b = m["a"], m["b"]
        draw = self.rng.random() < 0.08
        if draw:
            m["tiebreaks"] = 1          # départage en 30 s
        m["winner"] = a if self.rng.random() < expected_score(a["rating"], b["rating"]) else b
        # comme pour toi, la partie principale compte pour l'Elo des autres joueurs (pas le départage)
        score_a = 0.5 if draw else (1 if m["winner"] is a else 0)
        for p, q, s in ((a, b, score_a), (b, a, 1 - score_a)):
            if p.get("record") is not None:
                record_result(p["record"], self.cat, q["rating"], s)

    def _finish_round(self):
        for m in self.rounds[-1]:
            if m["winner"] is None and not (m["a"].get("me") or m["b"].get("me")):
                self._simulate(m)
        if any(m["winner"] is None for m in self.rounds[-1]):
            return
        winners = [m["winner"] for m in self.rounds[-1]]
        if len(winners) == 1:
            if winners[0].get("me"):
                self.place = 1
            return
        self._new_round(winners)

    @property
    def finished(self):
        return bool(self.rounds) and len(self.rounds[-1]) == 1 and self.rounds[-1][0]["winner"] is not None

    def champion(self):
        return self.rounds[-1][0]["winner"] if self.finished else None

    def cadence_name(self):
        info = CATEGORY_INFO[self.cat]
        return "%s %s" % (info["name"], info["time"])
