"""Flatiron Building (Daniel Burnham, 1902), relevé au LiDAR USGS 3DEP NY_NewYorkCity (EPT, 2017,
≈ 4 points/m² ; classe 1 = sursol, 2 = sol).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/264768896
(-73.9896529, 40.7410024) au niveau de la rue (sol LiDAR médian 12,59 m NAVD88, rues à ±0,1 m).
Relevé (distance au contour OSM des points du toit, médianes par bande de 0,5 m ; façades par tranches de 6 m) :
- le contour OSM est celui de la grande corniche : les façades sont 1,45 m en retrait, de la rue à 80 m ;
- dessus de la grande corniche à 86,0 m, sur 1,5 m de large ;
- mur de l'attique (21e étage) dans le plan des façades, parapet à 89,4 m sur 1 m d'épaisseur,
  chemin de ronde à 87,0 m derrière lui ;
- penthouse du 22e étage (1905) en retrait de 3,7 m, toit à 91,4 m ; deux édicules jusqu'à 94 m au sud.
Cotes publiées : 22 étages, 87 m (285 ft) ; base rustiquée sur 4 étages, bandeau au 18e.
"""
import json, sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
from shapely.geometry import Polygon
from sclib import Script
from local import vers_local
from vue3d.modeles3d import emprises

D = __import__('os').environ.get('WORK', 'work') + '/flat/'
L0, B0 = -73.98965289451375, 40.74100241593327
p = emprises(json.load(open(D + 'el.json')))[0]
X, Y = vers_local(np.array(p.exterior.xy[0]), np.array(p.exterior.xy[1]), L0, B0)
P = Polygon(zip(X, Y)).simplify(0.05)

def anneau(d):
    """Contour décalé de d (négatif = vers l'intérieur), angles vifs, sommets à 5 cm au moins."""
    q = P.buffer(d, join_style=2, mitre_limit=4.0).simplify(0.05)
    pts, vu = [], None
    for a, b in list(q.exterior.coords)[:-1]:
        k = (round(a * 1000), round(b * 1000))
        if vu is None or abs(k[0] - vu[0]) + abs(k[1] - vu[1]) > 50:
            pts.append((float(a), float(b))); vu = k
    return pts

s = Script(0.0)
F = "Flatiron"
FA = -1.45                                   # plan des façades
s.prisme("Façades", F, [anneau(FA)], -1.0, 80.6, monde=True)
s.prisme("Base rustiquée", F, [anneau(FA + 0.2)], -1.0, 16.4, monde=True)
s.prisme("Bandeau du 4e", F, [anneau(FA + 0.55)], 16.4, 17.2, monde=True)
s.prisme("Bandeau du 18e", F, [anneau(FA + 0.35)], 64.05, 64.95, monde=True)
# grande corniche : modillons (évasement), puis larmier jusqu'au contour OSM
s.prisme("Modillons", F, [anneau(FA)], 80.6, 84.4, monde=True, taper=20.0)
s.prisme("Larmier", F, [anneau(0.0)], 84.3, 86.0, monde=True)
# attique : mur dans le plan des façades, chemin de ronde, parapet
s.prisme("Attique", F, [anneau(FA)], 85.9, 87.0, monde=True)
s.prisme("Parapet", F, [anneau(FA), anneau(FA - 1.0)], 86.9, 89.4, monde=True)
s.prisme("Penthouse", F, [anneau(-3.7)], 86.9, 91.4, monde=True)
s.prisme("Corniche du penthouse", F, [anneau(-3.45)], 91.0, 91.5, monde=True)
s.rect("Édicule sud", F, -13.0, -8.5, -9.5, -5.5, 91.3, 94.0)       # rect(a0, a1, b0, b1) : a = nord, b = est
s.rect("Édicule nord", F, -8.5, -3.5, -6.0, 0.0, 91.3, 93.8)

# fenêtres : sur chaque grand pan droit des façades, une rangée par étage (5e au 20e, et 2e au 4e)
G = Polygon(anneau(FA))
cs = list(G.exterior.coords)
fen = 0
for (x0, y0), (x1, y1) in zip(cs[:-1], cs[1:]):
    L = float(np.hypot(x1 - x0, y1 - y0))
    if L < 12: continue
    tx, ty = (x1 - x0) / L, (y1 - y0) / L
    n = int((L - 2.0) // 1.95)
    marge = (L - n * 1.95) / 2
    boucles = []
    etages = [5.2, 8.9, 12.6] + [18.2 + 3.62 * k for k in range(17)]
    for z in etages:
        hz = 2.1 if z > 17 else 2.3
        for i in range(n):
            u = -L / 2 + marge + i * 1.95 + 0.4
            boucles.append([(u, z), (u + 1.15, z), (u + 1.15, z + hz), (u, z + hz)])
    m = int((L - 2.0) // 3.9); mg = (L - m * 3.9) / 2
    for i in range(m):          # vitrines du rez-de-chaussée
        u = -L / 2 + mg + i * 3.9 + 0.45
        boucles.append([(u, 0.4), (u + 3.0, 0.4), (u + 3.0, 4.0), (u, 4.0)])
    fen += len(boucles)
    s.vertical(f"Fenêtres {len(s.L)}", F, ((x0 + x1) / 2, (y0 + y1) / 2, 0.0), (tx, ty), boucles, 0.7, operation="cut")
s.prisme("Vitrages", "Vitrages", [anneau(FA - 0.3)], 0.5, 80.4, monde=True)
s.couleur([F], "#d9ccb2", "Calcaire et terre cuite", rugo=0.85)
s.couleur(["Vitrages"], "#2a3036", "Verre", metal=0.1, rugo=0.3)
print(s.ecrire(sys.argv[1]), "commandes,", fen, "fenêtres", file=sys.stderr)
