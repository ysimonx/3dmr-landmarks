"""Sainte-Chapelle (1242-1248), à la main sur les coupes du LiDAR HD redressé (prep_toit sc2 : 29,34°,
centre (0,28 ; −0,29)) : vaisseau de 13,6 m, gouttières à 28,6 m, faîtage à 38,9 m (v = 0, médianes du LiDAR) ; abside
de 8 m de rayon centrée à u = 12,5 ; façade ouest à u = −15 et ses deux tourelles (43 m) ; porche à
deux niveaux (u −20 à −16,5, 16-20 m) ; contreforts tous les 6 m avec pinacles ; flèche de Lassus
centrée en (2,4 ; −0,3), vue jusqu'à 62,9 m, pointe à 75,75 m (Wikidata) ; crête dorée et ange
de l'abside (42 m). Écrit sc2.json."""
import json, math, sys
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
T = sys.argv[1]; Z0 = -1.5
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
def prisme(nom, g, z0, z1, corps, **kw):
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}})
    for p in getattr(g, "geoms", [g]):
        for r in [p.exterior, *p.interiors]:
            cmds.append({"command": "sketch.line", "params": {"points": anneau(r), "closed": True}})
    cmds.extend([{"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **kw, **op(corps)}}])
def tour(nom, cu, cv, prof, corps, angle=360):
    # Révolution de 180° partie de +v : SolidCraft tourne de +v vers +u (l'est).
    cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(cu), mm(cv), 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cu), mm(cv), 0], "dir": [0, 0, 1]}, "angle": f"{angle} deg", "name": nom, **op(corps)}}])
VC, W, CU, RA = 0.0, 6.8, 12.5, 7.6   # médianes du LiDAR (les maxima par maille lisaient 1,3 m trop haut)
def demi_polygone(cu, cv, r, n=7):
    """Abside à pans : demi-polygone régulier (n côtés sur 180°) vers +u."""
    pts = [(cu, cv + r)] + [(cu + r * math.sin(math.pi * k / n), cv + r * math.cos(math.pi * k / n)) for k in range(1, n)] + [(cu, cv - r)]
    return Polygon(pts)
# Vaisseau et abside à sept pans
corps = unary_union([box(-15.0, VC - W, CU, VC + W), demi_polygone(CU, VC, W)])
prisme("Vaisseau", corps, Z0, 28.8, "Chapelle")
# Contreforts et pinacles
for k, uu in enumerate((-14.3, -6.5, -0.5, 5.5, 11.5), 1):
    for s, cote in ((1, "nord"), (-1, "sud")):
        c = box(uu - 0.8, VC + s * W - (0.1 if s > 0 else 2.2), uu + 0.8, VC + s * W + (2.2 if s > 0 else 0.1))
        prisme(f"Contrefort {cote} {k}", c, Z0, 29.3, "Chapelle")
        prisme(f"Pinacle {cote} {k}", box(uu - 0.5, VC + s * (W + 1.05) - 0.5, uu + 0.5, VC + s * (W + 1.05) + 0.5), 29.3, 33.3, "Chapelle", taper="-6 deg")
for k, phi in enumerate((-60, -30, 0, 30, 60), 1):
    c, s_ = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    cx, cy = CU + (W + 1.0) * c, VC + (W + 1.0) * s_
    g = Polygon([(cx + a * c - b * s_, cy + a * s_ + b * c) for a, b in ((-1.3, -0.7), (1.1, -0.7), (1.1, 0.7), (-1.3, 0.7))])
    prisme(f"Contrefort de l'abside {k}", g, Z0, 29.3, "Chapelle")
# Porche à deux niveaux et façade ouest
prisme("Porche", box(-20.2, VC - 6.0, -15.0, VC + 6.0), Z0, 16.5, "Chapelle")
prisme("Porche haut", box(-19.0, VC - 5.0, -15.0, VC + 5.0), 16.5, 19.0, "Chapelle")
for s, cote in ((1, "nord"), (-1, "sud")):
    tour(f"Tourelle {cote}", -14.0, VC + s * 6.2, [(0, Z0), (1.6, Z0), (1.6, 39.5), (0, 39.5)], "Chapelle")
    tour(f"Flèche de la tourelle {cote}", -14.0, VC + s * 6.2, [(0, 39.4), (1.6, 39.4), (0.1, 45.0), (0, 45.0)], "Toits")
# Toit : deux versants (gouttière 30,3, faîtage 40 m), pignon ouest, demi-cône de l'abside
cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(-15.0), 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, "name": "Profil Toit"}},
             {"command": "sketch.line", "params": {"points": [[mm(VC - W - 0.2), mm(28.6)], [mm(VC + W + 0.2), mm(28.6)], [mm(VC), mm(38.9)]], "closed": True}},
             {"command": "sketch.finish", "params": {}},
             {"command": "solid.extrude", "params": {"sketch": "Profil Toit", "distance": mm(CU + 15.0), "name": "Toit", **op("Toits")}}])
tour("Toit de l'abside", CU, VC, [(0, 28.6), (W + 0.2, 28.6), (0, 38.9)], "Toits", angle=180)
# Flèche (Lassus, 1853) : octogone de 2,6 m de rayon au faîtage, pointe à 75,75 m
FU, FV = 2.4, 0.0
octo = lambda r: [(FU + r * math.cos(math.radians(22.5 + 45 * i)), FV + r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
ap = lambda r: r * math.cos(math.radians(22.5))
prisme("Flèche", Polygon(octo(2.6)), 35.0, 75.4, "Fleche", taper=f"-{math.degrees(math.atan((ap(2.6) - ap(0.06)) / 40.4)):.3f} deg")
# Crête dorée du faîtage et ange de l'abside
prisme("Crête", box(-14.5, VC - 0.15, CU, VC + 0.15), 38.6, 39.8, "Or")
cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(CU), mm(VC), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": "Profil Ange"}},
             {"command": "sketch.line", "params": {"points": [[0, mm(38.7)], [mm(0.35), mm(38.7)], [mm(0.4), mm(40.0)], [mm(0.2), mm(41.0)], [0, mm(41.3)]], "closed": True}},
             {"command": "sketch.finish", "params": {}},
             {"command": "solid.revolve", "params": {"sketch": "Profil Ange", "axis": {"origin": [mm(CU), mm(VC), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": "Ange", **op("Or")}}])
noms = ["Chapelle", "Toits", "Fleche", "Or"]
cmds += [{"command": "appearance.assign", "params": {"bodies": ["Chapelle"], "color": "#ddd3bf", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}},
         {"command": "appearance.assign", "params": {"bodies": ["Toits"], "color": "#3f4752", "name": "Ardoise", "pbr": {"metallic": 0.1, "roughness": 0.6, "dielectric_ior": 1.5}}},
         {"command": "appearance.assign", "params": {"bodies": ["Fleche"], "color": "#5a6068", "name": "Plomb", "pbr": {"metallic": 0.3, "roughness": 0.5, "dielectric_ior": 1.5}}},
         {"command": "appearance.assign", "params": {"bodies": ["Or"], "color": "#d4af37", "name": "Plomb doré", "pbr": {"metallic": 0.35, "roughness": 0.35, "dielectric_ior": 1.5}}},
         {"command": "solid.move", "params": {"bodies": noms, "axis": [0, 0, 1], "angle": "-29.34 deg", "origin": [0, 0, 0], "translate": [mm(0.28), mm(-0.29), 0], "name": "Calage"}},
         {"command": "file.export", "params": {"path": f"{T}/sainte-chapelle.glb", "format": "glb", "bodies": noms, "quality": "fine", "overwrite": True}},
         {"command": "save", "params": {"path": f"{T}/sainte-chapelle.sc"}}]
json.dump({"commands": cmds}, open(f"{T}/sc2.json", "w")); print(len(cmds))
