"""Pont du Gard : trois rangs d'arches en plein cintre et le pont Pitot, relevés dans le nuage
LiDAR HD (classe 1 : le pont n'est pas classé bâtiment ; élévation tirée des points à moins de 6 m
de l'axe). Chaque rang = son élévation (silhouette moins les arches) épaissie à sa largeur.
Repère du kit (X est, Y nord) ; axe du pont à 131,9° du nord ; s le long de l'axe, t en travers.
Écrit pdg.json et le volume attendu."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box

T = sys.argv[1]
S = __import__('os').environ.get('WORK', 'work')
B = math.radians(131.9); AX = (math.sin(B), math.cos(B)); N = (-AX[1], AX[0])
sol = {int(k): v for k, v in json.load(open(f"{S}/pdg-sol.json")).items()}
ks = sorted(sol); sol_s = lambda s: float(np.interp(s, ks, [sol[k] for k in ks]))
EAU = -3.0
def mm(x): return round(x * 1000)

def arche(a, b, cle, bas=-20.0, n=16):
    """Ouverture en plein cintre entre les nus a et b, clé de l'intrados à `cle`."""
    r = (b - a) / 2; c = (a + b) / 2; zs = cle - r
    pts = [(a, bas), (b, bas)] + [(c + r * math.cos(math.pi * k / n), zs + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return Polygon(pts)
def rang(s0, s1, z_haut, bas, ouvertures):
    """Silhouette : dessus droit, dessous = bas(s) ; moins les ouvertures."""
    xs = np.arange(s0, s1 + 0.01, 1.0)
    contour = [(s0, z_haut), (s1, z_haut)] + [(x, bas(x)) for x in xs[::-1]]
    g = Polygon(contour).buffer(0)
    for o in ouvertures:
        g = g.difference(o)
    return g

# Rang 1 (6,36 m) : piles relevées à z 6-12 m, clés à 15,65 m ; dessus à 20,6 m
P1 = [(-58.0, -47.5), (-25.8, -19.2), (-1.0, 4.5), (22.8, 28.2), (47.0, 52.0), (68.0, 72.0)]
O1 = [(P1[i][1], P1[i + 1][0]) for i in range(len(P1) - 1)]
r1 = rang(-58.0, 72.0, 20.6, lambda s: EAU, [arche(a, b, 15.65) for a, b in O1])
# Pont Pitot (1743-1747), accolé à l'aval : mêmes arches, tablier à 17,9 m, parapet à 18,9 m
pitot = rang(-73.4, 68.5, 18.9, lambda s: min(EAU, sol_s(s) - 1.0) if s < -58 else EAU, [arche(a, b, 15.0) for a, b in O1])
# Rang 2 (4,56 m) : piles relevées à z 24-31 m, clés à 35,4 m (35,2 au-dessus de la grande arche) ; dessus à 38,6 m
P2 = [(-125.0, -119.5), (-102.5, -96.0), (-79.2, -72.2), (-55.5, -47.5), (-26.8, -18.8), (-2.2, 4.8), (21.5, 29.0), (45.0, 52.0), (66.2, 72.0), (87.0, 92.5)]
O2 = [(P2[i][1], P2[i + 1][0]) for i in range(len(P2) - 1)]
bas2 = lambda s: 20.6 if -58 <= s <= 72 else min(20.6, sol_s(s) - 1.0)
r2 = rang(-125.0, 100.0, 38.6, bas2, [arche(a, b, 35.2 if a < -40 and b > -30 else 35.4) for a, b in O2])
# Rang 3 (3,06 m) : arches de 4,80 m au pas de 7,86 m (275 m / 35), centrées sur s = −1,4 + 7,86 k ; clés à 41,8 m ; dessus à 45,6 m
O3 = [(-1.4 + 7.86 * k - 2.4, -1.4 + 7.86 * k + 2.4) for k in range(-17, 17)]
bas3 = lambda s: 38.6 if -125 <= s <= 100 else min(38.6, sol_s(s) - 1.0)
r3 = rang(-140.8, 128.2, 45.6, bas3, [arche(a, b, 41.8) for a, b in O3])
# Dalles du canal : 45,6 → 46,4 m, 4,4 m de large
dalles = box(-140.8, 45.6, 128.2, 46.4)

RANGS = [  # (nom, silhouette, t de la face côté +n, épaisseur)
    ("Rang 1", r1, 2.2, 6.36), ("Pont Pitot", pitot, 8.1, 5.9), ("Rang 2", r2, 1.58, 4.56),
    ("Rang 3", r3, 0.45, 3.06), ("Dalles du canal", dalles, 1.1, 4.4)]
cmds = [{"command": "new_design", "params": {}}]
v = 0.0
def anneau(coords):
    out = []
    for x, y in list(coords)[:-1]:
        q = [mm(x), mm(y)]
        if not out or q != out[-1]: out.append(q)
    return out
for k, (nom, g, tf, ep) in enumerate(RANGS):
    o = (tf * N[0], tf * N[1])
    plan = {"origin": [mm(o[0]), mm(o[1]), 0], "x_dir": [AX[0], AX[1], 0], "y_dir": [0, 0, 1]}
    cmds.append({"command": "sketch.create", "params": {"plane": plan, "name": f"Élévation {nom}"}})
    for p in [q for q in getattr(g, "geoms", [g]) if q.area > 0.5]:
        for r in [p.exterior, *p.interiors]:
            cmds.append({"command": "sketch.line", "params": {"points": anneau(r.coords), "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
    op = {"operation": "new", "body_name": "Pont"} if k == 0 else {"operation": "join", "targets": ["Pont"]}
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Élévation {nom}", "distance": mm(ep), "name": nom, **op}})
    print(f"{nom:16} aire d'élévation {g.area:8.1f} m² × {ep} m = {g.area * ep:9.0f} m³")
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Pont"], "color": "#e3cba3", "name": "Calcaire coquillier de Vers", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
json.dump({"commands": cmds}, open(f"{T}/pdg.json", "w"))
print(len(cmds), "commandes")
