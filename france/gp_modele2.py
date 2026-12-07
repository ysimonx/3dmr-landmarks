"""Grand Palais v2 : socle à la corniche, puis chaque zone de toit (gp-toits.json) extrudée
jusqu'à son plan, et les hémicycles en cônes de révolution. Écrit gp2-pierre.json et
gp2-fin.json (quadriges, couleurs du verre, calage), et le volume attendu."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/grand-palais'
T = sys.argv[1]
ANGLE, C = 4.35, (12.95, -1.03)
d = json.load(open(f"{S}/gp-toits.json"))
CORNICHE = d["corniche"]
VERRE = ("verriere", "NO bloc", "Aile", "Salon", "TN ", "TS ", "Abside", "O coin", "Hémicycle")

def vers_local(g):
    return affinity.rotate(affinity.translate(g, -C[0], -C[1]), ANGLE, origin=(0, 0))
e = json.load(open(f"{K}/emprises-mm.json"))
ext = vers_local(Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0))

def mm(x):
    return round(x * 1000)
def anneau(pts):
    out = []
    for x, y in pts[:-1]:
        q = [mm(x), mm(y)]
        if not out or q != out[-1]:
            out.append(q)
    while len(out) > 1 and out[-1] == out[0]:
        out.pop()
    return out
def esquisse_xy(nom, polys, z=0.0):
    cmds = [{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z), "name": nom}}]
    for p in polys:
        for r in [p.exterior, *p.interiors]:
            cmds.append({"command": "sketch.line", "params": {"points": anneau(list(r.coords)), "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
    return cmds

cmds = [{"command": "new_design", "params": {}}]
cmds += esquisse_xy("Profil socle", [ext.simplify(0.05)])
cmds.append({"command": "solid.extrude", "params": {"sketch": "Profil socle", "distance": mm(CORNICHE), "operation": "new", "body_name": "Pierre", "name": "Socle"}})
v_attendu = ext.simplify(0.05).area * CORNICHE
couleurs = []      # points (x, y, z) sur les dessus vitrés, repère local
for k, z in enumerate(d["zones"]):
    if "hemi" in z:
        continue
    polys = [Polygon(p).buffer(0) for p in z["polygones"]]
    polys = [q for p in polys for q in getattr(p, "geoms", [p]) if q.area > 1]
    a, b, c = z["plan"]
    nom = f"Toit {k + 1} {z['nom']}"
    cmds += esquisse_xy(f"Profil {nom}", polys)
    if abs(a) < 1e-9 and abs(b) < 1e-9:
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(c), "operation": "join", "targets": ["Pierre"], "name": nom}})
    else:
        pl = f"Plan {nom}"
        z0 = lambda u, v: a * u + b * v + c
        cx, cy = polys[0].centroid.x, polys[0].centroid.y
        cmds.append({"command": "construct.plane.three_points", "params": {
            "a": {"point": [mm(cx), mm(cy), mm(z0(cx, cy))]}, "b": {"point": [mm(cx + 10), mm(cy), mm(z0(cx + 10, cy))]},
            "c": {"point": [mm(cx), mm(cy + 10), mm(z0(cx, cy + 10))]}, "name": pl}})
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "to": {"plane": pl}, "operation": "join", "targets": ["Pierre"], "name": nom}})
    for p in polys:
        zmin = min(a * x + b * y + c for x, y in p.exterior.coords)
        if zmin < CORNICHE:
            print("plan sous la corniche :", nom, round(zmin, 2))
        q = p.centroid if p.contains(p.centroid) else p.representative_point()
        v_attendu += p.area * (a * q.x + b * q.y + c - CORNICHE) if p.contains(p.centroid) else p.area * (a * p.centroid.x + b * p.centroid.y + c - CORNICHE)
        if any(t in z["nom"] for t in VERRE):
            r = p.representative_point()
            couleurs.append([mm(r.x), mm(r.y), mm(a * r.x + b * r.y + c)])
# Hémicycles : profil (r, z) tourné autour du centre, coupé par la zone.
for z in d["zones"]:
    if "hemi" not in z:
        continue
    n = z["hemi"]; h = d["hemis"][n]
    cu, cv = h["centre"]
    if n == "nord":
        zr = lambda r: h["z_in"] + (h["z_out"] - h["z_in"]) * (r - h["r_in"]) / (h["r_out"] - 0.5 - h["r_in"])
        prof = [(h["r_in"], 0), (h["r_out"], 0), (h["r_out"], zr(h["r_out"])), (h["r_in"], zr(h["r_in"]))]
    else:
        zr = lambda r: (h["z_creux"] + (h["z_in"] - h["z_creux"]) * (r - h["r_in"]) / (h["r_faite"] - h["r_in"])) if r < h["r_faite"] else \
            (h["z_in"] + (h["z_out"] - h["z_in"]) * (r - h["r_faite"]) / (h["r_out"] - 1.7 - h["r_faite"]))
        prof = [(h["r_in"], 0), (h["r_out"], 0), (h["r_out"], zr(h["r_out"])), (h["r_faite"], zr(h["r_faite"])), (h["r_in"], zr(h["r_in"]))]
    corps = f"Hemi {n}"
    cmds += [{"command": "sketch.create", "params": {"plane": {"origin": [mm(cu), mm(cv), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Profil hémicycle {n}"}},
             {"command": "sketch.line", "params": {"points": [[mm(r), mm(zz)] for r, zz in prof], "closed": True}},
             {"command": "sketch.finish", "params": {}},
             {"command": "solid.revolve", "params": {"sketch": f"Profil hémicycle {n}", "axis": {"origin": [mm(cu), mm(cv), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "operation": "new", "body_name": corps, "name": f"Cône hémicycle {n}"}}]
    polys = [Polygon(p).buffer(0) for p in z["polygones"]]
    cmds += esquisse_xy(f"Zone hémicycle {n}", polys)
    cmds += [{"command": "solid.extrude", "params": {"sketch": f"Zone hémicycle {n}", "distance": 40000, "operation": "intersect", "targets": [corps], "name": f"Découpe hémicycle {n}"}},
             {"command": "solid.combine", "params": {"target": "Pierre", "tools": [corps], "operation": "join", "name": f"Hémicycle {n}"}}]
    # volume au-dessus de la corniche, sur une grille de 0,1 m
    g = shapely.union_all(polys); x0, y0, x1, y1 = g.bounds
    xs = np.arange(x0, x1, 0.1) + 0.05; ys = np.arange(y0, y1, 0.1) + 0.05; X, Y = np.meshgrid(xs, ys)
    m = shapely.contains_xy(g, X, Y); rr = np.hypot(X[m] - cu, Y[m] - cv)
    v_attendu += float(np.sum(np.maximum(np.vectorize(zr)(rr), CORNICHE) - CORNICHE) * 0.01)
    r_mid = (h.get("r_faite", h["r_in"]) + h["r_out"]) / 2
    couleurs.append([mm(cu), mm(cv + (r_mid if n == "nord" else -r_mid)), mm(zr(r_mid))])
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Pierre"], "color": "#e2dac6", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
json.dump({"commands": cmds}, open(f"{T}/gp2-pierre.json", "w"))
print("pierre attendue (m³) :", round(v_attendu, 1), ";", len(cmds), "commandes")

# Fin : quadriges et socles (comme la v1), couleur verre des dessus vitrés, puis calage.
fin = json.load(open(f"{T}/gp-bronze.json"))["commands"]
deplacement = fin.pop()            # le solid.move, remis en dernier
fin.append({"command": "appearance.assign", "params": {"faces": couleurs, "body": "Pierre", "color": "#8fa6ae", "name": "Verre et fer",
                                                       "pbr": {"metallic": 0.1, "roughness": 0.35, "dielectric_ior": 1.5}}})
fin.append(deplacement)
json.dump({"commands": fin}, open(f"{T}/gp2-fin.json", "w"))
json.dump({"pierre": v_attendu, "couleurs": couleurs}, open(f"{S}/gp2-volumes.json", "w"))
print(len(couleurs), "faces vitrées")
