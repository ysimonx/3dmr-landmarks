"""Saillies du LiDAR au-dessus des pans (cheminées, lanternons, souches) : composantes où le LiDAR
dépasse le pan de plus de SEUIL, de 0,4 à AIRE_MAX m², posées en prismes (rectangle minimal tourné)
du pan jusqu'au 90e centile du LiDAR. Repère local de prep_toit ; écrit <T>/<pré>-saillies.json
(un corps « Saillies », recalé comme le modèle).

    python saillies.py <préfixe> <dossier MCP> [corps]"""
import json, math, sys
from collections import deque
import numpy as np, shapely
from shapely.geometry import Polygon, MultiPoint
S = __import__('os').environ.get('WORK', 'work')
PRE, T = sys.argv[1], sys.argv[2]; CORPS = sys.argv[3] if len(sys.argv) > 3 else "Saillies"
SEUIL, AIRE_MAX = 0.8, 25.0
d = json.load(open(f"{S}/{PRE}-toits.json")); loc = json.load(open(f"{S}/{PRE}-local.json")); rep = json.load(open(f"{S}/{PRE}-repere.json"))
H = np.load(f"{S}/{PRE}-local-H.npy"); DU, DV, R = loc["du"], loc["dv"], loc["pas"]
us = -DU + R / 2 + R * np.arange(H.shape[1]); vs = DV - R / 2 - R * np.arange(H.shape[0]); U, V = np.meshgrid(us, vs)
mod = np.full(H.shape, np.nan)
for z in d["zones"]:
    a, b, c = z["plan"]
    for p, t in zip(z["polygones"], z["trous"]):
        P = Polygon(p, t); x0, y0, x1, y1 = P.bounds
        sel = (U >= x0) & (U <= x1) & (V >= y0) & (V <= y1)
        m = np.zeros(H.shape, bool); m[sel] = shapely.contains_xy(P, U[sel], V[sel])
        mod[m] = np.fmax(mod[m], a * U[m] + b * V[m] + c)
ex = (H - mod) > SEUIL
lab = np.zeros(H.shape, int); n = 0
for i, j in zip(*np.nonzero(ex)):
    if lab[i, j]: continue
    n += 1; q = deque([(i, j)]); lab[i, j] = n
    while q:
        a_, b_ = q.popleft()
        for c_, d_ in ((a_ + 1, b_), (a_ - 1, b_), (a_, b_ + 1), (a_, b_ - 1)):
            if 0 <= c_ < H.shape[0] and 0 <= d_ < H.shape[1] and ex[c_, d_] and not lab[c_, d_]:
                lab[c_, d_] = n; q.append((c_, d_))
def mm(x): return round(x * 1000)
cmds, k, prem = [], 0, True
for e in range(1, n + 1):
    m = lab == e; aire = m.sum() * R * R
    if aire < 0.4 or aire > AIRE_MAX: continue
    r = MultiPoint(list(zip(U[m], V[m]))).buffer(R / 2, cap_style="square").minimum_rotated_rectangle
    if r.geom_type != "Polygon": continue
    pts = [[mm(x), mm(y)] for x, y in list(r.exterior.coords)[:-1]]
    z0 = float(np.nanmin(mod[m])) - 0.3; z1 = float(np.nanpercentile(H[m], 90))
    if z1 - z0 < 0.8: continue
    k += 1; nom = f"Saillie {k}"
    op = {"operation": "new", "body_name": CORPS} if prem else {"operation": "join", "targets": [CORPS]}; prem = False
    cmds += [{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}},
             {"command": "sketch.line", "params": {"points": pts, "closed": True}}, {"command": "sketch.finish", "params": {}},
             {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op}}]
cmds.append({"command": "appearance.assign", "params": {"bodies": [CORPS], "color": "#d9cfbb", "name": "Souches", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
cmds.append({"command": "solid.move", "params": {"bodies": [CORPS], "axis": [0, 0, 1], "angle": f"{-rep['angle']} deg", "origin": [0, 0, 0],
                                                 "translate": [mm(rep["centre"][0]), mm(rep["centre"][1]), 0], "name": "Calage des saillies"}})
json.dump({"commands": cmds}, open(f"{T}/{PRE}-saillies.json", "w"))
print(k, "saillies")
