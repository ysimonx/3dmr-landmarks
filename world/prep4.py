"""Ancre (règle de la vue), emprise et building:part OSM en coordonnées locales, pour la série 4."""
import json, sys
import numpy as np
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign')); sys.path.insert(0, '.')
from vue3d.modeles3d import element_osm, emprises, ancre
from local import vers_local
from shapely.geometry import Polygon
k, cle = sys.argv[1], sys.argv[2]
el = element_osm(cle); json.dump(el, open(f'{k}/el.json', 'w'))
polys = emprises(el); lon0, lat0 = ancre(el, polys)
def loc(coords):
    a = np.array(coords); x, y = vers_local(a[:, 0], a[:, 1], lon0, lat0); return [(round(float(u), 2), round(float(v), 2)) for u, v in zip(x, y)]
emp = [loc(list(p.exterior.coords)) for p in polys]
m = json.load(open(f'{k}/map.json'))['elements']
nd = {e['id']: (e['lon'], e['lat']) for e in m if e['type'] == 'node'}
parts = []
for e in m:
    t = e.get('tags', {})
    if e['type'] == 'way' and 'building:part' in t and e['nodes'][0] == e['nodes'][-1] and all(n in nd for n in e['nodes']):
        c = loc([nd[n] for n in e['nodes']]); P = Polygon(c)
        if P.area < 0.5: continue
        parts.append({'id': e['id'], 'tags': {a: t[a] for a in t if a in ('name', 'building:part', 'height', 'min_height', 'roof:shape', 'roof:height', 'building:colour', 'roof:colour', 'building:material', 'roof:material', 'building:levels')},
                      'c': [round(P.centroid.x, 2), round(P.centroid.y, 2)], 'aire': round(P.area, 1), 'r_eq': round((P.area / np.pi) ** 0.5, 2), 'pts': c})
json.dump({'lon0': lon0, 'lat0': lat0, 'emprise': emp, 'parts': parts}, open(f'{k}/prep.json', 'w'))
print(k, cle, 'ancre', repr(lat0), repr(lon0), 'emprises', len(emp), [round(Polygon(e).area) for e in emp], 'bbox', [round(v, 1) for v in Polygon(emp[0]).bounds] if emp else None, 'parts', len(parts))
for p in sorted(parts, key=lambda p: -float(p['tags'].get('height', 0) or 0)):
    print(' ', p['id'], p['tags'].get('name', '')[:22], p['tags'].get('building:part'), 'h', p['tags'].get('height'), 'mh', p['tags'].get('min_height'), p['tags'].get('roof:shape'), p['tags'].get('roof:height'), p['tags'].get('roof:colour') or p['tags'].get('building:colour') or '', 'c', p['c'], 'A', p['aire'], 'r', p['r_eq'])
