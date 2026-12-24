/* Paris — version navigateur de l'application Flask.
   Pièces fictives uniquement ; tout est gardé dans le navigateur du joueur (pas de serveur, pas de mot de passe). */
"use strict";

const CLE = "goldsword-paris", DEPART = 500;
let joueur = null;                                   // { pseudo, coins, total, gagnes, paris: [...] }
try { joueur = JSON.parse(localStorage.getItem(CLE)); } catch { /* sauvegarde illisible */ }
const enregistrer = () => { try { localStorage.setItem(CLE, JSON.stringify(joueur)); } catch { /* navigation privée */ } };

const app = document.getElementById("app");
const $ = s => app.querySelector(s), $$ = s => [...app.querySelectorAll(s)];
const echapper = t => String(t).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const arrondi = v => Math.round(v * 10) / 10;
const attendre = ms => new Promise(ok => setTimeout(ok, ms));
const alea = n => Math.floor(Math.random() * n);

// ------------------------------------------------------------ règles des jeux (gain net)
const JEUX = {
  "dés"(choix) { const r = 1 + alea(6); return { resultat: String(r), net: r === +choix ? 4 : -1, roll: r }; },
  "pile ou face"(choix) { const r = alea(2) ? "pile" : "face"; return { resultat: r, net: r === choix ? 0.9 : -1 }; },
  billes(choix) {
    const ordre = Array.from({ length: 10 }, (_, i) => i + 1);
    for (let i = 9; i > 0; i--) { const j = alea(i + 1); [ordre[i], ordre[j]] = [ordre[j], ordre[i]]; }
    const position = ordre.indexOf(+choix) + 1;
    return { resultat: `#${position}`, net: { 1: 3, 2: 2, 3: 1 }[position] ?? -1, ordre, position };
  },
};
function parier(jeu, choix, mise) {
  const r = JEUX[jeu](choix), gagne = r.net > 0, gain = arrondi(mise * r.net);
  joueur.coins = arrondi(joueur.coins + gain); joueur.total++; if (gagne) joueur.gagnes++;
  joueur.paris.unshift({ game: jeu, choice: String(choix), result: r.resultat, won: gagne, gain, coins_after: joueur.coins, date: Date.now() });
  joueur.paris.length = Math.min(joueur.paris.length, 50);
  enregistrer();
  return { ...r, gagne, gain };
}

// ------------------------------------------------------------ morceaux de page
const solde = () => `<div class="coins-badge"><span class="coins-icon">🪙</span><span class="coins-value" id="coins-display">${joueur.coins.toFixed(1)}</span></div>`;
const nav = page => `<nav class="bottom-nav">
  <a href="#lobby" class="nav-item ${page === "lobby" ? "active" : ""}"><span class="nav-icon">🎮</span><span class="nav-label">Jeux</span></a>
  <a href="#historique" class="nav-item ${page === "historique" ? "active" : ""}"><span class="nav-icon">📋</span><span class="nav-label">Historique</span></a>
  <a href="../index.html" class="nav-item"><span class="nav-icon">🚪</span><span class="nav-label">Sortir</span></a></nav>`;
const pageJeu = (titre, avant, choix, bouton, max = "") => `<div class="page">
  <header class="page-header"><a href="#lobby" class="back-btn">← Retour</a>${solde()}</header>
  <div class="game-page"><h1 class="game-title">${titre}</h1>${avant}<div class="result-message" id="result-message" role="status"></div>
  <div class="game-form"><div class="form-group">${choix}</div>
    <div class="form-group"><label for="bet-amount">Ta mise ${max}</label><div class="bet-input-row">
      <input type="number" id="bet-amount" placeholder="0.0" min="0.1" step="0.1" inputmode="decimal">
      <div class="quick-bets">${[1, 5, 10, 25, 50, 100].map(m => `<button class="quick-bet-btn" data-amount="${m}">${m}</button>`).join("")}</div></div></div>
    <button class="btn btn-primary btn-full" id="play-btn" disabled>${bouton}</button></div></div></div>${nav("")}`;

/* Branche le choix, la mise et le bouton « jouer » d'un jeu.
   lancer(choix, mise) fait l'animation et renvoie le texte du résultat. */
function brancher(selecteur, { max = Infinity, bouton, encours, rejouer = bouton, choisi = () => {}, lancer }) {
  let choix = null, occupe = false;
  const mise = $("#bet-amount"), jouer = $("#play-btn"), msg = $("#result-message"), ici = $(".page");
  const montant = () => arrondi(parseFloat(mise.value) || 0);
  const maj = () => {
    jouer.disabled = occupe || !choix || montant() <= 0 || montant() > Math.min(max, joueur.coins);
    $$(".quick-bet-btn").forEach(b => { b.disabled = +b.dataset.amount > joueur.coins; });
  };
  $$(selecteur).forEach(b => b.addEventListener("click", () => {
    if (occupe) return;
    $$(selecteur).forEach(x => x.classList.toggle("selected", x === b)); choix = b.dataset.value; choisi(choix); maj();
  }));
  $$(".quick-bet-btn").forEach(b => b.addEventListener("click", () => { mise.value = b.dataset.amount; maj(); }));
  mise.addEventListener("input", maj);
  jouer.addEventListener("click", async () => {
    occupe = true; maj(); jouer.textContent = encours; msg.textContent = ""; msg.className = "result-message";
    const r = await lancer(choix, montant());
    if (!ici.isConnected) return;                     // le joueur a changé de page pendant l'animation
    $("#coins-display").textContent = joueur.coins.toFixed(1);
    msg.textContent = r.texte; msg.classList.add(r.gagne ? "win" : "lose");
    occupe = false; jouer.textContent = rejouer; maj();
  });
  maj();
}
const perdu = r => Math.abs(r.gain).toFixed(1);

// ------------------------------------------------------------ pages
const pages = {
  inscription() {
    app.innerHTML = `<div class="auth-screen"><div class="auth-card"><div class="auth-logo">🎲</div><h1 class="auth-title">Paris</h1>
      <p class="auth-subtitle">Choisis un pseudo — 500 pièces fictives offertes !</p>
      <form class="auth-form"><div class="form-group"><label for="pseudo">Pseudo</label><input type="text" id="pseudo" placeholder="Ton pseudo" maxlength="20" autocomplete="off" required autofocus></div>
      <button class="btn btn-primary btn-full">Jouer</button></form>
      <p class="auth-link"><a href="../index.html">← Goldsword Games</a></p></div></div>`;
    $("form").addEventListener("submit", e => {
      e.preventDefault(); const pseudo = $("#pseudo").value.trim(); if (!pseudo) return;
      joueur = { pseudo, coins: DEPART, total: 0, gagnes: 0, paris: [] }; enregistrer(); location.hash = "lobby"; afficher();
    });
  },
  lobby() {
    const carte = (h, cl, e, t, d, m, s = "") => `<a href="#${h}" class="game-card ${cl}" ${s}><div class="game-card-emoji">${e}</div><h3 class="game-card-title">${t}</h3><p class="game-card-desc">${d}</p><div class="game-card-multiplier">${m}</div></a>`;
    const stat = (v, t) => `<div class="stat-card"><span class="stat-value">${v}</span><span class="stat-label">${t}</span></div>`;
    app.innerHTML = `<div class="page"><header class="page-header"><div><p class="greeting">Salut, <strong>${echapper(joueur.pseudo)}</strong> 👋</p><h2 class="header-title">Choisis ton jeu</h2></div>${solde()}</header>
      ${joueur.coins < 1 ? '<button class="btn btn-primary btn-full" id="recharge" style="margin-bottom:16px">Plus de pièces ? Repartir avec 500 🪙</button>' : ""}
      <div class="games-grid">${carte("des", "game-dice", "🎲", "Lancer de Dés", "Choisis un chiffre de 1 à 6", "×5 si tu gagnes")}
      ${carte("piece", "game-coin", "🪙", "Pile ou Face", "50% de chance de gagner", "×1.9 si tu gagnes")}
      ${carte("billes", "game-marble", "🔮", "Circuit de Billes", "10 billes — parie sur la gagnante", "🥇×4  🥈×3  🥉×2", 'style="grid-column:span 2"')}</div>
      <div class="lobby-stats"><h3 class="section-title">Tes stats</h3><div class="stats-grid">${stat(joueur.total, "Paris joués")}${stat(joueur.gagnes, "Victoires")}
      ${stat(joueur.total ? Math.round(joueur.gagnes / joueur.total * 100) + "%" : "—", "% Victoire")}</div></div></div>${nav("lobby")}`;
    $("#recharge")?.addEventListener("click", () => { joueur.coins = DEPART; enregistrer(); afficher(); });
  },
  historique() {
    const icone = { "dés": "🎲", billes: "🔮" };
    app.innerHTML = `<div class="page"><header class="page-header"><h2 class="header-title">Historique</h2>${solde()}</header><div>${joueur.paris.map(b => `
      <div class="history-item ${b.won ? "won" : "lost"}"><div class="history-left"><span class="history-game">${icone[b.game] || "🪙"} ${b.game}</span>
      <span class="history-detail">${b.choice} → ${b.result}</span><span class="history-date">${new Date(b.date).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" })}</span></div>
      <div class="history-right"><span class="history-gain ${b.won ? "gain-pos" : "gain-neg"}">${b.won ? "+" : ""}${b.gain}</span><span class="history-balance">🪙 ${b.coins_after}</span></div></div>`).join("")
      || '<p class="empty-text">Aucun pari pour le moment.<br>Va jouer !</p>'}</div></div>${nav("historique")}`;
  },
  piece() {
    app.innerHTML = pageJeu("🪙 Pile ou Face", '<p class="game-subtitle">50% de chance — gagne 1.9× ta mise !</p><div class="coin-display" id="coin-display">?</div>',
      `<label>Ton choix</label><div class="coin-choices"><button class="coin-choice-btn" data-value="pile"><span class="coin-choice-icon">🌕</span><span>Pile</span></button>
       <button class="coin-choice-btn" data-value="face"><span class="coin-choice-icon">🌑</span><span>Face</span></button></div>`, "Lancer la pièce");
    const piece = $("#coin-display");
    brancher(".coin-choice-btn", {
      bouton: "Lancer la pièce", encours: "Lancement...",
      async lancer(choix, mise) {
        const r = parier("pile ou face", choix, mise);
        piece.textContent = "?"; piece.classList.add("flipping"); await attendre(1000); piece.classList.remove("flipping");
        piece.textContent = r.resultat === "pile" ? "🌕" : "🌑";
        return { gagne: r.gagne, texte: r.gagne ? `Tu as gagné +${r.gain.toFixed(1)} coins ! 🎉` : `C'était ${r.resultat} ! Tu perds ${perdu(r)} coins.` };
      },
    });
  },
  des() {
    app.innerHTML = pageJeu("🎲 Lancer de Dés", `<p class="game-subtitle">Choisis un chiffre — gagne 5× ta mise !</p><div class="dice-arena"><div class="dice-shadow"></div>
      <div class="dice" id="dice"><div id="dice-face"><span class="dice-placeholder">?</span></div></div></div>`,
      `<label>Ton chiffre (1-6)</label><div class="dice-choices">${[1, 2, 3, 4, 5, 6].map(i => `<button class="dice-btn" data-value="${i}">${i}</button>`).join("")}</div>`, "Lancer le dé");
    const POINTS = { 1: [4], 2: [2, 6], 3: [2, 4, 6], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8] };
    const de = $("#dice"), face = $("#dice-face");
    const montrer = v => { face.innerHTML = `<div class="pip-grid">${Array.from({ length: 9 }, (_, i) => `<div class="pip-cell">${POINTS[v].includes(i) ? '<div class="pip"></div>' : ""}</div>`).join("")}</div>`; };
    brancher(".dice-btn", {
      bouton: "Lancer le dé", encours: "Lancement...",
      async lancer(choix, mise) {
        const r = parier("dés", choix, mise);
        de.classList.add("rolling");
        for (let k = 1; k <= 20; k++) { montrer(1 + alea(6)); const p = k / 20; await attendre(p < 0.5 ? 40 + p * 60 : 60 + ((p - 0.5) * 2) ** 2 * 160); }
        montrer(r.roll); de.classList.remove("rolling"); de.classList.add("landed"); setTimeout(() => de.classList.remove("landed"), 400);
        return { gagne: r.gagne, texte: r.gagne ? `Tu as gagné +${r.gain.toFixed(1)} coins ! 🎉` : `Raté ! Tu perds ${perdu(r)} coins.` };
      },
    });
  },
  billes() {
    const dix = Array.from({ length: 10 }, (_, i) => i + 1), MEDAILLES = ["🥇", "🥈", "🥉"], BASE = 2600, ECART = 300;
    app.innerHTML = pageJeu("🔮 Circuit de Billes", `<div class="marble-payouts-bar"><span class="mp-item mp-1">🥇 ×4</span><span class="mp-item mp-2">🥈 ×3</span><span class="mp-item mp-3">🥉 ×2</span><span class="mp-item mp-lose">4ème–10ème : perdu</span></div>
      <div class="marble-container"><div class="track-label track-start">DÉPART</div><div class="race-track" id="race-track">${dix.map(i => `<div class="race-lane"><div class="racing-marble marble-c${i}" data-id="${i}">${i}</div></div>`).join("")}
      <div class="countdown-overlay" id="countdown-overlay"></div></div><div class="track-label track-finish">ARRIVÉE 🏁</div></div>`,
      `<label>Ta bille (1-10)</label><div class="marble-picker">${dix.map(i => `<button class="marble-pick-btn marble-c${i}" data-value="${i}">${i}</button>`).join("")}</div>`,
      "Lancer la course !", '<span class="bet-max-hint">max 100 🪙</span>');
    const billes = $$(".racing-marble"), piste = $("#race-track"), compte = $("#countdown-overlay");
    const choisi = c => billes.forEach(b => b.classList.toggle("chosen", b.dataset.id === c));
    brancher(".marble-pick-btn", {
      max: 100, bouton: "Lancer la course !", encours: "Course en cours...", rejouer: "Rejouer !", choisi,
      async lancer(choix, mise) {
        const r = parier("billes", choix, mise), place = b => r.ordre.indexOf(+b.dataset.id);
        billes.forEach(b => { b.style.transition = "none"; b.style.transform = "translateY(0)"; b.classList.remove("winner-marble", "silver-marble", "bronze-marble", "loser-marble"); b.textContent = b.dataset.id; });
        choisi(choix);
        compte.classList.add("visible");
        for (const t of ["3", "2", "1", "Partez !"]) { compte.textContent = t; await attendre(650); }
        compte.classList.remove("visible");
        const y = piste.offsetHeight - billes[0].offsetHeight - 4;
        billes.forEach(b => {
          const p = place(b), duree = BASE + p * ECART;
          b.style.transition = `transform ${duree}ms cubic-bezier(0.22,0.04,0.5,1)`; b.style.transform = `translateY(${y}px)`;
          if (p < 3) setTimeout(() => { b.textContent = MEDAILLES[p]; }, duree + 150);
        });
        await attendre(BASE + 2 * ECART + 600);
        billes.forEach(b => b.classList.add(["winner-marble", "silver-marble", "bronze-marble"][place(b)] || "loser-marble"));
        const p = r.position, rang = p === 1 ? "1ère" : `${p}ème`;
        return { gagne: r.gagne, texte: r.gagne ? `${MEDAILLES[p - 1]} Bille ${choix} arrive ${rang} ! +${r.gain.toFixed(1)} coins (×${5 - p}) 🎉` : `Bille ${choix} arrive ${rang}... Tu perds ${perdu(r)} coins.` };
      },
    });
  },
};
function afficher() {
  const p = location.hash.slice(1);
  (joueur ? pages[Object.hasOwn(pages, p) && p !== "inscription" ? p : "lobby"] : pages.inscription)();
  scrollTo(0, 0);
}
addEventListener("hashchange", afficher);
afficher();
