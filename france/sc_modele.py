"""Sacré-Cœur : dômes et campanile tournés d'après leurs profils radiaux mesurés au LiDAR HD
(relevé sans échafaudage : tout ce qui dépasse 70 m est classé bâtiment). Repère de la
basilique (prep_toit sc : angle −94,4°, u vers le nord, v vers l'ouest). Écrit sc-explicite.json."""
import json, math, sys

T = sys.argv[1]
def mm(x): return round(x * 1000)
cmds = [{"command": "new_design", "params": {}}]
vus = set()
def op(corps):
    if corps in vus: return {"operation": "join", "targets": [corps]}
    vus.add(corps); return {"operation": "new", "body_name": corps}
def tour(nom, c, prof, corps="Domes"):
    cx, cy = c
    cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(cx), mm(cy), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cx), mm(cy), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": nom, **op(corps)}}])
# Grand dôme : tambour r 11,6 jusqu'à 57 m, calotte ovoïde jusqu'à 72,7 m, lanterne r 2,5 jusqu'à 82 m, croix à 89 m
tour("Grand dôme", (-11.16, -0.09), [(0, 0), (11.6, 0), (11.6, 57.0), (10.6, 57.6), (10.2, 60.5), (9, 63.7), (8, 66.2), (7, 68.0), (6, 69.5),
                                     (5, 70.6), (4, 71.6), (3, 72.4), (2.5, 72.7), (2.5, 80.0), (1.8, 82.0), (0.9, 84.5), (0.35, 89.0), (0, 89.0)])
# Quatre petits dômes identiques (à 10 cm près) : tambour r 6,6 jusqu'à 33 m, calotte jusqu'à 46,7 m, lanterne jusqu'à 56,4 m
PETIT = [(0, 0), (6.6, 0), (6.6, 33.0), (6.0, 37.4), (5, 40.7), (4, 44.0), (3, 45.7), (2.2, 46.7), (1.4, 47.0), (1.4, 52.0), (0.7, 54.0), (0.2, 56.4), (0, 56.4)]
for k, c in enumerate([(-25.65, -14.59), (-25.69, 14.39), (3.46, -14.60), (3.40, 14.55)], 1):
    tour(f"Petit dôme {k}", c, PETIT)
# Campanile : tour carrée de 12,4 m jusqu'à 68 m, dôme jusqu'à 79,8 m, lanterne jusqu'à 85 m, croix à 90,2 m
cmds += [{"command": "sketch.create", "params": {"plane": "XY", "offset": 0, "name": "Profil campanile"}},
         {"command": "sketch.line", "params": {"points": [[mm(37.3), mm(-6.6)], [mm(49.7), mm(-6.6)], [mm(49.7), mm(6.8)], [mm(37.3), mm(6.8)]], "closed": True}},
         {"command": "sketch.finish", "params": {}},
         {"command": "solid.extrude", "params": {"sketch": "Profil campanile", "distance": mm(68.0), "name": "Campanile", **op("Domes")}}]
tour("Dôme du campanile", (43.26, 0.25), [(0, 60.0), (5.8, 60.0), (5.8, 68.0), (5.3, 72.8), (4, 75.9), (3, 78.4), (2.1, 79.8), (2.1, 85.0), (1.0, 87.5), (0.3, 90.2), (0, 90.2)])
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Domes"], "color": "#efebe2", "name": "Travertin de Château-Landon", "pbr": {"metallic": 0, "roughness": 0.8, "dielectric_ior": 1.5}}})
json.dump({"commands": cmds}, open(f"{T}/sc-explicite.json", "w"))
print(len(cmds), "commandes")
