/* Version de Pyodide et fichiers du jeu chargés dans le navigateur (page et worker). */
"use strict";
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
const CALCUL = ["plateforme.py", "engine.py", "ai.py", "bots.py", "calibration.json"];
const JEU = [...CALCUL, "main.py", "analyse.py", "animations.py", "bilan.py", "lessons.py", "offres.py", "puzzles.py", "skins.py", "tournoi.py",
  "problemes_generes.json", "web/police.otf", "web/police-gras.otf", "web/pieces.ttf"];

/* Copie les fichiers dans le disque virtuel de Python, dossier /jeu */
async function installer(py, fichiers, base) {
  py.FS.mkdirTree("/jeu/web");
  await Promise.all(fichiers.map(async f => {
    const r = await fetch(base + f);
    if (!r.ok) throw new Error(`${f} : ${r.status}`);
    py.FS.writeFile("/jeu/" + f, new Uint8Array(await r.arrayBuffer()));
  }));
  py.runPython("import sys; sys.path.insert(0, '/jeu')");
}
