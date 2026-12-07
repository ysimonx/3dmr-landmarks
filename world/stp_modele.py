"""Basilique Saint-Pierre de Rome (Bramante, Michel-Ange, Maderno ; 1506-1626), d'après les cotes publiées,
l'emprise OSM way/244159210 et ses building:part ; pas de LiDAR libre au Vatican.

Repère du kit : X est, Y nord, Z haut, mm ; origine = centroïde de l'emprise OSM (12.4537301, 41.9021540)
au niveau du parvis. Axe de la nef relevé sur les parties OSM : cap 89,18° (façade à l'est).
- Corps : emprise OSM (croix latine, absides de Michel-Ange), ordre géant jusqu'à 27 m, entablement
  27-31,3 m, attique jusqu'à 45,5 m (parties OSM : 46 m ; façade publiée : 45,55 m). v2 : annexes du sud
  retirées, crans du contour OSM effacés (Visvalingam, 8 m²), pilastres sur les pans de 3,5 m et plus.
- Toits à deux pans de la nef et du transept, 29 m de large, faîtage à 51,5 m (v1 : 54 m, partie OSM).
- Coupole : socle (partie OSM 46-60 m) jusqu'à 57 m, tambour de 51 m de diamètre et seize contreforts
  à colonnes jumelées jusqu'à 76,4 m, attique jusqu'à 82 m, calotte à deux centres (rayon 24 m à la
  naissance) jusqu'à 110 m (partie OSM 60-110 m), seize nervures, lanterne (partie OSM 110-134 m),
  boule et croix au sommet à 136,57 m (hauteur publiée).
- Coupoles mineures : les deux de Vignole côté façade (partie OSM 46-54 m, ici tambour, calotte,
  lanternon jusqu'à 72,5 m, hauteur estimée), les deux de l'ouest basses (46-54 m, OSM).
- Façade de Maderno : 8 colonnes géantes aux places relevées par OSM, pilastres des travées latérales,
  portails, loge des bénédictions, fronton, attique, balustrade et 13 statues simplifiées (5,7 m),
  deux cadrans d'horloge.
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

PLAN = sys.argv[2] if len(sys.argv) > 2 else __import__('os').environ.get('WORK', 'work') + '/stp/plan.json'
D = json.load(open(PLAN))
CAP = 89.18
C = (-29.38, 0.30)                 # centre du socle de la coupole (partie OSM 149240100)
s = Script(CAP, centre=C)
ea, eb = s.ea, s.eb
def ab(x, y):
    return ((x - C[0]) * ea[0] + (y - C[1]) * ea[1], (x - C[0]) * eb[0] + (y - C[1]) * eb[1])
def part(pid):
    return Polygon(D['parts'][str(pid)]['xy']).buffer(0)
def anneau(p):
    return [tuple(map(float, q)) for q in list(p.exterior.coords)[:-1]]

ZE0, ZE1, ZA = 27.0, 31.3, 45.5     # entablement, haut de l'attique
SEUIL_CRAN = 8.0                    # m², aire sous laquelle un sommet du contour OSM est un cran à effacer (4 et 6 laissent le cran de 0,9 m du flanc sud ; 8 : 61 sommets, 136 m² d’écart sur 22 100)
emp = Polygon(D['emprise']).buffer(0)
# Les deux annexes du sud (parties OSM sans hauteur, couloirs vers la sacristie) ne sont pas la basilique :
# retirées de l'emprise et non modélisées (en v1, deux blocs de 12 m qui sortaient au pied du flanc sud).
annexes = [part(1587316186).intersection(emp), part(1587316187).intersection(emp)]
corps = emp.difference(unary_union([a.buffer(0.02) for a in annexes]))
if corps.geom_type != 'Polygon':
    corps = max(corps.geoms, key=lambda g: g.area)
def visvalingam(poly, seuil):
    # retire un à un les sommets dont le triangle avec ses voisins a la plus petite aire, tant qu'elle est
    # sous le seuil : efface les crans de 0,5 à 1 m du tracé OSM (aire 1 à 3 m²) sans facetter les absides
    # (triangles de 5 m² et plus entre segments de 6 m sur un rayon de 20 m)
    P = list(poly.exterior.coords)[:-1]
    def aire(i):
        (x0, y0), (x1, y1), (x2, y2) = P[i - 1], P[i], P[(i + 1) % len(P)]
        return abs((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)) / 2
    while len(P) > 4:
        i = min(range(len(P)), key=aire)
        if aire(i) >= seuil:
            break
        del P[i]
    return Polygon(P).buffer(0)
corps = visvalingam(corps.simplify(0.15), SEUIL_CRAN)
A = [ab(x, y) for x, y in corps.exterior.coords]
AF = max(a for a, b in A)                                     # nu de la façade
front = [b for a, b in A if a > AF - 0.6]
BS, BN = min(front), max(front)
print('façade a', round(AF, 2), 'b', round(BS, 2), round(BN, 2), file=sys.stderr)

# --- corps de la basilique
s.prisme("Corps", "Basilique", [anneau(corps)], 0.0, ZA, monde=True)
mitre = dict(join_style=2, mitre_limit=3.0)
s.prisme("Entablement", "Basilique", [anneau(corps.buffer(0.8, **mitre))], ZE0, ZE1, monde=True)
s.prisme("Corniche", "Basilique", [anneau(corps.buffer(0.6, **mitre))], ZA - 0.9, ZA, monde=True)
s.prisme("Plinthe", "Basilique", [anneau(corps.buffer(0.5, **mitre))], 0.0, 1.6, monde=True)
# pilastres de l'ordre géant le long des murs de Michel-Ange (pas sur la façade de Maderno)
n_pil, pil = 0, []
ext = list(corps.exterior.coords)
for (x0, y0), (x1, y1) in zip(ext[:-1], ext[1:]):
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 3.5 or max(ab(x0, y0)[0], ab(x1, y1)[0]) > AF - 22:
        continue
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = uy, -ux
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    if corps.contains(Point(mx + nx * 0.3, my + ny * 0.3)):
        nx, ny = -nx, -ny
    k = int((L - 2.4) // 8.5) + 1
    for j in range(k):
        t = L / 2 + (j - (k - 1) / 2) * 8.5
        px, py = x0 + ux * t, y0 + uy * t
        q = [(px - ux * 1.2 - nx * 0.2, py - uy * 1.2 - ny * 0.2), (px + ux * 1.2 - nx * 0.2, py + uy * 1.2 - ny * 0.2),
             (px + ux * 1.2 + nx * 0.55, py + uy * 1.2 + ny * 0.55), (px - ux * 1.2 + nx * 0.55, py - uy * 1.2 + ny * 0.55)]
        s.prisme(f"Pilastre {n_pil}", "Basilique", [q], 1.5, ZE0 + 0.1, monde=True); n_pil += 1
        pil.append(Polygon(q))
print('pilastres', n_pil, file=sys.stderr)
# deux pilastres ferment l'entrée d'un ressaut étroit : la plinthe et l'entablement en font des poches closes
# (0,07 et 0,23 m², deux coquilles de vide dans le corps) ; on les remplit
u = unary_union([corps] + pil)
for i, h in enumerate(getattr(u, 'interiors', [])):
    s.prisme(f"Poche remplie {i}", "Basilique", [anneau(Polygon(h).buffer(0.05, join_style=2))], 0.0, ZE1, monde=True)

# --- façade de Maderno, dans son propre repère : son nu est à 0,27° de la perpendiculaire à l'axe relevé
# (136,50 m au sud, 135,96 m au nord), et un repère unique laisserait des pilastres décollés du mur
import numpy as np
fa = np.array([(a, b) for a, b in A if a > AF - 0.6])
k_nu = np.polyfit(fa[:, 1], fa[:, 0], 1)[0]                  # da/db le long du nu
n = math.hypot(1.0, k_nu)
ea0, eb0 = ea, eb
s.ea = ((ea[0] - k_nu * eb[0]) / n, (ea[1] - k_nu * eb[1]) / n)
s.eb = ((eb[0] + k_nu * ea[0]) / n, (eb[1] + k_nu * ea[1]) / n)
ea, eb = s.ea, s.eb
A2 = [ab(x, y) for x, y in corps.exterior.coords]
fr = [(a, b) for a, b in A2 if a > max(q[0] for q in A2) - 0.6]
AF = float(np.median([a for a, b in fr]))
BS, BN = min(b for a, b in fr), max(b for a, b in fr)
print('repère de la façade : %.2f° ; nu %.2f, b %.2f %.2f' % (math.degrees(math.atan(k_nu)), AF, BS, BN), file=sys.stderr)
# colonnes : parties OSM (fûts de 0,2 à 30 m)
COL = sorted(ab(*part(pid).centroid.coords[0])[1] for pid in (244067213, 244067214, 244067215, 244067216, 244067217, 244067218, 388852951, 388852953))
BF = sum(COL) / len(COL)
print('colonnes', [round(b, 1) for b in COL], 'milieu', round(BF, 2), file=sys.stderr)
BC0, BC1 = BF - 29.6, BF + 29.6                               # partie centrale (partie OSM 30-46 m)
s.rect("Retrait du portique", "Basilique", AF - 1.1, AF + 3, BC0, BC1, -1.0, ZE0, operation="cut")
# portails, loge des bénédictions, fenêtres des travées
travees = [(BF, 5.6), ((COL[2] + COL[3]) / 2, 3.4), ((COL[4] + COL[5]) / 2, 3.4), ((COL[0] + COL[1]) / 2, 4.6), ((COL[6] + COL[7]) / 2, 4.6)]
for i, (b, w) in enumerate(travees):
    s.rect(f"Portail {i}", "Basilique", AF - 2.8, AF + 1, b - w / 2, b + w / 2, -1.0, 9.5 if i else 11.0, operation="cut")
    s.rect(f"Fenêtre {i}", "Basilique", AF - 2.2, AF + 1, b - w / 2 + 0.3, b + w / 2 - 0.3, 15.5, 22.5 if i else 23.5, operation="cut")
side = [(BC0 - 4.0, BS + 1.5), (BC1 + 4.0, BN - 1.5)]
for i, (b0, b1) in enumerate(side):
    bm = (b0 + b1) / 2
    s.rect(f"Arcade {i}", "Basilique", AF - 1.6, AF + 1, bm - 2.6, bm + 2.6, -1.0, 10.0, operation="cut")
    s.rect(f"Fenêtre latérale {i}", "Basilique", AF - 1.0, AF + 1, bm - 1.8, bm + 1.8, 14.5, 21.0, operation="cut")
# fenêtres de l'attique
bays = [BC0 - 6.0, (COL[0] + COL[1]) / 2, (COL[2] + COL[3]) / 2, BF, (COL[4] + COL[5]) / 2, (COL[6] + COL[7]) / 2, BC1 + 6.0]
for i, b in enumerate(bays):
    s.rect(f"Fenêtre d'attique {i}", "Basilique", AF - 0.7, AF + 1, b - 1.3, b + 1.3, 35.5, 40.0, operation="cut")
# colonnes engagées
for i, b in enumerate(COL):
    x, y = s.xy(AF - 1.1, b)
    revolution(s, f"Colonne {i}", "Basilique", x, y,
               [(0.0, 0.0), (1.85, 0.0), (1.85, 1.0), (1.5, 1.4), (1.35, 1.9), (1.2, 24.6), (1.45, 24.9), (1.7, 26.2), (1.9, ZE0 + 0.1), (0.0, ZE0 + 0.1)])
# pilastres des travées latérales et des angles
PF = [BC0 - 1.6, BS + 1.6, BC1 + 1.6, BN - 1.6] + [(b0 + b1) / 2 + d for b0, b1 in side for d in (-4.4, 4.4)]
for i, b in enumerate(PF):
    s.rect(f"Pilastre de façade {i}", "Basilique", AF - 0.2, AF + 0.7, b - 1.4, b + 1.4, 0.0, ZE0 + 0.1)
# fronton sur les quatre colonnes du milieu
s.vertical("Fronton", "Basilique", (*s.xy(AF + 0.3, BF), 0.0), eb,
           [[(-14.6, ZE1 - 0.1), (14.6, ZE1 - 0.1), (0.0, 36.4)]], 2.2)
# balustrade, statues (le Christ, saint Jean-Baptiste, onze apôtres) sur la partie centrale
s.rect("Balustrade", "Basilique", AF - 2.0, AF + 0.4, BS + 0.5, BN - 0.5, ZA - 0.1, ZA + 1.1)
for i in range(13):
    b = BF + (i - 6) * 4.55
    s.rect(f"Socle de statue {i}", "Basilique", AF - 0.85, AF + 0.25, b - 0.55, b + 0.55, ZA + 1.0, ZA + 1.9)
    x, y = s.xy(AF - 0.3, b)
    revolution(s, f"Statue {i}", "Basilique", x, y,
               [(0.0, ZA + 1.8), (0.62, ZA + 1.8), (0.66, ZA + 3.2), (0.55, ZA + 5.0), (0.62, ZA + 5.8), (0.42, ZA + 6.25),
                (0.22, ZA + 6.4), (0.33, ZA + 6.75), (0.3, ZA + 7.1), (0.0, ZA + 7.25)])
# cadrans d'horloge (Valadier) au-dessus des arcades latérales
for i, (b0, b1) in enumerate(side):
    bm = (b0 + b1) / 2
    disque = [(2.0 * math.cos(2 * math.pi * k / 32), 39.6 + 2.0 * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    s.vertical(f"Horloge {i}", f"Horloge {i}", (*s.xy(AF + 0.15, bm), 0.0), eb, [[(u, z) for u, z in disque]], 0.5)

s.ea, s.eb = ea0, eb0
ea, eb = ea0, eb0
# --- toits à deux pans de la nef et du transept
# Toits de plomb à faible pente sur les berceaux (voûte de la nef à 44,8 m sous clé) : égout au ras de la
# terrasse, faîtage à 51,5 m (23°), sous la tête des statues de la façade (52,7 m) ; la partie OSM (46-54 m,
# 29° sur 29 m de large) faisait un comble raide qui dominait la façade en « hangar »
ZFAITE = 51.5
pignon = [[(-14.5, ZA - 0.3), (14.5, ZA - 0.3), (0.0, ZFAITE)]]
xn, yn = s.xy((-64.0 + AF - 22.0) / 2, -1.5)
s.vertical("Toit de la nef", "Toits", (xn, yn, 0.0), eb, pignon, AF - 22.0 + 64.0)
s.vertical("Toit du transept", "Toits", (C[0], C[1], 0.0), ea, pignon, 92.0)   # jusqu'aux petits dômes

# --- coupole de Michel-Ange
s.prisme("Socle de la coupole", "Basilique", [anneau(part(149240100))], ZA - 0.2, 57.0, monde=True)
revolution(s, "Tambour", "Basilique", C[0], C[1],
           [(0.0, 56.8), (25.5, 56.8), (25.5, 74.0), (26.6, 74.0), (26.6, 76.4), (25.2, 76.4), (25.2, 81.0), (25.6, 81.0),
            (25.6, 82.0), (0.0, 82.0)])
def radial(phi, r0, r1, w):
    c, sn = math.cos(phi), math.sin(phi)
    return [(C[0] + r * c - t * sn, C[1] + r * sn + t * c) for r, t in ((r0, -w), (r1, -w), (r1, w), (r0, w))]
PHI0 = math.radians(90 - CAP) + math.pi / 16                   # contreforts de part et d'autre de l'axe
for k in range(16):
    phi = PHI0 + k * math.pi / 8
    s.prisme(f"Fenêtre du tambour {k}", "Basilique", [radial(phi + math.pi / 16, 24.6, 26.5, 1.6)], 61.0, 70.5, operation="cut", monde=True)
for k in range(16):
    phi = PHI0 + k * math.pi / 8
    s.prisme(f"Contrefort {k}", "Basilique", [radial(phi, 24.5, 28.3, 2.4)], 56.9, 74.1, monde=True)
    for t in (-1.45, 1.45):
        cx = C[0] + 28.7 * math.cos(phi) - t * math.sin(phi); cy = C[1] + 28.7 * math.sin(phi) + t * math.cos(phi)
        s.prisme(f"Colonne du tambour {k} {t}", "Basilique",
                 [[(cx + 0.85 * math.cos(2 * math.pi * j / 16), cy + 0.85 * math.sin(2 * math.pi * j / 16)) for j in range(16)]],
                 56.9, 74.1, monde=True)
    s.prisme(f"Ressaut {k}", "Basilique", [radial(phi, 24.5, 29.9, 3.0)], 74.0, 76.4, monde=True)
    s.prisme(f"Pilastre d'attique {k}", "Basilique", [radial(phi, 24.5, 26.3, 1.4)], 76.3, 81.1, monde=True)
# calotte à deux centres : tangente verticale à la naissance (r 24 m à 82 m), r 6,5 m à 110 m
R0, Z0, RT, ZT = 24.0, 82.0, 6.5, 110.0
rc = (RT ** 2 + (ZT - Z0) ** 2 - R0 ** 2) / (2 * (RT - R0))
RR = R0 - rc
def rdome(z):
    return rc + math.sqrt(max(RR ** 2 - (z - Z0) ** 2, 0.0))
zs = [Z0 + (ZT - Z0) * i / 24 for i in range(25)]
revolution(s, "Coupole", "Coupole", C[0], C[1], [(0.0, Z0 - 0.1), (R0, Z0 - 0.1)] + [(rdome(z), z) for z in zs[1:]] + [(0.0, ZT)])
print('calotte : centre r', round(rc, 2), 'rayon', round(RR, 2), file=sys.stderr)
revolution(s, "Anneau bas", "Nervures", C[0], C[1], [(23.4, 81.0), (25.4, 81.0), (25.4, 83.2), (23.4, 83.2)])
revolution(s, "Anneau haut", "Nervures", C[0], C[1], [(5.6, 109.0), (7.7, 109.0), (7.7, 110.7), (5.6, 110.7)])
zr = [82.6 + (109.6 - 82.6) * i / 20 for i in range(21)]
for k in range(16):
    phi = PHI0 + k * math.pi / 8
    prof = [(rdome(z) + 0.75, z) for z in zr] + [(rdome(z) - 0.4, z) for z in reversed(zr)]
    s.vertical(f"Nervure {k}", "Nervures", (C[0], C[1], 0.0), (math.cos(phi), math.sin(phi)), [prof], 1.5)
# lanterne, flèche, boule et croix
revolution(s, "Lanterne", "Lanterne", C[0], C[1],
           [(0.0, 109.9), (6.7, 109.9), (6.7, 111.3), (5.0, 111.3), (5.0, 120.2), (6.9, 120.2), (6.9, 121.7), (0.0, 121.7)])
for k in range(8):
    phi = PHI0 + k * math.pi / 4
    s.prisme(f"Colonnes de la lanterne {k}", "Lanterne", [radial(phi, 4.8, 6.5, 0.9)], 111.2, 120.3, monde=True)
revolution(s, "Flèche", "Flèche", C[0], C[1],
           [(0.0, 121.6), (5.7, 121.6), (4.9, 123.0), (3.4, 125.2), (2.0, 127.8), (1.1, 130.4), (0.75, 132.3), (0.6, 133.0), (0.0, 133.0)])
revolution(s, "Boule", "Croix", C[0], C[1],
           [(0.0, 132.85)] + [(1.0 * math.sin(math.pi * i / 12), 133.85 - 1.0 * math.cos(math.pi * i / 12)) for i in range(1, 12)] + [(0.0, 134.85)])
s.rect("Fût de la croix", "Croix", -0.2, 0.2, -0.2, 0.2, 134.7, 136.57)
s.rect("Bras de la croix", "Croix", -0.2, 0.2, -0.75, 0.75, 135.55, 135.9)

# --- coupoles mineures
for i, (a, b) in enumerate(((36.6, 36.1), (37.6, -38.4))):           # Vignole, côté façade
    x, y = s.xy(a, b)
    s.poly_reg(f"Tambour mineur {i}", "Basilique", a, b, 8.4, 8, ZA - 0.2, 55.6, rot=math.radians(CAP) + math.pi / 8)
    revolution(s, f"Calotte mineure {i}", f"Coupole mineure {i}", x, y,
               [(0.0, 55.5), (7.9, 55.5), (7.9, 56.6), (7.4, 59.0), (6.4, 61.5), (4.9, 63.5), (2.9, 65.2), (2.1, 65.6), (0.0, 65.6)])
    revolution(s, f"Lanternon {i}", f"Lanternon {i}", x, y,
               [(0.0, 65.5), (2.0, 65.5), (2.0, 66.1), (1.6, 66.1), (1.6, 69.6), (2.0, 69.6), (2.0, 70.2), (1.2, 71.2), (0.4, 72.2), (0.0, 72.5)])
for i, (a, b) in enumerate(((-36.5, -38.5), (-37.6, 36.1))):          # côté ouest, basses
    x, y = s.xy(a, b)
    revolution(s, f"Calotte basse {i}", f"Coupole basse {i}", x, y,
               [(0.0, ZA - 0.2), (8.6, ZA - 0.2), (8.6, 47.0), (8.0, 49.3), (6.6, 51.3), (4.4, 52.9), (2.0, 53.8), (0.0, 54.0)])
    revolution(s, f"Lanternon bas {i}", f"Lanternon bas {i}", x, y,
               [(0.0, 53.7), (1.3, 53.7), (1.3, 55.6), (0.6, 56.6), (0.0, 57.0)])
for i, (a, b) in enumerate(((14.1, 54.6), (15.6, -51.8))):            # petits dômes (parties OSM 46-54 m)
    x, y = s.xy(a, b)
    revolution(s, f"Petit dôme {i}", f"Petit dôme {i}", x, y,
               [(0.0, ZA - 0.2), (4.2, ZA - 0.2), (4.2, 47.0), (3.6, 49.3), (2.3, 51.0), (0.8, 51.9), (0.0, 52.0)])
for i, (a, b) in enumerate(((-16.2, 54.6), (-18.1, -52.4))):          # toits en pavillon (parties OSM 46-50 m)
    s.rect(f"Pavillon {i}", f"Pavillon {i}", a - 4.4, a + 4.4, b - 4.4, b + 4.4, ZA - 0.2, 49.5, taper=-40)

TRAV = "#d9cfb6"
s.couleur(["Basilique", "Lanterne"] + [f"Lanternon {i}" for i in range(2)] + [f"Lanternon bas {i}" for i in range(2)], TRAV, "Travertin", rugo=0.85)
s.couleur(["Nervures"], "#e4dccb", "Travertin clair", rugo=0.8)
s.couleur(["Coupole", "Flèche", "Toits"] + [f"Coupole mineure {i}" for i in range(2)] + [f"Coupole basse {i}" for i in range(2)]
          + [f"Petit dôme {i}" for i in range(2)] + [f"Pavillon {i}" for i in range(2)], "#7f8b94", "Plomb", metal=0.3, rugo=0.55)
s.couleur(["Croix"], "#c9a64b", "Bronze doré", metal=0.8, rugo=0.35)
s.couleur(["Horloge 0", "Horloge 1"], "#2f3a44", "Cadran", rugo=0.5)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
