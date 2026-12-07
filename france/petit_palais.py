import json, sys
sys.path.insert(0, sys.path[0])
from masses import lot, volume, polygones
from shapely.geometry import Polygon, box
e = json.load(open(__import__('os').environ.get('KITS', 'kits') + '/petit-palais/emprises-mm.json'))
ext = Polygon([(x / 1000, y / 1000) for x, y in e["outer"][0]]).buffer(0)
cour = Polygon([(x / 1000, y / 1000) for x, y in e["inner"][0]]).buffer(0)
ailes = ext.difference(cour)
jardin = cour.buffer(-4.0)
galerie = cour.difference(jardin)
comble = ext.buffer(-3.0).difference(cour.buffer(3.0))
# Pavillons : rectangles lus sur la carte des hauteurs du LiDAR (mailles de 4 m), découpés dans l'emprise.
pavillons = [
    (box(-44, -13, -14, 13), 30.0),    # pavillon d'entrée, sous le dôme
    (box(-40, 49, -18, 63), 29.0),     # angle nord-ouest
    (box(-42, -62, -18, -49), 29.0),   # angle sud-ouest
    (box(32, 22, 46, 38), 29.0),       # pavillon nord-est
    (box(30, -44, 44, -30), 29.0),     # pavillon sud-est
    (box(34, -4, 42, 4), 27.0),        # avant-corps est
]
masses = [(ailes, 0, 21.0), (galerie, 0, 14.0), (jardin, 0, 5.0), (comble, 21.0, 23.5)]
masses += [(ext.intersection(r).difference(cour), 0, h) for r, h in pavillons]
print("volume attendu (m3) :", round(volume(masses), 2))
cmds = lot(masses, "PetitPalais", nom="Masse")
T = sys.argv[1]
json.dump({"commands": [{"command": "new_design", "params": {}}] + cmds}, open(f"{T}/petit-palais-masses.json", "w"))
print(len(cmds), "commandes")
