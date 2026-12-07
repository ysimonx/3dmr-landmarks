"""Tokyo Skytree (Nikken Sekkei, 2012), d'après les cotes publiées et les building:part OSM autour de
way/288269147 (sans LiDAR libre).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/288269147
(139.8107141, 35.7100455) au niveau du sol.
- Plan au sol : le triangle de la part 557938593 (côté 66 m, publié 68 m ; sommets aux caps 353,4°,
  113,4°, 233,4°, centre (−0,3 ; −0,1)), qui devient un cercle en montant : rayon polaire
  (1 − b) r_triangle + b r_cercle, b = (z/300)^1,3 ; rayon équivalent 14 + 10,5 (1 − z/300)^1,6
  (24,5 m au sol, 14 m sous le Tembo Deck, part 290-350 de r_eq 17,6).
- Treillis simplifié : coque de 1,6 m (loft de 12 sections), percée de losanges en quinconce (18 colonnes,
  pas vertical 1,4 fois le pas horizontal), barres de 0,9 m ; les trois sommets du triangle restent
  pleins jusqu'à b = 0,5 (les trois jambes) ; au-dessus du Deck, cylindre treillissé de 12,8 à 7 m
  jusqu'à 497 m.
- Tembo Deck (étages 340, 345, 350 m, r 17,6), Tembo Galleria (445-450 m, part 410-450 de r_eq 13,25),
  tour de gain de 497 m, antenne jusqu'à 634 m (publié ; part 362351414).
- Noyau (shinbashira et gaines) de 5 m de rayon dans le treillis, gris.
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution, mm
from shapely.geometry import Polygon, LineString, Point

AX = (-0.3, -0.1)
V0 = 353.4          # cap du premier sommet du triangle
NA = 48             # points par section (7,5°, un sommet sur trois tombe sur un point)
s = Script(0.0)

def m_eq(z):        # rayon équivalent de la section du treillis bas
    return 14.0 + 10.5 * max(0.0, 1 - z / 300.0) ** 1.6
def blend(z):
    return min(1.0, max(0.0, z / 300.0) ** 1.3)
def r_polaire(phi, z):
    m = m_eq(z); R = m / 0.643
    psi = math.radians(((phi - V0) % 120.0) - 60.0)
    rt = (R / 2) / math.cos(psi)
    b = blend(z)
    return (1 - b) * rt + b * m
def pt(cap, r):
    t = math.radians(cap); return (AX[0] + r * math.sin(t), AX[1] + r * math.cos(t))
def section(z, rf=r_polaire):
    return [pt(V0 + 360.0 * i / NA, rf(V0 + 360.0 * i / NA, z)) for i in range(NA)]
def interieure(poly, e):
    """Section décalée de e vers l'intérieur, rééchantillonnée aux mêmes caps."""
    p = Polygon(poly).buffer(-e, join_style=2)
    out = []
    for i in range(NA):
        cap = V0 + 360.0 * i / NA
        ray = LineString([AX, pt(cap, 80.0)])
        x = ray.intersection(p.exterior)
        if x.geom_type != 'Point': x = min(x.geoms, key=lambda g: g.distance(Point(AX)))
        out.append((x.x, x.y))
    return out
def plan_h(z):
    return {"origin": [0, 0, mm(z)], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 1.0, 0.0]}
def loft(nom, corps, secs, operation=None):
    noms = [{"sketch": s.esq(plan_h(z), [poly])} for z, poly in secs]
    s.L.append({"command": "solid.loft", "params": {"sections": noms, "name": nom, **s.op(corps, operation)}})

W = "Treillis"
EP = 1.6
ZS = [0, 15, 35, 60, 90, 120, 155, 190, 225, 260, 290, 302]
loft("Enveloppe basse", W, [(z, section(z)) for z in ZS])
ZI = [-1] + ZS[1:-1] + [303]
loft("Creux bas", W, [(z, interieure(section(min(max(z, 0), 302)), EP)) for z in ZI], operation="cut")

# treillis haut : cylindre de 12,8 m à 7 m
RH = [(352, 12.8), (380, 12.2), (410, 11.6), (440, 11.0), (456, 10.5), (480, 8.8), (497, 7.0)]
def r_haut(z):
    for (z0, r0), (z1, r1) in zip(RH, RH[1:]):
        if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return RH[-1][1]
W2 = "Treillis haut"
cercle_h = lambda z, r: [pt(V0 + 360.0 * i / NA, r) for i in range(NA)]
loft("Enveloppe haute", W2, [(z, cercle_h(z, r)) for z, r in RH])
loft("Creux haut", W2, [(z, cercle_h(z, r - 1.4)) for z, r in [(351, 12.83)] + RH[1:-1] + [(498, 6.95)]], operation="cut")

# losanges en quinconce : colonne de cap θ, outils extrudés radialement depuis r0, ôtés en une fois
NC, DEMI = 18, 10.0
LARG = 0.9
def rangs(z0, z1, a_moy):
    out, z, p = [], z0, 0
    while True:
        B = 1.4 * a_moy(z)
        if z + B > z1: break
        out.append((z, B, p)); z += B; p ^= 1
    return out
def percer(corps, rgs, r_de, r0, pleins=lambda k, p, z: False, NC=NC, DEMI=DEMI):
    outils = []
    for p in (0, 1):
        for k in range(NC):
            th = V0 + (DEMI if p == 0 else 0.0) + 2 * DEMI * k
            boucles = []
            for z, B, pp in rgs:
                if pp != p or pleins(k, p, z): continue
                A = min(r_de(th - DEMI, z), r_de(th + DEMI, z)) * math.sin(math.radians(DEMI))
                f = LARG * math.hypot(A, B) / (2 * A * B)
                a, b = A * (1 - f), B * (1 - f)
                boucles.append([(-a, z), (0.0, z - b), (a, z), (0.0, z + b)])
            if not boucles: continue
            t = math.radians(th)
            plan = {"origin": [mm(AX[0]), mm(AX[1]), 0], "x_dir": [-math.cos(t), math.sin(t), 0.0], "y_dir": [0.0, 0.0, 1.0]}
            e = s.esq(plan, boucles)
            nom = f"Outil {corps} {p}-{k}"
            s.L.append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(48.0 - r0), "start_offset": mm(r0),
                                                               "name": nom, "operation": "new", "body_name": nom}})
            outils += [nom] + [f"{nom} ({i})" for i in range(2, len(boucles) + 1)]
    # une seule soustraction de tous les outils : coupés colonne par colonne, chaque coupe coûte plus que la
    # précédente (5 s, 9 s, 13 s, 17 s… mesuré) ; en une fois, les 1 000 losanges du bas prennent 1 h 57
    s.L.append({"command": "solid.combine", "params": {"target": corps, "tools": outils, "operation": "cut"}})

sin10 = math.sin(math.radians(DEMI))
percer(W, rangs(5.0, 294.0, lambda z: m_eq(z) * sin10), r_polaire, 10.0,
       pleins=lambda k, p, z: p == 1 and k % 6 == 0 and blend(z) < 0.5)
# en haut, losanges plus grands (12 colonnes) et aucun sous la Galleria, qui les cache : 1 h de moins
sin15 = math.sin(math.radians(15.0))
percer(W2, [r for r in rangs(358.0, 492.0, lambda z: r_haut(z) * sin15) if not 405.0 < r[0] < 460.0],
       lambda phi, z: r_haut(z), 4.0, NC=12, DEMI=15.0)

# noyau
G = "Noyau"
s.poly_reg("Noyau", G, AX[1], AX[0], 5.0, 24, 0.0, 497.0)

# Tembo Deck : dessous blanc, vitrage, bandeaux des étages, toit
BL = "Skytree White"
revolution(s, "Tembo Deck bas", "Tembo Deck bas", AX[0], AX[1], [(8.0, 296.0), (14.4, 296.0), (17.6, 330.0), (17.6, 335.5), (8.0, 335.5)])
revolution(s, "Vitrage Tembo Deck", "Vitrage Tembo Deck", AX[0], AX[1], [(8.0, 335.5), (17.4, 335.5), (17.4, 351.0), (8.0, 351.0)])
for zb in (340.0, 345.0):
    revolution(s, f"Bandeau Deck {zb:.0f}", f"Bandeau Deck {zb:.0f}", AX[0], AX[1], [(17.0, zb - 0.4), (17.75, zb - 0.4), (17.75, zb + 0.4), (17.0, zb + 0.4)])
revolution(s, "Tembo Deck haut", "Tembo Deck haut", AX[0], AX[1], [(8.0, 351.0), (17.6, 351.0), (17.6, 352.5), (15.0, 357.0), (8.0, 357.0)])
# Tembo Galleria
revolution(s, "Tembo Galleria bas", "Tembo Galleria bas", AX[0], AX[1], [(6.0, 410.0), (11.8, 410.0), (13.3, 432.0), (13.3, 438.0), (6.0, 438.0)])
revolution(s, "Vitrage Tembo Galleria", "Vitrage Tembo Galleria", AX[0], AX[1], [(6.0, 438.0), (13.1, 438.0), (13.1, 451.0), (6.0, 451.0)])
revolution(s, "Tembo Galleria haut", "Tembo Galleria haut", AX[0], AX[1], [(6.0, 451.0), (13.3, 451.0), (13.3, 452.0), (10.8, 456.5), (6.0, 456.5)])
# couronne, tour de gain, antenne
TG = "Tour de gain"
s.poly_reg("Couronne", TG, AX[1], AX[0], 7.3, 48, 494.0, 499.0)
s.poly_reg("Tour de gain", TG, AX[1], AX[0], 3.4, 12, 498.5, 600.0, taper=-math.degrees(math.atan(1.2 / 101.5)))
s.poly_reg("Antenne", "Antenne", AX[1], AX[0], 1.2, 12, 599.5, 634.0, taper=-math.degrees(math.atan(0.7 / 34.5)))

blancs = [W, W2, "Tembo Deck bas", "Tembo Deck haut", "Bandeau Deck 340", "Bandeau Deck 345",
          "Tembo Galleria bas", "Tembo Galleria haut", TG]
s.couleur(blancs, "#e8eef2", "Skytree White", metal=0.2, rugo=0.5)
s.couleur([G], "#9ea4a9", "Noyau", rugo=0.85)
s.couleur(["Vitrage Tembo Deck", "Vitrage Tembo Galleria"], "#2f3d47", "Verre", metal=0.3, rugo=0.15)
s.couleur(["Antenne"], "#cfd3d6", "Acier", metal=0.6, rugo=0.4)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
