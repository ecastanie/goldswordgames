'use strict';
/* Chocs et eau : la voiture encaisse l'essentiel, le conducteur un peu ; chute et noyade. Seulement en balade libre. */
G.damage = {
  WATER: -3.2, fx: [], sink: null,
  init(scene) {
    for (let i = 0; i < 60; i++) { const s = new T3.Sprite(new T3.SpriteMaterial({ map: G.world.glowTex, transparent: true, depthWrite: false, opacity: 0 })); s.visible = false; s.renderOrder = 33; scene.add(s); this.fx.push({ s, t: 0, T: 1 }); }
    /* traces de pneus */
    const m = this.marks = new T3.InstancedMesh(new T3.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new T3.MeshBasicMaterial({ color: 0x0b0b0c, transparent: true, opacity: .5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -7, polygonOffsetUnits: -14 }), 600); m.count = 0; m.mi = 0; m.frustumCulled = false; m.renderOrder = 7; scene.add(m);
  },
  reset() { this.sink = null; this.sm = 0; this.marks.count = this.marks.mi = 0; this.mp = null; for (const f of this.fx) { f.t = 0; f.s.visible = false; } },
  puff(x, y, z, vx, vy, vz, T, a, b, col, o) { const f = this.fx.find(f => f.t <= 0); if (!f) return; Object.assign(f, { t: T, T, vx, vy, vz, a, b, o, g: col === 0xffffff ? 7 : 0 }); f.s.position.set(x, y, z); f.s.material.color.set(col); f.s.visible = true; },
  /* fumée et gomme laissées par les roues arrière en dérapage */
  skid(dt) {
    const v = GAME.v, c = v.c, M = this.marks, on = !this.sink && !c.tram && (v.dft || GAME.inp.hb && Math.abs(v.vx) > 5); if (!on) { this.mp = null; return; } const ch = Math.cos(v.h), sh = Math.sin(v.h), xr = -(c.L / 2 - (c.fo ?? .34)) * .9, o = c.moto ? [0] : [-1, 1], P = o.map(s => [v.x + ch * xr - sh * s * c.W * .41, v.z + sh * xr + ch * s * c.W * .41]);
    if (this.mp && this.mp.length === P.length) { const d = Math.hypot(P[0][0] - this.mp[0][0], P[0][1] - this.mp[0][1]); if (d > 3) this.mp = P; else if (d > .35 && !(c.velo && !GAME.inp.hb)) { P.forEach((p, i) => { const q = this.mp[i], dx = p[0] - q[0], dz = p[1] - q[1], l = Math.hypot(dx, dz); M.setMatrixAt(M.mi, M4((p[0] + q[0]) / 2, .02, (p[1] + q[1]) / 2, 0, -Math.atan2(dz, dx), 0, l + .04, 1, c.velo ? .045 : c.sport ? .24 : .17)); M.mi = (M.mi + 1) % 600; M.count = Math.max(M.count, M.mi || 600); }); M.instanceMatrix.needsUpdate = true; this.mp = P; } } else this.mp = P;
    if (v.dft && (this.st = (this.st || 0) - dt) <= 0) { this.st = .045; const p = P[Math.random() * P.length | 0], w = v.vx * ch - v.vy * sh, u = v.vx * sh + v.vy * ch; this.puff(p[0], .25, p[1], w * .15 + (Math.random() - .5), .7, u * .15 + (Math.random() - .5), 1.3, .7, 2.9, 0xd9dcde, .6); }
  },
  /* ---- chocs : vn = vitesse d'impact en m/s, (px, pz) = point touché ---- */
  hit(vn, px, pz) {
    const g = GAME, v = g.v; if (!g.free || g.state !== 'play' || this.sink) return; vn = Math.min(vn, (g.v0 || 0) + 2.5); if (G.police.bump > 0 && g.inp.thr < .1 && v.kmh < 25) return;
    if (vn > 3 && !(v.hitT > g.t - .3 && vn < v.hitV + 2)) { v.hitT = g.t; v.hitV = vn; const o = v.hp; v.hp = Math.max(0, v.hp - (vn - 3) * 5); if (px !== undefined) this.dent(vn, px, pz); if (o > 0 && v.hp <= 0) UI.toast(kindOf(v.c) + ' hors d’usage', 'F pour descendre', 3); }
    G.foot.crash(v.c.moto ? vn * 1.5 : vn); if (v.c.moto && vn > (v.c.velo ? 6 : 8)) G.foot.thrown();
  },
  /* froisse la carrosserie autour du point touché (copie des maillages au premier choc) */
  dent(vn, px, pz) {
    const g = GAME, v = g.v, car = g.car, ch = Math.cos(v.h), sh = Math.sin(v.h), dx = px - v.x, dz = pz - v.z, L = v.c.L / 2, W = v.c.W / 2, X = clamp(dx * ch + dz * sh, -L, L), Z = clamp(-dx * sh + dz * ch, -W, W), k = Math.min(v.c.velo ? .05 : .3, (vn - 2) * .018), R = .75 + Math.min(.5, vn * .03); car.dn = car.dn || 0; if (car.dn > (v.c.velo ? .12 : 1.1)) return; car.dn += k;
    for (const m of car.body.children) {
      if (!m.isMesh || !m.geometry.attributes.position) continue; if (!m.own) { m.geometry = m.geometry.clone(); m.own = true; } const P = m.geometry.attributes.position, N = m.geometry.attributes.normal; let ch2 = false;
      for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), d = Math.hypot(x - X, z - Z, (y - .6) * .7); if (d > R) continue; const q = (1 - d / R) ** 1.5 * k, n = Math.sin(x * 6.1 + y * 8.3 + z * 2.7) * .6 + Math.sin(z * 9.7 - y * 5.1 + x * 3.9) * .4, f = q * (1 + n * .3), l = Math.hypot(X, Z) || 1; P.setXYZ(i, x - X / l * f, y - f * .12 * n, z - Z / l * f); if (N) { const a = N.getX(i) + n * q * 1.5, b = N.getY(i) - Math.abs(n) * q * .9, c = N.getZ(i) - n * q * 1.3, e = Math.hypot(a, b, c) || 1; N.setXYZ(i, a / e, b / e, c / e); } ch2 = true; }
      if (ch2) { P.needsUpdate = true; if (N) N.needsUpdate = true; }
    }
  },
  /* puissance restante du moteur, de 0 à 1 */
  power(v) { return this.sink || !(v.hp > 0) ? 0 : v.hp < v.hpM * .3 ? .45 + v.hp / v.hpM / .3 * .55 : 1; },
  /* ---- eau ---- */
  fall() {
    const g = GAME, v = g.v, ch = Math.cos(v.h), sh = Math.sin(v.h); this.sink = { t: 0, y: 0, vy: 0, wx: v.vx * ch - v.vy * sh, wz: v.vx * sh + v.vy * ch, p: 0, r: 0, w: 0, s: Math.sign(v.vx) || 1 }; v.sunk = true; v.vx = v.vy = v.r = 0; g.blk = 0; if (g.cam === 2 || g.cam === 3) g.setCam(0);
  },
  step(dt) {
    const S = this.sink, g = GAME, v = g.v; if (!S) return; S.t += dt; const W = G.world, dr = S.w ? 1.6 : .1; S.wx *= Math.exp(-dr * dt); S.wz *= Math.exp(-dr * dt); const nx = v.x + S.wx * dt, nz = v.z + S.wz * dt; if (W.wet(nx, nz)) { v.x = nx; v.z = nz; } else S.wx = S.wz = 0;
    if (!S.w) { S.vy -= 9.81 * dt; S.y += S.vy * dt; S.p = Math.min(.5, S.p + dt * .55); if (S.y < this.WATER - .3) { S.w = S.t; v.hp = 0; const y = this.WATER; for (let i = 0; i < 16; i++) { const a = i * .393, q = 1.4 + Math.random() * 2.4; this.puff(v.x + Math.cos(a) * 1.6, y + .3, v.z + Math.sin(a) * 1.6, Math.cos(a) * q, 3.5 + Math.random() * 4, Math.sin(a) * q, 1.1, 1, 3.2, 0xffffff, .7); } G.audio.crash(3); G.audio.blip(48, .8, .6, 'sine'); g.shake = .4; if (!G.foot.on) UI.toast(v.c.velo ? 'Votre vélo coule' : v.c.moto ? 'Votre moto coule' : 'Votre voiture coule', 'F pour sortir', 4); } }
    else { const u = S.t - S.w, tg = u < 3 ? this.WATER - .55 - u * .12 + Math.sin(u * 3) * .07 : this.WATER - .9 - (u - 3) * .38; S.y += (Math.max(tg, this.WATER - 5) - S.y) * Math.min(1, dt * 3); S.p += (.12 + Math.min(.45, u * .07) - S.p) * Math.min(1, dt * 1.5); S.r = Math.sin(u * 1.3) * .05; if (u < 11 && Math.random() < dt * 5) this.puff(v.x + (Math.random() - .5) * 2, this.WATER + .05, v.z + (Math.random() - .5) * 2, 0, .2, 0, .9, .3, .9, 0xe8f2f4, .4);
      const F = G.foot; if (u > 6 && !F.on && g.state === 'play') { F.hp = Math.max(0, F.hp - dt * 22); F.hurtT = 0; F.flash = .6; if (F.hp <= 0) F.die('Noyé'); } }
  },
  /* sort de la voiture et nage jusqu'à la rive la plus proche */
  swim() {
    const S = this.sink, F = G.foot, g = GAME, v = g.v; if (!S || !S.w) return; /* on sort par la portière et on nage pour de bon jusqu'à la rive la plus proche */ let b = 0, bd = 1e9; for (let i = 0; i < 24; i++) { const a = i * .2618; for (let r = 4; r < 300; r += 4) if (!G.world.wet(v.x + Math.cos(a) * r, v.z + Math.sin(a) * r)) { if (r < bd) { bd = r; b = a; } break; } }
    Object.assign(F, { on: true, x: v.x - Math.sin(v.h) * 1.4, z: v.z + Math.cos(v.h) * 1.4, h: b, yaw: b, vx: 0, vy: 0, pit: 0, busy: 0, swim: true, drop: undefined, swT: 0 }); F.dt = 0; F.swap(); g.snap = true; UI.toast('Nagez jusqu’à la rive', bd < 1e9 ? `La plus proche : ${Math.round(bd)} m droit devant` : 'Z pour avancer', 3.5);
  },
  /* ---- fumée et éclaboussures, position de la voiture dans l'eau ---- */
  update(dt) {
    const g = GAME, v = g.v; this.step(dt); this.skid(dt); if (g.free && !this.sink && !v.c.velo && v.hp < v.hpM * .3) { this.sm = (this.sm || 0) - dt; if (this.sm <= 0) { this.sm = lerp(.16, .4, v.hp / v.hpM / .3); const L = v.c.L / 2 - .7, c = v.hp <= 0 ? 0x1c1c1e : v.hp < v.hpM * .15 ? 0x4a4a4c : 0x9a9c9e; this.puff(v.x + Math.cos(v.h) * L, v.c.ch ?? 1, v.z + Math.sin(v.h) * L, (Math.random() - .5) * .5, 1.5, (Math.random() - .5) * .5, 1.7, .5, 2.2, c, v.hp <= 0 ? .85 : .5); } }
    for (const f of this.fx) if (f.t > 0) { f.t -= dt; if (f.t <= 0) { f.s.visible = false; continue; } f.vy -= f.g * dt; const p = f.s.position; p.x += f.vx * dt; p.y += f.vy * dt; p.z += f.vz * dt; const k = 1 - f.t / f.T, s = lerp(f.a, f.b, k); f.s.scale.set(s, s, 1); f.s.material.opacity = f.o * Math.min(1, k * 8) * (1 - k); }
  },
  place(car) { const S = this.sink; if (!S) return; car.grp.position.y = S.y; car.body.rotation.set(S.r, 0, -S.p * S.s); if (!car.c.moto) for (const w of car.wheels) { if (w.y0 === undefined) w.y0 = w.g.position.y; w.g.position.y = w.y0 - w.g.position.x * Math.sin(S.p * S.s); } }
};
