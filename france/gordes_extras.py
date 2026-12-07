"""Château de Gordes : ce que les pans ne font pas, dans le repère du bâtiment (prep_toit gordes :
−2,86°, centre (−3,36 ; 1,63)). Tours rondes calées sur les arcs du contour OSM et le bord de leur
tache LiDAR (ouest (−21,9 ; −0,4), nord-est (5,7 ; 3,9), est (22,2 ; ±8,0)) ; terrasse à 18 m et
parapet sur mâchicoulis à 19,8 m (LiDAR : 17,9 au centre, 19-20,7 au bord) ; échauguettes aux angles
du logis (photo Commons) ; deux cheminées (saillies du LiDAR au-dessus des pans). Joint au corps
« Chateau 1 » de gen_modele. Écrit gordes-extras.json."""
import json, sys
from shapely.geometry import Polygon
S = __import__('os').environ.get('WORK', 'work')
T = sys.argv[1]; Z0 = -1.5; CORPS = "Chateau 1"
def mm(x): return round(x * 1000)
cmds = []
def tour(nom, cu, cv, prof):
    cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(cu), mm(cv), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cu), mm(cv), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": nom, "operation": "join", "targets": [CORPS]}}])
def grosse_tour(rw, rt):
    """Fût, deux cordons, encorbellement des mâchicoulis (15,6 → 16,8), parapet jusqu'à 19,8, terrasse à 18."""
    return [(0, Z0), (rw, Z0), (rw, 7.0), (rw + 0.15, 7.0), (rw + 0.15, 7.35), (rw, 7.35), (rw, 12.0), (rw + 0.15, 12.0), (rw + 0.15, 12.35), (rw, 12.35),
            (rw, 15.6), (rt, 16.8), (rt, 19.8), (rt - 0.5, 19.8), (rt - 0.5, 18.0), (0, 18.0)]
tour("Tour ouest", -21.86, -0.37, grosse_tour(3.6, 4.4))
tour("Tour nord-est", 5.71, 3.92, grosse_tour(4.2, 4.8))
for nom, cv in (("Tour est nord", 7.95), ("Tour est sud", -8.03)):
    tour(nom, 22.16, cv, [(0, Z0), (3.3, Z0), (3.3, 13.9), (2.9, 13.9), (2.9, 13.0), (0, 13.0)])
# Échauguettes : aux angles sud-ouest et sud-est du logis haut (pan sud : sa gouttière à 17,9 m)
d = json.load(open(f"{S}/gordes-toits.json"))
p1 = Polygon(d["zones"][0]["polygones"][0])
xs = list(p1.exterior.coords)
so = (-20.7, -9.6)     # angle sud-ouest du logis (LiDAR, contour OSM)
# Le pan sud déborde sur l'aile basse ; le logis haut s'arrête à u ≈ 6,8 (LiDAR : 19 m à u = 6, rien à u = 8)
se = (5.7, -8.0)   # la cour ouverte (u 5,6 à 14,2) borde l'angle
ech = [(0, 15.0), (0.3, 15.0), (1.3, 16.4), (1.3, 19.6), (1.45, 19.9), (1.45, 20.2), (0, 21.2)]
for nom, (cu, cv), (du, dv) in (("Échauguette sud-ouest", so, (-0.7, -0.7)), ("Échauguette sud-est", se, (0.7, -0.7))):
    tour(nom, cu + du, cv + dv, ech)
    print(nom, round(cu + du, 2), round(cv + dv, 2))
# Cheminées
for nom, (u0, u1, v0, v1, h) in (("Cheminée ouest", (-16.5, -14.1, -6.3, -4.3, 22.0)), ("Cheminée est", (-8.9, -7.1, -5.5, -2.3, 21.9))):
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(19.0), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(u0), mm(v0)], [mm(u1), mm(v0)], [mm(u1), mm(v1)], [mm(u0), mm(v1)]], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(h - 19.0), "name": nom, "operation": "join", "targets": [CORPS]}}])
json.dump({"commands": cmds}, open(f"{T}/gordes-extras.json", "w"))
print(len(cmds), "commandes")
