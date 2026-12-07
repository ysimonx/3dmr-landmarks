"""Petit Palais v4 : pans plans détectés au LiDAR (pp-toits.json), porche à deux pans,
pavillons en croupe, dôme et rotondes tournés, jardin de la cour. Repère du kit.
Écrit pp4.json et le volume attendu."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box, Point

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/petit-palais'
T = sys.argv[1]
JARDIN = 4.3
e = json.load(open(f"{K}/emprises-mm.json"))
ext = Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0)
cour = Polygon([(a / 1000, b / 1000) for a, b in e["inner"][0]]).buffer(0)
H = np.load(f"{S}/pp-local-H.npy"); R = 0.2; DU, DV = 65, 80
us = np.arange(-DU, DU, R); vs = np.arange(DV, -DV, -R); U, V = np.meshgrid(us, vs)

def mm(x): return round(x * 1000)
def anneau(pts):
    out = []
    for x, y in pts[:-1] if pts[0] == pts[-1] else pts:
        q = [mm(x), mm(y)]
        if not out or q != out[-1]:
            out.append(q)
    while len(out) > 1 and out[-1] == out[0]:
        out.pop()
    return out
def esquisse(nom, polys, plan="XY", z=0.0):
    c = [{"command": "sketch.create", "params": {"plane": plan, "offset": mm(z), "name": nom}}]
    for p in polys:
        for r in [p.exterior, *p.interiors]:
            c.append({"command": "sketch.line", "params": {"points": anneau(list(r.coords)), "closed": True}})
    c.append({"command": "sketch.finish", "params": {}})
    return c
def ajuste(g):
    m = shapely.contains_xy(g.buffer(-0.4), U, V) & ~np.isnan(H)
    u, v, h = U[m], V[m], H[m]; garde = np.ones(u.size, bool)
    for _ in range(6):
        a, b, c = np.linalg.lstsq(np.c_[u[garde], v[garde], np.ones(garde.sum())], h[garde], rcond=None)[0]
        r = np.abs(a * u + b * v + c - h); garde = r < max(0.5, np.percentile(r, 60))
    return float(a), float(b), float(c)

cmds = [{"command": "new_design", "params": {}}]
premier = True
v_att = 0.0
dessus = []          # points sur les dessus de toit (ardoise)
def zone_plan(nom, polys, a, b, c):
    global premier, v_att
    cmds.extend(esquisse(f"Profil {nom}", polys))
    op = {"operation": "new", "body_name": "Palais"} if premier else {"operation": "join", "targets": ["Palais"]}
    premier = False
    if abs(a) < 1e-9 and abs(b) < 1e-9:
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(c), "name": nom, **op}})
    else:
        p0 = polys[0].representative_point(); z = lambda x, y: a * x + b * y + c
        cmds.append({"command": "construct.plane.three_points", "params": {
            "a": {"point": [mm(p0.x), mm(p0.y), mm(z(p0.x, p0.y))]}, "b": {"point": [mm(p0.x + 10), mm(p0.y), mm(z(p0.x + 10, p0.y))]},
            "c": {"point": [mm(p0.x), mm(p0.y + 10), mm(z(p0.x, p0.y + 10))]}, "name": f"Plan {nom}"}})
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "to": {"plane": f"Plan {nom}"}, "name": nom, **op}})
    for p in polys:
        q = p.representative_point(); dessus.append([mm(q.x), mm(q.y), mm(a * q.x + b * q.y + c)])
    return polys

# 1. Pans détectés (avec leurs trous). Le volume se compte par tranches à la fin, sur l'union.
d = json.load(open(f"{S}/pp-toits.json"))
pieces = []      # (polygone, fonction de hauteur)
for k, z in enumerate(d["zones"]):
    polys = [Polygon(p, t).buffer(0) for p, t in zip(z["polygones"], z["trous"])]
    polys = [q for p in polys for q in getattr(p, "geoms", [p]) if q.area >= 1.0]
    if not polys:
        continue
    a, b, c = z["plan"]
    zone_plan(f"Pan {k + 1}", polys, a, b, c)
    pieces += [(p, (a, b, c)) for p in polys]
# 2. Porche ouest : deux pans de part et d'autre du faîtage est-ouest (y ≈ 3).
porche = box(-44, -6, -36.2, 10.5).intersection(ext)
for nom, g in (("Porche sud", porche.intersection(box(-50, -10, -30, 3))), ("Porche nord", porche.intersection(box(-50, 3, -30, 12)))):
    a, b, c = ajuste(g); zone_plan(nom, [g], a, b, c); pieces.append((g, (a, b, c)))
    print(nom, "pente", round(math.degrees(math.atan(math.hypot(a, b))), 1), "z", round(a * g.centroid.x + b * g.centroid.y + c, 2))
# 3. Pavillons en croupe : socle jusqu'à l'égout, loft jusqu'au faîtage (mesures LiDAR).
PAV = [("Pavillon NO", (-31, 52, -14.5, 62.5), 23.8, (-25.5, 56.5, -17.5, 57.5), 28.2),
       ("Pavillon SO", (-39, -57.6, -22.5, -47.8), 24.0, (-35, -53.5, -27, -52.5), 28.1)]
lofts = []
for nom, (x0, y0, x1, y1), ze, (a0, b0, a1, b1), zf in PAV:
    g = box(x0, y0, x1, y1).intersection(ext)
    zone_plan(f"Socle {nom}", [g], 0, 0, ze); pieces.append((g, (0, 0, ze)))
    rect = lambda X0, Y0, X1, Y1: [[mm(X0), mm(Y0)], [mm(X1), mm(Y0)], [mm(X1), mm(Y1)], [mm(X0), mm(Y1)]]
    cmds += [{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(ze), "name": f"{nom} égout"}},
             {"command": "sketch.line", "params": {"points": rect(x0, y0, x1, y1), "closed": True}}, {"command": "sketch.finish", "params": {}},
             {"command": "sketch.create", "params": {"plane": "XY", "offset": mm(zf), "name": f"{nom} faîtage"}},
             {"command": "sketch.line", "params": {"points": rect(a0, b0, a1, b1), "closed": True}}, {"command": "sketch.finish", "params": {}},
             {"command": "solid.loft", "params": {"sections": [{"sketch": f"{nom} égout"}, {"sketch": f"{nom} faîtage"}], "operation": "join", "targets": ["Palais"], "name": f"Croupe {nom}"}}]
    A1, A2 = (x1 - x0) * (y1 - y0), (a1 - a0) * (b1 - b0); Am = ((x1 - x0 + a1 - a0) / 2) * ((y1 - y0 + b1 - b0) / 2)
    lofts.append((zf - ze) / 6 * (A1 + A2 + 4 * Am))
    zm, xm, ym = (ze + zf) / 2, (x0 + x1) / 2, (y0 + y1) / 2
    for px, py in (((x0 + a0) / 2, ym), ((x1 + a1) / 2, ym), (xm, (y0 + b0) / 2), (xm, (y1 + b1) / 2)):
        dessus.append([mm(px), mm(py), mm(zm)])
# 4. Dôme et rotondes : profils (r, z) mesurés, tournés autour de leur centre.
TOURS = [("Dôme", (-26.44, 2.18), [(0, 0), (9.6, 0), (9.6, 26.5), (9, 27.4), (8, 28.9), (7, 30.1), (6, 30.8), (5, 31.6), (4, 32.2), (3, 33.0), (2.4, 33.4), (2.4, 37.2), (1.2, 38.2), (0.3, 41.6), (0, 41.6)]),
         ("Rotonde nord", (41.83, 29.95), [(0, 0), (6.8, 0), (6.8, 21.5), (6, 22.4), (5, 25.0), (4, 25.7), (3, 26.5), (2, 28.3), (1, 28.8), (0, 29.5)]),
         ("Rotonde sud", (36.9, -35.48), [(0, 0), (6.8, 0), (6.8, 21.5), (6, 22.4), (5, 25.0), (4, 25.7), (3, 26.5), (2, 28.3), (1, 28.8), (0, 29.5)])]
for nom, (cx, cy), prof in TOURS:
    cmds += [{"command": "sketch.create", "params": {"plane": {"origin": [mm(cx), mm(cy), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
             {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}}, {"command": "sketch.finish", "params": {}},
             {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cx), mm(cy), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "operation": "join", "targets": ["Palais"], "name": nom}}]
    r_m = prof[3][0] - 0.5; z_m = np.interp(r_m, [p[0] for p in prof[2:-1]][::-1], [p[1] for p in prof[2:-1]][::-1])
    dessus.append([mm(cx + r_m), mm(cy), mm(z_m)])
# 5. Jardin de la cour, surélevé.
cmds += esquisse("Profil jardin", [cour])
cmds.append({"command": "solid.extrude", "params": {"sketch": "Profil jardin", "distance": mm(JARDIN), "operation": "join", "targets": ["Palais"], "name": "Jardin"}})
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Palais"], "color": "#e2dac6", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
json.dump({"commands": cmds}, open(f"{T}/pp4.json", "w"))
# Les couleurs des dessus à part : un point mal placé ne doit pas défaire la construction.
json.dump({"commands": [{"command": "appearance.assign", "params": {"faces": [p], "body": "Palais", "color": "#6b7178", "name": "Ardoise et zinc",
                                                                     "pbr": {"metallic": 0.15, "roughness": 0.6, "dielectric_ior": 1.5}}} for p in dessus]},
          open(f"{T}/pp4-couleurs.json", "w"))

# Volume attendu par tranches de l'union, sur une grille de 0,1 m (pièces planes + tours + jardin) ; croupes ajoutées à part.
xs = np.arange(-60, 66, 0.1) + 0.05; ys = np.arange(-80, 83, 0.1) + 0.05; X, Y = np.meshgrid(xs, ys)
Z = np.zeros(X.shape)
for g, (a, b, c) in pieces:
    m = shapely.contains_xy(g, X, Y); Z[m] = np.maximum(Z[m], a * X[m] + b * Y[m] + c)
for nom, (cx, cy), prof in TOURS:
    r = np.hypot(X - cx, Y - cy); m = r <= prof[1][0]
    rp = [p[0] for p in prof[2:]]; zp = [p[1] for p in prof[2:]]
    Z[m] = np.maximum(Z[m], np.interp(r[m], rp[::-1], zp[::-1]))
m = shapely.contains_xy(cour, X, Y); Z[m] = np.maximum(Z[m], JARDIN)
v_att = Z.sum() * 0.01 + sum(lofts)
print("volume attendu ≈", round(v_att), "m³ ;", len(cmds), "commandes ;", len(dessus), "dessus")
json.dump({"volume": v_att}, open(f"{S}/pp4-volume.json", "w"))
