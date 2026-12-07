"""Église Saint-Firmin de Gordes : le clocher, à la main sur le LiDAR redressé (prep_toit firmin :
−9,1°, centre (−0,2 ; 0,3)) : tour de u 4,0 à 10,7, v 3,2 à 9,7, parapet à 23,6 m ; lanternon carré de
4 m (u 5,2-9,3, v 4,3-8,3) jusqu'à 25,6 m ; pointe à 27,8 m."""
import json, sys
T = sys.argv[1]; Z0 = -4.0
def mm(x): return round(x * 1000)
cmds = []
def prisme(nom, pts, z0, z1, op, **kw):
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in pts], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op, **kw}}])
carre = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
prisme("Clocher", carre(4.0, 10.7, 3.2, 9.7), Z0, 23.6, {"operation": "new", "body_name": "Clocher"})
prisme("Lanternon", carre(5.2, 9.3, 4.3, 8.3), 23.6, 25.6, {"operation": "join", "targets": ["Clocher"]})
prisme("Pointe", carre(6.25, 8.25, 5.3, 7.3), 25.6, 27.8, {"operation": "join", "targets": ["Clocher"]}, taper="-24 deg")
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Clocher"], "color": "#d6ccb6", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
json.dump({"commands": cmds}, open(f"{T}/firmin-clocher.json", "w")); print(len(cmds))
