"""Prépare le relevé des toits d'un kit : grille LiDAR (bâti, plus haut point à 0,5 m),
orthophoto IGN à 0,2 m, et les deux redressées dans le repère du bâtiment (u le long
de son axe, v à 90°), avec une grille de 5 m.

    python prep_toit.py <kit> <préfixe> <angle_deg> <cx> <cy> <demi_u> <demi_v>

angle : rotation du bâtiment (sens horaire, en degrés) ; (cx, cy) : son centre dans le
repère du kit (m, X est, Y nord) ; demi_u, demi_v : demi-étendues du cadre local."""
import importlib.util, json, math, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import colorsys

K, PRE = sys.argv[1], sys.argv[2]
ANGLE, CX, CY, DU, DV = (float(x) for x in sys.argv[3:8])
S = __import__('os').environ.get('WORK', 'work')
spec = importlib.util.spec_from_file_location("k", __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign') + '/outils/kit_monument.py')
k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)
kit = json.load(open(f"{K}/kit.json")); g = k.Grille(*kit["grille"])
d = np.load(f"{K}/lidar.npz")
# CLASSES : classes gardées (par défaut le bâti) ; un rempart dont le chemin de ronde est classé sol
# demande aussi 1 et 2, et PLANCHER efface ensuite ce qui reste en dessous (cour, douves)
CLASSES = tuple(int(c) for c in __import__("os").environ.get("CLASSES", "6,17,64,67").split(","))
PLANCHER = __import__("os").environ.get("PLANCHER")
s = np.isin(d["classe"], CLASSES)
L = g.plus_haut(d["est"][s], d["nord"][s], d["haut"][s])
if PLANCHER is not None:
    L = np.where(L < float(PLANCHER), np.nan, L)
cx, cy = g.centres()
x0, y0 = cx[0] - 0.25, cy[0] - 0.25
assert cy[1] > cy[0]
np.save(f"{S}/{PRE}-L.npy", L)
json.dump({"x0": x0, "y0": y0, "angle": ANGLE, "centre": [CX, CY]}, open(f"{S}/{PRE}-repere.json", "w"))

# Orthophoto sur le cadre local tourné (avec marge)
lat0, lon0 = kit["ancre"][1], kit["ancre"][0]
R_ = math.hypot(DU, DV) + 5
mlat = k.M_PAR_DEGRE; mlon = k.M_PAR_DEGRE * math.cos(math.radians(lat0))
bx0, bx1, by0, by1 = CX - R_, CX + R_, CY - R_, CY + R_
sud, nord = lat0 + by0 / mlat, lat0 + by1 / mlat; ouest, est = lon0 + bx0 / mlon, lon0 + bx1 / mlon
OP = float(__import__("os").environ.get("ORTHO_PAS", 0.2))   # au-delà de 2 048 px, le WMS refuse : 0,4 m pour un grand bâtiment
W, Hh = int((bx1 - bx0) / OP), int((by1 - by0) / OP)
url = ("https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ORTHOIMAGERY.ORTHOPHOTOS&STYLES=&CRS=EPSG:4326"
       f"&BBOX={sud},{ouest},{nord},{est}&WIDTH={W}&HEIGHT={Hh}&FORMAT=image/jpeg")
open(f"{S}/{PRE}-ortho.jpg", "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "vue-3d-ign"}), timeout=120).read())
ortho = np.asarray(Image.open(f"{S}/{PRE}-ortho.jpg").convert("RGB"))

t = math.radians(ANGLE); R = 0.2
us = np.arange(-DU, DU, R); vs = np.arange(DV, -DV, -R); U, V = np.meshgrid(us, vs)
X = U * math.cos(t) + V * math.sin(t) + CX; Y = -U * math.sin(t) + V * math.cos(t) + CY
px = np.clip(((X - bx0) / OP).astype(int), 0, ortho.shape[1] - 1); py = np.clip(((by1 - Y) / OP).astype(int), 0, ortho.shape[0] - 1)
li = ((Y - y0) / 0.5).astype(int); lj = ((X - x0) / 0.5).astype(int)
ok = (li >= 0) & (li < L.shape[0]) & (lj >= 0) & (lj < L.shape[1])
H = np.full(U.shape, np.nan, np.float32); H[ok] = L[li[ok], lj[ok]]
np.save(f"{S}/{PRE}-local-H.npy", H)
json.dump({"du": DU, "dv": DV, "pas": R}, open(f"{S}/{PRE}-local.json", "w"))
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
def grille(img):
    dr = ImageDraw.Draw(img)
    for u in range(-int(DU) // 5 * 5, int(DU) + 1, 5):
        x = (u + DU) / R; dr.line([(x, 0), (x, img.height)], fill=(255, 0, 255) if u % 25 == 0 else (255, 255, 0), width=2 if u % 25 == 0 else 1)
        if u % 10 == 0: dr.text((x + 2, 2), str(u), fill=(255, 0, 255), font=f)
    for v in range(-int(DV) // 5 * 5, int(DV) + 1, 5):
        y = (DV - v) / R; dr.line([(0, y), (img.width, y)], fill=(255, 0, 255) if v % 25 == 0 else (255, 255, 0), width=2 if v % 25 == 0 else 1)
        if v % 10 == 0: dr.text((2, y + 2), str(v), fill=(255, 0, 255), font=f)
    return img
grille(Image.fromarray(ortho[py, px])).save(f"{S}/{PRE}-ortho-local.png")
c = np.nan_to_num(H, nan=0)
pal = np.array([colorsys.hsv_to_rgb(h, 0.7, 1) for h in np.linspace(0, 1, 10, endpoint=False)])
rgb = pal[((c // 1) % 10).astype(int)] * 255 * (0.45 + 0.55 * np.clip(c / 45, 0, 1))[..., None]
rgb[np.isnan(H)] = 40
grille(Image.fromarray(rgb.astype(np.uint8))).save(f"{S}/{PRE}-lidar-local.png")
print("ok", U.shape)
