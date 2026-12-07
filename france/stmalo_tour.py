"""Cathédrale Saint-Vincent de Saint-Malo : tour de la croisée et flèche (rebâties après 1944), dans le
repère de prep_toit stmalo (1,5°, centre (3,4 ; 0)). LiDAR : tour de u −3,5 à +7, v −5,5 à +5,5,
plate-forme à 36 m, parapet à 38 m ; flèche vue à 44 m (r ≈ 3,3) et 51,5 m sur sa face est.
Flèche octogonale de 4 m de rayon à 38,5 m, pointe à 54 m, croix au-dessus."""
import json, math, sys
T = sys.argv[1]; Z0 = -5.0   # sol LiDAR jusqu'à −4,4 m côté ouest
def mm(x): return round(x * 1000)
TU, TV = 1.75, 0.0
cmds = []
def prisme(nom, pts, z0, z1, corps, op, **kw):
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in pts], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op, **kw}}])
carre = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
prisme("Tour", carre(-3.5, 7.0, -5.5, 5.5), Z0, 36.0, "Tour", {"operation": "new", "body_name": "Tour"})
anneau_ext, anneau_int = carre(-3.5, 7.0, -5.5, 5.5), carre(-3.1, 6.6, -5.1, 5.1)
cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(36.0), "name": "Profil Parapet"}},
             {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in anneau_ext], "closed": True}},
             {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in anneau_int], "closed": True}},
             {"command": "sketch.finish", "params": {}},
             {"command": "solid.extrude", "params": {"sketch": "Profil Parapet", "distance": mm(2.0), "name": "Parapet", "operation": "join", "targets": ["Tour"]}}])
octo = lambda r: [(TU + r * math.cos(math.radians(22.5 + 45 * i)), TV + r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
ap = lambda r: r * math.cos(math.radians(22.5))
prisme("Flèche", octo(4.0), 36.0, 54.0, "Fleche", {"operation": "new", "body_name": "Fleche"},
       taper=f"-{math.degrees(math.atan((ap(4.0) - ap(0.15)) / 18.0)):.3f} deg")
prisme("Croix", carre(TU - 0.12, TU + 0.12, TV - 0.12, TV + 0.12), 53.5, 56.0, "Fleche", {"operation": "join", "targets": ["Fleche"]})
prisme("Croisillon", carre(TU - 0.12, TU + 0.12, TV - 0.7, TV + 0.7), 55.0, 55.25, "Fleche", {"operation": "join", "targets": ["Fleche"]})
cmds += [{"command": "appearance.assign", "params": {"bodies": ["Tour"], "color": "#c9c2b4", "name": "Granit", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}},
         {"command": "appearance.assign", "params": {"bodies": ["Fleche"], "color": "#8f8a80", "name": "Flèche", "pbr": {"metallic": 0, "roughness": 0.8, "dielectric_ior": 1.5}}}]
json.dump({"commands": cmds}, open(f"{T}/stmalo-tour.json", "w")); print(len(cmds))
