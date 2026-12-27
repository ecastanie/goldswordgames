'use strict';
/* Dynamique véhicule : modèle bicyclette, pneus type Pacejka, transferts de charge, chaîne cinématique */
/* DRAG : traînée, BOOST : surcroît de poussée à haute vitesse pour atteindre la vitesse maximale en ville */
let DRAG = .4, BOOST = .5, PUNCH = .88, PBUS = 2;   // PUNCH : reprises adoucies pour tenir les limitations ; PBUS : bus plus vifs
/* GRIP : adhérence, TURN : vivacité de la réponse au volant */
/* GRIPX : adhérence au freinage et à l'accélération */
let GRIP = 2.45, GRIPX = 1.75, TURN = 17, HOLD = .95, SLIDE = 5.5;
class Vehicle {
  constructor(c) { this.c = c; this.x = this.z = this.h = 0; this.vx = this.vy = this.r = 0; this.rpm = c.ev ? 0 : 850; this.gear = 1; this.steer = 0; this.ax = this.ay = 0; this.shift = 0; this.auto = true; this.pitch = this.roll = 0; this.pv = this.rv = 0; this.spin = [0, 0]; this.slip = 0; this.wet = 1; this.kw = 0; this.hcg = c.H * .36; this.lf = c.wb * (1 - c.wf); this.lr = c.wb * c.wf; this.iz = c.m * c.L * c.L * .105; this.lock = false; }
  torque(rpm) { const c = this.c; if (c.ev) return Math.min(c.nm, c.kw * 9549 / Math.max(rpm, 1)); const pk = c.diesel ? 1750 : c.turbo ? 1900 : c.pr * .62, lo = c.turbo ? .42 : .6; let t = rpm < pk ? lerp(lo, 1, sstep(600, pk, rpm)) : 1; t = Math.min(c.nm * t, c.kw * 9549 / rpm); if (rpm > c.pr) t *= 1 - .35 * (rpm - c.pr) / Math.max(300, c.rl - c.pr); return rpm > c.rl ? 0 : t; }
  ratio() { return this.gear === 0 ? 0 : this.gear < 0 ? -this.c.g[0] * this.c.fd * (this.c.ev ? .4 : 1) : this.c.g[this.gear - 1] * this.c.fd; }
  step(dt, inp) {
    const c = this.c, g = 9.81, v = this.vx, av = Math.abs(v), sp = Math.hypot(v, this.vy), mu = c.mu * GRIP * this.wet * (inp.rough ? .85 : 1), mx = mu * GRIPX / GRIP;
    /* direction */
    const ds = 17 / (1 + av * .012); this.steer += clamp(inp.steer - this.steer, -ds * dt, ds * dt);
    /* boîte */
    const R = this.ratio(), wr = v / c.wr; let rpmW = Math.abs(wr * R) * 9.549;
    if (this.shift > 0) this.shift -= dt;
    if (this.auto && !c.ev && this.gear > 0 && this.shift <= 0) { const up = lerp(c.diesel ? 2000 : 2300, c.rl * .965, Math.pow(inp.thr, 1.6)), dn = lerp(c.diesel ? 1150 : 1250, c.pr * .55, inp.thr * inp.thr); if (rpmW > up && this.gear < c.g.length && v > 1) this.setGear(this.gear + 1); else if (this.gear > 1) { const nr = rpmW * c.g[this.gear - 2] / c.g[this.gear - 1]; if (rpmW < dn && nr < up * .93) this.setGear(this.gear - 1); } }
    let thr = this.shift > 0 || v > (inp.sprint && c.vs || c.vm) / 3.6 || v < -(c.bus ? 7 : c.velo ? 1.3 : c.moto ? 2.5 : 12.5) ? 0 : inp.thr * (inp.pw ?? 1);
    const launch = c.ev ? 0 : 900 + thr * Math.min(2100, c.pr * .42), slipC = !c.ev && rpmW < launch && this.gear !== 0; let tgt = c.ev ? rpmW : this.gear === 0 ? 850 + thr * (c.rl - 850) : Math.max(slipC ? launch : rpmW, 820); this.rpm += (tgt - this.rpm) * Math.min(1, dt * (this.gear === 0 ? 5 : 22));
    let Te = this.gear === 0 ? 0 : this.torque(Math.max(this.rpm, 600)) * thr; if (!c.ev && thr < .05 && this.gear !== 0 && !slipC) Te = -(12 + c.nm * .1) * this.rpm / c.rl * 1.6; if (c.ev && thr < .02) Te = -c.nm * .14 * clamp(av / 4, 0, 1);
    if (Te > 0) Te *= (1 + BOOST * sstep(15, 45, av)) * (c.bus ? PBUS : PUNCH) * (c.kw ? lerp(1 / (1 + Math.max(0, c.kw / c.m - .2) * 2.3), 1, sstep(62, 95, av)) : 1);   /* voitures très puissantes : un peu moins d'accélération (vitesse de pointe inchangée) */ let Fd = Te * Math.abs(R) * (c.sport ? .9 : .83) / c.wr * (this.gear < 0 ? -1 : 1); if (Te < 0) Fd = -Math.sign(v) * Math.abs(Fd); this.kw = Te * this.rpm / 9549;
    /* charges */
    const W = c.m * g, tr = c.m * this.ax * this.hcg / c.wb, dn = c.wing ? 1.1 * v * v : c.sport ? .35 * v * v : 0, Nf = Math.max(W * c.wf - tr + dn * .4, 200), Nr = Math.max(W * (1 - c.wf) + tr + dn * .6, 200);
    /* freins (avec ABS) */
    const s = Math.sign(v) || 0, bf = inp.brk * (c.old ? .92 : 1.25) * W * mx, k = clamp(av / .25, 0, 1); let Xf = -s * bf * .64 * k, Xr = -s * bf * .36 * k; if (inp.hb) Xr -= s * Nr * mx * .9 * k;
    const sh = { F: 1, R: 0, A: .5 }[c.dr]; const dfF = Fd * sh, dfR = Fd * (1 - sh); Xf += dfF; Xr += dfR;
    const lf = Nf * mu, lr = Nr * mu, xf = Nf * mx, xr = Nr * mx; this.spinning = Math.max(Math.abs(dfF) / xf, Math.abs(dfR) / xr) > 1; this.abs = inp.brk > .5 && bf * .64 > xf * .98 && av > 2; const cf = c.old ? .86 : .97; Xf = clamp(Xf, -xf * cf, xf * cf); Xr = clamp(Xr, -xr * cf, xr * cf);
    /* dérive */
    const vd = Math.max(av, 1.2), af = Math.atan2(this.vy + this.lf * this.r, vd) - this.steer * (v < 0 ? -1 : 1), ar = Math.atan2(this.vy - this.lr * this.r, vd), Bf = c.sport ? 11 : c.old ? 7 : 9, py = a => Math.sin(1.45 * Math.atan(Bf * a));
    const Gf = Math.sqrt(Math.max(.06, 1 - (Xf / lf) ** 2)), Gr = Math.sqrt(Math.max(.06, 1 - (Xr / lr) ** 2)) * (inp.hb ? .55 : 1), Yf = -lf * Gf * py(af), Yr = -lr * Gr * py(ar) * 1.04;
    this.slip = clamp(Math.max(Math.abs(af) * Bf - 1.35, Math.abs(ar) * Bf - 1.35, this.spinning && thr > .3 ? .7 : 0, inp.hb && av > 2 ? .9 : 0, this.abs ? .25 : 0), 0, 1) * clamp(av / 3 + (this.spinning ? 1 : 0), 0, 1);
    /* dérapage au frein à main */
    const st = clamp(inp.raw ?? inp.steer * 6, -1, 1); if (!this.dft && inp.hb && !c.moto && v > 7 && Math.abs(st) > .25) this.dft = Math.sign(st); if (!(this.dft && this.drift(dt, inp, st, mu, Fd))) {
    /* sans pédale, la voiture ralentit d'elle-même jusqu'à l'arrêt */
    const coast = inp.thr < .05 && inp.brk < .05 && !inp.hb ? c.m * (2.2 + av * .035) * clamp(v * 2, -1, 1) : 0;
    const drag = coast + DRAG * c.cx * v * av + W * .012 * clamp(v * 3, -1, 1) + (inp.rough ? W * .05 * clamp(v, -1, 1) : 0), gs = c.m * g * clamp(inp.slope || 0, -.25, .25), cs = Math.cos(this.steer), sn = Math.sin(this.steer);
    const Fx = Xf * cs - Yf * sn + Xr - drag - (Math.abs(v) < .02 && inp.thr < .05 ? 0 : gs), Fy = Yf * cs + Xf * sn + Yr, Mz = this.lf * (Yf * cs + Xf * sn) - this.lr * Yr;
    this.ax += (Fx / c.m - this.ax) * Math.min(1, dt * 14); this.ay += (Fy / c.m - this.ay) * Math.min(1, dt * 14);
    let nvx = v + (Fx / c.m + this.vy * this.r) * dt; if (v && Math.sign(nvx) !== Math.sign(v) && thr < .05 && Te <= 0) nvx = 0; if (thr < .05 && Math.abs(nvx) < .12) nvx = 0; this.vx = nvx; this.vy += (Fy / c.m - v * this.r) * dt; this.r += Mz / this.iz * dt;
    /* aide à la stabilité : la voiture suit le volant, sauf au frein à main */
    if (!inp.hb && av > 3) { const lim = mu * g * HOLD / av, rt = clamp(v * Math.tan(this.steer) / (c.wb * (1 + .0003 * v * v)), -lim, lim); this.r += (rt - this.r) * Math.min(1, dt * TURN); this.vy *= 1 - Math.min(1, dt * SLIDE); }
    /* basse vitesse : cinématique */
    const kb = 1 - sstep(1.5, 4.5, av); if (kb > 0) { const rk = this.vx * Math.tan(this.steer) / c.wb, t = Math.min(1, dt * 14 * kb); this.r += (rk - this.r) * t; this.vy += (rk * this.lr - this.vy) * t; if (av < .02) { this.r = 0; this.vy = 0; } }
    }
    const ch = Math.cos(this.h), shh = Math.sin(this.h); this.x += (this.vx * ch - this.vy * shh) * dt; this.z += (this.vx * shh + this.vy * ch) * dt; this.h += this.r * dt;
    /* caisse */
    const rl = c.roll || (c.sport ? .55 : 1), pt = -this.ax * .0042 * rl, rt = this.ay * .0055 * rl; this.pv += ((pt - this.pitch) * 95 - this.pv * 9) * dt; this.pitch += this.pv * dt; this.rv += ((rt - this.roll) * 95 - this.rv * 9) * dt; this.roll += this.rv * dt;
    this.spin[0] += (this.abs ? .3 : 1) * wr * dt; this.spin[1] += (inp.hb ? 0 : this.spinning && sh < 1 ? 2 : 1) * wr * dt;
  }
  /* glisse contrôlée : Espace la déclenche, volant et accélérateur la tiennent, relâcher ou contre-braquer la termine */
  drift(dt, inp, st, mu, Fd) {
    const c = this.c, sp = Math.hypot(this.vx, this.vy); let b = Math.atan2(this.vy, this.vx), q = this.dft * st; if (inp.hb && q < -.5) { this.dft *= -1; q = -q; }
    if (sp < 4.5 || Math.abs(b) > 1.9 || !inp.hb && (inp.thr < .1 || inp.brk > .3 || q < .05 && Math.abs(b) < .14)) { this.dft = 0; return false; }
    /* bt : angle de glisse visé, w : vitesse à laquelle la trajectoire tourne (autant qu'en virage serré) */
    const D = this.dft, p = Math.max(0, q), bt = -D * (inp.hb ? .5 + .2 * p : .62 * p), w = D * Math.min(2.4, 9.81 * mu * (inp.hb ? .8 + .3 * p : .25 + .85 * p) / Math.max(sp, 4)); this.r += (clamp(w + 4.5 * (b - bt), -4.2, 4.2) - this.r) * Math.min(1, dt * 10);
    const dv = Math.min(Math.max(0, Fd) / c.m, 9) * Math.cos(b) - (inp.hb ? 4 : 2.2) * Math.abs(Math.sin(b)) - DRAG * c.cx * sp * sp / c.m - 9.81 * clamp(inp.slope || 0, -.25, .25) - (inp.rough ? 1 : 0), n = Math.max(0, sp + dv * dt); b += (w - this.r) * dt; this.vx = n * Math.cos(b); this.vy = n * Math.sin(b); this.ax += (dv - this.ax) * Math.min(1, dt * 14); this.ay += (w * sp - this.ay) * Math.min(1, dt * 14); this.slip = 1; return true;
  }
  setGear(n) { if (n === this.gear) return; this.gear = n; this.shift = this.c.sport ? .09 : this.c.old ? .38 : .22; this.onShift && this.onShift(); }
  get kmh() { return Math.abs(this.vx) * 3.6; }
  /* impulsion de choc : normale (nx,nz) dirigée vers la voiture, point (px,pz) */
  impact(nx, nz, px, pz, rest = .18, ov = [0, 0], mass = 1e9, fr = .12) {
    const ch = Math.cos(this.h), sh = Math.sin(this.h); let wx = this.vx * ch - this.vy * sh, wz = this.vx * sh + this.vy * ch; const rx = px - this.x, rz = pz - this.z, cx = wx - this.r * rz - ov[0], cz = wz + this.r * rx - ov[1], vn = cx * nx + cz * nz; if (vn >= 0) return 0; if (vn < -3) this.dft = 0;
    const cr = rx * nz - rz * nx, im = -(1 + rest) * vn / (1 / this.c.m + cr * cr / this.iz + 1 / mass), tx = -nz, tz = nx, vt = cx * tx + cz * tz, jt = clamp(-vt * this.c.m * .4, -fr * .5 * im, fr * .5 * im), jx = nx * im + tx * jt, jz = nz * im + tz * jt;
    wx += jx / this.c.m; wz += jz / this.c.m; this.r += (rx * jz - rz * jx) / this.iz * .2; this.vx = wx * ch + wz * sh; this.vy = -wx * sh + wz * ch; this.pv += clamp(vn * .05, -.5, .5) * (nx * ch + nz * sh); return -vn;
  }
}
