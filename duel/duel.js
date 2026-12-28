/* Duel au Pistolet — version navigateur des fichiers Python (mêmes règles, mêmes réglages). */
"use strict";

const L = 900, H = 500, HUD = 50, SOL = 387;          // SOL = GROUND_Y = 50 + int(450 * 0.75)
const BLANC = [255, 255, 255], NOIR = [0, 0, 0], ROUGE = [200, 50, 50], BLEU = [50, 80, 200], JAUNE = [255, 220, 50], MARRON = [120, 80, 40],
  ROUGE_F = [150, 30, 30], BLEU_F = [30, 50, 150], ORANGE = [255, 140, 0], ORANGE_F = [180, 90, 0], VERT = [50, 180, 50], GRIS = [150, 150, 150], GRIS_F = [80, 80, 80];
const GRAVITE = 0.8, SAUT = -18, REPOS_SAUT = 0.9, PL = 16, PH = 32, VITESSE = 5, X_JOUEUR = 80, X_ADV = L - 96;
const VISEE = 0.02, BALLE_L = 12, BALLE_H = 4, BALLE_V = 10, REPOS_TIR = 0.5, MANCHES = 5, DECOMPTE = 2, ELO_BR = 8000, NB_BR = 10;
const ec = new Ecran(L, H);
const PETIT = police(16), MOYEN = police(24, true), GRAND = police(48, true), MINI = police(10), VERROU = police(11);
const maintenant = () => performance.now() / 1000;
const MX = L / 2;

// ============================================================ combattants
class Balle {
  constructor(x, y, sens, visee) { this.x = x; this.y = y; this.vx = BALLE_V * sens; this.vy = BALLE_V * visee; this.rect = new Rect(x, y, BALLE_L, BALLE_H); this.active = true; }
  avancer(obstacles) {
    this.x += this.vx; this.y += this.vy;
    const r = this.rect; r.left = this.x; r.top = this.y;
    if (r.right < 0 || r.left > L || r.bottom < 0 || r.top > H || obstacles.some(o => r.touche(o.rect))) this.active = false;
  }
  dessiner() {
    const r = this.rect;
    ec.rect(JAUNE, r.x, r.y, r.w, r.h);
    ec.rect([255, 180, 0], r.x - Math.trunc(this.vx * 0.8), r.y - Math.trunc(this.vy * 0.8) + 1, 8, BALLE_H - 2);
  }
}

class Combattant {
  constructor(x, couleur, foncee, sens) { this.x0 = x; this.couleur = couleur; this.foncee = foncee; this.sens = sens; this.kills = 0; this.reset(); }
  reset() {
    this.rect = new Rect(this.x0, SOL - PH, PL, PH);
    this.vy = 0; this.auSol = true; this.visee = 0; this.pv = 1; this.dernierTir = -9; this.dernierSaut = -9; this.balles = []; this.flash = 0;
  }
  get mort() { return this.pv <= 0; }
  sauter() {
    const t = maintenant();
    if (this.auSol && t - this.dernierSaut >= REPOS_SAUT) { this.vy = SAUT; this.auSol = false; this.dernierSaut = t; }
  }
  gravite(obstacles) {
    const r = this.rect, ancienBas = r.bottom;
    this.vy += GRAVITE; r.top = r.y + Math.trunc(this.vy); this.auSol = false;
    if (r.bottom >= SOL) { r.bottom = SOL; this.vy = 0; this.auSol = true; }
    if (r.top < HUD) { r.top = HUD; this.vy = 0; }
    for (const { rect: o } of obstacles) {
      if (!r.touche(o)) continue;
      if (this.vy >= 0) { if (ancienBas <= o.top + 1) { r.bottom = o.top; this.vy = 0; this.auSol = true; } }
      else { r.top = o.bottom; this.vy = 0; }
    }
  }
  bloquer(obstacles) {
    const r = this.rect;
    if (r.left < 0) r.left = 0;
    if (r.right > L) r.right = L;
    for (const { type, rect: o } of obstacles) {
      if (!r.touche(o)) continue;
      // les plateformes ne bloquent pas quand on saute par en dessous
      if (type === "wall" || (this.vy >= 0 && r.bottom > o.top + 4)) { if (r.centerx < o.centerx) r.right = o.left; else r.left = o.right; }
    }
  }
  peutTirer() { return maintenant() - this.dernierTir >= REPOS_TIR; }
  tirer() {
    if (!this.peutTirer()) return;
    this.dernierTir = maintenant();
    const r = this.rect;
    this.balles.push(new Balle(this.sens === 1 ? r.right : r.left - BALLE_L, r.centery - BALLE_H / 2, this.sens, this.visee));
  }
  majBalles(obstacles) { this.balles.forEach(b => b.avancer(obstacles)); this.balles = this.balles.filter(b => b.active); }
  touche() { this.pv--; this.flash = 10; }
  dessiner() {
    const r = this.rect, c = this.flash > 0 ? BLANC : this.couleur, tete = PL / 2 - 2;
    if (this.flash > 0) this.flash--;
    ec.rect(c, r.x, r.y, r.w, r.h);
    ec.rond(c, r.centerx, r.top - tete, tete);
    const chapeau = r.top - tete * 2 - 4;
    ec.rect(MARRON, r.centerx - PL / 2 - 4, chapeau, PL + 8, 8);
    ec.rect(MARRON, r.centerx - 8, chapeau - 10, 16, 12);
    const ax = this.sens === 1 ? r.right : r.left, ay = r.top + Math.floor(PH / 3), ex = ax + 16 * this.sens, ey = ay + Math.trunc(16 * this.visee);
    ec.ligne(this.foncee, ax, ay, ex, ey, 4);
    ec.rect(NOIR, ex - 3, ey - 3, 8, 6);
    for (let i = 4; i < 304; i += 10) ec.rond([200, 200, 200], ex + i * this.sens, ey + Math.trunc(i * this.visee), 2);
    this.balles.forEach(b => b.dessiner());
  }
}

class Joueur extends Combattant {
  constructor() { super(X_JOUEUR, BLEU, BLEU_F, 1); }
  jouer(obstacles) {
    if (ec.tenue("ArrowLeft")) this.rect.x -= VITESSE;
    if (ec.tenue("ArrowRight")) this.rect.x += VITESSE;
    this.bloquer(obstacles);
    if (ec.tenue("Espace")) this.sauter();
    if (ec.tenue("ArrowUp")) this.visee = Math.max(this.visee - VISEE, -1);
    else if (ec.tenue("ArrowDown")) this.visee = Math.min(this.visee + VISEE, 1);
    this.gravite(obstacles); this.majBalles(obstacles);
  }
}

class Adversaire extends Combattant {
  constructor(x = X_ADV, couleur = ROUGE, foncee = ROUGE_F, nom = "Bot") {
    super(x, couleur, foncee, -1);
    this.nom = nom; this.cible = null; this.finCible = 0; this.dir = 0; this.dernierDir = 0; this.delaiDir = 1;
    this.regler([0.8, 2, 0.7, 0.05, 250, 0]);
  }
  regler([min, max, precision, vVisee, esquive, vitesse]) { Object.assign(this, { min, max, precision, vVisee, esquive, vitesse }); this.prevoirTir(); }
  reset() { super.reset(); this.prochainSaut = 0; this.prevoirTir(); }
  prevoirTir() { this.prochainTir = maintenant() + alea(this.min ?? 0.8, this.max ?? 2); }

  deplacer(obstacles) {
    if (this.vitesse <= 0) return;
    const t = maintenant(), r = this.rect;
    if (t - this.dernierDir >= this.delaiDir) { this.dir = auHasard([-1, 0, 1]); this.delaiDir = alea(0.5, 1.5); this.dernierDir = t; }
    r.x += Math.trunc(this.vitesse * this.dir);
    this.bloquer(obstacles);
    if (!this.auSol || !obstacles.length || t < this.prochainSaut) return;
    for (const { rect: o } of obstacles) {       // saute sur une plateforme depuis son bord
      const h = r.bottom - o.top;
      if (h <= 10 || h >= 180 || (o.left <= r.centerx && r.centerx <= o.right)) continue;
      const dx = o.centerx - r.centerx;
      if (Math.abs(Math.abs(dx) - Math.floor(o.w / 2)) < 80) {
        this.sauter(); this.dir = dx > 0 ? 1 : -1; this.dernierDir = t; this.delaiDir = 1.5; this.prochainSaut = t + alea(2, 5);
        return;
      }
    }
    this.prochainSaut = t + 0.5;
  }
  viserEtTirer(cible) {
    const dy = cible.rect.centery - this.rect.centery, dx = Math.abs(cible.rect.centerx - this.rect.centerx);
    this.visee += ((dx > 0 ? borne(dy / dx, -1, 1) : 0) - this.visee) * this.vVisee;
    if (maintenant() >= this.prochainTir && this.peutTirer()) {
      const e = 1 - this.precision;
      this.visee = borne(this.visee + alea(-e, e), -1, 1);
      this.tirer(); this.prevoirTir();
    }
  }
  memeHauteur(b) { return Math.abs(b.rect.centery - this.rect.centery) < PH; }

  jouer(joueur, obstacles) {
    if (this.auSol && joueur.balles.some(b => b.active && b.rect.right > this.rect.left - this.esquive && this.memeHauteur(b))) this.sauter();
    this.deplacer(obstacles); this.gravite(obstacles); this.viserEtTirer(joueur); this.majBalles(obstacles);
  }
  jouerBR(tous, balles, obstacles) {
    const t = maintenant(), cx = this.rect.centerx;
    if (!this.cible || this.cible.mort || t >= this.finCible) {
      const d = f => Math.abs(f.rect.centerx - cx);
      this.cible = tous.filter(f => f !== this && !f.mort).reduce((a, f) => !a || d(f) < d(a) ? f : a, null);
      this.finCible = t + alea(1, 2);
    }
    if (!this.cible) { this.gravite(obstacles); this.majBalles(obstacles); return; }
    this.sens = this.cible.rect.centerx > cx ? 1 : -1;
    const arrive = b => (b.vx > 0 && b.rect.right < cx) || (b.vx < 0 && b.rect.left > cx);
    if (this.auSol && balles.some(b => b.active && arrive(b) && Math.abs(b.rect.centerx - cx) < this.esquive && this.memeHauteur(b))) this.sauter();
    this.deplacer(obstacles); this.gravite(obstacles); this.viserEtTirer(this.cible); this.majBalles(obstacles);
  }
}

// ============================================================ rangs et sauvegarde
const rangIdx = elo => RANKS.reduce((k, r, i) => elo >= r[0] ? i : k, 0);
const nomRang = elo => RANKS[rangIdx(elo)][1];
const sousRang = elo => Math.min(Math.floor((elo - RANKS[rangIdx(elo)][0]) / 100), 4);
function rang(elo) { const [, nom, c] = RANKS[rangIdx(elo)]; return [nom === "Pro" ? nom : `${nom} ${sousRang(elo) + 1}`, c]; }
function rangSuivant(elo) {
  const k = rangIdx(elo), [seuil, nom, c] = RANKS[k], s = sousRang(elo);
  if (nom === "Pro") return null;
  if (s < 4) return [seuil + (s + 1) * 100, `${nom} ${s + 2}`, c];
  const [s2, n2, c2] = RANKS[k + 1];
  return [s2, n2 === "Pro" ? n2 : `${n2} 1`, c2];
}
const chargerObstacles = nom => (RANK_OBSTACLES[nom] || []).map(([type, x, y, w, h]) => ({ type, rect: new Rect(x, y, w, h) }));

const CLE = "goldsword-duel", sauve = lireSauvegarde(CLE, { current: null, players: {} });
const profil = () => sauve.players[sauve.current];
const enregistrer = () => ecrireSauvegarde(CLE, sauve);
const brOuvert = () => Pseudo.createur || profil().elo >= ELO_BR;     // le créateur a toujours le Battle Royale
function choisirProfil(nom) {
  sauve.current = nom;
  sauve.players[nom] ??= { name: nom, elo: 0, wins: 0, losses: 0, achievements: [], win_streak: 0, br_xp: 0, br_level: 1, br_games: 0, br_wins: 0, br_kills_total: 0, br_best_placement: 10 };
  enregistrer();
}
// le joueur porte le pseudo de la page d'accueil ; s'il en change, sa progression le suit
if (Pseudo.nom && Pseudo.nom !== sauve.current) {
  const p = profil();
  if (p && !sauve.players[Pseudo.nom]) { p.name = Pseudo.nom; sauve.players[Pseudo.nom] = p; delete sauve.players[sauve.current]; }
  choisirProfil(Pseudo.nom);
}
function nouveauxSucces(p, moi, lui, retard) {
  const g = moi > lui, ok = {
    first_win: g && p.wins >= 1, wins_10: p.wins >= 10, wins_50: p.wins >= 50, wins_100: p.wins >= 100,
    perfect_game: g && moi === 5 && lui === 0, close_game: g && moi === 5 && lui === 4, comeback: g && retard >= 3,
    streak_3: p.win_streak >= 3, streak_5: p.win_streak >= 5, streak_10: p.win_streak >= 10,
  };
  for (const id in ACH_RANK) ok[id] = p.elo >= ACH_RANK[id];
  return ACHIEVEMENTS.filter(a => ok[a.id] && !p.achievements.includes(a.id));
}

// ============================================================ dessin commun
const ctr = (t, p, c, y, x = MX) => ec.texteCentre(t, p, c, x, y);
function message(t, c, dy = 0) { ctr(t, GRAND, NOIR, 202 + dy, MX + 2); ctr(t, GRAND, c, 200 + dy); }
const sousTitre = (t, c = BLANC) => ctr(t, MOYEN, c, 260);
function decor([ciel, sol, trait]) { ec.fond(ciel); ec.rect(sol, 0, SOL, L, H - SOL); ec.rect(trait, 0, SOL, L, 3); }
function dessinerObstacles(obstacles, [, sol, trait]) { for (const { rect: r } of obstacles) { ec.rect(trait, r.x, r.y, r.w, r.h); ec.rect(sol, r.x, r.y, r.w, r.h, { trait: 2 }); } }
const bandeau = () => { ec.rect([40, 40, 40], 0, 0, L, HUD); ec.ligne(GRIS, 0, HUD, L, HUD, 2); };
function barreVie(x, y, pv, w = 100, h = 14, trait = 2) { ec.rect(GRIS_F, x, y, w, h); ec.rect(ROUGE, x, y, w * Math.max(0, pv), h); ec.rect(BLANC, x, y, w, h, { trait }); }
function bouton(r, t, { gris = false } = {}) {
  const survol = !gris && r.contient(ec.souris.x, ec.souris.y);
  ec.rect(gris ? [40, 40, 40] : survol ? [90, 90, 90] : [60, 60, 60], r.x, r.y, r.w, r.h, { rayon: 8 });
  ec.rect(gris ? GRIS_F : BLANC, r.x, r.y, r.w, r.h, { trait: 2, rayon: 8 });
  ctr(t, MOYEN, gris ? GRIS_F : BLANC, r.centery, r.centerx);
}
const RETOUR = new Rect(MX - 80, H - 60, 160, 40);

// ============================================================ battle royale
class BattleRoyale {
  constructor(joueur) {
    this.joueur = joueur; this.theme = RANK_THEMES.Pro; this.obstacles = chargerObstacles("Pro");
    this.g = 0; this.d = L; this.phase = 0; this.pouls = 0; this.fil = []; this.place = 1; this.kills = 0; this.fini = false; this.debut = maintenant() + DECOMPTE; this.vivants = NB_BR;
    const places = this.placesDepart(), niveaux = ["easy", "medium", "hard"].flatMap(n => [n, n, n]).sort(() => Math.random() - 0.5);
    const poser = (f, [x, y]) => { f.x0 = x; f.reset(); f.rect.top = y; f.sens = 1; f.kills = 0; return f; };
    this.bots = BR_BOT_NAMES.map((nom, i) => {
      const b = new Adversaire(0, ...BR_COLORS[i + 1], nom);
      poser(b, places[i + 1]); b.regler(BR_DIFFICULTY[niveaux[i]]); return b;
    });
    this.tous = [poser(joueur, places[0]), ...this.bots];
  }
  placesDepart() {
    const pf = this.obstacles.filter(o => o.type === "platform").map(o => o.rect).sort((a, b) => b.w - a.w), places = [];
    pf.forEach((p, i) => {
      const n = Math.floor(NB_BR / pf.length) + (i < NB_BR % pf.length ? 1 : 0), libre = p.w - PL;
      for (let j = 0; j < n; j++) places.push([Math.trunc(p.left + (n === 1 ? libre / 2 : j * libre / (n - 1))), p.top - PH]);
    });
    for (let i = places.length - 1; i > 0; i--) { const j = aleaInt(0, i); [places[i], places[j]] = [places[j], places[i]]; }
    return places;
  }
  nom(f) { return f === this.joueur ? profil().name : f.nom; }
  mort(victime, tueur) {
    if (tueur) { tueur.kills++; if (tueur === this.joueur) this.kills++; }
    this.fil.push([maintenant(), tueur ? this.nom(tueur) : "Zone", this.nom(victime)]);
    if (victime === this.joueur) this.place = this.tous.filter(f => !f.mort).length + 1;
  }
  maj() {
    const t = maintenant() - this.debut, j = this.joueur;
    BR_ZONE_PHASES.forEach(([s], i) => { if (t >= s) this.phase = i; });
    const [, cg, cd] = BR_ZONE_PHASES[this.phase];
    this.g = Math.min(this.g + 2, cg); this.d = Math.max(this.d - 2, cd);
    this.pouls = (this.pouls + 1) % 60;
    const balles = this.tous.filter(f => !f.mort).flatMap(f => f.balles);
    for (const f of this.tous) {
      if (f.mort) { f.majBalles(this.obstacles); continue; }
      if (f === j) { if (ec.tenue("ArrowLeft")) j.sens = -1; else if (ec.tenue("ArrowRight")) j.sens = 1; j.jouer(this.obstacles); }
      else f.jouerBR(this.tous, balles, this.obstacles);
      if (f.rect.right < this.g || f.rect.left > this.d) { f.touche(); if (f.mort) this.mort(f, null); }
    }
    for (const a of this.tous) {
      if (a.mort) continue;
      for (const b of a.balles) {
        const v = b.active && this.tous.find(f => f !== a && !f.mort && b.rect.touche(f.rect));
        if (v) { b.active = false; v.touche(); if (v.mort) this.mort(v, a); }
      }
    }
    for (const f of this.tous) if (!f.mort) { if (f.rect.left < this.g) f.rect.left = this.g; if (f.rect.right > this.d) f.rect.right = this.d; }
    this.vivants = this.tous.filter(f => !f.mort).length;
    if (this.vivants <= 1) this.fini = true;
  }
  dessiner() {
    decor(this.theme);
    const p = Math.abs(30 - this.pouls) / 30, alpha = (100 + 30 * p) / 255;
    if (this.g > 0) { ec.rect([200, 30, 30], 0, HUD, this.g, H - HUD, { alpha }); ec.ligne(ROUGE, this.g, HUD, this.g, H, 3 + 2 * p); }
    if (this.d < L) { ec.rect([200, 30, 30], this.d, HUD, L - this.d, H - HUD, { alpha }); ec.ligne(ROUGE, this.d, HUD, this.d, H, 3 + 2 * p); }
    dessinerObstacles(this.obstacles, this.theme);
    for (const f of this.tous) if (f.mort) f.balles.forEach(b => b.dessiner()); else f.dessiner();
    bandeau();
    ec.texte(`Vivants: ${this.vivants}/${NB_BR}`, MOYEN, BLANC, 10, 12);
    const t = maintenant() - this.debut, s = BR_ZONE_PHASES.find(z => z[0] > t);
    ctr(s ? `Zone ${this.phase + 1}  -  ${Math.trunc(s[0] - t) + 1}s` : "Zone finale", MOYEN, ROUGE, 25);
    const k = `Kills: ${this.kills}`; ec.texte(k, MOYEN, JAUNE, L - ec.largeur(k, MOYEN) - 10, 12);
    this.fil.filter(f => maintenant() - f[0] < 4).slice(-3).forEach(([q, a, v], i) => {
      const txt = `${a}  ►  ${v}`; ec.texte(txt, PETIT, BLANC, L - 10 - ec.largeur(txt, PETIT), H - 80 + i * 20, 1 - (maintenant() - q) / 4);
    });
  }
}

// ============================================================ jeu
// le créateur passe d'un niveau à l'autre sans avoir à gagner : touches B et N, ou les deux boutons en bas
const B_AVANT = new Rect(10, H - 38, 176, 28), B_APRES = new Rect(L - 186, H - 38, 176, 28), EN_TEST = ["decompte", "combat", "fin_manche", "bilan"];
const caseMap = i => new Rect((L - 8 * 102) / 2 + (i % 8) * 102, 240 + Math.floor(i / 8) * 88, 90, 80);     // vignette de la page « Maps »
const jeu = {
  etat: "menu", joueur: new Joueur(), adv: [new Adversaire()], moi: 0, lui: 0, retard: 0, theme: RANK_THEMES.Plastique, obstacles: [], defile: 0, debut: 0,
  boutons: ["Jouer", "Battle Royale", "Commandes", "ELO", "Gains ELO", "Classement", "Maps", "Achievements"].map((t, i) => [t, new Rect(MX - 85, 215 + i * 36, 170, 30)]),

  manche() { this.joueur.reset(); this.adv.forEach(a => a.reset()); this.etat = "decompte"; this.debut = maintenant(); },
  // test : rang essayé par le créateur depuis « Maps » (le profil ne change pas)
  partie(test = null) {
    this.test = test;
    const nom = test ?? nomRang(profil().elo), n = RANK_BOT_COUNT[nom] || 1;
    this.moi = this.lui = this.retard = 0;
    this.adv = n >= 3 ? [new Adversaire(X_ADV + 30), new Adversaire(X_ADV + 15, ORANGE, ORANGE_F), new Adversaire(X_ADV, [180, 50, 200], [120, 30, 140])]
      : n === 2 ? [new Adversaire(), new Adversaire(X_ADV - 50, ORANGE, ORANGE_F)] : [new Adversaire()];
    this.adv.forEach(a => a.regler(RANK_AI[nom]));
    this.theme = RANK_THEMES[nom]; this.obstacles = chargerObstacles(nom);
    this.manche();
  },
  finPartie() {
    if (this.test) { this.bilan = { succes: [] }; this.etat = "bilan"; return; }
    const p = profil(), avant = p.elo, change = ELO_TABLES[nomRang(avant)][`${this.moi}-${this.lui}`] || 0;
    p.elo = Math.max(0, avant + change);
    if (this.moi > this.lui) { p.wins++; p.win_streak++; } else { p.losses++; p.win_streak = 0; }
    const succes = nouveauxSucces(p, this.moi, this.lui, this.retard);
    p.achievements.push(...succes.map(a => a.id)); enregistrer();
    this.bilan = { avant, apres: p.elo, change, succes }; this.etat = "bilan";
  },
  finBR() {
    const p = profil(), { place, kills } = this.br, xp = (BR_XP_PER_PLACEMENT[place] ?? 15) + kills * 10;
    p.br_xp = Math.max(0, p.br_xp + xp); p.br_games++; p.br_kills_total += kills; if (place === 1) p.br_wins++;
    p.br_best_placement = Math.min(p.br_best_placement, place); p.br_level = BR_LEVEL_THRESHOLDS.filter(s => p.br_xp >= s).length; enregistrer();
    this.bilanBR = { place, kills, xp }; this.etat = "bilanBR";
  },
  valider() {
    if (this.etat === "fin_manche") { if (this.moi >= MANCHES || this.lui >= MANCHES) this.finPartie(); else this.manche(); }
    else if (this.etat === "bilan") this.etat = this.test ? "Maps" : "menu";
    else if (this.etat === "br" && this.joueur.mort) this.finBR();
    else if (this.etat === "bilanBR") { this.joueur.x0 = X_JOUEUR; this.joueur.sens = 1; this.joueur.reset(); this.etat = "menu"; }
  },
  menu(t) {
    const br = brOuvert();
    if (t === "Jouer") { if (!br || Pseudo.createur) this.partie(); }
    else if (t === "Battle Royale") { if (br) { this.br = new BattleRoyale(this.joueur); this.etat = "br"; this.debut = maintenant(); } }
    else { this.etat = t; this.defile = 0; }
  },
  saut(e) {
    if (!Pseudo.createur || !this.test || !EN_TEST.includes(this.etat)) return false;
    const d = e.cle === "b" || e.type === "clic" && B_AVANT.contient(e.x, e.y) ? -1 : e.cle === "n" || e.type === "clic" && B_APRES.contient(e.x, e.y) ? 1 : 0;
    if (d) this.partie(RANKS[borne(RANKS.findIndex(r => r[1] === this.test) + d, 0, RANKS.length - 1)][1]);
    return !!d;
  },
  evenements() {
    for (const e of ec.lire()) {
      if (this.saut(e)) continue;
      const page = this.boutons.slice(2).some(b => b[0] === this.etat);
      if (e.type === "clic") {
        if (this.etat === "menu") { const b = this.boutons.find(b => b[1].contient(e.x, e.y)); if (b) this.menu(b[0]); }
        else if (page) {
          const k = this.etat === "Maps" && Pseudo.createur ? RANKS.findIndex((_, i) => caseMap(i).contient(e.x, e.y)) : -1;
          if (RETOUR.contient(e.x, e.y)) this.etat = "menu"; else if (k >= 0) this.partie(RANKS[k][1]);
        }
        else this.valider();
      } else if (page) {
        const s = e.type === "molette" ? e.sens : e.cle === "ArrowUp" ? -1 : e.cle === "ArrowDown" ? 1 : 0;
        this.defile = borne(this.defile + s * 20, 0, ACHIEVEMENTS.length * 20 - 150);
        if (e.cle === "Escape") this.etat = "menu";
      } else if (e.cle === "Escape" && this.test && ["decompte", "combat", "fin_manche"].includes(this.etat)) this.etat = "Maps";
      else if (e.cle === "Enter") this.valider();
      else if (e.cle === "e" && (this.etat === "combat" || (this.etat === "br" && this.enJeu() && !this.joueur.mort))) this.joueur.tirer();
    }
  },
  enJeu() { return maintenant() - this.debut >= DECOMPTE; },
  maj() {
    if (this.etat === "br" && this.enJeu()) { this.br.maj(); if (this.br.fini) this.finBR(); }
    if (this.etat === "decompte" && this.enJeu()) this.etat = "combat";
    if (this.etat !== "combat") return;
    const j = this.joueur, o = this.obstacles;
    j.jouer(o);
    this.adv.forEach(a => a.mort ? a.majBalles(o) : a.jouer(j, o));
    for (const a of this.adv) {
      if (!a.mort) for (const b of j.balles) if (b.active && b.rect.touche(a.rect)) { b.active = false; a.touche(); }
      for (const b of a.balles) if (b.active && b.rect.touche(j.rect)) { b.active = false; j.touche(); }
    }
    if (this.adv.every(a => a.mort)) { this.moi++; this.gagnee = true; this.etat = "fin_manche"; }
    else if (j.mort) { this.lui++; this.retard = Math.max(this.retard, this.lui - this.moi); this.gagnee = false; this.etat = "fin_manche"; }
  },

  // --- écrans
  arene() {
    bandeau();
    ec.texte("JOUEUR", PETIT, BLEU, 10, 5); barreVie(10, 26, this.joueur.pv); ec.texte(`PV ${Math.max(0, this.joueur.pv)}/1`, PETIT, BLANC, 118, 25);
    ctr(`${this.moi}  -  ${this.lui}`, MOYEN, BLANC, 22); ctr("Best of 9", PETIT, GRIS, 41);
    if (this.adv.length === 1) {
      ec.texte("ADVERSAIRE", PETIT, ROUGE, L - 210, 5); barreVie(L - 210, 26, this.adv[0].pv); ec.texte(`PV ${Math.max(0, this.adv[0].pv)}/1`, PETIT, BLANC, L - 102, 25);
    } else this.adv.forEach((a, i) => { const y = 2 + i * 16; ec.texte(`ADV ${i + 1}`, police(13), a.couleur, L - 60, y); barreVie(L - 148, y + 2, a.pv, 80, 11, 1); });
    dessinerObstacles(this.obstacles, this.theme);
    this.joueur.dessiner();
    this.adv.forEach(a => a.mort ? a.balles.forEach(b => b.dessiner()) : a.dessiner());
  },
  compteARebours() { const r = Math.trunc(DECOMPTE - (maintenant() - this.debut)) + 1; message(r > 0 ? String(r) : "TIREZ !", r > 0 ? JAUNE : ROUGE); },
  dessiner() {
    const e = this.etat;
    if (e === "br") {
      this.br.dessiner();
      if (!this.enJeu()) this.compteARebours();
      else if (this.joueur.mort) { message("ÉLIMINÉ", ROUGE); sousTitre("ENTRÉE ou clic pour quitter"); }
      return;
    }
    decor(this.theme);
    if (e === "decompte") { this.arene(); this.compteARebours(); }
    else if (e === "combat") this.arene();
    else if (e === "fin_manche") {
      this.arene(); message(this.gagnee ? "MANCHE GAGNÉE !" : "MANCHE PERDUE !", this.gagnee ? VERT : ROUGE);
      sousTitre(this.moi >= MANCHES || this.lui >= MANCHES ? "ENTRÉE ou clic pour continuer" : "ENTRÉE ou clic pour la manche suivante");
    } else if (this.pages[e]) this.pages[e].call(this);
    if (this.boutons.slice(2).some(b => b[0] === e)) bouton(RETOUR, "Retour");
    if (Pseudo.createur && this.test && EN_TEST.includes(e)) { bouton(B_AVANT, "◀ Niveau (B)"); bouton(B_APRES, "Niveau (N) ▶"); ctr(`Niveau ${RANKS.findIndex(r => r[1] === this.test) + 1} / ${RANKS.length} : ${this.test}`, PETIT, BLANC, H - 24); }
  },
  pages: {
    menu() {
      message("DUEL AU PISTOLET", JAUNE, -60);
      const p = profil(), [n, c] = rang(p.elo), br = brOuvert();
      const t = `${p.name}${Pseudo.createur ? " (CRÉATEUR)" : ""}  |  ${n} (${p.elo} ELO)`, w = ec.largeur(t, PETIT);
      ec.rect([40, 40, 40], MX - w / 2 - 12, 180, w + 24, 24, { rayon: 8 }); ctr(t, PETIT, c, 192);
      for (const [t, r] of this.boutons) {
        const gris = (t === "Jouer" && br && !Pseudo.createur) || (t === "Battle Royale" && !br);
        bouton(r, t === "Maps" && Pseudo.createur ? "Niveaux" : t, { gris });
        if (gris && t !== "Jouer") ec.texte(`[${ELO_BR} ELO]`, VERROU, [60, 60, 60], r.right + 8, r.y + 9);
      }
    },
    Commandes() {
      message("COMMANDES", JAUNE);
      [["GAUCHE / DROITE", "Se déplacer"], ["HAUT / BAS", "Viser"], ["ESPACE", "Sauter"], ["E", "Tirer"]].forEach(([k, d], i) => {
        const a = ec.largeur(k, MOYEN), x = MX - (a + ec.largeur("  " + d, PETIT)) / 2, y = 270 + i * 35;
        ec.texte(k, MOYEN, BLANC, x, y); ec.texte("  " + d, PETIT, [60, 60, 60], x + a, y + 6);
      });
    },
    ELO() {
      message("SYSTÈME ELO", JAUNE);
      const p = profil(), [n, c] = rang(p.elo), s = rangSuivant(p.elo);
      ec.rect([40, 40, 40], MX - 260, 236, 520, 92, { rayon: 8 });
      ctr(`${p.name}  |  ${n} (${p.elo} ELO)`, MOYEN, c, 255); ctr(`Victoires : ${p.wins}  |  Défaites : ${p.losses}`, PETIT, GRIS, 285);
      if (s) ctr(`Prochain rang : ${s[1]} (${s[0]} ELO)`, PETIT, s[2], 310);
    },
    "Gains ELO"() {
      message("GAINS ELO", JAUNE);
      const noms = Object.keys(ELO_TABLES), cw = 52, rh = 13, x0 = MX - (35 + cw * noms.length) / 2, y0 = 245, w = 35 + cw * noms.length;
      ec.rect([40, 40, 40], x0 - 4, y0 - 4, w + 8, rh * 11 + 24, { rayon: 6 });
      noms.forEach((n, j) => ctr(n, MINI, RANKS.find(r => r[1] === n)[2], y0 + 6, x0 + 35 + j * cw + cw / 2));
      ec.ligne(GRIS, x0, y0 + rh, x0 + w, y0 + rh); ec.ligne(GRIS, x0 + 35, y0, x0 + 35, y0 + rh * 11);
      ["5-0", "5-1", "5-2", "5-3", "5-4", "4-5", "3-5", "2-5", "1-5", "0-5"].forEach((s, i) => {
        const y = y0 + (i + 1) * rh + 6; ctr(s, MINI, BLANC, y, x0 + 17);
        noms.forEach((n, j) => { const v = ELO_TABLES[n][s] || 0; ctr((v >= 0 ? "+" : "") + v, MINI, v > 0 ? VERT : v < 0 ? [230, 80, 80] : GRIS, y, x0 + 35 + j * cw + cw / 2); });
      });
      const p = profil(), [n, c] = rang(p.elo); ctr(`Votre rang : ${n} (${p.elo} ELO)`, MINI, c, y0 + rh * 11 + 9);
    },
    Classement() {
      message("CLASSEMENT", JAUNE);
      ec.rect([40, 40, 40], 90, 236, L - 180, 196, { rayon: 8 });
      const X = [150, 310, 500, 680]; ["#", "Joueur", "ELO", "Rang"].forEach((t, i) => ctr(t, PETIT, GRIS, 250, X[i]));
      ec.ligne(GRIS, 100, 262, L - 100, 262);
      Object.values(sauve.players).sort((a, b) => b.elo - a.elo).slice(0, 7).forEach((p, i) => {
        const y = 276 + i * 22, [n, c] = rang(p.elo);
        ctr(String(i + 1), PETIT, BLANC, y, X[0]); ctr(p.name, PETIT, p.name === sauve.current ? JAUNE : BLANC, y, X[1]); ctr(String(p.elo), PETIT, BLANC, y, X[2]); ctr(n, PETIT, c, y, X[3]);
      });
    },
    Maps() {
      message(Pseudo.createur ? "CHOISIR LE NIVEAU" : "APERÇU DES MAPS", JAUNE);
      const mw = 90, mh = 60, sx = mw / L, sy = mh / (H - HUD), sol0 = Math.trunc((SOL - HUD) * sy), x0 = (L - 8 * 102) / 2;
      ec.rect([40, 40, 40], x0 - 6, 234, 8 * 102, 180, { rayon: 6 });
      RANKS.forEach(([, nom, c], i) => {
        const x = x0 + (i % 8) * 102, y = 240 + Math.floor(i / 8) * 88, [ciel, sol, trait] = RANK_THEMES[nom];
        ec.rect(ciel, x, y, mw, mh); ec.rect(sol, x, y + sol0, mw, mh - sol0); ec.rect(trait, x, y + sol0, mw, 1);
        for (const [, ox, oy, ow, oh] of RANK_OBSTACLES[nom]) ec.rect(trait, x + Math.trunc(ox * sx), y + Math.trunc((oy - HUD) * sy), Math.max(2, Math.trunc(ow * sx)), Math.max(2, Math.trunc(oh * sy)));
        ec.rect([200, 200, 200], x, y, mw, mh, { trait: Pseudo.createur && caseMap(i).contient(ec.souris.x, ec.souris.y) ? 3 : 1 }); ctr(nom, PETIT, c, y + mh + 10, x + mw / 2);
      });
      if (Pseudo.createur) ctr("Clique sur un niveau pour le tester (ÉCHAP pour quitter le test)", MOYEN, [50, 50, 50], 150);
    },
    Achievements() {
      message("ACHIEVEMENTS", JAUNE);
      const ok = profil().achievements, g = ec.ctx;
      ec.rect([40, 40, 40], 150, 234, L - 300, 200, { rayon: 8 });
      ctr(`${ok.length} / ${ACHIEVEMENTS.length} débloqués`, PETIT, GRIS, 247);
      g.save(); g.beginPath(); g.rect(0, 270, L, 155); g.clip();
      ACHIEVEMENTS.forEach((a, i) => {
        const o = ok.includes(a.id), t = `${o ? "✓" : "✗"}  ${a.name}`, d = `  -  ${a.desc}`, w = ec.largeur(t, PETIT), x = MX - (w + ec.largeur(d, PETIT)) / 2, y = 270 - this.defile + i * 20;
        ec.texte(t, PETIT, o ? [80, 210, 80] : [140, 140, 140], x, y); ec.texte(d, PETIT, o ? BLANC : [120, 120, 120], x + w, y);
      });
      g.restore();
      if (this.defile > 0) ctr("▲", PETIT, GRIS, 262);
      if (this.defile < ACHIEVEMENTS.length * 20 - 155) ctr("▼", PETIT, GRIS, 430);
    },
    bilan() {
      const b = this.bilan, g = this.moi > this.lui;
      ec.rect([40, 40, 40], MX - 260, 160, 520, 235 + b.succes.length * 22, { rayon: 12 });
      message(g ? "VICTOIRE !" : "DÉFAITE !", g ? JAUNE : ROUGE);
      ctr(`Score : ${this.moi} - ${this.lui}`, MOYEN, BLANC, 255);
      if (this.test) { ctr(`Test du rang ${this.test} : ton ELO ne change pas`, MOYEN, JAUNE, 300); ctr("ENTRÉE ou clic pour revenir aux maps", PETIT, GRIS, 350); return; }
      ctr(`ELO : ${b.avant}  →  ${b.apres}  (${b.change >= 0 ? "+" : ""}${b.change})`, MOYEN, b.change >= 0 ? VERT : ROUGE, 290);
      const [n, c] = rang(b.apres); ctr(`Rang : ${n}`, MOYEN, c, 325);
      b.succes.forEach((a, i) => ctr(`Achievement : ${a.name} !`, PETIT, JAUNE, 355 + i * 22));
      ctr("ENTRÉE ou clic pour continuer", PETIT, GRIS, 370 + b.succes.length * 22);
    },
    bilanBR() {
      const b = this.bilanBR, p = profil();
      ec.fond([20, 20, 30]); message(b.place === 1 ? "VICTOIRE ROYALE !" : `#${b.place} / 10`, b.place === 1 ? JAUNE : ROUGE);
      ctr(`Kills : ${b.kills}`, MOYEN, BLANC, 270); ctr(`XP gagné : ${b.xp >= 0 ? "+" : ""}${b.xp}`, MOYEN, b.xp >= 0 ? VERT : ROUGE, 305);
      ctr(`Niveau BR : ${p.br_level}`, MOYEN, JAUNE, 340); ctr(`XP total : ${p.br_xp}`, PETIT, GRIS, 375); ctr("ENTRÉE ou clic pour continuer", PETIT, GRIS, 410);
    },
  },
};

(async () => {
  if (!Pseudo.nom) { decor(jeu.theme); return message("DUEL AU PISTOLET", JAUNE); }   // pas encore de pseudo : retour à l'accueil
  for (;;) { await ec.image(); jeu.evenements(); jeu.maj(); jeu.dessiner(); }
})();
