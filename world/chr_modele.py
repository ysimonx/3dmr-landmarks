"""Chrysler Building (1930), relevé au LiDAR USGS 3DEP NY_NewYorkCity (EPT, ≈ 4 points/m²).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/42500770
(-73.9753613, 40.7516182) au niveau de la rue (sol LiDAR médian 12,6 m).
Axes : a au cap 29° (grille de Manhattan), b au cap 119°. Gradins relevés (dessus = tranche de 0,5 m
la plus dense, étendue p1-p99 des points de la tranche) :
socle (emprise OSM) jusqu'à 56,0 m ; 80,0 ; 90,5 ; 103,0 ; fût de 34 × 28 m jusqu'à 203,5 m (aigles du
61e étage aux angles) ; 231,0 m ; couronne de sept arcs emboîtés par face, centrée en (−0,6 ; 1,4),
arcs elliptiques ; demi-largeur 9,3 m à 240 m, 7 à 261 m, 4,7 à 272 m (dernier point LiDAR 288,7 m) ;
flèche jusqu'à 318,9 m (publiée ; le nuage clairsemé ne la voit pas).
"""
import json, math, sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
from sclib import Script
from local import vers_local
from vue3d.modeles3d import emprises

D = __import__('os').environ.get('WORK', 'work') + '/chr/'
L0, B0 = -73.97536127468435, 40.7516182080439
p = emprises(json.load(open(D + 'el.json')))[0]
X, Y = vers_local(np.array(p.exterior.xy[0]), np.array(p.exterior.xy[1]), L0, B0)
socle = [(float(x), float(y)) for x, y in zip(X[:-1], Y[:-1])]

s = Script(29.0)
B = "Chrysler"
s.prisme("Socle", B, [socle], -1.0, 56.0, monde=True)
GRADINS = [  # (z0, z1, a0, a1, b0, b1)
    (56.0, 80.0, -24.5, 24.7, -23.6, 26.2),
    (80.0, 90.5, -21.9, 22.4, -21.0, 23.7),
    (90.5, 103.0, -21.3, 21.5, -14.8, 17.6),
    (103.0, 203.5, -17.0, 17.1, -12.7, 15.3),
    (203.5, 231.0, -13.3, 13.7, -12.0, 14.9),
]
for i, (z0, z1, a0, a1, b0, b1) in enumerate(GRADINS):
    s.rect(f"Gradin {i + 1}", B, a0, a1, b0, b1, z0 - 0.2, z1)
# aigles du 61e étage : têtes en acier qui pointent en diagonale aux quatre angles du gradin de 203,5 m
AC, BC = -0.6, 1.4
for sa, sb in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    a = 17.0 if sa > 0 else -17.0; b = 15.3 if sb > 0 else -12.7
    da, db = sa / math.sqrt(2), sb / math.sqrt(2)
    a, b = a - 1.0 * da, b - 1.0 * db   # ancrée dans le gradin
    pts = [(a - 0.9 * db, b + 0.9 * da), (a + 5.0 * da - 0.5 * db, b + 5.0 * db + 0.5 * da),
           (a + 5.0 * da + 0.5 * db, b + 5.0 * db - 0.5 * da), (a + 0.9 * db, b - 0.9 * da)]
    s.prisme(f"Aigle {sa}{sb}", B, [pts], 203.3, 205.5)
# radiateurs du 31e étage (103 m) : chapeaux ailés aux angles du gradin
for sa, sb in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
    a = 21.5 if sa > 0 else -21.3; b = 17.6 if sb > 0 else -14.8
    s.rect(f"Radiateur {sa}{sb}", B, min(a, a - 2.4 * sa), max(a, a - 2.4 * sa), min(b, b - 2.4 * sb), max(b, b - 2.4 * sb), 102.8, 106.0)
# couronne : sept arcs emboîtés sur chaque face ; chaque gradin = union de deux murs en arc croisés
cx, cy = s.xy(AC, BC)
def arc(w, zb, zs, h):
    pts = [(-w, zb), (w, zb), (w, zs)]
    for k in range(1, 20):
        t = math.pi * k / 20; pts.append((w * math.cos(t), zs + h * math.sin(t)))
    pts.append((-w, zs))
    return pts
# arcs elliptiques 1,5 fois plus hauts que larges, sommets de 251 à 283 m : chaque arc dépasse le
# suivant, en retrait, comme les rayons du soleil de la couronne ; demi-largeurs sur le LiDAR
# (9,3 à 240 m, ≈ 7 à 250-261 m, 4,8 à 265-272 m)
LARG = [9.3, 8.4, 7.5, 6.6, 5.6, 4.5, 3.3]
for i, w in enumerate(LARG):
    zt = 251.0 + 32.0 * i / 6; h = 1.5 * w; zs = zt - h
    corps = f"Couronne {i + 1}"
    s.vertical(f"Arc b {i + 1}", corps, (cx, cy, 0), s.eb, [arc(w, 230.8, zs, h)], 2 * w)
    s.vertical(f"Arc a {i + 1}", corps, (cx, cy, 0), s.ea, [arc(w, 230.8, zs, h)], 2 * w)   # union : quatre faces en arc, encoche en V aux angles
# fenêtres triangulaires en rayons de soleil : la bande visible d'un arc est au-dessus de l'arc de
# devant (plus large, plus bas) ; base sur l'arc, pointe vers son centre, jusqu'aux 3/4 de la bande
def ell(i):
    w = LARG[i]; zt = 251.0 + 32.0 * i / 6; h = 1.5 * w; return w, zt - h, h
def cache(i, u, z):
    w, zs, h = ell(i); return abs(u) < w and (z < zs or (u / w) ** 2 + ((z - zs) / h) ** 2 < 1)
for i in range(1, 7):
    w, zs, h = ell(i)
    boucles = []
    for k in range(9):
        t0 = math.pi * (0.1 + 0.8 * k / 8)
        sur = lambda t, m: (w * math.cos(t) * (1 - m / w), zs + h * math.sin(t) * (1 - m / h))
        O = sur(t0, 0.0); s_in = 1.0
        while s_in > 0 and not cache(i - 1, O[0] * s_in, zs + (O[1] - zs) * s_in): s_in -= 0.01
        if 1 - s_in < 0.12: continue
        sa = 1 - 0.75 * (1 - s_in)
        boucles.append([sur(t0 - 0.04, 0.3), sur(t0 + 0.04, 0.3), (O[0] * sa, zs + (O[1] - zs) * sa)])
    if not boucles: continue
    for nf, (nx, ny) in enumerate((s.ea, s.eb, (-s.ea[0], -s.ea[1]), (-s.eb[0], -s.eb[1]))):
        o = (cx + nx * w, cy + ny * w, 0)
        s.vertical(f"Fenêtres {i + 1}.{nf}", "Fenêtres", o, (-ny, nx), boucles, 0.3)
s.poly_reg("Flèche", "Flèche", AC, BC, 1.3, 8, 281.0, 318.9, rot=math.pi / 8, taper=-1.8)
s.couleur(["Fenêtres"], "#23272c", "Verre", metal=0.3, rugo=0.2)
s.couleur([B], "#d8d4cb", "Brique blanche", rugo=0.85)
s.couleur([f"Couronne {i + 1}" for i in range(7)] + ["Flèche"], "#c3c8cc", "Acier Nirosta", metal=0.6, rugo=0.3)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
