'use strict';
/* Cyclistes : ils roulent sur les bandes cyclables (ou au bord droit de la chaussée), s'arrêtent aux feux rouges,
   freinent devant un obstacle et tombent quand on les percute ou qu'on les frappe */
G.bikes = {
  list: [], N: 16,
  init(scene) {
    this.scene = scene; const V = (x, y, z = 0) => new T3.Vector3(x, y, z), col = h => new T3.Color(h).toArray(), Q = G.people;
    const rod = (g, p, q, r, c) => { const v = q.clone().sub(p); g.add(new T3.CylinderGeometry(r, r, v.length(), 6), new T3.Matrix4().compose(p.clone().add(q).multiplyScalar(.5), new T3.Quaternion().setFromUnitVectors(V(0, 1, 0), v.clone().normalize()), V(1, 1, 1)), c); };
    const BK = col(0x141414), ST = col(0x9a9ea3), wg = new Geo();
    wg.add(new T3.TorusGeometry(.32, .024, 6, 26), null, BK); for (let i = 0; i < 6; i++) { const a = i * Math.PI / 6; rod(wg, V(Math.cos(a) * .3, Math.sin(a) * .3), V(-Math.cos(a) * .3, -Math.sin(a) * .3), .004, ST); } rod(wg, V(0, 0, -.05), V(0, 0, .05), .022, ST);
    const frame = hex => { const g = new Geo(), C = col(hex);
      for (const [p, q] of [[[-.52, .34], [-.18, .8]], [[-.18, .8], [.36, .84]], [[.36, .84], [-.04, .32]], [[-.04, .32], [-.18, .8]], [[-.04, .32], [-.52, .34]]]) for (const z of p[0] === -.52 ? [-.05, .05] : [0]) rod(g, V(p[0], p[1], z), V(q[0], q[1], z * (q[0] === -.52 ? 1 : 0)), .018, C);
      for (const z of [-.05, .05]) rod(g, V(.36, .9), V(.52, .34, z), .015, C);
      rod(g, V(-.18, .8), V(-.2, .9), .013, ST); g.add(new T3.BoxGeometry(.25, .05, .12), M4(-.21, .92, 0), col(0x1c1d20));                        // selle
      rod(g, V(.36, .84), V(.37, 1), .014, ST); rod(g, V(.37, 1, -.27), V(.37, 1, .27), .013, col(0x222326));                                         // guidon
      g.add(new T3.CylinderGeometry(.09, .09, .03, 14), M4(-.04, .32, .06, Math.PI / 2, 0, 0), ST);                                                      // plateau
      rod(g, V(-.48, .62, -.1), V(-.48, .62, .1), .015, ST); g.add(new T3.BoxGeometry(.32, .02, .16), M4(-.45, .64, 0), BK);                           // porte-bagages
      g.add(new T3.BoxGeometry(.04, .05, .06), M4(-.62, .62, 0), col(0xd01818)); g.add(new T3.BoxGeometry(.04, .05, .07), M4(.4, .9, 0), col(0xf2f0e0)); // feux
      return g.build(); };
    const mat = new T3.MeshStandardMaterial({ vertexColors: true, roughness: .45, metalness: .35 }), W = wg.build(), FR = [0x1d4f8c, 0xb01c1c, 0x1d1d1f, 0xe8e8e4, 0x2e6b3a, 0xd98a1c, 0x6a6f75, 0x0e8a9a].map(frame), L = G.traffic.looks;
    for (let i = 0; i < this.N; i++) {
      const g = new T3.Group(); g.rotation.order = 'YXZ'; const f = new T3.Mesh(FR[i % FR.length], mat), w = [-.52, .52].map(x => { const m = new T3.Mesh(W, mat); m.position.set(x, .34, 0); return m; }); for (const m of [f, ...w]) { m.castShadow = true; m.renderOrder = 10; g.add(m); } g.visible = false; scene.add(g);
      const m = Q.person(scene, {}, 0, L[(i * 5) % 12]); if (i % 5 < 2) G.rides.helmet(m, [0xf0f1f1, 0x1b1d20, 0xe0a000, 0x23477c][i % 4]);
      this.list.push({ i, g, w, m, on: false, R: { s: [-.25, .82], p: [-.04, .32], t: [.37, 1.0], ln: .38, pp: 0 }, vmax: 4.3 + (i % 7) * .35 });
    }
  },
  reset() { for (const b of this.list) this.off(b); this.boot = 30; },
  off(b) { b.on = false; b.g.visible = false; G.people.show(b.m, false); },
  /* côté droit dans le sens de la marche : centre de la bande cyclable, sinon 75 cm du bord */
  lat(e) { return e.w.w / 2 - .78; },
  pick(a, b) { const M = G.map, o = M.out[b].filter(e => e.to !== a && !e.w.no && e.w.c > 0 && e.len > .5); if (!o.length) return M.out[b].find(e => e.to === a) || null; const ww = o.map(e => e.w.cy ? 3 : e.w.c >= 3 ? 1 : .5); let r = Math.random() * ww.reduce((x, y) => x + y, 0); for (let i = 0; i < o.length; i++) if ((r -= ww[i]) <= 0) return o[i]; return o[0]; },
  spawn(px, pz, first) {
    const M = G.map, b = this.list.find(q => !q.on); if (!b) return;
    for (let k = 0; k < 10; k++) { const a = Math.random() * 6.283, d = (first ? 30 : 110) + Math.random() * (first ? 180 : 120), r = M.roadAt(px + Math.cos(a) * d, pz + Math.sin(a) * d, 30); if (!r) continue; const w = r.I.w; if (w.no || w.rb || w.c === 0 || r.I.len < 15 || !w.cy && Math.random() < .55) continue;
      const fw = w.ow || Math.random() < .5, A = fw ? r.I.a : r.I.b, B = fw ? r.I.b : r.I.a, e = M.out[A].find(q => q.to === B); if (!e) continue;
      Object.assign(b, { on: true, a: A, b: B, e, s: r.I.len * (fw ? r.t : 1 - r.t), v: b.vmax * .8, h: Math.atan2(M.Z[B] - M.Z[A], M.X[B] - M.X[A]), ox: 0, oz: 0, nx: null, stuck: 0, dead: 0, down: 0, hp: 2, stun: 0, flee: 0, kx: 0, kz: 0, fall: 0, robbed: 1, searched: 0, sc: 0, fight: false, att: 0 });
      this.place(b, 0, true); if (Math.hypot(b.x - px, b.z - pz) < 25 || this.list.some(q => q !== b && q.on && Math.hypot(q.x - b.x, q.z - b.z) < 6)) { b.on = false; continue; } b.g.visible = true; b.g.rotation.set(0, -b.h, 0); return; }
  },
  place(b, dt, snap) {
    const M = G.map, e = b.e, A = b.a, ax = M.X[A], az = M.Z[A], dx = (M.X[e.to] - ax) / e.len, dz = (M.Z[e.to] - az) / e.len, o = this.lat(e), tx = -dz * o, tz = dx * o, k = snap ? 1 : Math.min(1, dt * 3);
    b.ox += (tx - b.ox) * k; b.oz += (tz - b.oz) * k; const s = Math.min(b.s, e.len); b.x = ax + dx * s + b.ox; b.z = az + dz * s + b.oz; const th = Math.atan2(dz, dx); b.h = snap ? th : b.h + wrapA(th - b.h) * Math.min(1, dt * 5);
  },
  /* obstacle devant : distance libre (1e9 s'il n'y a rien) */
  ahead(b) {
    const c = Math.cos(b.h), q = Math.sin(b.h), see = 4 + b.v * 1.3; let g = 1e9; const t = (x, z, r) => { const dx = x - b.x, dz = z - b.z, f = dx * c + dz * q; if (f < -.2 || f > see + r) return; const l = Math.abs(-dx * q + dz * c); if (l < r + .45) g = Math.min(g, f - r); };
    const T = G.traffic, F = G.foot, v = GAME.v; for (const o of T.cars) if (o.on) { const d = Math.hypot(o.x - b.x, o.z - b.z); if (d < 16) for (const k of o.c.bus ? [-4, 0, 4] : [-o.c.L / 3, 0, o.c.L / 3]) t(o.x + Math.cos(o.h) * k, o.z + Math.sin(o.h) * k, o.c.W / 2); }
    if (v && !v.sunk && Math.hypot(v.x - b.x, v.z - b.z) < 16) for (const k of [-v.c.L / 3, 0, v.c.L / 3]) t(v.x + Math.cos(v.h) * k, v.z + Math.sin(v.h) * k, v.c.W / 2);
    for (const l of F.left) for (const k of [-1.3, 0, 1.3]) t(l.v.x + Math.cos(l.v.h) * k, l.v.z + Math.sin(l.v.h) * k, l.v.c.W / 2);
    for (const o of G.police.cars) if (o.on && !o.nocar) for (const k of [-1.4, 0, 1.4]) t(o.x + Math.cos(o.h) * k, o.z + Math.sin(o.h) * k, .95);
    if (F.on && !F.in) t(F.x, F.z, .35); for (const p of T.peds) if (p.on && (p.cross || p.down > 0)) t(p.x, p.z, .35); for (const o of this.list) if (o !== b && o.on) t(o.x, o.z, .3);
    for (const p of T.parked ? T.nearParked(b.x, b.z) : []) t(p[0], p[1], 1);
    return g;
  },
  update(dt, t, pl) {
    const M = G.map, T = G.traffic, want = T.none ? 0 : Math.round(this.N * Math.min(1, T.density / .6)); let n = 0; this.boot = Math.max(0, (this.boot || 0) - 1);
    const C = GAME.camera.position;
    for (const b of this.list) {
      if (!b.on) continue; n++; const far = Math.hypot(b.x - pl.x, b.z - pl.z); if (far > 280 || T.none || b.dead && far > 120) { this.off(b); continue; }
      /* chute : percuté, frappé ou tué */
      if (b.stun > 0 && !b.fall && !b.dead) b.down = Math.max(b.down || 0, 2.6);
      if (b.down > 0 || b.dead) {
        if (!b.fall) { b.fall = 1; b.m.g.rotation.x = 0; b.side = Math.random() < .5 ? -1 : 1; b.bx = b.x; b.bz = b.z; b.bvx = (b.kx || 0) * .8 + Math.cos(b.h) * b.v; b.bvz = (b.kz || 0) * .8 + Math.sin(b.h) * b.v; b.v = 0; b.roll = 0; }
        b.roll += (b.side * 1.48 - b.roll) * Math.min(1, dt * 7); b.bx += b.bvx * dt; b.bz += b.bvz * dt; const k = Math.exp(-3.5 * dt); b.bvx *= k; b.bvz *= k; b.g.position.set(b.bx, 0, b.bz); b.g.rotation.set(b.roll, -b.h, 0);
        b.x += (b.kx || 0) * dt; b.z += (b.kz || 0) * dt; const k2 = Math.exp(-4 * dt); b.kx *= k2; b.kz *= k2; if (b.stun > 0) b.stun -= dt; if (!b.dead) b.down -= dt;
        G.people.pose(b.m, b.x, b.z, b.h, 0, dt, { down: b.dead || b.down > .9 });
        if (!b.dead && b.down <= 0) { b.fall = 0; b.down = 0; b.stun = 0; b.flee = 9; const r = M.roadAt(b.x, b.z, 20); if (r) { const e = M.out[r.I.a].find(q => q.to === r.I.b) || M.out[r.I.b].find(q => q.to === r.I.a); if (e) { b.a = e.f === 0 ? r.I.b : r.I.a; b.e = e; b.b = e.to; b.s = e.len * (b.a === r.I.a ? r.t : 1 - r.t); b.ox = b.x - (M.X[b.a] + (M.X[e.to] - M.X[b.a]) / e.len * b.s); b.oz = b.z - (M.Z[b.a] + (M.Z[e.to] - M.Z[b.a]) / e.len * b.s); } else this.off(b); } else this.off(b); }
        continue; }
      /* allure : feux, virages, obstacles */
      const e = b.e, rem = e.len - b.s; if (!b.nx) b.nx = this.pick(b.a, b.b); let vt = b.flee > 0 ? b.vmax * 1.5 : b.vmax; if (b.flee > 0) b.flee -= dt;
      if (b.nx) { const an = Math.abs(wrapA(Math.atan2(M.Z[b.nx.to] - M.Z[b.b], M.X[b.nx.to] - M.X[b.b]) - Math.atan2(M.Z[b.b] - M.Z[b.a], M.X[b.b] - M.X[b.a]))); if (an > .5 && rem < 10) vt = Math.min(vt, an > 2.5 ? 1.6 : 3.2); }
      const S = M.stops.get(M.key(b.a, b.b)); if (S && S.k === 2 && b.flee <= 0) { const st = M.light(S, t), d = rem - S.back - .6; if (d > -.5 && (st === 2 || st === 1 && d > 3) && d < 3 + b.v * b.v / 3) vt = d < .4 ? 0 : Math.min(vt, Math.sqrt(2.5 * Math.max(0, d))); }
      const g = this.ahead(b); if (g < 1e8) vt = Math.min(vt, Math.max(0, (g - .8) * 1.1));
      b.v += clamp(vt - b.v, -4.5 * dt, 1.3 * dt); if (b.v < .2 && vt < .2) b.stuck += dt; else b.stuck = 0; if (b.stuck > 25 && far > 50) { this.off(b); continue; }
      b.s += b.v * dt;
      while (b.s > b.e.len) { const nx = b.nx || this.pick(b.a, b.b); if (!nx) { this.off(b); break; } b.s -= b.e.len; b.a = b.b; b.e = nx; b.b = nx.to; b.nx = null;
        const dx = (M.X[b.b] - M.X[b.a]) / nx.len, dz = (M.Z[b.b] - M.Z[b.a]) / nx.len, o = this.lat(nx); /* garde la position latérale : la nouvelle bande est rejointe en douceur */ b.ox = b.x - (M.X[b.a] + dx * b.s); b.oz = b.z - (M.Z[b.a] + dz * b.s); const ln = Math.hypot(b.ox, b.oz); if (ln > o + 3) { b.ox = -dz * o; b.oz = dx * o; } }
      if (!b.on) continue; this.place(b, dt);
      /* rendu : vélo, roues, pédalage, coureur */
      const vis = Math.hypot(b.x - C.x, b.z - C.z) < 140; b.g.visible = vis; if (!vis) { G.people.show(b.m, false); continue; }
      const yaw = b.yh === undefined ? 0 : wrapA(b.h - b.yh) / Math.max(dt, 1e-3); b.yh = b.h; b.lean = (b.lean || 0) + (clamp(-yaw * b.v / 9.8, -.4, .4) - (b.lean || 0)) * Math.min(1, dt * 5);
      b.g.position.set(b.x, 0, b.z); b.g.rotation.set(b.lean, -b.h, 0); for (const w of b.w) w.rotation.z -= b.v * dt / .34;
      b.R.pp = (b.R.pp + b.v * dt / .34 * .55) % 6.283; b.m.g.rotation.order = 'YXZ'; G.people.pose(b.m, b.x, b.z, b.h, 0, dt, { ride: b.R, look: 0 }); b.m.g.rotation.x = b.lean; b.m.m.castShadow = Math.hypot(b.x - C.x, b.z - C.z) < 55;
    }
    if (n < want && Math.random() < .3) this.spawn(pl.x, pl.z, this.boot > 0);
  },
};
