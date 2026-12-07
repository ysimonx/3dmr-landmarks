"""Notre-Dame : les parties reconstruites ou au-dessus des bas-côtés, d'après les cotes publiées
depuis la restauration (réouverture le 7 décembre 2024) et le LiDAR là où il est fiable.
- Toits : pente 55° (Wikipédia, notredamedeparis.fr), vaisseau central de 13 m ; gouttières
  mesurées au LiDAR à 33,8 m (la couverture provisoire était posée dessus) ; une charpente
  d'environ 10 m à 55° donne un faîtage à 43,8 m (43 m publiés) et une base de 14 m.
- Flèche de Viollet-le-Duc rebâtie à l'identique : 96 m au coq, croix de 6 m, tabouret vers
  40 m, aiguille d'environ 25 m (sources de presse, 2023-2024).
- Tours : 69 m (LiDAR : 67,3 m au plat, 69,1 au p95), galerie de la façade à 46 m (LiDAR).
- Axes au LiDAR : nef v = 3,0, chœur v = 4,5 (le chœur dévie d'environ 1°), transept u = 1,
  abside centrée (44 ; 4,5).
Repère de la nef (prep_toit nd) ; tout part de Z0. Écrit nd-explicite.json et le volume attendu."""
import json, math, sys
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/notre-dame'
T = sys.argv[1]
Z0 = -1.0
GOUT, FAITE, DEMI = 33.8, 43.8, 7.0
e = json.load(open(f"{K}/emprises-mm.json"))
ext = affinity.rotate(Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0), 26.6, origin=(0, 0))

def mm(x): return round(x * 1000)
def anneau(pts):
    out = []
    for x, y in (pts[:-1] if pts[0] == pts[-1] else pts):
        q = [mm(x), mm(y)]
        if not out or q != out[-1]: out.append(q)
    while len(out) > 1 and out[-1] == out[0]: out.pop()
    return out
cmds, v = [], {}
def prisme(nom, g, z1, corps, z0=Z0):
    ps = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0.5]
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}})
    for p in ps:
        for r in [p.exterior, *p.interiors]:
            cmds.append({"command": "sketch.line", "params": {"points": anneau(list(r.coords)), "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
    op = {"operation": "new", "body_name": corps} if corps not in v else {"operation": "join", "targets": [corps]}
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op}})
    v.setdefault(corps, [])
    v[corps].append(("prisme", g, z0, z1))

# --- Pierre : façade, tours, vaisseaux jusqu'aux gouttières ---
ouest = box(-70, -21.5, -49.5, 26.5).intersection(ext)
tours = shapely.union_all([box(-68, 6.2, -49.5, 25.4), box(-67.5, -20.4, -49, -2.0)]).intersection(ext)
galerie = box(-70, -21.5, -63.5, 26.5).intersection(ext).difference(tours)
entre = box(-63.5, -2.0, -49.5, 6.2).intersection(ext).difference(tours)
reste_ouest = ouest.difference(tours).difference(galerie).difference(entre)
prisme("Tours", tours, 67.4, "Pierre")                       # terrasses (LiDAR, médiane 67,3-67,4 m)
prisme("Balustrades des tours", tours.difference(tours.buffer(-0.6)), 69.0, "Pierre", z0=67.4)   # 69 m publiés
prisme("Galerie de la façade", galerie, 46.0, "Pierre")
prisme("Entre les tours", entre, 35.0, "Pierre")
if reste_ouest.area > 1: prisme("Façade, côtés", reste_ouest, 46.0, "Pierre")
abside = Point(44, 4.5).buffer(9.0, 64).intersection(box(44, -20, 60, 30))
vaisseaux = shapely.union_all([box(-49.5, -7.5, -9, 13.5), box(-9, -21.5, 11, 27.5), box(11, -5.5, 44, 13.5), abside]).intersection(ext).difference(ouest)
prisme("Vaisseaux", vaisseaux, GOUT, "Pierre")
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Pierre"], "color": "#d9cfb8", "name": "Pierre de Paris", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})

# --- Arcs-boutants : lames droites mesurées au LiDAR (pente de la lame, culée), une par travée ---
ab, v_ab = [], 0.0
def lame(nom, poly, p0, p1, p2):
    """poly : emprise de la lame ; p0, p1, p2 : trois points (x, y, z) de son plan de dessus."""
    global v_ab
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": mm(Z0), "name": f"Profil {nom}"}})
    cmds.append({"command": "sketch.line", "params": {"points": anneau(list(poly.exterior.coords)), "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
    cmds.append({"command": "construct.plane.three_points", "params": {"a": {"point": [mm(c) for c in p0]}, "b": {"point": [mm(c) for c in p1]}, "c": {"point": [mm(c) for c in p2]}, "name": f"Plan {nom}"}})
    op = {"operation": "new", "body_name": "ArcsBoutants"} if not ab else {"operation": "join", "targets": ["ArcsBoutants"]}
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "to": {"plane": f"Plan {nom}"}, "name": nom, **op}})
    ab.append(nom); v.setdefault("ArcsBoutants", [])
    # volume : aire × hauteur du plan au centroïde
    import numpy as np
    n = np.cross(np.subtract(p1, p0), np.subtract(p2, p0)); c = poly.centroid
    z = p0[2] - (n[0] * (c.x - p0[0]) + n[1] * (c.y - p0[1])) / n[2]
    v_ab += poly.area * (z - Z0)
def culee(nom, poly, z):
    global v_ab
    prisme(nom, poly, z, "ArcsBoutants"); ab.append(nom)
DEMI_L = 0.7
COTES = {  # (positions u, v au mur, z au mur, v au pied de la lame, z au pied, v extérieur de la culée, z de la culée)
    "Nef nord": ([-46.8, -41.2, -35.8, -29.8, -24.2, -18.2, -11.0], 13.5, 31.0, 23.5, 25.8, 27.0, 31.0),
    "Nef sud": ([-45.8, -39.8, -33.8, -28.2, -22.7, -17.3, -10.8], -7.5, 30.0, -17.5, 24.5, -21.5, 26.3),
    "Chœur nord": ([16.7, 21.8, 27.8, 33.2, 39.2], 13.5, 28.8, 24.0, 21.5, 25.5, 22.5),
    "Chœur sud": ([12.8, 17.2, 23.8, 29.2, 34.2, 41.2], -5.5, 28.9, -17.0, 21.3, -20.5, 23.5),
}
k = 0
for nom, (pos, vm, zm, vp, zp, vc, zc) in COTES.items():
    for u in pos:
        k += 1
        lame(f"Arc-boutant {k}", box(u - DEMI_L, min(vm, vp), u + DEMI_L, max(vm, vp)), (u, vm, zm), (u + 1, vm, zm), (u, vp, zp))
        culee(f"Culée {k}", box(u - 0.9, min(vp, vc), u + 0.9, max(vp, vc)).intersection(ext.buffer(0.5)), zc)
# Chevet : 9 arcs rayonnants (angles relevés au LiDAR, à 22,5° près), de r 9 (28,7 m) à r 21 (20,2 m), culée à r 23
CX_, CY_ = 44.0, 4.5
for t in (-90, -68, -45, -21, 3, 27, 51, 74, 95):
    k += 1
    d = (math.cos(math.radians(t)), math.sin(math.radians(t))); nrm = (-d[1], d[0])
    P = lambda r, s: (CX_ + r * d[0] + s * nrm[0], CY_ + r * d[1] + s * nrm[1])
    lame(f"Arc-boutant {k}", Polygon([P(9, -DEMI_L), P(21, -DEMI_L), P(21, DEMI_L), P(9, DEMI_L)]),
         (*P(9, 0), 28.7), (*P(9, 1), 28.7), (*P(21, 0), 20.2))
    culee(f"Culée {k}", Polygon([P(21, -0.9), P(23.2, -0.9), P(23.2, 0.9), P(21, 0.9)]).intersection(ext.buffer(0.5)), 21.5)
cmds.append({"command": "appearance.assign", "params": {"bodies": ["ArcsBoutants"], "color": "#d9cfb8", "name": "Pierre de Paris", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})

# --- Toits de plomb : deux pans à 55°, abside en cône ---
tri = lambda c: [(c - DEMI, GOUT), (c + DEMI, GOUT), (c, FAITE)]
aire_tri = DEMI * (FAITE - GOUT)
toits = []
def pignon(nom, plan, offset, pts, dist, premier=False):
    cmds.extend([{"command": "sketch.create", "params": {"plane": plan, "offset": mm(offset), "name": f"Coupe {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in pts], "closed": True}},
                 {"command": "sketch.finish", "params": {}}])
    op = {"operation": "new", "body_name": "Toits"} if premier else {"operation": "join", "targets": ["Toits"]}
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Coupe {nom}", "distance": mm(dist), "name": nom, **op}})
# plan YZ : x = v, y = z, normale +u ; plan XZ : x = u, y = −z, normale +v
pignon("Toit de la nef", "YZ", -49.5, tri(3.0), 50.5, premier=True)          # u −49,5 → 1
pignon("Toit du chœur", "YZ", 1.0, tri(4.5), 43.0)                           # u 1 → 44
pignon("Toit du transept", "XZ", -21.5, [(a, -b) for a, b in tri(1.0)], 49.0)  # v −21,5 → 27,5
cmds += [{"command": "sketch.create", "params": {"plane": {"origin": [mm(44), mm(4.5), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": "Profil abside"}},
         {"command": "sketch.line", "params": {"points": [[0, mm(GOUT)], [mm(DEMI), mm(GOUT)], [0, mm(FAITE)]], "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.revolve", "params": {"sketch": "Profil abside", "axis": {"origin": [mm(44), mm(4.5), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "operation": "join", "targets": ["Toits"], "name": "Toit de l'abside"}}]
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Toits"], "color": "#7f8a90", "name": "Plomb", "pbr": {"metallic": 0.3, "roughness": 0.5, "dielectric_ior": 1.5}}})

# --- Flèche : fût octogonal, deux étages, aiguille, croix et coq ---
FX, FY = 1.0, 3.75
def octo(r, rot=22.5):
    return [(FX + r * math.cos(math.radians(rot + 45 * k)), FY + r * math.sin(math.radians(rot + 45 * k))) for k in range(8)]
def esq(nom, z, pts):
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z), "name": nom}},
                 {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in pts], "closed": True}},
                 {"command": "sketch.finish", "params": {}}])
esq("Fût de la flèche", 40.0, octo(4.5))
cmds.append({"command": "solid.extrude", "params": {"sketch": "Fût de la flèche", "distance": mm(12.0), "operation": "new", "body_name": "Fleche", "name": "Fût"}})
esq("Étages de la flèche", 52.0, octo(4.0))
cmds.append({"command": "solid.extrude", "params": {"sketch": "Étages de la flèche", "distance": mm(13.0), "operation": "join", "targets": ["Fleche"], "name": "Étages ajourés"}})
esq("Base de l'aiguille", 65.0, octo(3.5))
cmds += [{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(90.0), "name": "Pointe de l'aiguille"}},
         {"command": "sketch.point", "params": {"point": [mm(FX), mm(FY)]}}, {"command": "sketch.finish", "params": {}},
         {"command": "solid.loft", "params": {"sections": [{"sketch": "Base de l'aiguille"}, {"sketch": "Pointe de l'aiguille", "point": "p1"}], "operation": "join", "targets": ["Fleche"], "name": "Aiguille"}},
         {"command": "solid.box", "params": {"name": "Croix", "length": 400, "width": 400, "height": 6000, "center": [mm(FX), mm(FY), mm(93.0)], "operation": "join", "targets": ["Fleche"]}},
         {"command": "solid.box", "params": {"name": "Bras de la croix", "length": 400, "width": 2400, "height": 400, "center": [mm(FX), mm(FY), mm(94.2)], "operation": "join", "targets": ["Fleche"]}},
         {"command": "appearance.assign", "params": {"bodies": ["Fleche"], "color": "#7f8a90", "name": "Plomb", "pbr": {"metallic": 0.3, "roughness": 0.5, "dielectric_ior": 1.5}}}]
json.dump({"commands": cmds}, open(f"{T}/nd-explicite.json", "w"))

# Volumes attendus par corps
vp = sum(g.area * (z1 - z0) for _, g, z0, z1 in v["Pierre"])
print(k, "arcs-boutants ; volume lames + culées (avec recouvrements) ≈", round(v_ab + sum(g.area * (z1 - z0) for _, g, z0, z1 in v.get("ArcsBoutants", []))))
oct_a = lambda r: 2 * math.sqrt(2) * r * r
vf = oct_a(4.5) * 12 + oct_a(4.0) * 13 + oct_a(3.5) * 25 / 3 + 0.4 * 0.4 * 6 + 0.4 * 2.4 * 0.4 - 0.4 * 0.4 * 0.4
print("pierre", round(vp), "m³ ; flèche", round(vf, 1), "m³ ; toits : nef", round(aire_tri * 50.5), "chœur", round(aire_tri * 43), "transept", round(aire_tri * 49), "cône", round(math.pi * DEMI ** 2 * (FAITE - GOUT) / 3))
json.dump({"pierre": vp, "fleche": vf}, open(f"{S}/nd-volumes-explicites.json", "w"))
print(len(cmds), "commandes")
