import json, sys, math
sys.path.insert(0, sys.path[0])
from masses import lot, volume, polygones
import shapely
from shapely.geometry import Polygon, box
K = __import__('os').environ.get('KITS', 'kits') + '/petit-palais'
e = json.load(open(f"{K}/emprises-mm.json"))
ext = Polygon([(x / 1000, y / 1000) for x, y in e["outer"][0]]).buffer(0)
cour = Polygon([(x / 1000, y / 1000) for x, y in e["inner"][0]]).buffer(0)
# Hauteurs : médianes du LiDAR HD (mailles de 0,5 m) dans chaque masse, 90e centile pour les faîtes.
GOUTTIERE, COMBLE, JARDIN = 19.5, 22.5, 4.3
pav = [(box(-44, -13, -14, 13), 24.5, None), (box(-40, 49, -18, 63), 24.0, 27.0), (box(-42, -62, -18, -49), 23.6, 27.0),
       (box(32, 22, 46, 38), 23.2, 26.9), (box(30, -44, 44, -30), 24.4, 27.5), (box(34, -4, 42, 4), 23.0, None)]
# La galerie en hémicycle autour de la cour : 5 m de large à 13,6 m (médiane du LiDAR de 0 à 3 m de la cour).
entree = pav[0][0]
galerie = ext.intersection(cour.buffer(5.0)).difference(cour).difference(entree)
masses = [(ext.difference(cour).difference(galerie), 0, GOUTTIERE), (galerie, 0, 13.6), (cour, 0, JARDIN),
          (ext.buffer(-3.0).difference(cour.buffer(8.0)), GOUTTIERE, COMBLE)]
masses += [(ext.intersection(r).difference(cour), 0, h) for r, h, _ in pav]
v = volume(masses)
cmds = lot(masses, "PetitPalais", nom="Masse")
# Toits des pavillons : du rectangle intérieur à la gouttière du pavillon à un rectangle de 35 % au faîte.
for n, (r, h, faite) in enumerate(pav):
    if faite is None:
        continue
    x0, y0, x1, y1 = ext.intersection(r).difference(cour).buffer(-1.5).bounds
    cxx, cyy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k = 0.35
    rect = lambda s: [[round((cxx + sx * s * a / 2) * 1000), round((cyy + sy * s * b / 2) * 1000)] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for nom, z, s in ((f"Toit pavillon {n} bas", h, 1.0), (f"Toit pavillon {n} haut", faite, k)):
        cmds += [{"command": "sketch.create", "params": {"plane": "XY", "offset": round(z * 1000), "name": nom}},
                 {"command": "sketch.line", "params": {"points": rect(s), "closed": True}},
                 {"command": "sketch.finish", "params": {}}]
    cmds.append({"command": "solid.loft", "params": {"sections": [{"sketch": f"Toit pavillon {n} bas"}, {"sketch": f"Toit pavillon {n} haut"}],
                                                      "operation": "join", "targets": ["PetitPalais"], "name": f"Toit pavillon {n}"}})
    A1, A2, Am = a * b, a * b * k * k, a * b * ((1 + k) / 2) ** 2
    v += (faite - h) / 6 * (A1 + A2 + 4 * Am)
# Dôme : tambour de 7 m de rayon jusqu'à 30 m, calotte jusqu'à 37 m, lanterne jusqu'à 38,5 m.
cmds += [{"command": "solid.cylinder", "params": {"name": "Tambour", "radius": 8000, "height": 5500, "base": [-28000, 0, 24500], "operation": "join", "targets": ["PetitPalais"]}},
         {"command": "solid.sphere", "params": {"name": "Dôme", "radius": 7000, "center": [-28000, 0, 30000], "operation": "join", "targets": ["PetitPalais"]}},
         {"command": "solid.cylinder", "params": {"name": "Lanterne", "radius": 1200, "height": 2000, "base": [-28000, 0, 36500], "operation": "join", "targets": ["PetitPalais"]}},
         {"command": "appearance.assign", "params": {"bodies": ["PetitPalais"], "color": "#e2dac6", "name": "Pierre", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}}]
v += math.pi * 64 * 5.5 + 2 / 3 * math.pi * 343 + (math.pi * 1.44 * (38.5 - 36.896) - 0.2365)
print("volume attendu (m3) :", round(v, 2))
json.dump({"commands": [{"command": "new_design", "params": {}}] + cmds}, open(f"{sys.argv[1]}/petit-palais-v3.json", "w"))
