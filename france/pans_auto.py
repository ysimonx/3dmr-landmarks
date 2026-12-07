"""Pans de toit plans détectés sur le LiDAR redressé (prep_toit.py), complétés pour
couvrir toute l'emprise : chaque maille non prise va au pan voisin dont le plan
l'explique le mieux. Écrit <préfixe>-toits.json (zones, plans) et <préfixe>-toits-ecarts.png.

    python pans_auto.py <préfixe> <kit> <exclusions.json>

exclusions.json : {"disques": [[cx, cy, r], ...], "polygones": [[[x, y], ...], ...]} en
mètres du repère local : ce que d'autres solides portent (dômes, cour...)."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity
from PIL import Image, ImageDraw, ImageFont

S = __import__('os').environ.get('WORK', 'work')
PRE, K, EXCL = sys.argv[1], sys.argv[2], sys.argv[3]
rep = json.load(open(f"{S}/{PRE}-repere.json")); loc = json.load(open(f"{S}/{PRE}-local.json"))
ANGLE, (CX, CY) = rep["angle"], rep["centre"]
TOL = float(__import__("os").environ.get("TOL", 0.2))   # m : écart au plan d'un point du pan
AIRE_MIN = float(__import__("os").environ.get("AIRE_MIN", 12.0))     # m² : plus petit pan cherché
PAS = 0.5
rng = np.random.default_rng(1)

def vers_local(g):
    return affinity.rotate(affinity.translate(g, -CX, -CY), ANGLE, origin=(0, 0))
e = json.load(open(f"{K}/emprises-mm.json"))
ext = Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]], [[(a / 1000, b / 1000) for a, b in r] for r in e.get("inner", [])]).buffer(0)
ext = vers_local(ext)
ex = json.load(open(EXCL))
exclu = shapely.union_all([Point(x, y).buffer(r, 64) for x, y, r in ex.get("disques", [])] + [Polygon(p) for p in ex.get("polygones", [])]) if (ex.get("disques") or ex.get("polygones")) else Polygon()

# Grille locale à 0,5 m (médiane 3 × 3 de la grille à 0,2 m, sous-échantillonnée)
H2 = np.load(f"{S}/{PRE}-local-H.npy"); DU, DV = loc["du"], loc["dv"]
f = int(round(PAS / loc["pas"]))     # 0,5 / 0,2 → 2 (on prend 0,4 m)
PAS = f * loc["pas"]
Hs = H2[: H2.shape[0] // f * f, : H2.shape[1] // f * f]
B = Hs.reshape(Hs.shape[0] // f, f, Hs.shape[1] // f, f).transpose(0, 2, 1, 3).reshape(Hs.shape[0] // f, Hs.shape[1] // f, f * f)
with np.errstate(all="ignore"):
    H = np.nanmedian(B, axis=2)
    P = np.pad(H, 1, constant_values=np.nan)
    H = np.nanmedian(np.stack([P[1 + a:P.shape[0] - 1 + a, 1 + b:P.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]), axis=0)
us = -DU + PAS / 2 + PAS * np.arange(H.shape[1]); vs = DV - PAS / 2 - PAS * np.arange(H.shape[0])
U, V = np.meshgrid(us, vs)
toit = shapely.contains_xy(ext.difference(exclu), U, V)
dedans = toit & ~np.isnan(H)
libres = dedans.copy()

def composantes(m):
    lab = np.zeros(m.shape, int); n = 0
    for i, j in zip(*np.nonzero(m)):
        if lab[i, j]:
            continue
        n += 1; lab[i, j] = n; pile = [(i, j)]
        while pile:
            a, b = pile.pop()
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < m.shape[0] and 0 <= d < m.shape[1] and m[c, d] and not lab[c, d]:
                    lab[c, d] = n; pile.append((c, d))
    return lab, n

def voisins(m, op):
    P_ = np.pad(m, 1, constant_values=False)
    st = [P_[1 + a:P_.shape[0] - 1 + a, 1 + b:P_.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]
    return np.logical_and.reduce(st) if op == "et" else np.logical_or.reduce(st)
plans = []
labels = np.zeros(U.shape, int)
while True:
    idx = np.flatnonzero(libres)
    if idx.size * PAS * PAS < AIRE_MIN:
        break
    u, v, h = U.flat[idx], V.flat[idx], H.flat[idx]
    meilleur = None
    for _ in range(500):
        k0 = rng.integers(idx.size)
        pres = np.flatnonzero((np.abs(u - u[k0]) < 5) & (np.abs(v - v[k0]) < 5))
        if pres.size < 20:
            continue
        kk = np.r_[k0, rng.choice(pres, 2, replace=False)]
        try:
            a, b, c = np.linalg.solve(np.c_[u[kk], v[kk], np.ones(3)], h[kk])
        except np.linalg.LinAlgError:
            continue
        if math.hypot(a, b) > float(__import__("os").environ.get("PENTE_MAX", 1.5)):   # 1,5 = 56° ; les grands combles d'ardoise vont au-delà
            continue
        inl = np.abs(a * u + b * v + c - h) < TOL
        if meilleur is None or inl.sum() > meilleur[0]:
            meilleur = (inl.sum(), a, b, c, inl)
    if meilleur is None:
        break
    _, a, b, c, inl = meilleur
    m = np.zeros(U.shape, bool); m.flat[idx[inl]] = True
    lab, n = composantes(m)
    tailles = np.bincount(lab.ravel())[1:]
    seg = lab == 1 + int(np.argmax(tailles))
    if seg.sum() * PAS * PAS < AIRE_MIN:
        libres.flat[idx[inl]] = False
        continue
    a, b, c = np.linalg.lstsq(np.c_[U[seg], V[seg], np.ones(seg.sum())], H[seg], rcond=None)[0]
    m2 = libres & (np.abs(a * U + b * V + c - H) < TOL)
    lab, n = composantes(m2)
    seg = lab == np.bincount(lab[seg]).argmax()
    libres &= ~seg
    plans.append((a, b, c))
    labels[seg] = len(plans)
print(len(plans), "pans ;", round((labels > 0).sum() * PAS * PAS), "m² sur", round(toit.sum() * PAS * PAS), "m²")

# Les grands trous du LiDAR bâti (plus de TROU_MAX) ne sont pas des toits à prolonger : verrières que
# le laser traverse, bouts d'emprise à ciel ouvert. Ils prennent la médiane de tous les points (sauf
# végétation) qui y tombent : le sol, le quai, le plancher sous la verrière.
TROU_MAX = 60.0
d_ = np.load(f"{K}/lidar.npz"); sel = ~np.isin(d_["classe"], (3, 4, 5))
px, py, pz = d_["est"][sel] - CX, d_["nord"][sel] - CY, d_["haut"][sel]
t_ = math.radians(ANGLE); pu = px * math.cos(t_) - py * math.sin(t_); pv = px * math.sin(t_) + py * math.cos(t_)
jj = np.floor((pu + DU) / PAS).astype(int); ii = np.floor((DV - pv) / PAS).astype(int)
okp = (ii >= 0) & (ii < U.shape[0]) & (jj >= 0) & (jj < U.shape[1])
trous = toit & np.isnan(H) & (labels == 0)
lab_t, n_t = composantes(trous)
n_sol = 0
for k in range(1, n_t + 1):
    m = lab_t == k
    if m.sum() * PAS * PAS < TROU_MAX:
        continue
    if __import__("os").environ.get("TROUS_OUVERTS"):
        # Un palais a des cours, pas des verrières : le grand vide reste à ciel ouvert, sans zone
        toit &= ~m; dedans &= ~m; n_sol += 1
        print(f"  cour ouverte {m.sum() * PAS * PAS:.0f} m²"); continue
    # Entouré de toits (70 % au moins de sa bordure de 3 m est du bâti mesuré) : une verrière, posée
    # au quart bas des toits qui la bordent. Sinon : à ciel ouvert, à la médiane de ce que voit le laser.
    bord = m.copy()
    for _ in range(int(round(3 / PAS))):
        bord = voisins(bord, "ou")
    bord &= ~m
    dans_toit = bord & toit & ~np.isnan(H)
    if bord.sum() and dans_toit.sum() / bord.sum() >= 0.7:
        z = float(np.percentile(H[dans_toit], 25)); print(f"  verrière {m.sum() * PAS * PAS:.0f} m² à {z:.1f} m")
    else:
        dedans_pts = okp.copy(); dedans_pts[okp] = m[ii[okp], jj[okp]]
        if dedans_pts.sum() <= 20:
            continue
        z = float(np.median(pz[dedans_pts])); print(f"  ciel ouvert {m.sum() * PAS * PAS:.0f} m² à {z:.1f} m")
    plans.append((0.0, 0.0, z)); labels[m] = len(plans); n_sol += 1
print(n_sol, "grands trous du LiDAR bâti posés à la hauteur de ce que le laser y voit")

# Complétion : chaque maille du toit sans pan va au pan voisin (8-voisinage, par vagues)
# dont le plan est le plus proche de sa hauteur (ou, sans LiDAR, au premier voisin).
for _ in range(200):
    vides = toit & (labels == 0)
    if not vides.any():
        break
    L2 = np.pad(labels, 1)
    cand = np.stack([L2[1 + a:L2.shape[0] - 1 + a, 1 + b:L2.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    best = np.zeros(U.shape, int); bestd = np.full(U.shape, np.inf)
    for c_ in cand:
        ok = vides & (c_ > 0)
        if not ok.any():
            continue
        pl = np.array(plans)[np.maximum(c_ - 1, 0)]
        dz = np.abs(pl[..., 0] * U + pl[..., 1] * V + pl[..., 2] - np.nan_to_num(H, nan=-1e3))
        dz = np.where(np.isnan(H), 0.0, dz)
        mieux = ok & (dz < bestd)
        best[mieux] = c_[mieux]; bestd[mieux] = dz[mieux]
    if not (best > 0).any():
        break
    labels[best > 0] = best[best > 0]
print("non attribué :", round((toit & (labels == 0)).sum() * PAS * PAS), "m²")

# Mailles que leur pan n'explique pas (plus de ECART_MAX) : corniches, attiques, gouttières.
# Elles deviennent des zones plates, à leur hauteur arrondie au demi-mètre, d'un seul tenant.
ECART_MAX = float(__import__("os").environ.get("ECART_MAX", 0.7))   # au-delà, des zones plates de reprise ; trop bas, elles s'empilent en gradins sur une croupe
pl = np.array(plans)[np.maximum(labels - 1, 0)]
dz = np.abs(pl[..., 0] * U + pl[..., 1] * V + pl[..., 2] - H)
resid = toit & (labels > 0) & ~np.isnan(H) & (dz > ECART_MAX)
# Ouverture : les bandes de moins de 1,6 m (gouttières, bord des corniches) restent à leur pan.
r = resid
for _ in range(2): r = voisins(r, "et")
for _ in range(2): r = voisins(r, "ou")
resid = resid & r
hq = np.round(np.nan_to_num(H))
n_res = 0
for val in np.unique(hq[resid]):
    lab, n = composantes(resid & (hq == val))
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() * PAS * PAS < 8.0:
            continue
        plans.append((0.0, 0.0, float(val)))
        labels[m] = len(plans); n_res += 1
print(n_res, "zones plates de reprise,", round(resid.sum() * PAS * PAS), "m²")

# Polygones : une zone par pan, chevauchement de 0,2 m pour fermer les joints
zones = []
for k, (a, b, c) in enumerate(plans, 1):
    ii, jj = np.nonzero(labels == k)
    if ii.size == 0:
        continue
    g = shapely.union_all([box(us[j] - PAS / 2, vs[i] - PAS / 2, us[j] + PAS / 2, vs[i] + PAS / 2) for i, j in zip(ii, jj)])
    # Élargi de 0,5 m puis lissé d'autant : plus d'escalier de mailles en plan, et là où deux pans se
    # recouvrent, le plus haut l'emporte (au faîtage de deux versants, c'est le vrai faîtage).
    g = g.buffer(0.5, join_style="mitre").simplify(0.5).intersection(ext.difference(exclu))
    ps = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area >= 1.0]
    if ps:
        zones.append({"nom": f"Pan {k}", "plan": [float(a), float(b), float(c)], "polygones": [[list(q) for q in p.exterior.coords] for p in ps],
                      "trous": [[[list(q) for q in r.coords] for r in p.interiors] for p in ps]})
json.dump({"zones": zones}, open(f"{S}/{PRE}-toits.json", "w"))

# Écarts
modele = np.full(U.shape, np.nan)
for k, (a, b, c) in enumerate(plans, 1):
    m = labels == k
    modele[m] = a * U[m] + b * V[m] + c
dd = (modele - H)[dedans & (labels > 0)]
print(f"{len(zones)} zones ; écart médian {np.median(dd):+.2f} m, p10 {np.percentile(dd, 10):+.2f}, p90 {np.percentile(dd, 90):+.2f}, part > 1 m : {np.mean(np.abs(dd) > 1):.0%}")
img = np.full(U.shape + (3,), 245, np.uint8)
x = np.clip((modele - H) / 2, -1, 1)
coul = np.where((x > 0)[..., None], np.stack([np.full(U.shape, 255), 255 * (1 - x), 255 * (1 - x)], -1),
                np.stack([255 * (1 + x), 255 * (1 + x), np.full(U.shape, 255)], -1))
sel = dedans & (labels > 0)
img[sel] = np.nan_to_num(coul[sel]).astype(np.uint8)
im = Image.fromarray(img).resize((img.shape[1] * 2, img.shape[0] * 2), Image.NEAREST)
dr = ImageDraw.Draw(im); fo = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 10)
for z in zones:
    for p in z["polygones"]:
        dr.line([((x_ + DU) / PAS * 2, (DV - y_) / PAS * 2) for x_, y_ in p], fill=(40, 40, 40))
    q = Polygon(z["polygones"][0]).representative_point(); a, b, c = z["plan"]
    dr.text(((q.x + DU) / PAS * 2 - 8, (DV - q.y) / PAS * 2 - 5), f"{a * q.x + b * q.y + c:.1f}", fill=(0, 0, 0), font=fo)
im.save(f"{S}/{PRE}-toits-ecarts.png")
