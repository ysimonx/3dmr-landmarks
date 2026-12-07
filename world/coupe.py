"""coupe.py dossier axe(x|y) centre demi_largeur pas a0 a1 : max et médiane du LiDAR le long d'un axe."""
import json, sys, numpy as np
sys.path.insert(0,'.')
from local import vers_local
n, ax = sys.argv[1], sys.argv[2]; c0, w, res, a0, a1 = map(float, sys.argv[3:8])
i = json.load(open(f'{n}/info.json')); L0, B0 = i['ancre']
d = np.load(f'{n}/lidar.npz'); x, y = vers_local(d['lon'], d['lat'], L0, B0); z = d['z']
u, v = (x, y) if ax == 'x' else (y, x)
m = np.abs(v - c0) < w
for a in np.arange(a0, a1, res):
    k = m & (u >= a) & (u < a + res)
    if k.sum() == 0: print(f'{a:7.1f}   -'); continue
    zz = np.sort(z[k])
    print(f'{a:7.1f} n{k.sum():4d} max {zz[-1]:6.2f} p90 {np.percentile(zz,90):6.2f} méd {np.median(zz):6.2f} min {zz[0]:6.2f}')
