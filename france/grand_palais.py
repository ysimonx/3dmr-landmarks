"""Grand Palais : masses calées sur le LiDAR HD (kit grand-palais), dans le repère du
bâtiment (u le long du transept vers l'est, v le long de la nef vers le nord, origine
à la croisée), puis tournées de −4,35° et posées sur la croisée (12,95 ; −1,03) m.

Mesures (grille LiDAR à 0,5 m, classes bâti) :
- nef et transept : même coupe, symétrique, naissance à 21,5 m de l'axe vers 26 m,
  faîte 41,5 m, lanterneau de 12 m de large (marche de 1,2 m à 6 m de l'axe) ;
- nef de v = −80 à +78 m, puis bouts arrondis sur 17 m ; transept de u = −52 à +39,
  bout ouest arrondi, pignon est droit ;
- dôme : de 44,2 m à 18,5 m de la croisée à 50,7 m à 4 m, lanterne jusqu'à 61 m,
  hampe jusqu'à 70,6 m ;
- quadriges à u = 52, v = ±25 : bronze de 31 à 41 m ;
- le reste : gradins de 2 m sur la médiane du LiDAR par maille de 2 m.
"""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity
sys.path.insert(0, sys.path[0])
from masses import lot, volume, polygones

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/grand-palais'
T = sys.argv[1]
ANGLE = 4.35
C = (12.95, -1.03)

def vers_local(g):
    return affinity.rotate(affinity.translate(g, -C[0], -C[1]), ANGLE, origin=(0, 0))

# --- Emprise et LiDAR, dans le repère du bâtiment ---
e = json.load(open(f"{K}/emprises-mm.json"))
ext = vers_local(Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0))
L = np.load(f"{S}/gp-L.npy"); x0, y0 = -102.61236643089644, -135.54764684872117
# Médiane par maille de 2 m (4 × 4 cases de 0,5 m).
H, W = (L.shape[0] // 4) * 4, (L.shape[1] // 4) * 4
B = L[:H, :W].reshape(H // 4, 4, W // 4, 4).transpose(0, 2, 1, 3).reshape(H // 4, W // 4, 16)
with np.errstate(all="ignore"):
    G = np.nanmedian(B, axis=2)
# Médiane glissante 3 × 3 de ces mailles : une fenêtre de 6 m, pour des marches qui suivent la pente sans bruit.
P = np.pad(G, 1, constant_values=np.nan)
with np.errstate(all="ignore"):
    G = np.nanmedian(np.stack([P[1 + di:P.shape[0] - 1 + di, 1 + dj:P.shape[1] - 1 + dj] for di in (-1, 0, 1) for dj in (-1, 0, 1)]), axis=0)
cx = x0 + 1.0 + 2.0 * np.arange(W // 4); cy = y0 + 1.0 + 2.0 * np.arange(H // 4)

# --- Verrière : coupe mesurée ---
DEMI = [(21.5, 26.5), (20, 29.2), (18, 31.6), (16, 33.6), (14, 35.4), (12, 36.8), (10, 37.8), (8, 38.7),
        (6.2, 39.3), (6.0, 40.5), (4, 40.9), (2, 41.3)]
SOMMET = 41.5
NAISSANCE = 26.0
def coupe(kw=1.0, kz=1.0):
    """Coupe fermée (d, z) : base au sol, arc mesuré ; kw rétrécit, kz abaisse l'arc vers la naissance."""
    z = lambda h: NAISSANCE + (h - NAISSANCE) * kz
    droite = [(d * kw, z(h)) for d, h in DEMI]
    gauche = [(-d, h) for d, h in reversed(droite)]
    return [(-21.5 * kw, 0.0), (21.5 * kw, 0.0)] + droite + [(0.0, z(SOMMET))] + gauche
# Bouts arrondis : (distance au début du bout, kw, kz), du faîte mesuré 41,2 → 39,5 → 37,6 → 33,6 → 26,8.
BOUT = [(0, 1.0, 1.0), (6, 0.97, 0.75), (12, 0.85, 0.49), (17, 0.5, 0.05)]
NEF = (-80.0, 78.0)
TRANSEPT = (-52.0, 39.0)
aire = lambda pts: Polygon(pts).area

def esquisse(nom, plan, offset, pts):
    return [{"command": "sketch.create", "params": {"plane": plan, "offset": round(offset * 1000), "name": nom}},
            {"command": "sketch.line", "params": {"points": [[round(a * 1000), round(b * 1000)] for a, b in pts], "closed": True}},
            {"command": "sketch.finish", "params": {}}]

verre = []
v_verre = 0.0
# Nef : plan XZ (x = u, y = −z, normale +v).
xz = lambda pts: [(a, -b) for a, b in pts]
verre += esquisse("Coupe nef", "XZ", NEF[0], xz(coupe()))
verre.append({"command": "solid.extrude", "params": {"sketch": "Coupe nef", "distance": round((NEF[1] - NEF[0]) * 1000), "operation": "new", "body_name": "Verriere", "name": "Nef"}})
v_nef = aire(coupe()) * (NEF[1] - NEF[0])
# Transept : plan YZ (x = v, y = z, normale +u).
verre += esquisse("Coupe transept", "YZ", TRANSEPT[0], coupe())
verre.append({"command": "solid.extrude", "params": {"sketch": "Coupe transept", "distance": round((TRANSEPT[1] - TRANSEPT[0]) * 1000), "operation": "join", "targets": ["Verriere"], "name": "Transept"}})
v_tr = aire(coupe()) * (TRANSEPT[1] - TRANSEPT[0])
# Intersection nef × transept, comptée deux fois : le volume commun des deux berceaux (Steinmetz à section quelconque) ≈ mesuré ensuite.
# Bouts : lofts de quatre coupes.
def loft_bout(nom, plan, depart, sens, conv):
    cmds, secs = [], []
    for i, (s, kw, kz) in enumerate(BOUT):
        n = f"{nom} {i}"
        cmds += esquisse(n, plan, depart + sens * s, conv(coupe(kw, kz)))
        secs.append({"sketch": n})
    cmds.append({"command": "solid.loft", "params": {"sections": secs, "operation": "join", "targets": ["Verriere"], "name": nom}})
    # Volume : Simpson par morceaux, aires linéaires entre coupes (estimation).
    v = 0.0
    for (s0, a0, b0), (s1, a1, b1) in zip(BOUT, BOUT[1:]):
        am = aire(coupe((a0 + a1) / 2, (b0 + b1) / 2))
        v += (s1 - s0) / 6 * (aire(coupe(a0, b0)) + 4 * am + aire(coupe(a1, b1)))
    return cmds, v
c, v_bs = loft_bout("Bout sud", "XZ", NEF[0], -1, xz); verre += c
c, v_bn = loft_bout("Bout nord", "XZ", NEF[1], +1, xz); verre += c
c, v_bo = loft_bout("Bout ouest", "YZ", TRANSEPT[0], -1, lambda p: p); verre += c
# Dôme et lanterne : profil tourné autour de Z (plan XZ, x = r, y = −z).
DOME = [(0, 0), (18.5, 0), (18.5, 44.2), (16, 44.9), (12, 46.6), (8, 47.8), (6, 49.0), (4, 50.4), (1.8, 50.7), (1.8, 61.0), (0, 61.0)]
verre += esquisse("Profil dôme", "XZ", 0, xz(DOME))
verre.append({"command": "solid.revolve", "params": {"sketch": "Profil dôme", "axis": "Z", "angle": "360 deg", "operation": "join", "targets": ["Verriere"], "name": "Dôme"}})
pd = Polygon(DOME); v_dome_seul = 2 * math.pi * pd.area * pd.centroid.x
verre.append({"command": "solid.cylinder", "params": {"name": "Hampe", "radius": 150, "height": 9600, "base": [0, 0, 61000], "operation": "join", "targets": ["Verriere"]}})
v_hampe = math.pi * 0.15 ** 2 * 9.6
# Jupe de la croisée : autour du dôme, la verrière descend de 42,3 m à 18,5 m de la croisée jusqu'aux berceaux
# vers 28-31 m (LiDAR sur les diagonales et le long de u = 14) ; limitée au carré de la croisée.
JUPE = [(0, 0), (31, 0), (31, 31.1), (28, 34.6), (24, 38.0), (21, 40.4), (18.5, 42.3), (0, 42.3)]
verre += esquisse("Profil jupe", "XZ", 0, xz(JUPE))
verre += [{"command": "solid.revolve", "params": {"sketch": "Profil jupe", "axis": "Z", "angle": "360 deg", "operation": "new", "body_name": "Jupe", "name": "Jupe de la croisée"}},
          {"command": "solid.box", "params": {"name": "Carré de la croisée", "length": 45000, "width": 45000, "height": 50000, "center": [0, 0, 25000], "operation": "intersect", "targets": ["Jupe"]}},
          {"command": "solid.combine", "params": {"target": "Verriere", "tools": ["Jupe"], "operation": "join", "name": "Jupe dans la verrière"}}]
verre.append({"command": "appearance.assign", "params": {"bodies": ["Verriere"], "color": "#8fa6ae", "name": "Verre et fer", "pbr": {"metallic": 0.1, "roughness": 0.35, "dielectric_ior": 1.5}}})

# --- Pierre : socle à la corniche, puis gradins de 2 m hors de la verrière ---
plan_verre = shapely.union_all([
    box(-21.5, NEF[0], 21.5, NEF[1]), box(TRANSEPT[0], -21.5, TRANSEPT[1], 21.5), Point(0, 0).buffer(18.5, 64),
    Polygon([(-21.5 * kw, NEF[0] - s) for s, kw, _ in BOUT] + [(21.5 * kw, NEF[0] - s) for s, kw, _ in reversed(BOUT)]),
    Polygon([(-21.5 * kw, NEF[1] + s) for s, kw, _ in BOUT] + [(21.5 * kw, NEF[1] + s) for s, kw, _ in reversed(BOUT)]),
    Polygon([(TRANSEPT[0] - s, -21.5 * kw) for s, kw, _ in BOUT] + [(TRANSEPT[0] - s, 21.5 * kw) for s, kw, _ in reversed(BOUT)]),
])
CORNICHE = 18.5
PAS = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
def nettoyer(g):
    g = g.buffer(1.0, join_style="mitre").buffer(-2.0, join_style="mitre").buffer(1.0, join_style="mitre")
    g = g.intersection(ext).simplify(0.5)
    return shapely.union_all([p for p in polygones(g) if p.area >= 20])
cellules = [(i, j) for i in range(G.shape[0]) for j in range(G.shape[1]) if not np.isnan(G[i, j])]
masses = [(ext, 0, CORNICHE)]
prec = ext
seuil = CORNICHE + PAS
while True:
    boites = [box(cx[j] - 1, cy[i] - 1, cx[j] + 1, cy[i] + 1) for i, j in cellules if G[i, j] >= seuil - PAS / 2]
    if not boites:
        break
    g = vers_local(shapely.union_all(boites)).difference(plan_verre.buffer(-0.5))
    g = nettoyer(g).intersection(prec)
    if seuil > 27:
        # Le pignon est du transept : les mailles de 2 m à cheval sur lui y montaient une tour.
        g = g.difference(box(TRANSEPT[1] - 1, -21.5, TRANSEPT[1] + 3, 21.5))
    if seuil > 31:
        g = g.difference(shapely.union_all([box(47, sv - 5, 57, sv + 5) for sv in (25.0, -25.0)]))
    # Une ouverture de 0,4 m : l'intersection avec la marche du dessous laisse des éclats de quelques
    # centimètres qui ne touchent le reste que par une arête (deux corps à part, 1,5 m³, au premier essai).
    g = g.buffer(-0.4, join_style="mitre").buffer(0.4, join_style="mitre").intersection(prec)
    g = shapely.union_all([p for p in polygones(g) if p.area >= 20]) if not g.is_empty else g
    if g.is_empty:
        break
    masses.append((g, seuil - PAS, seuil))
    prec = g
    seuil += PAS
for g, a, b in masses:
    ps = polygones(g)
    print(f"gradin {a:4.1f}-{b:4.1f} : {len(ps)} polygones, {sum(len(p.exterior.coords) + sum(len(i.coords) for i in p.interiors) for p in ps)} sommets, {g.area:7.0f} m²")
pierre = lot(masses, "Pierre", nom="Gradin")
v_pierre = volume(masses)
# Quadriges : socle jusqu'à 31 m, groupe de bronze jusqu'à 37 m, figure jusqu'à 41 m.
bronze = []
v_q = 0.0
for k, sv in enumerate((25.0, -25.0)):
    bronze += [{"command": "solid.box", "params": {"name": f"Socle quadrige {k + 1}", "length": 8000, "width": 8000, "height": 31000, "center": [52000, round(sv * 1000), 15500], "operation": "join", "targets": ["Pierre"]}}]
    op = {"operation": "new", "body_name": "Quadriges"} if k == 0 else {"operation": "join", "targets": ["Quadriges"]}
    bronze += [{"command": "solid.box", "params": {"name": f"Quadrige {k + 1}", "length": 5000, "width": 4500, "height": 6000, "center": [52000, round(sv * 1000), 34000], **op}},
               {"command": "solid.box", "params": {"name": f"Figure {k + 1}", "length": 1600, "width": 1600, "height": 4000, "center": [52000, round(sv * 1000), 39000], "operation": "join", "targets": ["Quadriges"]}}]
    v_q += 5 * 4.5 * 6 + 1.6 * 1.6 * 4
bronze.append({"command": "appearance.assign", "params": {"bodies": ["Quadriges"], "color": "#4f5f4c", "name": "Bronze", "pbr": {"metallic": 0.3, "roughness": 0.5, "dielectric_ior": 1.5}}})
pierre.append({"command": "appearance.assign", "params": {"bodies": ["Pierre"], "color": "#e2dac6", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
socles = Polygon()
for sv in (25.0, -25.0):
    socles = socles.union(box(48, sv - 4, 56, sv + 4))
# Volume ajouté par les socles : ce qui dépasse des gradins jusqu'à 31 m.
v_socles = volume(masses + [(socles, 0, 31)]) - v_pierre

print("nef", round(v_nef), "transept", round(v_tr), "bouts", round(v_bs), round(v_bn), round(v_bo), "dôme seul", round(v_dome_seul))
print("pierre (gradins)", round(v_pierre, 1), "+ socles", round(v_socles, 1), "; quadriges", round(v_q, 2))
json.dump({"commands": [{"command": "new_design", "params": {}}] + pierre}, open(f"{T}/gp-pierre.json", "w"))
json.dump({"commands": verre}, open(f"{T}/gp-verre.json", "w"))
bronze.append({"command": "solid.move", "params": {"bodies": ["Pierre", "Verriere", "Quadriges"], "axis": [0, 0, 1], "angle": f"-{ANGLE} deg", "origin": [0, 0, 0], "translate": [round(C[0] * 1000), round(C[1] * 1000), 0], "name": "Orientation et calage LiDAR"}})
json.dump({"commands": bronze}, open(f"{T}/gp-bronze.json", "w"))
json.dump({"pierre": v_pierre, "socles": v_socles, "nef": v_nef, "transept": v_tr, "bouts": [v_bs, v_bn, v_bo], "dome": v_dome_seul, "hampe": v_hampe, "quadriges": v_q},
          open(f"{S}/gp-volumes.json", "w"))
print(len(pierre), len(verre), len(bronze), "commandes")
