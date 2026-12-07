"""Points d'un nuage EPT (USGS 3DEP sur AWS, EPSG:3857) dans une emprise en degrés.

    python ept.py <ept.json> ouest sud est nord profondeur sortie.npz

Écrit lon, lat, z (unités verticales du relevé), classe. Profondeur : la résolution
d'un nœud est (côté du cube / span) / 2^d, en mètres de Mercator.
"""
import io, json, math, sys
from concurrent.futures import ThreadPoolExecutor

import laspy
import numpy as np
import requests

R = 6378137.0
URL, O, S, E, N, DMAX, SORTIE = sys.argv[1], *map(float, sys.argv[2:6]), int(sys.argv[6]), sys.argv[7]
BASE = URL.rsplit("/", 1)[0]
ses = requests.Session()

def merc(lon, lat):
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))

x0, y0 = merc(O, S); x1, y1 = merc(E, N)
ept = ses.get(URL, timeout=60).json()
b = ept["bounds"]

def boite(d, x, y, z):
    c = (b[3] - b[0]) / 2 ** d
    return b[0] + x * c, b[1] + y * c, b[0] + (x + 1) * c, b[1] + (y + 1) * c

def coupe(d, x, y, z):
    a, bb, c, dd = boite(d, x, y, z)
    return not (c < x0 or a > x1 or dd < y0 or bb > y1)

hier = {}
def lire_hier(cle):
    h = ses.get(f"{BASE}/ept-hierarchy/{cle}.json", timeout=60).json()
    hier.update(h)
    for k, v in h.items():
        if v == -1 and k != cle:
            d, x, y, z = map(int, k.split("-"))
            if d <= DMAX and coupe(d, x, y, z):
                lire_hier(k)
lire_hier("0-0-0-0")
cles = [k for k, v in hier.items() if v > 0 and int(k.split("-")[0]) <= DMAX and coupe(*map(int, k.split("-")))]
print(len(cles), "nœuds,", sum(hier[k] for k in cles), "points avant filtre", file=sys.stderr)

def lire(k):
    for essai in range(5):
        try:
            r = ses.get(f"{BASE}/ept-data/{k}.laz", timeout=120); r.raise_for_status()
            las = laspy.read(io.BytesIO(r.content))
            x, y = np.asarray(las.x), np.asarray(las.y)
            m = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
            return x[m], y[m], np.asarray(las.z)[m], np.asarray(las.classification)[m]
        except Exception as e:
            err = e
    raise err

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(lire, cles))
x = np.concatenate([r[0] for r in res]); y = np.concatenate([r[1] for r in res])
z = np.concatenate([r[2] for r in res]); c = np.concatenate([r[3] for r in res])
lon = np.degrees(x / R); lat = np.degrees(2 * np.arctan(np.exp(y / R)) - math.pi / 2)
np.savez_compressed(SORTIE, lon=lon, lat=lat, z=z.astype(np.float32), classe=c.astype(np.uint8))
print(len(x), "points gardés", np.bincount(c), file=sys.stderr)
