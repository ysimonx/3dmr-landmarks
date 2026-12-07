"""L'écart de `kit_monument.py comparer` (dessus du modèle au centre de la maille contre point LiDAR le plus
haut de la maille), séparé selon la pente du modèle : mailles plates (pente < 30°) en hauteur, faces raides
(> 60°) ramenées en plan (écart / tan pente). Usage : python comparer_pente.py <kit> <modele.glb>"""
import json, os, sys
import numpy as np
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign') + '/outils')
import kit_monument as km
kit, glb = sys.argv[1], sys.argv[2]
k = json.load(open(os.path.join(kit, "kit.json")))
g = km.Grille(*k["grille"])
tri = km.lire_glb(glb)
tri = np.stack([tri[..., 0], -tri[..., 2], tri[..., 1]], axis=-1)
M = km.dessus(tri, g)
l = np.load(os.path.join(kit, "lidar.npz"))
s = np.isin(l["classe"], km.CLASSES_SURFACE)
L = g.plus_haut(l["est"][s], l["nord"][s], l["haut"][s])
gy, gx = np.gradient(M, g.pas)
pente = np.hypot(gx, gy)
deux = ~np.isnan(M) & ~np.isnan(L) & ~np.isnan(pente)
e = M - L
plat = deux & (pente < np.tan(np.radians(30)))
raide = deux & (pente > np.tan(np.radians(60))) & (pente < 30)
eh = e[raide] / pente[raide]
print(json.dumps({"plates": {"mailles": int(plat.sum()), "ecart_median_m": round(float(np.median(e[plat])), 3)},
                  "raides": {"mailles": int(raide.sum()), "pente_mediane_deg": round(float(np.degrees(np.arctan(np.median(pente[raide])))), 1),
                             "ecart_vertical_median_m": round(float(np.median(e[raide])), 3),
                             "ecart_en_plan_median_m": round(float(np.median(eh)), 3)}}))
