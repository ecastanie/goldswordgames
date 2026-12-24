'use strict';
/* Tramway détaillé, et voyage en bus ou en tram comme passager.
   Repère local d'une rame ou d'un bus : u avant, y haut, w droite */
/* éclairage intérieur teinté par la couleur de chaque pièce */
const litByColor = m => { const f = T3.Material.prototype.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance *= vColor.rgb;'); }; m.customProgramCacheKey = () => 'litByColor'; return m; };
/* tôle peinte dehors, garniture sombre vue de l'intérieur */
const lined = (m, out = 'gl_FrontFacing') => { const f = T3.Material.prototype.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\nif (!(${out})) { diffuseColor.rgb = vec3(.07, .08, .09); totalEmissiveRadiance = vec3(0.); }`); }; m.customProgramCacheKey = () => 'lined' + out; return m; };
/* logo Naolib tracé à la plume : (X, Y) coin haut gauche des lettres basses, s leur hauteur */
function naolib(x, X, Y, s, ink = '#1c3531', dot = '#7cc242', sub = true) {
  x.save(); x.translate(X, Y); x.scale(s, s); x.transform(1, 0, -.12, 1, .1, 0); x.lineWidth = .15; x.lineCap = x.lineJoin = 'round'; x.strokeStyle = ink; const p = f => { x.beginPath(); f(); x.stroke(); }, o = (a, b, r) => p(() => x.arc(a, b, r, 0, 7));
  p(() => { x.moveTo(-.2, .35); x.quadraticCurveTo(.12, -.15, .2, .25); x.lineTo(.06, 1); x.moveTo(.12, .62); x.bezierCurveTo(.35, -.12, .85, -.12, .74, .45); x.lineTo(.66, .8); x.quadraticCurveTo(.68, 1.05, .95, .88); }); o(1.4, .52, .42); p(() => { x.moveTo(1.86, .1); x.lineTo(1.8, .85); x.quadraticCurveTo(1.85, 1.05, 2.05, .9); }); o(2.5, .52, .42); p(() => { x.moveTo(3.28, -.62); x.lineTo(3.16, .78); x.quadraticCurveTo(3.16, 1.05, 3.42, .93); x.moveTo(3.72, .1); x.lineTo(3.66, 1); x.moveTo(4.16, -.7); x.lineTo(4.06, 1); }); o(4.5, .6, .38); p(() => { x.moveTo(.7, .02); x.bezierCurveTo(1.15, -1.05, 2.7, -1.35, 3.28, -.62); });
  x.fillStyle = dot; x.beginPath(); x.arc(3.78, -.3, .13, 0, 7); x.fill(); x.restore(); if (sub) { x.save(); x.fillStyle = ink; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.font = `600 ${s * .42}px "Avenir Next","Segoe UI",Arial`; x.fillText('Nantes Métropole Mobilités', X - s * .25, Y + s * 1.62, s * 5.3); x.restore(); }
}
/* girouette à diodes : texte composé point par point */
function ledTex(txt, cols = 150, rows = 18, ink = '#f4f8ff') {
  const t = document.createElement('canvas'); t.width = cols; t.height = rows; const q = t.getContext('2d', { willReadFrequently: true }); q.fillStyle = '#fff'; q.textAlign = 'center'; q.textBaseline = 'middle'; let s = rows; do q.font = `700 ${s -= .5}px "Arial Narrow","Avenir Next Condensed",Arial`; while (q.measureText(txt).width > cols - 4 || s > rows * .82); q.fillText(txt, cols / 2, rows / 2 + .5); const d = q.getImageData(0, 0, cols, rows).data, k = 8;
  return canvasTex(cols * k, rows * k, x => { x.fillStyle = '#07090a'; x.fillRect(0, 0, cols * k, rows * k); for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const a = d[(j * cols + i) * 4 + 3]; x.fillStyle = a > 105 ? ink : '#14181a'; x.beginPath(); x.arc((i + .5) * k, (j + .5) * k, a > 105 ? k * .46 : k * .3, 0, 7); x.fill(); } }, true, false);
}
/* Alstom Citadis X05 de Nantes (séries 400, 2024) : coque blanche, caisse vert foncé, phares hexagonaux, intérieur bois et cuivre.
   Cotes et couleurs relevées sur photographies */
G.tramCar = (() => {
  const N = 5, LAST = N - 1, GNX = '#1f403b', W = [.87, .89, .88], GN = [.021, .068, .058], BK = [.02, .022, .024], GY = [.5, .52, .53], DG = [.05, .062, .072], FL = [.36, .25, .165], WD = [.64, .44, .27], NV = [.012, .017, .028], CU = [.5, .13, .045], SL = [.62, .64, .66], XN = 3.4, YB = .28, YT = 3.16, cache = {}; let M = null;
  const DOOR = [[-2.1, -.8], [.8, 2.1]], fr = y => 4.32 - Math.max(0, y - 1.2) * .27 - Math.max(0, .9 - y) * .12, SX = [2.15, XN], SY = [YB, 2.75];
  /* trois modèles réels : Citadis X05 (2024), Adtranz Incentro (2000), Alsthom TFS (1985) */
  const WH = [.86, .88, .87], PAL = {
    cit: { fr, ex: .5, ey: .62, low: GN, pier: BK, door: GN, seatF: WD, seatB: NV, pole: CU, no: '417' },
    inc: { fr: y => 4.3 - Math.max(0, y - 1.05) * .34 - Math.max(0, .8 - y) * .16, ex: .42, ey: .7, low: WH, pier: BK, door: WH, seatF: [.2, .21, .22], seatB: [.03, .07, .05], pole: [.78, .66, .06], no: '361' },
    tfs: { fr: y => 4.26 - Math.max(0, y - 1.15) * .1 - Math.max(0, .55 - y) * .06, ex: .2, ey: .85, low: WH, pier: WH, door: WH, line: [.22, .6, .12], seatF: [.24, .24, .25], seatB: [.06, .14, .32], pole: [.74, .64, .07], no: '323' } };
  /* face des Incentro et TFS : blanche, grand pare-brise noir, virgule verte, feux bas */
  function noseX(md, rear) {
    const w = 1024, h = 1152, Y = y => (YT - y) / (YT - YB) * h, U = u => u * w, inc = md === 'inc', g0 = inc ? .17 : .23, g1 = 1 - g0, y0 = inc ? 1.18 : 1.3, y1 = inc ? 2.92 : 2.82;
    const lights = (x, on) => { for (const u of [.31, .69]) { x.fillStyle = on ? (rear ? '#ff2016' : '#ffffff') : (rear ? '#b81c16' : '#f4f6f8'); x.beginPath(); x.roundRect(U(u) - 34, Y(.86), 68, 30, 12); x.fill(); if (!rear) { x.fillStyle = on ? '#ff9a2a' : '#e08a2a'; x.fillRect(U(u) + (u < .5 ? -52 : 40), Y(.84), 12, 22); } } };
    const map = canvasTex(w, h, x => { x.fillStyle = '#eef1f0'; x.fillRect(0, 0, w, h);
      /* virgule verte */
      x.fillStyle = '#5fb83a'; for (const sd of [0, 1]) { x.save(); if (sd) { x.translate(w, 0); x.scale(-1, 1); } x.beginPath(); if (inc) { x.moveTo(0, Y(3.1)); x.lineTo(U(.3), Y(3.1)); x.quadraticCurveTo(U(.2), Y(2.95), U(.12), Y(2.2)); x.lineTo(0, Y(1.7)); } else { x.moveTo(0, Y(.95)); x.quadraticCurveTo(U(.14), Y(1.0), U(.2), Y(2.3)); x.lineTo(U(.24), Y(2.86)); x.lineTo(U(.17), Y(2.86)); x.quadraticCurveTo(U(.1), Y(1.35), 0, Y(1.25)); } x.fill(); x.restore(); }
      x.fillStyle = '#0b0f10'; x.beginPath(); x.roundRect(U(g0), Y(y1), U(g1 - g0), Y(y0) - Y(y1), inc ? [110, 110, 40, 40] : [26, 26, 14, 14]); x.fill();
      if (!inc) { x.strokeStyle = '#2a2f31'; x.lineWidth = 10; x.beginPath(); x.moveTo(U(.5), Y(y0)); x.lineTo(U(.5), Y(y1)); x.stroke(); }
      lights(x, false); naolib(x, U(.5) - 62, Y(1.0), 28, '#1c3531', '#7cc242', false);
      x.fillStyle = '#3b4144'; x.fillRect(0, Y(inc ? .42 : .55), w, h); x.fillStyle = '#0c0e0f'; x.fillRect(0, Y(.3), w, h);
      x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.roundRect(U(g0) + 14, Y(y1) + 14, U(g1 - g0) - 28, Y(y0 + .02) - Y(y1) - 14, inc ? [96, 96, 30, 30] : [18, 18, 8, 8]); x.fill(); x.globalCompositeOperation = 'source-over'; }, true, false);
    const em = canvasTex(w, h, x => { x.fillStyle = '#000'; x.fillRect(0, 0, w, h); lights(x, true); }, true, false);
    return lined(new T3.MeshStandardMaterial({ map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: .75, alphaTest: .5, side: T3.DoubleSide, roughness: .3, metalness: .08 }));
  }
  function cabSideX(md, right) {
    const k = 560, w = (SX[1] - SX[0]) * k, h = (SY[1] - SY[0]) * k, X = v => (right ? v - SX[0] : SX[1] - v) * k, Y = y => (SY[1] - y) * k, inc = md === 'inc';
    return lined(new T3.MeshStandardMaterial({ alphaTest: .5, side: T3.DoubleSide, roughness: .3, metalness: .08, map: canvasTex(w, h, x => { x.fillStyle = '#eef1f0'; x.fillRect(0, 0, w, h);
      x.fillStyle = '#0b0e0f'; x.beginPath(); x.roundRect(X(right ? 2.2 : 3.25), Y(2.62), 1.05 * k, 1.6 * k, 20); x.fill();
      x.fillStyle = '#5fb83a'; x.beginPath(); if (inc) { x.moveTo(X(XN), Y(2.75)); x.lineTo(X(XN), Y(1.6)); x.quadraticCurveTo(X(3.2), Y(2.4), X(2.6), Y(2.75)); } else { x.moveTo(X(XN), Y(.95)); x.quadraticCurveTo(X(2.9), Y(1.0), X(2.3), Y(.93)); x.lineTo(X(2.3), Y(.99)); x.quadraticCurveTo(X(3.0), Y(1.25), X(XN), Y(1.9)); } x.fill(); if (!inc) { x.fillRect(0, Y(.99), w, .06 * k); }
      x.fillStyle = '#1c3531'; x.font = '700 58px "Avenir Next",Arial'; x.textAlign = 'center'; x.fillText(PAL[md].no, X(2.75), Y(.55)); x.fillStyle = '#3b4144'; x.fillRect(0, Y(inc ? .42 : .55), w, h); x.fillStyle = '#0c0e0f'; x.fillRect(0, Y(.35), w, 60);
      x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.roundRect(X(right ? 2.2 : 3.25) + 16, Y(2.62) + 16, 1.05 * k - 32, 1.6 * k - 32, 12); x.fill(); }, true, false) }));
  }
  /* face avant ou arrière dépliée : largeur = pourtour du nez, pare-brise découpé */
  function nose(rear) {
    const w = 1024, h = 1152, Y = y => (YT - y) / (YT - YB) * h, A = .212, B = .788, shape = x => { x.beginPath(); x.moveTo(A * w, Y(YB)); x.lineTo(A * w, Y(2.62)); x.bezierCurveTo(A * w, Y(2.98), (A + .05) * w, Y(3.04), .36 * w, Y(3.06)); x.lineTo(.64 * w, Y(3.06)); x.bezierCurveTo((B - .05) * w, Y(3.04), B * w, Y(2.98), B * w, Y(2.62)); x.lineTo(B * w, Y(YB)); }, hex = (x, f) => { let j = 0; for (let y = .815; y < 1.2; y += .062, j++) for (let i = -9; i <= 9; i++) { const u = (i + (j % 2 ? .5 : 0)) / 9.4, a = Math.abs(u); if (a > .97) continue; const r = 13.5 * (a > .45 ? 1 : .4 + a * 1.1), X = (.5 + u * .27) * w, Z = Y(y); f(a); x.beginPath(); for (let k = 0; k < 6; k++) x.lineTo(X + r * .72 * Math.cos(k * 1.0472 + .5236), Z + r * Math.sin(k * 1.0472 + .5236)); x.fill(); } }, arc = x => { x.save(); shape(x); x.clip(); x.beginPath(); x.moveTo(A * w, Y(2.62)); x.bezierCurveTo(A * w, Y(2.98), (A + .05) * w, Y(3.04), .36 * w, Y(3.06)); x.lineTo(.64 * w, Y(3.06)); x.bezierCurveTo((B - .05) * w, Y(3.04), B * w, Y(2.98), B * w, Y(2.62)); x.lineWidth = 34; x.strokeStyle = '#7fe3a0'; x.stroke(); x.restore(); };
    const map = canvasTex(w, h, x => { x.fillStyle = '#eef1f0'; x.fillRect(0, 0, w, h); x.strokeStyle = 'rgba(0,0,0,.35)'; x.lineWidth = 3; x.strokeRect(.06 * w, -9, .88 * w, h + 20); shape(x); x.fillStyle = '#0b0f10'; x.fill(); arc(x); x.save(); shape(x); x.clip(); x.fillStyle = GNX; x.fillRect(0, Y(1.29), w, 34); x.fillRect(0, Y(.78), w, h); x.fillStyle = 'rgba(255,255,255,.08)'; x.fillRect(0, Y(.72), w, 10); x.strokeStyle = 'rgba(0,0,0,.5)'; x.lineWidth = 3; x.beginPath(); x.moveTo(0, Y(.6)); x.lineTo(w, Y(.6)); x.stroke(); x.restore(); hex(x, a => { x.fillStyle = rear ? '#d42a22' : a > .45 ? '#ffffff' : '#dfe6ee'; }); x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.roundRect((A + .014) * w, Y(2.84), (B - A - .028) * w, Y(1.31) - Y(2.84), [70, 70, 26, 26]); x.fill(); x.globalCompositeOperation = 'source-over'; x.fillStyle = '#0c0e0f'; x.fillRect(0, Y(.37), w, h); }, true, false);
    const em = canvasTex(w, h, x => { x.fillStyle = '#000'; x.fillRect(0, 0, w, h); arc(x); hex(x, a => { x.fillStyle = rear ? '#ff1c14' : a > .45 ? '#ffffff' : '#9aa6b5'; }); }, true, false);
    return lined(new T3.MeshStandardMaterial({ map, emissiveMap: em, emissive: 0xffffff, emissiveIntensity: .75, alphaTest: .5, side: T3.DoubleSide, roughness: .28, metalness: .15 }));
  }
  /* flanc de cabine : bord blanc incliné, vitre latérale, logo et numéro */
  function cabSide(right) {
    const k = 560, w = (SX[1] - SX[0]) * k, h = (SY[1] - SY[0]) * k, X = v => (right ? v - SX[0] : SX[1] - v) * k, Y = y => (SY[1] - y) * k, poly = (x, P) => { x.beginPath(); for (const [a, b] of P) x.lineTo(X(a), Y(b)); x.closePath(); };
    return lined(new T3.MeshStandardMaterial({ alphaTest: .5, side: T3.DoubleSide, roughness: .28, metalness: .15, map: canvasTex(w, h, x => { x.fillStyle = GNX; x.fillRect(0, 0, w, h); poly(x, [[2.66, YB], [2.2, 2.75], [XN + .1, 2.8], [XN + .1, YB]]); x.fillStyle = '#eef1f0'; x.fill(); x.strokeStyle = 'rgba(0,0,0,.4)'; x.lineWidth = 3; x.stroke(); const V = [[2.7, 1.42], [2.37, 2.66], [3.04, 2.66], [3.3, 1.42]]; poly(x, V); x.lineJoin = 'round'; x.lineWidth = 44; x.strokeStyle = '#0b0e0f'; x.stroke(); x.globalCompositeOperation = 'destination-out'; x.fill(); x.globalCompositeOperation = 'source-over'; naolib(x, right ? X(2.74) : X(3.37), Y(1.08), 60); x.fillStyle = '#1c3531'; x.font = '700 62px "Avenir Next",Arial'; x.textAlign = 'center'; x.fillText('417', X(3.2), Y(.42)); x.fillStyle = '#0c0e0f'; x.fillRect(0, Y(.35), w, 60); }, true, false) }));
  }
  const MM = {};
  function mats(md = 'cit') {
    if (MM[md]) return MM[md]; const S = o => new T3.MeshStandardMaterial(Object.assign({ vertexColors: true, side: T3.DoubleSide }, o));
    if (!M) M = { shell: S({ roughness: .3, metalness: .12 }), inner: litByColor(S({ roughness: .6, metalness: .05, emissive: 0xfff0d8, emissiveIntensity: 0 })), strip: new T3.MeshBasicMaterial({ color: 0xfff6e6, toneMapped: false }) };
    return MM[md] = md === 'cit' ? Object.assign({}, M, { paint: S({ roughness: .2, metalness: .45 }), nF: nose(false), nR: nose(true), sR: cabSide(true), sL: cabSide(false) }) : Object.assign({}, M, { paint: S({ roughness: .32, metalness: .08 }), nF: noseX(md, false), nR: noseX(md, true), sR: cabSideX(md, true), sL: cabSideX(md, false) });
  }
  const type = k => k === 0 || k === LAST ? 'c' : k % 2 ? 'w' : 'd';
  /* c : motrice avec cabine ; w : caisse à grandes baies ; d : caisse à portes */
  function parts(k, md = 'cit') {
    const ty = type(k), cab = ty === 'c', C = PAL[md], fr = C.fr, key = md + ty; if (cache[key]) return cache[key]; const S = new Geo(), P = new Geo(), I = new Geo(), GL = new Geo(), ST = new Geo(), NO = new Geo(), bx = (g, x0, x1, y0, y1, z0, z1, c) => g.add(BOX, M4((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0, 0, 0, x1 - x0, y1 - y0, z1 - z0), c), rod = (g, x, y0, y1, z, r, c) => g.add(new T3.CylinderGeometry(r, r, y1 - y0, 10), M4(x, (y0 + y1) / 2, z), c), xa = -4.3, xb = cab ? SX[0] : 4.3, D = ty === 'w' ? [] : DOOR;
    const OP = cab ? [[-4.1, -2.25], DOOR[0], [-.66, .66], DOOR[1]] : ty === 'd' ? [[-4.1, -2.25], DOOR[0], [-.66, .66], DOOR[1], [2.25, 4.1]] : [[-4, -1.5], [-1.36, 1.36], [1.5, 4]];
    for (const s of [-1, 1]) {
      const Z = (a, b) => s > 0 ? [a, b] : [-b, -a], O = Z(1.17, 1.2), L = Z(1.14, 1.17); let x = xa; for (const d of [...D, [xb, xb]]) { bx(P, x, d[0], YB, 1.02, ...O, C.low); if (C.line) bx(P, x, d[0], .93, .99, ...Z(1.2, 1.205), C.line); bx(I, x, d[0], .38, 1.02, ...L, GY); bx(I, x, d[0], YB - .02, .36, ...Z(1.2, 1.204), BK); x = d[1]; }
      bx(P, xa, xb, 2.62, 2.76, ...O, C.low); bx(I, xa, xb, 2.6, 3.0, ...L, GY); x = xa; for (const [a, b] of [...OP, [xb, xb]]) { if (a > x) { bx(I, x, a, 1.02, 2.62, ...O, C.pier); bx(I, x, a, 1.02, 2.62, ...L, GY); } x = b; }
      for (const [a, b] of OP) { const d = D.some(q => q[0] === a), y0 = d ? .4 : 1.02; GL.add(new T3.PlaneGeometry(b - a, 2.62 - y0), M4((a + b) / 2, (y0 + 2.62) / 2, s * 1.178)); if (!d) { bx(I, a, b, 2.2, 2.215, ...O, BK); continue; } const m = (a + b) / 2, F = Z(1.15, 1.196); for (const [p, q] of [[a, a + .06], [m - .05, m - .008], [m + .008, m + .05], [b - .06, b]]) bx(P, p, q, .38, 2.62, ...F, C.door); bx(P, a, b, .34, .46, ...F, C.door); bx(P, a, b, 2.5, 2.62, ...F, C.door); for (const q of [-.1, .1]) bx(P, m + q - .012, m + q + .012, 1, 1.7, ...Z(1.1, 1.125), SL); bx(I, a, b, .395, .405, ...Z(.98, 1.14), [.75, .6, .05]); }
    }
    /* toit arrondi et carénage */
    { const q = [[1.2, 2.75], [1.2, 2.86], [1.16, 2.99], [1.06, 3.09], [.9, 3.15], [.6, 3.17], [0, 3.175]], L = [...q, ...q.slice(0, -1).reverse().map(([a, b]) => [-a, b])], x1 = cab ? XN : 4.3, o = S.count; L.forEach(([z, y], i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), ny = -(b[0] - a[0]) / l, nz = (b[1] - a[1]) / l; for (const x of [xa, x1]) S.v(x, y, z, 0, ny, nz, 0, 0, W); }); for (let i = 0; i < L.length - 1; i++) { const a = o + i * 2; S.quad(a, a + 1, a + 3, a + 2); } bx(S, xa + .25, cab ? 1.9 : 4.05, 3.15, 3.36, -.82, .82, [.78, .8, .8]); bx(I, xa + .6, cab ? 1.5 : 3.7, 3.36, 3.4, -.5, .5, DG); }
    const xe = cab ? 4.05 : 4.3; bx(I, xa, cab ? 3.35 : xe, .34, .4, -1.14, 1.14, FL); if (cab) bx(I, 3.35, 4, .34, .4, -.8, .8, FL); bx(I, -3.4, 3.2, .1, .34, -1, 1, BK); bx(I, xa, cab ? 3.3 : 4.3, 2.98, 3, -1.14, 1.14, [.72, .73, .72]); for (const z of [-.8, .8]) { bx(ST, xa + .2, (cab ? 2.35 : 4.3) - .2, 2.955, 2.978, z - .05, z + .05); bx(I, xa, cab ? 2.38 : 4.3, 2.86, 2.98, z * 1.3 - .09, z * 1.3 + .09, BK); }
    /* soufflets */
    for (const e of cab ? [-1] : [-1, 1]) { const a = e * 4.3, p = Math.min(a, a + e * .24), q = Math.max(a, a + e * .24), u = e < 0 ? a : a - .06, v = e < 0 ? a + .06 : a; for (let i = 0; i < 3; i++) { const b = p + (q - p) * (i + .5) / 3; for (const s of [-1, 1]) bx(I, b - .025, b + .025, .34, 2.95, s * 1.02 - .06, s * 1.02 + .06, BK); bx(I, b - .025, b + .025, 2.85, 3, -1.05, 1.05, BK); } for (const s of [-1, 1]) { bx(I, p, q, .34, 2.9, s * .98 - .02, s * .98 + .02, DG); bx(I, u, v, .4, 2.98, s > 0 ? .8 : -1.14, s > 0 ? 1.14 : -.8, GY); bx(I, u - .004, v + .004, .4, 2.6, s > 0 ? .77 : -.81, s > 0 ? .81 : -.77, BK); } bx(I, p, q, .33, .4, -1, 1, DG); bx(I, u, v, 2.55, 2.98, -.8, .8, GY); bx(I, u - .004, v + .004, 2.52, 2.56, -.81, .81, BK); }
    /* sièges en bois, dossiers bleu nuit, barres cuivre */
    const seats = [], XS = cab ? [-3.62, -2.78, -.45, .4] : ty === 'd' ? [-3.62, -2.78, -.45, .4, 2.78, 3.62] : [-3.55, -2.7, -1.85, -1, -.15, .7, 1.55, 2.4, 3.25]; for (const x of XS) for (const s of [-1, 1]) { const c = s * .725; bx(I, x - .24, x + .2, .4, .76, c - .4, c + .4, DG); bx(I, x - .26, x + .24, .76, .815, c - .44, c + .44, C.seatF); I.add(BOX, M4(x - .25, 1.19, c, 0, 0, .09, .05, .78, .88), C.seatF); for (const z of [.5, .95]) { seats.push([x, s * z]); bx(I, x - .2, x + .2, .81, .84, s * z - .19, s * z + .19, C.seatB); I.add(BOX, M4(x - .25, 1.22, s * z, 0, 0, .09, .07, .58, .37), C.seatB); } if (x > -3.6) { const q = s * .285, X = x - .27; rod(P, X, 1.5, 2.95, q, .016, SL); rod(P, X, 1.55, 2.1, q, .021, C.pole); } }
    for (const [a, b] of D) for (const x of [a - .1, b + .1]) for (const z of [-.8, .8]) if (x < xb) { rod(P, x, .4, 2.95, z, .017, SL); rod(P, x, .95, 1.85, z, .023, C.pole); } const xt = cab ? 2.3 : 4.2; for (const z of [-.36, .36]) P.add(new T3.CylinderGeometry(.015, .015, xt + 4.2, 8), M4((xt - 4.2) / 2, 2.4, z, 0, 0, Math.PI / 2), SL); for (let x = -3.9; x < xt; x += .85) for (const z of [-.36, .36]) { bx(I, x - .012, x + .012, 2.2, 2.42, z - .018, z + .018, NV); I.add(new T3.TorusGeometry(.055, .012, 6, 12), M4(x, 2.15, z), CU); }
    if (cab) {
      /* nez : le pourtour est déplié sur la texture, proportionnellement à sa longueur */
      const n = 36, YS = [YB, .5, .78, 1, 1.2, 1.31, 1.6, 2, 2.4, 2.7, 2.86, 2.96, 3.05, 3.12, YT], row = y => { const r = y > 2.86 ? .3 * (1 - Math.sqrt(Math.max(0, 1 - ((y - 2.86) / .31) ** 2))) : 0, Q = []; for (let i = 0; i <= n; i++) { const t = (i / n - .5) * Math.PI, c = Math.abs(Math.cos(t)) ** C.ex, s = Math.sign(Math.sin(t)) * Math.abs(Math.sin(t)) ** C.ey; Q.push([XN + (fr(y) - r * .8 - XN) * c, s * (1.2 - r), Math.cos(t), Math.sin(t)]); } const l = [0]; for (let i = 1; i <= n; i++) l.push(l[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1])); return Q.map((q, i) => [...q, l[i] / l[n]]); };
      YS.forEach((y, j) => { for (const [x, z, nx, nz, u] of row(y)) { const ny = y > 2.86 ? (y - 2.8) * 2 : y > 1.2 ? .26 : -.05, q = Math.hypot(1, ny); NO.v(x, y, z, nx / q, ny / q, nz / q, 1 - u, (y - YB) / (YT - YB)); } if (j) for (let i = 0; i < n; i++) { const a = (j - 1) * (n + 1) + i; NO.quad(a, a + n + 1, a + n + 2, a + 1); } });
      { const R = row(YT), o = S.count; S.v(XN, 3.175, 0, 0, 1, 0, 0, 0, W); R.forEach(([x, z], i) => { S.v(x, YT, z, 0, 1, 0, 0, 0, W); if (i) S.i.push(o, o + i, o + i + 1); }); }
      { const o = GL.count, A = row(1.28), B = row(2.88), e = .02; for (let i = 3; i <= n - 3; i++) { GL.v(A[i][0] - e, 1.28, A[i][1] * .985, A[i][2], .26, A[i][3]); GL.v(B[i][0] - e, 2.88, B[i][1] * .985, B[i][2], .26, B[i][3]); if (i > 3) { const a = o + (i - 4) * 2; GL.quad(a, a + 1, a + 3, a + 2); } } }
      for (const s of [-1, 1]) GL.add(new T3.PlaneGeometry(1.1, 1.36), M4(2.83, 2.04, s * 1.178)); { const A = [4.36, 1.36, .1], B = [4.1, 2.35, -.45]; for (const q of [0, .06]) I.add(BOX, M4((A[0] + B[0]) / 2 + .05, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2 + q, -.5, 0, .26, .015, 1.1, .014), BK); } bx(I, 3.3, 4.2, .2, .34, -1, 1, BK);
      /* cabine et pupitre */
      bx(I, 2.36, 2.42, .4, 1.3, -1.14, 1.14, GY); bx(I, 2.36, 2.42, 2.5, 2.98, -1.14, 1.14, GY); for (const z of [-1.1, -.35, .35, 1.1]) bx(I, 2.36, 2.42, 1.3, 2.5, z - .03, z + .03, BK); bx(I, 3.62, 4.05, .4, 1.22, -.8, .8, DG); I.add(BOX, M4(3.74, 1.28, 0, 0, 0, .35, .3, .05, 1.3), BK); bx(I, 2.74, 3.16, .78, .88, -.24, .24, NV); I.add(BOX, M4(2.72, 1.32, 0, 0, 0, .12, .1, .95, .44), NV); bx(I, 2.85, 3, .4, .78, -.1, .1, DG);
    }
    if (k === 2) { const arm = (a, b, z, w) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); I.add(BOX, M4((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z, 0, 0, Math.atan2(b[1] - a[1], b[0] - a[0]), l, w, w), DG); }; bx(I, -.8, .8, 3.4, 3.5, -.5, .5, DG); for (const z of [-.32, .32]) { arm([.6, 3.5], [-.75, 4.35], z, .05); arm([-.75, 4.35], [.45, 5.35], z * .8, .035); } for (const x of [.3, .6]) bx(I, x - .02, x + .02, 5.35, 5.39, -.8, .8, BK); }
    return cache[key] = { S: S.build(), P: P.build(), I: I.build(), GL: GL.build(), ST: ST.build(), NO: cab ? NO.build() : null, seats };
  }
  const TSIT = { s: [2.95, .85], p: [3.4, .52], t: [3.5, 1.26, .25], ln: .08 };
  function seg(k, led, md = 'cit') {
    const m = mats(md), p = parts(k, md), fr = PAL[md].fr, MT = G.cars.MT, g = new T3.Group(), b = new T3.Group(); g.add(b); if (k === LAST) b.rotation.y = Math.PI; const add = (ge, mt, ro = 10, sh = true) => { const q = new T3.Mesh(ge, mt); q.castShadow = sh; q.receiveShadow = true; q.renderOrder = ro; b.add(q); return q; };
    add(p.S, m.shell); add(p.P, m.paint); add(p.I, m.inner); add(p.ST, m.strip, 10, false);
    if (p.NO) { add(p.NO, k ? m.nR : m.nF); for (const s of [1, -1]) { const q = add(new T3.PlaneGeometry(SX[1] - SX[0], SY[1] - SY[0]), s > 0 ? m.sR : m.sL); q.position.set((SX[0] + SX[1]) / 2, (SY[0] + SY[1]) / 2, s * 1.2); if (s < 0) q.rotation.y = Math.PI; } const q = add(new T3.PlaneGeometry(1.5, .18), led, 12, false); q.position.set(fr(2.66) - .07, 2.66, 0); q.rotation.set(0, Math.PI / 2, 0); q.rotateX(-.26); }
    const glass = add(p.GL, MT.glass, 20, false); return { g, glass };
  }
  /* stations desservies par une voie, dans l'ordre */
  function stations(l) { if (l.st) return l.st; const L = [], P = l.p; for (const [X, Z, n] of G.map.D.stops) { const x = X / 10, z = Z / 10; let b = 1.6, s = -1; for (let i = 1; i < P.length; i++) { if (Math.min(Math.abs(P[i][0] - x), Math.abs(P[i - 1][0] - x)) > 150) continue; const q = segPt(x, z, P[i - 1][0], P[i - 1][1], P[i][0], P[i][1]), d = Math.hypot(q[0] - x, q[1] - z); if (d < b) { b = d; s = l.s[i - 1] + Math.hypot(q[0] - P[i - 1][0], q[1] - P[i - 1][1]); } } if (s >= 0) L.push({ s, n }); } L.sort((a, b) => a.s - b.s); return l.st = L.filter((q, i) => !i || q.n !== L[i - 1].n); }
  /* numéro de ligne et terminus réels, d'après les stations parcourues */
  function route(l) { const S = stations(l), has = n => S.some(q => q.n === n), at = n => S.findIndex(q => q.n === n), up = (a, b) => at(a) < at(b); l.no = has('Gare Maritime') || has('Manufacture') ? 1 : has('Longchamp') ? 3 : 2; l.to = l.no === 1 ? up('Commerce', 'Bouffay') ? 'Beaujoire' : 'François Mitterrand' : l.no === 3 ? up('Commerce', 'Bretagne') ? 'Marcel Paul' : 'Neustrie' : up('Commerce', '50 Otages') ? 'Orvault Grand Val' : 'Gare de Pont Rousseau'; }
  /* rames réellement affectées en 2026 : Citadis sur la 1 (et depuis septembre sur la 3), jamais sur la 2 ; TFS et Incentro sur la 2 et la 3 */
  const FLEET = { 1: ['cit', 'cit', 'inc', 'cit'], 2: ['tfs', 'inc', 'tfs', 'inc'], 3: ['inc', 'tfs', 'cit', 'tfs'] };
  function train(l, cnt) { route(l); const q = cnt ? (cnt[l.no] = (cnt[l.no] || 0) + 1) - 1 : 0, md = (FLEET[l.no] || FLEET[2])[q % 4]; const led = l.led = l.led || new T3.MeshBasicMaterial({ toneMapped: false, map: ledTex(`${l.no}  ${l.to.toUpperCase()}`) }); const S = [...Array(N).keys()].map(k => seg(k, led, md)), d = S[0].driver = G.people.person(S[0].g, {}, 0, G.traffic.looks[2]); for (let i = 0; i < 20; i++) G.people.pose(d, 0, 0, 0, 0, .05, { ride: TSIT, look: 0 }); S.md = md; return S; }
  return { train, stations, FLEET, seats: k => parts(k).seats, TSIT, mats, N, LAST, doors: k => type(k) !== 'w' };
})();

G.ride = (() => {
  const SEAT = { s: [0, .84], p: [.4, .5], t: [.38, 1.14, .2], ln: .06 }, FY = .41, BDO = [4.9, .52, -4.4], TDO = [-1.45, 1.45], FAR = { x: 1e7, z: 1e7, h: 0, vx: 0, vy: 0, kmh: 0, c: { L: 1, W: 1 } }; let folk = null, lit = null, gl = [], busS = null;
  const spd = R => R.o.v, frame = (R, seg = R.seg) => { const o = R.o; return R.k === 'bus' ? [o.x, o.z, o.h + (o.kr || 0)] : [o.segs[seg].x, o.segs[seg].z, o.segs[seg].h]; }, wld = (f, u, w) => [f[0] + Math.cos(f[2]) * u - Math.sin(f[2]) * w, f[1] + Math.sin(f[2]) * u + Math.cos(f[2]) * w], box = (R, seg = R.seg) => R.k === 'bus' ? R.o.m.body : R.o.segs[seg].g;
  function seats(R, seg) {
    if (R.k === 'bus') { if (!busS) { busS = []; for (let x = -5.2; x < 3.4; x += .82) for (const z of [-1, -.52, .52, 1]) if (!(z > 0 && [[4.3, 5.55], [-.15, 1.2], [-5.05, -3.75]].some(([a, b]) => x > a - .35 && x < b + .35))) busS.push([x, z, 0]); } return busS; }
    return G.tramCar.seats(seg).map(([x, z]) => seg === G.tramCar.LAST ? [-x, -z, Math.PI] : [x, z, 0]);
  }
  const doors = R => R.k === 'bus' ? BDO.map(u => [0, u, 1.75]) : [0, 2, 4].flatMap(s => TDO.flatMap(u => [[s, u, 1.65], [s, u, -1.65]]));
  /* endroits où l'on peut se tenir debout */
  const ok = (R, u, w) => { if (R.k === 'bus') return u > -5.2 && u < 4.15 && Math.abs(w) < .17 || u > -5 && u < -3.8 && w > 0 && w < .95 || u > -.1 && u < 1.15 && w > 0 && w < .95 || u > 3.3 && u < 5.3 && w > -.15 && w < .95; const s = R.seg === 0 ? 1 : R.seg === G.tramCar.LAST ? -1 : 0; if (s > 0 && u > 2.1 || s < 0 && u < -2.1) return false; return Math.abs(w) < .17 || G.tramCar.doors(R.seg) && Math.min(Math.abs(u - 1.45), Math.abs(u + 1.45)) < .55 && Math.abs(w) < .9; };
  /* véhicule le plus proche où l'on peut monter */
  function find() {
    const F = G.foot; let b = null, bd = 2.3; const t = (k, o) => { const R = { k, o, seg: 0 }; for (const [s, u, w] of doors(R)) { if (k === 'tram' && o.segs[s].x > 1e5) continue; const p = wld(frame(R, s), u, w), d = Math.hypot(p[0] - F.x, p[1] - F.z); if (d < bd) { bd = d; b = { k, o, seg: s, u, w }; } } };
    for (const c of G.traffic.cars) if (c.on && c.c.bus && !(c.hit > 0) && Math.hypot(c.x - F.x, c.z - F.z) < 10) t('bus', c); for (const T of G.traffic.trams) if (T.near && !T.pl && T.segs[0].x < 1e5 && T.s < T.l.L - 60) t('tram', T); return b;
  }
  const open = R => Math.abs(R.o.v) < .5;
  /* bus qui arrive et à qui l'on peut faire signe */
  function coming() { const F = G.foot; let b = null, bd = 75; for (const c of G.traffic.cars) { if (!c.on || !c.c.bus || c.call > 0 || c.hit > 0) continue; const dx = F.x - c.x, dz = F.z - c.z, f = dx * Math.cos(c.h) + dz * Math.sin(c.h), l = Math.abs(-dx * Math.sin(c.h) + dz * Math.cos(c.h)), d = Math.hypot(dx, dz); if (f > 7 && l < 16 && d < bd) { bd = d; b = c; } } return b; }
  const line = c => G.bus.LINES[c.m.line];
  function key() {
    const g = GAME, F = G.foot; if (!g.free) return; if (F.ride) return off(); if (!F.on || F.in || F.busy > 0 || F.down > 0) return; const R = find();
    if (R && open(R)) { if (G.police.stars) return UI.toast('Le conducteur refuse', 'Vous êtes recherché par la police', 2); return board(R); }
    if (R) return UI.toast('Attendez l’arrêt complet', '', 1.5); const c = coming(); if (c) { c.call = 30; UI.toast('Le bus s’arrête pour vous', `Ligne ${line(c)[0]}, direction ${line(c)[1]}`, 2.5); return; }
    UI.toast('Aucun bus ou tram ici', 'Points verts sur la carte : bus, trams et stations', 2.8);
  }
  function hold(R) { const o = R.o; if (R.k === 'bus') { if (o.arr < 0) o.arr = Math.max(o.arr, -7.5); } else o.wait = Math.max(o.wait, 3.5); }
  function board(R) { const F = G.foot, p = wld(frame(R), R.u, R.w * .85); Object.assign(R, { t: 0, x: F.x, z: F.z, to: p, on: false, ask: false, h0: frame(R)[2] }); hold(R); F.ride = R; F.vx = F.pt = 0; F.jy = 0; F.kx = F.kz = 0; }
  function near(R, u, w) { const S = seats(R, R.seg).filter(s => !(R.used || []).some(q => q[0] === R.seg && q[1] === s)); let b = null, bd = 1e9; for (const s of S) { const d = Math.hypot(s[0] - u, (s[1] - w) * .6) - (Math.abs(s[1]) > .8 ? .5 : 0) + (R.k === 'bus' && s[1] < 0 ? 1.5 : 0); if (d < bd) { bd = d; b = s; } } return b; }
  function attach(R) {
    const g = GAME, F = G.foot; R.on = true; people(R); const s = near(R, R.u, 0); R.seat = s; R.u = s[0]; R.w = s[1]; box(R).add(F.m.g); F.helm.visible = false; const h = frame(R)[2]; R.h0 = h; F.yaw = h + s[2]; F.pit = 0; R.cam = g.cam; g.setCam(2); G.audio.blip(1250, .09, .08, 'sine'); setTimeout(() => G.audio.blip(1650, .12, .08, 'sine'), 110);
    if (R.k === 'bus') { const l = line(R.o); UI.toast('Ticket validé', `Bus ${l[0]}, direction ${l[1]}`, 3); } else UI.toast('Ticket validé', `Tram ligne ${R.o.l.no}, direction ${R.o.l.to}`, 3); R.stn = null;
  }
  /* autres voyageurs, assis à des places différentes */
  function people(R) {
    if (!folk) { const L = G.traffic.looks; folk = []; for (let i = 0; i < 9; i++) folk.push(G.people.person(GAME.scene, {}, 0, L[(i * 5 + 1) % L.length])); } R.used = []; folk.forEach((m, i) => { const seg = R.k === 'bus' ? 0 : i < 4 ? R.seg : (R.seg + 1 + i % 4) % G.tramCar.N, S = seats(R, seg).filter(s => !R.used.some(q => q[0] === seg && q[1] === s)), s = S[Math.random() * S.length | 0]; R.used.push([seg, s]); box(R, seg).add(m.g); m.f = 0; m.cur.fill(0); for (let k = 0; k < 15; k++) G.people.pose(m, s[0], s[1], -s[2], 0, .06, { ride: SEAT, look: 0 }); });
  }
  function detach() { const F = G.foot; if (!F.ride) return; F.ride = null; GAME.scene.add(F.m.g); if (folk) for (const m of folk) { G.people.show(m, false); GAME.scene.add(m.g); } glass(); }
  /* descendre : tout de suite à l'arrêt, sinon l'arrêt est demandé */
  function off(force) {
    const g = GAME, F = G.foot, R = F.ride; if (!R || !R.on) return; if (!force && !open(R)) { R.ask = !R.ask; G.audio.blip(R.ask ? 950 : 500, .25, .08, 'sine'); if (R.ask && R.k === 'bus' && !R.o.bl && !(R.o.arr < 1.5)) R.o.arr = 1.5; const n = next(R); return UI.toast(R.ask ? 'Arrêt demandé' : 'Demande annulée', R.ask ? n ? `Vous descendrez à ${n.n}` : R.k === 'bus' ? 'Vous descendrez dès que le bus s’arrête' : 'Vous descendrez à la prochaine station' : '', 2.2); }
    const me = [F.x, F.z], W = G.world, L = []; for (const [s, u, w] of doors(R).concat(R.k === 'bus' ? [[0, 4.9, -1.75], [0, 0, -1.75]] : [])) { const f = frame(R, s); if (f[0] > 1e5) continue; const p = wld(f, u, w); L.push({ x: p[0], z: p[1], a: f[2] + (w > 0 ? 1.571 : -1.571), d: Math.hypot(p[0] - me[0], p[1] - me[1]) + (w < 0 ? 4 : 0) }); } L.sort((a, b) => a.d - b.d);
    let q = null; for (const c of L) { const o = { x: c.x, z: c.z }; F.solid(o, .3); if (Math.hypot(o.x - c.x, o.z - c.z) < .45 && W.inside(o.x, o.z, 2) > .25 && !W.deep(o.x, o.z, 2.2)) { q = Object.assign(c, o); break; } } if (!q) { if (!force) return UI.toast('Pas la place de descendre ici', '', 1.6); q = L[0]; F.solid(q, .3); }
    hold(R); const cam = g.cam === 2 || g.cam === 3 ? R.cam : g.cam; detach(); Object.assign(F, { x: q.x, z: q.z, h: q.a, yaw: q.a, pit: 0, vx: 0, kx: 0, kz: 0, busy: .25 }); g.setCam(cam); G.audio.blip(120, .12, .2, 'sine');
  }
  function next(R) { if (R.k !== 'tram') { const b = R.o; return b.bl ? b.bl.l.stops[b.si + (b.arr < 0 && b.atSt ? 1 : 0)] || null : null; } const T = R.o; return G.tramCar.stations(T.l).find(s => T.wait > 0 ? s.s > T.s + 22 : s.s + 4.5 > Math.max(T.s, T.skip || 0)) || null; }
  function at(R) { const T = R.o; if (R.k !== 'tram') return T.bl && T.arr < 0 && T.atSt ? T.bl.l.stops[T.si] || null : null; return T.wait > 0 ? G.tramCar.stations(T.l).find(s => Math.abs(s.s - T.s) < 26) || null : null; }
  function seat() { const R = G.foot.ride; if (!R || !R.on) return; if (R.seat) { const h = frame(R)[2]; R.w = 0; R.seat = null; G.foot.h = h; return; } const s = near(R, R.u, R.w); if (s && Math.hypot(s[0] - R.u, s[1] - R.w) < 1.6) { R.seat = s; R.u = s[0]; R.w = s[1]; } else UI.toast('Pas de siège libre à côté', '', 1.3); }
  function update(dt) {
    const g = GAME, F = G.foot, R = F.ride, o = R.o, K = g.keys; if (F.busy > 0) F.busy -= dt;
    if (!R.on) { R.t += dt; hold(R); const k = Math.min(1, R.t / .4), p = wld(frame(R), R.u, R.w * .85); F.x = lerp(R.x, p[0], k); F.z = lerp(R.z, p[1], k); F.h = Math.atan2(p[1] - R.z, p[0] - R.x); if (R.k === 'bus' && !o.on) { F.ride = null; return; } F.pose(F.m, F.x, F.z, F.h, 2, dt, {}); if (k >= 1) attach(R); return; }
    if (R.k === 'bus' && !o.on) { off(true); return UI.toast('Terminus', 'Tout le monde descend', 2.5); } if (R.k === 'tram' && (o.s > o.l.L - 16 || o.pl)) { o.v = 0; o.wait = 8; off(true); return UI.toast('Terminus', 'Tout le monde descend', 2.5); }
    let fr = frame(R); F.yaw += wrapA(fr[2] - R.h0); R.h0 = fr[2]; let f = (K.KeyW || K.ArrowUp ? 1 : 0) - (K.KeyS || K.ArrowDown ? 1 : 0), s = (K.KeyD || K.ArrowRight ? 1 : 0) - (K.KeyA || K.ArrowLeft ? 1 : 0); if (g.state !== 'play') f = s = 0; let v = 0;
    if (s && !document.pointerLockElement && !(g.lookT > 0) && f >= 0) F.yaw += s * dt * 2; if (R.seat && f) seat();
    if (!R.seat && (f || s)) { v = 2.1; const a = F.yaw - fr[2] + Math.atan2(s, f), du = Math.cos(a) * v * dt, dw = Math.sin(a) * v * dt, u0 = R.u, w0 = R.w; if (ok(R, u0 + du, w0 + dw)) { R.u += du; R.w += dw; } else if (ok(R, u0 + du, w0)) { R.u += du; R.w = w0; if (Math.abs(R.w) < .9) R.w *= 1 - Math.min(1, dt * 4); } else if (ok(R, u0 + du, w0 * .9)) { R.u += du * .5; R.w = w0 * .9; } else if (ok(R, u0, w0 + dw)) R.w += dw; else if (Math.abs(w0) > .16) R.w *= 1 - Math.min(1, dt * 3); F.h = F.yaw + Math.atan2(s, f);
      if (R.k === 'tram') { const n = R.u > 4.5 ? -1 : R.u < -4.5 ? 1 : 0; if (n && o.segs[R.seg + n]) { R.seg += n; R.u += n * 9; box(R).add(F.m.g); fr = frame(R); R.h0 = fr[2]; } } }
    place(R); if (R.seat) F.h = fr[2] + R.seat[2]; F.vx = 0; const nh = g.cam >= 2; if (R.seat) F.pose(F.m, R.u, R.w, -R.seat[2] || 0, 0, dt, { ride: SEAT, look: 0, nohead: nh }); else { F.pose(F.m, R.u, R.w, F.h - fr[2], v, dt, { look: 0, nohead: nh }); F.m.g.position.y = FY; }
    if (R.k === 'tram' || o.bl) { const st = at(R), id = st ? 'a' + st.n : 'n' + (next(R)?.n || ''); if (id !== R.stn) { const n = next(R); R.stn = id; if (st) { UI.toast(st.n, n ? `Prochain${R.k === 'bus' ? ' arrêt' : 'e station'} : ${n.n}` : 'Terminus', 3.5); if (OPT.voice) G.audio.say(st.n); } else if (n && OPT.voice && o.v > 1) G.audio.say((R.k === 'bus' ? 'Prochain arrêt, ' : 'Prochaine station, ') + n.n); } }
    g.dist += Math.abs(o.v) * dt; if (R.ask && open(R) && (R.k === 'bus' ? o.arr < 0 : o.wait > 0)) off();
  }
  function place(R) { const F = G.foot; [F.x, F.z] = wld(frame(R), R.u, R.w); }
  /* vitres claires vues de l'intérieur, éclairage la nuit */
  function glass() {
    const g = GAME, F = G.foot, MT = G.cars.MT, R = F.ride && F.ride.on ? F.ride : null, inn = g.cam >= 2 || !!R && g.cam === 0, L = []; if (inn) { if (R) L.push(...(R.k === 'bus' ? [R.o.m.glass] : R.o.segs.map(s => s.glass))); else if (!F.on && g.v && g.v.tram && g.cam === 2) L.push(g.v.tram.segs[0].glass); }
    for (const m of gl) if (!L.includes(m)) m.material = MT.glass; for (const m of L) m.material = MT.glassIn; gl = L; const b = R && R.k === 'bus' && inn && G.env.night > .3 ? R.o.m.body.children[1].material : null; if (b !== lit) { if (lit) lit.emissive.setScalar(0); if (b) b.emissive.setRGB(.5, .47, .41); lit = b; } for (const T of G.traffic.trams) { const d = T.segs[0].driver; if (d && d.g.visible === !!T.pl) d.g.visible = !T.pl; }
  }
  function camera(C, cam, dt) {
    const F = G.foot, R = F.ride, H = G.relief.H, a = F.yaw, p = F.pit || 0; let fr = frame(R); if (R.on) place(R); C.up.set(0, 1, 0);
    if (cam >= 2) { const seg = cam === 3 ? 0 : R.seg, f = frame(R, seg), [u, w] = cam === 3 ? R.k === 'bus' ? [5.1, .25] : [3.45, .55] : [R.u + (R.seat ? .1 * Math.cos(R.seat[2]) : 0), R.w], [x, z] = wld(f, u, w), y = H(x, z) + (cam === 3 ? 2.05 : R.seat ? 1.66 : FY + 1.66), b = cam === 3 ? a - (R.seat ? R.seat[2] : 0) : a; C.near = .06; C.position.set(x, y, z); C.lookAt(x + Math.cos(b), y - p - .04 + G.relief.slope(x, z, Math.cos(b), Math.sin(b), 3), z + Math.sin(b)); return innerWidth / innerHeight > 1.2 ? 68 : 80; }
    /* vue poursuite à bord : la caméra suit le passager à l'intérieur du véhicule, sans sortir de la caisse */
    if (cam === 0 && R.on) { const rel = a - fr[2], U = R.k === 'bus' ? 5.5 : 4.15, cu = clamp(R.u - Math.cos(rel) * 2.3, -U, U), cw = clamp(R.w - Math.sin(rel) * 2.3, -1, 1), [x, z] = wld(fr, cu, cw), [tx, tz] = wld(fr, R.u + Math.cos(rel) * 1.4, R.w + Math.sin(rel) * 1.4), y0 = H(x, z) + FY; C.near = .05; C.position.set(x, y0 + 1.95 + p * .25, z); C.lookAt(tx, H(tx, tz) + FY + (R.seat ? .95 : 1.3) - p * 1.2, tz); return 72; }
    if (R.k === 'tram') fr = frame(R, 1); const hv = H(fr[0], fr[1]);
    if (cam === 1) { const h = fr[2]; C.up.set(Math.cos(h), 0, Math.sin(h)); C.near = 1; C.position.set(fr[0] - Math.cos(h) * 3, hv + (R.k === 'tram' ? 52 : 36), fr[1] - Math.sin(h) * 3); C.lookAt(fr[0], hv, fr[1]); return 50; }
    const D = R.k === 'tram' ? 24 : 14, W = G.world; let d = D; for (let q = 2; q < D; q += .5) if (W.inside(fr[0] - Math.cos(a) * q, fr[1] - Math.sin(a) * q, 1) < .45) { d = Math.max(2, q - .5); break; } R.cd = GAME.snap ? d : Math.min(d, (R.cd || d) + dt * 6); const x = fr[0] - Math.cos(a) * R.cd, z = fr[1] - Math.sin(a) * R.cd; C.near = .15; C.position.set(x, Math.max(H(x, z) + .6, hv + 5.4 + p * 8 + (D - R.cd) * .15), z); C.lookAt(fr[0] + Math.cos(a) * 3, hv + 1.8, fr[1] + Math.sin(a) * 3); return 60;
  }
  /* moteur du véhicule qui nous transporte */
  function sound() { const R = G.foot.ride; if (!R || !R.on) return null; const v = Math.abs(R.o.v); if (R.k === 'tram') return { v: { c: TRAMSPEC, vx: v, rpm: 0, slip: 0 }, thr: .3 }; const g = v < 1 ? 0 : v % 4.5 / 4.5; return { v: { c: BUSSPEC, vx: v, rpm: 750 + g * 1100, slip: 0 }, thr: R.o.acc > .2 ? .55 : .1 }; }
  function hint(base) {
    const F = G.foot, R = F.ride; if (R) { if (!R.on) return ''; return open(R) ? '<kbd>F</kbd>Descendre' : R.ask ? 'Arrêt demandé' : '<kbd>F</kbd>Demander l’arrêt'; } if (!F.on || F.in || F.busy > 0 || F.down > 0) return base; const q = find(), nm = o => o.k === 'bus' ? `bus ${line(o.o)[0]} → ${line(o.o)[1]}` : `tram ${o.o.l.no} → ${o.o.l.to}`; let t = ''; if (q) { if (open(q)) t = `<kbd>V</kbd>Monter dans le ${nm(q)}`; } else { const c = coming(); if (c) t = `<kbd>V</kbd>Faire signe au bus ${line(c)[0]} → ${line(c)[1]}`; } return t ? (base ? base + '<span style="margin-left:18px"></span>' : '') + t : base;
  }
  function label() { const R = G.foot.ride; if (!R || !R.on) return null; const s = at(R), n = next(R), hd = R.k === 'bus' ? `Bus ${line(R.o)[0]} → ${line(R.o)[1]}` : `Tram ${R.o.l.no} → ${R.o.l.to}`; if (R.k === 'bus' && !R.o.bl) { const r = G.map.roadAt(R.o.x, R.o.z, 20), w = r && r.I.w.nm; return hd + (w ? ', ' + w : ''); } return hd + ' · ' + (s ? (R.k === 'bus' ? 'Arrêt ' : 'Station ') + s.n : n ? (R.k === 'bus' ? 'Prochain arrêt : ' : 'Prochaine station : ') + n.n : 'Terminus'); }
  return { key, off, seat, update, camera, hint, label, sound, glass, find, coming, FAR, clear: detach, get on() { return !!(G.foot.ride && G.foot.ride.on); } };
})();
