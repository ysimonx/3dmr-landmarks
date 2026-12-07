"""Notre-Dame de la Garde : clocher, piédestal, Vierge dorée et dôme, relevés au LiDAR HD dans le
repère prep_toit ndg (angle 41,26°, u le long de la nef, vers l'abside à l'est).
Clocher carré u −26,8..−15,3, v ±5,8 jusqu'à 47 m (parapet 47,8, médianes) ; quatre pinacles
à 51 m (p90 des anneaux r 4–6) ; piédestal r 2,9 jusqu'à 56 m puis r 2,2 jusqu'à 58,5 ; Vierge
(11 m publiés, 58,5 → 69,1 m au nuage). Dôme centré (11,0 ; −0,2) : tambour r 5,3 jusqu'à 40,3,
calotte jusqu'à 45,9, lanternon et croix à 49,7. Assises vertes (pierre de Golfolina) en bandes
alternées avec le calcaire blanc, sur le clocher et le tambour."""
import json, sys
T = sys.argv[1]; Z0 = -1.0
def mm(x): return round(x * 1000)
cmds = []
vus = set()
def op(c):
    if c in vus: return {"operation": "join", "targets": [c]}
    vus.add(c); return {"operation": "new", "body_name": c}
def boite(nom, u0, u1, v0, v1, z0, z1, corps):
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(u0), mm(v0)], [mm(u1), mm(v0)], [mm(u1), mm(v1)], [mm(u0), mm(v1)]], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op(corps)}}])
def tour(nom, cu, cv, prof, corps):
    cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(cu), mm(cv), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cu), mm(cv), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": nom, **op(corps)}}])
# Clocher
U0, U1, VV = -26.8, -15.3, 5.8; CU = (U0 + U1) / 2
boite("Clocher", U0, U1, -VV, VV, Z0, 47.0, "Clocher")
boite("Parapet", U0 + 0.3, U1 - 0.3, -VV + 0.3, VV - 0.3, 47.0, 47.8, "Clocher")
for i, (su, sv) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    tour(f"Pinacle {i + 1}", CU + su * 4.9, sv * 4.9, [(0, 46.9), (0.8, 46.9), (0.8, 50.0), (0.5, 50.4), (0, 51.1)], "Clocher")
TC = (-20.8, 0.05)   # centre du piédestal et de la statue (points > 60 m)
tour("Piédestal", *TC, [(0, 46.9), (3.2, 46.9), (3.2, 47.6), (2.9, 47.6), (2.9, 55.6), (3.1, 55.6), (3.1, 56.1), (2.2, 56.1), (2.2, 58.5), (0, 58.5)], "Clocher")
tour("Vierge", *TC, [(0, 58.4), (1.3, 58.4), (1.5, 60.0), (1.5, 62.0), (1.4, 64.0), (1.25, 66.0), (1.0, 67.2), (0.7, 67.9), (0.75, 68.4),
                     (0.6, 68.9), (0.3, 69.1), (0, 69.1)], "Vierge")
# Dôme
DC = (11.0, -0.2)
tour("Dôme", *DC, [(0, 30.0), (5.3, 30.0), (5.3, 40.3), (5.0, 40.6), (4.5, 41.9), (4.0, 42.9), (3.5, 43.6), (3.0, 44.2), (2.5, 44.7),
                   (2.0, 45.15), (1.5, 45.5), (1.0, 45.8), (0.55, 45.9), (0.55, 48.0), (0.35, 48.3), (0.12, 48.3), (0.12, 49.7), (0, 49.7)], "Dome")
# Assises vertes : bandes de 0,5 m toutes les 2,5 m, 4 cm en saillie
e = 0.04
for k, z in enumerate([14.5 + 2.5 * i for i in range(13)]):
    boite(f"Assise clocher {k + 1}", U0 - e, U1 + e, -VV - e, VV + e, z, z + 0.5, "Assises")
for k, z in enumerate((33.0, 35.5, 38.0)):
    tour(f"Assise tambour {k + 1}", *DC, [(0, z), (5.3 + e, z), (5.3 + e, z + 0.5), (0, z + 0.5)], "Assises")
tour("Assise piédestal", *TC, [(0, 51.0), (2.9 + e, 51.0), (2.9 + e, 51.5), (0, 51.5)], "Assises")
P = lambda m, r: {"metallic": m, "roughness": r, "dielectric_ior": 1.5}
cmds += [{"command": "appearance.assign", "params": {"bodies": ["Clocher", "Dome"], "color": "#e4dccb", "name": "Calcaire de Calissanne", "pbr": P(0, 0.85)}},
         {"command": "appearance.assign", "params": {"bodies": ["Assises"], "color": "#5f7a66", "name": "Pierre verte de Golfolina", "pbr": P(0, 0.85)}},
         {"command": "appearance.assign", "params": {"bodies": ["Vierge"], "color": "#d4af37", "name": "Feuille d'or", "pbr": P(0.6, 0.3)}}]
json.dump({"commands": cmds}, open(f"{T}/ndg-extras.json", "w")); print(len(cmds), "commandes")
