'use strict';
/* Réseau routier : graphe, requêtes spatiales, feux, itinéraires */
G.map = (() => {
  const D = window.NANTES, dm = v => v / 10, n = D.nodes.length / 2;
  const X = new Float64Array(n), Z = new Float64Array(n); for (let i = 0; i < n; i++) { X[i] = D.nodes[i * 2] / 10; Z[i] = D.nodes[i * 2 + 1] / 10; }
  const ways = D.ways.map(a => ({ c: a[0], ow: !!(a[1] & 1), rb: !!(a[1] & 2), no: !!(a[1] & 4), br: !!(a[1] & 8), pv: !!(a[1] & 16), cy: a[1] >> 5 & 3, w: a[2] / 10, ln: a[3], ms: a[4], nm: D.names[a[5]], ns: a.slice(6) }));
  const out = Array.from({ length: n }, () => []), phys = Array.from({ length: n }, () => []), hwMax = new Float32Array(n), rbN = new Uint8Array(n);
  const sg = [], sInfo = [];
  ways.forEach((w, wi) => { for (let k = 0; k < w.ns.length; k++) {
    const b = w.ns[k]; hwMax[b] = Math.max(hwMax[b], w.w / 2); if (w.rb) rbN[b] = 1; if (!k) continue;
    const a = w.ns[k - 1]; if (a === b) continue; const len = Math.hypot(X[b] - X[a], Z[b] - Z[a]);
    sg.push(X[a], Z[a], X[b], Z[b]); sInfo.push({ w, a, b, len });
    phys[a].push({ to: b, w, len }); phys[b].push({ to: a, w, len });
    if (!w.no) { out[a].push({ to: b, w, len, f: 1 }); if (!w.ow) out[b].push({ to: a, w, len, f: 0 }); }
  } });
  const box = D.box.map(dm), grid = new SegGrid(new Float64Array(sg), sInfo.length, box, 20);
  /* route la plus proche : d = distance au bord (<0 : sur la chaussée) */
  function roadAt(x, z, r = 25, hx, hz) {
    let best = null, bs = 1e9;
    grid.near(x, z, r, id => {
      const o = id * 4, s = grid.s, p = segPt(x, z, s[o], s[o + 1], s[o + 2], s[o + 3]), c = Math.hypot(x - p[0], z - p[1]), I = sInfo[id], d = c - I.w.w / 2;
      let sc = d; const dx = (s[o + 2] - s[o]) / I.len, dz = (s[o + 3] - s[o + 1]) / I.len;
      if (hx !== undefined) sc = Math.max(d, -1) + 3 * (1 - Math.abs(dx * hx + dz * hz)) + c * .15;   // préfère l'axe du véhicule
      if (sc < bs) { bs = sc; best = { d, c, id, I, dx, dz, t: p[2], lat: -dz * (p[0] - x) * -1 + dx * (z - p[1]), px: p[0], pz: p[1] }; best.lat = (x - p[0]) * -dz + (z - p[1]) * dx; }
    }); return best;
  }
  /* voies de tram : distance à l'axe le plus proche et point le plus proche */
  const ts = []; for (const t of D.tram) for (let i = 2; i < t.length; i += 2) ts.push(t[i - 2] / 10, t[i - 1] / 10, t[i] / 10, t[i + 1] / 10);
  const tgrid = new SegGrid(new Float64Array(ts), ts.length / 4, box, 20);
  function tramNear(x, z, r = 6) { let m = 1e9, q = null; tgrid.near(x, z, r, id => { const o = id * 4, s = tgrid.s, p = segPt(x, z, s[o], s[o + 1], s[o + 2], s[o + 3]), d = Math.hypot(x - p[0], z - p[1]); if (d < m) { m = d; q = p; } }); return [m, q]; }
  const tramDist = (x, z, r) => tramNear(x, z, r)[0];
  /* bout du monde : seulement là où le sol lointain s'arrête (plus de mur invisible au bord des données) */
  const outside = (x, z) => x < box[0] - 1300 || x > box[2] + 1300 || z < box[1] - 1300 || z > box[3] + 1300;
  function edgeDist(x, z, r = 12) { let m = 1e9; grid.near(x, z, r, id => { const o = id * 4, s = grid.s, p = segPt(x, z, s[o], s[o + 1], s[o + 2], s[o + 3]); m = Math.min(m, Math.hypot(x - p[0], z - p[1]) - sInfo[id].w.w / 2); }); return m; }
  const linkOf = (a, b) => phys[a].find(e => e.to === b);
  /* lignes d'arrêt : feux, stops, cédez-le-passage */
  const stops = new Map(), key = (p, i) => p * n + i;
  function line(i, p, o) {
    const dx0 = X[i] - X[p], dz0 = Z[i] - Z[p], L = Math.hypot(dx0, dz0) || 1, e = linkOf(p, i); if (!e) return null;
    let back = 3; if (phys[i].length >= 3) { back = 1.8; for (const q of phys[i]) if (q.to !== p && Math.abs((X[q.to] - X[i]) * dz0 - (Z[q.to] - Z[i]) * dx0) > .5 * L * q.len) back = Math.max(back, q.w.w / 2 + 2.2); }
    // recule le long de la voie si le premier segment est court
    let a = p, b = i, rem = back, w = e.w, cl = L; while (rem > cl && phys[a].length === 2) { rem -= cl; const nx = phys[a].find(q => q.to !== b); if (!nx) break; b = a; a = nx.to; cl = nx.len; w = nx.w; }
    rem = Math.min(rem, cl); const dx = (X[b] - X[a]) / cl, dz = (Z[b] - Z[a]) / cl, hw = w.w / 2, c0 = w.ow ? 0 : hw / 2, ww = w.ow ? hw : hw / 2;
    const s = Object.assign({ i, p, back, dx, dz, x: X[b] - dx * rem - dz * c0, z: Z[b] - dz * rem + dx * c0, hw: ww, px: X[b] - dx * rem - dz * (hw + .7), pz: Z[b] - dz * rem + dx * (hw + .7), w }, o);
    stops.set(key(p, i), s); return s;
  }
  const signals = []; D.sig.forEach(([i, p, g, ph]) => { const s = line(i, p, { k: 2, g, ph }); if (s) signals.push(s); });
  const signs = []; D.signs.forEach(([i, k, pr]) => pr.forEach(p => { if (!stops.has(key(p, i))) { const s = line(i, p, { k }); if (s) signs.push(s); } }));
  const groups = 1 + Math.max(...D.sig.map(s => s[2]));
  const two = new Uint8Array(groups); signals.forEach(s => two[s.g] |= 1 << s.ph);
  /* état d'un feu : 0 vert, 1 orange, 2 rouge */
  function light(s, t) {
    const C = 44, u = (t + s.g * 13.7) % C;
    if (two[s.g] !== 3) return u < 28 ? 0 : u < 31 ? 1 : 2;
    const v = (u + s.ph * 22) % C; return v < 17 ? 0 : v < 20 ? 1 : 2;
  }
  /* A* sur noeuds, sens uniques respectés */
  function route(from, prev, target, bus) {
    const g = new Map([[from, 0]]), cf = new Map([[from, prev]]), h = [[0, from]], done = new Set();
    const push = e => { let i = h.push(e) - 1; while (i) { const p = i - 1 >> 1; if (h[p][0] <= e[0]) break; h[i] = h[p]; i = p; } h[i] = e; };
    const pop = () => { const r = h[0], e = h.pop(); if (h.length) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= h.length) break; if (c + 1 < h.length && h[c + 1][0] < h[c][0]) c++; if (h[c][0] >= e[0]) break; h[i] = h[c]; i = c; } h[i] = e; } return r; };
    while (h.length) {
      const a = pop()[1]; if (done.has(a)) continue; done.add(a);
      if (a === target) { const p = [a]; let c = a; while (c !== from) { c = cf.get(c); p.push(c); } return p.reverse(); }
      for (const e of bus ? out[a].concat(phys[a].filter(e => e.w.no && (!e.w.ow || e.w.ns.indexOf(e.to) > e.w.ns.indexOf(a)))) : out[a]) { if (e.to === cf.get(a) && out[a].length > 1) continue; const c = g.get(a) + e.len / e.w.ms * 3.6 * (1 + .12 * e.w.c); if (c < (g.get(e.to) ?? 1e9)) { g.set(e.to, c); cf.set(e.to, a); push([c + Math.hypot(X[e.to] - X[target], Z[e.to] - Z[target]) / 16, e.to]); } }
    } return null;
  }
  return { tramNear, tramDist, outside, D, n, X, Z, ways, out, phys, hwMax, rbN, box, grid, sInfo, roadAt, edgeDist, linkOf, stops, key, signals, signs, light, route };
})();
