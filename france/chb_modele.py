"""Château de Chambord (way/240990589), à la main sur le LiDAR HD, repère de prep_toit chb
(angle −41,1°, centre (0 ; 0) du kit ; u le long de la façade nord, v vers elle).

Mesures (chb_tours.py, chb_pav.py, profils au 30e centile : le toit sous les lucarnes) :
- donjon carré u −23,5…22,9, v −3,9…42,5, terrasses en croix à 21,3 m ;
- quatre pavillons du donjon, combles à quatre pentes (gouttière 23,3-24, pente 1,7-1,9) ;
- tours du donjon r 10,8 : terrasse 21,2, parapet 22,2, tambour r 8,6 → 25, toit en cloche, lanternon
  r 2,2 jusqu'à 44,5, épi à 48 ;
- tours d'angle nord r 10,9 / 10,45 : cône de 18,4 à 32,4 (pente 1,7), lanternon r 2,1 → 45,7 ;
- tours basses du sud r 11,1 / 10,3 : terrasse 7,75, parapet 8,5 ;
- ailes ouest et est (gouttière 18,1 / 19,2, faîte 30,2), galeries nord (faîte 22,9 / 22,6) ;
- enceinte basse : terrasses à 8,1 (ouest), 7,3 (est), 7,7 (sud) ;
- lanterne centrale (−0,54 ; 19,33) : cage r 5,2 de 21,3 à 30, balcon r 5,7, lanterne r 4,8 → 40,
  lanternon r 2,0 → 48,3, fleur de lys au sommet 55,5 (LiDAR 55,45, publié 56) ;
- cheminées et lucarnes : ce que le LiDAR montre à plus de 0,8 m au-dessus du modèle, 0,4 à 25 m².

    python chb_modele.py <dossier MCP>
Écrit <T>/chb-1.json … (lots), chb-saillies.png (contrôle) et chb-attendu.json."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, MultiPoint, box
from PIL import Image

S = __import__('os').environ.get('WORK', 'work')
T = sys.argv[1]
Z0 = -1.0
ANGLE = -41.1
MURS, TOITS = "#e4dac6", "#4a535d"
def mm(x): return round(x * 1000)

tours = json.load(open(f"{S}/chb-tours.json"))
rect = json.load(open(f"{S}/chb-rect.json"))

# ---- les pièces : (nom, corps, géométrie au sol, z bas, z haut) pour le raster ; commandes à part
cmds = []
raster = []          # (polygone, fonction z(u, v)) : surface du modèle
def boite(nom, corps, u0, u1, v0, v1, z0, z1):
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(u0), mm(v0)], [mm(u1), mm(v0)], [mm(u1), mm(v1)], [mm(u0), mm(v1)]], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op(corps)}}])
    raster.append((box(u0, v0, u1, v1), lambda U, V, z=z1: np.full(U.shape, z)))
def croupe(nom, u0, u1, v0, v1, e, s):
    """Comble à quatre pentes : extrusion effilée du rectangle de gouttière ; arrêtée à 97 % de la
    demi-largeur (un profil fermé avant le sommet fait échouer l'extrusion)."""
    demi = min(u1 - u0, v1 - v0) / 2
    h = s * demi * 0.97
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(e), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(u0), mm(v0)], [mm(u1), mm(v0)], [mm(u1), mm(v1)], [mm(u0), mm(v1)]], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(h), "taper": f"{-math.degrees(math.atan(1 / s)):.4f} deg",
                                                          "name": nom, **op("Toits")}}])
    raster.append((box(u0, v0, u1, v1), lambda U, V, a=(u0, u1, v0, v1, e, s, h):
                   np.minimum(a[4] + a[5] * np.minimum.reduce([U - a[0], a[1] - U, V - a[2], a[3] - V]), a[4] + a[6])))
def revolution(nom, corps, cu, cv, prof):
    cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(cu), mm(cv), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(r), mm(z)] for r, z in prof], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(cu), mm(cv), 0], "dir": [0, 0, 1]}, "angle": "360 deg", "name": nom, **op(corps)}}])
    rs = np.array([r for r, _ in prof]); zs = np.array([z for _, z in prof]); rmax = rs.max()
    def zf(U, V, cu=cu, cv=cv, prof=prof):
        d = np.hypot(U - cu, V - cv); out = np.full(U.shape, -np.inf)
        # hauteur du profil au rayon d : le plus haut point du contour à ce rayon
        for (r1, z1), (r2, z2) in zip(prof, prof[1:] + prof[:1]):
            if abs(r2 - r1) < 1e-9:
                m = np.abs(d - r1) < 0.11; out[m] = np.maximum(out[m], max(z1, z2)); continue
            lo, hi = min(r1, r2), max(r1, r2); m = (d >= lo) & (d <= hi)
            out[m] = np.maximum(out[m], z1 + (z2 - z1) * (d[m] - r1) / (r2 - r1))
        return out
    raster.append((shapely.Point(cu, cv).buffer(rmax, 64), zf))
corps_vus = set()
def op(corps):
    if corps in corps_vus:
        return {"operation": "join", "targets": [corps]}
    corps_vus.add(corps); return {"operation": "new", "body_name": corps}

# Enceinte basse
boite("Aile basse ouest", "Murs", -68.9, -54.3, -48.7, 4.9, Z0, 8.1)
boite("Aile basse est", "Murs", 51.5, 64.3, -48.7, 7.7, Z0, 7.3)
boite("Aile sud", "Murs", -54.3, 51.5, -48.7, -34.7, Z0, 7.7)
# Ailes hautes et galeries : murs jusqu'à la gouttière, comble à quatre pentes
for nom, (e, s) in (("aile_O", (18.08, 1.757)), ("aile_E", (19.23, 1.604)), ("gal_O", (18.32, 1.634)), ("gal_E", (18.76, 1.27))):
    u0, u1, v0, v1 = rect[nom]
    titre = {"aile_O": "Aile ouest", "aile_E": "Aile est", "gal_O": "Galerie ouest", "gal_E": "Galerie est"}[nom]
    boite(titre, "Murs", u0, u1, v0, v1, Z0, e)
    croupe(f"Comble {titre.lower()}", u0, u1, v0, v1, e, s)
# Donjon : bloc jusqu'aux terrasses, quatre pavillons
boite("Donjon", "Murs", -23.5, 22.9, -3.9, 42.5, Z0, 21.3)
for k, (e, s) in (("NO", (23.33, 1.864)), ("NE", (23.99, 1.789)), ("SO", (23.57, 1.82)), ("SE", (23.95, 1.68))):
    u0, u1, v0, v1 = rect[k]
    boite(f"Pavillon {k}", "Murs", u0, u1, v0, v1, 21.3, e)
    croupe(f"Comble pavillon {k}", u0, u1, v0, v1, e, s)
# Tours du donjon
for k in ("D_no", "D_ne", "D_so", "D_se"):
    (cu, cv), R = tours[k]["centre"], tours[k]["rayon"]
    revolution(f"Tour {k}", "Murs", cu, cv, [(0, Z0), (R, Z0), (R, 22.2), (R - 0.5, 22.2), (R - 0.5, 21.2), (8.6, 21.2), (8.6, 25.0), (0, 25.0)])
    revolution(f"Toit {k}", "Toits", cu, cv, [(0, 25.0), (8.6, 25.0), (7.6, 27.6), (5.0, 30.6), (3.0, 34.0), (2.4, 35.2), (0, 35.2)])
    revolution(f"Lanternon {k}", "Murs", cu, cv, [(0, 35.2), (2.2, 35.2), (2.2, 44.5), (1.6, 45.3), (0.9, 46.0), (0.25, 46.3), (0.25, 48.1), (0, 48.1)])
# Tours d'angle nord
for k, haut in (("A_no", 45.7), ("A_ne", 47.4)):
    (cu, cv), R = tours[k]["centre"], tours[k]["rayon"]
    revolution(f"Tour {k}", "Murs", cu, cv, [(0, Z0), (R, Z0), (R, 18.4), (0, 18.4)])
    revolution(f"Toit {k}", "Toits", cu, cv, [(0, 18.4), (R, 18.4), (2.3, 32.4), (0, 32.4)])
    revolution(f"Lanternon {k}", "Murs", cu, cv, [(0, 32.4), (2.1, 32.4), (2.1, 43.8), (1.4, 44.8), (0.6, 45.4), (0.2, 45.6), (0.2, haut), (0, haut)])
# Tours basses du sud
for k in ("A_so", "A_se"):
    (cu, cv), R = tours[k]["centre"], tours[k]["rayon"]
    revolution(f"Tour {k}", "Murs", cu, cv, [(0, Z0), (R, Z0), (R, 8.5), (R - 0.4, 8.5), (R - 0.4, 7.75), (0, 7.75)])
# Lanterne centrale
revolution("Lanterne", "Murs", -0.54, 19.33, [(0, 21.3), (5.2, 21.3), (5.2, 30.0), (5.7, 30.0), (5.7, 31.0), (4.8, 31.0), (4.8, 40.0), (4.0, 40.6),
                                               (2.8, 41.0), (2.3, 41.0), (2.3, 43.0), (2.0, 43.0), (2.0, 48.3), (1.6, 49.2), (1.0, 50.0), (0.5, 50.5),
                                               (0.3, 50.5), (0.3, 55.5), (0, 55.5)])
# Tourelles d'escalier aux angles nord de la cour (cercles RANSAC sur le bord du bâti > 15 et 20 m)
revolution("Tourelle ouest", "Murs", -52.4, 34.6, [(0, Z0), (4.0, Z0), (4.0, 21.0), (0, 21.0)])
revolution("Toit tourelle ouest", "Toits", -52.4, 34.6, [(0, 21.0), (4.0, 21.0), (3.0, 23.7), (2.0, 25.2), (1.0, 26.0), (0, 26.4)])
revolution("Tourelle est", "Murs", 49.5, 37.1, [(0, Z0), (5.2, Z0), (5.2, 19.3), (0, 19.3)])
revolution("Toit tourelle est", "Toits", 49.5, 37.1, [(0, 19.3), (5.2, 19.3), (3.0, 22.3), (1.0, 24.1), (0, 25.5)])
n_base = len(cmds)

# ---- surface du modèle et saillies (cheminées, lucarnes, lanternons des combles)
H2 = np.load(f"{S}/chb-local-H.npy"); loc = json.load(open(f"{S}/chb-local.json")); DU, DV, R2 = loc["du"], loc["dv"], loc["pas"]
f = 2; PAS = f * R2
Hs = H2[: H2.shape[0] // f * f, : H2.shape[1] // f * f]
with np.errstate(all="ignore"):
    H = np.nanmedian(Hs.reshape(Hs.shape[0] // f, f, Hs.shape[1] // f, f).transpose(0, 2, 1, 3).reshape(Hs.shape[0] // f, Hs.shape[1] // f, f * f), axis=2)
us = -DU + PAS / 2 + PAS * np.arange(H.shape[1]); vs = DV - PAS / 2 - PAS * np.arange(H.shape[0]); U, V = np.meshgrid(us, vs)
M = np.full(H.shape, -np.inf)
for g, zf in raster:
    x0, y0, x1, y1 = g.bounds
    sel = (U >= x0) & (U <= x1) & (V >= y0) & (V <= y1)
    m = np.zeros(U.shape, bool); m[sel] = shapely.contains_xy(g, U[sel], V[sel])
    if m.any():
        M[m] = np.maximum(M[m], zf(U[m], V[m]))
dedans = np.isfinite(M)
ecart = np.where(dedans & np.isfinite(H), H - M, np.nan)
ok = np.isfinite(ecart)
print(f"surface du modèle {dedans.sum() * PAS * PAS:.0f} m² ; écart médian {np.nanmedian(ecart):+.2f} m, part > 1 m {np.mean(np.abs(ecart[ok]) > 1):.0%}")
# bâti du LiDAR hors du modèle
hors = np.isfinite(H) & ~dedans & (H > 3)
print(f"LiDAR bâti (> 3 m) hors du modèle : {hors.sum() * PAS * PAS:.0f} m²")

# Saillies par paliers : une grappe de cheminées et de lucarnes trop grande (> 25 m²) pour un seul prisme
# est relue au palier suivant, où elle se sépare en souches ; un prisme monte au 75e centile de ce
# qui, dans sa tache, n'appartient pas au palier du dessus (ses épaules), ou au 90e s'il est d'un bloc.
PALIERS, AIRE_MIN, AIRE_MAX = (0.8, 2.0, 3.5, 5.5, 8.0, 11.0), 0.4, 25.0
def composantes(ex):
    lab = np.zeros(ex.shape, int); n = 0
    for i, j in zip(*np.nonzero(ex)):
        if lab[i, j]:
            continue
        n += 1; lab[i, j] = n; pile = [(i, j)]
        while pile:
            a, b = pile.pop()
            for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= c < ex.shape[0] and 0 <= d < ex.shape[1] and ex[c, d] and not lab[c, d]:
                    lab[c, d] = n; pile.append((c, d))
    return lab, n
sail = []
def releve(masque, k):
    t = PALIERS[k]; lab, n = composantes(masque & (ecart > t))
    for c in range(1, n + 1):
        m = lab == c; aire = m.sum() * PAS * PAS
        if aire < AIRE_MIN:
            continue
        dessus = m & (ecart > PALIERS[k + 1]) if k + 1 < len(PALIERS) else np.zeros_like(m)
        if aire <= AIRE_MAX:
            # contour de la tache elle-même (mailles réunies, simplifié à 0,15 m)
            g = shapely.union_all([box(x - PAS / 2, y - PAS / 2, x + PAS / 2, y + PAS / 2) for x, y in zip(U[m], V[m])]).simplify(0.15)
            if g.geom_type != "Polygon":
                g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
            g = Polygon(g.exterior)
            base = float(np.min(M[m])) - 0.3
            epaules = m & ~dessus
            haut = float(np.percentile(H[epaules] if epaules.sum() > 3 else H[m], 50))
            if haut - base >= 1.0:
                sail.append((g, base, haut))
        if dessus.any() and k + 1 < len(PALIERS):
            releve(m, k + 1)
releve(ok, 0)
print(f"{len(sail)} saillies (cheminées, lucarnes) ; {sum(g.area for g, _, _ in sail):.0f} m²")
corps_vus.add("Cheminées") if False else None
for k, (g, b, h) in enumerate(sail):
    nom = f"Cheminée {k + 1}"
    pts = [[mm(x), mm(y)] for x, y in list(g.exterior.coords)[:-1]]
    q = []
    for p in pts:
        if not q or p != q[-1]:
            q.append(p)
    if q[0] == q[-1]:
        q.pop()
    cmds.extend([{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(b), "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": q, "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(h - b), "name": nom, **op(f"Cheminées {k // 40 + 1}")}}])
    raster.append((g, lambda U, V, z=h: np.full(U.shape, z)))

def image(e, nom):
    okk = np.isfinite(e); rgb = np.full(H.shape + (3,), 245, np.uint8); c = np.clip(np.nan_to_num(e, nan=0) / 3, -1, 1)
    rgb[okk] = np.stack([255 * (1 - np.clip(-c, 0, 1)), 255 * (1 - np.abs(c)), 255 * (1 - np.clip(c, 0, 1))], -1)[okk].astype(np.uint8)
    rgb[hors] = [0, 160, 0]; Image.fromarray(rgb).resize((H.shape[1] * 2, H.shape[0] * 2), Image.NEAREST).save(f"{S}/{nom}")
image(ecart, "chb-ecarts-base.png")
# contrôle : écart après saillies
M2 = M.copy()
for g, zf in raster[-len(sail):] if sail else []:
    x0, y0, x1, y1 = g.bounds
    sel = (U >= x0) & (U <= x1) & (V >= y0) & (V <= y1)
    m = np.zeros(U.shape, bool); m[sel] = shapely.contains_xy(g, U[sel], V[sel])
    M2[m] = np.maximum(M2[m], zf(U[m], V[m]))
e2 = np.where(np.isfinite(M2) & np.isfinite(H), H - M2, np.nan); ok2 = np.isfinite(e2)
print(f"avec les saillies : écart médian {np.nanmedian(e2):+.2f} m, part > 1 m {np.mean(np.abs(e2[ok2]) > 1):.0%}")
rgb = np.full(H.shape + (3,), 245, np.uint8)
c = np.clip(np.nan_to_num(e2, nan=0) / 3, -1, 1)
rgb[ok2] = np.stack([255 * (1 - np.clip(-c, 0, 1)), 255 * (1 - np.abs(c)), 255 * (1 - np.clip(c, 0, 1))], -1)[ok2].astype(np.uint8)
rgb[hors] = [0, 160, 0]
Image.fromarray(rgb).resize((H.shape[1] * 2, H.shape[0] * 2), Image.NEAREST).save(f"{S}/chb-ecarts.png")

# ---- lots, couleurs, calage, export
LOT = 160
lots = [cmds[:n_base]] + [cmds[i:i + LOT] for i in range(n_base, len(cmds), LOT)]
# new_design à part (pas dans un lot réversible)
for i, l in enumerate(lots):
    json.dump({"commands": l}, open(f"{T}/chb-{i + 1}.json", "w"))
chem = [f"Cheminées {i + 1}" for i in range((len(sail) + 39) // 40)]
corps = ["Murs", "Toits"] + chem
fin = [{"command": "appearance.assign", "params": {"bodies": ["Murs"] + chem, "color": MURS, "name": "Tuffeau",
                                                    "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}},
       {"command": "appearance.assign", "params": {"bodies": ["Toits"], "color": TOITS, "name": "Ardoise",
                                                    "pbr": {"metallic": 0.15, "roughness": 0.55, "dielectric_ior": 1.5}}}]
json.dump({"commands": fin}, open(f"{T}/chb-couleurs.json", "w"))
json.dump({"corps": corps, "lots": len(lots), "saillies": len(sail)}, open(f"{S}/chb-attendu.json", "w"))
print(len(lots), "lots ;", len(cmds), "commandes")
