"""Chapelle royale de Versailles (1699-1710), à la main, d'après les coupes du LiDAR HD redressé
(prep_toit chapelle : 22,3°, centre (2,0 ; 1,97)) : corps de 14 m (v −9,5 à +4,5), gouttières à 30 m,
faîtage à 39 m, toit en retrait de 1,5 m derrière la balustrade haute (58°), abside de 7 m de rayon autour de (5,5 ; −2,5) ; bas-côtés et déambulatoire en
terrasse à 21 m (v −13 à +9, 11 m de rayon autour de l'abside) avec balustrade ; crête dorée du faîtage
(40 m) et pointe au sommet de l'abside (42 m). Les pans détectés ne tenaient pas ce toit raide et bombé.
Écrit chapelle-main.json."""
import json, math, sys
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
T = sys.argv[1]; Z0 = -4.5
def mm(x): return round(x * 1000)
cmds = [{"command": "new_design", "params": {}}]
vus = set()
def op(c):
    if c in vus: return {"operation": "join", "targets": [c]}
    vus.add(c); return {"operation": "new", "body_name": c}
def anneau(r):
    out = []
    for x, y in list(r.coords)[:-1]:
        q = [mm(x), mm(y)]
        if not out or q != out[-1]: out.append(q)
    return out
def prisme(nom, g, z0, z1, corps):
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}})
    for p in getattr(g, "geoms", [g]):
        for r in [p.exterior, *p.interiors]:
            cmds.append({"command": "sketch.line", "params": {"points": anneau(r), "closed": True}})
    cmds.extend([{"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op(corps)}}])
def demi_disque(cu, cv, r):
    return Point(cu, cv).buffer(r, 64).intersection(box(cu, cv - r - 1, cu + r + 1, cv + r + 1))
CU, CV = 5.5, -2.5
# Bas-côtés et déambulatoire : terrasse à 21 m, balustrade de 1,2 m sur son bord
bas = unary_union([box(-23.0, -13.0, CU, 9.0), demi_disque(CU, CV, 11.0)])
prisme("Bas-côtés", bas, Z0, 21.0, "Chapelle")
prisme("Balustrade", bas.difference(bas.buffer(-0.4, join_style="mitre")), 21.0, 22.2, "Chapelle")
# Corps haut : 14 m de large, gouttière à 30 m, abside de 7 m
haut = unary_union([box(-23.0, CV - 7.0, CU, CV + 7.0), demi_disque(CU, CV, 7.0)])
prisme("Corps haut", haut, 21.0, 30.0, "Chapelle")
# Balustrade à statues qui couronne les murs ; le toit part 1,5 m en retrait (LiDAR : 30 m à plat de v = 4,5 à 3)
prisme("Balustrade haute", haut.difference(haut.buffer(-0.4, join_style="mitre")), 30.0, 31.2, "Chapelle")
RT = 6.1; VR = -2.75   # base du toit de v = −8,85 à +3,35 (LiDAR : gouttières à −9 et +3, faîtage −2,5 à −3)
# Toit de l'abside bombé, sur les coupes du LiDAR : 37,2 m à 2,5 m de l'axe, 34 à 4,5, 30 à 6,3.
# Révolution de 180° partie de +v : SolidCraft tourne de +v vers +u (l'est) ; partie de −v, elle allait à l'ouest.
# Toit : deux versants de 52° jusqu'au faîtage à 39 m, pignon à l'ouest, demi-cône sur l'abside
cmds += [{"command": "sketch.create", "params": {"plane": {"origin": [mm(-23.0), 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, "name": "Profil Toit"}},
         {"command": "sketch.line", "params": {"points": [[mm(VR - RT), mm(29.8)], [mm(VR + RT), mm(29.8)], [mm(VR), mm(39.0)]], "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": "Profil Toit", "distance": mm(CU + 23.0), "name": "Toit", **op("Toit chapelle")}},
         {"command": "sketch.create", "params": {"plane": {"origin": [mm(CU), mm(CV), 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, "name": "Profil Toit de l'abside"}},
         {"command": "sketch.line", "params": {"points": [[0, mm(29.8)], [mm(6.5), mm(29.8)], [mm(5.5), mm(32.0)], [mm(4.5), mm(34.0)], [mm(2.5), mm(37.2)], [0, mm(39.0)]], "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.revolve", "params": {"sketch": "Profil Toit de l'abside", "axis": {"origin": [mm(CU), mm(CV), 0], "dir": [0, 0, 1]}, "angle": "180 deg", "name": "Toit de l'abside", **op("Toit chapelle")}}]
# Crête dorée du faîtage et pointe de l'abside
prisme("Crête", box(-22.5, VR - 0.2, CU, VR + 0.2), 38.6, 40.2, "Crete")
cmds += [{"command": "sketch.create", "params": {"plane": {"origin": [mm(CU), mm(CV), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": "Profil Pointe"}},
         {"command": "sketch.line", "params": {"points": [[0, mm(38.6)], [mm(0.5), mm(38.6)], [mm(0.35), mm(40.0)], [mm(0.12), mm(42.3)], [0, mm(42.3)]], "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.revolve", "params": {"sketch": "Profil Pointe", "axis": {"origin": [mm(CU), mm(CV), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": "Pointe", **op("Crete")}}]
corps = ["Chapelle", "Toit chapelle", "Crete"]
cmds += [{"command": "appearance.assign", "params": {"bodies": ["Chapelle"], "color": "#e6dcc8", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}},
         {"command": "appearance.assign", "params": {"bodies": ["Toit chapelle"], "color": "#4f565e", "name": "Ardoise", "pbr": {"metallic": 0.1, "roughness": 0.6, "dielectric_ior": 1.5}}},
         {"command": "appearance.assign", "params": {"bodies": ["Crete"], "color": "#d4af37", "name": "Plomb doré", "pbr": {"metallic": 0.35, "roughness": 0.35, "dielectric_ior": 1.5}}},
         {"command": "solid.move", "params": {"bodies": corps, "axis": [0, 0, 1], "angle": "-22.3 deg", "origin": [0, 0, 0], "translate": [mm(2.0), mm(1.97), 0], "name": "Calage"}},
         {"command": "file.export", "params": {"path": f"{T}/chapelle-royale.glb", "format": "glb", "bodies": corps, "quality": "fine", "overwrite": True}},
         {"command": "save", "params": {"path": f"{T}/chapelle-royale.sc"}}]
json.dump({"commands": cmds}, open(f"{T}/chapelle-main.json", "w"))
print(len(cmds), "commandes")
