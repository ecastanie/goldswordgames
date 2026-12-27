/* Pseudo unique du joueur, commun à tous les jeux : choisi sur la page d'accueil, gardé dans ce navigateur.
   Dans un jeu, <script src="../commun/pseudo.js" data-jeu> demande le pseudo au joueur qui n'en a pas encore.
   « Goldsword » est réservé au créateur : il faut son code, dont seule l'empreinte figure ici (le même que CODE dans simulateur-de-conduite/js/ui.js). */
"use strict";
window.Pseudo = (() => {
  const CLE = "goldsword-pseudo", CODE = 2123771851, CREATEUR = "Goldsword";
  const lire = c => { try { return JSON.parse(localStorage.getItem(c)); } catch { return null; } };
  // les écritures voisines (majuscules, accents, G0ldsw0rd…) comptent comme « goldsword »
  const reserve = s => s.normalize("NFD").replace(/[^a-z0-9]/gi, "").toLowerCase().replace(/[0134578]/g, c => ({ 0: "o", 1: "l", 3: "e", 4: "a", 5: "s", 7: "t", 8: "b" })[c]) === "goldsword";
  const empreinte = t => { let h = 5381; for (const c of t.trim().toUpperCase()) h = (h * 33 ^ c.charCodeAt(0)) >>> 0; return h; };
  const erreur = s => s.length < 3 ? "Il faut au moins 3 caractères." : /^[\p{L}\p{N}_.-]+$/u.test(s) && /[\p{L}\p{N}]/u.test(s) ? "" : "Utilise seulement des lettres, des chiffres, _ - et .";

  let nom = "", createur = false;
  const s = lire(CLE);
  if (s && typeof s.nom === "string" && s.nom.length <= 16 && !erreur(s.nom)) { createur = reserve(s.nom) && s.code === CODE; if (createur || !reserve(s.nom)) nom = s.nom; }

  // pseudo déjà utilisé dans un des jeux avant l'arrivée du pseudo commun : proposé d'office
  const ancien = () => [lire("coup-franc-legende-v1-boutique")?.name, lire("goldsword-echecs")?.pseudo, lire("goldsword-duel")?.current, lire("goldsword-paris")?.pseudo, lire("goldsword-pong")?.pseudo]
    .find(n => typeof n === "string" && n !== "Joueur" && n.length <= 16 && !erreur(n)) ?? "";

  function demander(annulable = true) {
    return new Promise(ok => {
      if (document.getElementById("choix-pseudo")) return;
      const d = document.createElement("dialog"), q = x => d.querySelector(x); d.id = "choix-pseudo"; d.setAttribute("aria-labelledby", "cp-titre");
      d.innerHTML = `<style>
#choix-pseudo{margin:auto;width:min(400px,calc(100vw - 32px));box-sizing:border-box;padding:24px;border:1px solid rgba(255,255,255,.2);border-radius:16px;background:#1a222d;color:#eef2f5;font:16px/1.45 "Avenir Next","Segoe UI",system-ui,sans-serif;text-align:left}
#choix-pseudo::backdrop{background:rgba(5,9,14,.8)}
#choix-pseudo form,#choix-pseudo label{display:flex;flex-direction:column;gap:8px}#choix-pseudo form{gap:14px}#choix-pseudo [hidden]{display:none}
#choix-pseudo h2{margin:0;font:700 24px/1.2 inherit;font-size:24px;color:#eef2f5}#choix-pseudo p{margin:0;color:#9fb0c0}#choix-pseudo #cp-err{color:#ff9a8f}#choix-pseudo #cp-err:empty{display:none}
#choix-pseudo input{font:inherit;font-size:18px;width:100%;box-sizing:border-box;padding:10px 12px;border-radius:9px;border:1px solid rgba(255,255,255,.35);background:#0b0e13;color:#eef2f5}
#choix-pseudo .cp-b{display:flex;gap:10px}#choix-pseudo button{font:inherit;font-weight:700;padding:11px 20px;border:0;border-radius:10px;cursor:pointer;background:#2b3644;color:#eef2f5}#choix-pseudo button.ok{background:#ffc02e;color:#1a1300}
#choix-pseudo :focus-visible{outline:3px solid #fff;outline-offset:2px}</style>
<form novalidate><h2 id="cp-titre">Ton pseudo</h2><p>Le même dans tous les jeux. Évite ton vrai nom.</p>
<label>Pseudo<input id="cp-nom" maxlength="16" autocomplete="off" autocapitalize="off" spellcheck="false" aria-describedby="cp-err"></label>
<label id="cp-secret" hidden>Ce pseudo est celui du créateur. Entre ton code :<input id="cp-code" type="password" autocomplete="off" aria-describedby="cp-err"></label>
<p id="cp-err" role="alert"></p><div class="cp-b"><button class="ok">Valider</button>${annulable ? '<button type="button">Annuler</button>' : ""}</div></form>`;
      const n = q("#cp-nom"), z = q("#cp-secret"), c = q("#cp-code"), dire = (t, ou) => { q("#cp-err").textContent = t; ou.focus(); };
      const fin = v => { d.close(); d.remove(); ok(v); };
      n.value = nom || ancien();
      n.addEventListener("input", () => { z.hidden = true; c.value = ""; q("#cp-err").textContent = ""; });
      for (const t of ["keydown", "keyup", "keypress"]) d.addEventListener(t, e => e.stopPropagation());   // les jeux ne doivent pas voir ces touches
      d.addEventListener("cancel", e => { e.preventDefault(); if (annulable) fin(false); });
      q("button[type=button]")?.addEventListener("click", () => fin(false));
      q("form").addEventListener("submit", e => {
        e.preventDefault();
        let v = n.value.trim(); const err = erreur(v), r = reserve(v);
        if (err) return dire(err, n);
        if (r) {
          if (z.hidden) { z.hidden = false; return dire("", c); }
          if (empreinte(c.value) !== CODE) { const vide = !c.value; c.value = ""; return dire(vide ? "Entre le code du créateur, ou choisis un autre pseudo." : "Ce n'est pas le bon code.", c); }
          v = CREATEUR;
        }
        try { localStorage.setItem(CLE, JSON.stringify(r ? { nom: v, code: CODE } : { nom: v })); } catch { return dire("Ton navigateur bloque l'enregistrement (navigation privée ?).", n); }
        nom = v; createur = r; fin(true);
      });
      document.body.appendChild(d); d.showModal(); n.select();
    });
  }

  const jeu = document.currentScript.hasAttribute("data-jeu");
  if (jeu && !nom) addEventListener("DOMContentLoaded", () => demander(false).then(() => location.reload()));
  return { get nom() { return nom; }, get createur() { return createur; }, demander, changer() { location.href = "../index.html#pseudo"; } };
})();
