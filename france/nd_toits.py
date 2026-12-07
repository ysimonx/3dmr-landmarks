"""Notre-Dame : zones basses (bas-côtés, tribunes, déambulatoire, chapelles, sacristie) ajustées
au LiDAR HD (relevé pendant la restauration : seules les parties que l'incendie n'a pas
touchées sont prises au LiDAR). Les grands vaisseaux, les toits, les tours et la flèche sont
construits à part (nd_modele.py) d'après les cotes publiées. Repère de la nef (prep_toit nd :
angle 26,6°, centre 0, 0). Écrit nd-toits.json (format de pans_auto / gen_modele)."""
import json, math
import numpy as np
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/notre-dame'
e = json.load(open(f"{K}/emprises-mm.json"))
ext = affinity.rotate(Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0), 26.6, origin=(0, 0))
H = np.load(f"{S}/nd-local-H.npy"); R = 0.2; DU, DV = 80, 50
us = np.arange(-DU, DU, R); vs = np.arange(DV, -DV, -R); U, V = np.meshgrid(us, vs)
G = json.load(open(f"{S}/nd-geometrie.json"))
Z = 1e3
# Ce que portent les solides explicites (nd_modele.py)
explicite = shapely.union_all([Polygon(p) for p in G["plans_explicites"]])
RECT = [
    # Nef : tribunes contre le vaisseau, puis bas-côtés et chapelles jusqu'au bord
    ("Nef sud tribune", -49.5, -12, -9, -7.5), ("Nef sud bas-côté", -49.5, -Z, -9, -12),
    ("Nef nord tribune", -49.5, 13.5, -9, 18), ("Nef nord bas-côté", -49.5, 18, -9, Z),
    # Chœur
    ("Chœur sud tribune", 11, -9, 44, -5.5), ("Chœur sud bas-côté", 11, -23, 44, -9),
    ("Chœur nord tribune", 11, 13.5, 44, 17.5), ("Chœur nord bas-côté", 11, 17.5, 44, Z),
    # Angles entre transept et bas-côtés
]
pris = explicite
zones = []
for nom, u0, v0, u1, v1 in RECT:
    g = box(u0, v0, u1, v1).intersection(ext).difference(pris)
    g = shapely.union_all([p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 4])
    if g.is_empty:
        continue
    pris = pris.union(g); zones.append([nom, g])
# Déambulatoire autour de l'abside : anneaux (tribune r 9-12.5, chapelles au-delà), à l'est de u = 44
cx, cy = G["abside"]["centre"]
for nom, r0, r1 in (("Déambulatoire tribune", 9.0, 12.5), ("Déambulatoire chapelles", 12.5, 40)):
    g = Point(cx, cy).buffer(r1, 128).difference(Point(cx, cy).buffer(r0, 128)).intersection(box(44, -Z, Z, Z)).intersection(ext).difference(pris)
    g = shapely.union_all([p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 4])
    if not g.is_empty:
        pris = pris.union(g); zones.append([nom, g])
reste = ext.difference(pris)
for k, p in enumerate(getattr(reste, "geoms", [reste])):
    if p.geom_type == "Polygon" and p.area > 4:
        zones.append([f"Reste {k + 1}", p])

def ajuste(g):
    m = shapely.contains_xy(g.buffer(-0.5), U, V) & ~np.isnan(H)
    if m.sum() < 40:
        mm = shapely.contains_xy(g.buffer(1.5), U, V) & ~np.isnan(H)
        return (0.0, 0.0, float(np.median(H[mm])) if mm.any() else 12.0), 0.0
    u, v, h = U[m], V[m], H[m]; garde = np.ones(u.size, bool)
    for _ in range(8):
        a, b, c = np.linalg.lstsq(np.c_[u[garde], v[garde], np.ones(garde.sum())], h[garde], rcond=None)[0]
        r = a * u + b * v + c - h
        # les arcs-boutants et les pinacles dépassent le toit : on garde le bas de la distribution
        garde = (r > -0.5) & (np.abs(r) < max(0.5, np.percentile(np.abs(r), 50)))
    return (float(a), float(b), float(c)), float(np.median(np.abs(a * u + b * v + c - h)))

def coupe(g):
    x0, y0, x1, y1 = g.bounds
    if x1 - x0 >= y1 - y0:
        m = (x0 + x1) / 2; parts = (box(x0 - 1, y0 - 1, m, y1 + 1), box(m, y0 - 1, x1 + 1, y1 + 1))
    else:
        m = (y0 + y1) / 2; parts = (box(x0 - 1, y0 - 1, x1 + 1, m), box(x0 - 1, m, x1 + 1, y1 + 1))
    return [g.intersection(b) for b in parts]
def raffine(nom, g, prof=0):
    (a, b, c), err = ajuste(g); pente = math.degrees(math.atan(math.hypot(a, b)))
    if (err > 1.0 or pente > 35) and prof < 2 and g.area > 80:
        out = []
        for k, q in enumerate(coupe(g)):
            q = shapely.union_all([p for p in getattr(q, "geoms", [q]) if p.geom_type == "Polygon" and p.area > 4])
            if not q.is_empty:
                out += raffine(f"{nom}.{k + 1}", q, prof + 1)
        return out
    if pente > 35:
        a = b = 0.0; c = float(np.nanmedian(H[shapely.contains_xy(g, U, V)]))
    return [(nom, g, (a, b, c), err)]
def plat_bas(g, q=30):
    m = shapely.contains_xy(g, U, V) & ~np.isnan(H)
    return (0.0, 0.0, float(np.percentile(H[m], q)) if m.sum() > 20 else 21.8), 0.0
fines = []
for nom, g in zones:
    if "tribune" in nom:
        fines.append((nom, g) + plat_bas(g))          # les arcs-boutants partent de là : plan au niveau bas
    else:
        fines += raffine(nom, g)
# Arcs-boutants et pinacles : ce qui dépasse de plus de 2,5 m le toit de sa zone, en lames d'un seul
# tenant, chacune extrudée jusqu'à son plan ajusté (sa pente monte vers le vaisseau).
modele = np.full(U.shape, np.nan)
for nom, g, (a, b, c), err in fines:
    m = shapely.contains_xy(g, U, V); modele[m] = a * U[m] + b * V[m] + c
dessus = (H - modele > 2.5) & ~np.isnan(H) & ~np.isnan(modele)
def voisins(m, op):
    P_ = np.pad(m, 1, constant_values=False)
    st = [P_[1 + a:P_.shape[0] - 1 + a, 1 + b:P_.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]
    return np.logical_and.reduce(st) if op == "et" else np.logical_or.reduce(st)
dessus = voisins(voisins(dessus, "et"), "ou")          # ouverture d'une maille : le bruit
lab = np.zeros(U.shape, int); n = 0
for i, j in zip(*np.nonzero(dessus)):
    if lab[i, j]: continue
    n += 1; lab[i, j] = n; pile = [(i, j)]
    while pile:
        a_, b_ = pile.pop()
        for c_, d_ in ((a_ + 1, b_), (a_ - 1, b_), (a_, b_ + 1), (a_, b_ - 1)):
            if 0 <= c_ < U.shape[0] and 0 <= d_ < U.shape[1] and dessus[c_, d_] and not lab[c_, d_]:
                lab[c_, d_] = n; pile.append((c_, d_))
nb = 0
for k in range(1, n + 1):
    m = lab == k
    if m.sum() * R * R < 1.5:
        continue
    ii, jj = np.nonzero(m)
    g = shapely.union_all([box(us[j], vs[i] - R, us[j] + R, vs[i]) for i, j in zip(ii, jj)]).simplify(0.25)
    if g.minimum_rotated_rectangle.length < 3:
        continue
    a, b, c = np.linalg.lstsq(np.c_[U[m], V[m], np.ones(m.sum())], H[m], rcond=None)[0]
    if math.degrees(math.atan(math.hypot(a, b))) > 60:
        a = b = 0.0; c = float(np.percentile(H[m], 75))
    nb += 1; fines.append((f"Arc-boutant {nb}", g, (float(a), float(b), float(c)), 0.0))
print(nb, "arcs-boutants et pinacles")
sortie = []
for n, q, (a, b, c), err in fines:
    z = a * q.centroid.x + b * q.centroid.y + c
    if not n.startswith("Arc"):
        print(f"{n:28} {q.area:6.0f} m²  pente {math.degrees(math.atan(math.hypot(a, b))):4.1f}°  z {z:5.1f}  écart {err:4.2f}")
    ps = [p for p in getattr(q, "geoms", [q]) if p.geom_type == "Polygon"]
    sortie.append({"nom": n, "plan": [a, b, c], "polygones": [[list(t) for t in p.exterior.coords] for p in ps],
                   "trous": [[[list(t) for t in r.coords] for r in p.interiors] for p in ps]})
json.dump({"zones": sortie}, open(f"{S}/nd-toits.json", "w"))
print(len(sortie), "zones")
