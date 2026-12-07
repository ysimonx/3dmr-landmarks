"""Porte de Brandebourg (Carl Gotthard Langhans, 1788-1791 ; quadrige de Johann Gottfried Schadow, 1793),
d'après les cotes publiées et les building:part OSM du chemin way/518071791.

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (13.3777025, 52.5162749)
au sol de la Pariser Platz.
- Emprise OSM 33,9 × 12,9 m, grand axe au cap −6,52° ; parties OSM (hauteurs relevées par les
  contributeurs berlinois) : 12 colonnes de 1,73 m de diamètre (cercles de 20 sommets, r = 0,867 m),
  6 murs entre les paires de colonnes, colonnes et murs jusqu'à 13,5 m ; entablement 13,5-16 m ;
  dalle de corniche 16-16,8 m ; attique 16,8-19,7 m aux ailes, 16,8-20 m au centre.
- Cotes publiées (Wikipédia allemande, d'après Demps 1991) : colonnes de 13,5 m, base de 1,73 m ;
  passage central de 5,65 m (18 pieds), les autres de 3,80 m ; bâtiment 20,3 m ; quadrige jusqu'à
  ≈ 26 m. La largeur de 62,5 m (65,5 m en anglais) compte les ailes latérales, bâtiments OSM à part :
  le modèle se limite au corps central.
- Ordre dorique : fûts cannelés (20 cannelures) avec galbe, échine et abaque ; frise à triglyphes
  (16 métopes par grande face). Quadrige simplifié : quatre chevaux cabrés, char, Victoria ailée et son
  enseigne (couronne, aigle) ; bronze vert-de-gris, tourné vers l'est (vers la ville).
"""
import json, math, sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, mm

D = __import__('os').environ.get('WORK', 'work') + '/bg/'
P = json.load(open(D + 'parts_loc.json'))
CAP = -6.52
s = Script(CAP)
ab = lambda x, y: (x * s.ea[0] + y * s.ea[1], x * s.eb[0] + y * s.eb[1])      # monde → (a, b)
G = "Porte"
poly = lambda k: [tuple(p) for p in P[str(k)]['poly'][:-1]]

# --- colonnes : plinthe de granit, fût cannelé galbé, échine, abaque
COLS = [206159275, 206159276, 206159277, 206159278, 206159279, 206159280, 206159281, 206159282, 206159283, 206159284, 206159285, 206159286]
for k in COLS:
    pts = np.array(P[str(k)]['poly'][:-1]); cx, cy = pts.mean(0)
    a, b = ab(cx, cy)
    s.rect(f"Plinthe {k}", G, a - 1.05, a + 1.05, b - 1.05, b + 1.05, -0.3, 0.35)
    etoile = [(a + (0.865 if i % 2 == 0 else 0.805) * math.cos(i * math.pi / 20), b + (0.865 if i % 2 == 0 else 0.805) * math.sin(i * math.pi / 20)) for i in range(40)]
    s.prisme(f"Fût {k}", G, [etoile], 0.3, 12.65, taper=-0.8)
    s.poly_reg(f"Échine {k}", G, a, b, 0.72, 24, 12.6, 13.05, taper=28.0)
    s.rect(f"Abaque {k}", G, a - 1.0, a + 1.0, b - 1.0, b + 1.0, 13.05, 13.5)
# --- murs entre les paires de colonnes (parties OSM)
for k in (206001643, 206159287, 206159288, 206159290, 206159292, 206159293):
    s.prisme(f"Mur {k}", G, [poly(k)], -0.3, 13.5, monde=True)
# --- entablement : architrave et frise sur le polygone OSM, triglyphes, corniche, dalle OSM, attique OSM
s.prisme("Architrave et frise", G, [poly(496376285)], 13.45, 15.5, monde=True)
E = np.array([ab(x, y) for x, y in poly(496376285)]); a0, a1 = E[:, 0].min(), E[:, 0].max(); b0, b1 = E[:, 1].min(), E[:, 1].max()
print('entablement a', round(a0, 2), round(a1, 2), 'b', round(b0, 2), round(b1, 2), file=sys.stderr)
cols_a = sorted({round(ab(*np.array(P[str(k)]['poly'][:-1]).mean(0))[0], 1) for k in COLS if ab(*np.array(P[str(k)]['poly'][:-1]).mean(0))[1] < 0})
tri = []
for i, ca in enumerate(cols_a):
    tri.append(ca)
    if i + 1 < len(cols_a):
        n = 3 if i == 2 else 2
        tri += [ca + (cols_a[i + 1] - ca) * j / (n + 1) for j in range(1, n + 1)]
print('triglyphes par grande face', len(tri), file=sys.stderr)
for i, ta in enumerate(tri):
    s.rect(f"Triglyphe ouest {i}", G, ta - 0.38, ta + 0.38, b0 - 0.14, b0 + 0.2, 14.45, 15.45)
    s.rect(f"Triglyphe est {i}", G, ta - 0.38, ta + 0.38, b1 - 0.2, b1 + 0.14, 14.45, 15.45)
for i, tb in enumerate(np.linspace(b0 + 0.6, b1 - 0.6, 4)):
    s.rect(f"Triglyphe nord {i}", G, a1 - 0.2, a1 + 0.14, tb - 0.38, tb + 0.38, 14.45, 15.45)
    s.rect(f"Triglyphe sud {i}", G, a0 - 0.14, a0 + 0.2, tb - 0.38, tb + 0.38, 14.45, 15.45)
s.rect("Corniche", G, a0 - 0.55, a1 + 0.55, b0 - 0.55, b1 + 0.55, 15.45, 16.05)
s.prisme("Dalle de corniche", G, [poly(206004656)], 16.0, 16.8, monde=True)
s.prisme("Attique nord", G, [poly(496376284)], 16.75, 19.7, monde=True)
s.prisme("Attique sud", G, [poly(1222287191)], 16.75, 19.7, monde=True)
s.prisme("Attique central", G, [poly(1222287190)], 16.75, 20.0, monde=True)
# corniche d'attique : un bandeau de 0,3 m en haut de chaque partie
for k, h in ((496376284, 19.7), (1222287191, 19.7), (1222287190, 20.0)):
    Q = np.array([ab(x, y) for x, y in poly(k)])
    s.rect(f"Bandeau d'attique {k}", G, Q[:, 0].min() - 0.15, Q[:, 0].max() + 0.15, Q[:, 1].min() - 0.15, Q[:, 1].max() + 0.15, h - 0.35, h)

# --- quadrige (vers l'est, +b), sur un socle au centre de l'attique
Q = np.array([ab(x, y) for x, y in poly(1222287190)]); qa, qb = (Q[:, 0].min() + Q[:, 0].max()) / 2, (Q[:, 1].min() + Q[:, 1].max()) / 2
B = "Quadrige"; Z = 20.4
s.rect("Socle du quadrige", B, qa - 3.6, qa + 3.6, qb - 3.0, qb + 3.0, 19.95, Z)
CHEVAL = [(0.00, 0.00), (0.22, 0.00), (0.30, 0.55), (0.42, 1.00), (1.10, 1.10), (1.85, 1.12), (2.05, 0.95), (2.45, 0.62),
          (2.60, 0.70), (2.30, 1.05), (2.35, 1.30), (2.70, 1.75), (2.95, 2.30), (3.30, 2.25), (3.45, 2.35), (3.20, 2.70),
          (2.95, 2.85), (2.75, 2.70), (2.45, 2.30), (2.20, 1.95), (1.40, 1.85), (0.60, 1.90), (0.25, 1.80), (0.05, 1.55),
          (-0.20, 1.20), (-0.15, 1.10), (0.05, 1.30), (0.12, 0.60), (-0.05, 0.05)]
K = 1.25
dirb = (s.eb[0], s.eb[1])
for i, da in enumerate((-2.4, -0.8, 0.8, 2.4)):
    o = s.xy(qa + da, qb - 0.9)
    s.vertical(f"Cheval {i + 1}", B, (o[0], o[1], Z - 0.05), dirb, [[(x * K, z * K) for x, z in CHEVAL]], 0.75)
# char : caisse, roues, timon
s.rect("Caisse du char", B, qa - 1.15, qa + 1.15, qb - 2.6, qb - 1.0, Z + 0.7, Z + 1.9)
s.rect("Plancher du char", B, qa - 1.15, qa + 1.15, qb - 2.6, qb - 0.9, Z - 0.05, Z + 0.75)
for sg in (-1, 1):
    o = s.xy(qa + sg * 1.25, qb - 1.8)
    roue = [(0.85 * math.cos(2 * math.pi * j / 24), 0.85 * math.sin(2 * math.pi * j / 24) + 0.85) for j in range(24)]
    s.vertical(f"Roue {sg}", B, (o[0], o[1], Z - 0.05), dirb, [roue], 0.22)
s.rect("Timon", B, qa - 0.12, qa + 0.12, qb - 1.0, qb + 1.4, Z + 1.1, Z + 1.3)
# Victoria : robe en tronc de cône, buste, tête, ailes, bras et enseigne
s.poly_reg("Robe", B, qa, qb - 1.8, 0.55, 16, Z + 1.85, Z + 3.4, taper=-6.0)
s.poly_reg("Buste", B, qa, qb - 1.8, 0.38, 16, Z + 3.35, Z + 4.1, taper=-4.0)
s.poly_reg("Tête", B, qa, qb - 1.8, 0.24, 16, Z + 4.05, Z + 4.55)
for sg in (-1, 1):
    o = s.xy(qa + sg * 0.25, qb - 2.15)
    aile = [(0.0, 0.0), (sg * 0.2, 0.0), (sg * 1.3, 1.6), (sg * 1.0, 1.75), (sg * 0.2, 0.9)]
    dira = (s.ea[0], s.ea[1])
    s.vertical(f"Aile {sg}", B, (o[0], o[1], Z + 3.3), dira, [[(x, z) for x, z in aile]], 0.12)
s.rect("Bras", B, qa + 0.2, qa + 0.75, qb - 1.95, qb - 1.65, Z + 3.85, Z + 4.05)
s.poly_reg("Hampe", B, qa + 0.7, qb - 1.8, 0.07, 8, Z + 2.0, Z + 5.2)
o = s.xy(qa + 0.7, qb - 1.8)
couronne = [(0.42 * math.cos(2 * math.pi * j / 20), 0.42 * math.sin(2 * math.pi * j / 20)) for j in range(20)]
trou = [(0.28 * math.cos(2 * math.pi * j / 20), 0.28 * math.sin(2 * math.pi * j / 20)) for j in range(20)][::-1]
s.vertical("Couronne de chêne", B, (o[0], o[1], Z + 4.9), dirb, [couronne, trou], 0.1)
s.vertical("Croix de fer", B, (o[0], o[1], Z + 4.9), dirb, [[(-0.06, -0.3), (0.06, -0.3), (0.06, 0.3), (-0.06, 0.3)], [(-0.3, -0.06), (0.3, -0.06), (0.3, 0.06), (-0.3, 0.06)]], 0.12)
s.poly_reg("Aigle", B, qa + 0.7, qb - 1.8, 0.2, 8, Z + 5.3, Z + 5.65)
s.vertical("Ailes de l'aigle", B, (o[0], o[1], Z + 5.35), (s.ea[0], s.ea[1]), [[(-0.55, 0.0), (0.55, 0.0), (0.4, 0.3), (-0.4, 0.3)]], 0.1)
s.couleur([G], "#d6ccb8", "Grès de l'Elbe", rugo=0.85)
s.couleur([B], "#5f8c7a", "Bronze vert-de-gris", metal=0.5, rugo=0.5)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
