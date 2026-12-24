"""Leçons interactives.

Chaque étape :
  text     : explication affichée
  fen      : position
  goal     : None (lecture seule), "any" (n'importe quel coup légal),
             {"line": [...], "mate_end": True} : exercice en plusieurs coups (coups du joueur et
             réponses automatiques de l'adversaire en alternance ; un élément peut être une liste
             de coups acceptés ; mate_end : sur le dernier coup, tout mat est accepté),
             "mate" (n'importe quel coup qui fait mat), "no_mate" (tout coup qui empêche
             le mat en 1 adverse), {"save": "e4"} (mettre la pièce de e4 à l'abri)
             ou une liste de coups UCI acceptés
  success  : message affiché quand le bon coup est joué
  marks    : cases à mettre en évidence (facultatif)
"""

from engine import Board

_DOUBLE_PUSHES = [f + "2" + f + "4" for f in "abcdefgh"]
START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"


def after(fen, moves):
    """Position obtenue en jouant une suite de coups (UCI, séparés par des espaces)."""
    b = Board(fen)
    for u in moves.split():
        m = b.from_uci(u)
        if m is None:
            raise ValueError("coup illégal dans une leçon : %s" % u)
        b.push(m)
    return b.fen()


GREEK = "r1bq1rk1/pp1n1ppp/2n1p3/2ppP3/1b1P4/2NB1N2/PPP2PPP/R1BQ1RK1 w - - 0 9"
LEGAL = "e2e4 e7e5 g1f3 d7d6 f1c4 c8g4 b1c3 g7g6"

LESSONS = [
    # =============================================================== DÉBUTANT
    {"title": "L'échiquier et le but du jeu", "level": "Débutant", "steps": [
        {"text": "L'échiquier a 64 cases. Les colonnes vont de a à h, les rangées de 1 à 8. "
                 "La case en bas à droite est toujours une case claire.",
         "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "goal": None},
        {"text": "Chaque camp a 16 pièces : 1 roi, 1 dame, 2 tours, 2 fous, 2 cavaliers et 8 pions. "
                 "Les Blancs commencent toujours.",
         "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", "goal": None},
        {"text": "Le but : mettre le roi adverse en ÉCHEC ET MAT, c'est-à-dire l'attaquer "
                 "sans qu'il puisse s'échapper. Le roi n'est jamais capturé.",
         "fen": "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", "goal": None},
    ]},
    {"title": "La tour", "level": "Débutant", "steps": [
        {"text": "La tour se déplace en ligne droite, horizontalement ou verticalement, d'autant de "
                 "cases qu'elle veut. Clique sur la tour pour voir ses coups.",
         "fen": "7k/8/8/8/3R4/8/8/K7 w - - 0 1", "goal": "any",
         "success": "Bien ! La tour contrôle beaucoup de cases sur un échiquier vide."},
        {"text": "Capture le pion noir avec ta tour.",
         "fen": "7k/3p4/8/8/3R4/8/8/K7 w - - 0 1", "goal": ["d4d7"], "marks": ["d7"],
         "success": "Bravo ! On capture en prenant la place de la pièce adverse."},
    ]},
    {"title": "Le fou", "level": "Débutant", "steps": [
        {"text": "Le fou se déplace en diagonale, d'autant de cases qu'il veut. "
                 "Il reste toujours sur des cases de la même couleur. Capture le cavalier noir.",
         "fen": "7k/6n1/8/8/3B4/8/8/K7 w - - 0 1", "goal": ["d4g7"], "marks": ["g7"],
         "success": "Parfait ! Chaque camp a un fou de cases claires et un fou de cases foncées."},
    ]},
    {"title": "La dame", "level": "Débutant", "steps": [
        {"text": "La dame est la pièce la plus puissante : elle combine la tour et le fou. "
                 "Capture la tour noire.",
         "fen": "k7/8/8/7r/8/8/8/K2Q4 w - - 0 1", "goal": ["d1h5"], "marks": ["h5"],
         "success": "Excellent ! La dame vaut environ 9 pions."},
    ]},
    {"title": "Le roi", "level": "Débutant", "steps": [
        {"text": "Le roi se déplace d'une seule case dans toutes les directions. "
                 "Il ne peut jamais aller sur une case attaquée. Capture le pion noir.",
         "fen": "7k/8/8/4p3/4K3/8/8/8 w - - 0 1", "goal": ["e4e5"], "marks": ["e5"],
         "success": "Bien joué ! Le roi est précieux mais il sait aussi se battre."},
    ]},
    {"title": "Le cavalier", "level": "Débutant", "steps": [
        {"text": "Le cavalier se déplace en « L » : deux cases dans une direction puis une sur le côté. "
                 "C'est la seule pièce qui peut sauter par-dessus les autres. Joue un cavalier.",
         "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
         "goal": ["g1f3", "g1h3", "b1c3", "b1a3"],
         "success": "Bravo ! Le cavalier a sauté par-dessus les pions."},
        {"text": "Capture le fou noir avec le cavalier.",
         "fen": "7k/8/3b4/8/4N3/8/8/K7 w - - 0 1", "goal": ["e4d6"], "marks": ["d6"],
         "success": "Très bien !"},
    ]},
    {"title": "Le pion", "level": "Débutant", "steps": [
        {"text": "Le pion avance tout droit d'une case. Lors de son tout premier coup, "
                 "il peut avancer de deux cases. Avance un pion de deux cases.",
         "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
         "goal": _DOUBLE_PUSHES,
         "success": "Parfait ! Les pions centraux (d et e) sont les plus utiles au début."},
        {"text": "Le pion capture en diagonale, d'une case vers l'avant. Capture le pion noir.",
         "fen": "4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1", "goal": ["e4d5"], "marks": ["d5"],
         "success": "Bien ! Le pion avance tout droit mais prend en diagonale."},
        {"text": "Quand un pion atteint la dernière rangée, il se transforme (PROMOTION) "
                 "en dame, tour, fou ou cavalier. Amène ton pion en e8 et choisis la dame.",
         "fen": "k7/4P3/8/8/8/8/8/4K3 w - - 0 1", "goal": ["e7e8q"], "marks": ["e8"],
         "success": "Une nouvelle dame ! Et elle met même le roi noir en échec."},
    ]},
    {"title": "La prise en passant", "level": "Débutant", "steps": [
        {"text": "Le pion noir vient d'avancer de deux cases (d7-d5) et se retrouve à côté de ton pion. "
                 "Tu peux le prendre « en passant », comme s'il n'avait avancé que d'une case. "
                 "Joue e5xd6.",
         "fen": "4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1", "goal": ["e5d6"], "marks": ["d6"],
         "success": "Bravo ! Attention : ce coup n'est possible qu'immédiatement après l'avance double."},
    ]},
    {"title": "Le roque", "level": "Débutant", "steps": [
        {"text": "Le roque met le roi à l'abri et active la tour. Déplace le roi de deux cases "
                 "vers une tour : la tour saute de l'autre côté du roi. Roque !",
         "fen": "r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1",
         "goal": ["e1g1", "e1c1"], "marks": ["g1", "c1"],
         "success": "Bien ! Conditions : ni le roi ni la tour n'ont bougé, aucune pièce entre eux, "
                    "et le roi n'est pas en échec et ne traverse pas une case attaquée."},
    ]},
    {"title": "Échec, mat et pat", "level": "Débutant", "steps": [
        {"text": "Ton roi est en ÉCHEC : il est attaqué par la tour noire. Tu dois parer l'échec "
                 "(fuir, capturer l'attaquant ou s'interposer).",
         "fen": "4k3/8/8/8/8/8/4r3/4K3 w - - 0 1", "goal": "any",
         "success": "Bien ! Ici, le plus fort était de capturer la tour (Rxe2) : elle n'était pas défendue."},
        {"text": "Donne échec et mat en un coup !",
         "fen": "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", "goal": "mate",
         "success": "ÉCHEC ET MAT ! Le roi noir ne peut pas s'échapper : c'est le mat du couloir."},
        {"text": "Attention au PAT : ici les Noirs doivent jouer, leur roi n'est pas en échec, "
                 "mais ils n'ont aucun coup légal. La partie est nulle ! Évite cela quand tu gagnes.",
         "fen": "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1", "goal": None},
    ]},
    {"title": "La valeur des pièces", "level": "Débutant", "steps": [
        {"text": "Chaque pièce a une valeur : pion 1, cavalier 3, fou 3, tour 5, dame 9. "
                 "Le roi n'a pas de prix : le perdre, c'est perdre la partie.",
         "fen": START, "goal": None},
        {"text": "Tu peux prendre le pion d5 ou la dame e5. Fais la capture la plus rentable !",
         "fen": "7k/8/8/3pq3/8/5N2/1B6/3R2K1 w - - 0 1", "goal": ["f3e5", "b2e5"], "marks": ["e5", "d5"],
         "success": "Bravo : la dame vaut 9 points, le pion seulement 1. Compte toujours avant de prendre !"},
    ]},
    {"title": "Protéger ses pièces", "level": "Débutant", "steps": [
        {"text": "Le pion noir attaque ton cavalier. Mets-le à l'abri sur une case où il ne peut pas être pris.",
         "fen": "4k3/8/8/3p4/4N3/8/8/4K3 w - - 0 1", "goal": {"save": "e4"}, "marks": ["e4"],
         "success": "Ton cavalier est sauvé. Avant chaque coup, vérifie qu'aucune de tes pièces n'est en prise !"},
        {"text": "Ta dame est attaquée par le cavalier noir. Sauve-la ! (La défendre ne suffit pas : "
                 "un cavalier qui prend une dame, c'est toujours une bonne affaire.)",
         "fen": "4k3/8/8/8/8/4n3/8/3QK3 w - - 0 1", "goal": {"save": "d1"}, "marks": ["d1"],
         "success": "Bien vu : une pièce attaquée par une pièce moins chère doit bouger."},
    ]},
    {"title": "Le coup du berger", "level": "Débutant", "steps": [
        {"text": "Les Blancs menacent Dxf7 mat : la dame et le fou visent tous les deux f7. "
                 "Tu joues les Noirs : empêche le mat !",
         "fen": "r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 3 3", "goal": "no_mate",
         "marks": ["f7"],
         "success": "Parfait ! g6 ou De7 sont les défenses les plus courantes. Ne tombe jamais dans ce piège."},
        {"text": "Ici, les Noirs n'ont pas vu la menace. À toi de donner le mat !",
         "fen": "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4", "goal": "mate",
         "success": "Dxf7# : c'est le coup du berger, le mat le plus célèbre chez les débutants."},
    ]},
    {"title": "Mat avec deux tours", "level": "Débutant", "steps": [
        {"text": "Avec deux tours, on fait « l'escalier » : une tour coupe une rangée, l'autre donne échec. "
                 "Commence par couper le roi : place une tour sur la 7e rangée.",
         "fen": "4k3/8/8/8/8/8/1R6/R5K1 w - - 0 1", "goal": ["b2b7", "a1a7"],
         "success": "Le roi noir est enfermé sur la dernière rangée."},
        {"text": "Le roi noir s'est déplacé. Donne maintenant le mat avec l'autre tour !",
         "fen": after("4k3/8/8/8/8/8/1R6/R5K1 w - - 0 1", "b2b7 e8f8"), "goal": "mate",
         "success": "Mat ! Cette technique marche depuis n'importe où sur l'échiquier."},
    ]},
    # ========================================================== INTERMÉDIAIRE
    {"title": "La fourchette", "level": "Intermédiaire", "steps": [
        {"text": "Une FOURCHETTE est une attaque de deux pièces en même temps. "
                 "Trouve le coup de cavalier qui attaque le roi et la tour.",
         "fen": "r3k3/8/8/1N6/8/8/8/4K3 w - - 0 1", "goal": ["b5c7"],
         "success": "Fourchette ! Le roi doit bouger et la tour tombe."},
        {"text": "Les pions aussi font des fourchettes. Attaque les deux cavaliers.",
         "fen": "4k3/8/3n1n2/8/4P3/8/8/4K3 w - - 0 1", "goal": ["e4e5"],
         "success": "Bravo ! Un pion qui attaque deux pièces gagne forcément du matériel."},
    ]},
    {"title": "Le clouage", "level": "Intermédiaire", "steps": [
        {"text": "Un CLOUAGE immobilise une pièce : si elle bouge, la pièce plus précieuse derrière "
                 "elle est exposée. Cloue le cavalier noir sur son roi.",
         "fen": "4k3/3n4/8/8/8/8/8/4KB2 w - - 0 1", "goal": ["f1b5"],
         "success": "Le cavalier ne peut plus bouger : il est cloué au roi (clouage absolu)."},
    ]},
    {"title": "L'enfilade", "level": "Intermédiaire", "steps": [
        {"text": "L'ENFILADE est un clouage à l'envers : on attaque la pièce la plus précieuse, "
                 "qui doit s'écarter et dévoiler celle de derrière. Gagne la dame noire.",
         "fen": "4q3/8/8/8/4k3/8/8/K6R w - - 0 1", "goal": ["h1e1"],
         "success": "Échec ! Le roi doit s'écarter et la tour prendra la dame."},
    ]},
    {"title": "L'attaque à la découverte", "level": "Intermédiaire", "steps": [
        {"text": "Quand une pièce bouge et DÉCOUVRE l'attaque d'une autre pièce, l'adversaire doit "
                 "parer deux menaces. Ta tour vise le roi noir derrière ton cavalier : gagne la dame !",
         "fen": "4k3/8/8/2q5/4N3/8/7K/4R3 w - - 0 1", "goal": ["e4c5"],
         "success": "Le cavalier prend la dame ET la tour donne échec : coup gagnant."},
    ]},
    {"title": "Le double échec", "level": "Intermédiaire", "steps": [
        {"text": "Un DOUBLE ÉCHEC, c'est deux pièces qui donnent échec en même temps. Impossible de prendre "
                 "les deux ou de s'interposer : le roi DOIT bouger. Trouve un double échec avec le cavalier.",
         "fen": "4k3/8/8/8/4N3/8/8/4R1K1 w - - 0 1", "goal": ["e4d6", "e4f6"],
         "success": "Double échec ! Le cavalier ET la tour attaquent le roi."},
    ]},
    {"title": "La fourchette de dame", "level": "Intermédiaire", "steps": [
        {"text": "La dame est la reine des fourchettes : elle attaque dans 8 directions. "
                 "Trouve le coup qui donne échec ET attaque la tour noire.",
         "fen": "r5k1/6pp/8/8/8/8/6PP/3Q2K1 w - - 0 1", "goal": ["d1d5"],
         "success": "Dd5+ ! Le roi bouge, puis la dame prend la tour en a8."},
    ]},
    {"title": "La surcharge", "level": "Intermédiaire", "steps": [
        {"text": "Une pièce SURCHARGÉE a deux missions à la fois. Ici, la tour d8 protège le cavalier d4 "
                 "ET la dernière rangée. Profite-en : prends le cavalier !",
         "fen": "3r2k1/5ppp/8/8/3n4/3Q4/5PPP/4R1K1 w - - 0 1", "goal": ["d3d4"],
         "success": "Si la tour reprend en d4, elle abandonne la dernière rangée…"},
        {"text": "La tour a repris en d4. Punis-la !",
         "fen": after("3r2k1/5ppp/8/8/3n4/3Q4/5PPP/4R1K1 w - - 0 1", "d3d4 d8d4"), "goal": "mate",
         "success": "Te8# ! La tour ne pouvait pas protéger deux choses à la fois."},
    ]},
    {"title": "Les mats de base", "level": "Intermédiaire", "steps": [
        {"text": "Mat du couloir : le roi est bloqué par ses pions. Donne le mat.",
         "fen": "6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1", "goal": "mate",
         "success": "Mat ! Pense à donner de « l'air » à ton propre roi (h3 ou g3) pour éviter ça."},
        {"text": "Roi + dame contre roi : les rois sont face à face. Donne le mat.",
         "fen": "4k3/8/4K3/8/8/8/8/Q7 w - - 0 1", "goal": "mate",
         "success": "Mat ! Le roi blanc contrôle la 7e rangée et la dame la 8e."},
        {"text": "Roi + tour contre roi : même idée, avec la tour. Donne le mat.",
         "fen": "3k4/8/3K4/8/8/8/8/7R w - - 0 1", "goal": "mate",
         "success": "Mat ! Tu sais maintenant mater avec une seule tour."},
    ]},
    {"title": "Le mat du baiser", "level": "Intermédiaire", "steps": [
        {"text": "Le « mat du baiser » : la dame se colle au roi adverse, protégée par une autre pièce "
                 "(ici ton roi). Donne le mat !",
         "fen": "6k1/Q7/5K2/8/8/8/8/8 w - - 0 1", "goal": "mate",
         "success": "Dg7# ! Le roi noir ne peut pas prendre la dame, protégée par ton roi."},
    ]},
    {"title": "Le pion passé", "level": "Intermédiaire", "steps": [
        {"text": "Un PION PASSÉ n'a plus aucun pion adverse devant lui ni sur les colonnes voisines. "
                 "Règle du carré : trace un carré du pion jusqu'à la dernière rangée. Si le roi adverse "
                 "ne peut pas y entrer, le pion ira à dame tout seul.",
         "fen": "8/8/8/P6k/8/8/8/7K w - - 0 1", "goal": None, "marks": ["a5", "d5", "a8", "d8"]},
        {"text": "Le roi noir est hors du carré : pousse ton pion !",
         "fen": "8/8/8/P6k/8/8/8/7K w - - 0 1", "goal": ["a5a6"],
         "success": "Le roi noir arrivera trop tard."},
        {"text": "Dernière étape : fais une nouvelle dame !",
         "fen": "8/P7/8/8/8/5k2/8/7K w - - 0 1", "goal": ["a7a8q"],
         "success": "Une dame de plus : la partie est gagnée."},
    ]},
    {"title": "Principes d'ouverture", "level": "Intermédiaire", "steps": [
        {"text": "1) Occupe le centre avec tes pions (e4, d4). Joue un pion central de deux cases.",
         "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
         "goal": ["e2e4", "d2d4"], "marks": ["d4", "e4", "d5", "e5"],
         "success": "Bien ! Le centre est la zone la plus importante."},
        {"text": "2) Développe tes pièces mineures (cavaliers et fous) vers le centre. "
                 "Développe ton cavalier côté roi vers sa meilleure case.",
         "fen": "rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq e6 0 2",
         "goal": ["g1f3"],
         "success": "Cf3 développe une pièce ET attaque le pion e5."},
        {"text": "3) Mets ton roi à l'abri en roquant tôt.",
         "fen": "r1bqk1nr/pppp1ppp/2n5/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",
         "goal": ["e1g1"],
         "success": "Le roi est en sécurité et la tour entre en jeu. Bonne partie !"},
    ]},
    # ================================================================ AVANCÉ
    {"title": "Le piège de Légal", "level": "Avancé", "steps": [
        {"text": "Un piège célèbre du XVIIIe siècle. Le fou noir cloue ton cavalier sur ta dame… "
                 "mais ce clouage n'est pas absolu ! Prends le pion e5 avec le cavalier.",
         "fen": after(START, LEGAL), "goal": ["f3e5"],
         "success": "Tu offres ta dame ! Si les Noirs la prennent, c'est mat en deux coups."},
        {"text": "Les Noirs ont pris la dame. Donne échec avec le fou !",
         "fen": after(START, LEGAL + " f3e5 g4d1"), "goal": ["c4f7"],
         "success": "Le roi noir n'a qu'une case : e7."},
        {"text": "Et maintenant, le mat !",
         "fen": after(START, LEGAL + " f3e5 g4d1 c4f7 e8e7"), "goal": "mate",
         "success": "Cd5# ! Trois pièces mineures ont battu une dame. C'est le mat de Légal."},
    ]},
    {"title": "Éviter le pat", "level": "Avancé", "steps": [
        {"text": "Tu as une dame de plus, mais attention : si le roi noir n'a plus aucun coup sans être "
                 "en échec, c'est PAT et la partie est nulle ! Trouve le mat, pas le pat.",
         "fen": "7k/8/6K1/5Q2/8/8/8/8 w - - 0 1", "goal": "mate",
         "success": "Mat ! Df7 aurait été pat : toujours vérifier que l'adversaire peut encore bouger."},
    ]},
    {"title": "La sous-promotion", "level": "Avancé", "steps": [
        {"text": "On promeut presque toujours en dame… mais pas toujours ! Ici, un cavalier donne échec "
                 "et attaque la dame noire en même temps. Promeus ton pion en CAVALIER.",
         "fen": "8/2q1P1k1/8/8/8/8/8/7K w - - 0 1", "goal": ["e7e8n"],
         "success": "e8=C+ ! Fourchette : le roi bouge et le cavalier prend la dame."},
    ]},
    {"title": "Le cadeau grec", "level": "Avancé", "steps": [
        {"text": "Le « cadeau grec » : on sacrifie le fou en h7 pour ouvrir le roi adverse. "
                 "Le pion e5 empêche le cavalier noir de revenir en f6. Joue Fxh7+ !",
         "fen": GREEK, "goal": ["d3h7"],
         "success": "Le roi doit prendre, sinon il perd un pion pour rien."},
        {"text": "Le roi a pris. Le cavalier entre en jeu avec échec !",
         "fen": after(GREEK, "d3h7 g8h7"), "goal": ["f3g5"],
         "success": "Le roi doit reculer."},
        {"text": "Le roi est revenu en g8. Amène ta dame : elle menace mat en h7.",
         "fen": after(GREEK, "d3h7 g8h7 f3g5 h7g8"), "goal": ["d1h5"],
         "success": "Dh5 ! La menace Dh7# oblige les Noirs à se défendre avec une grande précision."},
    ]},
    {"title": "Le mat étouffé", "level": "Avancé", "steps": [
        {"text": "Le « legs de Philidor ». Le cavalier saute avec un double échec (cavalier + dame).",
         "fen": "5rk1/5Npp/8/8/2Q5/8/6PP/6K1 w - - 0 1", "goal": ["f7h6"],
         "success": "Double échec : le roi est obligé d'aller en h8."},
        {"text": "Sacrifie ta dame en g8 ! La tour sera obligée de la prendre.",
         "fen": after("5rk1/5Npp/8/8/2Q5/8/6PP/6K1 w - - 0 1", "f7h6 g8h8"), "goal": ["c4g8"],
         "success": "Le roi ne peut pas prendre : la dame est protégée par le cavalier."},
        {"text": "La tour a pris. Le roi est entouré par ses propres pièces… mat !",
         "fen": after("5rk1/5Npp/8/8/2Q5/8/6PP/6K1 w - - 0 1", "f7h6 g8h8 c4g8 f8g8"), "goal": "mate",
         "success": "Cf7# : le mat étouffé, l'un des plus beaux motifs des échecs."},
    ]},
]


# Ordre des 16 premières leçons (versions précédentes) : sert à convertir l'ancienne progression.
ORIGINAL_TITLES = [
    "L'échiquier et le but du jeu", "La tour", "Le fou", "La dame", "Le roi", "Le cavalier", "Le pion",
    "La prise en passant", "Le roque", "Échec, mat et pat", "La fourchette", "Le clouage", "L'enfilade",
    "L'attaque à la découverte", "Les mats de base", "Principes d'ouverture",
]


# ============================================================ étapes supplémentaires
# Chaque leçon est enrichie d'exercices plus longs (séquences de plusieurs coups) et plus durs.
_EXTRA = {
    "L'échiquier et le but du jeu": [
        {"text": "Les Blancs jouent toujours le premier coup. Avance le pion devant ton roi de deux cases, "
                 "jusqu'à la case e4.", "fen": START, "goal": ["e2e4"], "marks": ["e4"],
         "success": "Bravo ! e4 est l'un des meilleurs premiers coups : il prend le centre."},
        {"text": "Les Noirs ont répondu e5. Joue maintenant ton cavalier g1 vers le centre, en f3.",
         "fen": after(START, "e2e4 e7e5"), "goal": ["g1f3"], "marks": ["f3"],
         "success": "Parfait : ton cavalier attaque déjà le pion e5."},
    ],
    "La tour": [
        {"text": "Exercice en deux coups : capture les deux pions noirs avec ta tour. "
                 "Commence par celui qui est sur la même colonne.",
         "fen": "7k/p2p4/8/8/3R4/8/8/K7 w - - 0 1",
         "goal": {"line": ["d4d7", "h8g8", "d7a7"]}, "marks": ["d7", "a7"],
         "success": "Deux pions en deux coups : la tour adore les lignes ouvertes."},
        {"text": "Le roi blanc enferme le roi noir sur la dernière rangée. Donne le mat avec la tour !",
         "fen": "6k1/8/6K1/8/8/8/8/R7 w - - 0 1", "goal": "mate",
         "success": "Ta8# ! Le roi et la tour travaillent ensemble."},
    ],
    "Le fou": [
        {"text": "Le pion noir est sur une case de la même couleur que ton fou, mais pas sur sa diagonale. "
                 "Va le capturer en deux coups.",
         "fen": "7k/8/8/2p5/8/8/8/K1B5 w - - 0 1",
         "goal": {"line": [["c1e3", "c1a3"], "h8g8", ["e3c5", "a3c5"]]}, "marks": ["c5"],
         "success": "Le fou a changé de diagonale, mais il est resté sur les cases foncées."},
    ],
    "La dame": [
        {"text": "Deux pièces noires sont à ta portée. Prends d'abord la plus précieuse, puis l'autre.",
         "fen": "7k/8/8/r7/8/8/3Q4/4n2K w - - 0 1",
         "goal": {"line": ["d2a5", "h8g8", "a5e1"]}, "marks": ["a5", "e1"],
         "hint": "Commence par la tour (5 points) : le cavalier (3 points) ne s'enfuira pas.",
         "success": "Une tour puis un cavalier : 8 points gagnés en deux coups !"},
    ],
    "Le roi": [
        {"text": "Un roi ne peut jamais aller sur une case attaquée. Un seul des deux pions noirs peut être "
                 "capturé : lequel ?",
         "fen": "7k/8/8/2p5/3pKp2/8/8/8 w - - 0 1", "goal": ["e4f4"], "marks": ["d4", "f4"],
         "success": "Exact : le pion d4 est protégé par c5, le roi ne peut pas le prendre."},
        {"text": "Les deux rois ne peuvent jamais être côte à côte : il reste toujours au moins une case "
                 "entre eux. Ici, aucun des deux rois ne peut avancer vers l'autre.",
         "fen": "8/8/8/4k3/8/4K3/8/8 w - - 0 1", "goal": None, "marks": ["d4", "e4", "f4"]},
    ],
    "Le cavalier": [
        {"text": "Le cavalier doit atteindre le pion noir en deux sauts. Trouve le chemin !",
         "fen": "7k/8/8/8/4p3/8/8/KN6 w - - 0 1",
         "goal": {"line": [["b1c3", "b1d2"], "h8g8", ["c3e4", "d2e4"]]}, "marks": ["e4"],
         "success": "Deux sauts en L : le cavalier a besoin d'un peu d'avance pour arriver."},
    ],
    "Le pion": [
        {"text": "Un pion bloqué par une pièce devant lui ne peut plus avancer. Avance (sans prendre) "
                 "le seul pion qui peut encore avancer tout droit.",
         "fen": "4k3/8/8/3pp3/3PP3/8/7P/4K3 w - - 0 1", "goal": ["h2h3", "h2h4"],
         "success": "Les pions d4 et e4 sont bloqués : seul le pion h est libre."},
    ],
    "La prise en passant": [
        {"text": "Même règle pour les Noirs : le pion blanc vient d'avancer de deux cases (d2-d4). "
                 "Prends-le en passant avec ton pion e4.",
         "fen": "4k3/8/8/8/3Pp3/8/8/4K3 b - d3 0 1", "goal": ["e4d3"], "marks": ["d3"],
         "success": "Bravo ! Le pion noir prend en d3, et le pion blanc disparaît."},
    ],
    "Le roque": [
        {"text": "Avec les Noirs maintenant : fais le grand roque (vers la tour a8).",
         "fen": "r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R b KQkq - 0 1", "goal": ["e8c8"],
         "success": "Le roi va en c8 et la tour en d8."},
        {"text": "Le fou noir attaque la case f1 : le petit roque est interdit, car le roi ne peut pas "
                 "traverser une case attaquée. Fais le roque qui est encore possible.",
         "fen": "4k3/8/8/8/2b5/8/8/R3K2R w KQ - 0 1", "goal": ["e1c1"], "marks": ["f1"],
         "success": "Bien vu : seul le grand roque était autorisé."},
    ],
    "Échec, mat et pat": [
        {"text": "Ton roi est en échec. Cette fois, ne le déplace pas : place une pièce entre la tour "
                 "et ton roi pour bloquer l'échec.",
         "fen": "4k3/4r3/8/8/8/8/3P1P2/4KB2 w - - 0 1", "goal": ["f1e2"],
         "success": "Le fou s'interpose : c'est la troisième façon de parer un échec."},
        {"text": "Mat avec la dame et le roi : le roi blanc empêche le roi noir de sortir. Donne le mat.",
         "fen": "k7/8/1K6/8/8/8/7Q/8 w - - 0 1", "goal": "mate",
         "success": "Mat ! La dame contrôle la 8e rangée, le roi blanc tout le reste."},
    ],
    "La valeur des pièces": [
        {"text": "Échange : ton fou peut prendre une tour protégée, ta tour peut prendre un cavalier "
                 "protégé. Quel échange te rapporte le plus ?",
         "fen": "7k/1p4p1/2r2n2/8/B7/8/8/5RK1 w - - 0 1", "goal": ["a4c6"], "marks": ["c6", "f6"],
         "success": "Fxc6 : tu donnes un fou (3) pour une tour (5), tu gagnes 2 points. "
                    "Txf6 t'aurait fait perdre 2 points."},
    ],
    "Protéger ses pièces": [
        {"text": "Ton fou est attaqué par un cavalier. Une pièce de même valeur ? Tu peux le déplacer "
                 "OU le défendre. Choisis une solution.",
         "fen": "4k3/8/8/8/1n6/3B4/8/6K1 w - - 0 1", "goal": {"save": "d3"}, "marks": ["d3"],
         "success": "Bien : si le cavalier prend un fou défendu, c'est un échange égal."},
    ],
    "Le coup du berger": [
        {"text": "Avec les Noirs : la dame blanche attaque e5 dès le 2e coup. Défends le pion e5 avec "
                 "ton cavalier b8 ; les Blancs vont ensuite sortir leur fou en c4.",
         "fen": after(START, "e2e4 e7e5 d1h5"),
         "goal": {"line": ["b8c6", "f1c4", ["g7g6", "d8e7", "d8f6"]]},
         "hint": "D'abord Cc6, puis bloque la menace sur f7 (g6, De7 ou Df6).",
         "success": "Tu as évité les deux pièges : e5 et f7 sont défendus."},
        {"text": "La dame revient en f3 et menace encore f7. Développe un cavalier pour défendre !",
         "fen": after(START, "e2e4 e7e5 d1h5 b8c6 f1c4 g7g6 h5f3"), "goal": "no_mate",
         "success": "Cf6 était le meilleur : il défend ET développe une pièce."},
    ],
    "Mat avec deux tours": [
        {"text": "L'escalier complet : le roi noir est au centre. Donne échec avec une tour, puis l'autre, "
                 "en le repoussant rangée par rangée jusqu'au bord (4 coups).",
         "fen": "8/8/8/3k4/8/8/6R1/K6R w - - 0 1",
         "goal": {"line": ["g2g5", "d5c6", "h1h6", "c6b7", "g5g7", "b7c8", "h6h8"], "mate_end": True},
         "hint": "Tg5+, Th6+, Tg7+ puis Th8# : les tours montent chacune leur tour.",
         "success": "Mat ! Les tours ont gravi l'escalier jusqu'à la 8e rangée."},
    ],
    "La fourchette": [
        {"text": "Fourchette royale : trouve le saut de cavalier qui attaque le roi ET la dame, "
                 "puis gagne la dame.",
         "fen": "2q3k1/5ppp/8/3N4/8/8/5PPP/6K1 w - - 0 1",
         "goal": {"line": ["d5e7", "g8h8", "e7c8"]},
         "success": "Ce7+ puis Cxc8 : la dame tombe."},
    ],
    "Le clouage": [
        {"text": "Le cavalier cloué ne peut pas bouger. Attaque-le avec un pion, puis prends-le !",
         "fen": "r3k3/8/2n5/1B6/3P4/8/8/4K3 w - - 0 1",
         "goal": {"line": ["d4d5", "a8d8", "d5c6"]},
         "success": "Un pion qui attaque une pièce clouée gagne presque toujours."},
    ],
    "L'enfilade": [
        {"text": "Enfilade avec le fou : donne échec sur la grande diagonale, puis prends la tour qui est "
                 "derrière le roi.",
         "fen": "8/8/B7/3k4/8/K7/8/7r w - - 0 1",
         "goal": {"line": ["a6b7", "d5e5", "b7h1"]},
         "success": "Fb7+ puis Fxh1 : le roi a dû dévoiler sa tour."},
    ],
    "L'attaque à la découverte": [
        {"text": "Ta tour vise le roi noir derrière ton fou. Bouge le fou en prenant la dame : "
                 "échec à la découverte !",
         "fen": "3k3q/8/8/8/3B4/8/8/3R2K1 w - - 0 1", "goal": ["d4h8"],
         "success": "Fxh8 avec échec de la tour : la dame est gagnée sans contrepartie."},
    ],
    "Le double échec": [
        {"text": "Le roi noir est entouré par ses pièces. Un double échec, et c'est mat !",
         "fen": "3qkb2/3p1p2/8/8/4N3/8/8/4R1K1 w - - 0 1", "goal": "mate",
         "success": "Mat par double échec : le roi ne pouvait ni fuir ni parer deux échecs."},
    ],
    "La fourchette de dame": [
        {"text": "Une autre fourchette de dame : échec au roi et attaque du fou non protégé. "
                 "Joue-la, puis prends le fou.",
         "fen": "4k3/8/8/b7/8/8/8/3Q2K1 w - - 0 1",
         "goal": {"line": ["d1a4", "e8f7", "a4a5"]},
         "success": "Da4+ puis Dxa5 : les pièces non protégées sont des cibles."},
    ],
    "Les mats de base": [
        {"text": "Roi + tour : dernier exemple. Le roi blanc enferme, la tour frappe. Donne le mat.",
         "fen": "k7/8/1K6/8/8/8/8/2R5 w - - 0 1", "goal": "mate",
         "success": "Tc8# !"},
    ],
    "Le mat du baiser": [
        {"text": "Même idée avec un fou : la dame se colle au roi, protégée par le fou d3. Mat en un coup !",
         "fen": "5rk1/5pp1/8/7Q/8/3B4/8/6K1 w - - 0 1", "goal": "mate",
         "success": "Dh7# : la dame est protégée par le fou, le roi est coincé."},
    ],
    "Le pion passé": [
        {"text": "Avec les Noirs : ton roi est DANS le carré du pion blanc. Rattrape-le "
                 "(rapproche-toi en diagonale, puis prends-le).",
         "fen": "8/8/8/4k3/P7/8/8/7K b - - 0 1",
         "goal": {"line": ["e5d5", "a4a5", "d5c6", "a5a6", "c6b6", "a6a7", "b6a7"]},
         "hint": "Rd5, Rc6, Rb6 puis Rxa7 : toujours vers le pion.",
         "success": "Rattrapé ! La règle du carré marche dans les deux sens."},
    ],
    "Principes d'ouverture": [
        {"text": "Mets tout en pratique : joue une ouverture complète (centre, développement, roque). "
                 "e4, puis Cf3, Fc4 et enfin le petit roque.",
         "fen": START,
         "goal": {"line": ["e2e4", "e7e5", "g1f3", "b8c6", "f1c4", "f8c5", "e1g1"]},
         "hint": "Dans l'ordre : e4, Cf3, Fc4, puis O-O.",
         "success": "C'est l'Italienne, l'une des plus vieilles ouvertures du monde. Bien joué !"},
    ],
    "Le piège de Légal": [
        {"text": "Et si les Noirs ne prennent pas la dame ? Ils reprennent en e5 avec le pion… "
                 "mais leur fou g4 n'est plus protégé. Prends-le !",
         "fen": after(START, LEGAL + " f3e5 d6e5"), "goal": ["d1g4"],
         "success": "Dxg4 : tu as gagné une pièce. Le piège marche dans tous les cas."},
    ],
    "Éviter le pat": [
        {"text": "Encore une fois : une case de travers et c'est pat ! Trouve un mat.",
         "fen": "k7/2K5/8/1Q6/8/8/8/8 w - - 0 1", "goal": "mate",
         "success": "Mat ! Db6 aurait été pat."},
    ],
    "La sous-promotion": [
        {"text": "À retenir : on fait un cavalier quand il donne un échec gagnant, une tour ou un fou "
                 "quand une dame provoquerait un pat. Dans 99 % des cas, la dame reste le bon choix.",
         "fen": "8/2q1P1k1/8/8/8/8/8/7K w - - 0 1", "goal": None},
    ],
    "Le cadeau grec": [
        {"text": "Si les Noirs ne voient pas la menace (ici ils jouent a6), punis-les !",
         "fen": after(GREEK, "d3h7 g8h7 f3g5 h7g8 d1h5 a7a6"), "goal": "mate",
         "success": "Dh7# : le cavalier g5 protège la dame."},
    ],
    "Le mat étouffé": [
        {"text": "La combinaison complète, en 4 coups : échec de cavalier, double échec, sacrifice de "
                 "dame, puis mat étouffé. À toi !",
         "fen": "5r1k/6pp/8/6N1/2Q5/8/6PP/6K1 w - - 0 1",
         "goal": {"line": ["g5f7", "h8g8", "f7h6", "g8h8", "c4g8", "f8g8", "h6f7"], "mate_end": True},
         "hint": "Cf7+, Ch6+ (double échec), Dg8+ !!, puis Cf7#.",
         "success": "Le legs de Philidor en entier : l'un des plus beaux mats des échecs !"},
    ],
}

for _lesson in LESSONS:
    _lesson["steps"] = _lesson["steps"] + _EXTRA.get(_lesson["title"], [])
