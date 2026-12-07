"""Fontaine de la Rotonde, Aix-en-Provence (1860) : relevée au LiDAR HD (profil radial autour du centre
des points hauts (−0,27 ; −0,20) du repère du kit), forme d'après les photos de Commons et Panoramax.
Le RGE ALTI porte une bosse de 1,8 m sous la fontaine (l'ancre est à 186,10 m, la rue à 184,30) : on
modélise dans le repère du kit, rue à S = −1,8 m, et le modèle descend jusqu'à la rue.
Hauteurs au-dessus de la rue (LiDAR) : grand bassin, eau à −0,22, margelle r 15,1–15,9 à +0,55 ;
gradins r 10,2 → 8,9 (+0,25, +0,5, +0,75) ; mur du bassin intermédiaire r 7,6 → 7,0 à +1,94 (médiane) ;
eau intermédiaire à +1,6 ; six groupes de lions tous les 60° (38° + 60k), socles r 8,3–10,6, sommet
+2,1 ; vasque r 4,2, bord à +6,6 ; piédestal ; trois statues (la Justice, l'Agriculture, les
Beaux-Arts) jusqu'à +11,9."""
import json, math, sys
T = sys.argv[1]; S = -1.8; B = S - 0.6; CX, CY = -0.27, -0.20
def mm(x): return round(x * 1000)
cmds, vus = [{"command": "new_design", "params": {}}], set()
def op(c):
    if c in vus: return {"operation": "join", "targets": [c]}
    vus.add(c); return {"operation": "new", "body_name": c}
def esq(nom, plan, boucles):
    cmds.append({"command": "sketch.create", "params": {"plane": plan, "name": f"Profil {nom}"}})
    for b in boucles: cmds.append({"command": "sketch.line", "params": {"points": [[mm(p), mm(q)] for p, q in b], "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
def tour(nom, cx, cy, prof, corps, angle=360, xd=(1, 0, 0)):
    esq(nom, {"origin": [mm(cx), mm(cy), 0], "x_dir": list(xd), "y_dir": [0, 0, 1]}, [prof])
    cmds.append({"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cx), mm(cy), 0], "dir": [0, 0, 1]},
                                                         "angle": f"{angle} deg", "name": nom, **op(corps)}})
def h(x): return S + x          # hauteur au-dessus de la rue → repère du kit
# Niveaux d'eau relevés pour passer au-dessus de la bosse du RGE ALTI, que la vue dessine en sol :
# −1,3 à −1,6 m à 10 m du centre, −0,6 à 0 m à moins de 5 m (grille du RGE ALTI au pas de 5 m).
# Grand bassin : +0,62 au-dessus de la rue (LiDAR −0,22), margelle à +0,76 (LiDAR +0,55 à +0,65),
# gradins remontés de 0,45 m ; bassin intermédiaire à +1,88 (LiDAR +1,6), mur à +2,0 (LiDAR +1,94).
# À +0,52 la bosse affleurait encore entre 10 et 12 m du centre (RGE ALTI jusqu'à +1,08).
EAU1, EAU2 = 0.62, 1.88
# Grand bassin : margelle arrondie, eau
tour("Margelle", CX, CY, [(15.1, B), (15.95, B), (15.95, h(0.55)), (15.85, h(0.7)), (15.6, h(0.76)), (15.3, h(0.72)), (15.1, h(0.66))], "Fontaine")
tour("Eau du grand bassin", CX, CY, [(0, B), (15.1, B), (15.1, h(EAU1)), (0, h(EAU1))], "Eau")
# Gradins, palier, mur et couronnement du bassin intermédiaire
tour("Gradins", CX, CY, [(7.0, B), (10.2, B), (10.2, h(0.7)), (9.55, h(0.7)), (9.55, h(0.95)), (8.9, h(0.95)), (8.9, h(1.2)), (7.75, h(1.2)),
                          (7.75, h(1.8)), (7.85, h(1.83)), (7.85, h(2.0)), (6.95, h(2.0)), (6.95, h(EAU2)), (7.0, h(EAU2))], "Fontaine")
tour("Eau du bassin intermédiaire", CX, CY, [(0, B), (7.0, B), (7.0, h(EAU2)), (0, h(EAU2))], "Eau")
# Socle central, fût, vasque
tour("Socle central", CX, CY, [(0, B), (3.4, B), (3.4, h(2.0)), (3.2, h(2.15)), (2.0, h(2.15)), (1.8, h(2.6)), (1.65, h(3.6)), (1.45, h(4.4)),
                                (1.3, h(4.9)), (0, h(4.9))], "Fontaine")
dessous = [(1.3, h(4.75)), (2.0, h(5.0)), (2.8, h(5.35)), (3.4, h(5.7)), (3.8, h(6.0)), (4.1, h(6.25))]
tour("Vasque", CX, CY, dessous + [(4.25, h(6.3)), (4.25, h(6.62)), (4.1, h(6.72)), (3.85, h(6.72)), (3.85, h(6.5)), (0, h(6.5)), (0, h(4.75))], "Vasque")
for j in range(24):      # godrons du dessous de la vasque
    a = 2 * math.pi * j / 24
    dehors = [(r + 0.12 * (1 if 0 < k < len(dessous) - 1 else 0.3), z - 0.08) for k, (r, z) in enumerate(dessous)]
    dedans = [(r - 0.03, z + 0.03) for r, z in dessous]
    tour(f"Godron {j + 1}", CX, CY, dehors + dedans[::-1], "Vasque", angle=7, xd=(round(math.cos(a), 6), round(math.sin(a), 6), 0))
tour("Eau de la vasque", CX, CY, [(0, h(6.5)), (3.85, h(6.5)), (3.85, h(6.6)), (0, h(6.6))], "Eau")
# Piédestal des statues
tour("Piédestal", CX, CY, [(0, h(6.5)), (1.55, h(6.5)), (1.55, h(6.95)), (1.25, h(7.1)), (1.2, h(8.25)), (1.45, h(8.35)), (1.45, h(8.6)), (0, h(8.6))], "Fontaine")
# Trois statues dos à dos (une vers le cours Mirabeau, à l'est, puis tous les 120°)
fig = [(0, 0), (0.6, 0), (0.58, 0.6), (0.5, 1.4), (0.47, 2.0), (0.52, 2.45), (0.42, 2.75), (0.17, 2.85), (0.17, 2.95), (0.23, 3.05),
       (0.23, 3.3), (0.12, 3.4), (0, 3.42)]
for j, a in enumerate((0, 120, 240)):
    ar = math.radians(a)
    tour(f"Statue {j + 1}", CX + 0.5 * math.cos(ar), CY + 0.5 * math.sin(ar), [(r, h(8.55) + z) for r, z in fig], "Statues")
# Cygnes et amours sur les dauphins autour du socle central
for j in range(8):
    a = 2 * math.pi * (j + 0.5) / 8
    tour(f"Cygne {j + 1}", CX + 2.75 * math.cos(a), CY + 2.75 * math.sin(a),
         [(0, h(2.1)), (0.5, h(2.1)), (0.55, h(2.5)), (0.4, h(2.9)), (0.18, h(3.1)), (0.2, h(3.4)), (0.1, h(3.55)), (0, h(3.55))], "Bronze")
# Six groupes de lions sur leurs socles
lion = [(8.55, 0.95), (10.45, 0.95), (10.45, 1.15), (10.1, 1.15), (10.05, 1.55), (10.3, 1.75), (10.3, 1.95), (10.05, 2.1), (9.7, 2.05),
        (9.45, 1.75), (8.85, 1.6), (8.6, 1.4)]
for k in range(6):
    a = math.radians(38 + 60 * k); u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    P = lambda s, t: (CX + s * u[0] + t * v[0], CY + s * u[1] + t * v[1])
    esq(f"Socle lions {k + 1}", "XY", [[P(8.3, -1.25), P(10.65, -1.25), P(10.65, 1.25), P(8.3, 1.25)]])
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil Socle lions {k + 1}", "distance": mm(h(0.95) - B), "start_offset": mm(B),
                                                         "name": f"Socle lions {k + 1}", **op("Fontaine")}})
    for i, t in enumerate((-0.55, 0.55)):
        o = P(0, t)
        esq(f"Lion {k + 1}{'ab'[i]}", {"origin": [mm(o[0]), mm(o[1]), 0], "x_dir": [round(u[0], 6), round(u[1], 6), 0], "y_dir": [0, 0, 1]},
            [[(s, h(z)) for s, z in lion]])
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil Lion {k + 1}{'ab'[i]}", "direction": "symmetric", "distance": 700,
                                                             "name": f"Lion {k + 1}{'ab'[i]}", **op("Bronze")}})
Pb = lambda m, r: {"metallic": m, "roughness": r, "dielectric_ior": 1.5}
cmds += [{"command": "appearance.assign", "params": {"bodies": ["Fontaine"], "color": "#cdbfa3", "name": "Pierre de Calissanne", "pbr": Pb(0, 0.85)}},
         {"command": "appearance.assign", "params": {"bodies": ["Vasque"], "color": "#a49880", "name": "Pierre patinée", "pbr": Pb(0, 0.85)}},
         {"command": "appearance.assign", "params": {"bodies": ["Statues"], "color": "#ebe7de", "name": "Marbre blanc", "pbr": Pb(0, 0.6)}},
         {"command": "appearance.assign", "params": {"bodies": ["Bronze"], "color": "#6b675d", "name": "Pierre sombre et bronze", "pbr": Pb(0.2, 0.6)}},
         {"command": "appearance.assign", "params": {"bodies": ["Eau"], "color": "#6fa9b3", "name": "Eau", "pbr": Pb(0, 0.15)}}]
corps = ["Fontaine", "Vasque", "Statues", "Bronze", "Eau"]
cmds += [{"command": "file.export", "params": {"path": f"{T}/fontaine-rotonde.glb", "format": "glb", "bodies": corps, "quality": "fine", "overwrite": True}},
         {"command": "save", "params": {"path": f"{T}/fontaine-rotonde.sc"}}]
json.dump({"commands": cmds}, open(f"{T}/rotonde.json", "w")); print(len(cmds), "commandes")
