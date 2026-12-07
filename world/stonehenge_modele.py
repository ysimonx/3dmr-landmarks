"""Stonehenge dans son état présent, d'après les cotes publiées et les pierres tracées dans OSM (pas de LiDAR :
le WCS anglais répond 429).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise de way/37118074
(historic=archaeological_site), -1.8261473 / 51.1788474, au sol. Chaque pierre est un corps à part ; une pierre
et le linteau qu'elle porte forment un seul corps.

- Cercle de sarsen : centre ajusté sur les pierres OSM du cercle (-4,04 ; 1,42), rayon 15,35 m à l'axe des
  montants (diamètre extérieur publié 33 m), axe du solstice au cap 50,94° (centre → Heel Stone OSM). Les trente
  montants à 12° d'écart, 1 et 30 de part et d'autre de l'axe ; 2,1 × 1,06 m, 4,1 m hors sol (cotes publiées),
  le 11 moitié moins large et de 3 m. Debout aujourd'hui : 1 à 7, 10, 11, 16, 21 à 23, 27 à 30 (pierres OSM
  du cercle rapprochées de leur numéro par l'angle depuis l'axe). Linteaux en place : 129-130-101 (une suite
  sur 29, 30, 1, 2), 104, 106, 121 ; arcs de 1 × 0,8 m de 4,1 à 4,9 m.
- Fer à cheval des trilithes, aux taches OSM : 51-52 (6 m), 53-54 (6,5 m), 57-58 (6,5 m) avec leur linteau ;
  56 debout seul (6,7 m hors sol), 55 couché en deux morceaux et son linteau 156 tombé ; 59 couché, 60 debout.
- Pierres couchées et souches : rectangle minimal de chaque tache OSM, 0,9 m d'épaisseur (souches 0,8 m de haut).
- Pierres bleues : taches OSM de 0,3 à 2 m² ; debout à 1,8 m, couchées (0,5 m) quand la tache est allongée.
- Altar Stone (couchée, 0,5 m), Slaughter Stone (couchée, 0,6 m), Station Stones 91 (couchée) et 93 (2,2 m),
  Heel Stone (4,7 m hors sol, dans l'emprise).
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script
from shapely.geometry import Polygon

D = __import__('os').environ.get('WORK', 'work') + '/stone/'
P = {str(p['id']): p for p in json.load(open(D + 'pierres.json'))['pierres']}
s = Script(0.0)
CX, CY, R, AXE = -4.04, 1.42, 15.35, 50.94
Z0 = -0.2                                   # pierres enfoncées de 20 cm : pas de jour sous elles sur un sol en pente
SARSEN, BLEUES = [], []

def pt(az, r):
    t = math.radians(AXE + az)
    return (CX + r * math.sin(t), CY + r * math.cos(t))

def bloc(cx, cy, cap, long_, larg):
    """Rectangle centré, `long_` le long du cap (degrés depuis le nord), `larg` en travers."""
    t = math.radians(cap); ea = (math.sin(t), math.cos(t)); eb = (math.cos(t), -math.sin(t))
    return [(cx + sa * long_ / 2 * ea[0] + sb * larg / 2 * eb[0], cy + sa * long_ / 2 * ea[1] + sb * larg / 2 * eb[1])
            for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

def secteur(az0, az1, r0, r1, pas=2.0):
    n = max(2, int(abs(az1 - az0) / pas) + 1)
    a = [az0 + (az1 - az0) * i / (n - 1) for i in range(n)]
    return [pt(x, r1) for x in a] + [pt(x, r0) for x in reversed(a)]

def rect_osm(k):
    q = Polygon(P[k]['poly']).buffer(0).minimum_rotated_rectangle
    return [(float(x), float(y)) for x, y in list(q.exterior.coords)[:-1]]

# --- cercle de sarsen : montants debout, groupés avec les linteaux qu'ils portent
DEBOUT = [1, 2, 3, 4, 5, 6, 7, 10, 11, 16, 21, 22, 23, 27, 28, 29, 30]
LINTEAUX = [(29, 2), (4, 5), (6, 7), (21, 22)]        # suites de montants couvertes
def az_m(k): return 6.0 + 12.0 * (k - 1)
groupe = {}
for a, b in LINTEAUX:
    ks = [a] + [((a - 1 + i) % 30) + 1 for i in range(1, (b - a) % 30 + 1)]
    for k in ks: groupe[k] = f"Sarsen {a}-{b}"
for k in DEBOUT:
    corps = groupe.get(k, f"Sarsen {k}")
    cap = AXE + az_m(k) + 90.0                          # face large tangente au cercle
    c = pt(az_m(k), R)
    larg, haut = (1.2, 3.0) if k == 11 else (2.1, 4.1)
    s.prisme(f"Montant {k}", corps, [bloc(c[0], c[1], cap, larg, 1.06)], Z0, haut, taper=-1.5, monde=True)
    if corps not in SARSEN: SARSEN.append(corps)
for a, b in LINTEAUX:
    d = 1.05 / R * 180 / math.pi
    a0 = az_m(a) - d; a1 = az_m(b) + d
    if a1 < a0: a1 += 360.0
    s.prisme(f"Linteau {a}-{b}", f"Sarsen {a}-{b}", [secteur(a0, a1, R - 0.5, R + 0.5)], 4.0, 4.9, monde=True)

# --- trilithes, centrés sur leur tache OSM, faces vers le centre du cercle
def trilithe(nom, k, haut, avec_linteau=True, seul=None):
    c = P[k]; cx, cy = c['cx'], c['cy']
    cap = math.degrees(math.atan2(cx - CX, cy - CY)) + 90.0
    t = math.radians(cap); e = (math.sin(t), math.cos(t))
    if seul:                                     # un montant seul (56, 60)
        larg, ep = seul
        s.prisme(nom, nom, [bloc(cx, cy, cap, larg, ep)], Z0, haut, taper=-1.5, monde=True)
        SARSEN.append(nom); return
    for i, sg in enumerate((-1, 1)):
        x, y = cx + sg * 1.3 * e[0], cy + sg * 1.3 * e[1]
        s.prisme(f"{nom} montant {i + 1}", nom, [bloc(x, y, cap, 2.3, 1.2)], Z0, haut, taper=-1.5, monde=True)
    if avec_linteau:
        s.prisme(f"{nom} linteau", nom, [bloc(cx, cy, cap, 4.5, 1.1)], haut - 0.1, haut + 1.0, monde=True)
    SARSEN.append(nom)
trilithe("Trilithe 51-52", '99207728', 6.0)
trilithe("Trilithe 53-54", '99207713', 6.5)
trilithe("Trilithe 57-58", '99207723', 6.5)
trilithe("Pierre 56", '99207718', 6.7, seul=(2.4, 1.3))
trilithe("Pierre 60", '99207745', 5.2, seul=(2.3, 1.3))

# --- pierres couchées, souches
def couchee(nom, k, ep, couleur=SARSEN, taper=-10.0):
    s.prisme(nom, nom, [rect_osm(k)], Z0, ep, taper=taper, monde=True)
    couleur.append(nom)
for nom, k in (("Pierre 55 (morceau ouest)", '99207735'), ("Pierre 55 (morceau est)", '99207722'),
               ("Linteau 156 tombé", '99207761'), ("Pierre 59 couchée", '99207741'),
               ("Sarsen tombé 99207747", '99207747'), ("Sarsen tombé 99207731", '99207731'),
               ("Sarsen tombé 99207759", '99207759'), ("Sarsen tombé 99207726", '99207726'),
               ("Sarsen tombé 99207736", '99207736')):
    couchee(nom, k, 0.9)
for k in ('99207756', '99207738', '99207733'):
    couchee(f"Souche {k}", k, 0.8, taper=-6.0)
couchee("Altar Stone", '227236258', 0.5, BLEUES)
couchee("Slaughter Stone", '133262443', 0.6)
couchee("Station Stone 91", '377365047', 0.8)
s.prisme("Station Stone 93", "Station Stone 93", [rect_osm('377367000')], Z0, 2.2, taper=-3.0, monde=True); SARSEN.append("Station Stone 93")
s.prisme("Heel Stone", "Heel Stone", [rect_osm('133262440')], Z0, 4.7, taper=-8.0, monde=True); SARSEN.append("Heel Stone")

# --- pierres bleues : toutes les petites taches restantes
for k, p in P.items():
    if not (k.startswith('4227214') or k.startswith('2276057') or k == '99207754'): continue
    nom = f"Pierre bleue {p['tags'].get('ref', k)}"
    if p['L'] / p['l'] > 2.3:
        couchee(nom, k, 0.5, BLEUES)
    else:
        s.prisme(nom, nom, [rect_osm(k)], Z0, 1.8, taper=-3.0, monde=True); BLEUES.append(nom)

s.couleur(SARSEN, "#9d9a8f", "Sarsen (grès)", rugo=0.95)
s.couleur(BLEUES, "#6f7478", "Pierres bleues (dolérite, grès d'Altar)", rugo=0.9)
print(s.ecrire(sys.argv[1]), "commandes", len(SARSEN) + len(BLEUES), "corps", file=sys.stderr)
