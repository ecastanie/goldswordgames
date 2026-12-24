"""Type de cuisine des restaurants, cafés et bars (tag OSM cuisine) -> data/cuisine.js
Usage : python3 build_cuisine.py <overpass.json> <sortie.js>
  overpass.json : nwr[name][amenity~"^(restaurant|fast_food|cafe|bar|pub|ice_cream|biergarten)$"]; out tags center;"""
import json, sys
d = {}
for e in json.load(open(sys.argv[1]))['elements']:
    t = e['tags']; c = t.get('cuisine', '').split(';')[0].strip().lower()
    if c: d[' '.join(t['name'].split())] = c
open(sys.argv[2], 'w', encoding='utf-8').write('// Cuisines © contributeurs OpenStreetMap, licence ODbL\nwindow.NANTES_CUISINE=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(d), 'lieux avec cuisine')
