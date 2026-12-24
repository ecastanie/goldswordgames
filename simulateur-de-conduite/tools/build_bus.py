"""Compile les lignes de bus Naolib (relations OSM route=bus) en data/bus.js.
Chaque sens de ligne devient une suite de carrefours du réseau routier du jeu
et une liste d'arrêts réels (nom, position).
Usage : python3 build_bus.py <routes.json> <arrets.json> <data/nantes.js> <sortie.js>
  routes.json : Overpass  rel[route=bus][network~"Naolib|TAN"]; out body; >; out skel qt;
  arrets.json : Overpass  node(r:"platform") ... ; out tags center;"""
import json, math, sys, collections
rf, pf, nf, out = sys.argv[1:5]
LA0, LO0 = 47.2145, -1.5550
KY = 111132.0; KX = 111320.0 * math.cos(math.radians(LA0))
def xy(la, lo): return ((lo - LO0) * KX, -(la - LA0) * KY)

D = json.loads(open(nf, encoding='utf-8').read().split('=', 1)[1].rstrip().rstrip(';'))
N = D['nodes']; n = len(N) // 2
cell = collections.defaultdict(list)
for i in range(n): cell[(N[2*i] // 40, N[2*i+1] // 40)].append(i)
def near(x, z, r=3.0):
    X, Z = x * 10, z * 10; best, bd = None, r * 10
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for i in cell.get((int(X // 40) + a, int(Z // 40) + b), ()):
                d = math.hypot(N[2*i] - X, N[2*i+1] - Z)
                if d < bd: best, bd = i, d
    return best

els = json.load(open(rf))['elements']
nodes = {e['id']: xy(e['lat'], e['lon']) for e in els if e['type'] == 'node'}
ways = {e['id']: e['nodes'] for e in els if e['type'] == 'way'}
plat = {}
for e in json.load(open(pf))['elements']:
    t = e.get('tags', {}); c = (e['lat'], e['lon']) if 'lat' in e else (e['center']['lat'], e['center']['lon']) if 'center' in e else None
    if c and t.get('name'): plat[(e['type'], e['id'])] = (xy(*c), t['name'], t.get('shelter') == 'yes', t.get('bench') == 'yes')

def chain(ids):
    """ways -> suite de noeuds OSM. Les relations OSM sont parfois dans le désordre : à chaque bout,
    on prend le premier way restant (dans l'ordre de la relation) qui se raccorde ; sinon on saute (le jeu comble le trou)."""
    ws = [ways[w] for w in ids if ways.get(w)]; left = list(range(len(ws))); seq = []
    while left:
        if not seq:
            k = left.pop(0); p = ws[k]
            nx = ws[left[0]] if left else None
            if nx and p[0] in (nx[0], nx[-1]): p = p[::-1]
            seq = list(p); first = len(seq); continue
        e = seq[-1]; hit = None
        for k in left:
            p = ws[k]
            if p[0] == e: hit = (k, p); break
            if p[-1] == e: hit = (k, p[::-1]); break
        if hit is None and len(seq) == first and len(left) > 0:          # le premier way était à l'envers
            for k in left:
                p = ws[k]
                if seq[0] in (p[0], p[-1]): seq.reverse(); break
            else: k = None
            if k is not None: continue
        if hit is None:                                # trou : le way le plus proche parmi les suivants, dans le bon sens
            ex = nodes.get(e); best = None
            for r, k in enumerate(left[:10]):
                for p in (ws[k], ws[k][::-1]):
                    q = nodes.get(p[0]); dd = math.dist(ex, q) + r * 20 if ex and q else 1e9 + r
                    if best is None or dd < best[0]: best = (dd, k, p)
            _, k, p = best; seq += p; left.remove(k); continue
        k, p = hit; left.remove(k); seq += p[1:]
    return seq

lines, names, nid = [], [], {}
def name_id(s):
    if s not in nid: nid[s] = len(names); names.append(s)
    return nid[s]
seen = set()
for r in (e for e in els if e['type'] == 'relation'):
    t = r['tags']; ref = t.get('ref', '')
    if not ref or ref.startswith('N') or ref.startswith('E') or 'Aléop' in t.get('network', ''): continue
    seq = chain([m['ref'] for m in r['members'] if m['type'] == 'way' and m['role'] in ('', 'forward', 'backward')])
    path = []
    for o in seq:
        if o not in nodes: continue
        i = near(*nodes[o])
        if i is None: continue
        if not path or path[-1] != i: path.append(i)
    if len(path) < 20: continue
    L = sum(math.hypot(N[2*b] - N[2*a], N[2*b+1] - N[2*a+1]) / 10 for a, b in zip(path, path[1:]))
    if L < 1500: continue
    key = (ref, path[0], path[-1])
    if key in seen: continue
    seen.add(key)
    stops = []
    for m in r['members']:
        if m['role'] not in ('platform', 'platform_entry_only', 'platform_exit_only'): continue
        p = plat.get((m['type'], m['ref']))
        if not p: continue
        (x, z), nm, sh, be = p
        if any(abs(s[0] - round(x * 10)) < 30 and abs(s[1] - round(z * 10)) < 30 for s in stops): continue
        stops.append([round(x * 10), round(z * 10), name_id(nm), sh + 2 * be])
    lines.append(dict(ref=ref, col=t.get('colour', '#7cc242'), tc=t.get('text_colour', '#ffffff'), fr=t.get('from', ''), to=t.get('to', ''), path=path, stops=stops))
lines.sort(key=lambda l: (not l['ref'].startswith('C'), len(l['ref']), l['ref']))
print(len(lines), 'sens de lignes :', ' '.join(f"{l['ref']}>{l['to']}({len(l['stops'])})" for l in lines))
with open(out, 'w', encoding='utf-8') as f:
    f.write('// Lignes de bus Naolib © contributeurs OpenStreetMap, licence ODbL\n')
    f.write('window.NANTES_BUS=' + json.dumps(dict(names=names, lines=lines), ensure_ascii=False, separators=(',', ':')) + ';\n')
