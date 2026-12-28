/* Pong — version navigateur de pong.py (mêmes niveaux, même IA, mêmes règles). */
"use strict";

const L = 800, H = 600;
const BLANC = [255, 255, 255], GRIS = [100, 100, 100], BLEU_NUIT = [8, 8, 30], VERT = [50, 220, 80], ROUGE = [220, 50, 50], JAUNE = [255, 220, 0];
const ELO_OR = [255, 200, 50], ELO_FOND = [10, 8, 0];
const FPS = 60, RAQUETTE_L = 12, BALLE = 10, SCORE_MAX = 5, SETS_MAX = 3;
const ec = new Ecran(L, H);
const T_XL = police(55, true), T_LG = police(38, true), T_MD = police(27, true), T_SM = police(20, true), T_XS = police(16, true);
const lerp = (a, b, t) => a + (b - a) * t;
const niveaux = LEVELS.map(n => ({ ...n, obstacles: n.obstacles.map(o => new Rect(...o)) }));
const cartesElo = ELO_MAPS.map(m => m.map(o => new Rect(...o)));

const VALIDER = ["Enter", "Espace"];
const centre = (t, p, c, y) => ec.texte(t, p, c, L / 2 - ec.largeur(t, p) / 2, y);
const touchesLues = () => ec.lire().filter(e => e.type === "touche").map(e => e.cle);

// ------------------------------------------------------------ sauvegarde
const CLE = "goldsword-pong";
const sauve = { unlocked: 0, current_level: 0, elo: 0, ...lireSauvegarde(CLE, {}), pseudo: Pseudo.nom };   // pseudo : celui de la page d'accueil
const enregistrer = () => ecrireSauvegarde(CLE, sauve);
const niveauOuvert = () => Pseudo.createur ? 49 : sauve.unlocked;                       // le créateur a tous les niveaux et le mode ELO

// le créateur passe d'un niveau à l'autre sans avoir à gagner : touches B et N, ou les deux boutons en haut
const B_AVANT = new Rect(8, 8, 118, 30), B_APRES = new Rect(L - 126, 8, 118, 30);
const sautCreateur = e => !Pseudo.createur ? null : e.cle === "b" || e.type === "clic" && B_AVANT.contient(e.x, e.y) ? "avant" : e.cle === "n" || e.type === "clic" && B_APRES.contient(e.x, e.y) ? "apres" : null;
function boutonsCreateur() {
  if (!Pseudo.createur) return;
  for (const [r, t] of [[B_AVANT, "◀ Niveau (B)"], [B_APRES, "Niveau (N) ▶"]]) {
    ec.rect([40, 40, 60], r.x, r.y, r.w, r.h, { rayon: 6 }); ec.rect(ELO_OR, r.x, r.y, r.w, r.h, { trait: 1, rayon: 6 });
    ec.texte(t, T_XS, BLANC, r.x + (r.w - ec.largeur(t, T_XS)) / 2, r.y + 7);
  }
}

// 650 ms de compte à rebours ; le créateur peut déjà changer de niveau ou quitter
async function patienter(saut) {
  if (saut) boutonsCreateur();
  for (const fin = performance.now() + 650; performance.now() < fin;) {
    await ec.image();
    for (const e of ec.lire()) { const s = saut && Pseudo.createur && (e.cle === "Escape" ? "menu" : sautCreateur(e)); if (s) return s; }
  }
  return null;
}

// ------------------------------------------------------------ dessin
function halo(r, c, rayon, alpha) { ec.rect(c, r.x - rayon, r.y - rayon, r.w + 2 * rayon, r.h + 2 * rayon, { alpha: alpha / 255 }); }
function decor(cfg) {
  ec.fond(cfg.bg);
  for (let y = 0; y < H; y += 28) ec.rect(cfg.accent, L / 2 - 2, y, 4, 14);
  for (const o of cfg.obstacles) { halo(o, cfg.accent, 8, 45); ec.rect(cfg.accent, o.x, o.y, o.w, o.h, { rayon: 4 }); }
}

// ------------------------------------------------------------ balle, raquette, IA
class Balle {
  constructor(cfg) { this.cfg = cfg; this.reset(); }
  reset() {
    this.x = L / 2; this.y = H / 2; this.trace = [];
    const angle = auHasard([-1, 1]) * alea(Math.PI / 8, Math.PI / 4);
    const s = Math.max(3.5, this.cfg.ball_speed * 0.55);
    this.vx = auHasard([-1, 1]) * s * Math.cos(angle); this.vy = s * Math.sin(angle);
  }
  vitesse() { return Math.hypot(this.vx, this.vy); }
  accelerer() {
    const s = this.vitesse(), n = Math.min(s + this.cfg.ball_accel, 20);
    if (s > 0) { this.vx = this.vx / s * n; this.vy = this.vy / s * n; }
  }
  rect() { return new Rect(Math.trunc(this.x) - 5, Math.trunc(this.y) - 5, BALLE, BALLE); }
  avancer(obstacles) {
    this.trace.push([Math.trunc(this.x), Math.trunc(this.y)]);
    if (this.trace.length > 10) this.trace.shift();
    // petits pas pour ne pas traverser les obstacles fins
    const pas = Math.max(1, Math.trunc(Math.max(Math.abs(this.vx), Math.abs(this.vy)) / 4) + 1);
    for (let k = 0; k < pas; k++) {
      this.x += this.vx / pas; this.y += this.vy / pas;
      if (this.y - 5 <= 0) { this.y = 5; this.vy = Math.abs(this.vy); }
      else if (this.y + 5 >= H) { this.y = H - 5; this.vy = -Math.abs(this.vy); }
      const br = this.rect();
      for (const o of obstacles) {
        if (!br.touche(o)) continue;
        const dx = Math.abs(this.x - o.centerx) / (o.w / 2 + 5), dy = Math.abs(this.y - o.centery) / (o.h / 2 + 5);
        if (dx > dy) { this.vx = -this.vx; this.x = this.x < o.centerx ? o.left - 6 : o.right + 6; }
        else { this.vy = -this.vy; this.y = this.y < o.centery ? o.top - 6 : o.bottom + 6; }
      }
    }
  }
  dessiner() {
    this.trace.forEach(([x, y], i) => ec.rect(BLANC, x - 5, y - 5, BALLE, BALLE, { alpha: 0.35 * i / this.trace.length }));
    ec.rond(BLANC, this.x, this.y, 5);
  }
}
class Raquette {
  constructor(x, cfg) { this.x = x; this.h = cfg.paddle_h; this.vitesse = cfg.paddle_speed; this.recentrer(); }
  recentrer() { this.y = H / 2 - Math.floor(this.h / 2); }
  bouger(dy) { this.y = borne(this.y + dy, 0, H - this.h); }
  rect() { return new Rect(this.x, this.y, RAQUETTE_L, this.h); }
  dessiner(c) { const r = this.rect(); halo(r, c, 5, 65); ec.rect(c, r.x, r.y, r.w, r.h, { rayon: 5 }); }
}
class IA {
  constructor(raquette, cfg) { this.r = raquette; this.cfg = cfg; this.cible = H / 2; this.minuterie = 0; }
  jouer(balle) {
    const c = this.cfg, err = c.ai_error;
    if (--this.minuterie <= 0) {
      this.minuterie = aleaInt(c.ai_react_min, c.ai_react_max);
      this.cible = Math.random() < c.ai_predict ? this.prevoir(balle) : balle.y + alea(-err, err);
    }
    const ecart = this.cible - (this.r.y + this.r.h / 2);
    if (Math.abs(ecart) > 1) this.r.bouger(Math.sign(ecart) * Math.min(Math.abs(ecart), c.paddle_speed));
  }
  prevoir(b) {
    const err = this.cfg.ai_error;
    if (b.vx <= 0) return H / 2 + alea(-err * 0.4, err * 0.4);
    let { x, y, vx, vy } = b;
    for (let k = 0; k < 300; k++) {
      x += vx; y += vy;
      if (y <= 0) { y = 0; vy = Math.abs(vy); } else if (y >= H) { y = H; vy = -Math.abs(vy); }
      for (const o of this.cfg.obstacles) if (o.contient(x, y)) vy = -vy;
      if (x >= this.r.x) break;
    }
    return y + alea(-err, err);
  }
}
function frapper(balle, raquette, gauche) {
  const r = raquette.rect();
  if (!balle.rect().touche(r)) return;
  const angle = (balle.y - (r.y + r.h / 2)) / (r.h / 2) * (Math.PI / 3), v = balle.vitesse();
  if (gauche) { balle.vx = Math.abs(v * Math.cos(angle)); balle.x = r.right + 6; }
  else { balle.vx = -Math.abs(v * Math.cos(angle)); balle.x = r.left - 6; }
  balle.vy = v * Math.sin(angle);
  balle.accelerer();
}

// ------------------------------------------------------------ une manche (commune aux niveaux et au mode ELO)
class Terrain {
  constructor(cfg, scores, saut = false) {
    this.cfg = cfg; this.saut = saut; this.dessinerScores = scores;
    this.balle = new Balle(cfg); this.moi = new Raquette(28, cfg); this.lui = new Raquette(L - 28 - RAQUETTE_L, cfg);
    this.ia = new IA(this.lui, cfg); this.images = 0;
  }
  dessiner() {
    decor(this.cfg); this.moi.dessiner(BLANC); this.lui.dessiner(this.cfg.accent); this.balle.dessiner(); this.dessinerScores(); if (this.saut) boutonsCreateur();
  }
  /* Joue jusqu'au prochain point. Renvoie "moi", "lui", "menu", ou "avant" / "apres" (créateur). */
  async point() {
    let pause = false;
    for (;;) {
      await ec.image();
      for (const e of ec.lire()) { const s = this.saut && sautCreateur(e); if (s) return s; if (e.cle === "Escape") return "menu"; if (e.cle === "p") pause = !pause; }
      if (pause) { this.dessiner(); centre("PAUSE  —  P pour reprendre", T_MD, BLANC, H / 2 - 14); continue; }
      if (ec.tenue("ArrowUp", "w", "z")) this.moi.bouger(-this.moi.vitesse);
      if (ec.tenue("ArrowDown", "s")) this.moi.bouger(this.moi.vitesse);
      this.ia.jouer(this.balle); this.balle.avancer(this.cfg.obstacles);
      if (++this.images % (FPS * 3) === 0) this.balle.accelerer();
      frapper(this.balle, this.moi, true); frapper(this.balle, this.lui, false);
      if (this.balle.x < 0) return "lui";
      if (this.balle.x > L) return "moi";
      this.dessiner();
    }
  }
  async flash() { ec.fond(BLANC); await ec.attendre(80); this.relancer(); }
  relancer() { this.balle.reset(); this.images = 0; }
}
function scores(moi, lui, accent) {
  ec.texte(String(moi), T_LG, BLANC, L / 4 - ec.largeur(String(moi), T_LG) / 2, 14);
  ec.texte(String(lui), T_LG, accent, 3 * L / 4 - ec.largeur(String(lui), T_LG) / 2, 14);
}

// ------------------------------------------------------------ mode niveaux
async function partie(n) {
  const cfg = niveaux[n];
  let moi = n >= 49 ? 4 : n >= 47 ? 3 : n >= 45 ? 2 : 0, lui = 0;
  const t = new Terrain(cfg, () => { scores(moi, lui, cfg.accent); centre(`Niveau ${n + 1} — ${cfg.name}   |   ÉCHAP menu   P pause`, T_XS, GRIS, H - 22); }, true);
  for (let i = 3; i > 0; i--) { ec.fond(cfg.bg); centre(String(i), T_XL, BLANC, H / 2 - 40); const s = await patienter(true); if (s) return s; }
  for (;;) {
    const r = await t.point();
    if (r !== "moi" && r !== "lui") return r;
    if (r === "moi") moi++; else lui++;
    if (moi >= SCORE_MAX) return resultat(true, n, moi, lui, cfg);
    if (lui >= SCORE_MAX) return resultat(false, n, moi, lui, cfg);
    await t.flash();
  }
}
async function resultat(gagne, n, moi, lui, cfg) {
  const dernier = n >= niveaux.length - 1;
  for (;;) {
    await ec.image();
    for (const e of ec.lire()) {
      const c = e.cle, s = sautCreateur(e); if (s) return s;
      if (VALIDER.includes(c)) return gagne && !dernier ? "suivant" : "menu";
      if (c === "r") return "rejouer";
      if (c === "Escape") return "menu";
    }
    ec.fond(cfg.bg);
    centre(gagne ? "VICTOIRE !" : "DÉFAITE", T_XL, gagne ? VERT : ROUGE, H / 2 - 130);
    centre(`${moi}  —  ${lui}`, T_LG, BLANC, H / 2 - 50);
    let y = H / 2 + 30;
    if (gagne) { centre(dernier ? "Vous avez terminé tous les niveaux !" : "ENTRÉE — Niveau suivant", T_SM, dernier ? JAUNE : cfg.accent, y); y += 36; }
    centre("R — Rejouer ce niveau", T_SM, BLANC, y);
    centre("ÉCHAP — Menu principal", T_SM, GRIS, y + 34);
    boutonsCreateur();
  }
}
async function choisirNiveau() {
  const ouverts = niveauOuvert();
  let sel = sauve.current_level;
  for (;;) {
    await ec.image();
    for (const e of ec.lire()) {
      const c = e.cle, clic = e.type === "clic" ? Math.floor((e.y - 84) / 68) : -1;
      if (e.type === "molette") sel = borne(sel + e.sens, 0, 49);
      if (e.type === "clic" && e.y < 84) sel = Math.max(0, sel - 7);              // ▲ et ▼ : sept niveaux d'un coup
      else if (clic >= 7 && e.y < H - 28) sel = Math.min(49, sel + 7);
      else if (clic >= 0 && clic < 7 && Math.abs(e.x - L / 2) < 220) { const i = borne(sel - 3, 0, 43) + clic; if (i <= ouverts) return i; sel = i; }
      if (c === "ArrowUp") sel = (sel + 49) % 50;
      if (c === "ArrowDown") sel = (sel + 1) % 50;
      if (VALIDER.includes(c) && sel <= ouverts) return sel;
      if (c === "Escape") return null;
    }
    ec.fond(niveaux[sel].bg);
    centre("CHOISIR UN NIVEAU", T_MD, BLANC, 22);
    const debut = borne(sel - 3, 0, 43);
    for (let k = 0; k < 7; k++) {
      const i = debut + k, n = niveaux[i], y = 88 + k * 68, num = String(i + 1).padStart(2, "0");
      if (i === sel) ec.rect(i > ouverts ? [55, 55, 55] : n.accent, L / 2 - 210, y - 4, 420, 62, { trait: 2, rayon: 6 });
      if (i > ouverts) centre(`${num}. ???  [verrouillé]`, T_SM, i === sel ? GRIS : [55, 55, 55], y + 20);
      else if (i === sel) { centre(`${num}. ${n.name}`, T_MD, n.accent, y + 2); centre(n.description, T_XS, BLANC, y + 36); }
      else centre(`${num}. ${n.name}`, T_SM, GRIS, y + 20);
    }
    if (debut > 0) centre("▲", T_XS, GRIS, 70);
    if (debut < 43) centre("▼", T_XS, GRIS, 562);
    centre("Clique sur un niveau, ou ↑↓ puis ENTRÉE    ÉCHAP Retour", T_XS, GRIS, H - 20);
  }
}

// ------------------------------------------------------------ mode ELO
const rangIdx = elo => ELO_RANKS.reduce((k, r, i) => elo >= r[0] ? i : k, 0);
const rang = elo => ELO_RANKS[rangIdx(elo)].slice(1);
function cfgElo(elo) {
  const t = borne(elo / 11000, 0, 1), k = rangIdx(elo);
  const cfg = {
    ...niveaux[Math.trunc(lerp(37, 49, t))], bg: ELO_FOND, accent: ELO_OR,
    obstacles: cartesElo[Math.min(Math.floor(k / 2), cartesElo.length - 1)],
    paddle_h: Math.trunc(lerp(70, 24, t)), paddle_speed: Math.round(lerp(10, 16, t) * 100) / 100,
  };
  if (k >= 11) Object.assign(cfg, { ai_error: 0, ai_predict: 1, ai_react_min: 1, ai_react_max: 1 });
  return cfg;
}
// le créateur choisit le rang à essayer : null = sa vraie partie classée, undefined = retour
async function choisirRang() {
  const n = ELO_RANKS.length + 1; let sel = 0;
  for (;;) {
    await ec.image();
    for (const e of ec.lire()) {
      if (e.cle === "ArrowUp") sel = (sel + n - 1) % n;
      if (e.cle === "ArrowDown") sel = (sel + 1) % n;
      const clic = e.type === "clic" ? Math.floor((e.y - 74) / 36) : -1;
      if (clic >= 0 && clic < n) sel = clic;
      if (VALIDER.includes(e.cle) || clic === sel) return sel ? ELO_RANKS[sel - 1][0] : null;
      if (e.cle === "Escape") return undefined;
    }
    ec.fond(ELO_FOND); centre("CRÉATEUR : CHOISIS LE RANG À TESTER", T_MD, ELO_OR, 22);
    for (let i = 0; i < n; i++) {
      const y = 74 + i * 36, [t, c] = i ? [ELO_RANKS[i - 1][1], ELO_RANKS[i - 1][2]] : [`Partie classée (${sauve.elo} ELO)`, BLANC];
      if (i === sel) ec.rect(ELO_OR, L / 2 - 180, y, 360, 34, { trait: 2, rayon: 6 });
      centre(t, T_SM, c, y + 5);
    }
    centre("↑↓ Choisir    ENTRÉE Jouer    ÉCHAP Retour", T_XS, GRIS, H - 22);
  }
}
async function partieElo(test = null) {
  const elo = test ?? sauve.elo, cfg = cfgElo(elo), [nom, coul] = rang(elo);
  let moi = 0, lui = 0, sm = 0, sl = 0;
  const t = new Terrain(cfg, () => {
    scores(moi, lui, ELO_OR); centre(`${sm}  —  ${sl}`, T_SM, GRIS, 18);
    centre(`${nom}  ${elo} ELO   |   ÉCHAP menu   P pause`, T_XS, coul, H - 22);
  }, test !== null);
  const compte = async () => {
    for (let i = 3; i > 0; i--) {
      ec.fond(ELO_FOND); ec.ligne(GRIS, L / 2, 0, L / 2, H);
      centre(String(i), T_XL, ELO_OR, H / 2 - 40); centre(`Sets  ${sm} — ${sl}`, T_SM, GRIS, H / 2 + 30);
      centre(`${nom}  —  ELO ${elo}`, T_SM, coul, H - 28); const s = await patienter(test !== null); if (s) return s;
    }
    return null;
  };
  const s0 = await compte(); if (s0) return s0;
  for (;;) {
    const r = await t.point();
    if (r !== "moi" && r !== "lui") return r;
    if (r === "moi") moi++; else lui++;
    if (moi < SCORE_MAX && lui < SCORE_MAX) { await t.flash(); continue; }
    const gagne = moi >= SCORE_MAX;
    if (gagne) sm++; else sl++;
    if (sm >= SETS_MAX || sl >= SETS_MAX) {
      if (test !== null) return resultatElo(sm > sl, elo, elo, sm, sl, true);
      const s = ELO_SCORES[rangIdx(elo)];
      sauve.elo = Math.max(0, elo + (sm > sl ? s[sl] : s[5 - sm])); enregistrer();
      return resultatElo(sm > sl, elo, sauve.elo, sm, sl);
    }
    ec.fond(ELO_FOND);
    centre(gagne ? "Vous remportez le set !" : "L'IA remporte le set !", T_MD, gagne ? BLANC : ELO_OR, H / 2 - 50);
    centre(`${sm}  —  ${sl}`, T_XL, BLANC, H / 2 + 10); centre("sets", T_SM, GRIS, H / 2 + 70);
    await ec.attendre(1500);
    moi = lui = 0; t.relancer(); t.moi.recentrer(); t.lui.recentrer();
    const s = await compte(); if (s) return s;
  }
}
async function resultatElo(gagne, avant, apres, sm, sl, test = false) {
  const diff = apres - avant, [n0] = rang(avant), [n1, c1] = rang(apres);
  for (;;) {
    await ec.image();
    for (const e of ec.lire()) { const c = e.cle, s = test && sautCreateur(e); if (s) return s; if (VALIDER.includes(c)) return "rejouer"; if (c === "Escape" || c === "r") return "menu"; }
    ec.fond(ELO_FOND); ec.ligne([40, 38, 30], L / 2, 0, L / 2, H);
    centre(gagne ? "VICTOIRE !" : "DÉFAITE", T_XL, gagne ? VERT : ROUGE, H / 2 - 160);
    centre(`${sm}  —  ${sl}`, T_LG, BLANC, H / 2 - 80);
    if (test) centre("Test : ton ELO ne change pas", T_MD, ELO_OR, H / 2 - 20);
    else centre(`ELO : ${avant}  →  ${apres}  (${diff >= 0 ? "+" : ""}${diff})`, T_MD, ELO_OR, H / 2 - 20);
    centre(n0 === n1 ? n1 : `${apres > avant ? "PROMOTION" : "RELÉGATION"}  ${n0} → ${n1}`, T_MD, c1, H / 2 + 30);
    centre("ENTRÉE — Rejouer", T_SM, BLANC, H / 2 + 85); centre("ÉCHAP — Menu principal", T_SM, GRIS, H / 2 + 119);
    if (test) boutonsCreateur();
  }
}
async function tableauElo() {
  const titres = ["Rang", "3-0", "3-1", "3-2", "2-3", "1-3", "0-3"], X = [60, 230, 320, 410, 500, 590, 680];
  for (;;) {
    await ec.image();
    if (touchesLues().some(c => c === "Escape" || VALIDER.includes(c))) return;
    ec.fond(ELO_FOND); centre("GAINS D'ELO PAR SCORE", T_MD, ELO_OR, 14);
    titres.forEach((t, i) => ec.texte(t, T_XS, i === 0 ? GRIS : i < 4 ? VERT : ROUGE, X[i], 50));
    ec.ligne(GRIS, 30, 72, L - 30, 72);
    ELO_RANKS.forEach(([, nom, c], k) => {
      const y = 80 + k * 40; ec.texte(nom, T_XS, c, X[0], y);
      ELO_SCORES[k].forEach((v, j) => ec.texte((v >= 0 ? "+" : "") + v, T_XS, v > 0 ? VERT : v < 0 ? ROUGE : GRIS, X[j + 1], y));
    });
    centre("ÉCHAP — Retour", T_XS, GRIS, H - 22);
  }
}

// ------------------------------------------------------------ classement mondial
// L'API renvoie [{"name":"...","elo":1234}, ...] et accepte un POST {"name":"...","elo":1234}.
// Un score inférieur à 50 est un numéro de niveau ; à partir de 50, c'est un ELO + 50.
const CLASSEMENT_URL = "https://pong-leaderboard.etienne.workers.dev/scores";
async function classement() {
  const modeElo = sauve.unlocked >= 49, score = modeElo ? sauve.elo + 50 : sauve.unlocked;
  let lignes = null, erreur = false, vivant = true;
  const charger = async () => {
    lignes = null; erreur = false;
    try {
      const r = await fetch(CLASSEMENT_URL, { signal: AbortSignal.timeout(5000) });
      if (!r.ok) throw new Error(r.status);
      const l = (await r.json()).map(e => [String(e.name), Number(e.elo)]).filter(e => e[0] !== sauve.pseudo);
      l.push([sauve.pseudo, score]); l.sort((a, b) => b[1] - a[1]);
      if (!vivant) return;
      lignes = l;
      fetch(CLASSEMENT_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name: sauve.pseudo, elo: score }) }).catch(() => {});
    } catch { erreur = true; }
  };
  charger();
  for (let k = 0; ; k++) {
    await ec.image();
    for (const c of touchesLues()) {
      if (c === "Escape") { vivant = false; return; }
      if (c === "r" && (lignes || erreur)) charger();
    }
    ec.fond(ELO_FOND); centre("CLASSEMENT MONDIAL", T_LG, ELO_OR, 12); ec.ligne(GRIS, 30, 60, L - 30, 60);
    if (erreur) { centre("Le classement est indisponible pour le moment.", T_SM, ROUGE, H / 2 - 20); centre("R — Réessayer", T_XS, GRIS, H / 2 + 20); }
    else if (!lignes) centre("Chargement" + ".".repeat(Math.floor(k / 20) % 4), T_MD, GRIS, H / 2);
    else {
      const X = [38, 125, 335, 620];
      ["#", "Joueur", "Rang", "Score"].forEach((t, i) => ec.texte(t, T_XS, GRIS, X[i], 65));
      lignes.slice(0, 10).forEach(([nom, s], i) => {
        const y = 92 + i * 45, moi = nom === sauve.pseudo, c = moi ? ELO_OR : BLANC;
        const [rn, rc] = s >= 50 ? rang(s - 50) : [`Niv. ${s + 1}`, GRIS];
        if (moi) ec.rect([40, 35, 5], 28, y - 5, L - 56, 34, { rayon: 4 });
        ec.texte(["1er", "2e", "3e"][i] || `#${i + 1}`, T_SM, c, X[0], y); ec.texte(nom.slice(0, 16), T_SM, c, X[1], y);
        ec.texte(rn, T_SM, rc, X[2], y); ec.texte(s >= 50 ? String(s - 50) : `Niv. ${s + 1}`, T_SM, c, X[3], y);
      });
    }
    const place = lignes ? `#${lignes.findIndex(e => e[0] === sauve.pseudo) + 1} / ${lignes.length}   ` : "";
    centre(`${place}${modeElo ? `ELO ${sauve.elo}` : `Niveau ${sauve.unlocked + 1}`}   Pseudo : ${sauve.pseudo}`, T_XS, ELO_OR, H - 46);
    centre("R — Actualiser   ÉCHAP — Retour", T_XS, GRIS, H - 24);
  }
}

// ------------------------------------------------------------ menu principal
let choixMenu = 0;
async function menu() {
  const options = ["Jouer", "Choisir le niveau", "Mode ELO", "Gains d'ELO", "Classement"], eloOuvert = niveauOuvert() >= 49;
  const verrou = o => o.includes("ELO") && !eloOuvert;
  for (;;) {
    await ec.image();
    for (const e of ec.lire()) {
      if (e.cle === "ArrowUp") choixMenu = (choixMenu + options.length - 1) % options.length;
      if (e.cle === "ArrowDown") choixMenu = (choixMenu + 1) % options.length;
      const clic = e.type === "clic" ? Math.floor((e.y - 200) / 72) : -1;
      if (options[clic] && Math.abs(e.x - L / 2) < 220) choixMenu = clic;
      if ((VALIDER.includes(e.cle) || clic === choixMenu) && !verrou(options[choixMenu])) return options[choixMenu];
    }
    ec.fond(BLEU_NUIT); ec.ligne([40, 40, 60], L / 2, 0, L / 2, H); centre("PONG", T_XL, BLANC, 70);
    options.forEach((o, i) => {
      const s = i === choixMenu, v = verrou(o), p = s && !v ? T_LG : T_MD, t = o + (v ? "  [verrou]" : ""), y = 210 + i * 72, w = ec.largeur(t, p);
      ec.rect(BLEU_NUIT, L / 2 - w / 2 - 12, y - 6, w + 24, p.px * 1.15 + 12);
      const c = o.includes("ELO") && eloOuvert && s ? ELO_OR : s && !v ? BLANC : GRIS;
      centre(t, p, c, y);
      if (s) ec.rect(c, L / 2 - w / 2 - 12, y - 6, w + 24, p.px * 1.15 + 12, { trait: 2, rayon: 5 });
    });
    if (Pseudo.createur) centre(`${sauve.pseudo} — CRÉATEUR`, T_SM, ELO_OR, 146);
    if (!eloOuvert) centre("Atteignez le niveau 50 pour débloquer le Mode ELO", T_XS, GRIS, H - 46);
    centre("↑↓ Naviguer    ENTRÉE Sélectionner", T_XS, GRIS, H - 24);
  }
}

(async () => {
  for (;;) {
    const action = await menu();
    if (action === "Choisir le niveau") {
      const n = await choisirNiveau();
      if (n === null) continue;
      sauve.current_level = n; enregistrer();
    }
    if (action === "Jouer" || action === "Choisir le niveau") {
      for (let r = "rejouer"; r !== "menu";) {
        r = await partie(sauve.current_level);
        if (r === "avant" || r === "apres") { sauve.current_level = borne(sauve.current_level + (r === "avant" ? -1 : 1), 0, 49); enregistrer(); }
        if (r === "suivant") { sauve.current_level = Math.min(sauve.current_level + 1, 49); sauve.unlocked = Math.max(sauve.unlocked, sauve.current_level); enregistrer(); }
      }
    }
    if (action === "Mode ELO") {
      let test = Pseudo.createur ? await choisirRang() : null;
      if (test !== undefined) for (let r = "rejouer"; r !== "menu";) {
        r = await partieElo(test);
        if (r === "avant" || r === "apres") test = ELO_RANKS[borne(rangIdx(test) + (r === "avant" ? -1 : 1), 0, ELO_RANKS.length - 1)][0];
      }
    }
    if (action === "Gains d'ELO") await tableauElo();
    if (action === "Classement") await classement();
  }
})();
