"""Différences entre la version Mac/PC (Pygame) et la version navigateur (Pyodide).

Dans un navigateur, il n'y a ni fils d'exécution ni programmes externes : les calculs longs partent
dans un « web worker », et Stockfish est sa version WebAssembly. Le reste du jeu est identique.
"""

import os
import sys
import threading

WEB = sys.platform == "emscripten"
HERE = os.path.dirname(os.path.abspath(__file__))

if WEB:
    import asyncio
    import pickle
    import js                                   # noqa: F401  (fourni par Pyodide)

_taches = set()                                 # garde les tâches en vie jusqu'à leur fin


def lancer(coroutine):
    t = asyncio.ensure_future(coroutine)
    _taches.add(t)
    t.add_done_callback(_taches.discard)


def en_arriere_plan(fonction, arguments, rappel):
    """Exécute fonction(*arguments) sans figer l'écran, puis appelle rappel(résultat).
    `fonction` doit être définie au niveau d'un module (elle est envoyée par son nom au worker)."""
    if not WEB:
        threading.Thread(target=lambda: rappel(fonction(*arguments)), daemon=True).start()
        return

    async def tache():
        envoi = pickle.dumps((fonction, arguments)).hex()
        rappel(pickle.loads(bytes.fromhex(await js.calculer(envoi))))
    lancer(tache())


def executer(envoi):
    """Côté worker : exécute un calcul reçu de en_arriere_plan."""
    fonction, arguments = pickle.loads(bytes.fromhex(envoi))
    return pickle.dumps(fonction(*arguments)).hex()


def apres_sauvegarde(chemin):
    """Dans le navigateur, la sauvegarde est recopiée dans le stockage local du joueur."""
    if WEB:
        with open(chemin, encoding="utf-8") as f:
            js.sauvegarder(f.read())


def changer_pseudo():
    """Dans le navigateur, le pseudo est commun à tous les jeux : il se change sur la page d'accueil."""
    js.changerPseudo()


def police(gras=False):
    """Police fournie avec la version web (None sur Mac/PC : on prend celles du système)."""
    return os.path.join(HERE, "web", "police-gras.otf" if gras else "police.otf") if WEB else None


def police_pieces():
    return os.path.join(HERE, "web", "pieces.ttf") if WEB else None
