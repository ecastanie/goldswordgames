'use strict';
/* Relief réel (IGN) : H(x, z) donne l'altitude ; chaque sommet affiché est relevé d'autant par la carte graphique */
G.relief = (() => {
  const D = window.NANTES_PLUS, { x0, z0, st, n, m } = D, s = atob(D.h), b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i);
  const raw = new Int16Array(b.buffer), h = new Float32Array(n * m); for (let i = 0; i < h.length; i++) h[i] = raw[i] / 100;
  /* pont Saint-Mihiel : dos d'âne de 1 m au milieu, ajouté au relief (voitures, piétons et affichage le suivent) ; repère du pont : u en long, v en travers */
  const PT = { x: 158.35, z: -934.45, c: .99675, s: -.08051, m: -.25, L: 17.4, W: 6, h: 1 };
  const bosse = (x, z) => { const a = x - PT.x, b = z - PT.z, u = (a * PT.c + b * PT.s - PT.m) / PT.L; return u > -1 && u < 1 && Math.abs(b * PT.c - a * PT.s) < PT.W ? PT.h * (1 - u * u) : 0; };
  const H0 = (x, z) => { let u = clamp((x - x0) / st, 0, n - 1), v = clamp((z - z0) / st, 0, m - 1); const i = Math.min(n - 2, u | 0), j = Math.min(m - 2, v | 0), k = j * n + i; u -= i; v -= j; return u + v < 1 ? h[k] + u * (h[k + 1] - h[k]) + v * (h[k + n] - h[k]) : h[k + n + 1] + (1 - u) * (h[k + n] - h[k + n + 1]) + (1 - v) * (h[k + 1] - h[k + n + 1]); }, H = (x, z) => { const p = PM.c * (x - PM.x) + PM.s * (z - PM.z), q = PM.c * (z - PM.z) - PM.s * (x - PM.x); if (Math.abs(p) < PM.L && Math.abs(q) < PM.W) return H0(x, z) + motte(p) - H0(PM.x + PM.c * p, PM.z + PM.s * p);
    const u = PP.c * (x - PP.x) + PP.s * (z - PP.z); if (Math.abs(u) < PP.L && Math.abs(PP.c * (z - PP.z) - PP.s * (x - PP.x)) < PP.W) return Math.max(H0(x, z), marches(u)); return H0(x, z) + bosse(x, z); };
  /* pont de la Motte Rouge : tablier tendu entre les deux rives et bombé de 1,4 m (le relief réel plonge vers l'eau) */
  const PM = { x: 179.2, z: -1522.06, c: .7269, s: .6867, L: 52, W: 7.2, h: 1.4 }; PM.a = H0(PM.x - PM.c * PM.L, PM.z - PM.s * PM.L); PM.b = H0(PM.x + PM.c * PM.L, PM.z + PM.s * PM.L); const motte = u => PM.a + (PM.b - PM.a) * (u / PM.L + 1) / 2 + PM.h * (1 - u * u / PM.L / PM.L);
  /* passage Pommeraye : galerie basse, deux volées d'escalier séparées par un palier, galerie haute (altitudes) */
  const PP = { x: -351.6, z: 114, c: -.8933, s: -.4495, L: 52.4, W: 3.3 }, marches = u => 8 - .8 * clamp((-38 - u) / 14, 0, 1) + 3.6 * clamp((u + 26) / 10, 0, 1) + 3.5 * clamp((u + 6) / 10, 0, 1);
  const tex = new T3.DataTexture(h, n, m, T3.RedFormat, T3.FloatType); tex.needsUpdate = true; const map = { value: tex }, amp = { value: 0 }, C = T3.ShaderChunk;
  C.clipping_planes_pars_vertex += `
uniform highp sampler2D reliefMap; uniform float reliefAmp;
float reliefAt(ivec2 p){return texelFetch(reliefMap,clamp(p,ivec2(0),ivec2(${n - 1},${m - 1})),0).r;}
float reliefH0(vec2 w){vec2 p=clamp((w-vec2(${x0.toFixed(4)},${z0.toFixed(4)}))/${st.toFixed(1)},vec2(0.),vec2(${n - 1}.,${m - 1}.));ivec2 i=min(ivec2(p),ivec2(${n - 2},${m - 2}));p-=vec2(i);float b=reliefAt(i+ivec2(1,0)),c=reliefAt(i+ivec2(0,1));if(p.x+p.y<1.){float a=reliefAt(i);return a+p.x*(b-a)+p.y*(c-a);}float d=reliefAt(i+ivec2(1));return d+(1.-p.x)*(c-d)+(1.-p.y)*(b-d);}
float reliefH(vec2 w){vec2 m=w-vec2(${PM.x},${PM.z}),t=vec2(${PM.c},${PM.s});float p=dot(m,t);
if(abs(p)<${PM.L.toFixed(1)}&&abs(t.x*m.y-t.y*m.x)<${PM.W})return reliefH0(w)+mix(${PM.a.toFixed(4)},${PM.b.toFixed(4)},(p/${PM.L.toFixed(1)}+1.)*.5)+${PM.h}*(1.-p*p/${(PM.L * PM.L).toFixed(1)})-reliefH0(vec2(${PM.x},${PM.z})+t*p);
m=w-vec2(${PP.x},${PP.z.toFixed(1)});t=vec2(${PP.c},${PP.s});p=dot(m,t);if(abs(p)<${PP.L}&&abs(t.x*m.y-t.y*m.x)<${PP.W})return max(reliefH0(w),8.-.8*clamp((-38.-p)/14.,0.,1.)+3.6*clamp((p+26.)/10.,0.,1.)+3.5*clamp((p+6.)/10.,0.,1.));
vec2 d=w-vec2(${PT.x},${PT.z}),q=vec2((dot(d,vec2(${PT.c},${PT.s}))-(${PT.m}))/${PT.L},dot(d,vec2(${-PT.s},${PT.c})));return reliefH0(w)+(abs(q.x)<1.&&abs(q.y)<${PT.W.toFixed(1)}?${PT.h.toFixed(2)}*(1.-q.x*q.x):0.);}
vec2 reliefG(vec2 w){ivec2 i=ivec2(round((w-vec2(${x0.toFixed(4)},${z0.toFixed(4)}))/${st.toFixed(1)}));return vec2(reliefAt(i+ivec2(1,0))-reliefAt(i-ivec2(1,0)),reliefAt(i+ivec2(0,1))-reliefAt(i-ivec2(0,1)))/${(2 * st).toFixed(1)};}
`;
  const rep = (o, k, a, c) => { if (!o[k].includes(a)) throw new Error('relief : ' + k); o[k] = o[k].replace(a, c); };
  rep(C, 'project_vertex', 'mvPosition = modelViewMatrix * mvPosition;', `vec4 reliefW = modelMatrix * mvPosition; mvPosition = modelViewMatrix * mvPosition;
if (reliefAmp > 0.) { mvPosition.xyz += (viewMatrix * vec4(0., reliefH(reliefW.xz), 0., 0.)).xyz;
#if defined(STANDARD) && !defined(FLAT_SHADED)
vec2 reliefN = reliefG(reliefW.xz); vNormal = normalize(vNormal - dot(vNormal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz) * (viewMatrix * vec4(reliefN.x, 0., reliefN.y, 0.)).xyz);
#endif
}`);
  rep(C, 'worldpos_vertex', 'worldPosition = modelMatrix * worldPosition;', 'worldPosition = modelMatrix * worldPosition; if (reliefAmp > 0.) worldPosition.y += reliefH(worldPosition.xz);');
  rep(T3.ShaderLib.sprite, 'vertexShader', 'vec4 mvPosition = modelViewMatrix * vec4( 0.0, 0.0, 0.0, 1.0 );', 'vec4 mvPosition = modelViewMatrix * vec4( 0.0, 0.0, 0.0, 1.0 ); if (reliefAmp > 0.) mvPosition.xyz += (viewMatrix * vec4(0., reliefH(modelMatrix[3].xz), 0., 0.)).xyz;');
  T3.Material.prototype.onBeforeCompile = s => { s.uniforms.reliefMap = map; s.uniforms.reliefAmp = amp; };
  const iS = T3.Frustum.prototype.intersectsSphere, q = new T3.Sphere(); T3.Frustum.prototype.intersectsSphere = function (a) { if (!amp.value) return iS.call(this, a); q.copy(a); q.center.y += H(a.center.x, a.center.z); q.radius += .3 + a.radius * .12; return iS.call(this, q); };
  /* pente dans la direction (dx, dz) */
  const slope = (x, z, dx, dz, r = 1.6) => (H(x + dx * r, z + dz * r) - H(x - dx * r, z - dz * r)) / (2 * r);
  /* grille de sol calée sur le relief, prolongée de `ext` mètres */
  const grid = (ext, step, y, uv) => { const g = new Geo(), ax = (a, k) => { const L = [a - ext]; for (let i = 0; i < k - 1; i += step) L.push(a + i * st); L.push(a + (k - 1) * st, a + (k - 1) * st + ext); return L; }, xs = ax(x0, n), zs = ax(z0, m), w = xs.length; for (const z of zs) for (const x of xs) { const t = uv(x, z); g.v(x, y.call ? y(x, z) : y, z, 0, 1, 0, t[0], t[1]); } for (let j = 1; j < zs.length; j++) for (let i = 1; i < w; i++) { const d = j * w + i, c = d - 1, b = d - w, a = b - 1; g.i.push(a, c, b, b, c, d); } return g; };
  /* surélévation des ponts et des escaliers : le sol naturel, lui, ne la suit pas */ const lift = (x, z) => H(x, z) - H0(x, z);
  /* sol dessiné sous le passage Pommeraye : enfoncé, pour ne pas percer le dallage */
  const creux = (x, z) => { const u = PP.c * (x - PP.x) + PP.s * (z - PP.z), v = PP.c * (z - PP.z) - PP.s * (x - PP.x); return u > -46 && u < -10 && Math.abs(v) < 16 ? .6 : 0; };
  return { H, lift, creux, amp, slope, grid };
})();
