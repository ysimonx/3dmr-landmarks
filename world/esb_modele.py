"""Empire State Building (1931), relevé au LiDAR USGS 3DEP NY_NewYorkCity (EPT, ≈ 4 points/m²).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/34633854
(-73.9856588, 40.7484420) au niveau de la rue (sol LiDAR médian 15,0 m).
Axes du bâtiment : a au cap 29,2° (le long de la 5e Avenue, côté de 59,5 m), b au cap 119,2°
(34e Rue, côté de 129,5 m) ; emprise OSM pour le socle.

Gradins relevés (étendue p1-p99 des points par tranche de 6 à 8 m, dessus = tranche la plus dense) :
socle jusqu'à 22,1 m ; 35,4 m ; 76,8 m ; 91,8 m ; 111,1 m (médianes des points de chaque terrasse) ; fût 40,1 × 55,8 m jusqu'à 262 m ; 295 ; 312 ;
terrasse du 86e à 319 m (publiée 320 m) ; 332 m ; mât d'amarrage jusqu'à 379 m (102e : 373 m) ;
antenne jusqu'à 443,2 m (publiée ; dernier point LiDAR 440 m).
"""
import json, sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
from sclib import Script
from local import vers_local
from vue3d.modeles3d import emprises

D = __import__('os').environ.get('WORK', 'work') + '/esb/'
L0, B0 = -73.98565881477674, 40.74844200286989
p = emprises(json.load(open(D + 'el.json')))[0]
X, Y = vers_local(np.array(p.exterior.xy[0]), np.array(p.exterior.xy[1]), L0, B0)
socle = [(float(x), float(y)) for x, y in zip(X[:-1], Y[:-1])]

s = Script(29.2)
s.prisme("Socle", "Empire State", [socle], -1.0, 22.1, monde=True)
GRADINS = [  # (z0, z1, a0, a1, b0, b1)
    (22.1, 35.4, -25.5, 28.6, -46.5, 64.0),
    (35.4, 76.8, -21.0, 24.4, -46.6, 48.3),
    (76.8, 91.8, -21.0, 24.4, -35.2, 35.5),
    (91.8, 111.1, -20.0, 20.0, -34.5, 29.0),
    (111.1, 262.0, -20.2, 19.9, -27.8, 28.0),
    (262.0, 295.7, -18.6, 18.0, -25.8, 26.0),
    (295.7, 312.6, -16.5, 15.0, -23.5, 24.5),
    (312.6, 319.0, -14.5, 13.1, -20.9, 21.6),
    (319.0, 332.0, -10.6, 9.1, -14.0, 15.0),
]
for i, (z0, z1, a0, a1, b0, b1) in enumerate(GRADINS):
    s.rect(f"Gradin {i + 1}", "Empire State", a0, a1, b0, b1, z0 - 0.2, z1)
# Pilastres du fût : les bandes verticales en saillie qui font l'allure de la tour (4 par grande face,
# 3 par petite), de 1,2 m de large et 0,5 m de saillie, du 30e au 72e étage.
for bb in (-20.0, -7.0, 7.0, 20.0):
    for sgn in (-1, 1):
        a = (19.9 if sgn > 0 else -20.2)
        s.rect(f"Pilastre a{sgn} {bb}", "Empire State", min(a, a + sgn * 0.5), max(a, a + sgn * 0.5), bb - 0.6, bb + 0.6, 111.0, 262.0)
for aa in (-10.0, 0.0, 10.0):
    for sgn in (-1, 1):
        b = (28.0 if sgn > 0 else -27.8)
        s.rect(f"Pilastre b{sgn} {aa}", "Empire State", aa - 0.6, aa + 0.6, min(b, b + sgn * 0.5), max(b, b + sgn * 0.5), 111.0, 262.0)
# mât d'amarrage : octogone qui se resserre, puis lanterne et antenne
AC, BC = -0.6, 0.4
s.poly_reg("Mât d'amarrage", "Empire State", AC, BC, 7.4, 8, 331.8, 372.0, rot=0.3927, taper=-1.8)
s.poly_reg("Couronne du 102e", "Empire State", AC, BC, 5.6, 8, 371.8, 379.0, rot=0.3927, taper=-6.0)
s.poly_reg("Pied de l'antenne", "Antenne", AC, BC, 2.2, 12, 378.8, 387.0, taper=-4.0)
s.poly_reg("Antenne", "Antenne", AC, BC, 1.2, 12, 386.8, 443.2, taper=-0.95)
s.couleur(["Empire State"], "#cdc6b5", "Calcaire de l'Indiana", rugo=0.85)
s.couleur(["Antenne"], "#9a9a96", "Acier", metal=0.6, rugo=0.4)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
