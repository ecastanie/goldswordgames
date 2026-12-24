"""Bilan de partie : analyse de chaque coup et explications du coach IA.

1. analyse_game() évalue chaque position de la partie (Stockfish si présent, sinon notre IA).
2. classify() donne une catégorie à chaque coup (brillant, meilleur, imprécision, gaffe…)
   à partir de la perte de « chances de gain » causée par le coup.
3. explain() rédige l'explication du coach : ce que fait le coup, ce qu'il menace ou laisse,
   comment l'évaluation change, quel était le meilleur coup et pourquoi.
"""

import math
import os
import random
import subprocess
import threading

import plateforme
from engine import Board, sq_name, FRENCH
from ai import search, MATE
from bots import BOOK

HERE = os.path.dirname(os.path.abspath(__file__))
STOCKFISH = os.path.join(HERE, "outils", "stockfish")
COACH_NAME = "Kaïa"

VAL = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 0}
PIECE_NAME = {"P": "pion", "N": "cavalier", "B": "fou", "R": "tour", "Q": "dame", "K": "roi"}
PIECE_ART = {"P": "le pion", "N": "le cavalier", "B": "le fou", "R": "la tour", "Q": "la dame", "K": "le roi"}
PIECE_UN = {"P": "un pion", "N": "un cavalier", "B": "un fou", "R": "une tour", "Q": "la dame", "K": "le roi"}

# catégories : (id, nom affiché, couleur, symbole)
CLASSES = {
    "brillant": ("Brillant", (38, 190, 180), "!!"),
    "tres_bon": ("Très bon coup", (90, 150, 220), "!"),
    "meilleur": ("Meilleur coup", (130, 190, 70), "*"),
    "excellent": ("Excellent", (110, 175, 80), "+"),
    "bon": ("Bon coup", (140, 165, 110), "ok"),
    "theorique": ("Théorique", (170, 130, 95), "th"),
    "force": ("Forcé", (140, 140, 140), "->"),
    "imprecision": ("Imprécision", (240, 200, 60), "?!"),
    "erreur": ("Erreur", (240, 140, 50), "?"),
    "manque": ("Occasion manquée", (230, 110, 120), "x"),
    "gaffe": ("Gaffe", (225, 60, 55), "??"),
}
CLASS_ORDER = ["brillant", "tres_bon", "meilleur", "excellent", "bon", "theorique", "force",
               "imprecision", "erreur", "manque", "gaffe"]


# ================================================================ évaluations
class Eval:
    """Évaluation d'une position, toujours du point de vue des Blancs."""

    def __init__(self, cp=0, mate=None):
        self.cp, self.mate = cp, mate

    def win(self, color):
        """Chances de gain (0 à 1) pour `color`."""
        if self.mate is not None:
            p = 1.0 if self.mate > 0 else 0.0
        else:
            p = 1.0 / (1.0 + math.exp(-0.00368208 * self.cp))
        return p if color == "w" else 1.0 - p

    def text(self):
        if self.mate is not None:
            return ("#%d" % abs(self.mate)) if self.mate > 0 else ("#-%d" % abs(self.mate))
        v = self.cp / 100.0
        return ("%+.1f" % v).replace(".", ",")

    def bar(self):
        """Part de la barre d'évaluation pour les Blancs (0 à 1)."""
        if self.mate is not None:
            return 1.0 if self.mate > 0 else 0.0
        return max(0.03, min(0.97, 0.5 + 0.5 * math.tanh(self.cp / 600.0)))


def _read_lines(output, white_to_move):
    """Résultat d'une analyse Stockfish (texte UCI) : [(Eval, [coups])], meilleur coup d'abord."""
    lines = {}
    for line in output:
        if line.startswith("info") and " pv " in line and " score " in line:
            tok = line.split()
            k = int(tok[tok.index("multipv") + 1]) if "multipv" in tok else 1
            i = tok.index("score")
            kind, val = tok[i + 1], int(tok[i + 2])
            pv = tok[tok.index("pv") + 1:]
            sign = 1 if white_to_move else -1
            ev = Eval(mate=sign * val) if kind == "mate" else Eval(cp=sign * val)
            lines[k] = (ev, pv)
    return [lines[k] for k in sorted(lines)]


class _Stockfish:
    def __init__(self):
        self.p = subprocess.Popen([STOCKFISH], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self._send("uci")
        self._wait("uciok")
        for opt in ("Threads value 2", "Hash value 64", "MultiPV value 2"):
            self._send("setoption name " + opt)
        self._send("isready")
        self._wait("readyok")

    def _send(self, cmd):
        self.p.stdin.write(cmd + "\n")
        self.p.stdin.flush()

    def _wait(self, prefix):
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("Stockfish s'est arrêté")
            if line.startswith(prefix):
                return line

    def analyse(self, fen, white_to_move):
        self._send("position fen " + fen)
        self._send("go depth 14 movetime 350")
        output = []
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("Stockfish s'est arrêté")
            if line.startswith("bestmove"):
                break
            output.append(line)
        return _read_lines(output, white_to_move)

    def close(self):
        try:
            self._send("quit")
            self.p.wait(timeout=3)
        except Exception:
            self.p.kill()


def _own_engine(board):
    """Analyse de secours avec notre propre IA (moins forte, sans 2e meilleur coup)."""
    move, score = search(board, 4, 0.5)
    if move is None:
        return []
    sign = 1 if board.turn == "w" else -1
    if abs(score) >= MATE - 100:
        plies = MATE - abs(score)
        ev = Eval(mate=sign * (1 if score > 0 else -1) * max(1, (plies + 1) // 2))
    else:
        ev = Eval(cp=sign * score)
    return [(ev, [move.uci()])]


class _WebResults:
    """Navigateur : résultats de Stockfish calculés à l'avance, position par position."""

    def __init__(self):
        self.lines = {}

    async def prepare(self, ucis, progress, stop):
        board, positions = Board(), []
        for uci in list(ucis) + [None]:
            if not board.outcome():
                positions.append((board.fen(), board.turn == "w"))
            if uci:
                board.push(board.from_uci(uci))
        for i, (fen, white) in enumerate(positions):
            if stop():
                return
            output = await plateforme.js.analyserStockfish(fen)
            self.lines[fen] = _read_lines(output.split("\n"), white)
            progress((i + 1) / float(len(positions)))

    def analyse(self, fen, white_to_move):
        return self.lines.get(fen, [])

    def close(self):
        pass


def analyse_game(ucis, progress=None, stop=None, sf=None):
    """Analyse toutes les positions de la partie. Renvoie une liste (une entrée par position) :
    {"eval": Eval, "best": uci ou None, "pv": [uci], "second": Eval ou None}.
    progress(f) est appelé avec l'avancement (0 à 1) ; stop() permet d'interrompre."""
    board = Board()
    if sf is None and not plateforme.WEB and os.access(STOCKFISH, os.X_OK):
        try:
            sf = _Stockfish()
        except Exception:
            sf = None
    out = []
    try:
        n = len(ucis) + 1
        for i in range(n):
            if stop and stop():
                return None
            res = board.outcome()
            if res and res[0] == "mat":
                winner = res[1]
                out.append({"eval": Eval(mate=(1 if winner == "w" else -1) * 0), "best": None, "pv": [],
                            "second": None, "mated": winner})
            elif res:
                out.append({"eval": Eval(cp=0), "best": None, "pv": [], "second": None})
            else:
                lines = sf.analyse(board.fen(), board.turn == "w") if sf else _own_engine(board)
                if not lines:
                    out.append({"eval": Eval(cp=0), "best": None, "pv": [], "second": None})
                else:
                    out.append({"eval": lines[0][0], "best": lines[0][1][0], "pv": lines[0][1][:8],
                                "second": lines[1][0] if len(lines) > 1 else None})
            if progress:
                progress((i + 1) / float(n))
            if i < len(ucis):
                board.push(board.from_uci(ucis[i]))
    finally:
        if sf:
            sf.close()
    # position de mat : la valeur « mat » doit favoriser le gagnant
    for e in out:
        if e.get("mated"):
            e["eval"] = Eval(mate=1 if e["mated"] == "w" else -1)
    return out


def engine_name():
    return "Stockfish" if plateforme.WEB or os.access(STOCKFISH, os.X_OK) else "l'IA du jeu"


# ================================================================ outils d'échiquier
def _color(p):
    return "w" if p.isupper() else "b"


def _other(c):
    return "b" if c == "w" else "w"


def attackers(board, s, by):
    """Cases des pièces de `by` qui attaquent s (coups pseudo-légaux suffisants ici)."""
    saved = board.turn
    board.turn = by
    res = []
    target = board.board[s]
    # on place temporairement une pièce « ennemie » de `by` sur la case : on voit ainsi les prises
    # possibles, y compris les défenseurs d'une pièce de son propre camp
    board.board[s] = "p" if by == "w" else "P"
    for m in board.pseudo_moves(captures_only=True):
        if m.to == s and m.frm not in res:
            res.append(m.frm)
    board.board[s] = target
    board.turn = saved
    return res


def hanging(board, color):
    """Pièces de `color` en prise : attaquées et pas assez défendues (ou attaquées par moins cher)."""
    out = []
    for s, p in enumerate(board.board):
        if p is None or _color(p) != color or p in "Kk":
            continue
        att = attackers(board, s, _other(color))
        if not att:
            continue
        cheapest = min(VAL[board.board[a].upper()] for a in att)
        defended = attackers(board, s, color)
        if not defended or cheapest < VAL[p.upper()]:
            out.append(s)
    return out


def material(board, color):
    return sum(VAL[p.upper()] for p in board.board if p and _color(p) == color)


def _pv_swing(board, pv, color, plies=6):
    """Matériel gagné par `color` le long de la variante pv (en points)."""
    b = board.copy()
    before = material(b, color) - material(b, _other(color))
    for u in pv[:plies]:
        m = b.from_uci(u)
        if m is None:
            break
        b.push(m, track=False)
    return material(b, color) - material(b, _other(color)) - before


def san_line(board, pv, n=5):
    b = board.copy()
    out = []
    for u in pv[:n]:
        m = b.from_uci(u)
        if m is None:
            break
        prefix = ("%d. " % b.fullmove) if b.turn == "w" else ("%d... " % b.fullmove if not out else "")
        out.append(prefix + b.san(m))
        b.push(m, track=False)
    return " ".join(out)


def in_book(ucis, i):
    key = " ".join(ucis[:i])
    opts = BOOK.get(key)
    return bool(opts) and ucis[i] in [o[0] for o in opts]


# ================================================================ catégories
def classify(ucis, an):
    """Catégorie, précision et pertes de chaque coup."""
    board = Board()
    res = []
    prev_class = None
    for i, u in enumerate(ucis):
        mover = board.turn
        before, after = an[i], an[i + 1]
        wb = before["eval"].win(mover)
        wa = after["eval"].win(mover)
        loss = max(0.0, wb - wa)
        acc = max(0.0, min(100.0, 103.1668 * math.exp(-0.04354 * loss * 100) - 3.1669))
        legal = board.legal_moves()
        move = board.from_uci(u)
        best = before["best"]
        if len(legal) == 1:
            c = "force"
        elif in_book(ucis, i) and loss < 0.03:
            c = "theorique"
        elif u == best or loss <= 0.003:
            c = "meilleur"
            second = before.get("second")
            if second is not None and wa >= 0.4 and wb - second.win(mover) >= 0.18:
                c = "tres_bon"
            if _is_sacrifice(board, move) and wa >= 0.45 and wb < 0.97:
                c = "brillant"
        elif loss < 0.02:
            c = "excellent"
        elif loss < 0.05:
            c = "bon"
        elif loss < 0.10:
            c = "imprecision"
        elif loss < 0.20:
            c = "erreur"
        else:
            c = "gaffe"
        # l'adversaire venait de se tromper et on n'en a pas profité
        if c in ("erreur", "gaffe", "imprecision") and prev_class in ("erreur", "gaffe") and wb >= 0.7 and wa < 0.6:
            c = "manque"
        res.append({"class": c, "loss": loss, "acc": acc, "wb": wb, "wa": wa, "mover": mover})
        prev_class = c
        board.push(move)
    return res


def _is_sacrifice(board, move):
    """Le coup laisse une pièce (cavalier ou plus) en prise sans prise équivalente : sacrifice."""
    p = board.board[move.frm]
    captured = board.board[move.to]
    gain = VAL[captured.upper()] if captured else 0
    me = _color(p)
    if board.in_check():
        return False
    before = set(hanging(board, me)) - {move.frm}
    board.push(move, track=False)
    lost = [s for s in hanging(board, me) if s not in before and VAL[board.board[s].upper()] >= 3]
    worst = max([VAL[board.board[s].upper()] for s in lost], default=0)
    board.pop()
    return worst >= 3 and worst > gain + 1


def accuracy(classes, color):
    accs = [c["acc"] for c in classes if c["mover"] == color]
    if not accs:
        return 100.0
    # moyenne harmonique adoucie : une gaffe pèse plus qu'un bon coup
    mean = sum(accs) / len(accs)
    harm = len(accs) / sum(1.0 / max(5.0, a) for a in accs)
    return (mean + harm) / 2


# ================================================================ explications
_OPEN = {
    "brillant": ["Brillant !", "Magnifique, c'est un coup brillant !", "Waouh, un vrai coup de génie !"],
    "tres_bon": ["Très bon coup !", "Bien trouvé, c'était le seul bon coup !"],
    "meilleur": ["Le meilleur coup !", "Parfait, c'est exactement le coup de l'ordinateur.", "Meilleur coup !"],
    "excellent": ["Excellent coup.", "Très solide."],
    "bon": ["Bon coup.", "C'est correct."],
    "theorique": ["Coup théorique : on reste dans l'ouverture connue.", "C'est de la théorie d'ouverture."],
    "force": ["Coup forcé : il n'y avait qu'un seul coup légal."],
    "imprecision": ["Petite imprécision.", "Pas tout à fait le plus précis."],
    "erreur": ["C'est une erreur.", "Attention, ce coup est une erreur."],
    "manque": ["Occasion manquée !", "Dommage, il y avait mieux à faire !"],
    "gaffe": ["Aïe, c'est une gaffe.", "Oh non, c'est une gaffe !"],
}


def _who(mover, human, names):
    """Sujet de la phrase : « tu » pour le joueur, le nom de l'adversaire sinon."""
    if human is None:
        return names[mover], False
    return ("tu", True) if mover == human else (names[mover], False)


def _sq_desc(board, s):
    p = board.board[s]
    return "%s en %s" % (PIECE_ART[p.upper()], sq_name(s))


def _cap(text):
    return text[:1].upper() + text[1:]


def describe(board, move, subject, you):
    """Phrase qui décrit le coup (pièce, départ, arrivée, prise, échec, roque, promotion)."""
    p = board.board[move.frm]
    t = p.upper()
    captured = board.board[move.to]
    if t == "P" and move.to == board.ep and captured is None:
        captured = "p" if p.isupper() else "P"
    verb = (lambda tu, il: tu if you else il)
    poss = "ton" if you else "son"
    poss_f = "ta" if you else "sa"
    if t == "K" and abs(move.to - move.frm) == 2:
        side = "côté roi (petit roque)" if move.to > move.frm else "côté dame (grand roque)"
        s = "%s %s %s : le roi se met à l'abri et la tour entre en jeu" % (
            "Tu" if you else subject, verb("roques", "roque"), side)
    else:
        own = (poss_f if t in "QR" else poss) + " " + PIECE_NAME[t]
        s = "%s %s %s de %s à %s" % ("Tu" if you else subject, verb("joues", "joue"), own,
                                     sq_name(move.frm), sq_name(move.to))
        if captured:
            s += " et %s %s adverse" % (verb("prends", "prend"), PIECE_ART[captured.upper()])
        if move.promo:
            s += ", puis le pion devient %s" % PIECE_UN[move.promo.upper()].replace("la dame", "une dame")
    board.push(move, track=False)
    check = board.in_check()
    mate = check and not board.legal_moves()
    board.pop()
    if mate:
        s += " : échec et mat !"
    elif check:
        s += ", en donnant échec au roi"
    return s + ("." if not mate else "")


def ideas(board, move, you, opening):
    """Idées du coup : développement, centre, attaques, fourchette, pièces laissées en prise…"""
    p = board.board[move.frm]
    t = p.upper()
    me = _color(p)
    out = []
    poss = "ton" if you else "son"
    poss_f = "ta" if you else "sa"
    rank_from = move.frm // 8
    if opening and t in "NB" and rank_from == (0 if me == "w" else 7):
        out.append("Le coup développe une pièce vers le jeu, c'est le principe de base de l'ouverture.")
    if t == "P" and move.to in (27, 28, 35, 36):
        out.append("Le pion occupe le centre de l'échiquier, ce qui donne de l'espace aux pièces.")
    if t == "K" and abs(move.to - move.frm) != 2 and opening:
        out.append("Bouger le roi aussi tôt lui fait perdre le droit de roquer.")
    if t == "Q" and opening and len(board.stack) < 10:
        out.append("Sortir la dame très tôt l'expose aux attaques des pièces adverses.")
    # protection du roi roqué
    king = board.king_square(me)
    if t == "P" and king is not None and abs((move.frm % 8) - (king % 8)) <= 1 and \
            (king // 8 == (0 if me == "w" else 7)) and (move.frm % 8) in (0, 1, 2, 5, 6, 7):
        out.append("Attention : avancer un pion devant %s roi affaiblit sa protection." % poss)
    hung_before = set(hanging(board, me))
    board.push(move, track=False)
    try:
        # pièces qu'on vient de mettre à l'abri
        saved = [s for s in hung_before if s != move.frm and board.board[s] and s not in hanging(board, me)]
        if saved:
            q = board.board[saved[0]]
            out.append("Le coup protège %s %s en %s, qui était menacé%s." % (
                poss_f if q.upper() in "QR" else poss, PIECE_NAME[q.upper()], sq_name(saved[0]),
                "e" if q.upper() in "QR" else ""))
        # pièces adverses attaquées par la pièce jouée
        targets = []
        for s in attackers_from(board, move.to):
            q = board.board[s]
            if q and _color(q) != me and q.upper() != "P":
                defended = attackers(board, s, _color(q))
                if q.upper() == "K" or not defended or VAL[q.upper()] > VAL[board.board[move.to].upper()]:
                    targets.append(s)
        kings = [s for s in targets if board.board[s].upper() == "K"]
        others = [s for s in targets if board.board[s].upper() != "K"]
        if len(targets) >= 2:
            out.append("C'est une fourchette : la pièce attaque à la fois %s." %
                       " et ".join(_sq_desc(board, s) for s in targets[:3]))
        elif others:
            out.append("La pièce menace %s." % _sq_desc(board, others[0]))
        # pièces laissées en prise
        moved_from = {move.frm}
        lost = [s for s in hanging(board, me) if s not in hung_before or s == move.to or s in moved_from]
        if lost:
            main = max(lost, key=lambda s: VAL[board.board[s].upper()])
            q = board.board[main]
            if main == move.to:
                out.append("Mais %s %s en %s peut être pris%s : %s n'est pas assez %s." % (
                    poss_f if q.upper() in "QR" else poss, PIECE_NAME[q.upper()], sq_name(main),
                    "e" if q.upper() in "QR" else "", "elle" if q.upper() in "QR" else "il",
                    "protégée" if q.upper() in "QR" else "protégé"))
            else:
                out.append("Attention, %s %s en %s reste en prise après ce coup." % (
                    poss_f if q.upper() in "QR" else poss, PIECE_NAME[q.upper()], sq_name(main)))
        # pièces adverses en prise qu'on pouvait déjà viser
    finally:
        board.pop()
    return out


def attackers_from(board, s):
    """Cases attaquées par la pièce en s."""
    p = board.board[s]
    saved = board.turn
    board.turn = _color(p)
    res = set()
    for m in board.pseudo_moves():
        if m.frm == s:
            res.add(m.to)
    # prises en diagonale d'un pion (même sur case vide on ne les compte pas)
    board.turn = saved
    return [t for t in res if board.board[t] is not None]


def _verdict(ev, names, human):
    """Qui est mieux, en mots."""
    def side(c):
        if human is None:
            return names[c]
        return "toi" if c == human else names[c]
    if ev.mate is not None:
        c = "w" if ev.mate > 0 else "b"
        return "mat forcé pour %s" % side(c)
    cp = abs(ev.cp)
    c = "w" if ev.cp > 0 else "b"
    if cp < 40:
        return "position équilibrée"
    if cp < 120:
        return "léger avantage pour %s" % side(c)
    if cp < 300:
        return "avantage pour %s" % side(c)
    return "gros avantage pour %s" % side(c)


def _material_text(n):
    if n >= 9:
        return "la dame"
    if n >= 5:
        return "une tour"
    if n >= 3:
        return "une pièce"
    if n >= 1:
        return "un pion" if n == 1 else "%d pions" % n
    return ""


def explain(ucis, an, classes, i, human, names, rnd=None):
    """Texte du coach pour le coup i (0 = premier coup des Blancs)."""
    rnd = rnd or random.Random(i * 7919 + len(ucis))
    board = Board()
    for u in ucis[:i]:
        board.push(board.from_uci(u))
    move = board.from_uci(ucis[i])
    info = classes[i]
    c = info["class"]
    mover = info["mover"]
    subject, you = _who(mover, human, names)
    opening = len(board.stack) < 16
    before, after = an[i], an[i + 1]
    parts = [rnd.choice(_OPEN[c])]
    parts.append(describe(board, move, subject, you))
    parts.extend(ideas(board, move, you, opening)[:3])
    # changement d'évaluation
    eb, ea = before["eval"], after["eval"]
    parts.append("L'évaluation passe de %s à %s (%s)." % (eb.text(), ea.text(), _verdict(ea, names, human)))
    best = before["best"]
    tu = you
    # le meilleur coup, s'il était différent
    if best and best != ucis[i] and c not in ("theorique", "force", "meilleur", "brillant", "tres_bon"):
        bm = board.from_uci(best)
        if bm is not None:
            bsan = board.san(bm)
            line = san_line(board, before["pv"], 5)
            why = [w for w in ideas(board, bm, you, opening)
                   if not w.startswith(("Attention", "Mais", "Bouger", "Sortir"))]
            swing = _pv_swing(board, before["pv"], mover)
            txt = ("Le meilleur coup était %s" if c not in ("excellent", "bon") else
                   "L'ordinateur préférait %s, un peu plus précis") % bsan
            if eb.mate is not None and (eb.mate > 0) == (mover == "w"):
                txt += ", qui menait à un mat en %d" % abs(eb.mate)
            elif swing >= 1:
                txt += ", qui gagnait %s" % _material_text(swing)
            elif why:
                txt += " : " + why[0][0].lower() + why[0][1:].rstrip(".")
            parts.append(txt + ". Suite possible : %s." % line)
    # la réponse de l'adversaire après une erreur
    if c in ("imprecision", "erreur", "gaffe", "manque"):
        b2 = board.copy()
        b2.push(move, track=False)
        reply = after.get("best")
        if reply:
            rm = b2.from_uci(reply)
            if rm is not None:
                opp_subj = "ton adversaire" if tu else ("tu" if human is not None else names[_other(mover)])
                rsan = b2.san(rm)
                swing = _pv_swing(b2, after["pv"], _other(mover))
                peut = "peux" if opp_subj == "tu" else "peut"
                if ea.mate is not None and (ea.mate > 0) != (mover == "w"):
                    parts.append("Maintenant, %s %s jouer %s et mater en %d coup%s." % (
                        opp_subj, peut, rsan, abs(ea.mate), "s" if abs(ea.mate) > 1 else ""))
                elif swing >= 1:
                    parts.append("Après ce coup, %s %s répondre %s et gagner %s." % (
                        opp_subj, peut, rsan, _material_text(swing)))
                elif opp_subj == "tu":
                    parts.append("Tu peux en profiter avec %s, qui te donne l'avantage." % rsan)
                else:
                    parts.append("La meilleure réponse est %s, qui donne l'avantage à %s." % (
                        rsan, opp_subj))
    if c == "brillant":
        parts.append("Tu sacrifies du matériel, mais l'attaque qui suit vaut bien plus !" if you else
                     "Un sacrifice bien calculé : l'attaque qui suit vaut plus que le matériel donné.")
    if c == "tres_bon":
        parts.append("Tous les autres coups étaient nettement moins bons.")
    return " ".join(parts)


def summary(classes, human, names, result_text):
    """Mot d'introduction du coach pour le résumé."""
    if human is None:
        aw, ab = accuracy(classes, "w"), accuracy(classes, "b")
        return ("%s. Précision : %s %s %%, %s %s %%. Clique sur « Voir les coups » pour revivre la partie "
                "coup par coup avec mes explications." % (result_text, names["w"], _pct(aw), names["b"], _pct(ab)))
    acc = accuracy(classes, human)
    mine = [c for c in classes if c["mover"] == human]
    count = lambda k: sum(1 for c in mine if c["class"] == k)
    bits = []
    if acc >= 90:
        bits.append("Superbe partie, tu as joué avec une précision de %s %% !" % _pct(acc))
    elif acc >= 75:
        bits.append("Belle partie : %s %% de précision." % _pct(acc))
    elif acc >= 55:
        bits.append("Partie correcte, avec %s %% de précision. Il y a quelques moments à revoir." % _pct(acc))
    else:
        bits.append("Partie difficile (%s %% de précision), mais on va voir ensemble comment progresser." % _pct(acc))
    n = count("brillant")
    if n:
        pl = "s" if n > 1 else ""
        bits.append("Tu as trouvé %d coup%s brillant%s, bravo !" % (n, pl, pl))
    if count("gaffe"):
        bits.append("Attention aux %d gaffe%s : vérifie toujours ce que ton coup laisse en prise." % (
            count("gaffe"), "s" if count("gaffe") > 1 else ""))
    elif count("erreur"):
        bits.append("Aucune gaffe, mais %d erreur%s à corriger." % (count("erreur"), "s" if count("erreur") > 1 else ""))
    else:
        bits.append("Aucune gaffe ni erreur, c'est très propre !")
    return result_text + ". " + " ".join(bits)


def _pct(x):
    return ("%.1f" % x).replace(".", ",")


class Job:
    """Analyse lancée en arrière-plan (pour ne pas figer l'écran)."""

    def __init__(self, ucis):
        self.ucis = ucis
        self.progress = 0.0
        self.result = None
        self.error = None
        self.cancelled = False
        if plateforme.WEB:
            plateforme.lancer(self._run_web())
        else:
            threading.Thread(target=self._run, daemon=True).start()

    async def _run_web(self):
        try:
            sf = _WebResults()
            await sf.prepare(self.ucis, self._set, lambda: self.cancelled)
            if not self.cancelled:
                an = analyse_game(self.ucis, sf=sf)
                self.result = (an, classify(self.ucis, an))
        except Exception as e:     # on ne veut jamais faire planter le jeu
            self.error = str(e)

    def _run(self):
        try:
            an = analyse_game(self.ucis, progress=self._set, stop=lambda: self.cancelled)
            if an is not None:
                self.result = (an, classify(self.ucis, an))
        except Exception as e:     # on ne veut jamais faire planter le jeu
            self.error = str(e)

    def _set(self, f):
        self.progress = f
