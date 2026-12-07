"""Toits de pierre et de verre autour de la verrière du Grand Palais : zones tracées sur
l'orthophoto IGN redressée (gp-ortho-local.png), un plan ajusté au LiDAR par zone, deux
cônes pour les hémicycles. Repère du bâtiment (u est, v nord, croisée à l'origine).
Écrit gp-toits.json (zones, plans, cônes) et gp-toits-ecarts.png."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity
from PIL import Image, ImageDraw, ImageFont

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/grand-palais'
ANGLE, C = 4.35, (12.95, -1.03)
CORNICHE = 18.6     # m : le bord du LiDAR tout autour (p10 des bords, 18,5-18,7)
Z = 1e3             # bord « infini » des rectangles

def vers_local(g):
    return affinity.rotate(affinity.translate(g, -C[0], -C[1]), ANGLE, origin=(0, 0))

e = json.load(open(f"{K}/emprises-mm.json"))
ext = vers_local(Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0))
exec(open(f"{S}/grand_palais_verre_plan.py").read())          # plan_verre
H = np.load(f"{S}/gp-local-H.npy"); R = 0.2
us = np.arange(-95, 85, R); vs = np.arange(125, -125, -R); U, V = np.meshgrid(us, vs)

# Hémicycles : centres et rayons ajustés sur le contour OSM ; profils radiaux du LiDAR.
HEMI = {
    "nord": {"centre": (-0.18, 52.69), "r_in": 48.5, "r_out": 66.8, "z_in": 29.1, "z_out": 25.2, "u": 33.0, "v_min": 92.0},
    "sud": {"centre": (-0.22, -46.06), "r_in": 57.0, "r_out": 73.7, "z_in": 25.1, "z_out": 20.9, "u": 33.0, "v_max": -92.0},
}
def zone_hemi(h, nom):
    cu, cv = h["centre"]
    anneau = Point(cu, cv).buffer(h["r_out"], 256).difference(Point(cu, cv).buffer(h["r_in"], 256))
    lim = box(-h["u"], h["v_min"], h["u"], Z) if nom == "nord" else box(-h["u"], -Z, h["u"], h["v_max"])
    return anneau.intersection(lim)
# Le sud a une petite pente intérieure de r 57 à 60 (23,2 → 25,1), puis le cône 25,1 → 20,9 de r 60 à 72.
HEMI["sud"].update(r_faite=60.0, z_creux=23.2)

# Zones planes : (nom, rectangle u0, v0, u1, v1). Bornes lues sur l'orthophoto redressée et la carte des pans.
RECT = [
    # Est, galeries le long de la nef (nord et sud) : bande de zinc, verrière en appentis, terrasse sur la façade.
    ("E zinc N", 21.5, 39, 29.5, 97), ("E verriere N", 29.5, 39, 40.5, 97), ("E terrasse N", 40.5, 35, Z, 97),
    ("E zinc S", 21.5, -97, 29.5, -35), ("E verriere S", 29.5, -97, 40.5, -35), ("E terrasse S", 40.5, -97, Z, -35),
    # Est, blocs de part et d'autre du transept et pavillons d'entrée.
    ("NE bloc", 21.5, 21.5, 41, 35), ("NE bloc nord", 21.5, 35, 40.5, 39), ("NE pavillon", 41, 17, Z, 35),
    ("SE bloc", 21.5, -35, 41, -21.5), ("SE pavillon", 41, -35, Z, -17), ("E centre", 39, -17, Z, 17),
    # Ouest, galeries le long de la nef.
    ("O zinc N", -29.5, 57, -21.5, 97), ("O verriere N", -40.5, 57, -29.5, 97), ("O terrasse N", -Z, 57, -40.5, 97),
    ("O zinc S", -29.5, -97, -21.5, -27), ("O verriere S", -40.5, -97, -29.5, -52), ("O terrasse S", -Z, -97, -40.5, -52),
    # Ouest, bloc nord-ouest, flancs du transept, aile nord et aile sud de la partie ouest.
    ("NO bloc", -50, 33, -21.5, 57), ("TN est", -57, 21.5, -21.5, 33), ("TN ouest", -75, 21.5, -57, 35),
    ("TS est", -57, -27, -21.5, -21.5), ("TS ouest", -75, -27, -57, -21.5), ("Abside ouest", -75, -21.5, -69, 21.5),
    ("Aile N haut", -Z, 35, -50, 44), ("Aile N bas", -Z, 44, -50, 57), ("Aile N bout", -75, 33, -50, 35),
    ("Aile S", -Z, -52, -36, -27), ("O coin S", -36, -52, -29.5, -27),
    # Salon d'honneur : deux pans et le faîtage plat de la lanterne.
    ("Salon pan O", -Z, -24, -89, 35), ("Salon faite", -89, -24, -83, 35), ("Salon pan E", -83, -24, -75, 35),
    # Pavillons d'angle des hémicycles.
    ("Angle NE", 33, 97, Z, Z), ("Angle NO", -Z, 97, -33, Z), ("Angle SE", 33, -Z, Z, -97), ("Angle SO", -Z, -Z, -33, -97),
]
hemis = {n: zone_hemi(h, n).intersection(ext).difference(plan_verre) for n, h in HEMI.items()}
pris = shapely.union_all([plan_verre] + list(hemis.values()))
zones = []
for nom, u0, v0, u1, v1 in RECT:
    g = box(u0, v0, u1, v1).intersection(ext).difference(pris)
    g = shapely.union_all([p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 4])
    if g.is_empty:
        print("vide :", nom); continue
    pris = pris.union(g)
    zones.append([nom, g])
reste = ext.difference(pris)
print("non couvert :", round(reste.area), "m² →", [(round(p.centroid.x), round(p.centroid.y), round(p.area)) for p in getattr(reste, "geoms", [reste]) if p.area > 20])

def ajuste(g):
    """Plan z = a u + b v + c, moindres carrés coupés (on rejette ce qui s'écarte de plus de 0,6 m), bord de 0,6 m exclu."""
    m = shapely.contains_xy(g.buffer(-0.6), U, V) & ~np.isnan(H)
    if m.sum() < 50:
        m = shapely.contains_xy(g, U, V) & ~np.isnan(H)
    if m.sum() < 30:
        # trop peu de points (verre sans écho) : plat, à la médiane autour
        mm = shapely.contains_xy(g.buffer(2.0), U, V) & ~np.isnan(H)
        return (0.0, 0.0, float(np.median(H[mm])) if mm.any() else CORNICHE), 0.0
    u, v, h = U[m], V[m], H[m]
    garde = np.ones(u.size, bool)
    for _ in range(6):
        a, b, c = np.linalg.lstsq(np.c_[u[garde], v[garde], np.ones(garde.sum())], h[garde], rcond=None)[0]
        r = np.abs(a * u + b * v + c - h)
        garde = r < max(0.6, np.percentile(r, 60))
    return (a, b, c), float(np.median(np.abs(a * u + b * v + c - h)))

sortie = {"zones": [], "hemis": HEMI, "corniche": CORNICHE}
modele = np.full(U.shape, np.nan)
dans_ext = shapely.contains_xy(ext, U, V)
modele[dans_ext] = CORNICHE
def coupe_en_deux(g):
    x0, y0, x1, y1 = g.bounds
    if x1 - x0 >= y1 - y0:
        m = (x0 + x1) / 2; parts = (box(x0 - 1, y0 - 1, m, y1 + 1), box(m, y0 - 1, x1 + 1, y1 + 1))
    else:
        m = (y0 + y1) / 2; parts = (box(x0 - 1, y0 - 1, x1 + 1, m), box(x0 - 1, m, x1 + 1, y1 + 1))
    return [g.intersection(b) for b in parts]
def raffine(nom, g, prof=0):
    """Un plan par zone ; une zone où le plan s'écarte de plus de 0,4 m (médiane) est coupée en deux, jusqu'à 3 fois."""
    (a, b, c), err = ajuste(g)
    pente = math.degrees(math.atan(math.hypot(a, b)))
    if (err > 0.4 or pente > 35) and prof < 3 and g.area > 60:
        out = []
        for k, q in enumerate(coupe_en_deux(g)):
            q = shapely.union_all([p for p in getattr(q, "geoms", [q]) if p.geom_type == "Polygon" and p.area > 4])
            if not q.is_empty:
                out += raffine(f"{nom}.{k + 1}", q, prof + 1)
        return out
    if pente > 35:
        a = b = 0.0; c = float(np.nanmedian(H[shapely.contains_xy(g, U, V)])); err = -1
    return [(nom, g, (a, b, c), err)]
fines = []
for nom, g in zones:
    fines += raffine(nom, g)
# Restes : à la médiane du LiDAR.
for k, p in enumerate(getattr(reste, "geoms", [reste])):
    if p.geom_type == "Polygon" and p.area >= 10:
        mm = shapely.contains_xy(p, U, V) & ~np.isnan(H)
        if mm.sum() > 20:
            fines.append((f"Reste {k + 1}", p, (0.0, 0.0, float(np.median(H[mm]))), -2))
zones = [(n, g) for n, g, _, _ in fines]
for nom, g, (a, b, c), err in fines:
    pente = math.degrees(math.atan(math.hypot(a, b)))
    m = shapely.contains_xy(g, U, V)
    modele[m] = np.maximum(modele[m], a * U[m] + b * V[m] + c)
    zc = a * g.centroid.x + b * g.centroid.y + c
    print(f"{nom:18} {g.area:6.0f} m²  pente {pente:4.1f}°  z centre {zc:5.1f}  écart médian {err:4.2f} m")
    sortie["zones"].append({"nom": nom, "plan": [a, b, c], "polygones": [[list(q) for q in p.exterior.coords] for p in getattr(g, "geoms", [g])]})
for n, h in HEMI.items():
    g = hemis[n]; m = shapely.contains_xy(g, U, V)
    r = np.hypot(U - h["centre"][0], V - h["centre"][1])
    if n == "nord":
        z = h["z_in"] + (h["z_out"] - h["z_in"]) * (r - h["r_in"]) / (h["r_out"] - 0.5 - h["r_in"])
    else:
        z = np.where(r < h["r_faite"], h["z_creux"] + (h["z_in"] - h["z_creux"]) * (r - h["r_in"]) / (h["r_faite"] - h["r_in"]),
                     h["z_in"] + (h["z_out"] - h["z_in"]) * (r - h["r_faite"]) / (h["r_out"] - 1.7 - h["r_faite"]))
    modele[m] = np.maximum(modele[m], z[m])
    sortie["zones"].append({"nom": f"Hémicycle {n}", "hemi": n, "polygones": [[list(q) for q in p.exterior.coords] for p in getattr(g, "geoms", [g])]})
json.dump(sortie, open(f"{S}/gp-toits.json", "w"))

# Écarts au LiDAR hors verrière
hors = dans_ext & ~shapely.contains_xy(plan_verre, U, V) & ~np.isnan(H)
d = (modele - H)[hors]
print(f"écart médian {np.median(d):+.2f} m, p10 {np.percentile(d,10):+.2f}, p90 {np.percentile(d,90):+.2f}, part > 1 m : {np.mean(np.abs(d) > 1):.0%}")
img = np.full(U.shape + (3,), 245, np.uint8)
dd = np.clip((modele - H) / 3, -1, 1)
rouge = np.stack([np.full(U.shape, 255), 255 * (1 - dd), 255 * (1 - dd)], -1)
bleu = np.stack([255 * (1 + dd), 255 * (1 + dd), np.full(U.shape, 255)], -1)
coul = np.where((dd > 0)[..., None], rouge, bleu)
img[hors] = coul[hors].astype(np.uint8)
img[shapely.contains_xy(plan_verre, U, V) & dans_ext] = (200, 215, 220)
im = Image.fromarray(img); dr = ImageDraw.Draw(im); f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
for nom, g in zones:
    for p in getattr(g, "geoms", [g]):
        dr.line([((x + 95) / R, (125 - y) / R) for x, y in p.exterior.coords], fill=(60, 60, 60))
    c = g.representative_point(); dr.text(((c.x + 95) / R - 15, (125 - c.y) / R - 5), nom, fill=(0, 0, 0), font=f)
im.save(f"{S}/gp-toits-ecarts.png")
