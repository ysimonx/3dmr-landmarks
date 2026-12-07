import json, sys, math
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign')); sys.path.insert(0, '.')
from osmmap import charger
from local import vers_local
from vue3d.modeles3d import emprises, ancre
import numpy as np
from shapely.geometry import Polygon
el = charger(sys.argv[1]); cle = int(sys.argv[2]); rayon = float(sys.argv[3])
E = {e['id']: e for e in el if e['type'] == 'way'}
t = E[cle]; P = emprises(t); L0, B0 = ancre(t, P)
print('ancre', repr(L0), repr(B0), 'tags', t['tags'])
X, Y = vers_local(np.array(P[0].exterior.xy[0]), np.array(P[0].exterior.xy[1]), L0, B0)
pe = Polygon(list(zip(X, Y))); print('emprise aire', round(pe.area, 1), 'bbox', [round(v, 1) for v in pe.bounds], 'sommets', len(X) - 1)
json.dump({'cle': f'way/{cle}', 'ancre': [L0, B0], 'emprise': list(zip(X.tolist(), Y.tolist()))}, open(sys.argv[4], 'w'))
parts = []
for e in el:
    tg = e.get('tags', {})
    if e['type'] != 'way' or 'building:part' not in tg: continue
    g = e['geometry']
    x, y = vers_local(np.array([p['lon'] for p in g]), np.array([p['lat'] for p in g]), L0, B0)
    if len(x) < 4: continue
    p = Polygon(list(zip(x, y))).buffer(0)
    c = p.centroid
    if math.hypot(c.x, c.y) > rayon: continue
    r_eq = math.sqrt(p.area / math.pi)
    parts.append({'id': e['id'], 'min': float(tg.get('min_height', 0)), 'max': float(tg.get('height', 0)), 'cx': c.x, 'cy': c.y, 'aire': p.area, 'r_eq': r_eq, 'tags': tg, 'poly': list(zip(x.tolist(), y.tolist()))})
parts.sort(key=lambda q: (q['min'], q['max']))
for q in parts:
    print(q['id'], q['min'], q['max'], 'c', round(q['cx'], 1), round(q['cy'], 1), 'aire', round(q['aire'], 1), 'r_eq', round(q['r_eq'], 2), 'dist', round(math.hypot(q['cx'], q['cy']), 1), {k: v for k, v in q['tags'].items() if k not in ('building:part', 'height', 'min_height')})
json.dump(parts, open(sys.argv[4].replace('.json', '-parts.json'), 'w'))
