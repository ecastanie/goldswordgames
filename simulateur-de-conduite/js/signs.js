'use strict';
/* Enseignes et monuments réels (OpenStreetMap) : une planche de textes par pâté de maisons, dessinée à l'approche */
G.signs = {
  CS: 90, cells: new Map(), big: [], live: new Map(), em: 0,
  COL: [['#7a1f1c', '#fff3dc'], ['#1d3d36', '#f6e7bf'], ['#1f2a38', '#ffffff'], ['#11713f', '#ffffff'], ['#2b4a78', '#ffffff'], ['#6b3f1d', '#ffffff']],
  init(scene) {
    this.scene = scene; for (const p of window.NANTES_PLUS.poi) { const o = { x: p[0] / 10, z: p[1] / 10, a: p[2] / 1000, w: p[3] / 10, c: p[4], big: p[5] & 1, pan: p[5] & 2, h: p[6], bh: p[6], n: p[7], k: p[8], mon: G.monuments.of(p) }, k = Math.floor(o.x / this.CS) + ',' + Math.floor(o.z / this.CS); (this.cells.get(k) || this.cells.set(k, []).get(k)).push(o); if (o.big) this.big.push(o); G.shops.shop(o); } G.shops.homes(G.world.fronts); G.world.fronts = null;
    const W = G.world, B = this.big; for (const [n, x, z, h] of [["Le Grand Éléphant", -800, 900, 15], ["Carrousel des Mondes Marins", -966.6, 955.4, 29], ['Grue Titan jaune', ...this.ll(47.2050935, -1.5697488), 38], ['Grue Titan grise', ...this.ll(47.199207, -1.5738989), 38], ['Tour LU', ...this.ll(47.2154664, -1.546197), 46], ['Les Anneaux de Buren', ...this.ll(47.2024, -1.5738), 6]]) { const o = B.find(q => q.n === n || n.includes('Anneaux') && q.n === 'Les Anneaux'); if (o) o.h = h; else B.push({ x, z, h, n, big: 1 }); } G.monuments.labels(B);
  },
  ll(a, o) { return [(o + 1.5550) * 111320 * Math.cos(47.2145 * Math.PI / 180), -(a - 47.2145) * 111132]; },
  fit(x, t, w, px, f) { x.font = f.replace('#', px); const m = x.measureText(t).width; if (m > w) x.font = f.replace('#', Math.max(12, px * w / m | 0)); },
  make(L0) {
    const X = G.shops.make(L0), L = L0.filter(s => !s.dr && !(s.mon && s.mon.door)); for (const m of X) this.scene.add(m); if (!L.length) return { m: new T3.Group(), X };
    const n = L.length, R = Math.ceil(n / 2), c = document.createElement('canvas'); c.width = 1024; c.height = R * 64; const x = c.getContext('2d'), g = new Geo(), H = G.relief.H; x.textAlign = 'center'; x.textBaseline = 'middle';
    L.forEach((s, i) => { const X = (i % 2) * 512, Y = (i >> 1) * 64, [bg, fg] = this.COL[s.c], asp = s.w / (s.pan ? .8 : s.c === 5 ? 1.05 : .78), tw = Math.min(512, Math.max(150, asp * 64)); x.fillStyle = '#17181a'; x.fillRect(X, Y, 512, 64); x.fillStyle = bg; x.fillRect(X, Y, tw, 64); x.strokeStyle = fg; x.globalAlpha = .55; x.lineWidth = 2; x.strokeRect(X + 4, Y + 4, tw - 8, 56); x.globalAlpha = 1; x.fillStyle = fg; this.fit(x, s.n, tw - 26, 38, s.c === 5 ? '600 #px Georgia,serif' : s.c < 2 ? 'bold #px Georgia,serif' : 'bold #px "Avenir Next","Segoe UI",Arial,sans-serif'); x.fillText(s.n, X + tw / 2, Y + 34);
      const nx = Math.cos(s.a), nz = Math.sin(s.a), h = s.w / (tw / 64), y = s.pan ? 1.75 : s.c === 5 ? 4.1 : 3.2, o = s.pan ? 0 : .13, u0 = X / 1024, u1 = (X + tw) / 1024, v0 = 1 - Y / c.height, v1 = 1 - (Y + 64) / c.height, hw = s.w / 2, h0 = H(s.x, s.z), P = (t, yy, d, u, v, q) => { const px = s.x + nx * d + nz * t * q, pz = s.z + nz * d - nx * t * q; return g.v(px, yy + h0 - H(px, pz), pz, nx * q, 0, nz * q, u, v); };
      const face = (d, q) => { const a = P(-hw, y - h / 2, d, u0, v1, q), b = P(hw, y - h / 2, d, u1, v1, q), e = P(hw, y + h / 2, d, u1, v0, q), f = P(-hw, y + h / 2, d, u0, v0, q); g.quad(a, b, e, f); };
      face(o, 1); if (s.pan) { face(-.03, -1); const k = g.count, uu = (X + tw + 4) / 1024; for (const t of [-.75, .75]) g.add(BOX, M4(s.x + nz * t * hw - nx * .015, y / 2, s.z - nx * t * hw - nz * .015, 0, 0, 0, .06, y, .06)); for (let j = k; j < g.count; j++) { g.u[j * 2] = tw > 505 ? X / 1024 + .0005 : uu; g.u[j * 2 + 1] = (v0 + v1) / 2; } } });
    const t = new T3.CanvasTexture(c); t.colorSpace = T3.SRGBColorSpace; t.anisotropy = 8; const m = new T3.Mesh(g.build(), new T3.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: this.em, roughness: .55 })); m.renderOrder = 11; m.matrixAutoUpdate = false; m.receiveShadow = true; this.scene.add(m); return { m, t, X };
  },
  label(s) {
    const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = 1024; c.height = 128; x.textAlign = 'center'; x.textBaseline = 'middle'; this.fit(x, s.n, 940, 66, '700 #px "Avenir Next","Segoe UI",Arial,sans-serif'); const w = x.measureText(s.n).width + 70; x.fillStyle = 'rgba(96,56,24,.9)'; x.beginPath(); x.roundRect(512 - w / 2, 12, w, 104, 22); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 5; x.stroke(); x.fillStyle = '#fff'; x.fillText(s.n, 512, 67); const t = new T3.CanvasTexture(c); t.colorSpace = T3.SRGBColorSpace; const q = new T3.Sprite(new T3.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false, toneMapped: false })); q.center.set(.5, 0); q.renderOrder = 33; q.position.set(s.x, (s.h || 4) + 4, s.z); this.scene.add(q); return { m: q, t };
  },
  drop(k) { const o = this.live.get(k); this.live.delete(k); this.scene.remove(o.m); for (const m of o.X || []) { this.scene.remove(m); m.geometry.dispose(); } if (!o.t) return; o.t.dispose(); o.m.material.dispose(); if (!o.m.isSprite) o.m.geometry.dispose(); },
  /* au plus une planche nouvelle par image, pour ne pas saccader */
  update(x, z, all) {
    const S = this.CS, R = 2, ci = Math.floor(x / S), cj = Math.floor(z / S); this.tick = (this.tick || 0) + 1; if (!all && this.tick % 4) return;
    for (const k of [...this.live.keys()]) if (typeof k === 'string') { const [i, j] = k.split(',').map(Number); if (Math.abs(i - ci) > R + 1 || Math.abs(j - cj) > R + 1) this.drop(k); } else if (Math.hypot(k.x - x, k.z - z) > 330) this.drop(k);
    for (let r = 0; r <= R; r++) for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) { if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue; const k = (ci + i) + ',' + (cj + j); if (this.live.has(k) || !this.cells.has(k)) continue; this.live.set(k, this.make(this.cells.get(k))); if (!all) return; }
    for (const s of this.big) if (!this.live.has(s) && Math.hypot(s.x - x, s.z - z) < 280) { this.live.set(s, this.label(s)); if (!all) return; }
    for (const [k, o] of this.live) if (typeof k !== 'string') { const d = Math.hypot(k.x - x, k.z - z), w = 12 + d * .1; o.m.scale.set(w, w / 8, 1); o.m.material.opacity = clamp((320 - d) / 60, 0, 1); }
  },
  light(n) { this.em = n * .75; for (const [k, o] of this.live) if (typeof k === 'string' && o.t) o.m.material.emissiveIntensity = this.em; G.shops.light(this.em); },
  near(x, z) { let b = null, d = 60; for (const s of this.big) { const q = Math.hypot(s.x - x, s.z - z); if (q < d) { d = q; b = s; } } return b; }
};
