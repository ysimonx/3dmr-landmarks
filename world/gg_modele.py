"""Golden Gate Bridge (1937), relevé au LiDAR USGS 3DEP CA_SanFrancisco_1_B23 (EPT), repère du kit
(X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM relation/21407754,
-122.4785742, 37.8199053, à la surface de l'eau, z LiDAR −0,04 m).

Mesures (gg/loc.npz, axe u le long du tablier, cap −5,29°, v en travers, axe des câbles v = +0,5) :
- tours : centres u −632,5 et +647,8 (travée 1 280,3 m, publiée 1 280,2) ; sommet 227,3 m
  (publié 227) ; jambes à gradins : en long ± 7,0 jusqu'à 121 m, ± 6,2 à 160, ± 5,3 à 192, ± 4,8 au
  sommet ; en travers face extérieure 17,7 → 16,2, intérieure 9,7 → 10,3 ; entretoises vues à
  120, 160, 192 et 222 m ; pile 19,5 × 40,5 m jusqu'à 15 m, socle ± 8,1 jusqu'à 20 m ;
- défense de la tour sud : anneau en amande ± 23,7 × ± 45 m, dessus à 4,45 m ;
- tablier : dessus en polynôme de degré 4 (résidu 0,18 m), 81,66 m au milieu, 66 m aux bouts ;
  largeur 26 m au LiDAR (publiée 27,4) ; poutres de rigidité 7,6 m (publiées 25 ft) ;
- câbles : plans à v = −13,2 et +14,2 (écart 27,4 m, publié 90 ft), Ø 0,92 m ; dessus relevé
  tous les 20 m, paraboles par travée ; suspentes tous les 15,24 m (50 ft) ;
- pylônes d'about : S1 u −986 → −974, ± 18,6, jusqu'à 74 m ; N1 u 985 → 999, jusqu'à 74 m.
"""
import json, math, sys
import numpy as np

T = sys.argv[1]
S = __import__('os').environ.get('WORK', 'work') + '/gg/'
d = np.load(S + 'loc.npz')
u, v, z, c, AX, MU = d['u'], d['v'], d['z'], d['c'], d['ax'], d['mu']
Z0 = -0.04
V0 = 0.5
US, UN = -632.5, 647.8
PT = np.load(S + 'tablier.npy')
def zt(a): return np.polyval(PT, a) - Z0
def mm(x): return round(float(x) * 1000)
def monde(a, b):                       # (u, v) → (x, y) en m
    return MU[0] + a * AX[0] - b * AX[1], MU[1] + a * AX[1] + b * AX[0]

# --- câbles : paraboles du centre (dessus − 0,46) ---------------------------------------
SELLE = 225.0 - Z0      # centre du câble sur la selle : dessus relevé à 225,5 m de part et d'autre
def releve(a0, a1, selles):
    us, zs = [], []
    for a in np.arange(a0, a1, 5.0):
        k = (np.abs(u - a) < 1.5) & (np.abs(np.abs(v - V0) - 13.7) < 2.0) & (z > 60)
        if k.sum() >= 4:
            us.append(a); zs.append(np.percentile(z[k], 99) - 0.46 - Z0)
    w = [1.0] * len(us) + [50.0] * len(selles)
    return np.polyfit(us + selles, zs + [SELLE] * len(selles), 2, w=w)
PM = releve(-600, 615, [US, UN]); PSS = releve(-950, -655, [US]); PSN = releve(670, 975, [UN])
def zc(a):
    if a <= US: return np.polyval(PSS, a)
    if a >= UN: return np.polyval(PSN, a)
    return np.polyval(PM, a)
# Raccord au sommet des tours : la selle est là où les paraboles des deux travées se rejoignent.
for ut, pc, ps in ((US, PM, PSS), (UN, PM, PSN)):
    print('selle', ut, round(np.polyval(pc, ut), 2), round(np.polyval(ps, ut), 2), file=sys.stderr)
UCS, UCN = -975.0, 989.0            # bouts des câbles, sur les pylônes d'about
print('câble milieu', round(min(np.polyval(PM, a) for a in np.arange(-600, 600)), 2), file=sys.stderr)

lots = {k: [] for k in ("tablier", "tours", "cables", "fin")}
lots["tablier"].append({"command": "new_design", "params": {}})
vus = set()
def op(nom):
    if nom in vus: return {"operation": "join", "targets": [nom]}
    vus.add(nom); return {"operation": "new", "body_name": nom}
n_esq = [0]
def esq(lot, plan, boucles):
    n_esq[0] += 1; nom = f"E{n_esq[0]}"
    L = lots[lot]
    L.append({"command": "sketch.create", "params": {"plane": plan, "name": nom}})
    for b in boucles:
        L.append({"command": "sketch.line", "params": {"points": [[mm(p), mm(q)] for p, q in b], "closed": True}})
    L.append({"command": "sketch.finish", "params": {}})
    return nom
def long_plan(vc):                     # plan vertical le long de l'axe, en v = vc : coordonnées (u, z)
    x, y = monde(0.0, vc)
    return {"origin": [mm(x), mm(y), 0], "x_dir": [float(AX[0]), float(AX[1]), 0.0], "y_dir": [0.0, 0.0, 1.0]}
def extr_long(lot, nom, corps, vc, epaisseur, boucles):
    e = esq(lot, long_plan(vc), boucles)
    lots[lot].append({"command": "solid.extrude", "params": {"sketch": e, "direction": "symmetric", "distance": mm(epaisseur),
                                                            "name": nom, **op(corps)}})
def boite(lot, nom, corps, ua, ub, va, vb, za, zb):     # prisme vertical aligné sur l'axe
    pts = [monde(ua, va), monde(ub, va), monde(ub, vb), monde(ua, vb)]
    e = esq(lot, "XY", [pts])
    lots[lot].append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(zb - za), "start_offset": mm(za),
                                                            "name": nom, **op(corps)}})
def poly_xy(lot, nom, corps, boucles_uv, za, zb):
    e = esq(lot, "XY", [[monde(a, b) for a, b in bl] for bl in boucles_uv])
    lots[lot].append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(zb - za), "start_offset": mm(za),
                                                            "name": nom, **op(corps)}})

# --- Tablier : vu de côté, dessus z(u), extrudé en travers -------------------------------
UA, UB = -974.0, 985.0
us_ = np.linspace(UA, UB, 197)
def bande(dz_haut, dz_bas, ua=UA, ub=UB, n=197):
    a = np.linspace(ua, ub, n)
    return [(x, zt(x) + dz_haut) for x in a] + [(x, zt(x) + dz_bas) for x in a[::-1]]
extr_long("tablier", "Dalle", "Tablier", V0, 26.0, [bande(0, -0.7)])
# Poutres de rigidité en treillis de Warren (panneaux de 7,62 m = 25 ft) : des jours triangulaires
# dans la tôle pleine, sinon le tablier paraît massif vu de côté.
def jours():
    hs, bs = -1.49, -6.8                     # dessous de la membrure haute, dessus de la basse
    a = np.arange(UA + 2.0, UB - 2.0, 7.62)
    tri = []
    for i in range(len(a) - 1):
        x0, x1 = a[i], a[i + 1]; xm = (x0 + x1) / 2
        if min(abs(xm - US), abs(xm - UN)) < 12: continue
        tri.append([(x0 + 1.0, zt(x0 + 1.0) + bs), (x1 - 1.0, zt(x1 - 1.0) + bs), (xm, zt(xm) + hs - 0.7)])
        if i + 1 < len(a) - 1:
            xn = (a[i + 1] + a[i + 2]) / 2
            if min(abs(xn - US), abs(xn - UN)) < 12: continue
            tri.append([(xm + 1.0, zt(xm + 1.0) + hs), (xn - 1.0, zt(xn - 1.0) + hs), (x1, zt(x1) + bs + 0.7)])
    return tri
for s in (-1, 1):                          # poutres de rigidité, sous les plans des câbles
    extr_long("tablier", f"Poutre {s}", "Tablier", V0 + s * 13.0, 0.9, [bande(-0.69, -7.6)] + jours())
    extr_long("tablier", f"Garde-corps {s}", "Tablier", V0 + s * 12.85, 0.25, [bande(1.25, -0.01)])
extr_long("tablier", "Chaussée", "Chaussée", V0, 18.9, [bande(0.06, -0.01)])
# entretoises de dessous, tous les 15,24 m (on les voit depuis l'eau)
for i, a in enumerate(np.arange(UA + 8, UB - 8, 15.24)):
    if min(abs(a - US), abs(a - UN)) < 9: continue
    pass  # gardées dans les poutres : un corps par entretoise alourdirait l'export pour rien

# --- Tours -----------------------------------------------------------------------------
GRADINS = [(20, 121, 7.0, 17.7, 9.7), (121, 160, 6.2, 17.4, 9.9), (160, 192, 5.3, 16.8, 10.3), (192, 224.5, 4.8, 16.2, 10.3)]
ENTRETOISES = [(62, 68, 6.5), (116.5, 123, 5.8), (155.5, 162, 5.0), (187.5, 194, 4.6), (218.5, 224.5, 4.5)]
for nt, ut in (("sud", US), ("nord", UN)):
    corps = f"Tour {nt}"
    # pile en béton, coins abattus, de −3 à 15 m ; socle des jambes jusqu'à 20 m
    a, b, ch = 9.75, 20.25, 2.0
    pile = [(ut - a + ch, V0 - b), (ut + a - ch, V0 - b), (ut + a, V0 - b + ch), (ut + a, V0 + b - ch), (ut + a - ch, V0 + b),
            (ut - a + ch, V0 + b), (ut - a, V0 + b - ch), (ut - a, V0 - b + ch)]
    poly_xy("tours", f"Pile {nt}", f"Pile {nt}", [pile], -3.0, 15.0)
    for s in (-1, 1):
        boite("tours", f"Socle {nt} {s}", corps, ut - 8.1, ut + 8.1, V0 + s * 9.0, V0 + s * 18.5, 15.0, 20.0)
        for k, (za, zb, du, ve, vi) in enumerate(GRADINS):
            boite("tours", f"Jambe {nt} {s} {k}", corps, ut - du, ut + du, V0 + s * vi, V0 + s * ve, za, zb)
        # capot des selles
        boite("tours", f"Selle {nt} {s}", corps, ut - 4.2, ut + 4.2, V0 + s * 10.8, V0 + s * 15.6, 224.5, 228.0)   # LiDAR 227,7-228
    for k, (za, zb, du) in enumerate(ENTRETOISES):
        boite("tours", f"Entretoise {nt} {k}", corps, ut - du, ut + du, V0 - 10.0, V0 + 10.0, za, zb)
    # portiques : jours des entretoises (le dessin Art déco, réduit à un évidement par entretoise)

# défense de la tour sud : anneau en amande (deux arcs de cercle de rayon 54,6 m)
def amande(demi_u, demi_v, n=24):
    R = (demi_v ** 2 + demi_u ** 2) / (2 * demi_u); off = R - demi_u
    t0 = math.asin(demi_v / R)
    cote1 = [(US - off + R * math.cos(t), V0 + R * math.sin(t)) for t in np.linspace(-t0, t0, n)]
    cote2 = [(US + off - R * math.cos(t), V0 - R * math.sin(t)) for t in np.linspace(-t0, t0, n)]
    return cote1[:-1] + cote2[:-1]
poly_xy("tours", "Défense", "Défense", [amande(23.7, 45.0), amande(21.2, 41.5)], -3.0, 4.45)

# pylônes d'about (béton)
sol_s = float(np.median(z[(c == 2) & (u > -995) & (u < -965) & (np.abs(v) < 30)])) - Z0
sol_n = 30.0 - Z0      # pied de N1 sur le versant (le sol sous le tablier n'est pas vu)
print('sols S1 N1', round(sol_s, 2), round(sol_n, 2), file=sys.stderr)
for nom, ua, ub, sol, demi in (("S1", -986.0, -974.0, sol_s, 18.6), ("N1", 985.0, 999.0, sol_n, 16.5)):
    boite("tours", f"Pylône {nom}", f"Pylône {nom}", ua, ub, V0 - demi, V0 + demi, sol - 1.0, 68.5)
    boite("tours", f"Pylône {nom} haut", f"Pylône {nom}", ua + 2, ub - 2, V0 - demi + 2.4, V0 + demi - 2.4, 68.5, 74.3)

# --- Câbles et suspentes ----------------------------------------------------------------
for s, nomc in ((-1, "est"), (1, "ouest")):
    vc = V0 + s * 13.7
    a = np.concatenate([np.linspace(UCS, US, 34), np.linspace(US, UN, 129)[1:], np.linspace(UN, UCN, 35)[1:]])
    ligne = [(x, zc(x)) for x in a]
    boucle = [(x, h + 0.46) for x, h in ligne] + [(x, h - 0.46) for x, h in ligne[::-1]]
    extr_long("cables", f"Câble {nomc}", "Câbles", vc, 0.92, [boucle])
    rects = []
    for x0, x1 in ((UCS, US), (US, UN), (UN, UCN)):
        for x in np.arange(x0 + 15.24, x1 - 7.0, 15.24):
            if abs(x - US) < 8 or abs(x - UN) < 8: continue
            hb, hh = zt(x) - 0.7, zc(x) - 0.3
            if hh - hb < 1.0: continue
            rects.append([(x - 0.12, hb), (x + 0.12, hb), (x + 0.12, hh), (x - 0.12, hh)])
    extr_long("cables", f"Suspentes {nomc}", "Câbles", vc, 0.24, rects)   # accrochées au câble : un seul corps
    print('suspentes', nomc, len(rects), file=sys.stderr)

Pb = lambda m, r: {"metallic": m, "roughness": r, "dielectric_ior": 1.5}
ORANGE = "#c0362c"
lots["fin"] += [
    {"command": "appearance.assign", "params": {"bodies": ["Tablier", "Tour sud", "Tour nord", "Câbles"],
                                                "color": ORANGE, "name": "International Orange", "pbr": Pb(0, 0.55)}},
    {"command": "appearance.assign", "params": {"bodies": ["Chaussée"], "color": "#4a4c4f", "name": "Enrobé", "pbr": Pb(0, 0.9)}},
    {"command": "appearance.assign", "params": {"bodies": ["Pile sud", "Pile nord", "Défense", "Pylône S1", "Pylône N1"],
                                                "color": "#c9c4b8", "name": "Béton", "pbr": Pb(0, 0.85)}},
]
for k, L in lots.items():
    json.dump({"commands": L}, open(f"{T}/gg-{k}.json", "w"))
    print(k, len(L), "commandes", file=sys.stderr)
