"""Taipei 101 (C.Y. Lee & Partners, 2004), d'après les cotes publiées et l'emprise OSM way/1159328965
et ses building:part (sans LiDAR libre dans le pipeline).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (121.5644968, 25.0339726)
au niveau du sol. L'élément OSM est tout l'ensemble (tour et centre commercial) : la tour est à
(+31,55 ; −33,7) m de l'ancre (centre de la building:part 198637969 et de la flèche 615183623).
- Axes : côtés de l'emprise aux caps 1,2° et 91,2°.
- Tour (part 198637969, jusqu'à 386 m) : 54,7 m de côté au sol, angles en double redan (publié : « double
  stairstep corner ») ; socle pyramidal jusqu'au 26e étage (≈ 120 m, disques « pièces » sur chaque face) ;
  huit modules de huit étages (27e-90e), évasés vers le haut (5°), de 120 à 391,8 m (terrasse du 91e,
  publiée 391,8 m ; part 386-390,6) : 33,7 m chacun ; ornements ruyi (≥ 8 m publiés) simplifiés au pied
  de chaque module.
- Sommet : part 615183622 (21,2 m de côté, 390,6-439), 615184269 (Ø 14,6, 439-448), toit publié 449,2 m ;
  flèche (part 615183623, Ø 2,1) jusqu'à 508,2 m (publié).
- Centre commercial : parts 64566862 (30 m), 1159328963 et 1159328964 (25 m), toit en ruyi 615183624
  (30-42 m) simplifié en bandeau plat.
"""
import json, math, sys
import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, mm
from local import vers_local

D = __import__('os').environ.get('WORK', 'work') + '/'
L0, B0 = 121.56449684580079, 25.03397262017099
TC = (31.55, -33.7)
s = Script(1.2, TC)

def carre_redans(h, r):
    """Carré de demi-côté h, chaque angle en double redan de pas r, en (a, b)."""
    coin = [(h, h - 2 * r), (h - r, h - 2 * r), (h - r, h - r), (h - 2 * r, h - r), (h - 2 * r, h)]
    pts = []
    for k in range(4):
        for a, b in coin:
            for _ in range(k): a, b = -b, a
            pts.append((a, b))
    return pts

T = "Tour"
# socle pyramidal : 54,7 m au sol, 47 m au 26e étage
Z_SOCLE, H0, H1 = 120.0, 27.35, 23.5
s.prisme("Socle", T, [carre_redans(H0, 2.4)], -0.5, Z_SOCLE, taper=-math.degrees(math.atan((H0 - H1) / Z_SOCLE)))
# huit modules de huit étages, évasés de 5°
PENTE = math.radians(5.0)
Z_HAUT = 391.8
HM = (Z_HAUT - Z_SOCLE) / 8
hb = 23.7 - HM * math.tan(PENTE)          # demi-côté au pied d'un module (sommet : 23,7 m, part 615183621)
for k in range(8):
    z0 = Z_SOCLE + k * HM
    s.prisme(f"Module {k + 1}", T, [carre_redans(hb, 2.0)], z0 - 0.2, z0 + HM, taper=5.0)
# sommet et flèche
s.prisme("Étages 91-101", T, [carre_redans(10.6, 1.2)], Z_HAUT - 0.2, 439.0)
s.poly_reg("Couronne", T, 0, 0, 7.4, 16, 438.8, 449.2, taper=-12.0)
s.poly_reg("Flèche", "Flèche", 0, 0, 1.6, 12, 449.0, 508.2, taper=-1.0)
for i, z in enumerate((462.0, 474.0, 486.0)):
    r = 1.6 - (z - 449.0) * math.tan(math.radians(1.0)) + 0.5
    s.poly_reg(f"Anneau {i + 1}", "Flèche", 0, 0, r, 12, z, z + 1.2)

# pièces (disques) au haut du socle et ruyi au pied de chaque module, une par face
def ruyi(hauteur):
    k = hauteur / 6.4
    # tête de ruyi : trois lobes de nuage sur une pointe tournée vers le bas (sans tige)
    f = unary_union([Point(0, 4.4 * k).buffer(1.9 * k, 16), Point(-2.1 * k, 3.6 * k).buffer(1.5 * k, 16),
                     Point(2.1 * k, 3.6 * k).buffer(1.5 * k, 16),
                     Polygon([(-3.4 * k, 3.3 * k), (3.4 * k, 3.3 * k), (0, 0)])])
    return [(float(x), float(y)) for x, y in list(f.exterior.coords)[:-1]]
RUYI = ruyi(8.0)
orn = []
for face in range(4):
    cap = 1.2 + 90 * face
    t = math.radians(cap); n = (math.sin(t), math.cos(t)); xd = (math.cos(t), -math.sin(t))
    # pièce : disque de 10 m sur la face du socle, centré à 110 m
    zc = 110.0; d = H0 - (H0 - H1) * zc / Z_SOCLE + 0.15
    o = (TC[0] + d * n[0], TC[1] + d * n[1], zc)
    disque = [(5.0 * math.cos(2 * math.pi * i / 32), 5.0 * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    trou = [(1.1, 1.1), (-1.1, 1.1), (-1.1, -1.1), (1.1, -1.1)]
    nom = f"Pièce {face + 1}"; orn.append(nom)
    s.vertical(nom, nom, o, xd, [disque, trou], 0.8)
    for k in range(8):
        z0 = Z_SOCLE + k * HM + 0.6
        d = hb + (3.9 + 0.6) * math.tan(PENTE) + 0.1
        o = (TC[0] + d * n[0], TC[1] + d * n[1], z0)
        nom = f"Ruyi {face + 1}.{k + 1}"; orn.append(nom)
        s.vertical(nom, nom, o, xd, [RUYI], 0.8)

# centre commercial, d'après les building:part OSM
parts = {e['id']: e for e in json.load(open(D + 'parts.json'))['elements']}
def poly(i):
    g = parts[i]['geometry']
    X, Y = vers_local(np.array([p['lon'] for p in g]), np.array([p['lat'] for p in g]), L0, B0)
    p = Polygon(zip(X, Y)).buffer(0)
    return [(float(x), float(y)) for x, y in list(p.exterior.coords)[:-1]]
M = "Centre commercial"
s.prisme("Mall 30 m", M, [poly(64566862)], -0.5, 30.0, monde=True)
s.prisme("Mall sud", M, [poly(1159328963)], -0.5, 25.0, monde=True)
s.prisme("Mall est", M, [poly(1159328964)], -0.5, 25.0, monde=True)
s.prisme("Toit en ruyi", M, [poly(615183624)], 29.8, 38.0, monde=True)

s.couleur([T], "#5e8c84", "Verre vert", metal=0.35, rugo=0.3)
s.couleur(["Flèche"], "#c9c9c4", "Acier", metal=0.6, rugo=0.35)
s.couleur(orn, "#b8b49f", "Ornements", metal=0.6, rugo=0.4)
s.couleur([M], "#cfcbc1", "Centre commercial", rugo=0.8)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
