"""Écran « Bilan de la partie » : le coach IA Kaïa explique chaque coup (comme le bilan de chess.com).

- Analyse en arrière-plan (Stockfish si présent), avec barre de progression.
- Résumé : précision des deux joueurs, nombre de coups par catégorie, courbe d'évaluation.
- Coup par coup : échiquier avec flèches (coup joué / meilleur coup), barre d'évaluation,
  explication détaillée du coach, liste des coups cliquable, flèches du clavier.
"""

import math

import pygame

import analyse
from engine import Board
from skins import board_surface

SQR = 70                        # taille d'une case dans le bilan
BXR, BYR = 62, 112              # coin haut-gauche de l'échiquier du bilan
PX2, PW2 = 652, 448             # panneau de droite


def class_color(c):
    return analyse.CLASSES[c][1]


def draw_class_icon(screen, assets, center, r, c):
    """Pastille de catégorie : cercle coloré + symbole."""
    x, y = int(center[0]), int(center[1])
    col = class_color(c)
    pygame.draw.circle(screen, (20, 12, 6), (x + 1, y + 2), r)
    pygame.draw.circle(screen, col, (x, y), r)
    pygame.draw.circle(screen, (255, 255, 255), (x, y), r, 1)
    sym = analyse.CLASSES[c][2]
    w = (255, 255, 255)
    if sym == "*":          # étoile
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r * 0.62 if i % 2 == 0 else r * 0.26
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        pygame.draw.polygon(screen, w, pts)
    elif sym in ("+", "ok"):  # coche (double pour « excellent »)
        k = r * 0.45
        pygame.draw.lines(screen, w, False, [(x - k, y), (x - k * 0.2, y + k * 0.8), (x + k, y - k * 0.7)],
                          max(2, r // 5))
        if sym == "+":
            pygame.draw.circle(screen, w, (x, y), int(r * 0.78), 1)
    elif sym == "th":        # livre ouvert
        k = r * 0.5
        pygame.draw.polygon(screen, w, [(x - k, y - k * 0.6), (x - 1, y - k * 0.3), (x - 1, y + k * 0.8),
                                        (x - k, y + k * 0.5)])
        pygame.draw.polygon(screen, w, [(x + k, y - k * 0.6), (x + 1, y - k * 0.3), (x + 1, y + k * 0.8),
                                        (x + k, y + k * 0.5)])
    elif sym == "->":
        k = r * 0.5
        pygame.draw.line(screen, w, (x - k, y), (x + k * 0.6, y), max(2, r // 5))
        pygame.draw.polygon(screen, w, [(x + k, y), (x + k * 0.2, y - k * 0.6), (x + k * 0.2, y + k * 0.6)])
    elif sym == "x":
        k = r * 0.4
        pygame.draw.line(screen, w, (x - k, y - k), (x + k, y + k), max(2, r // 5))
        pygame.draw.line(screen, w, (x - k, y + k), (x + k, y - k), max(2, r // 5))
    else:
        font = assets.f_tiny_b if r >= 10 else assets.f_badge
        t = font.render(sym, True, w)
        if t.get_width() > 2 * r - 2:
            t = pygame.transform.smoothscale(t, (2 * r - 2, t.get_height()))
        screen.blit(t, t.get_rect(center=(x, y + 1)))


def draw_coach(screen, center, r, mood="neutre", t=0.0):
    """Avatar du coach IA : tête ronde, visière, yeux lumineux, antenne. mood : bien / neutre / mal."""
    x, y = center
    eye = {"bien": (110, 255, 200), "neutre": (140, 210, 255), "mal": (255, 150, 120)}[mood]
    # antenne
    pygame.draw.line(screen, (150, 160, 190), (x, y - r), (x, y - r - r // 3), 3)
    glow = 0.6 + 0.4 * math.sin(t * 4)
    pygame.draw.circle(screen, tuple(int(c * glow) for c in eye), (x, y - r - r // 3), max(3, r // 7))
    # tête
    for k in range(r, 0, -2):
        f = k / float(r)
        pygame.draw.circle(screen, (int(70 + 60 * (1 - f)), int(60 + 50 * (1 - f)), int(140 + 70 * (1 - f))),
                           (x - int((1 - f) * r * 0.25), y - int((1 - f) * r * 0.25)), k)
    pygame.draw.circle(screen, (210, 200, 255), (x, y), r, 2)
    # visière
    vis = pygame.Rect(0, 0, int(r * 1.5), int(r * 0.8))
    vis.center = (x, y - r // 10)
    pygame.draw.rect(screen, (18, 16, 36), vis, border_radius=vis.h // 2)
    pygame.draw.rect(screen, (90, 80, 150), vis, 1, border_radius=vis.h // 2)
    # yeux (clignent de temps en temps)
    blink = (t % 4.0) > 3.85
    for dx in (-1, 1):
        ex, ey = x + dx * int(r * 0.33), y - r // 6
        if blink:
            pygame.draw.line(screen, eye, (ex - r // 7, ey), (ex + r // 7, ey), 2)
        else:
            er = pygame.Rect(0, 0, max(4, r // 4), max(5, r // 3) if mood != "mal" else max(4, r // 4))
            er.center = (ex, ey)
            pygame.draw.ellipse(screen, eye, er)
            if mood == "mal":   # sourcils inquiets
                pygame.draw.line(screen, eye, (ex - r // 6, ey - r // 5 + (dx * 3)),
                                 (ex + r // 6, ey - r // 5 - (dx * 3)), 2)
    # bouche
    mouth = pygame.Rect(0, 0, int(r * 0.6), int(r * 0.3))
    mouth.center = (x, y + int(r * 0.15))
    if mood == "bien":
        pygame.draw.arc(screen, eye, mouth, math.pi * 1.1, math.pi * 1.9, 2)
    elif mood == "mal":
        pygame.draw.arc(screen, eye, mouth.move(0, r // 6), math.pi * 0.15, math.pi * 0.85, 2)
    else:
        pygame.draw.line(screen, eye, (mouth.left + 4, mouth.centery + 2), (mouth.right - 4, mouth.centery + 2), 2)


def draw_arrow(screen, a, b, color, width=14):
    """Flèche translucide de la case a vers la case b (centres en pixels)."""
    ax, ay = a
    bx, by = b
    ang = math.atan2(by - ay, bx - ax)
    head = width * 2.1
    ex, ey = bx - math.cos(ang) * head * 0.9, by - math.sin(ang) * head * 0.9
    surf = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    nx, ny = -math.sin(ang) * width / 2, math.cos(ang) * width / 2
    body = [(ax + nx, ay + ny), (ex + nx, ey + ny), (ex - nx, ey - ny), (ax - nx, ay - ny)]
    hx, hy = -math.sin(ang) * head * 0.75, math.cos(ang) * head * 0.75
    tip = [(bx, by), (ex + hx, ey + hy), (ex - hx, ey - hy)]
    pygame.draw.polygon(surf, color + (190,), body)
    pygame.draw.polygon(surf, color + (190,), tip)
    screen.blit(surf, (0, 0))


class ReviewScene:
    """Scène du bilan. `back` est la scène à laquelle on revient (la partie terminée)."""

    def __init__(self, app, back, ucis, human, names, result_text, cache=None, scene_base=None,
                 button_cls=None, colors=None):
        self.app = app
        self.back = back
        self.buttons = []
        self.Button = button_cls
        self.C = colors
        self.ucis = ucis
        self.human = human
        self.names = names
        self.result_text = result_text
        self.idx = -1                       # -1 = position de départ ; i = après le coup i
        self.state = "analyse"
        self.flipped = human == "b"
        self.cache = cache                  # dict partagé avec la partie : l'analyse n'est faite qu'une fois
        self.texts = {}
        self.list_scroll = 0
        self.move_rects = []
        self.t = 0.0
        # positions et notations
        b = Board()
        self.boards = [b.copy()]
        self.sans = []
        for u in ucis:
            m = b.from_uci(u)
            self.sans.append(b.san(m))
            b.push(m)
            self.boards.append(b.copy())
        if cache is not None and cache.get("result"):
            self.an, self.cl = cache["result"]
            self.state = "resume"
            self.job = None
        else:
            self.job = analyse.Job(ucis)
        self.build()

    # ------------------------------------------------------------------ boutons
    def build(self):
        a = self.app.assets
        B = self.Button
        self.buttons = [B((PX2 + PW2 - 150, 14, 150, 38), "Retour", self.leave, font=a.f_small_b)]
        if self.state == "resume":
            self.buttons.append(B((PX2, 690, PW2, 48), "Voir les coups un par un", self.start_moves,
                                  selected=True, font=a.f_med_b))
        elif self.state == "coups":
            y, w = 692, (PW2 - 3 * 8) // 4
            for i, (lab, fn) in enumerate((("|<", lambda: self.go(-1)), ("<", lambda: self.go(self.idx - 1)),
                                           (">", lambda: self.go(self.idx + 1)),
                                           (">|", lambda: self.go(len(self.ucis) - 1)))):
                self.buttons.append(B((PX2 + i * (w + 8), y, w, 44), lab, fn, font=a.f_med_b,
                                      selected=lab == ">"))
            self.buttons.append(B((PX2, 14, 150, 38), "Résumé", self.to_summary, font=a.f_small_b))
            self.buttons.append(B((PX2 + 160, 14, 120, 38), "Tourner", self.flip, font=a.f_small_b))

    def leave(self):
        if self.job is not None and self.job.result is None:
            self.job.cancelled = True
        self.app.go(self.back)

    def flip(self):
        self.flipped = not self.flipped

    def start_moves(self):
        self.state = "coups"
        self.go(max(-1, self.idx))
        self.build()

    def to_summary(self):
        self.state = "resume"
        self.build()

    def go(self, i):
        self.idx = max(-1, min(len(self.ucis) - 1, i))
        # garde le coup courant visible dans la liste
        row = (self.idx + 1) // 2 if self.idx >= 0 else 0
        rows_visible = 8
        if row < self.list_scroll:
            self.list_scroll = row
        elif row >= self.list_scroll + rows_visible:
            self.list_scroll = row - rows_visible + 1

    # ------------------------------------------------------------------ événements
    def handle(self, ev):
        for b in list(self.buttons):
            if b.handle(ev):
                return True
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                self.leave()
            elif self.state == "coups":
                if ev.key == pygame.K_RIGHT:
                    self.go(self.idx + 1)
                elif ev.key == pygame.K_LEFT:
                    self.go(self.idx - 1)
                elif ev.key == pygame.K_HOME:
                    self.go(-1)
                elif ev.key == pygame.K_END:
                    self.go(len(self.ucis) - 1)
            elif self.state == "resume" and ev.key in (pygame.K_RETURN, pygame.K_RIGHT):
                self.start_moves()
            return True
        if ev.type == pygame.MOUSEWHEEL and self.state == "coups":
            rows = (len(self.ucis) + 1) // 2
            self.list_scroll = max(0, min(max(0, rows - 8), self.list_scroll - ev.y))
            return True
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for r, i in self.move_rects:
                if r.collidepoint(ev.pos):
                    if self.state != "coups":
                        self.state = "coups"
                        self.build()
                    self.go(i)
                    return True
            g = getattr(self, "graph_rect", None)
            if g and g.collidepoint(ev.pos) and self.ucis:
                f = (ev.pos[0] - g.x) / float(g.w)
                i = int(round(f * len(self.ucis))) - 1
                if self.state != "coups":
                    self.state = "coups"
                    self.build()
                self.go(i)
                return True
        return False

    def update(self, dt):
        self.t += dt
        if self.state == "analyse" and self.job is not None:
            if self.job.result is not None:
                self.an, self.cl = self.job.result
                if self.cache is not None:
                    self.cache["result"] = self.job.result
                self.state = "resume"
                self.build()
            elif self.job.error:
                self.state = "erreur"

    # ------------------------------------------------------------------ dessin
    def draw(self, screen):
        a = self.app.assets
        C = self.C
        title = a.f_big.render("Bilan de la partie", True, C["GOLD"])
        screen.blit(title, title.get_rect(midleft=(BXR - 30, 34)))
        if self.state in ("analyse", "erreur"):
            self.draw_board(screen, len(self.ucis) - 1, arrows=False)
            self.draw_waiting(screen)
        elif self.state == "resume":
            self.draw_summary(screen)
        else:
            self.draw_moves(screen)
        for b in self.buttons:
            b.draw(screen, a)

    def sq_center(self, s):
        f, r = s % 8, s // 8
        if self.flipped:
            f, r = 7 - f, 7 - r
        return BXR + f * SQR + SQR // 2, BYR + (7 - r) * SQR + SQR // 2

    def draw_board(self, screen, i, arrows=True):
        a = self.app.assets
        board = self.boards[i + 1]
        skin_id = self.app.progress.get("skin", "bois")
        try:
            from main import equipped_skin   # évite un import circulaire au chargement
            skin_id = equipped_skin(self.app.progress)["id"]
        except Exception:
            pass
        img = board_surface(skin_id, 8 * 80)
        if self.flipped:
            img = pygame.transform.rotate(img, 180)
        pygame.draw.rect(screen, (20, 12, 6), (BXR - 6, BYR - 6, 8 * SQR + 12, 8 * SQR + 12), border_radius=6)
        screen.blit(pygame.transform.smoothscale(img, (8 * SQR, 8 * SQR)), (BXR, BYR))
        if i >= 0:
            m = self.boards[i].from_uci(self.ucis[i])
            col = class_color(self.cl[i]["class"]) if hasattr(self, "cl") else (240, 220, 120)
            for s in (m.frm, m.to):
                cx, cy = self.sq_center(s)
                hl = pygame.Surface((SQR, SQR), pygame.SRCALPHA)
                hl.fill(col + (110,))
                screen.blit(hl, (cx - SQR // 2, cy - SQR // 2))
        for s, p in enumerate(board.board):
            if p:
                cx, cy = self.sq_center(s)
                img = pygame.transform.smoothscale(a.pieces[p], (SQR, SQR))
                screen.blit(img, (cx - SQR // 2, cy - SQR // 2))
        if arrows and i >= 0 and hasattr(self, "cl"):
            c = self.cl[i]["class"]
            best = self.an[i]["best"]
            m = self.boards[i].from_uci(self.ucis[i])
            if best and best != self.ucis[i] and c not in ("meilleur", "brillant", "tres_bon", "theorique", "force"):
                bm = self.boards[i].from_uci(best)
                if bm:
                    draw_arrow(screen, self.sq_center(bm.frm), self.sq_center(bm.to), (110, 200, 90))
            cx, cy = self.sq_center(m.to)
            draw_class_icon(screen, a, (cx + SQR // 2 - 6, cy - SQR // 2 + 6), 13, c)
        # coordonnées
        for k in range(8):
            f = k if not self.flipped else 7 - k
            t = a.f_badge.render("abcdefgh"[f], True, self.C["TEXT_DIM"])
            screen.blit(t, (BXR + k * SQR + SQR - 10, BYR + 8 * SQR + 4))
            r = 8 - k if not self.flipped else k + 1
            t = a.f_badge.render(str(r), True, self.C["TEXT_DIM"])
            screen.blit(t, (BXR - 14, BYR + k * SQR + 4))

    def draw_eval_bar(self, screen, ev):
        r = pygame.Rect(BXR - 44, BYR, 22, 8 * SQR)
        pygame.draw.rect(screen, (30, 30, 34), r, border_radius=4)
        f = ev.bar()
        h = int(r.h * f)
        wr = pygame.Rect(r.x, r.bottom - h, r.w, h) if not self.flipped else pygame.Rect(r.x, r.y, r.w, h)
        pygame.draw.rect(screen, (240, 238, 232), wr, border_radius=4)
        pygame.draw.rect(screen, (120, 85, 52), r, 2, border_radius=4)
        a = self.app.assets
        txt = ev.text().replace("+", "")
        t = a.f_badge.render(txt, True, (40, 40, 40) if f >= 0.5 else (230, 230, 230))
        t = pygame.transform.rotate(t, 0)
        if t.get_width() > r.w - 2:
            t = pygame.transform.smoothscale(t, (r.w - 2, t.get_height()))
        white_bottom = not self.flipped
        y = (r.bottom - 14) if (f >= 0.5) == white_bottom else r.y + 3
        screen.blit(t, t.get_rect(midtop=(r.centerx, y)))

    def draw_waiting(self, screen):
        a, C = self.app.assets, self.C
        box = pygame.Rect(PX2, 120, PW2, 300)
        pygame.draw.rect(screen, C["PANEL"], box, border_radius=14)
        pygame.draw.rect(screen, C["GOLD"], box, 2, border_radius=14)
        draw_coach(screen, (box.centerx, box.y + 80), 46, "neutre", self.t)
        if self.state == "erreur":
            msg = "Oups, je n'ai pas réussi à analyser cette partie."
        else:
            dots = "." * (1 + int(self.t * 2) % 3)
            msg = "%s analyse ta partie avec %s%s" % (analyse.COACH_NAME, analyse.engine_name(), dots)
        t = a.f_small_b.render(msg, True, C["TEXT"])
        screen.blit(t, t.get_rect(center=(box.centerx, box.y + 160)))
        sub = a.f_tiny.render("Je regarde chaque coup, les tiens et ceux de ton adversaire.", True, C["TEXT_DIM"])
        screen.blit(sub, sub.get_rect(center=(box.centerx, box.y + 188)))
        bar = pygame.Rect(box.x + 40, box.y + 222, box.w - 80, 18)
        pygame.draw.rect(screen, (30, 20, 12), bar, border_radius=9)
        p = self.job.progress if self.job else 1
        pygame.draw.rect(screen, C["GOLD"], (bar.x, bar.y, max(18, int(bar.w * p)), bar.h), border_radius=9)
        t = a.f_tiny_b.render("%d %%" % int(p * 100), True, C["TEXT"])
        screen.blit(t, t.get_rect(center=(box.centerx, bar.bottom + 18)))

    # ---- résumé
    def draw_summary(self, screen):
        a, C = self.app.assets, self.C
        cl = self.cl
        # cartes de précision
        y0 = 80
        sides = ("w", "b") if self.human != "b" else ("b", "w")
        for k, c in enumerate(sides):
            r = pygame.Rect(BXR - 40 + k * 300, y0, 284, 112)
            pygame.draw.rect(screen, C["PANEL"], r, border_radius=12)
            pygame.draw.rect(screen, C["GOLD"] if c == self.human else (120, 85, 52), r, 2, border_radius=12)
            name = self.names[c] + (" (toi)" if c == self.human else "")
            t = a.f_small_b.render(name, True, C["TEXT"])
            screen.blit(t, (r.x + 16, r.y + 12))
            t = a.f_tiny.render("Blancs" if c == "w" else "Noirs", True, C["TEXT_DIM"])
            screen.blit(t, (r.right - t.get_width() - 14, r.y + 15))
            acc = analyse.accuracy(cl, c)
            t = a.f_big.render(("%.1f" % acc).replace(".", ",") + " %", True,
                               (130, 200, 110) if acc >= 80 else ((240, 200, 70) if acc >= 60 else (230, 110, 90)))
            screen.blit(t, (r.x + 16, r.y + 44))
            t = a.f_tiny.render("précision", True, C["TEXT_DIM"])
            screen.blit(t, (r.x + 18, r.y + 86))
        # courbe d'évaluation
        g = pygame.Rect(BXR - 40, 214, 584, 170)
        self.draw_graph(screen, g, None)
        t = a.f_tiny.render("Courbe d'évaluation : clique dessus pour aller à ce moment de la partie.", True,
                            C["TEXT_DIM"])
        screen.blit(t, (g.x, g.bottom + 6))
        # moments clés
        y = 418
        t = a.f_small_b.render("Moments clés", True, C["GOLD"])
        screen.blit(t, (g.x, y))
        y += 30
        keys = sorted(range(len(cl)), key=lambda i: -cl[i]["loss"] if cl[i]["class"] not in ("brillant", "tres_bon")
                      else -1.0)
        keys = [i for i in keys if cl[i]["class"] in ("brillant", "tres_bon", "gaffe", "erreur", "manque")][:7]
        self.move_rects = []
        if not keys:
            t = a.f_small.render("Aucun moment décisif : une partie très régulière.", True, C["TEXT_DIM"])
            screen.blit(t, (g.x, y))
        for i in sorted(keys):
            r = pygame.Rect(g.x, y, g.w, 30)
            if r.collidepoint(pygame.mouse.get_pos()):
                pygame.draw.rect(screen, C["PANEL_2"], r, border_radius=6)
            draw_class_icon(screen, a, (r.x + 14, r.centery), 11, cl[i]["class"])
            num = "%d%s %s" % (i // 2 + 1, "." if i % 2 == 0 else "...", self.sans[i])
            who = "toi" if cl[i]["mover"] == self.human else self.names[cl[i]["mover"]]
            t = a.f_small_b.render(num, True, C["TEXT"])
            screen.blit(t, (r.x + 34, r.y + 4))
            t2 = a.f_small.render("%s · %s" % (analyse.CLASSES[cl[i]["class"]][0], who), True,
                                  class_color(cl[i]["class"]))
            screen.blit(t2, (r.x + 50 + t.get_width(), r.y + 4))
            self.move_rects.append((r, i))
            y += 32
        # panneau de droite : coach + tableau
        bub = pygame.Rect(PX2, 70, PW2, 210)
        self.draw_bubble(screen, bub, analyse.summary(cl, self.human, self.names, self.result_text), "bien"
                         if (self.human is None or analyse.accuracy(cl, self.human) >= 70) else "neutre")
        tab = pygame.Rect(PX2, 296, PW2, 384)
        pygame.draw.rect(screen, C["PANEL"], tab, border_radius=12)
        pygame.draw.rect(screen, (120, 85, 52), tab, 2, border_radius=12)
        hx = (tab.right - 150, tab.right - 60)
        for k, c in enumerate(sides):
            t = a.f_tiny_b.render(self.names[c][:10], True, C["TEXT"])
            screen.blit(t, t.get_rect(center=(hx[k], tab.y + 18)))
        yy = tab.y + 38
        for c in analyse.CLASS_ORDER:
            draw_class_icon(screen, a, (tab.x + 24, yy + 13), 11, c)
            t = a.f_small.render(analyse.CLASSES[c][0], True, class_color(c))
            screen.blit(t, (tab.x + 44, yy + 2))
            for k, side in enumerate(sides):
                n = sum(1 for x in cl if x["mover"] == side and x["class"] == c)
                t = a.f_small_b.render(str(n), True, C["TEXT"] if n else (110, 90, 70))
                screen.blit(t, t.get_rect(center=(hx[k], yy + 13)))
            yy += 31

    def draw_graph(self, screen, g, current):
        C = self.C
        self.graph_rect = g
        pygame.draw.rect(screen, (34, 32, 38), g, border_radius=8)
        n = len(self.an)
        if n >= 2:
            pts = [(g.x + k * g.w / float(n - 1), g.bottom - self.an[k]["eval"].bar() * g.h) for k in range(n)]
            poly = [(g.x, g.bottom)] + pts + [(g.right, g.bottom)]
            pygame.draw.polygon(screen, (236, 234, 226), poly)
            pygame.draw.line(screen, (130, 130, 140), (g.x, g.centery), (g.right, g.centery), 1)
            for i, c in enumerate(self.cl):
                if c["class"] in ("gaffe", "erreur", "manque", "brillant", "tres_bon"):
                    x, y = pts[i + 1]
                    pygame.draw.circle(screen, class_color(c["class"]), (int(x), int(y)), 4)
            if current is not None:
                x = g.x + (current + 1) * g.w / float(n - 1)
                pygame.draw.line(screen, C["GOLD"], (x, g.y), (x, g.bottom), 2)
        pygame.draw.rect(screen, (120, 85, 52), g, 2, border_radius=8)

    def draw_bubble(self, screen, rect, text, mood):
        a, C = self.app.assets, self.C
        draw_coach(screen, (rect.x + 36, rect.y + 42), 30, mood, self.t)
        for k, line in enumerate((analyse.COACH_NAME, "coach IA")):
            t = (a.f_small_b if k == 0 else a.f_badge).render(line, True, (190, 180, 255))
            screen.blit(t, t.get_rect(center=(rect.x + 36, rect.y + 92 + k * 17)))
        bub = pygame.Rect(rect.x + 80, rect.y, rect.w - 80, rect.h)
        pygame.draw.rect(screen, (250, 244, 232), bub, border_radius=14)
        pygame.draw.polygon(screen, (250, 244, 232), [(bub.x, bub.y + 30), (bub.x - 12, bub.y + 40), (bub.x, bub.y + 50)])
        font = a.f_small
        lines = wrap(text, font, bub.w - 28)
        lh = 22
        if len(lines) * lh > bub.h - 20:
            font = a.f_tiny
            lines = wrap(text, font, bub.w - 24)
            lh = 18
        for k, line in enumerate(lines):
            if 12 + (k + 1) * lh > bub.h:
                break
            screen.blit(font.render(line, True, (50, 34, 22)), (bub.x + 14, bub.y + 10 + k * lh))

    # ---- coup par coup
    def text_for(self, i):
        if i < 0:
            return ("Voici la position de départ. Avance avec la flèche → du clavier (ou le bouton >) : "
                    "pour chaque coup, je te dis s'il était bon ou non, ce qu'il fait, et ce qu'il fallait jouer.")
        if i not in self.texts:
            self.texts[i] = analyse.explain(self.ucis, self.an, self.cl, i, self.human, self.names)
        return self.texts[i]

    def draw_moves(self, screen):
        a, C = self.app.assets, self.C
        i = self.idx
        self.draw_board(screen, i)
        self.draw_eval_bar(screen, self.an[i + 1]["eval"])
        # noms au-dessus / au-dessous de l'échiquier
        top, bottom = ("w", "b") if self.flipped else ("b", "w")
        for c, y in ((top, BYR - 26), (bottom, BYR + 8 * SQR + 18)):
            t = a.f_small_b.render(self.names[c] + (" (toi)" if c == self.human else ""), True, C["TEXT"])
            screen.blit(t, (BXR, y))
        # en-tête de la catégorie
        if i >= 0:
            c = self.cl[i]["class"]
            draw_class_icon(screen, a, (PX2 + 18, 82), 15, c)
            num = "%d%s %s" % (i // 2 + 1, "." if i % 2 == 0 else "...", self.sans[i])
            t = a.f_med_b.render("%s  ·  %s" % (num, analyse.CLASSES[c][0]), True, class_color(c))
            screen.blit(t, (PX2 + 42, 68))
            mood = "bien" if c in ("brillant", "tres_bon", "meilleur", "excellent", "bon", "theorique", "force") else \
                ("neutre" if c == "imprecision" else "mal")
            if self.human is not None and self.cl[i]["mover"] != self.human:
                mood = "neutre" if mood == "bien" else "bien"     # une erreur de l'adversaire est une bonne nouvelle
        else:
            t = a.f_med_b.render("Position de départ", True, C["TEXT"])
            screen.blit(t, (PX2, 68))
            mood = "neutre"
        self.draw_bubble(screen, pygame.Rect(PX2, 104, PW2, 300), self.text_for(i), mood)
        # courbe compacte
        self.draw_graph(screen, pygame.Rect(PX2, 414, PW2, 56), i)
        # liste des coups
        box = pygame.Rect(PX2, 480, PW2, 200)
        pygame.draw.rect(screen, C["PANEL"], box, border_radius=10)
        pygame.draw.rect(screen, (120, 85, 52), box, 2, border_radius=10)
        self.move_rects = []
        rows = (len(self.ucis) + 1) // 2
        for row in range(self.list_scroll, min(rows, self.list_scroll + 8)):
            y = box.y + 6 + (row - self.list_scroll) * 24
            t = a.f_tiny.render("%d." % (row + 1), True, C["TEXT_DIM"])
            screen.blit(t, (box.x + 10, y + 3))
            for k in range(2):
                j = row * 2 + k
                if j >= len(self.ucis):
                    break
                r = pygame.Rect(box.x + 46 + k * 196, y, 186, 22)
                if j == i:
                    pygame.draw.rect(screen, C["BTN_SEL"], r, border_radius=5)
                elif r.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(screen, C["PANEL_2"], r, border_radius=5)
                draw_class_icon(screen, a, (r.x + 11, r.centery), 9, self.cl[j]["class"])
                t = a.f_small_b.render(self.sans[j], True, C["TEXT"])
                screen.blit(t, (r.x + 26, r.y))
                self.move_rects.append((r, j))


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
