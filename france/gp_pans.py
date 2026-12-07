"""Pans de toit plans du Grand Palais (hors verrière), détectés sur le LiDAR dans le
repère du bâtiment : RANSAC répété, chaque pan = la plus grande composante connexe de
points à moins de TOL d'un plan. Écrit gp-pans.json et gp-pans.png."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity
from PIL import Image, ImageDraw, ImageFont

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/grand-palais'
ANGLE, C = 4.35, (12.95, -1.03)
TOL = 0.25          # m : écart au plan d'un point du pan
AIRE_MIN = 25.0     # m² : un pan plus petit est laissé au socle
PAS = 0.5
rng = np.random.default_rng(1)

def vers_local(g):
    return affinity.rotate(affinity.translate(g, -C[0], -C[1]), ANGLE, origin=(0, 0))

e = json.load(open(f"{K}/emprises-mm.json"))
ext = vers_local(Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0))
# Grille locale à 0,5 m, hauteur la plus haute du bâti (déjà calculée sur la grille du kit).
L = np.load(f"{S}/gp-L.npy"); x0, y0 = -102.61236643089644, -135.54764684872117
t = math.radians(ANGLE)
us = np.arange(-95, 85, PAS) + PAS / 2; vs = np.arange(-125, 125, PAS) + PAS / 2
U, V = np.meshgrid(us, vs)
X = U * math.cos(t) + V * math.sin(t) + C[0]; Y = -U * math.sin(t) + V * math.cos(t) + C[1]
li = ((Y - y0) / 0.5).astype(int); lj = ((X - x0) / 0.5).astype(int)
ok = (li >= 0) & (li < L.shape[0]) & (lj >= 0) & (lj < L.shape[1])
Hb = np.full(U.shape, np.nan); Hb[ok] = L[li[ok], lj[ok]]
# Médiane 3 × 3 (1,5 m) : les trous du verre et les points isolés.
P = np.pad(Hb, 1, constant_values=np.nan)
with np.errstate(all="ignore"):
    H = np.nanmedian(np.stack([P[1 + a:P.shape[0] - 1 + a, 1 + b:P.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]), axis=0)

# Ce que porte la verrière (le même plan que grand_palais.py), et l'emprise.
sys.argv = [sys.argv[0], "/tmp"]
exec(open(f"{S}/grand_palais_verre_plan.py").read())   # définit plan_verre
dedans = shapely.contains_xy(ext.buffer(-0.25), U, V) & ~shapely.contains_xy(plan_verre.buffer(0.75), U, V) & ~np.isnan(H)
libres = dedans.copy()

def composantes(m):
    """Étiquettes 4-connexes d'un masque booléen (union-find simple, numpy)."""
    lab = np.zeros(m.shape, int); n = 0
    pile = []
    for i, j in zip(*np.nonzero(m)):
        if lab[i, j]:
            continue
        n += 1; lab[i, j] = n; pile.append((i, j))
        while pile:
            a, b = pile.pop()
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < m.shape[0] and 0 <= d < m.shape[1] and m[c, d] and not lab[c, d]:
                    lab[c, d] = n; pile.append((c, d))
    return lab, n

pans = []
for it in range(200):
    idx = np.flatnonzero(libres)
    if idx.size * PAS * PAS < AIRE_MIN:
        break
    u, v, h = U.flat[idx], V.flat[idx], H.flat[idx]
    meilleur = None
    for _ in range(600):
        # trois points voisins (à moins de 6 m) : des plans locaux, pas des plans qui traversent le bâtiment
        k0 = rng.integers(idx.size)
        pres = np.flatnonzero((np.abs(u - u[k0]) < 6) & (np.abs(v - v[k0]) < 6))
        if pres.size < 20:
            continue
        k = np.r_[k0, rng.choice(pres, 2, replace=False)]
        if np.hypot(u[k[0]] - u[k[1:]], v[k[0]] - v[k[1:]]).min() < 1.5:
            continue
        A = np.c_[u[k], v[k], np.ones(3)]
        try:
            a, b, c = np.linalg.solve(A, h[k])
        except np.linalg.LinAlgError:
            continue
        if math.hypot(a, b) > 1.2:    # plus de 50° : un mur, pas un toit
            continue
        inl = np.abs(a * u + b * v + c - h) < TOL
        n = inl.sum()
        if meilleur is None or n > meilleur[0]:
            meilleur = (n, a, b, c, inl)
    if meilleur is None:
        break
    _, a, b, c, inl = meilleur
    m = np.zeros(U.shape, bool); m.flat[idx[inl]] = True
    lab, n = composantes(m)
    tailles = np.bincount(lab.ravel())[1:]
    if not tailles.size:
        break
    g = 1 + int(np.argmax(tailles))
    seg = lab == g
    if seg.sum() * PAS * PAS < AIRE_MIN:
        # le meilleur plan n'a plus de morceau assez grand : on retire ses points du jeu
        libres.flat[idx[inl]] = False
        continue
    # Plan refait aux moindres carrés sur le pan, puis le pan reprend les points à TOL de ce plan
    su, sv, sh = U[seg], V[seg], H[seg]
    a, b, c = np.linalg.lstsq(np.c_[su, sv, np.ones(su.size)], sh, rcond=None)[0]
    m2 = libres & (np.abs(a * U + b * V + c - H) < TOL)
    lab, n = composantes(m2)
    g = np.bincount(lab[seg]).argmax()
    seg = lab == g
    libres &= ~seg
    pans.append((seg, (a, b, c)))

print(len(pans), "pans ;", round(sum(s.sum() for s, _ in pans) * PAS * PAS), "m² sur", round(dedans.sum() * PAS * PAS), "m² de toit hors verrière")
# Polygones des pans
sortie = []
for k, (seg, (a, b, c)) in enumerate(pans):
    ii, jj = np.nonzero(seg)
    g = shapely.union_all([box(us[j] - PAS / 2, vs[i] - PAS / 2, us[j] + PAS / 2, vs[i] + PAS / 2) for i, j in zip(ii, jj)])
    g = g.buffer(0.75, join_style="mitre").buffer(-1.5, join_style="mitre").buffer(0.75, join_style="mitre").simplify(0.4)
    ps = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area >= AIRE_MIN]
    for p in ps:
        sortie.append({"plan": [a, b, c], "pente_deg": math.degrees(math.atan(math.hypot(a, b))),
                       "aire": p.area, "anneau": [list(q) for q in p.exterior.coords],
                       "trous": [[list(q) for q in r.coords] for r in p.interiors]})
json.dump(sortie, open(f"{S}/gp-pans.json", "w"))
print(len(sortie), "polygones gardés")
for s in sorted(sortie, key=lambda s: -s["aire"])[:60]:
    p = Polygon(s["anneau"])
    print(f"  {s['aire']:6.0f} m²  pente {s['pente_deg']:4.1f}°  centre ({p.centroid.x:6.1f}, {p.centroid.y:6.1f})  z au centre {s['plan'][0]*p.centroid.x + s['plan'][1]*p.centroid.y + s['plan'][2]:5.1f}")

# Carte : couleur par pan, sur l'orthophoto redressée
img = Image.open(f"{S}/gp-ortho-local.png").convert("RGB")
d = ImageDraw.Draw(img, "RGBA")
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 11)
R = 0.2
for k, s in enumerate(sortie):
    col = tuple(int(x) for x in rng.integers(40, 255, 3)) + (120,)
    pts = [((x + 95) / R, (125 - y) / R) for x, y in s["anneau"]]
    d.polygon(pts, fill=col, outline=(0, 0, 0, 255))
    p = Polygon(s["anneau"]).representative_point()
    zc = s["plan"][0] * p.x + s["plan"][1] * p.y + s["plan"][2]
    d.text(((p.x + 95) / R - 10, (125 - p.y) / R - 5), f"{zc:.1f}", fill=(0, 0, 0, 255), font=f)
img.save(f"{S}/gp-pans.png")
