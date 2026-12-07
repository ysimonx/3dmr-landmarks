"""Panthéon : le dôme tourné sur son profil radial relevé au LiDAR HD (médianes par anneau de 0,5 m,
centre (5,02 ; 0,30) du repère prep_toit pantheon) : colonnade r 17,7 jusqu'à 53,5 m, terrasse,
attique r 12,8 jusqu'à 60 m, calotte jusqu'à 73,6 m, lanternon r 3,2 jusqu'à 82,8 m, coupole, croix
à 92,2 m."""
import json, sys
T = sys.argv[1]; Z0 = -3.0; CU, CV = 5.02, 0.30
def mm(x): return round(x * 1000)
prof = [(0, Z0), (17.7, Z0), (17.7, 51.5), (18.0, 51.5), (18.0, 53.6), (12.8, 53.6), (12.8, 60.0), (12.0, 60.5), (11.0, 63.6),
        (10.0, 66.6), (9.0, 68.4), (8.0, 69.8), (7.0, 70.9), (6.0, 71.9), (5.0, 72.7), (4.0, 73.3), (3.2, 73.6), (3.2, 82.8),
        (2.5, 83.2), (1.5, 84.5), (0.8, 87.0), (0.3, 88.5), (0.15, 88.5), (0.15, 92.2), (0, 92.2)]
cmds = [{"command": "sketch.create", "params": {"plane": {"origin": [mm(CU), mm(CV), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": "Profil Dôme"}},
        {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}},
        {"command": "sketch.finish", "params": {}},
        {"command": "solid.revolve", "params": {"sketch": "Profil Dôme", "axis": {"origin": [mm(CU), mm(CV), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": "Dôme", "operation": "new", "body_name": "Dome"}},
        {"command": "appearance.assign", "params": {"bodies": ["Dome"], "color": "#e2d9c6", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}},
        ]  # dôme en pierre, comme le vrai
json.dump({"commands": cmds}, open(f"{T}/pantheon-dome.json", "w")); print(len(cmds))
