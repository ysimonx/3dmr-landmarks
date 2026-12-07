"""Notre-Dame v2 : la v1 (nd_modele.py) plus ce qui fait la cathédrale.
- Arcs-boutants arqués (profil : dessus droit mesuré au LiDAR, intrados qui plonge vers la culée,
  d'après la coupe de Viollet-le-Duc), culées coiffées de pinacles.
- Façade ouest : trois portails, galerie des rois (28 niches), grande rose (9,6 m), baies jumelles
  sous les tours, grande galerie ajourée, deux hautes baies par face de tour (élévation d'Émile
  Leconte, Paris Musées, CC0), quatre contreforts relevés dans l'emprise OSM.
- Transept : pignons au-dessus du faîtage, roses de 12,9 m, portails, tourelles d'angle.
- Fenêtres hautes de la nef et du chœur entre les arcs-boutants ; abside à pans ; huit pinacles
  au pied de la flèche.
Repère de la nef ; écrit nd2-a.json (corps), nd2-b.json (arcs-boutants), nd2-c.json (façades)."""
import json, math, sys
import shapely
from shapely.geometry import Polygon, box, Point
from shapely import affinity

S = __import__('os').environ.get('WORK', 'work')
K = __import__('os').environ.get('KITS', 'kits') + '/notre-dame'
T = sys.argv[1]
Z0 = -1.0
GOUT, FAITE, DEMI = 33.8, 43.8, 7.0
FACE_O = -67.8                     # face ouest (emprise OSM, à ±0,2 m hors contreforts)
e = json.load(open(f"{K}/emprises-mm.json"))
ext = affinity.rotate(Polygon([(a / 1000, b / 1000) for a, b in e["outer"][0]]).buffer(0), 26.6, origin=(0, 0))

def mm(x): return round(x * 1000)
def anneau(pts):
    out = []
    for x, y in (pts[:-1] if pts[0] == pts[-1] else pts):
        q = [mm(x), mm(y)]
        if not out or q != out[-1]: out.append(q)
    while len(out) > 1 and out[-1] == out[0]: out.pop()
    return out
A, B, C = [], [], []
corps_vus = set()
def op_de(corps):
    if corps in corps_vus:
        return {"operation": "join", "targets": [corps]}
    corps_vus.add(corps); return {"operation": "new", "body_name": corps}
def esquisse(L, nom, plan, offset, profils):
    L.append({"command": "sketch.create", "params": {"plane": plan, "offset": mm(offset), "name": nom}})
    for pts in profils:
        L.append({"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in pts], "closed": True}})
    L.append({"command": "sketch.finish", "params": {}})
def prisme(L, nom, g, z1, corps, z0=Z0):
    ps = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0.3]
    L.append({"command": "sketch.create", "params": {"plane": "XY", "offset": mm(z0), "name": f"Profil {nom}"}})
    for p in ps:
        for r in [p.exterior, *p.interiors]:
            L.append({"command": "sketch.line", "params": {"points": anneau(list(r.coords)), "closed": True}})
    L.append({"command": "sketch.finish", "params": {}})
    L.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(z1 - z0), "name": nom, **op_de(corps)}})
def pinacle(L, nom, cx, cy, cote, z0, h, corps):
    """Pyramide à base carrée : extrusion effilée jusqu'à une pointe de 6 cm."""
    d = cote / 2
    esquisse(L, f"Base {nom}", "XY", z0, [[(cx - d, cy - d), (cx + d, cy - d), (cx + d, cy + d), (cx - d, cy + d)]])
    taper = math.degrees(math.atan((d - 0.03) / h))
    L.append({"command": "solid.extrude", "params": {"sketch": f"Base {nom}", "distance": mm(h), "taper": f"-{taper:.3f} deg", "name": nom, **op_de(corps)}})
def ogive(a, w, z1, fleche, z0, n=8):
    """Baie en arc brisé (coordonnées horizontales a, hauteur z) : piédroits de z0 à z1, arc jusqu'à z1 + fleche."""
    pts = [(a - w / 2, z0), (a + w / 2, z0)]
    for i in range(n + 1):
        t = i / n; x = w / 2 * (1 - t)
        pts.append((a + x, z1 + fleche * math.sqrt(max(0.0, 1 - x / (w / 2)))))
    for i in range(1, n + 1):
        t = i / n; x = w / 2 * t
        pts.append((a - x, z1 + fleche * math.sqrt(max(0.0, 1 - x / (w / 2)))))
    return pts
def cercle(a, z, r, n=48):
    return [(a + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
xz = lambda pts: [(x, -z) for x, z in pts]          # plan XZ : x = u, y = −z

# ===================== A : corps =====================
A.append({"command": "new_design", "params": {}})
ouest = box(-70, -21.5, -49.5, 26.5).intersection(ext)
tours = shapely.union_all([box(-68.6, 6.2, -49.5, 25.4), box(-68.6, -20.4, -49, -2.0)]).intersection(ext)
galerie = box(-70, -21.5, -63.5, 26.5).intersection(ext).difference(tours)
entre = box(-63.5, -2.0, -49.5, 6.2).intersection(ext).difference(tours)
reste_ouest = ouest.difference(tours).difference(galerie).difference(entre)
prisme(A, "Tours", tours, 67.4, "Pierre")
prisme(A, "Balustrades des tours", tours.difference(tours.buffer(-0.6)), 69.0, "Pierre", z0=67.4)
prisme(A, "Galerie de la façade", galerie, 46.0, "Pierre")
prisme(A, "Entre les tours", entre, 35.0, "Pierre")
if reste_ouest.area > 1: prisme(A, "Façade, côtés", reste_ouest, 46.0, "Pierre")
abside = Point(44, 4.5).buffer(9.0, 64).intersection(box(44, -20, 60, 30))
vaisseaux = shapely.union_all([box(-49.5, -7.5, -9, 13.5), box(-9, -23.5, 11, 30.5), box(11, -5.5, 44, 13.5), abside]).intersection(ext).difference(ouest)
prisme(A, "Vaisseaux", vaisseaux, GOUT, "Pierre")
A.append({"command": "appearance.assign", "params": {"bodies": ["Pierre"], "color": "#d9cfb8", "name": "Pierre de Paris", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
# Toits de plomb à 55°
tri = lambda c: [(c - DEMI, GOUT), (c + DEMI, GOUT), (c, FAITE)]
def toit(nom, plan, offset, pts, dist):
    esquisse(A, f"Coupe {nom}", plan, offset, [pts])
    A.append({"command": "solid.extrude", "params": {"sketch": f"Coupe {nom}", "distance": mm(dist), "name": nom, **op_de("Toits")}})
toit("Toit de la nef", "YZ", -49.5, tri(3.0), 50.5)
toit("Toit du chœur", "YZ", 1.0, tri(4.5), 43.0)
toit("Toit du transept", "XZ", -21.5, xz(tri(1.0)), 49.8)          # v −21,5 → 28,3
# Abside à pans : pyramide à dix pans (sa moitié ouest est dans le toit du chœur)
dec = [(44 + 7.4 * math.cos(math.radians(18 + 36 * k)), 4.5 + 7.4 * math.sin(math.radians(18 + 36 * k))) for k in range(10)]
esquisse(A, "Base du toit de l'abside", "XY", GOUT, [dec])
A += [{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(FAITE), "name": "Pointe du toit de l'abside"}},
      {"command": "sketch.point", "params": {"point": [mm(44), mm(4.5)]}}, {"command": "sketch.finish", "params": {}},
      {"command": "solid.loft", "params": {"sections": [{"sketch": "Base du toit de l'abside"}, {"sketch": "Pointe du toit de l'abside", "point": "p1"}], "name": "Toit de l'abside", **op_de("Toits")}}]
A.append({"command": "appearance.assign", "params": {"bodies": ["Toits"], "color": "#7f8a90", "name": "Plomb", "pbr": {"metallic": 0.3, "roughness": 0.5, "dielectric_ior": 1.5}}})
# Flèche
FX, FY = 1.0, 3.75
octo = lambda r: [(FX + r * math.cos(math.radians(22.5 + 45 * k)), FY + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
esquisse(A, "Fût de la flèche", "XY", 40.0, [octo(4.5)])
A.append({"command": "solid.extrude", "params": {"sketch": "Fût de la flèche", "distance": mm(12.0), "name": "Fût", **op_de("Fleche")}})
esquisse(A, "Étages de la flèche", "XY", 52.0, [octo(4.0)])
A.append({"command": "solid.extrude", "params": {"sketch": "Étages de la flèche", "distance": mm(13.0), "name": "Étages ajourés", **op_de("Fleche")}})
esquisse(A, "Base de l'aiguille", "XY", 65.0, [octo(3.5)])
A += [{"command": "sketch.create", "params": {"plane": "XY", "offset": mm(90.0), "name": "Pointe de l'aiguille"}},
      {"command": "sketch.point", "params": {"point": [mm(FX), mm(FY)]}}, {"command": "sketch.finish", "params": {}},
      {"command": "solid.loft", "params": {"sections": [{"sketch": "Base de l'aiguille"}, {"sketch": "Pointe de l'aiguille", "point": "p1"}], "name": "Aiguille", **op_de("Fleche")}},
      {"command": "solid.box", "params": {"name": "Croix", "length": 400, "width": 400, "height": 6000, "center": [mm(FX), mm(FY), mm(93.0)], **op_de("Fleche")}},
      {"command": "solid.box", "params": {"name": "Bras de la croix", "length": 400, "width": 2400, "height": 400, "center": [mm(FX), mm(FY), mm(94.2)], **op_de("Fleche")}}]
for k in range(8):   # pinacles au pied de la flèche
    a = math.radians(22.5 + 45 * k); px, py = FX + 5.3 * math.cos(a), FY + 5.3 * math.sin(a)
    prisme(A, f"Tourelle de la flèche {k + 1}", box(px - 0.5, py - 0.5, px + 0.5, py + 0.5), 47.0, "Fleche", z0=40.0)
    pinacle(A, f"Pinacle de la flèche {k + 1}", px, py, 1.0, 47.0, 6.0, "Fleche")
A.append({"command": "appearance.assign", "params": {"bodies": ["Fleche"], "color": "#7f8a90", "name": "Plomb", "pbr": {"metallic": 0.3, "roughness": 0.5, "dielectric_ior": 1.5}}})

# ===================== B : arcs-boutants arqués =====================
def profil_arc(s_mur, z_mur, s_pied, z_pied, n=10):
    """Dessus droit du mur au pied ; intrados qui plonge vers la culée (épaisseur 1 m au mur, 7,5 m au pied)."""
    sg = 1 if s_pied > s_mur else -1
    haut = [(s_mur - sg * 0.4, z_mur), (s_pied, z_pied)]
    bas = []
    for i in range(n, -1, -1):
        t = i / n; s = s_mur + (s_pied - s_mur) * t; zt = z_mur + (z_pied - z_mur) * t
        bas.append((s, zt - (1.0 + 6.5 * t * t)))
    bas[-1] = (s_mur - sg * 0.4, bas[-1][1])
    return haut + bas
COTES = {  # (positions u, v au mur, z au mur, v au pied, z au pied, v extérieur de la culée)
    "Nef nord": ([-46.8, -41.2, -35.8, -29.8, -24.2, -18.2, -11.0], 13.5, 31.0, 23.5, 25.8, 27.0),
    "Nef sud": ([-45.8, -39.8, -33.8, -28.2, -22.7, -17.3, -10.8], -7.5, 30.0, -17.5, 24.5, -21.5),
    "Chœur nord": ([16.7, 21.8, 27.8, 33.2, 39.2], 13.5, 28.8, 24.0, 21.5, 25.5),
    "Chœur sud": ([12.8, 17.2, 23.8, 29.2, 34.2, 41.2], -5.5, 28.9, -17.0, 21.3, -20.5),
}
k = 0
for nom, (pos, vm, zm, vp, zp, vc) in COTES.items():
    for u in pos:
        k += 1
        esquisse(B, f"Profil arc-boutant {k}", "YZ", u - 0.5, [profil_arc(vm, zm, vp, zp)])
        B.append({"command": "solid.extrude", "params": {"sketch": f"Profil arc-boutant {k}", "distance": 1000, "name": f"Arc-boutant {k}", **op_de("ArcsBoutants")}})
        cul = box(u - 0.9, min(vp, vc), u + 0.9, max(vp, vc)).intersection(ext.buffer(0.5))
        prisme(B, f"Culée {k}", cul, zp + 0.3, "ArcsBoutants")
        c = cul.centroid
        pinacle(B, f"Pinacle {k}", c.x, c.y, 1.4, zp + 0.3, 5.5, "ArcsBoutants")
CX_, CY_ = 44.0, 4.5
for t in (-90, -68, -45, -21, 3, 27, 51, 74, 95):
    k += 1
    d = (math.cos(math.radians(t)), math.sin(math.radians(t))); nrm = (-d[1], d[0])
    P = lambda r, s: (CX_ + r * d[0] + s * nrm[0], CY_ + r * d[1] + s * nrm[1])
    o = P(0, 0.5)
    plan = {"origin": [mm(o[0]), mm(o[1]), 0], "x_dir": [d[0], d[1], 0], "y_dir": [0, 0, 1]}
    esquisse(B, f"Profil arc-boutant {k}", plan, 0, [profil_arc(9.0, 28.7, 21.0, 20.2)])
    B[-3]["params"].pop("offset", None)
    B.append({"command": "solid.extrude", "params": {"sketch": f"Profil arc-boutant {k}", "distance": 1000, "name": f"Arc-boutant {k}", **op_de("ArcsBoutants")}})
    cul = Polygon([P(21, -0.9), P(23.2, -0.9), P(23.2, 0.9), P(21, 0.9)]).intersection(ext.buffer(0.5))
    prisme(B, f"Culée {k}", cul, 20.5, "ArcsBoutants")
    c = cul.centroid
    pinacle(B, f"Pinacle {k}", c.x, c.y, 1.4, 20.5, 5.0, "ArcsBoutants")
B.append({"command": "appearance.assign", "params": {"bodies": ["ArcsBoutants"], "color": "#d9cfb8", "name": "Pierre de Paris", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})

# ===================== C : façades (entailles dans la pierre, pignons, tourelles) =====================
def entaille(nom, plan, offset, profils, distance, sens="positive"):
    esquisse(C, f"Profil {nom}", plan, offset, profils)
    C.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(distance), "direction": sens, "operation": "cut", "targets": ["Pierre"], "name": nom}})
# Façade ouest (plan YZ : x = v, y = z, normale +u), depuis u = −75 vers l'est
TN, TS = 15.8, -11.2                  # axes des tours
AX = 2.1                              # axe de la façade
def depuis_ouest(nom, profils, prof):
    entaille(nom, "YZ", -75.0, profils, (FACE_O + prof) - (-75.0))
depuis_ouest("Portails", [ogive(AX, 8.0, 10.0, 4.5, Z0), ogive(TN, 6.4, 8.5, 3.6, Z0), ogive(TS, 6.4, 8.5, 3.6, Z0)], 2.5)
depuis_ouest("Grande galerie et hautes baies des tours",
             [ogive(-19.6 + 2.0 * i, 1.1, 43.0, 0.9, 38.0) for i in range(23)] +
             [ogive(c + s * 4.0, 3.2, 60.0, 2.8, 47.5) for c in (TN, TS) for s in (-1, 1)], 1.5)
depuis_ouest("Grande rose", [cercle(AX, 27.0, 4.8)], 1.2)
depuis_ouest("Galerie des rois et baies sous les tours",
             [ogive(-20.0 + 1.64 * i, 1.1, 19.0, 0.6, 16.2) for i in range(28)] +
             [ogive(c + s * 1.6, 2.2, 28.5, 1.9, 21.5) for c in (TN, TS) for s in (-1, 1)], 0.8)
# Faces latérales et est des tours (deux hautes baies chacune)
baies = lambda c: [ogive(c - 4.0, 3.2, 60.0, 2.8, 47.5), ogive(c + 4.0, 3.2, 60.0, 2.8, 47.5)]
entaille("Baies, face nord de la tour nord", "XZ", 30.0, [xz(p) for p in baies(-58.75)], 30.0 - 25.4 + 1.5, "negative")
entaille("Baies, face sud de la tour sud", "XZ", -25.0, [xz(p) for p in baies(-58.25)], 25.0 - 20.4 + 1.5)
entaille("Baies, face sud de la tour nord", "XZ", 2.1, [xz(p) for p in baies(-58.75)], 6.2 - 2.1 + 1.5)
entaille("Baies, face nord de la tour sud", "XZ", 2.1, [xz(p) for p in baies(-58.25)], 2.1 + 2.0 + 1.5, "negative")
entaille("Baies, faces est des tours", "YZ", -44.0, baies(TN) + baies(TS), 7.0, "negative")
# Fenêtres hautes entre les arcs-boutants (largeur 3 m, de 22,8 à 32,4 m)
mil = lambda pos: [(a + b) / 2 for a, b in zip(pos, pos[1:])]
fen = lambda us_: [xz(ogive(u, 3.0, 29.8, 2.6, 22.8)) for u in us_]
nn, ns, cn, cs = (COTES[n][0] for n in ("Nef nord", "Nef sud", "Chœur nord", "Chœur sud"))
entaille("Fenêtres hautes, côté nord", "XZ", 14.0, fen(mil(nn) + mil(cn) + [cn[0] - 2.6]), 1.0, "negative")
entaille("Fenêtres hautes, nef sud", "XZ", -8.0, fen(mil(ns)), 1.0)
entaille("Fenêtres hautes, chœur sud", "XZ", -6.0, fen(mil(cs)), 1.0)
# Transept : pignons au-dessus du faîtage, roses, portails, tourelles d'angle
NORD, SUD = 29.4, -22.6                 # faces des bras (emprise OSM, portails compris)
pig = xz([(1 - 7.8, GOUT), (1 + 7.8, GOUT), (1, 46.8)])
esquisse(C, "Pignon nord", "XZ", NORD - 1.4, [pig])
C.append({"command": "solid.extrude", "params": {"sketch": "Pignon nord", "distance": 1400, "name": "Pignon nord", **op_de("Pierre")}})
esquisse(C, "Pignon sud", "XZ", SUD, [pig])
C.append({"command": "solid.extrude", "params": {"sketch": "Pignon sud", "distance": 1400, "name": "Pignon sud", **op_de("Pierre")}})
entaille("Rose nord", "XZ", NORD + 5.0, [xz(cercle(1.0, 26.5, 6.45))], 5.0 + 1.0, "negative")
entaille("Portail nord", "XZ", NORD + 5.0, [xz(ogive(1.0, 6.0, 9.5, 3.8, Z0))], 5.0 + 1.6, "negative")
entaille("Rose sud", "XZ", SUD - 5.0, [xz(cercle(1.0, 26.5, 6.45))], 5.0 + 1.0)
entaille("Portail sud", "XZ", SUD - 5.0, [xz(ogive(1.0, 6.0, 9.5, 3.8, Z0))], 5.0 + 1.6)
for nom, (cx, cy) in {"NO": (-8.2, NORD - 1.2), "NE": (10.2, NORD - 1.2), "SO": (-8.2, SUD + 1.2), "SE": (10.2, SUD + 1.2)}.items():
    prisme(C, f"Tourelle {nom} du transept", box(cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2), 44.0, "Pierre")
    pinacle(C, f"Flèche de la tourelle {nom}", cx, cy, 2.4, 44.0, 8.0, "Pierre")

for nom, L in (("a", A), ("b", B), ("c", C)):
    json.dump({"commands": L}, open(f"{T}/nd2-{nom}.json", "w"))
print(len(A), len(B), len(C), "commandes ;", k, "arcs-boutants")
