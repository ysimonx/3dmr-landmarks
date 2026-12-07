"""Pyramide de Khéops (Gizeh), d'après les cotes publiées et l'emprise OSM way/4420397 (sans LiDAR libre).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (31.1342125, 29.9791687)
au niveau de la base.
- Emprise OSM : côtés de 224,1 à 228,4 m, caps −0,16° et −0,43° (la pyramide est à −0,05° du nord) ;
  centre des quatre coins (+0,1 ; −0,7) par rapport à l'ancre.
- Base du noyau : 227 m (le parement de 230,33 m a disparu ; moyenne OSM 226,6 m).
- Hauteur actuelle 138,5 m (publiée ; OSM 138,8), pente du parement 51,84° (seked de 5 1/2 palmes) :
  plate-forme sommitale de 10 m, comme mesurée.
- 203 assises, plus hautes en bas (≈ 1 m) qu'en haut (≈ 0,5 m), en gradins ; deux profils en escalier
  croisés puis intersectés donnent les quatre faces.
- Mât de Gill (1874) au sommet, marquant la hauteur d'origine (146,6 m).
- Entrée d'origine sur la face nord, à 17 m de haut, 7,3 m à l'est de l'axe ; trou d'Al-Ma'mun 7 m sous elle.
"""
import json, math, sys
import numpy as np

T = sys.argv[1]
CX, CY = 0.1, -0.7
H, K = 138.5, math.tan(math.radians(51.84))
A0 = 227.0 / 2 + 0.3
N = 203
h = np.linspace(1.0, 0.45, N); h *= H / h.sum()
z = np.concatenate([[0.0], np.cumsum(h)])
a = A0 - z[1:] / K                      # demi-largeur de chaque assise
print('plate-forme', round(2 * a[-1], 2), 'm ; première assise', round(h[0], 2), file=sys.stderr)
def mm(x): return round(float(x) * 1000)
droite = [(a[0], -1.5)]
for i in range(N):
    droite.append((a[i], z[i + 1]))
    if i + 1 < N: droite.append((a[i + 1], z[i + 1]))
profil = droite + [(-x, y) for x, y in droite[::-1]]
L = []
def esq(nom, plan, boucles):
    L.append({"command": "sketch.create", "params": {"plane": plan, "name": nom}})
    for b in boucles: L.append({"command": "sketch.line", "params": {"points": [[mm(p), mm(q)] for p, q in b], "closed": True}})
    L.append({"command": "sketch.finish", "params": {}})
# profil est-ouest (coordonnées x, z), extrudé de part et d'autre le long du nord
esq("Profil EO", {"origin": [mm(CX), mm(CY), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, [profil])
L.append({"command": "solid.extrude", "params": {"sketch": "Profil EO", "direction": "symmetric", "distance": mm(2 * A0 + 4),
                                                 "name": "Assises EO", "operation": "new", "body_name": "Pyramide"}})
esq("Profil NS", {"origin": [mm(CX), mm(CY), 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, [profil])
L.append({"command": "solid.extrude", "params": {"sketch": "Profil NS", "direction": "symmetric", "distance": mm(2 * A0 + 4),
                                                 "name": "Assises NS", "operation": "intersect", "targets": ["Pyramide"]}})
# entrées de la face nord : l'entrée d'origine (chevrons) et le trou d'Al-Ma'mun, en creux de 6 m
def creux(nom, xc, z0, z1, demi):
    yf = A0 - z1 / K
    esq(nom, "XY", [[(CX + xc - demi, CY + yf - 6), (CX + xc + demi, CY + yf - 6), (CX + xc + demi, CY + A0 + 2), (CX + xc - demi, CY + A0 + 2)]])
    L.append({"command": "solid.extrude", "params": {"sketch": nom, "distance": mm(z1 - z0), "start_offset": mm(z0),
                                                     "name": nom, "operation": "cut", "targets": ["Pyramide"]}})
creux("Entrée", 7.3, 16.0, 21.5, 2.4)          # entrée d'origine, 7,3 m à l'est de l'axe
creux("Trou d'Al-Ma'mun", 5.0, 6.5, 9.5, 1.5)  # sous elle, un peu plus près de l'axe (entrée des visiteurs)
# mât de Gill
esq("Mât", "XY", [[(CX - 0.15, CY - 0.15), (CX + 0.15, CY - 0.15), (CX + 0.15, CY + 0.15), (CX - 0.15, CY + 0.15)]])
L.append({"command": "solid.extrude", "params": {"sketch": "Mât", "distance": mm(146.6 - H + 0.5), "start_offset": mm(H - 0.5),
                                                 "name": "Mât de Gill", "operation": "new", "body_name": "Mât"}})
Pb = lambda m, r: {"metallic": m, "roughness": r, "dielectric_ior": 1.5}
L += [{"command": "appearance.assign", "params": {"bodies": ["Pyramide"], "color": "#c9ae80", "name": "Calcaire", "pbr": Pb(0, 0.95)}},
      {"command": "appearance.assign", "params": {"bodies": ["Mât"], "color": "#6b6b66", "name": "Métal", "pbr": Pb(0.6, 0.5)}}]
json.dump({"commands": L}, open(f"{T}/kh.json", "w"))
print(len(L), "commandes", file=sys.stderr)
