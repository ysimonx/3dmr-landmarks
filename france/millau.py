"""Viaduc de Millau (2004) : relevé au LiDAR HD dans le repère du kit (X est, Y nord, Z haut, origine
l'ancre 44.0799985, 3.0225631 au RGE ALTI, 490,21 m).

Mesures (kits/viaduc-de-millau, lidar.npz, classe 17 du tablier, par tranches de 20 m) :
- axe du tablier x(y) en polynôme de degré 3 (résidu 0,32 m), rayon en plan 20,1 km (publié 20 km) ;
- dessus du tablier z(y) presque droit, pente 3,04 % (publiée 3,025 %), résidu 0,10 m ;
- largeur 31,2 m au LiDAR (publiée 32,05) ; épaisseur 4,2 m (publiée, le dessous n'est pas vu) ;
- pylônes centrés sur leur mât (points au-dessus de tablier + 70 m), sommet à tablier + 86,9 m pour
  les sept (publié 87) ; deux jambes de 5 m écartées de 6 m au tablier, jointes vers + 30 m, fût
  de 11 m à + 34 m réduit à 4,4 m à + 68 m, mât jusqu'au sommet ; 3,4 m d'épaisseur transversale ;
- piles : demi-largeur transversale 5,9 m sous le tablier + 0,02 m par mètre de descente (P2 :
  ± 11 m au pied), demi-longueur 6,5 m + 0,008 m/m (P2 : 17 m au pied) ; fendues en deux lames sur
  les 90 m du haut (vide de 2 à 4 m au LiDAR, 3 m ici) ; pied au sol LiDAR (classe 2) sous la pile ;
- haubans : le plus court touche le tablier à 35 m du pylône et le mât à + 44 m (pente relevée dans
  les tranches au-dessus du tablier), le plus long à 150 m ; 11 par côté et par pylône, dans le
  plan médian.
"""
import json, math, sys
import numpy as np

T = sys.argv[1]
S = __import__('os').environ.get('WORK', 'work') + '/'
f = np.load(S + 'millau_fits.npy'); PX, PZ = f[:4], f[4:].copy()
# Le calage z(y) suivait le 95e centile de chaque tranche (parapets, écrans) : la chaussée est 0,29 à
# 0,36 m dessous, la bande centrale 0,17 m (médianes, |t| < 15 m) ; 1re comparaison : écart médian +0,36 m.
PZ[-1] -= 0.32
MATS = list(np.load(S + 'millau_pyl.npy'))                 # y des mâts, du nord au sud (P1 … P7)
SOLS = [10.4, -136.8, -95.7, -0.9, 17.4, 47.3, 91.5]        # sol LiDAR sous chaque pile
EP = 4.2
def mm(v): return round(float(v) * 1000)
def P(yv): return np.array([np.polyval(PX, yv), yv, np.polyval(PZ, yv)])
def tangente(yv):
    d = np.array([np.polyval(np.polyder(PX), yv), 1.0, np.polyval(np.polyder(PZ), yv)]); return d / np.linalg.norm(d)
def horiz(yv):
    d = tangente(yv); d[2] = 0; return d / np.linalg.norm(d)
def lst(v): return [round(float(a), 6) for a in v]

lots = {k: [] for k in ("tablier", "piles", "haubans", "fin")}
lots["tablier"].append({"command": "new_design", "params": {}})
vus = set()
def op(c):
    if c in vus: return {"operation": "join", "targets": [c]}
    vus.add(c); return {"operation": "new", "body_name": c}
def esq(lot, nom, plan, boucles):
    L = lots[lot]
    L.append({"command": "sketch.create", "params": {"plane": plan, "name": f"Profil {nom}"}})
    for b in boucles: L.append({"command": "sketch.line", "params": {"points": [[mm(p), mm(q)] for p, q in b], "closed": True}})
    L.append({"command": "sketch.finish", "params": {}})

# --- Tablier : 25 tronçons droits (flèche de 6 cm sur 100 m), recouvrements de 0,15 m ---------
Y0, Y1, N = -1243.0, 1241.0, 25
SECTION = [(-16.0, -0.7), (-16.0, 1.2), (-15.7, 1.2), (-15.7, 0), (15.7, 0), (15.7, 1.2), (16.0, 1.2), (16.0, -0.7),
           (7.0, -EP), (-7.0, -EP)]
CHAUSSEE = [[(-15.2, 0), (-2.6, 0), (-2.6, 0.06), (-15.2, 0.06)], [(2.6, 0), (15.2, 0), (15.2, 0.06), (2.6, 0.06)]]
ys = np.linspace(Y0, Y1, N + 1)
for i in range(N):
    a, b = P(ys[i]), P(ys[i + 1]); d = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a)
    haut = np.array([0, 0, 1.0]) - d[2] * d; haut /= np.linalg.norm(haut)
    xd = np.cross(haut, d)                                   # x × y = d : l'extrusion suit l'axe
    o = a - 0.15 * d
    plan = {"origin": [mm(o[0]), mm(o[1]), mm(o[2])], "x_dir": lst(xd), "y_dir": lst(haut)}
    esq("tablier", f"Tablier {i + 1}", plan, [SECTION])
    lots["tablier"].append({"command": "solid.extrude", "params": {"sketch": f"Profil Tablier {i + 1}", "distance": mm(L + 0.3),
                                                                  "name": f"Tablier {i + 1}", **op("Tablier")}})
    esq("tablier", f"Chaussée {i + 1}", plan, CHAUSSEE)
    lots["tablier"].append({"command": "solid.extrude", "params": {"sketch": f"Profil Chaussée {i + 1}", "distance": mm(L + 0.3),
                                                                  "name": f"Chaussée {i + 1}", **op("Chaussée")}})
# Culées : sous les bouts du tablier, jusqu'au sol (sud : sol à 0,5 m sous le tablier en -1243,
# 4 m à -1220 ; nord : 8,4 m sous le tablier en 1241, 15 m à 1220).
for nom, ya, yb, sol in (("Culée sud", -1243.0, -1205.0, 178.0), ("Culée nord", 1215.0, 1241.0, 92.0)):
    pts = []
    for yv in np.linspace(ya, yb, 5):
        c = P(yv); n = np.cross(np.array([0, 0, 1.0]), horiz(yv))
        pts.append(c[:2] + 7.0 * n[:2])
    for yv in np.linspace(yb, ya, 5):
        c = P(yv); n = np.cross(np.array([0, 0, 1.0]), horiz(yv))
        pts.append(c[:2] - 7.0 * n[:2])
    zt = min(P(ya)[2], P(yb)[2]) - EP + 0.3
    esq("tablier", nom, "XY", [[(p[0], p[1]) for p in pts]])
    lots["tablier"].append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(zt - (sol - 2)),
                                                                  "start_offset": mm(sol - 2), "name": nom, **op("Piles")}})

# Chaque hauban est un corps : réunis, 142 cylindres disjoints rendaient chaque union plus lente
# (0,5 puis 2,7 s) et la 143e faisait échouer le contrôle du noyau (« Edge/Edge Gap »).
# --- Piles et pylônes ------------------------------------------------------------------
FENTE, DEMI_VIDE = 90.0, 1.5
for k, (yp, sol) in enumerate(zip(MATS, SOLS)):
    nom = f"P{k + 1}"
    c = P(yp); h = horiz(yp); n = np.cross(np.array([0, 0, 1.0]), h)
    top = c[2] - EP + 0.5; D = top - (sol - 3)
    hw = lambda d: 5.9 + 0.02 * d
    hl = lambda d: 6.5 + 0.008 * d
    o = [mm(c[0]), mm(c[1]), mm(top)]
    # profil en long (le long de l'axe) : la fente des 90 m du haut ; extrudé en travers
    # P7 (88 m) est moins haute que la fente : elle garde 15 m de fût plein au pied.
    fente = min(FENTE, D - 15)
    long_ = [(-hl(D), -D), (hl(D), -D), (hl(0), 0), (DEMI_VIDE, 0), (DEMI_VIDE, -fente), (-DEMI_VIDE, -fente),
             (-DEMI_VIDE, 0), (-hl(0), 0)]
    esq("piles", f"Pile {nom} en long", {"origin": o, "x_dir": lst(h), "y_dir": [0, 0, 1]}, [long_])
    lots["piles"].append({"command": "solid.extrude", "params": {"sketch": f"Profil Pile {nom} en long", "direction": "symmetric",
                                                                "distance": mm(2 * hw(D) + 2), "name": f"Pile {nom}",
                                                                "operation": "new", "body_name": f"Pile {nom}"}})
    trav = [(-hw(D), -D), (hw(D), -D), (hw(0), 0), (-hw(0), 0)]
    esq("piles", f"Pile {nom} en travers", {"origin": o, "x_dir": lst(n), "y_dir": [0, 0, 1]}, [trav])
    lots["piles"].append({"command": "solid.extrude", "params": {"sketch": f"Profil Pile {nom} en travers", "direction": "symmetric",
                                                                "distance": mm(2 * hl(D) + 2), "name": f"Pile {nom} effilée",
                                                                "operation": "intersect", "targets": [f"Pile {nom}"]}})
    # pylône en Y renversé, dans le plan vertical de l'axe, 3,4 m d'épaisseur
    pyl = [(-8, -1), (-3, -1), (0, 30), (3, -1), (8, -1), (5.5, 34), (2.2, 68), (1.6, 87.2), (-1.6, 87.2), (-2.2, 68), (-5.5, 34)]
    esq("piles", f"Pylône {nom}", {"origin": [mm(c[0]), mm(c[1]), mm(c[2])], "x_dir": lst(h), "y_dir": [0, 0, 1]}, [pyl])
    lots["piles"].append({"command": "solid.extrude", "params": {"sketch": f"Profil Pylône {nom}", "direction": "symmetric",
                                                                "distance": 3400, **op("Pylônes"), "name": f"Pylône {nom}"}})
    # haubans : 11 par côté, du mât (+44 à +66, sur la face du fût) au tablier (35 à 150 m)
    for s in (-1, 1):
        for i in range(11):
            ha = 44 + 2.2 * i; dd = 35 + 11.5 * i
            demi = 5.5 - (ha - 34) * 3.3 / 34
            A = c + s * demi * h + np.array([0, 0, ha])
            # point du tablier à dd mètres le long de l'axe
            yb = yp; rest = dd
            while rest > 0.5:
                pas = min(rest, 5.0); yb2 = yb + s * pas * horiz(yb)[1]; rest -= np.linalg.norm(P(yb2)[:2] - P(yb)[:2]); yb = yb2
            B = P(yb) + np.array([0, 0, 0.3])
            v = A - B; L = np.linalg.norm(v)
            # prisme hexagonal (r 0,25 m) : un solid.cylinder penché à plus d'un kilomètre de l'origine
            # est refusé par le noyau (« Bad Gap » de 6,6e-6 pour une tolérance de 5e-6).
            ax = v / L; e1 = np.cross(ax, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
            nomh = f"Hauban {nom} {'sn'[s > 0]}{i + 1}"
            hexa = [(0.25 * math.cos(math.pi * j / 3), 0.25 * math.sin(math.pi * j / 3)) for j in range(6)]
            esq("haubans", nomh, {"origin": [mm(B[0]), mm(B[1]), mm(B[2])], "x_dir": lst(e1), "y_dir": lst(e2)}, [hexa])
            lots["haubans"].append({"command": "solid.extrude", "params": {"sketch": f"Profil {nomh}", "distance": mm(L), "name": nomh,
                                                                          "operation": "new", "body_name": nomh}})

Pb = lambda m, r: {"metallic": m, "roughness": r, "dielectric_ior": 1.5}
lots["fin"] += [
    {"command": "appearance.assign", "params": {"bodies": ["Tablier"], "color": "#e9ebec", "name": "Acier peint blanc", "pbr": Pb(0, 0.5)}},
    {"command": "appearance.assign", "params": {"bodies": ["Chaussée"], "color": "#55585c", "name": "Enrobé", "pbr": Pb(0, 0.9)}},
    {"command": "appearance.assign", "params": {"bodies": ["Piles"] + [f"Pile P{k + 1}" for k in range(7)], "color": "#cfccc4",
                                                "name": "Béton", "pbr": Pb(0, 0.85)}},
    {"command": "appearance.assign", "params": {"bodies": ["Pylônes"], "color": "#f3f3f1", "name": "Acier blanc", "pbr": Pb(0, 0.45)}},
    {"command": "appearance.assign", "params": {"bodies": [f"Hauban P{k + 1} {c}{i + 1}" for k in range(7) for c in "ns" for i in range(11)], "color": "#eeeeea", "name": "Haubans", "pbr": Pb(0, 0.4)}},
]
for k, L in lots.items():
    json.dump({"commands": L}, open(f"{T}/millau-{k}.json", "w"))
    print(k, len(L), "commandes")
