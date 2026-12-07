"""Le Pentagone (1943), relevé au LiDAR USGS 3DEP VA_NorthernVA_1_B22 (EPT, classe 6 = bâti, ≈ 30 points/m²).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM relation/89605
(-77.0559549, 38.8710072) au sol médian du LiDAR autour du bâtiment (10,97 m).
Les volumes sont des tranches de la grille du bâti à 0,5 m (plus haut point par maille), fermées
de 1 m, ouvertes de 0,5 m, découpées par l'emprise OSM et simplifiées à 0,6 m. Paliers relevés
sur l'histogramme des mailles : toits des liaisons basses à 8,5-9 m, quelques corps à 12,5 m,
égouts des anneaux à 19,5 m, faîtages de 21 à 22,5 m (toits à faible pente rendus en trois gradins).
"""
import json, sys
import numpy as np, shapely
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
from sclib import Script
from raster_poly import fermer, ouvrir, polygones
from local import vers_local
from vue3d.modeles3d import emprises
D = __import__('os').environ.get('WORK', 'work') + '/pent/'
I = json.load(open(D + 'info.json')); L0, B0 = I['ancre']
im = np.load(D + 'bati.npy')
P = shapely.union_all(emprises(json.load(open(D + 'el.json'))))
X, Y = vers_local(np.array(P.exterior.xy[0]), np.array(P.exterior.xy[1]), L0, B0)
EMP = shapely.Polygon(zip(X, Y)).buffer(1.0)
TRANCHES = [(6.0, -1.0, 8.8, 40), (11.0, 8.8, 12.6, 30), (15.0, 12.6, 19.6, 40), (20.2, 19.6, 20.6, 25), (21.0, 20.6, 21.4, 20), (21.8, 21.4, 22.3, 15)]
s = Script(0.0)
total = 0
for k, (seuil, z0, z1, amin) in enumerate(TRANCHES):
    m = ouvrir(fermer(im >= seuil, 2), 1)
    polys = [g.intersection(EMP) for g in polygones(m, -260.0, 260.0, 0.5, simpl=0.6, aire_min=amin)]
    polys = [q for g in polys for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area >= amin]
    for i, q in enumerate(polys):
        q = q.simplify(0.3)
        boucles = [list(q.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in q.interiors]
        s.prisme(f"Tranche {k} {i}", "Pentagone", boucles, z0, z1, monde=True)
    total += sum(q.area for q in polys)
    print(k, seuil, len(polys), 'polygones', round(sum(q.area for q in polys)), 'm²', sum(len(q.exterior.coords) + sum(len(r.coords) for r in q.interiors) for q in polys), 'sommets', file=sys.stderr)
s.couleur(["Pentagone"], "#c9c3b4", "Calcaire", rugo=0.85)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
