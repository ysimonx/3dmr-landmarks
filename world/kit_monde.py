"""Kit de comparaison (kit.json + lidar.npz) au format d'outils/kit_monument.py, pour un LiDAR hors IGN.

    python kit_monde.py lidar.npz rel.json lon0 lat0 z0 dossier [classes_bati=1,6]

lidar.npz : lon, lat, z, classe (ASPRS). Les classes `classes_bati` deviennent 6 (bâti) pour la
comparaison ; 2, 17 gardées ; le reste écarté.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
from shapely.geometry import Polygon
from vue3d.modeles3d import emprises
from local import vers_local
src, rel, lon0, lat0, z0, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
bati = [int(x) for x in (sys.argv[7] if len(sys.argv) > 7 else "1,6").split(",")]
os.makedirs(out, exist_ok=True)
d = np.load(src)
x, y = vers_local(d['lon'], d['lat'], lon0, lat0)
c = d['classe'].copy(); c[np.isin(c, bati)] = 6
garde = np.isin(c, (2, 6, 17))
np.savez_compressed(f"{out}/lidar.npz", est=x[garde].astype('f4'), nord=y[garde].astype('f4'),
                    haut=(d['z'][garde] - z0).astype('f4'), classe=c[garde])
e = json.load(open(rel)); polys = emprises(e)
emp = []
for p in polys:
    X, Y = vers_local(np.array(p.exterior.xy[0]), np.array(p.exterior.xy[1]), lon0, lat0)
    emp.append([[float(a), float(b)] for a, b in zip(X, Y)])
allx = np.concatenate([np.array(q)[:, 0] for q in emp]); ally = np.concatenate([np.array(q)[:, 1] for q in emp])
m = 20.0
kit = {"cle": f"{e['type']}/{e['id']}", "nom": (e.get('tags') or {}).get('name'), "ancre": [lon0, lat0], "sol_m": z0,
       "grille": [float(allx.min() - m), float(ally.min() - m), float(allx.max() + m), float(ally.max() + m), 0.5],
       "emprise_osm": emp}
json.dump(kit, open(f"{out}/kit.json", "w"), ensure_ascii=False, indent=1)
print("kit", out, int(garde.sum()), "points")
