"""Bras sud du transept de Saint-Malo : la détection a laissé des gradins plats (reprises) sur ce
pignon nord-sud ; on les remplace par ses deux versants, relevés sur le LiDAR (faîtage 17,6 m à
u = −15,5 ; gouttières 11,0 m à u = −21,5 et 10,6 m à u = −9 ; de v = −10,6 à −24,4)."""
import json, sys
from shapely.geometry import Polygon, box
S = __import__('os').environ.get('WORK', 'work')
p = f"{S}/stmalo-toits.json"; d = json.load(open(p))
zone = box(-22.0, -24.6, -8.6, -10.6)
garde = [z for z in d["zones"] if not zone.contains(Polygon(z["polygones"][0]).representative_point())]
print(len(d["zones"]) - len(garde), "zones remplacées")
ouest = box(-21.8, -24.4, -15.5, -10.6); est = box(-15.5, -24.4, -8.8, -10.6)
for nom, g, plan in (("Transept sud ouest", ouest, [1.1, 0.0, 34.65]), ("Transept sud est", est, [-1.077, 0.0, 0.906])):
    garde.append({"nom": nom, "plan": plan, "polygones": [[list(q) for q in g.exterior.coords]], "trous": [[]]})
json.dump({"zones": garde}, open(p, "w"))
