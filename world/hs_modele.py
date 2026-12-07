"""Sainte-Sophie d'Istanbul (Anthémius de Tralles, Isidore de Milet ; 532-537, coupole refaite en 562),
d'après les cotes publiées, l'emprise OSM way/109862851 et ses building:part ; pas de LiDAR libre à Istanbul.

Repère du kit : X est, Y nord, Z haut, mm ; origine = centroïde de l'emprise OSM (28.9799727, 41.0085368)
au niveau du sol. Axe relevé sur les parties OSM : cap 123,3° (narthex à l'ouest-nord-ouest, abside à
l'est-sud-est), centre de la coupole à (6,4 ; −1,2).
- Emprise entière à 9 m (dépendances, parties OSM sans hauteur ; exonarthex OSM : 9 m), corps principal
  de 77 × 75 m à 25 m, nef haute à 31 m, carré central jusqu'à 41 m, murs des grands arcs à 36 m (OSM).
- Coupole : 40 fenêtres entre 40 contreforts (publié), naissance à 46 m, 32,8 m de diamètre (OSM ; publié
  31,2-32,8 m), sommet à 55,6 m (publié), 40 nervures de plomb.
- Deux demi-coupoles à l'est et à l'ouest (parties OSM 23-39 m), quatre exèdres (30 m), abside (31 m).
- Quatre grands contreforts au nord et au sud (parties OSM sans hauteur, ici 33 m à l'intérieur, 24 m
  dehors, hauteur estimée), narthex (25 m) et exonarthex (9 m) en appentis, contreforts de la façade (12 m).
- Quatre minarets aux places OSM (72 m avec leur flèche, balcon à 50-52 m) ; deux balcons aux deux de
  Sinan, à l'ouest ; celui de Mehmed II, au sud-est de l'édifice, en brique.
- Carré central : quatre piles d'angle et quatre grands arcs aux murs-tympans en arc surbaissé.
Couleurs : enduit ocre rose, plomb gris.
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution
from shapely.geometry import Polygon

PLAN = sys.argv[2] if len(sys.argv) > 2 else __import__('os').environ.get('WORK', 'work') + '/hs/plan.json'
D = json.load(open(PLAN))
CAP = 123.3
C = (6.4, -1.2)
s = Script(CAP, centre=C)
ea, eb = s.ea, s.eb
def part(pid):
    return Polygon(D['parts'][str(pid)]['xy']).buffer(0)
def anneau(p):
    return [tuple(map(float, q)) for q in list(p.exterior.coords)[:-1]]
def ab(x, y):
    return ((x - C[0]) * ea[0] + (y - C[1]) * ea[1], (x - C[0]) * eb[0] + (y - C[1]) * eb[1])
def boite(pid):
    P = [ab(x, y) for x, y in part(pid).exterior.coords]
    return min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
def lentille(nom, corps, xc, yc, r, z0, z1, n=14):
    """Calotte surbaissée (quart d'ellipse) de rayon r, du bas z0 au sommet z1."""
    revolution(s, nom, corps, xc, yc, [(0.0, z0)] + [(r * math.cos(math.pi / 2 * i / n), z0 + (z1 - z0) * math.sin(math.pi / 2 * i / n))
                                                      for i in range(n)] + [(0.0, z1)])

M = "Sainte-Sophie"
emp = Polygon(D['emprise']).buffer(0).simplify(0.1)
s.prisme("Emprise", M, [anneau(emp)], 0.0, 9.0, monde=True)
s.rect("Corps principal", M, -38.9, 38.8, -38.0, 37.2, 0.0, 25.0)
s.rect("Nef haute", M, -38.6, 38.6, -22.5, 22.5, 24.9, 31.0)
for i, (a0, a1) in enumerate(((11.2, 18.3), (-18.7, -11.7))):
    s.rect(f"Murs des grands arcs {i}", M, a0, a1, -37.5, 36.2, 24.9, 36.0)
# carré central (partie OSM 24-41 m) : noyau sous le tambour, quatre piles d'angle, et les quatre grands arcs
# dont les murs-tympans s'achèvent en arc surbaissé (corde 31,4 m, flèche 6,5 m) ; à l'est et à l'ouest,
# les demi-coupoles s'y adossent
s.rect("Noyau du carré", M, -15.7, 15.7, -15.7, 15.7, 24.9, 40.9)
for i, (sa, sb) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
    s.rect(f"Pile d'angle {i}", M, min(sa * 15.6, sa * 19.9), max(sa * 15.6, sa * 19.9),
           min(sb * 15.6, sb * 22.5), max(sb * 15.6, sb * 22.5), 24.9, 42.6)
RA = (15.7 ** 2 + 6.5 ** 2) / (2 * 6.5)
arc = [(15.7, 24.9)] + [(RA * math.sin(u), 40.5 - RA + RA * math.cos(u))
                        for u in [math.asin(15.7 / RA) * (1 - 2 * i / 16) for i in range(17)]] + [(-15.7, 24.9)]
for sg in (1, -1):
    s.vertical(f"Tympan {sg}", M, (*s.xy(0.0, sg * 19.05), 0.0), ea, [arc], 6.9)
    s.vertical(f"Grand arc {sg}", M, (*s.xy(sg * 17.75, 0.0), 0.0), eb, [arc], 4.3)
# abside, dépendances (parties sans hauteur : 12 m, hauteur estimée)
s.prisme("Abside", M, [anneau(part(776086647))], 0.0, 27.0, monde=True)
for pid in (776086635, 776086637, 776086638, 776086639, 776086641, 776086643):
    s.prisme(f"Dépendance {pid}", M, [anneau(part(pid))], 0.0, 12.0, monde=True)
s.prisme("Baptistère", M, [anneau(part(776086636))], 0.0, 14.0, monde=True)
# grands contreforts nord et sud, dessus en pente vers l'extérieur
for pid in (776086640, 776086642, 776086644, 776086646):
    a0, a1, b0, b1 = boite(pid)
    sg = 1 if b0 > 0 else -1
    bi, bo = (36.0, b1) if sg > 0 else (-36.0, b0)
    s.vertical(f"Contrefort {pid}", M, (*s.xy((a0 + a1) / 2, 0.0), 0.0), eb,
               [[(bi, 0.0), (bo, 0.0), (bo, 24.0), (bi, 33.0)]], a1 - a0)
# narthex et exonarthex en appentis, contreforts de la façade
s.rect("Narthex", M, -49.8, -38.5, -37.3, 36.7, 0.0, 21.0)
s.vertical("Toit du narthex", "Toit du narthex", (*s.xy(0.0, -0.3), 0.0), ea,
           [[(-49.8, 20.9), (-38.5, 20.9), (-38.5, 25.0)]], 74.0)
s.rect("Exonarthex", M, -57.4, -49.5, -35.4, 29.5, 0.0, 8.0)
s.vertical("Toit de l'exonarthex", "Toit de l'exonarthex", (*s.xy(0.0, -2.95), 0.0), ea,
           [[(-57.4, 7.9), (-49.6, 7.9), (-49.6, 9.0)]], 64.9)
for pid in (776020484, 776020485, 776020486, 776020487, 776067028, 776067029):
    a0, a1, b0, b1 = boite(pid)
    s.vertical(f"Contrefort de façade {pid}", M, (*s.xy(0.0, (b0 + b1) / 2), 0.0), ea,
               [[(a0, 0.0), (-49.6, 0.0), (-49.6, 12.0), (a0 + 2.0, 12.0), (a0, 8.0)]], b1 - b0)
# toits de plomb des corps bas
s.rect("Toit du corps", "Toit du corps", -38.9, 38.8, -38.0, 37.2, 24.95, 25.3)
s.rect("Toit de la nef", "Toit de la nef", -38.6, 38.6, -22.5, 22.5, 30.95, 31.3)

# coupole : tambour aux 40 fenêtres et contreforts, calotte, nervures
cx, cy = C
revolution(s, "Tambour", M, cx, cy, [(0.0, 40.8), (16.8, 40.8), (16.8, 46.0), (0.0, 46.0)])
def radial(phi, r0, r1, w):
    c, sn = math.cos(phi), math.sin(phi)
    return [(cx + r * c - t * sn, cy + r * sn + t * c) for r, t in ((r0, -w), (r1, -w), (r1, w), (r0, w))]
for k in range(40):
    phi = 2 * math.pi * (k + 0.5) / 40
    s.prisme(f"Fenêtre {k}", M, [radial(phi, 16.2, 17.2, 0.55)], 42.0, 45.0, operation="cut", monde=True)
for k in range(40):
    phi = 2 * math.pi * k / 40
    s.prisme(f"Contrefort du tambour {k}", M, [radial(phi, 16.5, 18.7, 0.55)], 40.8, 45.2, monde=True)
R0, Z0, ZT = 16.4, 46.0, 55.6
RS = (R0 ** 2 + (ZT - Z0) ** 2) / (2 * (ZT - Z0)); ZC = ZT - RS            # calotte sphérique
def rdome(z):
    return math.sqrt(max(RS ** 2 - (z - ZC) ** 2, 0.0))
zs = [Z0 + (ZT - Z0) * i / 16 for i in range(16)]
revolution(s, "Calotte", "Coupole", cx, cy, [(0.0, Z0 - 0.2), (R0 + 0.3, Z0 - 0.2), (R0 + 0.3, Z0)] + [(rdome(z), z) for z in zs[1:]] + [(0.0, ZT)])
zr = [Z0 + 0.1 + (ZT - 1.6 - Z0) * i / 12 for i in range(13)]
for k in range(40):
    phi = 2 * math.pi * k / 40
    prof = [(rdome(z) + 0.22, z) for z in zr] + [(rdome(z) - 0.3, z) for z in reversed(zr)]
    s.vertical(f"Nervure {k}", "Coupole", (cx, cy, 0.0), (math.cos(phi), math.sin(phi)), [prof], 0.45)
revolution(s, "Alem", "Alem", cx, cy, [(0.0, 55.4), (0.5, 55.4), (0.3, 56.2), (0.45, 56.6), (0.15, 57.2), (0.25, 57.6), (0.0, 58.0)])
# demi-coupoles est et ouest, exèdres, abside, petites coupoles
for i, a in enumerate((19.6, -20.0)):
    x, y = s.xy(a, 0.0)
    lentille(f"Demi-coupole {i}", f"Demi-coupole {i}", x, y, 16.3, 24.9, 39.0)
    sg = 1 if a > 0 else -1
    s.rect(f"Moitié intérieure {i}", f"Demi-coupole {i}", min(a, a - sg * 17), max(a, a - sg * 17), -17, 17, 24.0, 40.0, operation="cut")
for i, (a, b) in enumerate(((-25.3, 13.9), (-25.3, -14.2), (26.3, 14.2), (26.3, -14.0))):
    x, y = s.xy(a, b)
    lentille(f"Exèdre {i}", f"Exèdre {i}", x, y, 6.2, 24.9, 30.0, n=8)
x, y = s.xy(37.5, -0.3)
lentille("Cul-de-four de l'abside", "Cul-de-four", x, y, 6.6, 26.9, 31.0, n=8)
for i, (a, b) in enumerate(((-35.2, 10.5), (-35.3, -10.1))):
    x, y = s.xy(a, b)
    revolution(s, f"Tourelle {i}", M, x, y, [(0.0, 24.9), (1.6, 24.9), (1.6, 31.2), (0.0, 31.2)])
    lentille(f"Petite coupole {i}", f"Petite coupole {i}", x, y, 1.7, 31.1, 34.0, n=6)
c6 = part(776086636).centroid
lentille("Coupole du baptistère", "Coupole du baptistère", c6.x, c6.y, 6.8, 13.9, 19.0, n=8)

# minarets : socle, fût, balcons, flèche
MIN = [((52.7, -39.8), 776211441, 1, "Minaret nord-est"), ((43.5, 32.8), 776020481, 1, "Minaret sud-est"),
       ((-53.6, -39.2), 776020482, 2, "Minaret nord-ouest"), ((-53.2, 33.2), 776020483, 2, "Minaret sud-ouest")]
for i, ((a, b), socle, nb, nom) in enumerate(MIN):
    x, y = s.xy(a, b)
    s.prisme(f"Socle {i}", nom, [anneau(part(socle))], 0.0, 21.0, monde=True)
    rf = 2.0 if nb == 2 else 1.8
    prof = [(0.0, 20.9), (rf + 0.6, 20.9), (rf + 0.6, 23.0), (rf, 24.0)]
    for zb in ((38.0, 49.5) if nb == 2 else (49.5,)):
        prof += [(rf, zb - 1.2), (rf + 1.4, zb), (rf + 1.4, zb + 1.6), (rf, zb + 1.6)]
    prof += [(rf - 0.1, 61.5), (rf + 0.2, 61.8), (rf + 0.2, 62.4), (0.0, 62.4)]
    revolution(s, f"Fût {i}", nom, x, y, prof)
    revolution(s, f"Flèche {i}", f"Flèche {i}", x, y, [(0.0, 62.3), (rf + 0.1, 62.3), (0.15, 71.0), (0.0, 71.0)])
    revolution(s, f"Alem {i}", f"Alem {i}", x, y, [(0.0, 70.8), (0.18, 70.8), (0.3, 71.3), (0.1, 71.7), (0.18, 71.85), (0.0, 72.0)])

ENDUIT = "#cf9776"
s.couleur([M], ENDUIT, "Enduit ocre rose", rugo=0.9)
s.couleur(["Minaret nord-est", "Minaret nord-ouest", "Minaret sud-ouest"], "#e6dccb", "Pierre", rugo=0.8)
s.couleur(["Minaret sud-est"], "#a3604a", "Brique", rugo=0.9)
s.couleur(["Coupole", "Toit du narthex", "Toit de l'exonarthex", "Toit du corps", "Toit de la nef", "Cul-de-four",
           "Coupole du baptistère"] + [f"Demi-coupole {i}" for i in range(2)] + [f"Exèdre {i}" for i in range(4)]
          + [f"Petite coupole {i}" for i in range(2)] + [f"Flèche {i}" for i in range(4)], "#8a9096", "Plomb", metal=0.3, rugo=0.55)
s.couleur(["Alem"] + [f"Alem {i}" for i in range(4)], "#c9a64b", "Bronze doré", metal=0.8, rugo=0.35)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
