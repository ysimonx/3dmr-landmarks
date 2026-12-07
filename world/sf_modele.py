"""Basilique de la Sagrada Família (Gaudí, depuis 1882), état fin 2026, d'après les cotes publiées et
les building:part OSM (relation/9194723 et ses parties ; pas de LiDAR libre facile à Barcelone).

Repère du kit : X est, Y nord, Z haut, mm ; origine = ancre de la vue (centre de l'emprise OSM,
41.40353673 / 2.17433777) au sol. Repère du plan : a vers l'abside (cap 315°), b vers la Nativité
(cap 45°), centré sur la croisée (0,95 ; 5,85), centre de la tour de Jésus dans OSM.
Plan d'après l'emprise : nef de cinq vaisseaux de 45 m de large de a = −50 à la croisée, transept
de 30 m entre les façades de la Nativité (b ≈ +40) et de la Passion (b ≈ −40), abside en hémicycle.
Cotes publiées : bas-côtés 30 m, nef centrale 45 m, tours des apôtres 98-112 m (hauteurs OSM),
tours des évangélistes 135 m, tour de Marie 138 m avec son étoile de 7,5 m, tour de Jésus 172,5 m
avec sa croix à quatre bras. Socle de la croisée (lobes des évangélistes) : parties OSM à 60 et 80 m.
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution, arc_brise

D = __import__('os').environ.get('WORK', 'work') + '/sf/'
prep = json.load(open(D + 'prep.json'))
parts = {p['id']: p for p in prep['parts']}
C = (0.95, 5.85)
s = Script(315.0, C)
B = "Basilique"
EA, EB = s.ea, s.eb

def ab_de(x, y):
    x -= C[0]; y -= C[1]
    return x * EA[0] + y * EA[1], x * EB[0] + y * EB[1]
def rev(nom, corps, a, b, profil):
    x, y = s.xy(a, b); revolution(s, nom, corps, x, y, profil)

# socle : l'emprise OSM (cloître et porches compris)
s.prisme("Socle", B, [[tuple(p) for p in prep['emprise'][0][:-1]]], -1.0, 12.0, monde=True)
# bas-côtés de la nef, du transept et déambulatoire
s.rect("Bas-côtés de la nef", B, -50.0, 15.0, -22.5, 22.5, 0.0, 30.0)
s.rect("Bas-côtés du transept", B, -15.0, 15.0, -33.0, 33.0, 0.0, 30.0)
hemi = [(15.0, -22.5)] + [(15.0 + 22.5 * math.sin(math.pi * k / 16), -22.5 * math.cos(math.pi * k / 16)) for k in range(1, 16)] + [(15.0, 22.5)]
s.prisme("Déambulatoire", B, [hemi], 0.0, 30.0)
# vaisseaux centraux et leurs toits en bâtière
s.rect("Nef centrale", B, -50.0, 0.0, -7.5, 7.5, 29.8, 47.0)
s.rect("Transept central", B, -7.5, 7.5, -33.0, 33.0, 29.8, 47.0)
s.vertical("Toit de la nef", B, (*s.xy(-25.0, 0.0), 0.0), EB, [[(-8.5, 46.9), (8.5, 46.9), (0.0, 57.0)]], 50.0)
s.vertical("Toit du transept", B, (*s.xy(0.0, 0.0), 0.0), EA, [[(-8.5, 46.9), (8.5, 46.9), (0.0, 57.0)]], 66.0)
# pinacles des contreforts (bas-côtés) et de la nef haute
for sg in (-1, 1):
    for k, a in enumerate([-46.0 + 6.5 * i for i in range(10)]):
        if -15.0 < a < 15.0: continue
        s.poly_reg(f"Pinacle bas-côté {sg} {k}", B, a, sg * 21.5, 1.3, 8, 29.8, 39.0, taper=-7.5)
    for k, a in enumerate([-46.0 + 6.5 * i for i in range(7)]):
        s.poly_reg(f"Pinacle nef {sg} {k}", B, a, sg * 7.0, 1.0, 8, 46.8, 54.0, taper=-7.5)
# socle de la croisée : parties OSM à 60 et 80 m (lobes des quatre évangélistes)
s.prisme("Croisée", B, [[tuple(p) for p in parts[359084987]['pts'][:-1]]], 29.8, 60.0, monde=True)
s.prisme("Croisée haute", B, [[tuple(p) for p in parts[359084975]['pts'][:-1]]], 59.8, 80.0, monde=True)
# abside surmontée de la tour de Marie
AM, BM = ab_de(*parts[1207779418]['c'])
rev("Abside", B, AM, BM, [(0, 0.0), (14.0, 0.0), (14.0, 48.0), (12.0, 56.0), (9.0, 62.0), (0, 62.0)])

# façades de la Nativité (b > 0) et de la Passion (b < 0) : bloc, pignon, trois portails
for sg, nom in ((1, "Nativité"), (-1, "Passion")):
    b0, b1 = sorted((sg * 33.0, sg * 40.0))
    s.rect(f"Façade de la {nom}", B, -12.0, 12.0, b0, b1, 0.0, 40.0)
    s.vertical(f"Pignon de la {nom}", B, (*s.xy(0.0, sg * 36.5), 0.0), EA, [[(-12.0, 39.9), (12.0, 39.9), (0.0, 50.0)]], 7.0)
    portails = [[(x + dx, z) for x, z in arc_brise(w, -0.5, zs, zt)] for dx, w, zs, zt in ((0.0, 7.0, 12.0, 22.0), (-7.5, 4.6, 9.0, 16.0), (7.5, 4.6, 9.0, 16.0))]
    s.vertical(f"Portails de la {nom}", B, (*s.xy(0.0, sg * 37.5), 0.0), EA, portails, 7.0, operation="cut")
# porche de la Passion : dalle sur six colonnes
s.rect("Porche de la Passion", B, -13.5, 13.5, -43.5, -39.9, 26.0, 29.5)
for a in (-11.0, -6.6, -2.2, 2.2, 6.6, 11.0):
    s.poly_reg(f"Colonne de la Passion {a}", B, a, -42.2, 0.9, 12, 0.0, 26.2, taper=-0.6)

# tours des apôtres (parties OSM) : fût en paraboloïde, pinacle de mosaïque
APOTRES = [p for p in prep['parts'] if p['tags'].get('building:part') == 'tower' and p['id'] not in (359084982, 1207779418)]
pinacles = []
for p in APOTRES:
    a, b = ab_de(*p['c']); R = p['r_eq']; H = float(p['tags']['height']); nom = p['tags']['name']
    rev(nom, B, a, b, [(0, 0.0), (R, 0.0), (R, 0.35 * H), (0.88 * R, 0.52 * H), (0.68 * R, 0.66 * H), (0.46 * R, 0.75 * H), (0.32 * R, 0.80 * H), (0, 0.80 * H)])
    pin = f"Pinacle {nom}"; pinacles.append(pin)
    rev(pin, pin, a, b, [(0, 0.795 * H), (0.3 * R, 0.795 * H), (0.62 * R, 0.84 * H), (0.58 * R, 0.89 * H), (0.28 * R, 0.95 * H), (0.1 * R, H), (0, H)])

# tours des évangélistes (135 m) aux coins de la croisée, couronnées de leur symbole (simplifié)
EVANG = (("Luc", 12.4, -12.4), ("Marc", -12.4, -12.4), ("Jean", 12.4, 12.4), ("Matthieu", -12.4, 12.4))
for nom, a, b in EVANG:
    rev(f"Tour de {nom}", f"Tour de {nom}", a, b, [(0, 55.0), (4.6, 55.0), (4.4, 100.0), (3.6, 115.0), (2.4, 124.0), (1.2, 128.0), (0, 129.0)])
    rev(f"Symbole de {nom}", f"Symbole de {nom}", a, b, [(0, 127.0), (1.8, 127.0), (2.8, 130.0), (2.2, 133.0), (0.5, 135.0), (0, 135.0)])
# tour de Marie (138 m) et son étoile à douze branches
rev("Tour de Marie", "Tour de Marie", AM, BM, [(0, 60.0), (8.6, 60.0), (8.2, 90.0), (7.0, 110.0), (5.0, 122.0), (2.6, 129.0), (0.6, 131.5), (0, 131.5)])
def etoile(R, r, zc, n=12):
    return [[(((R if k % 2 == 0 else r) * math.sin(math.pi * k / n)), zc + (R if k % 2 == 0 else r) * math.cos(math.pi * k / n)) for k in range(2 * n)]]
for dirx, nom in ((EA, "a"), (EB, "b")):
    s.vertical(f"Étoile {nom}", "Étoile", (*s.xy(AM, BM), 0.0), dirx, etoile(3.75, 1.9, 134.25), 1.2)
# tour de Jésus (172,5 m) : parties OSM de 110 à 150 m lissées, puis la croix à quatre bras
rev("Tour de Jésus", "Tour de Jésus", 0.0, 0.0, [(0, 79.5), (10.6, 79.5), (10.0, 110.0), (9.3, 120.0), (8.6, 130.0), (7.4, 140.0), (5.6, 148.0), (3.4, 153.0), (1.6, 156.0), (0, 156.5)])
s.rect("Croix, fût", "Croix", -1.1, 1.1, -1.1, 1.1, 155.5, 172.5)
s.rect("Croix, bras a", "Croix", -6.75, 6.75, -1.1, 1.1, 163.5, 165.8)
s.rect("Croix, bras b", "Croix", -1.1, 1.1, -6.75, 6.75, 163.5, 165.8)

s.couleur([B], "#c9b58f", "Grès de Montjuïc", rugo=0.9)
s.couleur(["Tour de Jésus", "Tour de Marie"] + [f"Tour de {n}" for n, _, _ in EVANG] + [f"Symbole de {n}" for n, _, _ in EVANG], "#ddd6c6", "Pierre claire des tours récentes", rugo=0.8)
s.couleur(pinacles, "#c8553d", "Trencadís des pinacles", rugo=0.4)
s.couleur(["Étoile", "Croix"], "#f4f6fa", "Verre et céramique blancs", metal=0.1, rugo=0.3)
print(s.ecrire(sys.argv[1]), "commandes", len(APOTRES), "apôtres", file=sys.stderr)
