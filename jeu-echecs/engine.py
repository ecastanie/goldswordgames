"""Moteur de règles d'échecs : plateau, coups légaux, notation, fin de partie.

Cases numérotées de 0 (a1) à 63 (h8) : index = rangée * 8 + colonne.
Pièces : lettres FEN (majuscule = blanc, minuscule = noir), None = case vide.
"""

FILES = "abcdefgh"
START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

FRENCH = {"K": "R", "Q": "D", "R": "T", "B": "F", "N": "C", "P": ""}


def sq(name):
    return (int(name[1]) - 1) * 8 + FILES.index(name[0])


def sq_name(s):
    return FILES[s % 8] + str(s // 8 + 1)


def _targets(deltas):
    table = []
    for s in range(64):
        f, r = s % 8, s // 8
        lst = []
        for df, dr in deltas:
            nf, nr = f + df, r + dr
            if 0 <= nf < 8 and 0 <= nr < 8:
                lst.append(nr * 8 + nf)
        table.append(lst)
    return table


def _rays(dirs):
    table = []
    for s in range(64):
        f, r = s % 8, s // 8
        rays = []
        for df, dr in dirs:
            ray = []
            nf, nr = f + df, r + dr
            while 0 <= nf < 8 and 0 <= nr < 8:
                ray.append(nr * 8 + nf)
                nf += df
                nr += dr
            if ray:
                rays.append(ray)
        table.append(rays)
    return table


KNIGHT_T = _targets([(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)])
KING_T = _targets([(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)])
DIAG_RAYS = _rays([(1, 1), (1, -1), (-1, 1), (-1, -1)])
ORTHO_RAYS = _rays([(1, 0), (-1, 0), (0, 1), (0, -1)])

# Cases dont la modification retire un droit de roque
CASTLE_MASK = {4: "KQ", 7: "K", 0: "Q", 60: "kq", 63: "k", 56: "q"}


class Move:
    __slots__ = ("frm", "to", "promo")

    def __init__(self, frm, to, promo=None):
        self.frm = frm
        self.to = to
        self.promo = promo  # 'Q', 'R', 'B', 'N' ou None

    def uci(self):
        return sq_name(self.frm) + sq_name(self.to) + (self.promo.lower() if self.promo else "")

    def __eq__(self, other):
        return (isinstance(other, Move) and self.frm == other.frm
                and self.to == other.to and self.promo == other.promo)

    def __hash__(self):
        return hash((self.frm, self.to, self.promo))

    def __repr__(self):
        return "Move(%s)" % self.uci()


class Board:
    def __init__(self, fen=START_FEN):
        self.set_fen(fen)

    # ------------------------------------------------------------------ FEN
    def set_fen(self, fen):
        parts = fen.split()
        self.board = [None] * 64
        for i, row in enumerate(parts[0].split("/")):
            rank = 7 - i
            f = 0
            for c in row:
                if c.isdigit():
                    f += int(c)
                else:
                    self.board[rank * 8 + f] = c
                    f += 1
        self.turn = parts[1] if len(parts) > 1 else "w"
        castling = parts[2] if len(parts) > 2 and parts[2] != "-" else ""
        # On ne garde que les droits cohérents avec la position
        b = self.board
        ok = ""
        if "K" in castling and b[4] == "K" and b[7] == "R":
            ok += "K"
        if "Q" in castling and b[4] == "K" and b[0] == "R":
            ok += "Q"
        if "k" in castling and b[60] == "k" and b[63] == "r":
            ok += "k"
        if "q" in castling and b[60] == "k" and b[56] == "r":
            ok += "q"
        self.castling = ok
        self.ep = sq(parts[3]) if len(parts) > 3 and parts[3] != "-" else None
        self.halfmove = int(parts[4]) if len(parts) > 4 else 0
        self.fullmove = int(parts[5]) if len(parts) > 5 else 1
        self.stack = []
        self.rep = {self.key(): 1}

    def fen(self):
        rows = []
        for rank in range(7, -1, -1):
            row, empty = "", 0
            for f in range(8):
                p = self.board[rank * 8 + f]
                if p is None:
                    empty += 1
                else:
                    if empty:
                        row += str(empty)
                        empty = 0
                    row += p
            if empty:
                row += str(empty)
            rows.append(row)
        return "%s %s %s %s %d %d" % (
            "/".join(rows), self.turn, self.castling or "-",
            sq_name(self.ep) if self.ep is not None else "-",
            self.halfmove, self.fullmove)

    def key(self):
        return "".join(p or "." for p in self.board) + self.turn + self.castling + str(self.ep)

    def copy(self):
        b = Board.__new__(Board)
        b.board = self.board[:]
        b.turn = self.turn
        b.castling = self.castling
        b.ep = self.ep
        b.halfmove = self.halfmove
        b.fullmove = self.fullmove
        b.stack = list(self.stack)
        b.rep = dict(self.rep)
        return b

    # ------------------------------------------------------------- attaques
    def attacked(self, s, by):
        """La case s est-elle attaquée par la couleur `by` ('w' ou 'b') ?"""
        b = self.board
        f, r = s % 8, s // 8
        if by == "w":
            pawn, knight, king, rook, bishop, queen = "P", "N", "K", "R", "B", "Q"
            pr = r - 1
        else:
            pawn, knight, king, rook, bishop, queen = "p", "n", "k", "r", "b", "q"
            pr = r + 1
        if 0 <= pr < 8:
            if f > 0 and b[pr * 8 + f - 1] == pawn:
                return True
            if f < 7 and b[pr * 8 + f + 1] == pawn:
                return True
        for t in KNIGHT_T[s]:
            if b[t] == knight:
                return True
        for t in KING_T[s]:
            if b[t] == king:
                return True
        for ray in ORTHO_RAYS[s]:
            for t in ray:
                p = b[t]
                if p is not None:
                    if p == rook or p == queen:
                        return True
                    break
        for ray in DIAG_RAYS[s]:
            for t in ray:
                p = b[t]
                if p is not None:
                    if p == bishop or p == queen:
                        return True
                    break
        return False

    def king_square(self, color):
        try:
            return self.board.index("K" if color == "w" else "k")
        except ValueError:
            return None

    def in_check(self, color=None):
        color = color or self.turn
        k = self.king_square(color)
        if k is None:
            return False
        return self.attacked(k, "b" if color == "w" else "w")

    # ------------------------------------------------------ génération coups
    def pseudo_moves(self, captures_only=False):
        moves = []
        b = self.board
        white = self.turn == "w"
        opp = "b" if white else "w"
        for s in range(64):
            p = b[s]
            if p is None or p.isupper() != white:
                continue
            t = p.upper()
            if t == "P":
                d = 8 if white else -8
                start = 1 if white else 6
                last = 7 if white else 0
                f, r = s % 8, s // 8
                one = s + d
                if not 0 <= one < 64:
                    continue
                if not captures_only and b[one] is None:
                    self._add_pawn(moves, s, one, last)
                    if r == start and b[one + d] is None:
                        moves.append(Move(s, one + d))
                elif captures_only and b[one] is None and one // 8 == last:
                    moves.append(Move(s, one, "Q"))
                for df in (-1, 1):
                    nf = f + df
                    if 0 <= nf < 8:
                        t2 = one + df
                        q = b[t2]
                        if (q is not None and q.isupper() != white) or t2 == self.ep:
                            self._add_pawn(moves, s, t2, last)
            elif t == "N":
                for t2 in KNIGHT_T[s]:
                    q = b[t2]
                    if q is None:
                        if not captures_only:
                            moves.append(Move(s, t2))
                    elif q.isupper() != white:
                        moves.append(Move(s, t2))
            elif t == "K":
                for t2 in KING_T[s]:
                    q = b[t2]
                    if q is None:
                        if not captures_only:
                            moves.append(Move(s, t2))
                    elif q.isupper() != white:
                        moves.append(Move(s, t2))
                if not captures_only:
                    self._add_castling(moves, white, opp)
            else:
                if t == "R":
                    rays = ORTHO_RAYS[s]
                elif t == "B":
                    rays = DIAG_RAYS[s]
                else:
                    rays = ORTHO_RAYS[s] + DIAG_RAYS[s]
                for ray in rays:
                    for t2 in ray:
                        q = b[t2]
                        if q is None:
                            if not captures_only:
                                moves.append(Move(s, t2))
                        else:
                            if q.isupper() != white:
                                moves.append(Move(s, t2))
                            break
        return moves

    @staticmethod
    def _add_pawn(moves, frm, to, last):
        if to // 8 == last:
            for pr in "QRBN":
                moves.append(Move(frm, to, pr))
        else:
            moves.append(Move(frm, to))

    def _add_castling(self, moves, white, opp):
        b, c = self.board, self.castling
        base = 0 if white else 56
        k_side, q_side = ("K", "Q") if white else ("k", "q")
        if b[base + 4] != ("K" if white else "k"):
            return
        if k_side in c and b[base + 5] is None and b[base + 6] is None:
            if not (self.attacked(base + 4, opp) or self.attacked(base + 5, opp)
                    or self.attacked(base + 6, opp)):
                moves.append(Move(base + 4, base + 6))
        if q_side in c and b[base + 3] is None and b[base + 2] is None and b[base + 1] is None:
            if not (self.attacked(base + 4, opp) or self.attacked(base + 3, opp)
                    or self.attacked(base + 2, opp)):
                moves.append(Move(base + 4, base + 2))

    def legal_moves(self):
        res = []
        color = self.turn
        opp = "b" if color == "w" else "w"
        for m in self.pseudo_moves():
            self.push(m, track=False)
            k = self.king_square(color)
            if k is None or not self.attacked(k, opp):
                res.append(m)
            self.pop()
        return res

    def is_legal(self, m):
        return m in self.legal_moves()

    def from_uci(self, text):
        for m in self.legal_moves():
            if m.uci() == text.lower():
                return m
        return None

    # ---------------------------------------------------------- jouer / annuler
    def push(self, m, track=True):
        b = self.board
        p = b[m.frm]
        white = p.isupper()
        captured = b[m.to]
        cap_sq = m.to
        if p in "Pp" and m.to == self.ep and captured is None:
            cap_sq = m.to - 8 if white else m.to + 8
            captured = b[cap_sq]
            b[cap_sq] = None
        undo = (m, p, captured, cap_sq, self.castling, self.ep, self.halfmove, self.fullmove, None)
        b[m.to] = (m.promo if white else m.promo.lower()) if m.promo else p
        b[m.frm] = None
        if p in "Kk" and abs(m.to - m.frm) == 2:
            if m.to > m.frm:
                b[m.frm + 1], b[m.frm + 3] = b[m.frm + 3], None
            else:
                b[m.frm - 1], b[m.frm - 4] = b[m.frm - 4], None
        if self.castling:
            for s in (m.frm, m.to):
                rm = CASTLE_MASK.get(s)
                if rm:
                    for ch in rm:
                        self.castling = self.castling.replace(ch, "")
        self.ep = (m.frm + m.to) // 2 if p in "Pp" and abs(m.to - m.frm) == 16 else None
        self.halfmove = 0 if (p in "Pp" or captured) else self.halfmove + 1
        if not white:
            self.fullmove += 1
        self.turn = "b" if white else "w"
        if track:
            k = self.key()
            self.rep[k] = self.rep.get(k, 0) + 1
            undo = undo[:-1] + (k,)
        self.stack.append(undo)

    def pop(self):
        m, p, captured, cap_sq, castling, ep, half, full, k = self.stack.pop()
        if k is not None:
            self.rep[k] -= 1
            if not self.rep[k]:
                del self.rep[k]
        b = self.board
        b[m.frm] = p
        b[m.to] = None
        if captured is not None:
            b[cap_sq] = captured
        if p in "Kk" and abs(m.to - m.frm) == 2:
            if m.to > m.frm:
                b[m.frm + 3], b[m.frm + 1] = b[m.frm + 1], None
            else:
                b[m.frm - 4], b[m.frm - 1] = b[m.frm - 1], None
        self.castling, self.ep, self.halfmove, self.fullmove = castling, ep, half, full
        self.turn = "w" if p.isupper() else "b"
        return m

    @property
    def last_move(self):
        return self.stack[-1][0] if self.stack else None

    # -------------------------------------------------------------- notation
    def san(self, m, lang="fr"):
        """Notation algébrique (française par défaut : R D T F C)."""
        p = self.board[m.frm]
        t = p.upper()
        names = FRENCH if lang == "fr" else {k: (k if k != "P" else "") for k in FRENCH}
        if t == "K" and abs(m.to - m.frm) == 2:
            s = "O-O" if m.to > m.frm else "O-O-O"
        else:
            capture = self.board[m.to] is not None or (t == "P" and m.to == self.ep)
            if t == "P":
                s = (FILES[m.frm % 8] + "x" if capture else "") + sq_name(m.to)
                if m.promo:
                    s += "=" + names[m.promo]
            else:
                others = [o for o in self.legal_moves()
                          if o.to == m.to and o.frm != m.frm and self.board[o.frm] == p]
                dis = ""
                if others:
                    if all(o.frm % 8 != m.frm % 8 for o in others):
                        dis = FILES[m.frm % 8]
                    elif all(o.frm // 8 != m.frm // 8 for o in others):
                        dis = str(m.frm // 8 + 1)
                    else:
                        dis = sq_name(m.frm)
                s = names[t] + dis + ("x" if capture else "") + sq_name(m.to)
        self.push(m, track=False)
        if self.in_check():
            s += "#" if not self.legal_moves() else "+"
        self.pop()
        return s

    # ---------------------------------------------------------- fin de partie
    def insufficient_material(self):
        pieces = [(i, p) for i, p in enumerate(self.board) if p is not None and p not in "Kk"]
        if not pieces:
            return True
        if len(pieces) == 1 and pieces[0][1] in "NBnb":
            return True
        if all(p in "Bb" for _, p in pieces):
            colors = {(i % 8 + i // 8) % 2 for i, _ in pieces}
            return len(colors) == 1
        return False

    def outcome(self):
        """None si la partie continue, sinon (raison, gagnant) avec gagnant 'w', 'b' ou None."""
        if not self.legal_moves():
            if self.in_check():
                return ("mat", "b" if self.turn == "w" else "w")
            return ("pat", None)
        if self.insufficient_material():
            return ("matériel insuffisant", None)
        if self.halfmove >= 100:
            return ("règle des 50 coups", None)
        if self.rep.get(self.key(), 0) >= 3:
            return ("triple répétition", None)
        return None

    def is_checkmate(self):
        return self.in_check() and not self.legal_moves()
