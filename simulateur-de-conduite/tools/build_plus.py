"""Altitudes (IGN RGE ALTI) et enseignes réelles (OpenStreetMap) vers data/plus.js.
Usage : python3 build_plus.py <data/nantes.js> <alt.json> <poi.json> <sortie.js>"""
import json, math, sys, base64, array, collections
s = open(sys.argv[1]).read(); D = json.loads(s[s.index('{'):].rstrip().rstrip(';'))
A = json.load(open(sys.argv[2])); POI = json.load(open(sys.argv[3]))['elements']
LA0, LO0 = 47.2145, -1.5550; KY = 111132.0; KX = 111320 * math.cos(math.radians(LA0))
X = [v / 10 for v in D['nodes'][::2]]; Z = [v / 10 for v in D['nodes'][1::2]]
# ---------- altitudes ----------
x0, z0, st, n, m, h = A['x0'], A['z0'], A['st'], A['n'], A['m'], A['h']
med = h[:]
for j in range(1, m-1):
    for i in range(1, n-1): k = j*n+i; med[k] = sorted(h[k+a+b] for a in (-n, 0, n) for b in (-1, 0, 1))[4]
h = med; unk = bytearray(n*m)
def raster(p, v):
    P = [(p[i]/10, p[i+1]/10) for i in range(0, len(p), 2)]; zs = [c[1] for c in P]
    for j in range(max(0, math.ceil((min(zs)-z0)/st)), min(m-1, int((max(zs)-z0)/st))+1):
        z = z0+j*st; xs = sorted(a[0]+(z-a[1])/(b[1]-a[1])*(b[0]-a[0]) for a, b in zip(P, P[1:]+P[:1]) if (a[1] > z) != (b[1] > z))
        for a, b in zip(xs[::2], xs[1::2]):
            for i in range(max(0, math.ceil((a-x0)/st)), min(n-1, int((b-x0)/st))+1): unk[j*n+i] = v
for p in D['water']: raster(p, 1)
for p in D['isl']: raster(p, 0)
def segs(w): return zip(w[6:], w[7:])
for w in D['ways']:                       # ponts : le relief est interpolé entre les deux rives
    if not w[1] & 8: continue
    R = w[2]/20+9
    for a, b in segs(w):
        L = max(.1, math.dist((X[a], Z[a]), (X[b], Z[b])))
        for j in range(int((min(Z[a], Z[b])-R-z0)/st), int((max(Z[a], Z[b])+R-z0)/st)+2):
            for i in range(int((min(X[a], X[b])-R-x0)/st), int((max(X[a], X[b])+R-x0)/st)+2):
                if not (0 <= i < n and 0 <= j < m): continue
                x, z = x0+i*st, z0+j*st; t = ((x-X[a])*(X[b]-X[a])+(z-Z[a])*(Z[b]-Z[a]))/L/L
                if 0 <= t <= 1 and abs((x-X[a])*(Z[b]-Z[a])-(z-Z[a])*(X[b]-X[a]))/L < R: unk[j*n+i] = 1
U = [k for k in range(n*m) if unk[k]]; nbs = {k: [q for q, ok in ((k-1, k % n), (k+1, k % n < n-1), (k-n, k >= n), (k+n, k < n*(m-1))) if ok] for k in U}
todo = set(U); known = lambda q: q not in todo
while todo:                               # amorce de proche en proche, puis relaxation
    lay = [(k, [h[q] for q in nbs[k] if known(q)]) for k in todo]; lay = [(k, sum(v)/len(v)) for k, v in lay if v]
    for k, v in lay: h[k] = v
    todo -= {k for k, _ in lay}
for it in range(260):
    for k in U: q = nbs[k]; h[k] += 1.8*(sum(h[i] for i in q)/len(q)-h[k])
for _ in range(2):
    g = h[:]
    for j in range(1, m-1):
        for i in range(1, n-1):
            k = j*n+i; g[k] = (4*h[k]+2*(h[k-1]+h[k+1]+h[k-n]+h[k+n])+h[k-n-1]+h[k-n+1]+h[k+n-1]+h[k+n+1])/16
    h = g
def H(x, z):
    u = min(max((x-x0)/st, 0), n-1.001); v = min(max((z-z0)/st, 0), m-1.001); i, j = int(u), int(v); u -= i; v -= j; k = j*n+i
    return h[k]+u*(h[k+1]-h[k])+v*(h[k+n]-h[k]) if u+v < 1 else h[k+n+1]+(1-u)*(h[k+n]-h[k+n+1])+(1-v)*(h[k+1]-h[k+n+1])
sl = sorted(abs(H(X[a], Z[a])-H(X[b], Z[b]))/math.dist((X[a], Z[a]), (X[b], Z[b])) for w in D['ways'] for a, b in segs(w) if math.dist((X[a], Z[a]), (X[b], Z[b])) > 12)
print('altitudes %.1f à %.1f m, pentes des rues : médiane %.1f %%, 95e %.1f %%, max %.1f %%' % (min(h), max(h), sl[len(sl)//2]*100, sl[int(len(sl)*.95)]*100, sl[-1]*100), 'eau/ponts', len(U))
# ---------- enseignes ----------
G = 25; RS = collections.defaultdict(list); WS = collections.defaultdict(list); walls = []
def cells(a, b, r=0): return ((i, j) for i in range(int((min(a[0], b[0])-r)//G), int((max(a[0], b[0])+r)//G)+1) for j in range(int((min(a[1], b[1])-r)//G), int((max(a[1], b[1])+r)//G)+1))
for w in D['ways']:
    for a, b in segs(w):
        e = ((X[a], Z[a]), (X[b], Z[b]), w[2]/20)
        for c in cells(e[0], e[1]): RS[c].append(e)
polys = []
for f in D['bld']:
    if f[2] > 20: continue
    P = [(f[3]/10, f[4]/10)]
    for i in range(5, len(f), 2): P.append((P[-1][0]+f[i]/10, P[-1][1]+f[i+1]/10))
    bi = len(polys); polys.append((P, f[0]/10))
    for a, b in zip(P, P[1:]+P[:1]):
        l = math.dist(a, b)
        if l < 2: continue
        k = len(walls); walls.append((a, b, l, (b[1]-a[1])/l, -(b[0]-a[0])/l, bi))
        for c in cells(a, b): WS[c].append(k)
def near(p, q, r): return (e for i in range(int((p[0]-r)//G), int((p[0]+r)//G)+1) for j in range(int((p[1]-r)//G), int((p[1]+r)//G)+1) for e in q.get((i, j), ()))
def pt(p, a, b):
    dx, dz = b[0]-a[0], b[1]-a[1]; l = dx*dx+dz*dz; t = min(1, max(0, ((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l)) if l else 0; return (a[0]+dx*t, a[1]+dz*t)
def road(p, r=45):
    b = (1e9, None)
    for e in near(p, RS, r):
        q = pt(p, e[0], e[1]); d = math.dist(p, q)-e[2]
        if d < b[0]: b = (d, q)
    return b
def cat(t):
    a = t.get('amenity', ''); to = t.get('tourism', ''); hi = t.get('historic', ''); wiki = 'wikidata' in t or 'wikipedia' in t
    if t.get('railway') == 'station' or a in ('theatre', 'townhall', 'courthouse', 'place_of_worship', 'library', 'arts_centre', 'cinema', 'music_venue', 'conference_centre') or to in ('museum', 'attraction', 'gallery') or t.get('leisure') == 'stadium': return 5
    if hi and (wiki or hi in ('castle', 'monument', 'building', 'church', 'manor', 'city_gate', 'ship', 'fort')) or to == 'artwork' and wiki or a == 'fountain' and wiki: return 5
    if hi or to in ('artwork', 'viewpoint') or a == 'fountain': return None
    if a in ('restaurant', 'fast_food', 'ice_cream'): return 0
    if a in ('cafe', 'bar', 'pub', 'nightclub', 'casino'): return 1
    if a in ('pharmacy', 'hospital', 'clinic'): return 3
    return 2 if t.get('shop') not in (None, 'vacant', 'no') else 4
KIND = ['bureau', 'boulangerie', 'epicerie', 'boucherie', 'resto', 'bar', 'mode', 'coiffeur', 'pharmacie', 'livres', 'fleurs', 'bijoux', 'tech', 'velo', 'cave', 'deco', 'laverie', 'eglise', 'musee', 'theatre', 'beaute', 'jouets', 'tabac', 'fastfood']
SK = {}
for k, v in dict(boulangerie='bakery pastry chocolate confectionery', epicerie='convenience supermarket frozen_food greengrocer variety_store department_store farm health_food general spices organic', boucherie='butcher seafood cheese deli dairy', mode='clothes shoes bag boutique fashion_accessories second_hand leather charity fabric sewing tailor baby_goods', coiffeur='hairdresser', beaute='beauty cosmetics perfumery massage tattoo hairdresser_supply optician hearing_aids medical_supply herbalist nutrition_supplements chemist', livres='books stationery copyshop music newsagent comics', fleurs='florist garden_centre', bijoux='jewelry watches', tech='mobile_phone computer electronics hifi photo video_games appliance', velo='bicycle sports outdoor motorcycle car_repair car scooter car_parts tyres fishing scuba_diving', cave='alcohol wine tea coffee beverages', deco='furniture interior_decoration art gift antiques kitchen houseware craft handicraft frame lighting bed carpet musical_instrument doityourself hardware paint bathroom_furnishing curtain pottery flooring collector', laverie='laundry dry_cleaning', jouets='toys games', tabac='tobacco e-cigarette cannabis').items():
    for q in v.split(): SK[q] = k
def kind(t, c):                           # nature du lieu : façade et intérieur dans le jeu
    a = t.get('amenity', ''); to = t.get('tourism', '')
    if c == 5: k = 'eglise' if a == 'place_of_worship' or t.get('historic') == 'church' else 'theatre' if a in ('theatre', 'cinema', 'music_venue', 'conference_centre', 'arts_centre') else 'livres' if a == 'library' else 'musee' if to in ('museum', 'gallery', 'attraction') or t.get('historic') else 'bureau'
    elif c == 0: k = 'fastfood' if a in ('fast_food', 'ice_cream') else 'resto'
    elif c == 1: k = 'bar'
    elif a == 'pharmacy': k = 'pharmacie'
    else: k = SK.get(t.get('shop'), 'deco' if c == 2 and t.get('shop') == 'yes' else 'bureau')
    return KIND.index(k)
used = collections.defaultdict(list); out = []; seen = []; stat = collections.Counter()
pr = {5: 0, 0: 1, 1: 2, 3: 3, 2: 4, 4: 5}; items = []
for e in POI:
    t = e['tags']; c = cat(t); nm = ' '.join(t['name'].split())
    if c is None or len(nm) < 2: continue
    if e['type'] == 'node': p = (e['lon'], e['lat']); area = False
    else: b = e['bounds']; p = ((b['minlon']+b['maxlon'])/2, (b['minlat']+b['maxlat'])/2); area = True
    p = ((p[0]-LO0)*KX, -(p[1]-LA0)*KY); big = c == 5 and ('wikidata' in t or 'wikipedia' in t) and t.get('tourism') != 'artwork'
    items.append((pr[c], not area, not big, nm, p, c, area, big, kind(t, c)))
for _, _, _, nm, p, c, area, big, kd in sorted(items, key=lambda i: i[:8]):
    if any(nm == a and math.dist(p, b) < (90 if c == 5 else 25) for a, b in seen): stat['doublon'] += 1; continue
    want = max(2.8, min(8.5 if c == 5 else 6.2, .33*len(nm)+1.1)); best = (1e9,)
    inb = None
    if area:
        for i in {walls[k][5] for k in near(p, WS, 60)}:
            P = polys[i][0]; ins = False
            for a, b in zip(P, P[1:]+P[:1]):
                if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0]+(p[1]-a[1])/(b[1]-a[1])*(b[0]-a[0]): ins = not ins
            if ins: inb = i; break
    for k in set(near(p, WS, 60 if area else 25)):
        a, b, l, nx, nz, bi = walls[k]
        if inb is not None and bi != inb: continue
        q = pt(p, a, b); d = math.dist(p, q)
        if d > (60 if area else 22): continue
        w = min(want, l-.2); lo, hi = w/2+.1, l-w/2-.1; s0 = min(hi, max(lo, math.dist(a, q) if inb is None else l/2)); S = None
        for o in [0]+[v*g for v in range(1, 24) for g in (.5, -.5)]:
            s1 = s0+o
            if lo-.01 <= s1 <= hi+.01 and all(abs(s1-u) > (w+v)/2+.15 for u, v in used[k]): S = s1; break
        if S is None: continue
        c0 = (a[0]+(b[0]-a[0])*S/l, a[1]+(b[1]-a[1])*S/l); rd, rq = road((c0[0]+nx*.5, c0[1]+nz*.5), 100 if area else 45)
        if rq is None: continue
        fa = ((rq[0]-c0[0])*nx+(rq[1]-c0[1])*nz)/max(.1, math.dist(rq, c0))
        sc = (0 if inb is not None else d*.3 if area else d)+max(0, rd)*.8+(0 if fa > .5 else 25)+abs(S-s0)*.5+(want-w)*2
        if sc < best[0]: best = (sc, k, S, w, c0, nx, nz, bi)
    seen.append((nm, p))
    if best[0] < (130 if area and c == 5 else 48):
        _, k, S, w, c0, nx, nz, bi = best; used[k].append((S, w)); out.append([q for q in (round(c0[0]*10), round(c0[1]*10), round(math.atan2(nz, nx)*1000), round(w*10), c, 1 if big else 0, round(polys[bi][1]), nm, kd)]); stat['façade %d' % c] += 1
    elif c == 5 or c == 0:
        d, rq = road(p, 220 if area else 70)
        if rq is None: stat['perdu'] += 1; continue
        if area: p = rq; d = -99; rd = [e for e in near(p, RS, 45) if math.dist(p, pt(p, e[0], e[1])) < .01][0]; L = math.dist(rd[0], rd[1]); o = rd[2]+1.2; p = min(((p[0]-(rd[1][1]-rd[0][1])/L*o*q, p[1]+(rd[1][0]-rd[0][0])/L*o*q) for q in (1, -1)), key=lambda v: -road(v)[0]); d = road(p)[0]
        if d < .8:
            L = math.dist(p, rq) or 1; k = (.9-d)/L if math.dist(p, rq) > .1 else 0; p = (p[0]+(p[0]-rq[0])*k, p[1]+(p[1]-rq[1])*k)
            if road(p)[0] < .5: stat['perdu'] += 1; continue
        out.append([round(p[0]*10), round(p[1]*10), round(math.atan2(rq[1]-p[1], rq[0]-p[0])*1000), round(want*10), c, (1 if big else 0) | 2, 0, nm, kd]); stat['panneau %d' % c] += 1
    else: stat['perdu'] += 1
print(len(out), dict(stat)); print('monuments', [o[7] for o in out if o[5] & 1][:70], sum(o[5] & 1 for o in out))
b = base64.b64encode(array.array('h', [round(v*100) for v in h]).tobytes()).decode()
open(sys.argv[4], 'w').write('// Altitudes : IGN RGE ALTI, licence ouverte Etalab 2.0. Enseignes : © contributeurs OpenStreetMap, ODbL\nwindow.NANTES_PLUS=' + json.dumps(dict(x0=x0, z0=z0, st=st, n=n, m=m, h=b, kind=KIND, poi=out), ensure_ascii=False, separators=(',', ':')) + ';\n')
