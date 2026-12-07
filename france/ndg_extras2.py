"""Notre-Dame de la Garde v2 : détails tirés des photos de Commons (vue aérienne 2020, vues de la ville),
cotes au LiDAR HD dans le repère prep_toit ndg (angle 41,26°).
- Clocher u −26,5..−15,3, v −5,7..5,6 (v1 débordait de 30 cm, bord rouge de la comparaison) jusqu'à
  47 m ; assises vertes de 0,45 m tous les 1,1 m de 14 à 46,5 m (les photos en montrent une trentaine) ;
  beffroi à deux baies en plein cintre par face (36,5 → 44 m), deux fenêtres par face à l'étage moyen,
  portail en arc au pied de la face ouest.
- Piédestal : noyau r 2,3, douze colonnettes à r 2,75 (rotonde des photos), corniches.
- Vierge : profil tourné centré sur le haut du nuage (−21,45 ; −0,1), à 0,65 m de l'axe du piédestal ;
  aplatie (3,9 m d'épaule à épaule le long de 45°, 2,5 m de face : secteurs à 66,8–67,1 m contre 56–60 m),
  l'Enfant sur le bras du côté 225° (secteur le plus haut, 67,1 m).
- Dôme à seize côtes (melon des photos), tambour percé de huit fenêtres en plein cintre.
- Assises vertes saillantes de 4 cm sur tout le pourtour des murs, sous la gouttière de chaque pan."""
import json, math, sys
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity
S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/notre-dame-garde'
T = sys.argv[1]; Z0 = -1.0
def mm(x): return round(x * 1000)
cmds, vus = [], set()
def op(c):
    if c in vus: return {"operation": "join", "targets": [c]}
    vus.add(c); return {"operation": "new", "body_name": c}
def esquisse(nom, plan, boucles):
    cmds.append({"command": "sketch.create", "params": {"plane": plan, "name": f"Profil {nom}"}})
    for b in boucles:
        cmds.append({"command": "sketch.line", "params": {"points": [[mm(x), mm(y)] for x, y in b], "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
def plan_z(z): return {"origin": [0, 0, mm(z)], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}
def extru(nom, boucles, z0, z1, corps):
    esquisse(nom, plan_z(z0), boucles)
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op(corps)}})
def rect(u0, u1, v0, v1): return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
def tour(nom, cu, cv, prof, corps, angle=360, xd=(1, 0, 0)):
    esquisse(nom, {"origin": [mm(cu), mm(cv), 0], "x_dir": list(xd), "y_dir": [0, 0, 1]}, [prof])
    cmds.append({"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cu), mm(cv), 0], "dir": [0, 0, 1]},
                                                         "angle": f"{angle} deg", "name": nom, **op(corps)}})
def arc(demi, z0, z1, n=10):
    """Baie en plein cintre : jambages de z0 à z1 − demi, demi-cercle au-dessus."""
    zc = z1 - demi
    return [(-demi, z0), (demi, z0)] + [(demi * math.cos(math.pi * k / n), zc + demi * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-demi, z0)][:0]
def baie(nom, origine, tangente, demi, z0, z1, prof, cibles):
    esquisse(nom, {"origin": [mm(origine[0]), mm(origine[1]), 0], "x_dir": [tangente[0], tangente[1], 0], "y_dir": [0, 0, 1]}, [arc(demi, z0, z1)])
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "direction": "symmetric", "distance": mm(2 * prof), "name": nom,
                                                         "operation": "cut", "targets": cibles}})
# ---------- Clocher ----------
U0, U1, V0, V1 = -26.5, -15.3, -5.7, 5.6; CU, CV = (U0 + U1) / 2, (V0 + V1) / 2
extru("Clocher", [rect(U0, U1, V0, V1)], Z0, 47.0, "Clocher")
extru("Parapet", [rect(U0 + 0.3, U1 - 0.3, V0 + 0.3, V1 - 0.3)], 47.0, 47.8, "Clocher")
e = 0.04
ZB = [14.0 + 1.1 * i for i in range(30)]          # 14,0 → 45,9
for k, z in enumerate(ZB):
    extru(f"Assise clocher {k + 1}", [rect(U0 - e, U1 + e, V0 - e, V1 + e)], z, z + 0.45, "Assises")
for i, (su, sv) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    tour(f"Pinacle {i + 1}", CU + su * 4.85, CV + sv * 4.85, [(0, 46.9), (0.8, 46.9), (0.8, 48.2), (0.55, 48.4), (0.6, 49.6), (0.35, 50.4), (0, 51.0)], "Clocher")
# Baies : sur chaque face, deux au beffroi, deux à l'étage moyen ; portail à l'ouest
faces = [((CU, V0), (1, 0)), ((CU, V1), (1, 0)), ((U0, CV), (0, 1)), ((U1, CV), (0, 1))]
for f, ((ou, ov), (tu, tv)) in enumerate(faces):
    for s in (-1, 1):
        o = (ou + tu * s * 2.0, ov + tv * s * 2.0)
        baie(f"Baie beffroi {f + 1}{'ab'[s > 0]}", o, (tu, tv), 0.95, 36.5, 44.0, 1.2, ["Clocher", "Assises"])
        baie(f"Fenêtre clocher {f + 1}{'ab'[s > 0]}", o, (tu, tv), 0.5, 28.0, 32.3, 0.5, ["Clocher", "Assises"])
baie("Portail ouest", (U0, CV), (0, 1), 1.8, 13.5, 20.6, 1.8, ["Clocher", "Assises"])
# ---------- Piédestal et rotonde ----------
TC = (-20.8, 0.05)
tour("Piédestal", *TC, [(0, 46.9), (3.2, 46.9), (3.2, 47.6), (2.3, 47.6), (2.3, 55.6), (3.1, 55.6), (3.1, 56.1), (2.2, 56.1), (2.2, 57.9),
                        (2.4, 57.9), (2.4, 58.5), (0, 58.5)], "Clocher")
for j in range(12):
    a = 2 * math.pi * (j + 0.5) / 12
    tour(f"Colonnette {j + 1}", TC[0] + 2.75 * math.cos(a), TC[1] + 2.75 * math.sin(a), [(0, 47.6), (0.22, 47.6), (0.22, 55.6), (0, 55.6)], "Clocher")
# ---------- Vierge et Enfant ----------
VC = (-21.45, -0.1)
tour("Vierge", *VC, [(0, 58.4), (1.45, 58.4), (1.75, 59.5), (1.9, 62.0), (1.95, 64.5), (1.9, 65.8), (1.55, 66.6), (0.6, 67.2), (0.55, 67.5),
                     (0.72, 67.8), (0.72, 68.4), (0.6, 68.7), (0.62, 68.95), (0.35, 69.1), (0, 69.1)], "Vierge")
ax = (math.cos(math.radians(45)), math.sin(math.radians(45)))     # épaule à épaule
pr = (-ax[1], ax[0])
def pt(a, b): return (VC[0] + a * ax[0] + b * pr[0], VC[1] + a * ax[1] + b * pr[1])
esquisse("Silhouette Vierge", plan_z(58.3), [[pt(-1.95, -1.25), pt(1.95, -1.25), pt(1.95, 1.25), pt(-1.95, 1.25)]])
cmds.append({"command": "solid.extrude", "params": {"sketch": "Profil Silhouette Vierge", "distance": mm(11), "name": "Silhouette Vierge",
                                                     "operation": "intersect", "targets": ["Vierge"]}})
EC = pt(-1.35, 0.2)
tour("Enfant", *EC, [(0, 65.0), (0.5, 65.0), (0.55, 66.2), (0.4, 66.9), (0.22, 67.0), (0.34, 67.25), (0.3, 67.6), (0, 67.7)], "Vierge")
# ---------- Dôme ----------
DC = (11.0, -0.2)
calotte = [(5.0, 40.6), (4.5, 41.9), (4.0, 42.9), (3.5, 43.6), (3.0, 44.2), (2.5, 44.7), (2.0, 45.15), (1.5, 45.5), (1.0, 45.8), (0.55, 45.9)]
tour("Dôme", *DC, [(0, 30.0), (5.3, 30.0), (5.3, 40.3)] + calotte + [(0.55, 48.0), (0.35, 48.3), (0.12, 48.3), (0.12, 49.7), (0, 49.7)], "Dome")
for j in range(16):
    a = 2 * math.pi * j / 16
    dehors = [(r + 0.14, z + 0.10) for r, z in calotte]
    dedans = [(r - 0.06, z - 0.05) for r, z in calotte]
    tour(f"Côte {j + 1}", *DC, dehors + dedans[::-1], "Dome", angle=2.5, xd=(round(math.cos(a), 6), round(math.sin(a), 6), 0))
for k, z in enumerate((33.0, 35.5, 38.0, 39.6)):
    tour(f"Assise tambour {k + 1}", *DC, [(0, z), (5.3 + e, z), (5.3 + e, z + 0.45), (0, z + 0.45)], "Assises")
for j in range(8):
    a = 2 * math.pi * (j + 0.5) / 8
    o = (DC[0] + 5.3 * math.cos(a), DC[1] + 5.3 * math.sin(a))
    baie(f"Fenêtre tambour {j + 1}", o, (round(-math.sin(a), 6), round(math.cos(a), 6)), 0.55, 34.2, 38.9, 0.45, ["Dome", "Assises"])
tour("Assise piédestal", *TC, [(0, 51.0), (2.3 + e, 51.0), (2.3 + e, 51.45), (0, 51.45)], "Assises")
# ---------- Assises des murs : pourtour de l'emprise, sous la gouttière de chaque pan ----------
rep = json.load(open(f"{S}/ndg-repere.json")); ANG, (CX, CY) = rep["angle"], rep["centre"]
em = json.load(open(f"{K}/emprises-mm.json"))
ext = Polygon([(a / 1000, b / 1000) for a, b in em["outer"][0]]).buffer(0)
ext = affinity.rotate(affinity.translate(ext, -CX, -CY), ANG, origin=(0, 0))
anneau = ext.buffer(e, join_style=2).difference(ext.buffer(-0.25, join_style=2))
zones = json.load(open(f"{S}/ndg-toits.json"))["zones"]
gout = []
for z in zones:
    a, b, c = z["plan"]
    for p, t in zip(z["polygones"], z["trous"]):
        P = Polygon(p, t).buffer(0)
        if P.area < 1: continue
        gout.append((P.buffer(0.35), min(a * x + b * y + c for x, y in P.exterior.coords)))
hors = box(U0 - 0.5, V0 - 0.5, U1, V1 + 0.5)
for k, z in enumerate(ZB):
    pieces = shapely.union_all([P for P, g in gout if g > z + 0.6])
    g = anneau.intersection(pieces).difference(hors)
    polys = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 0.05]
    if not polys: continue
    boucles = []
    for q in polys:
        q = q.simplify(0.01)
        for r in [q.exterior, *q.interiors]:
            pts = []
            for x, y in list(r.coords)[:-1]:
                if not pts or (mm(x), mm(y)) != (mm(pts[-1][0]), mm(pts[-1][1])): pts.append((x, y))
            if len(pts) >= 3: boucles.append(pts)
    extru(f"Assise murs {k + 1}", boucles, z, z + 0.45, "Assises")
P = lambda m, r: {"metallic": m, "roughness": r, "dielectric_ior": 1.5}
cmds += [{"command": "appearance.assign", "params": {"bodies": ["Clocher", "Dome"], "color": "#e4dccb", "name": "Calcaire de Calissanne", "pbr": P(0, 0.85)}},
         {"command": "appearance.assign", "params": {"bodies": ["Assises"], "color": "#5f7a66", "name": "Pierre verte de Golfolina", "pbr": P(0, 0.85)}},
         {"command": "appearance.assign", "params": {"bodies": ["Vierge"], "color": "#d4af37", "name": "Feuille d'or", "pbr": P(0.6, 0.3)}}]
json.dump({"commands": cmds}, open(f"{T}/ndg2-extras.json", "w")); print(len(cmds), "commandes")
