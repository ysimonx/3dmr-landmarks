"""Cathédrale Saint-Basile (Barma et Postnik, 1555-1561), d'après les building:part OSM (relation/3030568) :
centres, plans octogonaux et hauteurs des neuf églises, du clocher, des porches et de la chapelle Saint-Basile.
Repère du kit X est, Y nord, Z haut, mètres (mm dans le script) ; origine = ancre de la vue
(55.75249332 / 37.62308838) au sol. Bulbes en révolution d'après les tranches OSM (rayon équivalent par
tranche de 0,5 m), découpés en anneaux de couleur : les torsades et pointes de diamant sont simplifiées."""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution

D = __import__('os').environ.get('WORK', 'work') + '/basil/'
prep = json.load(open(D + 'prep.json')); P = {q['id']: q for q in prep['parts']}
s = Script(0.0, (0.0, 0.0))      # a = nord (y), b = est (x)
COUL = {}                        # couleur -> corps
def coul(c, corps): COUL.setdefault(c, []).append(corps)

def octo(cx, cy, R, rot=4.8, n=8):
    return [(cx + R * math.cos(math.radians(rot + 360 * i / n)), cy + R * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]
def prisme_xy(nom, corps, pts, z0, z1, **kw): s.prisme(nom, corps, [pts], z0, z1, monde=True, **kw)
def tente(nom, corps, cx, cy, R0, R1, z0, z1, rot=4.8):
    """Pyramide octogonale tronquée : rayon de sommet R0 en bas, R1 en haut (angle d'inclinaison des pans)."""
    c = math.cos(math.pi / 8); ang = math.degrees(math.atan((R0 - R1) * c / (z1 - z0)))
    prisme_xy(nom, corps, octo(cx, cy, R0, rot), z0, z1, taper=-ang)
def boite(nom, corps, x0, x1, y0, y1, z0, z1): s.rect(nom, corps, y0, y1, x0, x1, z0, z1)
def rot_de(pid):
    q = P[pid]; x, y = q['pts'][0]; return math.degrees(math.atan2(y - q['c'][1], x - q['c'][0])) % 45.0

# Bulbe : rayon relatif au rayon maximal en fonction de t = (z - z0)/H, ajusté sur les tranches OSM de l'église
# de l'Entrée à Jérusalem (0,05 → 0,81 ; 0,275 → 1,0 ; 0,525 → 0,74 ; 0,775 → 0,33 ; 0,975 → 0,14).
PROFIL = [(0.0, None), (0.05, 0.82), (0.14, 0.95), (0.27, 1.0), (0.38, 0.95), (0.48, 0.84), (0.58, 0.69),
          (0.68, 0.52), (0.78, 0.35), (0.87, 0.22), (0.94, 0.13), (1.0, 0.06)]
COUPES = [0.0, 0.10, 0.20, 0.32, 0.44, 0.56, 0.70, 1.0]
def r_de(t, Rn, Rm):
    pr = [(0.0, Rn / Rm)] + PROFIL[1:]
    for (t0, r0), (t1, r1) in zip(pr, pr[1:]):
        if t <= t1 + 1e-9: return Rm * (r0 + (r1 - r0) * (t - t0) / (t1 - t0))
    return Rm * pr[-1][1]
def bulbe(nom, cx, cy, z0, H, Rn, Rm, couleurs):
    pr = [(0.0, Rn / Rm)] + PROFIL[1:]
    for k, (ta, tb) in enumerate(zip(COUPES, COUPES[1:])):
        ts = [ta] + [t for t, _ in pr if ta < t < tb] + [tb]
        prof = [(0.0, z0 + H * ta)] + [(r_de(t, Rn, Rm), z0 + H * t) for t in ts] + [(0.0, z0 + H * tb)]
        corps = f"{nom} {k + 1}"
        revolution(s, corps, corps, cx, cy, prof); coul(couleurs[k % len(couleurs)], corps)
OR = "#d9a521"
def croix(nom, cx, cy, z0, L):
    e = max(0.08, L * 0.06); corps = f"Croix {nom}"
    boite(corps, corps, cx - e, cx + e, cy - e, cy + e, z0, z0 + L)
    boite(corps, corps, cx - L * 0.28, cx + L * 0.28, cy - e, cy + e, z0 + L * 0.62, z0 + L * 0.62 + 2 * e)
    coul(OR, corps)

BRIQUE, BLANC = "Brique", "Pierre blanche"
# Soubassement (podklet) sur toute l'emprise, galeries au-dessus (partie 227681487, 11,8 m).
prisme_xy("Soubassement", BRIQUE, [tuple(p) for p in prep['emprise'][0][:-1]], 0.0, 7.0)
prisme_xy("Galeries", BRIQUE, [tuple(p) for p in P[227681487]['pts'][:-1]], 6.9, 11.8)

# Église centrale de l'Intercession : octogone, kokochniks en gradins, tambour, tente à 54,6 m, bulbe d'or, croix à 60 m.
cx, cy = P[227682048]['c']; rc = rot_de(227681922)
prisme_xy("Octogone central", BRIQUE, octo(cx, cy, 7.46, rc), 6.9, 22.0)
prisme_xy("Octogone central haut", BRIQUE, octo(cx, cy, 6.85, rc), 21.9, 28.5)
prisme_xy("Corniche centrale", BLANC, octo(cx, cy, 7.24, rc), 28.5, 29.7)
tente("Kokochniks centraux", BLANC, cx, cy, 6.6, 4.9, 29.6, 34.6, rc)
revolution(s, "Tambour central", BRIQUE, cx, cy, [(0, 29.6), (4.46, 29.6), (4.46, 39.4), (0, 39.4)])
prisme_xy("Corniche du tambour", BLANC, octo(cx, cy, 5.0, rot_de(227682048)), 39.4, 40.2)
tente("Tente centrale", "Tente centrale", cx, cy, 4.63, 0.95, 40.2, 52.6, rot_de(227682048))
revolution(s, "Lanterne centrale", "Lanterne centrale", cx, cy, [(0, 52.5), (0.9, 52.5), (0.9, 56.0), (0, 56.0)])
bulbe("Bulbe central", cx, cy, 55.9, 3.6, 1.0, 1.8, [OR])
croix("centrale", cx, cy, 59.4, 0.6 + 1.6)

# Quatre grandes églises (axes) : octogone, corniche, kokochniks, tambour octogonal, bulbe, croix.
GRANDES = [  # nom, partie de l'octogone bas, centre, haut du tambour, hauteur du bulbe, rayon max, couleurs
    ("Entrée à Jérusalem", 227681838, (-14.66, -7.86), 29.0, 10.0, 4.3, ["#c23b22", "#f1ece0"]),
    ("Cyprien et Justine", None, (-7.34, 11.24), 27.0, 9.6, 4.6, ["#2e8b57", "#e7b52c"]),
    ("Trinité", None, (11.32, 5.61), 27.0, 9.6, 4.6, ["#2d6db5", "#f1ece0"]),
    ("Saint-Nicolas", None, (4.98, -13.31), 27.0, 9.6, 4.6, ["#2e8b57", "#c23b22"]),
]
for nom, pid, (gx, gy), zt, H, Rm, cs in GRANDES:
    r = rot_de(pid) if pid else 4.8
    prisme_xy(f"Octogone {nom}", BRIQUE, octo(gx, gy, 4.1, r), 6.9, 19.0)
    prisme_xy(f"Corniche {nom}", BLANC, octo(gx, gy, 4.75, r), 18.9, 20.2)
    tente(f"Kokochniks {nom}", BLANC, gx, gy, 4.3, 3.4, 20.1, 23.5, r)
    prisme_xy(f"Tambour {nom}", BRIQUE, octo(gx, gy, 3.05, r), 20.1, zt - 0.6)
    prisme_xy(f"Collier {nom}", BLANC, octo(gx, gy, 3.3, r), zt - 0.7, zt)
    bulbe(f"Bulbe {nom}", gx, gy, zt - 0.05, H, 3.0, Rm, cs)
    croix(nom, gx, gy, zt - 0.05 + H - 0.05, 2.1)

# Quatre petites églises (diagonales) : base, tambour octogonal, bulbe à 25,5 m (tranches OSM : rayon max 2,9 m vers 22,7 m).
PETITES = [
    ("Grégoire d'Arménie", 227681837, ["#e07b20", "#2e8b57"]),
    ("Alexandre Svirski", 227681789, ["#e7b52c", "#c23b22"]),
    ("Varlaam de Khoutyne", 227682068, ["#c23b22", "#e7b52c"]),
    ("Jean le Miséricordieux", 227682076, ["#2e8b57", "#f1ece0"]),
]
for nom, pid, cs in PETITES:
    gx, gy = P[pid]['c']; r = rot_de(pid)
    prisme_xy(f"Base {nom}", BRIQUE, octo(gx, gy, 3.1, r), 6.9, 15.4)
    tente(f"Kokochniks {nom}", BLANC, gx, gy, 3.1, 2.5, 15.3, 16.8, r)
    prisme_xy(f"Tambour {nom}", BRIQUE, octo(gx, gy, 2.33, r), 15.3, 20.5)
    prisme_xy(f"Collier {nom}", BLANC, octo(gx, gy, 2.5, r), 20.4, 21.0)
    bulbe(f"Bulbe {nom}", gx, gy, 20.95, 4.55, 2.2, 2.9, cs)
    croix(nom, gx, gy, 25.45, 1.5)

# Chapelle Saint-Basile (1588), au nord-est : tambour et bulbe à 18,5 m.
gx, gy = P[227682089]['c']
prisme_xy("Chapelle Saint-Basile", BRIQUE, octo(gx, gy, 2.25), 6.9, 14.0)
bulbe("Bulbe Saint-Basile", gx, gy, 13.95, 4.55, 2.0, 2.65, ["#2e8b57", OR])
croix("Saint-Basile", gx, gy, 18.45, 1.3)

# Clocher (1680) à l'est : base, beffroi, tente verte à lucarnes simplifiée, petit bulbe d'or, croix à 32 m.
bx, by = P[227681822]['c']
prisme_xy("Base du clocher", BRIQUE, octo(bx, by, 3.79), 6.9, 13.6)
prisme_xy("Beffroi", BLANC, octo(bx, by, 3.25), 13.5, 19.0)
tente("Tente du clocher", "Tente du clocher", bx, by, 3.25, 0.5, 18.9, 30.2)
bulbe("Bulbe du clocher", bx, by, 30.15, 0.85, 0.45, 0.7, [OR])
croix("du clocher", bx, by, 30.95, 1.05)

# Porches : tentes vertes sur les escaliers (parties OSM, roof:colour green).
for k, pid in enumerate((227681809, 227681866, 227681978, 227682109)):
    q = P[pid]; px, py = q['c']; z0 = float(q['tags']['min_height']); z1 = float(q['tags']['height'])
    tente(f"Tente du porche {k + 1}", f"Tente du porche {k + 1}", px, py, 2.22, 0.12, z0, z1, rot_de(pid))
    coul("#3f7f5a", f"Tente du porche {k + 1}")

coul("#a8432f", BRIQUE); coul("#ece6d6", BLANC); coul("#e2d3ae", "Tente centrale"); coul("#e2d3ae", "Lanterne centrale")
coul("#3f7f5a", "Tente du clocher")
MAT = {OR: (0.6, 0.35)}
for c, corps in COUL.items():
    m, rg = MAT.get(c, (0.0, 0.6 if c.startswith("#a8") else 0.45))
    s.couleur(corps, c, f"Couleur {c}", m, rg)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
