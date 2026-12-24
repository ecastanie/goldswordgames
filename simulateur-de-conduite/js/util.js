'use strict';
const T3 = THREE, G = {};                       // G : espace partagé entre les modules
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
const sstep = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };
const wrapA = a => Math.atan2(Math.sin(a), Math.cos(a));
function rng(s) { return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function canvasTex(w, h, draw, srgb = true, rep = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new T3.CanvasTexture(c); if (srgb) t.colorSpace = T3.SRGBColorSpace;
  if (rep) t.wrapS = t.wrapT = T3.RepeatWrapping; t.anisotropy = 8; return t;
}
function noiseFill(x, w, h, base, amp, seed = 1) {   // bruit fin, bouclable
  const r = rng(seed), im = x.createImageData(w, h);
  for (let i = 0; i < w * h; i++) { const n = (r() + r() - 1) * amp; for (let k = 0; k < 3; k++) im.data[i * 4 + k] = base[k] + n; im.data[i * 4 + 3] = 255; }
  x.putImageData(im, 0, 0);
}
/* Accumulateur de triangles */
class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; }
  get count() { return this.p.length / 3; }
  v(x, y, z, nx, ny, nz, u = 0, v = 0, c) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); if (c) this.c.push(c[0], c[1], c[2]); return this.p.length / 3 - 1; }
  quad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  add(geom, m, col) {                              // ajoute une géométrie three transformée
    const g = geom.index ? geom : geom, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, o = this.count;
    const v = new T3.Vector3(), nm = new T3.Matrix3(); if (m) nm.getNormalMatrix(m);
    for (let k = 0; k < P.count; k++) {
      v.fromBufferAttribute(P, k); if (m) v.applyMatrix4(m); this.p.push(v.x, v.y, v.z);
      v.fromBufferAttribute(N, k); if (m) v.applyMatrix3(nm).normalize(); this.n.push(v.x, v.y, v.z);
      U ? this.u.push(U.getX(k), U.getY(k)) : this.u.push(0, 0); if (col) this.c.push(col[0], col[1], col[2]);
    }
    if (g.index) for (const k of g.index.array) this.i.push(o + k); else for (let k = 0; k < P.count; k++) this.i.push(o + k);
    return this;
  }
  build() {
    const g = new T3.BufferGeometry(), f = a => new T3.BufferAttribute(new Float32Array(a), 1);
    const set = (n, a, s) => g.setAttribute(n, new T3.BufferAttribute(new Float32Array(a), s));
    set('position', this.p, 3); set('normal', this.n, 3); set('uv', this.u, 2); if (this.c.length) set('color', this.c, 3);
    g.setIndex(new T3.BufferAttribute(new Uint32Array(this.i), 1)); return g;
  }
}
const M4 = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) =>
  new T3.Matrix4().compose(new T3.Vector3(x, y, z), new T3.Quaternion().setFromEuler(new T3.Euler(rx, ry, rz)), new T3.Vector3(sx, sy, sz));
/* Grille spatiale de segments : [ax,az,bx,bz] -> listes compactes */
class SegGrid {
  constructor(segs, n, box, cell) {
    this.s = segs; this.cell = cell; this.x0 = box[0]; this.z0 = box[1];
    this.w = Math.ceil((box[2] - box[0]) / cell) + 1; this.h = Math.ceil((box[3] - box[1]) / cell) + 1;
    const cnt = new Uint32Array(this.w * this.h + 1);
    const each = f => { for (let k = 0; k < n; k++) { const o = k * 4, [x1, x2] = [this.cx(Math.min(segs[o], segs[o + 2])), this.cx(Math.max(segs[o], segs[o + 2]))], [z1, z2] = [this.cz(Math.min(segs[o + 1], segs[o + 3])), this.cz(Math.max(segs[o + 1], segs[o + 3]))]; for (let z = z1; z <= z2; z++) for (let x = x1; x <= x2; x++) f(z * this.w + x, k); } };
    each(c => cnt[c + 1]++); for (let i = 1; i < cnt.length; i++) cnt[i] += cnt[i - 1];
    this.st = cnt; this.it = new Uint32Array(cnt[cnt.length - 1]); const cur = cnt.slice(); each((c, k) => { this.it[cur[c]++] = k; });
    this.mark = new Uint32Array(n); this.q = 0;
  }
  cx(x) { return clamp(Math.floor((x - this.x0) / this.cell), 0, this.w - 1); }
  cz(z) { return clamp(Math.floor((z - this.z0) / this.cell), 0, this.h - 1); }
  near(x, z, r, f) {
    const q = ++this.q, x2 = this.cx(x + r), z2 = this.cz(z + r);
    for (let j = this.cz(z - r); j <= z2; j++) for (let i = this.cx(x - r); i <= x2; i++) { const c = j * this.w + i; for (let k = this.st[c]; k < this.st[c + 1]; k++) { const id = this.it[k]; if (this.mark[id] !== q) { this.mark[id] = q; f(id); } } }
  }
}
function segPt(x, z, ax, az, bx, bz) { const dx = bx - ax, dz = bz - az, l = dx * dx + dz * dz, t = l ? clamp(((x - ax) * dx + (z - az) * dz) / l, 0, 1) : 0; return [ax + dx * t, az + dz * t, t]; }
