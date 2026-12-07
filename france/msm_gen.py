"""Mont-Saint-Michel, tout sauf l'église : chaque zone de msm-toits.json (pans_mns.py) extrudée depuis
le rocher sous elle (le plus bas du RGE ALTI dans la zone, moins 1 m : la vue pose le modèle sur ce
relief, un pied plus haut flotterait) jusqu'à son pan. Dessus en pente : ardoise ; plats : pierre.
Repère du kit, sans rotation. Écrit <T>/msm-abbaye-<g>.json, msm-abbaye-couleurs.json et le volume."""
import json, sys
import numpy as np
import shapely
from shapely.geometry import Polygon

S = __import__('os').environ.get('WORK', 'work')
T = sys.argv[1]
d = json.load(open(f"{S}/msm-toits.json")); loc = json.load(open(f"{S}/msm-local.json"))
SOL = np.load(f"{S}/msm-sol.npy"); D, P = loc["du"], loc["pas"]
us = -D + P / 2 + P * np.arange(SOL.shape[1]); vs = D - P / 2 - P * np.arange(SOL.shape[0])
U, V = np.meshgrid(us, vs)
MURS, ARDOISE, DALLES = "#9a948a", "#4b525a", "#b8b0a2"
def mm(x): return round(x * 1000)
def anneau(pts):
    out = []
    for x, y in (pts[:-1] if pts[0] == pts[-1] else pts):
        q = [mm(x), mm(y)]
        if not out or q != out[-1]:
            out.append(q)
    while len(out) > 1 and out[-1] == out[0]:
        out.pop()
    return out
GROUPE = 20
lots, cmds, couleurs, pieces = [], [{"command": "new_design", "params": {}}], [], []
k_ok = 0
for k, z in enumerate(d["zones"]):
    polys = [Polygon(p, t).buffer(0) for p, t in zip(z["polygones"], z["trous"])]
    polys = [q for p in polys for q in getattr(p, "geoms", [p]) if q.area >= 1.0]
    if not polys:
        continue
    a, b, c = z["plan"]; nom = f"Zone {k + 1}"
    g = k_ok // GROUPE; corps = f"Abbaye {g + 1}"
    if k_ok and k_ok % GROUPE == 0:
        lots.append(cmds); cmds = []
    u = shapely.union_all(polys)
    dedans = shapely.contains_xy(u.buffer(0.5), U, V)
    sol = float(SOL[dedans].min()) if dedans.any() else float(np.interp(0, [0], [0]))
    xs = np.array([x for p in polys for x, _ in p.exterior.coords]); ys = np.array([y for p in polys for _, y in p.exterior.coords])
    toit_min = float(np.min(a * xs + b * ys + c))
    z0 = min(sol - 1.0, toit_min - 1.0)
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}})
    for p in polys:
        for r in [p.exterior, *p.interiors]:
            pts = anneau(list(r.coords))
            if len(pts) >= 3:
                cmds.append({"command": "sketch.line", "params": {"points": pts, "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
    op = {"operation": "new", "body_name": corps} if k_ok % GROUPE == 0 else {"operation": "join", "targets": [corps]}
    if abs(a) < 1e-9 and abs(b) < 1e-9:
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(c - z0), "name": nom, **op}})
    else:
        q = u.representative_point(); zf = lambda x, y: a * x + b * y + c
        cmds.append({"command": "construct.plane.three_points", "params": {
            "a": {"point": [mm(q.x), mm(q.y), mm(zf(q.x, q.y))]}, "b": {"point": [mm(q.x + 10), mm(q.y), mm(zf(q.x + 10, q.y))]},
            "c": {"point": [mm(q.x), mm(q.y + 10), mm(zf(q.x, q.y + 10))]}, "name": f"Plan {nom}"}})
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "to": {"plane": f"Plan {nom}"}, "name": nom, **op}})
    pente = (a * a + b * b) ** 0.5
    for p in polys:
        r = p.representative_point()
        couleurs.append(([mm(r.x), mm(r.y), mm(a * r.x + b * r.y + c)], corps, ARDOISE if pente > 0.12 else DALLES))
        pieces.append((p, (a, b, c), g, z0))
    k_ok += 1
lots.append(cmds)
tous = [f"Abbaye {g + 1}" for g in range(len(lots))]
lots[-1].append({"command": "appearance.assign", "params": {"bodies": tous, "color": MURS, "name": "Granit", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
for g, l in enumerate(lots):
    json.dump({"commands": l}, open(f"{T}/msm-abbaye-{g + 1}.json", "w"))
json.dump({"commands": [{"command": "appearance.assign", "params": {"faces": [p], "body": cp, "color": col, "name": "Ardoise" if col == ARDOISE else "Dalles",
                                                                     "pbr": {"metallic": 0.1 if col == ARDOISE else 0, "roughness": 0.6 if col == ARDOISE else 0.85, "dielectric_ior": 1.5}}} for p, cp, col in couleurs]},
          open(f"{T}/msm-abbaye-couleurs.json", "w"))
# Volume attendu : pour chaque maille, le plus haut des pans et le plus bas des pieds des zones qui la couvrent
vols = []
for G in range(len(lots)):
    pg = [(p, pl, z0) for p, pl, gg, z0 in pieces if gg == G]
    x0, y0, x1, y1 = shapely.union_all([p for p, _, _ in pg]).bounds
    xs = np.arange(x0, x1, 0.1) + 0.05; ys = np.arange(y0, y1, 0.1) + 0.05
    v = 0.0
    for j in range(0, ys.size, 300):
        X, Y = np.meshgrid(xs, ys[j:j + 300]); Zh = np.full(X.shape, -np.inf); Zb = np.full(X.shape, np.inf)
        for p, (a, b, c), z0 in pg:
            bx = p.bounds
            sel = (X >= bx[0]) & (X <= bx[2]) & (Y >= bx[1]) & (Y <= bx[3])
            if not sel.any():
                continue
            m = np.zeros(X.shape, bool); m[sel] = shapely.contains_xy(p, X[sel], Y[sel])
            Zh[m] = np.maximum(Zh[m], a * X[m] + b * Y[m] + c); Zb[m] = np.minimum(Zb[m], z0)
        ok = np.isfinite(Zh); v += float(np.sum(Zh[ok] - Zb[ok]) * 0.01)
    vols.append(v)
print(f"{len(lots)} lots, {len(couleurs)} dessus ; volumes attendus :", [round(x) for x in vols], "total", round(sum(vols)))
# Et l'union de tous les corps (les zones se recouvrent de 0,5 m d'un corps à l'autre)
x0, y0, x1, y1 = shapely.union_all([p for p, *_ in pieces]).bounds
xs = np.arange(x0, x1, 0.1) + 0.05; ys = np.arange(y0, y1, 0.1) + 0.05; vu = 0.0
for j in range(0, ys.size, 300):
    X, Y = np.meshgrid(xs, ys[j:j + 300]); Zh = np.full(X.shape, -np.inf); Zb = np.full(X.shape, np.inf)
    for p, (a, b, c), g_, z0 in pieces:
        bx = p.bounds
        sel = (X >= bx[0]) & (X <= bx[2]) & (Y >= bx[1]) & (Y <= bx[3])
        if not sel.any():
            continue
        m = np.zeros(X.shape, bool); m[sel] = shapely.contains_xy(p, X[sel], Y[sel])
        Zh[m] = np.maximum(Zh[m], a * X[m] + b * Y[m] + c); Zb[m] = np.minimum(Zb[m], z0)
    ok = np.isfinite(Zh); vu += float(np.sum(Zh[ok] - Zb[ok]) * 0.01)
print("union :", round(vu))
json.dump({"volumes": vols, "union": vu}, open(f"{S}/msm-abbaye-volume.json", "w"))
