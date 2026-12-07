"""Burj Khalifa (SOM, Adrian Smith, Bill Baker, 2010), d'après l'emprise et les building:part OSM.

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/446646206
(55.2741570, 25.1972079) au niveau du sol.
- Pas de LiDAR libre à Dubaï. Les 37 building:part OSM découpent le plan en Y (ailes aux caps
  ≈ 65°, 187° et 307°) en morceaux d'une hauteur chacun : le plan d'un gradin est l'union des
  parties plus hautes que lui (vérifié : un seul morceau, sans trou, à chaque niveau ; union au
  sol = l'emprise, 7 595 m²). 28 niveaux de 15 à 760 m, retraits en spirale d'aile en aile
  (35, 70, 105, 130… 520 m), puis le noyau qui se resserre.
- Hauteurs des parties : celles d'OSM (rondes, estimées par les contributeurs) ; sommet 828 m
  (publié, hauteur architecturale). Flèche d'acier de 760 à 828 m, effilée.
"""
import json, math, sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script
from local import vers_local
from shapely.geometry import Polygon
from shapely.ops import unary_union

D = __import__('os').environ.get('WORK', 'work') + '/burj/'
L0, B0 = json.load(open(D + 'info.json'))['ancre']
parts = []
for el in json.load(open(D + 'autour.json'))['elements']:
    t = el.get('tags', {})
    if t.get('building:part') != 'yes' or not t.get('height'): continue
    x, y = vers_local(np.array([g['lon'] for g in el['geometry']]), np.array([g['lat'] for g in el['geometry']]), L0, B0)
    parts.append((float(t['height'].replace(' m', '')), Polygon(list(zip(x, y))).buffer(0)))
hs = sorted(set(h for h, _ in parts))
s = Script(0.0)
C = "Burj Khalifa"
bas = 0.0
for z1 in hs:
    if z1 > 760: break
    U = unary_union([p for h, p in parts if h >= z1]).buffer(0.1, join_style=2).buffer(-0.1, join_style=2).simplify(0.08)
    pts = [(round(float(a), 3), round(float(b), 3)) for a, b in list(U.exterior.coords)[:-1]]
    # supprime les sommets doublés après arrondi au mm
    net = [p for i, p in enumerate(pts) if math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 0.01]
    s.prisme(f"Gradin {z1:g}", C, [net], bas - (0.0 if bas == 0 else 0.05), z1, monde=True)
    bas = z1
s.poly_reg("Flèche", "Flèche", 1.3, -0.1, 2.2, 8, 755.0, 828.0, taper=-math.degrees(math.atan((2.2 - 0.25) / 73.0)))
s.couleur([C], "#9db3c6", "Verre réfléchissant", metal=0.7, rugo=0.18)
s.couleur(["Flèche"], "#c9cdd2", "Inox", metal=0.9, rugo=0.3)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
