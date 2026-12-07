"""Colonne de Juillet (1840) : profils relevés au LiDAR HD (rayon et hauteur par tranche de 2 m) :
soubassement circulaire à gradins (r 9,3 m, 3,4 m), piédestal carré tourné de 70,4° (socle 8,3 m
jusqu'à 5,9 m, corps 5,9 m, corniche 6,4 m à 11,45 m, base de la colonne 5,1 m jusqu'à 12,3 m), fût de bronze r 1,9 → 1,7 m de
14 à 38 m, chapiteau, galerie r 3 m à 40,3 m, lanterne jusqu'à 42,6 m, globe, Génie de la Liberté
jusqu'à 49,3 m (sommet du nuage). Repère du kit. Écrit cj.json."""
import json, math, sys

T = sys.argv[1]
# Centre : moyenne des carrés du piédestal et du fût (−0,35, −0,10). Rotation : rectangle minimal
# des points du socle, du corps et de la corniche, 70,1° à 71,2° (70,4° retenu) ; l'emprise OSM,
# ronde, ne la donne pas (93,1° du nord, retenu d'abord à tort).
CX, CY = -0.35, -0.12
ROT = math.radians(70.4)
def mm(x): return round(x * 1000)
cmds = [{"command": "new_design", "params": {}}]
vus = set()
def op(c):
    if c in vus: return {"operation": "join", "targets": [c]}
    vus.add(c); return {"operation": "new", "body_name": c}
def tour(nom, prof, corps):
    cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(CX), mm(CY), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(CX), mm(CY), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": nom, **op(corps)}}])
def carre(nom, demi, z0, z1, corps):
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y = sx * demi, sy * demi
        pts.append([mm(CX + x * math.cos(ROT) - y * math.sin(ROT)), mm(CY + x * math.sin(ROT) + y * math.cos(ROT))])
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": pts, "closed": True}}, {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op(corps)}}])
# Soubassement circulaire à gradins
tour("Soubassement", [(0, -0.5), (9.3, -0.5), (9.3, 2.8), (8.5, 2.8), (8.5, 3.1), (7.4, 3.1), (7.4, 3.4), (0, 3.4)], "Socle")
carre("Socle du piédestal", 4.15, 3.4, 5.9, "Socle")
carre("Piédestal", 2.95, 5.9, 10.6, "Socle")
carre("Corniche du piédestal", 3.2, 10.6, 11.45, "Socle")
carre("Base de la colonne", 2.55, 11.45, 12.3, "Socle")
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Socle"], "color": "#e6e2d8", "name": "Marbre blanc", "pbr": {"metallic": 0, "roughness": 0.6, "dielectric_ior": 1.5}}})
# Colonne de bronze : base, fût légèrement galbé, chapiteau, galerie et balustrade, lanterne, globe
tour("Colonne", [(0, 12.3), (2.4, 12.3), (2.4, 13.0), (2.35, 13.5), (2.35, 14.0), (2.1, 14.5), (1.95, 15.0), (1.9, 20.0), (1.85, 28.0), (1.75, 36.0), (1.7, 38.0),
                 (2.2, 38.8), (2.7, 39.6), (3.05, 39.8), (3.05, 40.3), (2.95, 40.3), (2.95, 41.3), (2.85, 41.3), (2.85, 40.4),
                 (1.5, 40.4), (1.5, 42.6), (1.0, 42.9), (0.6, 43.1), (0, 43.1)], "Colonne")
tour("Globe", [(0, 43.0), (0.25, 43.05), (0.6, 43.3), (0.85, 43.7), (0.9, 44.0), (0.85, 44.3), (0.6, 44.7), (0.25, 44.95), (0, 45.0)], "Colonne")
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Colonne"], "color": "#3d5648", "name": "Bronze patiné", "pbr": {"metallic": 0.35, "roughness": 0.55, "dielectric_ior": 1.5}}})
# Génie de la Liberté : silhouette tournée (jambe, corps, bras levé au flambeau), doré
tour("Génie de la Liberté", [(0, 44.9), (0.25, 44.9), (0.3, 45.6), (0.45, 46.4), (0.5, 47.0), (0.35, 47.6), (0.25, 48.0), (0.12, 48.6), (0.06, 49.3), (0, 49.3)], "Genie")
cmds.append({"command": "appearance.assign", "params": {"bodies": ["Genie"], "color": "#d4af37", "name": "Bronze doré", "pbr": {"metallic": 0.35, "roughness": 0.35, "dielectric_ior": 1.5}}})
cmds += [{"command": "file.export", "params": {"path": f"{T}/colonne-de-juillet.glb", "format": "glb", "bodies": ["Socle", "Colonne", "Genie"], "quality": "fine", "overwrite": True}},
         {"command": "save", "params": {"path": f"{T}/colonne-de-juillet.sc"}}]
json.dump({"commands": cmds}, open(f"{T}/cj.json", "w"))
print(len(cmds), "commandes")
