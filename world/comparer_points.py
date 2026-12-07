"""Écart au point : pour chaque point LiDAR du sursol, la hauteur du dessus du modèle à sa position exacte
(interpolée sur une grille de 0,125 m, bilinéaire, sans maille vide) moins la hauteur du point. Sans biais
de maille sur les faces raides. Usage : python comparer_points.py <kit> <modele.glb>"""
import json, os, sys
import numpy as np
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign') + '/outils')
import kit_monument as km
kit, glb = sys.argv[1], sys.argv[2]
k = json.load(open(os.path.join(kit, "kit.json")))
g = km.Grille(*k["grille"])
P = 0.125
f = km.Grille(g.x0, g.y0, g.x0 + g.nx * g.pas, g.y0 + g.ny * g.pas, P)
tri = km.lire_glb(glb)
tri = np.stack([tri[..., 0], -tri[..., 2], tri[..., 1]], axis=-1)
H = km.dessus(tri, f)
l = np.load(os.path.join(kit, "lidar.npz"))
s = np.isin(l["classe"], km.CLASSES_SURFACE)
x, y, z = l["est"][s], l["nord"][s], l["haut"][s]
fx = (x - f.x0) / P - 0.5; fy = (y - f.y0) / P - 0.5
i = np.floor(fx).astype(int); j = np.floor(fy).astype(int)
ok = (i >= 0) & (j >= 0) & (i < f.nx - 1) & (j < f.ny - 1)
x, y, z, fx, fy, i, j = x[ok], y[ok], z[ok], fx[ok], fy[ok], i[ok], j[ok]
a, b = fx - i, fy - j
q = [H[j, i], H[j, i + 1], H[j + 1, i], H[j + 1, i + 1]]
m = (1 - a) * (1 - b) * q[0] + a * (1 - b) * q[1] + (1 - a) * b * q[2] + a * b * q[3]
bon = ~np.isnan(m) & (z > 3.0)
e = m[bon] - z[bon]
e = e[np.abs(e) < 10]        # hors du modèle (arbres, voisins sous un débord) : écarts de plus de 10 m écartés
print(json.dumps({"points": int(e.size), "ecart_median_m": round(float(np.median(e)), 3),
                  "p10_p90": [round(float(v), 2) for v in np.percentile(e, [10, 90])],
                  "part_a_plus_d_1_m": round(float(np.mean(np.abs(e) > 1)), 3)}))
