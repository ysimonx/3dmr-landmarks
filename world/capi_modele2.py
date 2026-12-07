"""Capitole des États-Unis, v2 (William Thornton, 1793 ; ailes et dôme de Thomas U. Walter, 1851-1866),
relevé au LiDAR USGS 3DEP MD-VA Sandy NCR 2014 (EPT, ≈ 6 points/m² ; classes 1 et 17 = sursol).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/66418809
(-77.0090014, 38.8898134) au niveau du parvis est (26,9 m NAVD88).

v2 : plus aucune tranche de LiDAR. Corps de bâtiment en prismes rectangulaires, aux emprises OSM
(building:part 311181726, 311181727, 657315658) mises d'équerre et recalées sur les bords du nuage
(façades ouest des corps transversaux et des liaisons 1 à 1,6 m plus à l'ouest que l'OSM).
Coupes du LiDAR, partout la même élévation : corniche à 19,1 m (1 m au bord), balustrade à 21,0 m
(1 m de large, 1 m en retrait), chéneau à 19,5 m, puis le toit :
- ailes : toit en croupe très plat, faîtage est-ouest à 23,5 m (y ±89), pente 0,2 en long-pan,
  0,27 en croupe ouest, 0,23 côté est (sous le fronton) ;
- corps central : toit en croupe tronqué, pente 0,6, plateau à 22,2 m ;
- corps transversaux et liaisons : plateaux à 21,0 et 21,1 m, bords en pente 0,55 ;
- saillies (ouest du corps central, bouts des ailes) : terrasse au chéneau.
Perrons est relevés au LiDAR (médianes par bande de 0,5 m) : trois volées et deux paliers, contremarches
de 0,17-0,18 m ; central de 6,4 m à 0, ailes de 6,4 m à −1,1 m (parvis plus bas), volée basse plus
large ; murs d'échiffre à 1 m au-dessus des nez de marche.
Soubassement en bossage (0,15 m en saillie, jusqu'à 6,3 m), bandeau au niveau des portiques, pilastres
sur les façades ouest, est et les bouts des ailes, corniche saillante.
La terrasse ouest d'Olmsted est hors de l'emprise : pas modelée.
Repris de la v1 : dôme, frontons, loggias et colonnes des portiques, coupoles basses.
"""
import json, math, sys
import shapely
from shapely.geometry import box
from shapely.ops import unary_union
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution

DX, DY = -5.3, 0.6                      # axe du dôme
C, DO, SL, T = "Capitole", "Dôme", "Statue", "Toits"
GABLES = [  # (nom, x0, x1, y0, y1, égout, faîte)
    ("Fronton central", 15.5, 31.8, -10.3, 10.7, 20.0, 23.8),
    ("Fronton du Sénat", 15.0, 38.6, 78.5, 100.0, 19.5, 22.45),
    ("Fronton de la Chambre", 15.0, 38.6, -100.0, -78.5, 19.5, 22.45),
]
PETITES = [(-5.45, 39.0), (-5.45, -38.7)]
Z_BAS, Z_CORN, Z_CHEN, Z_BAL = -2.0, 19.1, 19.45, 21.0

def R(x0, x1, y0, y1): return [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
def cercle(xc, yc, r, n=16): return [[(xc + r * math.cos(2 * math.pi * i / n), yc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]]
def boucles(g):
    gs = g.geoms if hasattr(g, 'geoms') else [g]
    return [b for p in gs for b in [list(p.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in p.interiors]]

s = Script(0.0)
# ---- corps de bâtiment (x0, x1, y0, y1) ----
CORPS = {
    "Aile du Sénat": (-42.3, 34.9, 67.4, 111.0), "Saillie ouest du Sénat": (-45.6, -42.3, 72.0, 105.2),
    "Saillie nord du Sénat": (-24.3, 14.0, 111.0, 114.8), "Avant-corps est du Sénat": (34.9, 38.2, 77.2, 100.9),
    "Aile de la Chambre": (-42.3, 34.9, -111.2, -67.3), "Saillie ouest de la Chambre": (-45.6, -42.3, -106.0, -72.8),
    "Saillie sud de la Chambre": (-23.7, 13.2, -114.5, -111.2), "Avant-corps est de la Chambre": (34.6, 38.1, -100.4, -76.8),
    "Corps central": (-45.9, 27.7, -26.9, 26.3), "Saillie ouest": (-49.9, -45.9, -16.8, 16.0), "Avant-corps est": (27.7, 31.1, -12.0, 11.7),
    "Corps nord": (-24.8, 24.2, 26.3, 52.8), "Corps sud": (-24.8, 23.8, -53.6, -26.9),
    "Liaison nord": (-15.0, 17.7, 52.8, 67.4), "Liaison sud": (-15.0, 17.7, -67.3, -53.6),
}
for nom, (x0, x1, y0, y1) in CORPS.items():
    s.prisme(nom, C, R(x0, x1, y0, y1), Z_BAS, Z_CORN, monde=True)
EMP = unary_union([box(x0, y0, x1, y1) for x0, x1, y0, y1 in CORPS.values()])
assert EMP.geom_type == 'Polygon', EMP.geom_type
# soubassement en bossage, bandeau, corniche saillante
s.prisme("Soubassement", C, boucles(EMP.buffer(0.15, join_style=2)), Z_BAS, 6.3, monde=True)
s.prisme("Bandeau", C, boucles(EMP.buffer(0.3, join_style=2)), 6.3, 6.75, monde=True)
s.prisme("Corniche", C, boucles(EMP.buffer(0.35, join_style=2)), 18.5, Z_CORN, monde=True)
# terrasse au chéneau et balustrade continue (interrompue sous les frontons)
s.prisme("Terrasse", C, boucles(EMP.buffer(-0.9, join_style=2)), Z_CORN, Z_CHEN, monde=True)
PORT = unary_union([box(x0 - 0.5, y0 - 0.8, x1 + 3, y1 + 0.8) for _, x0, x1, y0, y1, _, _ in GABLES])
BAL = EMP.buffer(-0.9, join_style=2).difference(EMP.buffer(-1.8, join_style=2)).difference(PORT)
s.prisme("Balustrade", C, boucles(BAL), Z_CHEN - 0.05, Z_BAL, monde=True)
s.prisme("Main courante", C, boucles(BAL.buffer(0.1, join_style=2).intersection(EMP)), Z_BAL - 0.2, Z_BAL, monde=True)

# pilastres : (coordonnée de la façade, normale, axe 'x' ou 'y' de la façade, positions le long)
def lin(a, b, n): return [a + (b - a) * i / (n - 1) for i in range(n)]
PIL = [(-49.9, -1, 'x', lin(-15.0, 14.2, 9)), (-45.9, -1, 'x', [-25.0, -19.0, 18.2, 24.4]),
       (-45.6, -1, 'x', lin(73.6, 103.6, 9)), (-45.6, -1, 'x', lin(-104.4, -74.4, 9)),
       (114.8, 1, 'y', lin(-22.7, 12.4, 9)), (-114.5, -1, 'y', lin(-22.1, 11.6, 9)),
       (34.9, 1, 'x', [69.2, 73.4, 104.9, 109.2]), (34.9, 1, 'x', [-109.4, -105.1, -73.1, -69.1]),
       (27.7, 1, 'x', [14.2, 19.6, 24.6, -14.5, -19.9, -25.0])]
for k, (f, n, ax, pos) in enumerate(PIL):
    bl = []
    for p in pos:
        if ax == 'x': bl += R(min(f, f + 0.3 * n), max(f, f + 0.3 * n), p - 0.45, p + 0.45)
        else: bl += R(p - 0.45, p + 0.45, min(f, f + 0.3 * n), max(f, f + 0.3 * n))
    s.prisme(f"Pilastres {k}", C, bl, 6.75, 18.5, monde=True)

# ---- perrons est : volées (x début, z haut, x fin, z bas, contremarches) et paliers ----
def profil(x_mur, troncons, x_fin, z_fin):
    """Profil en escalier (x, z) depuis le mur ; troncons = [(xs, zs, xe, ze, n)] ; fermé jusqu'à Z_BAS."""
    pts = [(x_mur - 0.3, Z_BAS), (x_mur - 0.3, troncons[0][1])]
    for xs, zs, xe, ze, n in troncons:
        t, r = (xe - xs) / n, (zs - ze) / n
        for k in range(n):
            pts += [(xs + k * t, zs - k * r), (xs + k * t, zs - (k + 1) * r)]
    pts += [(x_fin, z_fin), (x_fin, Z_BAS)]
    return pts
def echiffre(troncons, x_bout):
    """Dessus du mur d'échiffre : 1 m au-dessus de la ligne des nez, paliers à plat."""
    pts = []
    for xs, zs, xe, ze, n in troncons:
        r = (zs - ze) / n
        pts += [(xs, zs + 1.0), (xe, ze + r + 1.0)]
    return [(troncons[0][0] - 0.3, Z_BAS), (troncons[0][0] - 0.3, troncons[0][1] + 1.0)] + pts + [(x_bout, pts[-1][1]), (x_bout, Z_BAS)]

# central : 31,1 → 37,3 (6,4 → 3,4), palier, 38,3 → 42,6 (→ 1,4), palier, 43,3 → 46,3 (→ 0,05)
TC = [(31.1, 6.4, 37.3, 3.4, 17), (38.3, 3.4, 42.6, 1.4, 11), (43.3, 1.4, 46.3, 0.05, 8)]
s.vertical("Perron central", C, (0.0, -0.25, 0.0), (1.0, 0.0), [profil(31.1, TC, 46.6, 0.05)], 23.0)
for sgn in (1, -1):
    yc = -0.25 + sgn * 9.75
    s.vertical(f"Mur d'échiffre central {sgn}", C, (0.0, yc, 0.0), (1.0, 0.0), [echiffre(TC[:2], 43.3)], 3.3)
    s.prisme(f"Socle d'échiffre central {sgn}", C, R(41.6, 43.6, yc - 1.75, yc + 1.75), Z_BAS, 3.9, monde=True)
# ailes : 38,2 → 44,5 (6,4 → 3,85), palier, 45,1 → 49,6 (→ 1,9), palier, 50,6 → 58,4 (→ −1,1), volée basse élargie
TA = [(38.2, 6.4, 44.5, 3.85, 15), (45.1, 3.85, 49.6, 1.9, 11)]
TB = [(50.6, 1.9, 58.4, -1.1, 17)]
for nom, yc in (("du Sénat", 89.25), ("de la Chambre", -89.25)):
    s.vertical(f"Perron {nom}", C, (0.0, yc, 0.0), (1.0, 0.0), [profil(38.2, TA, 50.8, 1.9)], 22.1)
    s.vertical(f"Volée basse {nom}", C, (0.0, yc, 0.0), (1.0, 0.0), [profil(50.6, TB, 58.6, -1.1)], 30.0)
    for sgn in (1, -1):
        yw = yc + sgn * 9.4
        s.vertical(f"Mur d'échiffre {nom} {sgn}", C, (0.0, yw, 0.0), (1.0, 0.0), [echiffre(TA, 50.6)], 3.3)
        s.prisme(f"Socle d'échiffre {nom} {sgn}", C, R(48.8, 50.9, yw - 1.75, yw + 1.75), Z_BAS, 3.6, monde=True)

# ---- toits : un plan par pan, rien d'autre ----
def frustum(nom, corps, x0, x1, y0, y1, pente, z_haut):
    s.prisme(nom, corps, R(x0, x1, y0, y1), Z_CORN, Z_CHEN, monde=True)
    s.prisme(nom + " (pans)", corps, R(x0, x1, y0, y1), Z_CHEN, z_haut, monde=True, taper=-math.degrees(math.atan(1 / pente)))
frustum("Toit du corps central", T, -43.5, 24.0, -23.8, 24.0, 0.6, 22.2)
frustum("Toit du corps nord", T, -22.0, 21.4, 27.0, 52.8, 0.55, 21.0)
frustum("Toit du corps sud", T, -22.0, 21.0, -52.8, -27.6, 0.55, 21.0)
frustum("Toit de la liaison nord", T, -12.5, 15.3, 52.0, 67.4, 0.55, 21.1)
frustum("Toit de la liaison sud", T, -12.5, 15.3, -67.3, -52.0, 0.55, 21.1)
# ailes : long-pans (profil en y), croupes coupées à l'ouest et à l'est
for nom, y0, y1 in (("Toit du Sénat", 69.5, 109.5), ("Toit de la Chambre", -109.0, -69.0)):
    yc, xa, xb = (y0 + y1) / 2, -41.5, 33.5
    zf = Z_CHEN + 0.2 * (y1 - y0) / 2
    s.vertical(nom, nom, ((xa + xb) / 2, 0.0, 0.0), (0.0, 1.0),
               [[(y0, Z_CORN), (y1, Z_CORN), (y1, Z_CHEN), (yc, zf), (y0, Z_CHEN)]], xb - xa)
    zc = zf + 1.0
    s.vertical(nom + " croupe ouest", nom, (0.0, yc, 0.0), (1.0, 0.0),
               [[(xa - 1, Z_CHEN - 0.27), (xa + (zc - Z_CHEN) / 0.27, zc), (xa - 1, zc)]], y1 - y0 + 2, operation="cut")
    xe = 31.5
    s.vertical(nom + " croupe est", nom, (0.0, yc, 0.0), (1.0, 0.0),
               [[(xe + 2.5, Z_CHEN - 0.23 * 2.5), (xe + 2.5, zc), (xe - (zc - Z_CHEN) / 0.23, zc)]], y1 - y0 + 2, operation="cut")

# frontons : prismes triangulaires, faîtage est-ouest, posés sur un entablement
for nom, x0, x1, y0, y1, ze, zf in GABLES:
    yc = (y0 + y1) / 2
    s.prisme(f"Entablement {nom}", C, R(x0, x1, y0, y1), ze - 1.4, ze, monde=True)
    s.vertical(nom, C, ((x0 + x1) / 2, 0.0, 0.0), (0.0, 1.0),
               [[(y0 - 0.3, ze - 0.05), (y1 + 0.3, ze - 0.05), (y1 + 0.3, ze + 0.3), (yc, zf), (y0 - 0.3, ze + 0.3)]], x1 - x0)
# loggias ouvertes sous les frontons et deux rangs de huit colonnes corinthiennes
LOGGIAS = [  # (x0, x1, y centre, demi-largeur, sol, dessous de l'entablement, x des deux rangs)
    (24.0, 32.2, 0.2, 10.0, 6.4, 18.6, (31.0, 27.7)),
    (33.0, 39.0, 89.25, 10.3, 6.3, 18.1, (37.9, 34.8)),
    (33.0, 39.0, -89.25, 10.3, 6.3, 18.1, (37.9, 34.8)),
]
for j, (x0, x1, yc, dy, zs, zt, rangs) in enumerate(LOGGIAS):
    s.prisme(f"Loggia {j}", C, R(x0, x1, yc - dy, yc + dy), zs, zt, monde=True, operation="cut")
    for xr in rangs:
        for k in range(8):
            yk = yc + (k - 3.5) * 2.55
            s.prisme(f"Colonne {j} {xr} {k}", C, cercle(xr, yk, 0.6), zs - 0.05, zt - 0.7, monde=True, taper=-0.35)
            s.prisme(f"Chapiteau {j} {xr} {k}", C, R(xr - 0.75, xr + 0.75, yk - 0.75, yk + 0.75), zt - 0.75, zt + 0.05, monde=True)
# coupoles des anciennes chambres
for i, (cx, cy) in enumerate(PETITES):
    revolution(s, f"Coupole basse {i}", C, cx, cy, [(0, 20.3), (10.6, 20.3), (10.6, 21.4), (9.0, 22.1), (7.0, 23.0),
                                                     (5.0, 23.6), (3.6, 23.9), (3.6, 27.35), (0, 27.35)])

# ---- dôme ----
s.poly_reg("Socle du dôme", DO, DY, DX, 21.8 / math.cos(math.pi / 8), 8, 20.6, 25.9, rot=math.pi / 8)
revolution(s, "Stylobate du péristyle", DO, DX, DY, [(0, 25.8), (20.9, 25.8), (20.9, 26.9), (0, 26.9)])
revolution(s, "Tambour", DO, DX, DY, [(0, 26.8), (16.95, 26.8), (16.95, 48.25), (17.2, 48.25), (17.2, 48.75), (0, 48.75)])
for k in range(36):
    a = 2 * math.pi * (k + 0.5) / 36
    xk, yk = DX + 18.9 * math.cos(a), DY + 18.9 * math.sin(a)
    s.prisme(f"Colonne du péristyle {k}", DO, cercle(xk, yk, 0.55), 26.85, 37.9, monde=True, taper=-0.3)
    s.prisme(f"Chapiteau du péristyle {k}", DO, cercle(xk, yk, 0.75, 8), 37.85, 38.4, monde=True)
revolution(s, "Entablement du péristyle", DO, DX, DY, [(16.9, 38.35), (19.9, 38.35), (19.9, 39.3), (16.9, 39.3)])
revolution(s, "Balustrade du péristyle", DO, DX, DY, [(18.2, 39.25), (19.3, 39.25), (19.3, 41.0), (18.2, 41.0)])
PROFIL = [(13.75, 52.85), (13.25, 54.1), (12.75, 56.5), (12.25, 58.1), (11.75, 59.0), (11.25, 59.9), (10.75, 60.7),
          (10.25, 61.4), (9.75, 61.9), (9.25, 62.5), (8.75, 63.0), (8.25, 63.4), (7.75, 63.8), (7.25, 64.1),
          (6.75, 64.5), (6.25, 64.8)]
revolution(s, "Coupole", DO, DX, DY, [(0, 48.7), (15.45, 48.7), (15.45, 51.3), (14.6, 51.5), (14.2, 51.9)] + PROFIL
           + [(5.6, 65.0), (0, 65.0)])
# 36 nervures de la coupole (0,15 m au-dessus de la coque)
for k in range(36):
    a = 2 * math.pi * k / 36
    ux, uy = math.cos(a), math.sin(a)
    pts = [(r + 0.1, z + 0.15) for r, z in PROFIL] + [(r - 0.6, z - 0.4) for r, z in PROFIL[::-1]]
    s.vertical(f"Nervure {k}", DO, (DX, DY, 0.0), (ux, uy), [pts], 0.4)
revolution(s, "Socle de la lanterne", DO, DX, DY, [(0, 64.9), (5.4, 64.9), (5.4, 67.2), (0, 67.2)])
revolution(s, "Lanterne", DO, DX, DY, [(0, 67.1), (3.2, 67.1), (3.2, 75.35), (3.95, 75.35), (3.95, 76.15), (3.0, 76.5),
                                       (2.2, 77.2), (1.4, 78.2), (0, 78.4)])
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    s.prisme(f"Colonne de la lanterne {k}", DO, cercle(DX + 3.55 * math.cos(a), DY + 3.55 * math.sin(a), 0.25, 10), 67.15, 75.4, monde=True)
# globe et Statue de la Liberté armée (bronze)
revolution(s, "Piédestal", SL, DX, DY, [(0, 78.3), (1.0, 78.3), (1.0, 79.7), (0.8, 79.7), (0.8, 80.2), (0, 80.2)])
revolution(s, "Globe", SL, DX, DY, [(0, 80.15), (0.5, 80.25), (0.85, 80.6), (0.95, 80.95), (0.85, 81.3), (0.5, 81.6), (0, 81.66)])
revolution(s, "Statue", SL, DX, DY, [(0, 81.6), (0.95, 81.6), (0.9, 82.6), (0.78, 84.0), (0.62, 85.3), (0.42, 85.8),
                                     (0.38, 86.3), (0.42, 86.6), (0.3, 87.0), (0.12, 87.6), (0, 87.6)])

s.couleur([C], "#e9e5da", "Grès peint et marbre", rugo=0.7)
s.couleur([T, "Toit du Sénat", "Toit de la Chambre"], "#c4c0b6", "Toiture", metal=0.1, rugo=0.75)
s.couleur([DO], "#f1eee7", "Fonte peinte en blanc", metal=0.1, rugo=0.5)
s.couleur([SL], "#4a463c", "Bronze", metal=0.7, rugo=0.45)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
