"""Plan local (x est, y nord) d'une emprise OSM et de ses building:part, étiquetés par hauteur (PIL)."""
import json, sys
import numpy as np
sys.path.insert(0, '.')
from local import vers_local
from PIL import Image, ImageDraw
from shapely.geometry import Polygon
emp, wid, parts, lon0, lat0, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
d = json.load(open(emp))
nodes = {e['id']: (e['lon'], e['lat']) for e in d['elements'] if e['type'] == 'node'}
w = [e for e in d['elements'] if e['type'] == 'way' and e['id'] == wid][0]
ll = np.array([nodes[n] for n in w['nodes']])
X, Y = vers_local(ll[:, 0], ll[:, 1], lon0, lat0)
P = json.load(open(parts))
res = {}
for e in P['elements']:
    if 'geometry' not in e: continue
    g = np.array([(p['lon'], p['lat']) for p in e['geometry']])
    x, y = vers_local(g[:, 0], g[:, 1], lon0, lat0)
    res[e['id']] = dict(tags=e.get('tags', {}), xy=[(round(float(a), 2), round(float(b), 2)) for a, b in zip(x, y)])
json.dump(dict(emprise=[(round(float(a), 2), round(float(b), 2)) for a, b in zip(X, Y)], parts=res), open(out.replace('.png', '.json'), 'w'))
m = float(max(abs(X).max(), abs(Y).max())) + 10
S = 1400; k = S / (2 * m)
im = Image.new('RGB', (S, S), 'white'); dr = ImageDraw.Draw(im)
f = lambda a, b: (S / 2 + a * k, S / 2 - b * k)
for v in range(-int(m) // 10 * 10, int(m), 10):
    col = (200, 200, 200) if v % 50 else (150, 150, 255)
    dr.line([f(v, -m), f(v, m)], fill=col); dr.line([f(-m, v), f(m, v)], fill=col)
    if v % 50 == 0: dr.text(f(v, -m + 3), str(v), fill='blue'); dr.text(f(-m + 1, v), str(v), fill='blue')
dr.line([f(a, b) for a, b in zip(X, Y)], fill='black', width=3)
for i, (pid, r) in enumerate(res.items()):
    col = tuple(int(c) for c in np.random.RandomState(pid % 9999).randint(0, 200, 3))
    dr.line([f(a, b) for a, b in r['xy']], fill=col, width=1)
    t = r['tags']
    if len(r['xy']) > 3:
        c = Polygon(r['xy']).representative_point()
        dr.text(f(c.x, c.y), f"{pid % 10000}:{t.get('min_height','')}-{t.get('height','')}{t.get('roof:shape','')[:3]}", fill=col)
im.save(out)
print('emprise x', round(float(X.min()), 1), round(float(X.max()), 1), 'y', round(float(Y.min()), 1), round(float(Y.max()), 1))
