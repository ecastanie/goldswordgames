'use strict';
/* Lignes de bus Naolib réelles (data/bus.js) posées sur le réseau routier du jeu :
   suite de carrefours praticables, longueur cumulée, arrêts dans l'ordre. */
G.busNet = (() => {
  let L = null; const cuts = [];
  /* le bus suit toute liaison physique de sa ligne : couloirs de bus, rues interdites aux voitures, contresens réservés */
  const link = (a, b) => G.map.out[a].find(e => e.to === b) || G.map.phys[a].find(e => e.to === b);
  function build() {
    const B = window.NANTES_BUS, M = G.map; L = []; if (!B) return L;
    const d = (a, b) => Math.hypot(M.X[b] - M.X[a], M.Z[b] - M.Z[a]);
    B.lines.forEach((l, li) => {
      /* chaîne continue de liaisons autorisées (sens uniques compris) ; les trous sont comblés par un court itinéraire */
      let ns = [], best = [];
      const cut = () => { if (ns.length > best.length) best = ns; ns = []; };
      for (const p of l.path) {
        if (!ns.length) { ns.push(p); continue; }
        const a = ns[ns.length - 1]; if (a === p) continue;
        if (link(a, p)) { ns.push(p); continue; }
        const r = d(a, p) < 1500 ? M.route(a, ns[ns.length - 2] ?? -1, p, 1) : null; let len = 0;
        if (r) for (let i = 1; i < r.length; i++) len += d(r[i - 1], r[i]);
        if (r && r.length > 1 && len < d(a, p) * 2.5 + 400) ns.push(...r.slice(1)); else { cuts.push(l.ref + ':' + d(a, p).toFixed(0) + (r ? '/' + len.toFixed(0) : '/x') + '@' + M.X[a].toFixed(0) + ',' + M.Z[a].toFixed(0)); cut(); ns.push(p); }
      }
      cut(); ns = best; if (ns.length < 10) return; let tot = 0; for (let i = 1; i < l.path.length; i++) { const e = d(l.path[i - 1], l.path[i]); if (e < 1500) tot += e; }
      const cum = [0]; for (let i = 1; i < ns.length; i++) cum.push(cum[i - 1] + d(ns[i - 1], ns[i]));
      const len = cum[cum.length - 1]; if (len < 900) return;
      /* arrêts : projetés sur le trajet, gardés s'ils le bordent */
      const stops = [];
      for (const [X, Z, ni, f] of l.stops) {
        const x = X / 10, z = Z / 10; let bd = 22, bs = -1, bk = 0;
        for (let i = 1; i < ns.length; i++) { const a = ns[i - 1], b = ns[i]; if (Math.abs(M.X[a] - x) > 260 && Math.abs(M.X[b] - x) > 260) continue; const q = segPt(x, z, M.X[a], M.Z[a], M.X[b], M.Z[b]), e = Math.hypot(q[0] - x, q[1] - z); if (e < bd) { bd = e; bs = cum[i - 1] + q[2] * (cum[i] - cum[i - 1]); bk = i - 1; } }
        if (bs > 25 && bs < len - 10) stops.push({ s: bs, k: bk, x, z, n: B.names[ni], sh: f & 1, side: Math.sign((M.X[ns[bk + 1]] - M.X[ns[bk]]) * (z - M.Z[ns[bk]]) - (M.Z[ns[bk + 1]] - M.Z[ns[bk]]) * (x - M.X[ns[bk]])) });
      }
      stops.sort((a, b) => a.s - b.s); for (let i = stops.length - 1; i > 0; i--) if (stops[i].s - stops[i - 1].s < 60) stops.splice(i, 1);
      if (stops.length < 3) return;
      L.push({ i: L.length, full: tot, src: li, no: l.ref, to: l.to, fr: l.fr, col: l.col, tc: l.tc, ns, cum, len, stops });
    });
    return L;
  }
  const lines = () => L || build();
  /* tous les arrêts, regroupés par lieu : position, nom, lignes desservies, côté de la rue */
  let S = null;
  function stops() {
    if (S) return S; S = [];
    for (const l of lines()) for (const s of l.stops) {
      let q = S.find(o => Math.hypot(o.x - s.x, o.z - s.z) < 12);
      if (!q) S.push(q = { x: s.x, z: s.z, n: s.n, sh: s.sh, lines: [] });
      if (!q.lines.some(o => o.no === l.no)) q.lines.push(l);
      q.sh = q.sh || s.sh;
    }
    for (const q of S) q.lines.sort((a, b) => (a.no[0] === 'C' ? 0 : 1) - (b.no[0] === 'C' ? 0 : 1) || a.no.length - b.no.length || (a.no < b.no ? -1 : 1));
    return S;
  }
  return { lines, stops, link, cuts };
})();
