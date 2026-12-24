"""IA d'échecs : recherche négamax alpha-bêta + quiescence, approfondissement itératif."""

import random
import time

from engine import Board

VALUES = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 0}
MATE = 100000

# Tables de position (point de vue blanc, de la 8e rangée vers la 1re)
PST = {
    "P": [0, 0, 0, 0, 0, 0, 0, 0,
          50, 50, 50, 50, 50, 50, 50, 50,
          10, 10, 20, 30, 30, 20, 10, 10,
          5, 5, 10, 25, 25, 10, 5, 5,
          0, 0, 0, 20, 20, 0, 0, 0,
          5, -5, -10, 0, 0, -10, -5, 5,
          5, 10, 10, -20, -20, 10, 10, 5,
          0, 0, 0, 0, 0, 0, 0, 0],
    "N": [-50, -40, -30, -30, -30, -30, -40, -50,
          -40, -20, 0, 0, 0, 0, -20, -40,
          -30, 0, 10, 15, 15, 10, 0, -30,
          -30, 5, 15, 20, 20, 15, 5, -30,
          -30, 0, 15, 20, 20, 15, 0, -30,
          -30, 5, 10, 15, 15, 10, 5, -30,
          -40, -20, 0, 5, 5, 0, -20, -40,
          -50, -40, -30, -30, -30, -30, -40, -50],
    "B": [-20, -10, -10, -10, -10, -10, -10, -20,
          -10, 0, 0, 0, 0, 0, 0, -10,
          -10, 0, 5, 10, 10, 5, 0, -10,
          -10, 5, 5, 10, 10, 5, 5, -10,
          -10, 0, 10, 10, 10, 10, 0, -10,
          -10, 10, 10, 10, 10, 10, 10, -10,
          -10, 5, 0, 0, 0, 0, 5, -10,
          -20, -10, -10, -10, -10, -10, -10, -20],
    "R": [0, 0, 0, 0, 0, 0, 0, 0,
          5, 10, 10, 10, 10, 10, 10, 5,
          -5, 0, 0, 0, 0, 0, 0, -5,
          -5, 0, 0, 0, 0, 0, 0, -5,
          -5, 0, 0, 0, 0, 0, 0, -5,
          -5, 0, 0, 0, 0, 0, 0, -5,
          -5, 0, 0, 0, 0, 0, 0, -5,
          0, 0, 0, 5, 5, 0, 0, 0],
    "Q": [-20, -10, -10, -5, -5, -10, -10, -20,
          -10, 0, 0, 0, 0, 0, 0, -10,
          -10, 0, 5, 5, 5, 5, 0, -10,
          -5, 0, 5, 5, 5, 5, 0, -5,
          0, 0, 5, 5, 5, 5, 0, -5,
          -10, 5, 5, 5, 5, 5, 0, -10,
          -10, 0, 5, 0, 0, 0, 0, -10,
          -20, -10, -10, -5, -5, -10, -10, -20],
    "K": [-30, -40, -40, -50, -50, -40, -40, -30,
          -30, -40, -40, -50, -50, -40, -40, -30,
          -30, -40, -40, -50, -50, -40, -40, -30,
          -30, -40, -40, -50, -50, -40, -40, -30,
          -20, -30, -30, -40, -40, -30, -30, -20,
          -10, -20, -20, -20, -20, -20, -20, -10,
          20, 20, 0, 0, 0, 0, 20, 20,
          20, 30, 10, 0, 0, 10, 30, 20],
    "K_END": [-50, -40, -30, -20, -20, -30, -40, -50,
              -30, -20, -10, 0, 0, -10, -20, -30,
              -30, -10, 20, 30, 30, 20, -10, -30,
              -30, -10, 30, 40, 40, 30, -10, -30,
              -30, -10, 30, 40, 40, 30, -10, -30,
              -30, -10, 20, 30, 30, 20, -10, -30,
              -30, -30, 0, 0, 0, 0, -30, -30,
              -50, -30, -30, -30, -30, -30, -30, -50],
}

LEVELS = {
    # nom: (profondeur max, temps max en s, bruit aléatoire, proba coup au hasard)
    "Débutant": (1, 1.0, 120, 0.25),
    "Intermédiaire": (2, 2.0, 30, 0.0),
    "Avancé": (5, 4.0, 0, 0.0),
}


class _Timeout(Exception):
    pass


def evaluate(board):
    """Évaluation du point de vue du joueur au trait."""
    b = board.board
    score = 0
    major = sum(VALUES[p.upper()] for p in b if p is not None and p not in "PpKk")
    endgame = major <= 1300
    for s, p in enumerate(b):
        if p is None:
            continue
        t = p.upper()
        if p.isupper():
            idx = (7 - s // 8) * 8 + s % 8
            sign = 1
        else:
            idx = (s // 8) * 8 + s % 8
            sign = -1
        table = PST["K_END"] if (t == "K" and endgame) else PST[t]
        score += sign * (VALUES[t] + table[idx])
    return score if board.turn == "w" else -score


def _order(board, moves, first=None):
    b = board.board

    def key(m):
        if first is not None and m == first:
            return -100000
        s = 0
        victim = b[m.to]
        if victim is not None:
            s -= 10 * VALUES[victim.upper()] - VALUES[b[m.frm].upper()] + 1000
        if m.promo:
            s -= VALUES[m.promo] + 800
        return s

    moves.sort(key=key)
    return moves


class Searcher:
    def __init__(self, deadline, max_nodes=None):
        self.deadline = deadline
        self.max_nodes = max_nodes
        self.nodes = 0

    def _tick(self):
        self.nodes += 1
        if self.nodes & 1023 == 0:
            if time.time() > self.deadline or (self.max_nodes and self.nodes > self.max_nodes):
                raise _Timeout()

    def quiesce(self, board, alpha, beta, depth=0):
        self._tick()
        stand = evaluate(board)
        if stand >= beta:
            return beta
        if alpha < stand:
            alpha = stand
        if depth > 6:
            return alpha
        color = board.turn
        opp = "b" if color == "w" else "w"
        for m in _order(board, board.pseudo_moves(captures_only=True)):
            board.push(m, track=False)
            k = board.king_square(color)
            if k is not None and board.attacked(k, opp):
                board.pop()
                continue
            score = -self.quiesce(board, -beta, -alpha, depth + 1)
            board.pop()
            if score >= beta:
                return beta
            if score > alpha:
                alpha = score
        return alpha

    def negamax(self, board, depth, alpha, beta, ply):
        self._tick()
        if ply > 0 and (board.halfmove >= 100 or board.rep.get(board.key(), 0) >= 2):
            return 0
        if depth <= 0:
            return self.quiesce(board, alpha, beta)
        color = board.turn
        opp = "b" if color == "w" else "w"
        any_legal = False
        for m in _order(board, board.pseudo_moves()):
            board.push(m, track=False)
            k = board.king_square(color)
            if k is not None and board.attacked(k, opp):
                board.pop()
                continue
            any_legal = True
            score = -self.negamax(board, depth - 1, -beta, -alpha, ply + 1)
            board.pop()
            if score >= beta:
                return beta
            if score > alpha:
                alpha = score
        if not any_legal:
            return -MATE + ply if board.in_check() else 0
        return alpha


def search(board, max_depth, max_time, noise=0, blunder=0.0, rnd=0.0, max_nodes=None):
    """Recherche principale. Renvoie (coup, score du point de vue du joueur au trait).

    noise   : bruit aléatoire ajouté au score de chaque coup (imprécision)
    blunder : probabilité de jouer le 2e à 4e meilleur coup au lieu du meilleur
    rnd     : probabilité de jouer un coup totalement au hasard
    max_nodes : limite de positions calculées (force indépendante de la vitesse de l'ordinateur)
    """
    board = board.copy()
    moves = board.legal_moves()
    if not moves:
        return None, 0
    if rnd and random.random() < rnd:
        return random.choice(moves), 0
    random.shuffle(moves)
    searcher = Searcher(time.time() + max_time, max_nodes)
    best = moves[0]
    final = [(0, best)]
    for depth in range(1, max_depth + 1):
        scored = []
        try:
            for m in _order(board, list(moves), first=best):
                board.push(m, track=True)
                if board.rep.get(board.key(), 0) >= 3:
                    score = 0
                else:
                    score = -searcher.negamax(board, depth - 1, -MATE - 1, MATE + 1, 1)
                board.pop()
                scored.append((score, score + (random.randint(-noise, noise) if noise else 0), m))
        except _Timeout:
            # Le plateau est une copie : on garde le résultat de la dernière profondeur terminée.
            break
        scored.sort(key=lambda x: -x[1])
        final = [(s, m) for s, _, m in scored]
        best = final[0][1]
        if scored[0][0] >= MATE - 100:
            break  # mat trouvé
    if blunder and len(final) > 1 and random.random() < blunder:
        return random.choice(final[1:4])[1], final[0][0]
    return final[0][1], final[0][0]


def choose_move(board, level="Intermédiaire"):
    """Renvoie le coup choisi par l'IA pour un niveau nommé (ne modifie pas `board`)."""
    max_depth, max_time, noise, rnd = LEVELS.get(level, LEVELS["Intermédiaire"])
    return search(board, max_depth, max_time, noise=noise, rnd=rnd)[0]


# ------------------------------------------------------------ résolveur de mat
def forced_mate(board, n):
    """Coup qui force le mat en au plus n coups pour le joueur au trait, sinon None."""
    for m in board.legal_moves():
        board.push(m, track=False)
        ok = _defender_lost(board, n)
        board.pop()
        if ok:
            return m
    return None


def _defender_lost(board, n):
    replies = board.legal_moves()
    if not replies:
        return board.in_check()
    if n <= 1:
        return False
    for r in replies:
        board.push(r, track=False)
        ok = forced_mate(board, n - 1) is not None
        board.pop()
        if not ok:
            return False
    return True
