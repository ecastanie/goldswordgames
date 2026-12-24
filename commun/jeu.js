/* Base commune aux jeux dessinés sur un canvas (Pong, Duel) :
   écran à taille fixe agrandi pour remplir la page, clavier, souris, boutons tactiles, saisie de texte. */
"use strict";

const rgb = (c, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
const alea = (a, b) => a + Math.random() * (b - a);
const aleaInt = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
const auHasard = l => l[Math.floor(Math.random() * l.length)];
const borne = (v, a, b) => Math.max(a, Math.min(b, v));

/* Rectangle à coordonnées entières, comme pygame.Rect */
class Rect {
  constructor(x, y, w, h) { this.x = Math.trunc(x); this.y = Math.trunc(y); this.w = Math.trunc(w); this.h = Math.trunc(h); }
  get left() { return this.x; } set left(v) { this.x = Math.trunc(v); }
  get right() { return this.x + this.w; } set right(v) { this.x = Math.trunc(v) - this.w; }
  get top() { return this.y; } set top(v) { this.y = Math.trunc(v); }
  get bottom() { return this.y + this.h; } set bottom(v) { this.y = Math.trunc(v) - this.h; }
  get centerx() { return this.x + Math.floor(this.w / 2); }
  get centery() { return this.y + Math.floor(this.h / 2); }
  touche(r) { return this.x < r.x + r.w && r.x < this.x + this.w && this.y < r.y + r.h && r.y < this.y + this.h; }
  contient(x, y) { return x >= this.x && x < this.x + this.w && y >= this.y && y < this.y + this.h; }
}

class Ecran {
  constructor(largeur, hauteur) {
    this.W = largeur; this.H = hauteur;
    this.canvas = document.getElementById("ecran");
    this.ctx = this.canvas.getContext("2d");
    this.touches = new Set();       // touches enfoncées
    this.evenements = [];           // {type:"touche",cle} | {type:"clic",x,y} | {type:"molette",sens}
    this.souris = { x: -1, y: -1 };
    this.dernier = 0;
    const taille = () => {
      const k = Math.min(3, (window.devicePixelRatio || 1) * Math.max(1, this.canvas.clientWidth / largeur));
      this.canvas.width = Math.round(largeur * k); this.canvas.height = Math.round(hauteur * k);
      this.ctx.setTransform(this.canvas.width / largeur, 0, 0, this.canvas.height / hauteur, 0, 0);
    };
    const caler = () => {
      const place = this.canvas.parentElement.getBoundingClientRect();
      const e = Math.min(place.width / largeur, place.height / hauteur);
      this.canvas.style.width = Math.floor(largeur * e) + "px";
      this.canvas.style.height = Math.floor(hauteur * e) + "px";
      taille();
    };
    new ResizeObserver(caler).observe(this.canvas.parentElement); caler();

    const saisie = () => !!document.querySelector("dialog[open]");
    const cle = e => e.key === " " ? "Espace" : e.key.length === 1 ? e.key.toLowerCase() : e.key;
    addEventListener("keydown", e => {
      if (saisie() || e.ctrlKey || e.metaKey || e.altKey) return;
      const c = cle(e);
      if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Espace", "Enter"].includes(c)) e.preventDefault();
      if (!e.repeat) this.appuyer(c);
    });
    addEventListener("keyup", e => this.touches.delete(cle(e)));
    addEventListener("blur", () => this.touches.clear());
    const pos = e => { const r = this.canvas.getBoundingClientRect(); return { x: (e.clientX - r.left) * largeur / r.width, y: (e.clientY - r.top) * hauteur / r.height }; };
    this.canvas.addEventListener("pointermove", e => { this.souris = pos(e); });
    this.canvas.addEventListener("pointerdown", e => { if (e.button) return; this.souris = pos(e); this.evenements.push({ type: "clic", ...this.souris }); });
    this.canvas.addEventListener("wheel", e => { e.preventDefault(); this.evenements.push({ type: "molette", sens: Math.sign(e.deltaY) }); }, { passive: false });

    // boutons tactiles : <button data-cle="ArrowUp">
    document.querySelectorAll("[data-cle]").forEach(b => {
      const c = b.dataset.cle, fin = () => this.touches.delete(c);
      b.addEventListener("pointerdown", e => { e.preventDefault(); b.setPointerCapture(e.pointerId); this.appuyer(c); });
      ["pointerup", "pointercancel", "lostpointercapture"].forEach(t => b.addEventListener(t, fin));
      b.addEventListener("contextmenu", e => e.preventDefault());
    });
  }
  appuyer(c) { this.touches.add(c); this.evenements.push({ type: "touche", cle: c }); }
  tenue(...cles) { return cles.some(c => this.touches.has(c)); }
  lire() { const e = this.evenements; this.evenements = []; return e; }

  /* Attend l'image suivante, à 60 images par seconde au plus (même sur un écran 120 Hz) */
  image() {
    return new Promise(ok => {
      const pas = t => {
        if (t - this.dernier < 1000 / 60 - 1.5) return requestAnimationFrame(pas);
        this.dernier = t - this.dernier > 100 ? t : this.dernier + 1000 / 60;
        ok();
      };
      requestAnimationFrame(pas);
    });
  }
  attendre(ms) { return new Promise(ok => setTimeout(ok, ms)); }

  // --- dessin
  fond(c) { this.rect(c, 0, 0, this.W, this.H); }
  rect(c, x, y, w, h, { trait = 0, rayon = 0, alpha = 1 } = {}) {
    const g = this.ctx; g.beginPath();
    const d = trait / 2;
    if (rayon) g.roundRect(x + d, y + d, w - trait, h - trait, Math.min(rayon, w / 2, h / 2)); else g.rect(x + d, y + d, w - trait, h - trait);
    if (trait) { g.lineWidth = trait; g.strokeStyle = rgb(c, alpha); g.stroke(); } else { g.fillStyle = rgb(c, alpha); g.fill(); }
  }
  ligne(c, x1, y1, x2, y2, e = 1) { const g = this.ctx; g.strokeStyle = rgb(c); g.lineWidth = e; g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); }
  rond(c, x, y, r) { const g = this.ctx; g.fillStyle = rgb(c); g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  largeur(t, police) { this.ctx.font = police.css; return this.ctx.measureText(t).width; }
  /* x, y = coin haut-gauche du texte */
  texte(t, police, c, x, y, alpha = 1) {
    const g = this.ctx; g.font = police.css; g.fillStyle = rgb(c, alpha); g.textAlign = "left"; g.textBaseline = "alphabetic";
    g.fillText(t, x, y + police.px * 0.905);
  }
  /* x, y = centre du texte */
  texteCentre(t, police, c, x, y, alpha = 1) { this.texte(t, police, c, x - this.largeur(t, police) / 2, y - police.px * 0.575, alpha); }
}
const police = (px, gras = false) => ({ px, css: `${gras ? "bold " : ""}${px}px Arial, Helvetica, "Liberation Sans", sans-serif` });

/* Petite fenêtre de saisie (fonctionne aussi avec le clavier d'un téléphone).
   Renvoie le texte, ou null si le joueur annule. */
function demanderTexte(titre, valeur = "", max = 16, annulable = true) {
  return new Promise(ok => {
    const d = document.createElement("dialog");
    d.innerHTML = `<form method="dialog"><label></label><input autocomplete="off" spellcheck="false">
      <div><button value="ok" class="ok">Valider</button>${annulable ? '<button type="button" class="non">Annuler</button>' : ""}</div></form>`;
    d.querySelector("label").textContent = titre; d.querySelector("label").htmlFor = "saisie";
    const i = d.querySelector("input"); i.id = "saisie"; i.maxLength = max; i.value = valeur;
    const fin = v => { d.close(); d.remove(); ok(v); };
    d.querySelector("form").addEventListener("submit", e => { e.preventDefault(); const v = i.value.trim(); if (v) fin(v); else i.focus(); });
    d.addEventListener("cancel", e => { e.preventDefault(); if (annulable) fin(null); });
    if (annulable) d.querySelector(".non").addEventListener("click", () => fin(null));
    document.body.appendChild(d); d.showModal(); i.select();
  });
}

/* Sauvegarde dans le navigateur du joueur */
const lireSauvegarde = (cle, defaut) => { try { return JSON.parse(localStorage.getItem(cle)) ?? defaut; } catch { return defaut; } };
const ecrireSauvegarde = (cle, v) => { try { localStorage.setItem(cle, JSON.stringify(v)); } catch { /* navigation privée */ } };
