"""Mont-Saint-Michel : pas de LiDAR HD dans la baie (aucune dalle à 7 km). Le relevé se fait sur
le MNS photogrammétrique de l'IGN (ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES.MNS, 0,5 m) et le sol
sur le RGE ALTI, lu comme la vue le lit (kit_monument.fetch_relief). Repère du kit : X est, Y nord,
origine à l'ancre de relation/4491640, au sol du RGE ALTI. Écrit, pour pans_auto et le générateur :
msm-repere.json, msm-local.json, msm-local-H.npy (MNS − sol de l'ancre), msm-sol.npy (RGE ALTI −
sol de l'ancre, même grille), et dans le kit emprises-mm.json (les trois murs d'enceinte) et kit.json."""
import importlib.util, json, math, sys
import numpy as np
S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/mont-saint-michel'
spec = importlib.util.spec_from_file_location("k", __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign') + '/outils/kit_monument.py')
k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)
lat0, lon0 = 48.6360592, -1.5115159
M = k.M_PAR_DEGRE; KX = M * math.cos(math.radians(lat0))
# Grilles lues par msm (MNS et MNT HIGHRES à 0,5 m, ±160 m ; la latitude à 111 200 m/° : bornes en m du kit)
YM = 160 * M / 111200; XM = 160.0
mns = np.load(f"{S}/msm/mns.npy"); n = mns.shape[0]
west, east = lon0 - XM / KX, lon0 + XM / KX
south, north = lat0 - YM / M, lat0 + YM / M
relief = k.fetch_relief(west, south, east, north, taille=322)
ech = k.echantillonneur(relief)
sol0 = ech(lon0, lat0)
print("sol de l'ancre (RGE ALTI)", sol0)
D, P = 70.0, 0.5
us = -D + P / 2 + P * np.arange(int(2 * D / P)); vs = D - P / 2 - P * np.arange(int(2 * D / P))
U, V = np.meshgrid(us, vs)
ii = np.clip(((YM - V) / (2 * YM) * n).astype(int), 0, n - 1); jj = np.clip(((U + XM) / (2 * XM) * n).astype(int), 0, n - 1)
H = (mns[ii, jj] - sol0).astype(np.float32)
sol = np.array([[ech(lon0 + u / KX, lat0 + v / M) for u in us] for v in vs], dtype=np.float32) - sol0
np.save(f"{S}/modeles/msm-local-H.npy", H); np.save(f"{S}/modeles/msm-sol.npy", sol)
json.dump({"x0": -D, "y0": -D, "angle": 0.0, "centre": [0.0, 0.0]}, open(f"{S}/modeles/msm-repere.json", "w"))
json.dump({"du": D, "dv": D, "pas": P}, open(f"{S}/modeles/msm-local.json", "w"))
o = json.load(open(f"{S}/msm/outer.json"))["outer"]
o = sorted(o, key=lambda r: -abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:]))))
json.dump({"outer": o[:2]}, open(f"{K}/emprises-mm.json", "w"))
json.dump({"cle": "relation/4491640", "nom": "Abbaye du Mont-Saint-Michel", "ancre": [lon0, lat0], "sol_m": sol0,
           "source_hauteurs": "MNS photogrammétrique IGN (pas de LiDAR HD dans la baie)"}, open(f"{K}/kit.json", "w"), ensure_ascii=False)
print("H", np.nanmin(H), np.nanmax(H), "sol", sol.min(), sol.max())
