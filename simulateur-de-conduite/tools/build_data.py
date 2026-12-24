"""Compile les extraits OpenStreetMap (JSON Overpass) en data/nantes.js.
Usage : python3 build_data.py <dossier_osm> <sortie.js>"""
import json, math, sys, heapq, collections
src, out = sys.argv[1], sys.argv[2]
import os
S, W, N, E = map(float, os.environ.get('BBOX', '47.135,-1.700,47.302,-1.425').split(','))   # Nantes et sa banlieue : toutes les lignes de tram et de bus du jeu
LA0, LO0 = 47.2145, -1.5550
KY = 111132.0; KX = 111320.0 * math.cos(math.radians(LA0))
def xy(la, lo): return ((lo - LO0) * KX, -(la - LA0) * KY)
X0, Z0 = xy(N, W); X1, Z1 = xy(S, E)
q = lambda v: int(round(v * 10))
load = lambda f: json.load(open(f'{src}/{f}.json'))['elements']

# ---------- routes ----------
raw = load('roads')
BUSX = ('busway', 'bus_guideway', 'service')   # voies réservées aux bus et gares routières empruntées par les lignes
if os.path.exists(f'{src}/busways.json'):
    have = {e['id'] for e in raw if e['type'] == 'way'}; bw = load('busways'); bn = {e['id']: e for e in bw if e['type'] == 'node'}
    for e in bw:
        if e['type'] == 'way' and e['id'] not in have and e['tags'].get('highway') in BUSX and any(S <= bn[n]['lat'] <= N and W <= bn[n]['lon'] <= E for n in e['nodes'] if n in bn):
            raw.append(e); raw.extend(bn[n] for n in e['nodes'] if n in bn)
pos = {e['id']: xy(e['lat'], e['lon']) for e in raw if e['type'] == 'node'}
CLS = {'busway':3,'bus_guideway':3,'service':4,'motorway':0,'trunk':0,'primary':1,'secondary':2,'tertiary':3,'unclassified':4,'residential':4,'living_street':5}
ways = []
for e in raw:
    if e['type'] != 'way': continue
    t = e['tags']
    if t.get('area') == 'yes': continue
    if t.get('tunnel') == 'yes':                # les longs tunnels n'existent pas dans le jeu ; les courtes trémies restent (lignes de bus continues)
        tp = [pos[n] for n in e['nodes'] if n in pos]
        if len(tp) < 2 or sum(math.dist(a, b) for a, b in zip(tp, tp[1:])) > 130: continue
    hw = t['highway']; c = CLS[hw.replace('_link', '')]
    ns = [n for n in e['nodes'] if n in pos]
    if len(ns) < 2: continue
    rb = t.get('junction') in ('roundabout', 'circular')
    ow = t.get('oneway') in ('yes', '1', 'true') or rb
    rev = t.get('oneway') == '-1'
    if rev: ns.reverse(); ow = True
    # bandes et pistes cyclables (côtés dans le sens du tracé) : 1 = droite, 2 = gauche
    CY = ('lane', 'track', 'opposite_lane', 'opposite_track', 'share_busway', 'separate')
    cy = 0; g0 = t.get('cycleway')
    if g0 in CY: cy = 1 if ow and g0 in ('lane', 'track') else 2 if g0.startswith('opposite') else 3
    if t.get('cycleway:both') in CY: cy = 3
    if t.get('cycleway:right') in CY: cy |= 1
    if t.get('cycleway:left') in CY: cy |= 2
    if rev and cy in (1, 2): cy ^= 3
    if c == 0 or c == 5: cy = 0
    try: lanes = int(t.get('lanes', 0))
    except ValueError: lanes = 0
    if not lanes: lanes = 1 if ow else 2
    if not ow: lanes = max(2, lanes) if c < 4 else max(1, lanes)
    if ow: w = [3.5, 3.4, 3.4, 3.4, 3.3, 3.2][c] * lanes + .5
    else: w = max([3.4, 3.3, 3.2, 3.1, 2.8, 2.5][c] * lanes, 5.2)
    if rb: w = max(w, 5.5)
    w += 1.5 * ((cy & 1) + (cy >> 1))           # la bande cyclable s'ajoute aux voies des voitures
    try: ms = int(t.get('maxspeed', 0))
    except ValueError: ms = 0
    if not ms: ms = 20 if c == 5 else 30 if c >= 3 else 50
    no = any(t.get(k) in ('no', 'private') for k in ('access', 'motor_vehicle', 'vehicle', 'motorcar')) \
         or t.get('psv') == 'designated' or t.get('bus') == 'designated' or hw in BUSX
    pave = t.get('surface') in ('sett', 'paving_stones', 'cobblestone', 'unhewn_cobblestone')
    ways.append(dict(id=e['id'], ns=ns, c=c, ow=ow, w=w, ln=lanes, ms=ms, rb=rb, no=no,
                     br=t.get('bridge') == 'yes', pv=pave, nm=t.get('name', ''), pas='tunnel' in t and t['tunnel'] != 'yes', cy=cy))
idx = {}; nodes = []
for w in ways:
    for n in w['ns']:
        if n not in idx: idx[n] = len(nodes); nodes.append(n)
P = [pos[n] for n in nodes]
adj = collections.defaultdict(list)          # graphe routable
nb = collections.defaultdict(set)            # voisinage physique
for wi, w in enumerate(ways):
    ii = [idx[n] for n in w['ns']]
    for a, b in zip(ii, ii[1:]):
        if a == b: continue
        nb[a].add(b); nb[b].add(a)
        if w['no'] or w['pas']: continue
        adj[a].append((b, wi))
        if not w['ow']: adj[b].append((a, wi))
# composante fortement connexe principale
radj = collections.defaultdict(list)
for a in list(adj):
    for b, _ in adj[a]: radj[b].append(a)
def reach(s, g):
    seen = {s}; st = [s]
    while st:
        for y in g(st.pop()):
            if y not in seen: seen.add(y); st.append(y)
    return seen
best = set()
for s in list(adj)[::400]:
    if s in best: continue
    c = reach(s, lambda a: [b for b, _ in adj[a]]) & reach(s, lambda a: radj[a])
    if len(c) > len(best): best = c
print('noeuds', len(P), 'composante', len(best))

# ---------- ronds-points ----------
par = {}
def find(a):
    par.setdefault(a, a)
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for w in ways:
    if w['rb']:
        for n in w['ns']: par[find(idx[n])] = find(idx[w['ns'][0]])
gr = collections.defaultdict(set); gw = {}
for w in ways:
    if w['rb']:
        r = find(idx[w['ns'][0]])
        gr[r].update(idx[n] for n in w['ns']); gw[r] = max(gw.get(r, 0), w['w'])
rbs = []; rbOf = {}
for r, s in gr.items():
    xs = [P[i][0] for i in s]; zs = [P[i][1] for i in s]
    cx, cz = (min(xs)+max(xs))/2, (min(zs)+max(zs))/2
    ds = [math.hypot(x-cx, z-cz) for x, z in zip(xs, zs)]
    for i in s: rbOf[i] = len(rbs)
    rbs.append([q(cx), q(cz), q(min(ds)), q(max(ds)), q(gw[r])])
print('ronds-points', len(rbs))

# ---------- feux / stops / passages ----------
nd = load('nodes')
sig = []; cross = []; signs = []; trees = []; trams = []
nodeWay = collections.defaultdict(list)
for wi, w in enumerate(ways):
    for k, n in enumerate(w['ns']): nodeWay[idx[n]].append((wi, k))
def junction_dist(i, prev, lim=45):
    d = 0; a, b = prev, i
    while d < lim:
        if len(nb[b]) >= 3: return d
        nx = [c for c in nb[b] if c != a]
        if not nx: return 1e9
        d += math.dist(P[b], P[nx[0]]); a, b = b, nx[0]
    return 1e9
def entering(i, t, key):
    """voisins d'ou arrive le trafic concerne par le panneau/feu"""
    prevs = [p for p in nb[i] if any(b == i for b, _ in adj[p])]
    if len(nb[i]) >= 3 or len(prevs) <= 1: return prevs
    d = t.get(key) or t.get('direction')
    if d in ('forward', 'backward'):
        wi, k = nodeWay[i][0]; ns = ways[wi]['ns']
        j = k-1 if d == 'forward' else k+1
        if 0 <= j < len(ns) and idx[ns[j]] in prevs: return [idx[ns[j]]]
        return prevs
    dd = [(junction_dist(i, p), p) for p in prevs]; dd.sort()
    if dd[0][0] < 1e8 and dd[0][0] < dd[1][0] - 3: return [dd[0][1]]
    return prevs
for e in nd:
    t = e['tags']; h = t.get('highway'); x, z = xy(e['lat'], e['lon'])
    if t.get('natural') == 'tree': trees += [q(x), q(z)]; continue
    if t.get('railway') == 'tram_stop': trams.append([q(x), q(z), t.get('name', '')]); continue
    i = idx.get(e['id'])
    if i is None: continue
    if h == 'crossing' or t.get('crossing'): cross.append(i)
    if h == 'traffic_signals' or t.get('crossing') == 'traffic_signals' or t.get('crossing:signals') == 'yes':
        pr = entering(i, t, 'traffic_signals:direction')
        if pr: sig.append([i, pr])
    elif h in ('stop', 'give_way'):
        pr = entering(i, t, 'direction')
        if pr: signs.append([i, 0 if h == 'stop' else 1, pr])
# regroupement des feux par carrefour, 2 phases selon l'axe
sp = list(range(len(sig)))
def f2(a):
    while sp[a] != a: a = sp[a]
    return a
for a in range(len(sig)):
    for b in range(a):
        if math.dist(P[sig[a][0]], P[sig[b][0]]) < 32: sp[f2(a)] = f2(b)
roots = {}; ref = {}; sigOut = []
for a, (i, pr) in enumerate(sig):
    g = roots.setdefault(f2(a), len(roots))
    for p in pr:
        an = math.atan2(P[i][1]-P[p][1], P[i][0]-P[p][0])
        if g not in ref: ref[g] = an
        ph = 0 if abs(math.cos(an-ref[g])) > .707 else 1
        sigOut.append([i, p, g, ph])
sigNodes = {(i, p) for i, p, _, _ in sigOut}
print('tetes de feu', len(sigOut), 'carrefours', len(roots), 'passages', len(cross), 'panneaux', len(signs))

# ---------- itineraires ----------
restr = collections.defaultdict(list); wayById = {w['id']: i for i, w in enumerate(ways)}
for e in load('extra'):
    if e['type'] != 'relation' or 'members' not in e: continue
    k = e['tags'].get('restriction', ''); m = {x['role']: x for x in e['members']}
    if not k or not all(r in m for r in ('from', 'via', 'to')) or m['via']['type'] != 'node': continue
    f, v, t = wayById.get(m['from']['ref']), idx.get(m['via']['ref']), wayById.get(m['to']['ref'])
    if None not in (f, v, t): restr[v].append((k[:3], f, t))
def allowed(v, wf, wt):
    for k, f, t in restr.get(v, ()):
        if f == wf and ((k == 'no_' and t == wt) or (k == 'onl' and t != wt)): return False
    return True
good = [i for i in best if i not in rbOf and all(ways[w]['c'] <= 3 for _, w in adj[i])]
def snap(la, lo):
    x, z = xy(la, lo); return sorted(good, key=lambda i: math.dist(P[i], (x, z)))[:40]
def leg(s, sprev, t):
    """Dijkstra sur les aretes (interdictions de tourner, pas de demi-tour)"""
    pq = [(0, s, -1 if sprev is None else sprev[0], -1 if sprev is None else sprev[1], None)]; done = {}
    while pq:
        c, n, p, w0, pk = heapq.heappop(pq); k = (p, n)
        if k in done: continue
        done[k] = pk
        if n == t and pk is not None:
            path = []
            while k is not None: path.append(k[1]); k = done[k]
            return path[::-1], (p, w0)
        ok = [(b, wi) for b, wi in adj[n] if b != p and b in best and (w0 < 0 or allowed(n, w0, wi))]
        # demi-tour seulement en impasse
        for b, wi in ok or [(b, wi) for b, wi in adj[n] if b == p]:
            w = ways[wi]; cost = (60 if b == p else 0) + math.dist(P[n], P[b]) / (w['ms'] / 3.6) * (1 + .12 * w['c'])
            if (b, n) in sigNodes: cost += 6
            if p >= 0:
                a1 = math.atan2(P[n][1]-P[p][1], P[n][0]-P[p][0]); a2 = math.atan2(P[b][1]-P[n][1], P[b][0]-P[n][0])
                cost += 4 * abs(math.sin((a2-a1)/2))
            heapq.heappush(pq, (c+cost, b, n, wi, k))
    return None
L = dict(gare=(47.2172,-1.5415), chateau=(47.2165,-1.5478), cathedrale=(47.2190,-1.5520), commerce=(47.2128,-1.5580),
  graslin=(47.2128,-1.5632), bretagne=(47.2175,-1.5595), machines=(47.2068,-1.5620), hangar=(47.2010,-1.5725),
  viarme=(47.2215,-1.5640), talensac=(47.2210,-1.5585), beaulieu=(47.2060,-1.5350), canclaux=(47.2145,-1.5745),
  proce=(47.2235,-1.5800), felix=(47.2290,-1.5540), rennes=(47.2280,-1.5650), paris=(47.2330,-1.5330),
  malakoff=(47.2120,-1.5290), doulon=(47.2255,-1.5200), mellinet=(47.2100,-1.5755), chantenay=(47.2060,-1.5860),
  zola=(47.2140,-1.5850), motterouge=(47.2245,-1.5520), plantes=(47.2195,-1.5430), pirmil=(47.1975,-1.5430),
  fosse=(47.2095,-1.5680), mangin=(47.2010,-1.5480), tortiere=(47.2340,-1.5500), waldeck=(47.2240,-1.5570), dalby=(47.2205,-1.5290))
R = [
 ('Premiers tours de roue','Île de Nantes, larges boulevards',['beaulieu','mangin'],0,0,.35),
 ('Cap sur les Machines','De Beaulieu au royaume de l’Éléphant',['beaulieu','machines'],0,0,.5),
 ('Le quai de la Fosse','Les quais de Loire, des Anneaux à Commerce',['hangar','commerce'],0,0,.6),
 ('Château et cathédrale','Gare, château des Ducs, quartier médiéval',['gare','chateau','cathedrale','motterouge'],1,0,.6),
 ('Les hauts de Nantes','Graslin, Viarme et Talensac : rues étroites',['fosse','graslin','canclaux','viarme','talensac'],0,0,.7),
 ('Un dimanche sous la pluie','Chaussée mouillée à l’ouest',['commerce','mellinet','zola','proce','rennes'],0,1,.7),
 ('Les bords de l’Erdre','Saint-Félix, la Tortière, rond-point de Paris',['talensac','felix','tortiere','paris','plantes'],1,0,.8),
 ('Heure de pointe','Tout le monde rentre en même temps',['malakoff','gare','commerce','canclaux','rennes','felix'],0,0,1),
 ('Nantes by night','La ville de nuit, d’est en ouest',['doulon','dalby','cathedrale','bretagne','graslin','chantenay'],2,0,.7),
 ('La traversée des ponts','Deux rives, trois ponts, une île',['paris','gare','pirmil','mangin','machines','mellinet','proce'],1,0,.9),
 ('Orage sur la Loire','Pluie et nuit sur les quais',['chantenay','hangar','beaulieu','malakoff','doulon','paris','felix'],2,1,.85),
 ('L’examen du permis','Un peu de tout, dans toute la ville',['rennes','viarme','graslin','fosse','machines','pirmil','beaulieu','gare','dalby','tortiere'],0,0,1),
 ('Taxi de nuit','Six courses, une seule voiture',['gare','zola','talensac','hangar','cathedrale','doulon','waldeck','mellinet'],2,0,.9),
 ('Le grand tour de Nantes','Tous les quartiers d’une traite',['chantenay','proce','rennes','tortiere','paris','doulon','malakoff','pirmil','mangin','hangar','commerce','viarme','felix'],1,0,1),
 ('La légende du 44','L’ultime parcours : nuit, pluie, trafic dense',['pirmil','machines','fosse','zola','rennes','graslin','bretagne','felix','paris','cathedrale','gare','doulon','beaulieu','hangar','chantenay','proce','commerce'],2,1,1),
]
routes = []
for nm, ds, pts, tod, rain, tr in R:
    uturn = lambda p: any(a == c for a, c in zip(p, p[2:]))
    cur = snap(*L[pts[0]])[0]; prev = None; path = [cur]; wps = [cur]
    for k in range(1, len(pts)):
        nxt = snap(*L[pts[k+1]])[0] if k+1 < len(pts) else None
        for c in snap(*L[pts[k]]):          # point de passage le plus proche sans demi-tour
            l = leg(cur, prev, c)
            if l is None or uturn(path[-2:] + l[0][1:]): continue
            if nxt is not None:
                l2 = leg(c, l[1], nxt)
                if l2 is None or uturn(l2[0]) or l2[0][1] == l[0][-2]: continue
            break
        else: raise SystemExit(f'pas de chemin : {nm} {pts[k]}')
        path += l[0][1:]; prev = l[1]; cur = c; wps.append(c)
    d = sum(math.dist(P[a], P[b]) for a, b in zip(path, path[1:]))
    feux = len({(g, i) for a, b in zip(path, path[1:]) for i, p, g, _ in sigOut if i == b and p == a})
    rp = []; last = None
    for n in path:
        r = rbOf.get(n)
        if r is not None and r != last: rp.append(r)
        last = r
    vir = 0
    for a, b, c in zip(path, path[1:], path[2:]):
        if len(nb[b]) < 3 or b in rbOf: continue
        t = math.atan2(P[c][1]-P[b][1], P[c][0]-P[b][0]) - math.atan2(P[b][1]-P[a][1], P[b][0]-P[a][0])
        if abs(math.remainder(t, math.tau)) > .75: vir += 1
    routes.append(dict(n=nm, d=ds, p=path, w=wps, len=round(d), feux=feux, rp=len(rp), vir=vir, tod=tod, rain=rain, tr=tr))
routes.sort(key=lambda r: r['len'])
for i, r in enumerate(routes): print(i+1, r['n'], 'demi-tours', sum(a == c for a, c in zip(r['p'], r['p'][2:])), r['len'], 'm feux', r['feux'], 'rp', r['rp'], 'vir', r['vir'])

# ---------- batiments ----------
seg = collections.defaultdict(list); G = 20
for w in ways:
    for a, b in zip(w['ns'], w['ns'][1:]):
        p, r = pos[a], pos[b]
        for gx in range(int(min(p[0], r[0])//G), int(max(p[0], r[0])//G)+1):
            for gz in range(int(min(p[1], r[1])//G), int(max(p[1], r[1])//G)+1): seg[gx, gz].append((p, r))
def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
def hits(poly):
    for a, b in zip(poly, poly[1:]+poly[:1]):
        for gx in range(int(min(a[0], b[0])//G), int(max(a[0], b[0])//G)+1):
            for gz in range(int(min(a[1], b[1])//G), int(max(a[1], b[1])//G)+1):
                for p, r in seg.get((gx, gz), ()):
                    if cr(a, b, p)*cr(a, b, r) < 0 and cr(p, r, a)*cr(p, r, b) < 0: return True
    return False
def area(p): return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(p, p[1:]+p[:1]))/2
def simp(p):
    o = []
    for i, b in enumerate(p):
        a = o[-1] if o else p[-1]; c = p[(i+1) % len(p)]
        if math.dist(a, b) < .25: continue
        if abs(cr(a, b, c)) < .06*max(math.dist(a, c), .1): continue
        o.append(b)
    return o
def rings(members):
    segs = [[(g['lat'], g['lon']) for g in m['geometry'] if g] for m in members if m.get('geometry')]
    segs = [s for s in segs if len(s) > 1]; done = []
    while segs:
        r = segs.pop()
        go = True
        while go and r[0] != r[-1]:
            go = False
            for i, s in enumerate(segs):
                if s[0] == r[-1]: r = r + s[1:]
                elif s[-1] == r[-1]: r = r + s[::-1][1:]
                elif s[-1] == r[0]: r = s + r[1:]
                elif s[0] == r[0]: r = s[::-1] + r[1:]
                else: continue
                segs.pop(i); go = True; break
        done.append([xy(*c) for c in r])
    return done
areas = [e for e in load('areas') if e['type'] == 'way'] + load('rel')
blds = [(e['tags'], [xy(g['lat'], g['lon']) for g in e['geometry']][:-1]) for e in load('bld')]
for e in areas:
    if e['type'] == 'relation' and 'building' in e['tags']:
        for r in rings([m for m in e['members'] if m.get('role') == 'outer']): blds.append((e['tags'], r[:-1]))
def num(s):
    try: return float(str(s).replace('m', '').replace(',', '.').split(';')[0])
    except ValueError: return 0
lv = collections.defaultdict(list)
for t, p in blds:
    v = num(t.get('building:levels', 0))
    if 1 < v < 10 and p: lv[int(p[0][0]//80), int(p[0][1]//80)].append(v)
bout = []; npas = 0; bxo = []; bcol = ['']
# toit, matériaux et couleur relevés dans OSM : code = forme | matière du toit << 2 | matériau des murs << 5 | couleur << 8
RS = {'flat': 1, 'mansard': 3, 'gambrel': 3}; RM = {'slate': 1, 'roof_tiles': 2, 'tile': 2, 'metal': 3, 'zinc': 3, 'concrete': 4, 'tar_paper': 4, 'gravel': 4, 'asphalt': 4, 'eternit': 4, 'glass': 5, 'grass': 6}
WM = {'stone': 1, 'limestone': 1, 'brick': 2, 'bricks': 2, 'concrete': 3, 'plaster': 4, 'glass': 5, 'glass;metal': 5, 'metal': 6, 'wood': 7}
def bcode(t):
    sh = t.get('roof:shape', ''); rs = RS.get(sh, 2 if sh and sh not in ('many', 'round', 'dome', 'cone') else 0)
    c = t.get('building:colour', '').strip().lower(); ci = 0
    c = c.split(';')[0].strip(); c = dict(jaune='yellow', blanc='white', blanche='white', rouge='red', gris='grey', grise='grey', noir='black', bleu='blue', vert='green', orange='orange', marron='brown', brun='brown', rose='pink', beige='beige', creme='#f3e9d2', crème='#f3e9d2', ocre='#c8913a').get(c, c)
    if c:
        if c not in bcol: bcol.append(c)
        ci = bcol.index(c)
    return rs | RM.get(t.get('roof:material', ''), 0) << 2 | WM.get(t.get('building:material', ''), 0) << 5 | min(ci, 255) << 8
C0 = xy(47.2145, -1.5580)
for t, p in blds:
    p = simp(p)
    if len(p) < 3: continue
    A = area(p)
    if A < 0: p.reverse(); A = -A
    if A < 9: continue
    x, z = p[0]; b = t['building']; h = num(t.get('height', 0)); v = num(t.get('building:levels', 0))
    dc = math.dist(C0, (x, z)); rnd = (int(abs(x*7.3)+abs(z*3.1)) % 10)/10
    small = b in ('garage','garages','shed','service','carport','hut') or A < 32
    ty = 3 if b in ('industrial','warehouse','hangar') or (A > 2500 and dc > 1300) else 1 if b in ('house','detached','semidetached_house') or (A < 170 and dc > 1150) \
        else 0 if dc < 1150 and z < 560 or dc < 2400 and z < 150 and rnd < .55 else 2   # immeubles nantais en tuffeau : le centre et les faubourgs du XIXe (Chantenay, Saint-Félix, Monselet)
    if not h:
        if v: h = v*3.1 + (1 if v > 1 else 0)
        elif small: h = 2.8
        elif b == 'roof': h = 5
        elif b in ('church','cathedral'): h = 19
        elif ty == 3: h = 8 + 3*rnd
        else:
            near = lv.get((int(x//80), int(z//80)), [])
            if len(near) >= 3: v = sorted(near)[len(near)//2] + (rnd > .7) - (rnd < .15); v = max(1, v)
            elif ty == 0: v = 4 + (rnd > .5)
            elif ty == 1: v = 1 + (rnd > .25)
            else: v = 2 + int(rnd*4) + (A > 350)
            if ty != 0 and A < 110: v = min(v, 3)
            h = v*3.1 + .8
    if h > 45: ty = 5
    n = t.get('name', '')
    base = 0
    if 'Cathédrale' in n and b == 'cathedral': h = 37; ty = 4
    elif b in ('church','castle') or 'Château des Ducs' in n: ty = 4
    if b == 'roof': base = max(0, h - .6); ty = 3
    elif hits(p): npas += 1; base = 4.2 if h > 7 else h - .5
    f = [q(h), ty, q(base), q(p[0][0]), q(p[0][1])]
    for a, c in zip(p, p[1:]): f += [q(c[0])-q(a[0]), q(c[1])-q(a[1])]
    bout.append(f); bxo.append(bcode(t))
print('batiments', len(bout), 'au-dessus de rues', npas)

# ---------- eau, espaces verts, tram ----------
M = 200
def clip(p):
    for ax, lim, sg in ((0, X0-M, 1), (0, X1+M, -1), (1, Z0-M, 1), (1, Z1+M, -1)):
        o = []
        for a, b in zip(p, p[1:]+p[:1]):
            ia, ib = (a[ax]-lim)*sg >= 0, (b[ax]-lim)*sg >= 0
            if ia: o.append(a)
            if ia != ib:
                t = (lim-a[ax])/(b[ax]-a[ax]); o.append((a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])))
        p = o
        if not p: break
    return p
flat = lambda p: [q(v) for c in p for v in c]
water = []; isl = []; green = []; tram = []
for e in areas:
    t = e['tags']
    if e['type'] == 'relation':
        if t.get('natural') == 'water':
            for role, dst in (('outer', water), ('inner', isl)):
                for r in rings([m for m in e['members'] if m.get('role') == role]):
                    c = clip(r)
                    if len(c) > 2: dst.append(flat(c))
        elif t.get('leisure') == 'park':
            for r in rings([m for m in e['members'] if m.get('role') == 'outer']):
                c = clip(simp(r))
                if len(c) > 2: green.append([1]+flat(c))
        continue
    if 'building' in t: continue
    g = [xy(v['lat'], v['lon']) for v in e['geometry']]
    if t.get('railway') == 'tram': tram.append(flat(g)); continue
    if t.get('place') == 'island': continue
    if g[0] != g[-1] or len(g) < 4: continue
    if t.get('natural') == 'water' or t.get('waterway') == 'riverbank':
        c = clip(g[:-1])
        if len(c) > 2: water.append(flat(c))
    else:
        c = clip(simp(g[:-1]))
        if len(c) > 2: green.append([2 if t.get('leisure') == 'pitch' else 1 if t.get('natural') == 'wood' or t.get('landuse') == 'forest' else 0]+flat(c))
names = sorted({w['nm'] for w in ways}); ni = {n: i for i, n in enumerate(names)}
D = dict(box=[q(X0), q(Z0), q(X1), q(Z1)], nodes=[q(v) for p in P for v in p], names=names,
  ways=[[w['c'], (1 if w['ow'] else 0)|(2 if w['rb'] else 0)|(4 if w['no'] or w['pas'] else 0)|(8 if w['br'] else 0)|(16 if w['pv'] else 0)|(w['cy'] << 5),
         q(w['w']), w['ln'], w['ms'], ni[w['nm']]] + [idx[n] for n in w['ns']] for w in ways],
  rbs=rbs, sig=sigOut, cross=sorted(set(cross)), signs=signs, trees=trees, stops=trams, bld=bout, bx=bxo, bcol=bcol[:256],
  water=water, isl=isl, green=green, tram=tram, routes=routes)
s = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
open(out, 'w').write('// Données cartographiques © contributeurs OpenStreetMap, licence ODbL\nwindow.NANTES=' + s + ';\n')
print('Mo', len(s)/1e6, 'eau', [len(x)//2 for x in water][:12], 'iles', len(isl), 'tram', len(tram))
