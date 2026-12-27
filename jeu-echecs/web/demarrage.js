/* Lance le jeu d'échecs Python dans la page, grâce à Pyodide (Python en WebAssembly). */
"use strict";
const CLE = "goldsword-echecs", canvas = document.getElementById("canvas"), scene = canvas.parentElement;

// ------------------------------------------------------------ fonctions appelées depuis plateforme.py et analyse.py
globalThis.sauvegarder = texte => { try { localStorage.setItem(CLE, texte); } catch { /* navigation privée */ } };

let worker, suivant = 0;
const attentes = new Map();
globalThis.calculer = envoi => new Promise((ok, non) => { attentes.set(++suivant, [ok, non]); worker.postMessage({ id: suivant, envoi }); });
function ouvrirWorker() {
  worker = new Worker("web/worker.js");
  worker.onmessage = ({ data }) => { const [ok, non] = attentes.get(data.id); attentes.delete(data.id); data.erreur ? non(new Error(data.erreur)) : ok(data.resultat); };
}

let stockfish = null, file = Promise.resolve();
function analyser(fen) {
  return new Promise((ok, non) => {
    if (!stockfish) {
      stockfish = new Worker("web/stockfish.js#" + encodeURIComponent(new URL("web/stockfish.wasm", location.href)));
      ["uci", "setoption name Hash value 32", "setoption name MultiPV value 2"].forEach(c => stockfish.postMessage(c));
    }
    const lignes = [], fin = setTimeout(() => { stockfish.terminate(); stockfish = null; non(new Error("Stockfish ne répond pas")); }, 30000);
    stockfish.onerror = e => { clearTimeout(fin); stockfish = null; non(new Error("Stockfish : " + e.message)); };
    stockfish.onmessage = ({ data }) => String(data).split("\n").forEach(l => {
      if (l.startsWith("bestmove")) { clearTimeout(fin); ok(lignes.join("\n")); } else lignes.push(l);
    });
    stockfish.postMessage("position fen " + fen);
    stockfish.postMessage("go depth 14 movetime 350");
  });
}
globalThis.analyserStockfish = fen => (file = file.catch(() => {}).then(() => analyser(fen)));

globalThis.imageSuivante = () => new Promise(requestAnimationFrame);

// ------------------------------------------------------------ taille de l'écran
function caler() {
  const r = scene.getBoundingClientRect(), e = Math.min(r.width / 1120, r.height / 760);
  canvas.style.width = Math.floor(1120 * e) + "px"; canvas.style.height = Math.floor(760 * e) + "px";
}
new ResizeObserver(caler).observe(scene);

// ------------------------------------------------------------ démarrage
const etape = (n, t) => { document.getElementById("barre").value = n; document.getElementById("etape").textContent = t; };
const script = src => new Promise((ok, non) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = () => non(new Error(src)); document.head.append(s); });
globalThis.changerPseudo = () => Pseudo.changer();
(async () => {
  if (!Pseudo.nom) return;                             // la page se recharge dès que le pseudo est choisi
  try {
    etape(1, "Chargement de Python… (plus long la première fois)");
    await script(PYODIDE + "pyodide.js");
    const py = await loadPyodide({ indexURL: PYODIDE });
    etape(2, "Chargement de l'affichage…");
    await py.loadPackage("pygame-ce", { messageCallback() {} });
    etape(3, "Chargement du jeu…");
    await installer(py, JEU, "");
    const s = (() => { try { return localStorage.getItem(CLE); } catch { return null; } })();
    globalThis.python = py;                            // pratique pour déboguer depuis la console
    let p = {}; try { p = JSON.parse(s) ?? {}; } catch { /* sauvegarde illisible */ }
    py.FS.writeFile("/jeu/progression.json", JSON.stringify({ ...p, pseudo: Pseudo.nom }));   // pseudo de la page d'accueil
    py.canvas.setCanvas2D(canvas);
    ouvrirWorker();
    etape(4, "Installation de l'échiquier…");
    await globalThis.imageSuivante(); await globalThis.imageSuivante();
    const app = py.runPython("import main; app = main.App(); app");
    caler();
    document.getElementById("attente").remove();
    canvas.focus();
    // clavier des téléphones : on saisit dans une petite fenêtre, puis on tape le texte dans le jeu
    document.getElementById("clavier").onclick = async () => { const t = await demanderTexte("Ton texte", "", 60); if (t) py.globals.get("taper")(t); };
    await py.runPythonAsync(`
import js, pygame, time

def taper(texte):
    for c in texte:
        pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text=c))

avant = time.time()
while app.running:
    await js.imageSuivante()
    t = time.time()
    if t - avant >= 0.015:
        app.frame(t - avant)
        avant = t
`);
    location.href = "../index.html";                 // bouton « Quitter » du jeu
  } catch (e) {
    console.error(e);
    const a = document.getElementById("attente");
    if (a) document.getElementById("etape").textContent = location.protocol === "file:"
      ? "Ce jeu doit être ouvert depuis un site web, pas en double-cliquant sur le fichier." : "Le jeu n'a pas pu se charger. Vérifie ta connexion, puis recharge la page.";
  }
})();
