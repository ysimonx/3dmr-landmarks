"""Opéra de Sydney (Jørn Utzon, 1957-1973), d'après la géométrie d'Utzon et le plan des coques OSM.

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM relation/9596872
(151.2151244, -33.8571126) au sol du parvis.
- Chaque demi-coque est un triangle sphérique découpé dans une sphère de 75,2 m de rayon (« solution
  sphérique » de 1961) : pointe T et arrière K sur l'arête (plan vertical de l'axe de la salle), pied F
  (piédestal) sur le podium. Ses bords T→F et K→F sont des nervures, donc des arcs de grands cercles : les
  plans (C, F, T) et (C, F, K) passent par le centre C de la sphère.
- Plan : sommets et bords relevés sur les building:part du toit OSM (14 relations, 265 chemins, tracés
  d'après Nearmap) ; l'arête des deux moitiés est prise au milieu de la bande de faîtage OSM (1,3 m).
- Hauteurs : seules les inconnues qui restent une fois le plan fixé. Ajustées en moindres carrés pour que
  les bords OSM soient des grands cercles (op_sphere.py) ; les deux moitiés, ajustées séparément, donnent
  la même hauteur à 0,3 m près. Coque nord principale de la salle de concert : pointe à 56,5 m au-dessus du
  podium. Point culminant publié 67 m au-dessus de la mer, parvis à 4 m (Wikipédia) : podium à 6,5 m.
  Restaurant et coque N2 du théâtre (bords trop droits pour l'ajustement) : hauteurs fixées par
  proportion.
- Podium = emprise OSM, granit rose de Tarana ; vitrages en verre sombre ; tuiles blanc cassé.
"""
import json, math, sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
from sclib import Script, mm
from local import vers_local
from vue3d.modeles3d import emprises

D = __import__('os').environ.get('WORK', 'work') + '/op/'
R, EP, Z0 = 75.2, 1.2, 6.5
L0, B0 = json.load(open(D + 'ancre.json'))['ancre']
fit = json.load(open(D + 'coques_fit.json'))
s = Script(0.0)

# --- podium
p = emprises(json.load(open(D + 'el.json')))[0]
X, Y = vers_local(np.array(p.exterior.xy[0]), np.array(p.exterior.xy[1]), L0, B0)
s.prisme("Podium", "Podium", [[(float(x), float(y)) for x, y in zip(X[:-1], Y[:-1])]], -1.0, Z0, monde=True)

V = lambda *a: np.array(a, float)
def unit(v): return v / np.linalg.norm(v)
def sphere3(P1, P2, P3, pres):
    """Centre de la sphère de rayon R passant par trois points, du côté du point `pres`."""
    a, b = P2 - P1, P3 - P1; n = np.cross(a, b)
    cc = P1 + (np.dot(b, b) * np.cross(n, a) + np.dot(a, a) * np.cross(b, n)) / (2 * np.dot(n, n))
    rc2 = np.dot(cc - P1, cc - P1); h = math.sqrt(max(R * R - rc2, 0)); n = unit(n)
    c1, c2 = cc + h * n, cc - h * n
    return c1 if np.linalg.norm(c1 - pres) < np.linalg.norm(c2 - pres) else c2
def coupe_demi_espace(corps, O, n_enlever, nom):
    """Retire le demi-espace du côté n_enlever du plan passant par O."""
    n = unit(n_enlever); u = unit(np.cross(n, V(0, 0, 1)) if abs(n[2]) < 0.9 else np.cross(n, V(1, 0, 0))); v = np.cross(n, u)
    e = s.esq({"origin": [mm(c) for c in O], "x_dir": list(map(float, u)), "y_dir": list(map(float, v))},
              [[(-250, -250), (250, -250), (250, 250), (-250, 250)]])
    s.L.append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(250), "name": nom, "operation": "cut", "targets": [corps]}})
def plaque(nom, corps, pts, ep=0.25):
    """Plaque plane mince sur trois points ou plus (coplanaires)."""
    P = [np.array(q, float) for q in pts]; n = unit(np.cross(P[1] - P[0], P[2] - P[0])); u = unit(P[1] - P[0]); v = np.cross(n, u)
    loc = [(float(np.dot(q - P[0], u)), float(np.dot(q - P[0], v))) for q in P]
    e = s.esq({"origin": [mm(c) for c in P[0]], "x_dir": list(map(float, u)), "y_dir": list(map(float, v))}, [loc])
    s.L.append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(ep), "direction": "symmetric", "name": nom, **s.op(corps)}})

n_coques = 0
def demi_coque(nom, T, K, F, C, plan_axe_n):
    """Sphère creuse limitée par le plan de l'axe (garde F), le plan avant (C,F,T : garde K), le plan arrière
    (C,F,K : garde T) et le podium."""
    global n_coques
    n_coques += 1; corps = f"Coque {n_coques}"
    s.L.append({"command": "solid.sphere", "params": {"radius": mm(R), "center": [mm(c) for c in C], "operation": "new", "body_name": corps, "name": nom}})
    s.L.append({"command": "solid.sphere", "params": {"radius": mm(R - EP), "center": [mm(c) for c in C], "operation": "cut", "targets": [corps], "name": nom + " (creux)"}})
    na = plan_axe_n if np.dot(F - T, plan_axe_n) < 0 else -plan_axe_n          # côté opposé à F
    coupe_demi_espace(corps, T, na, nom + " axe")
    nf = np.cross(F - C, T - C); nf = nf if np.dot(K - C, nf) < 0 else -nf     # côté opposé à K
    coupe_demi_espace(corps, C, nf, nom + " avant")
    nk = np.cross(F - C, K - C); nk = nk if np.dot(T - C, nk) < 0 else -nk
    coupe_demi_espace(corps, C, nk, nom + " arrière")
    coupe_demi_espace(corps, V(0, 0, Z0 - 0.3), V(0, 0, -1), nom + " podium")
    return corps

def miroir(P, A, nb):
    return P - 2 * np.dot(P - A, nb) * nb
COQUES = {  # paire : (gauche, droite) dans coques_fit, hauteurs retenues (pointe, arrière)
    'O-S1': (23.0, 28.65), 'O-N1': (56.5, 25.0), 'O-N2': (41.0, 39.1), 'O-N3': (33.4, 34.0),
    'E-S1': (25.45, 19.05), 'E-N1': (52.75, 19.7), 'E-N2': (45.0, 42.0), 'E-N3': (37.85, 33.35),
    'R-S1': (21.0, 17.0), 'R-N1': (18.0, 17.0),
}
# centres de l'ajustement contraint (centre sous le podium) quand le premier ajustement a divergé
GUIDES = {'O-N2': (32.3, 52.8, -18.8), 'O-N3': (35.0, 69.4, -23.2), 'E-N2': (100.0, 40.0, -10.0), 'E-N3': (103.4, 41.4, -15.9)}
geo = {}
for paire, (zt, zk) in COQUES.items():
    g, d = fit[paire + 'g'], fit[paire + 'd']
    Tm = (np.array(g['T']) + np.array(d['T'])) / 2; Km = (np.array(g['K']) + np.array(d['K'])) / 2
    ax = unit(Tm - Km); nb = np.array([-ax[1], ax[0]])
    Fg = np.array(g['F']); Fd = miroir(np.array(d['F']), Km, nb); F = (Fg + Fd) / 2
    T3, K3, F3 = V(*Tm, Z0 + zt), V(*Km, Z0 + zk), V(*F, Z0)
    Cfit = V(*GUIDES.get(paire, g['C'])); Cfit[2] += Z0
    C = sphere3(T3, K3, F3, Cfit)
    nb3 = V(nb[0], nb[1], 0)
    corps_g = demi_coque(paire + " gauche", T3, K3, F3, C, nb3)
    mir = lambda P: np.concatenate([miroir(P[:2], Km, nb), P[2:]])
    Fm, Cm = mir(F3), mir(C)
    corps_d = demi_coque(paire + " droite", T3, K3, Fm, Cm, nb3)
    geo[paire] = dict(T=T3, K=K3, F=F3, C=C, Fm=Fm, Cm=Cm, nb=nb3, Km=Km)
    print(paire, 'C', np.round(C, 1), 'écart au C ajusté', round(float(np.linalg.norm(C - Cfit)), 2), file=sys.stderr)

# --- vitrages des ouvertures : dans le plan avant, en retrait de 1,5 m, sous l'arc de la coque
def vitrage(nom, T, F, C, K, nb):
    nf = unit(np.cross(F - C, T - C)); nf = nf if np.dot(K - C, nf) > 0 else -nf   # vers K
    d = 1.5; Cp = C + d * nf; r = math.sqrt((R - EP) ** 2 - d * d)
    # repère du plan : u horizontal, v dans le plan
    u = unit(np.cross(nf, V(0, 0, 1))); v = np.cross(nf, u)
    if v[2] < 0: u, v = -u, -v
    loc = lambda P: np.array([np.dot(P - Cp, u), np.dot(P - Cp, v)])
    Fl, Tl = loc(F + d * nf), loc(T + d * nf)
    a0, a1 = math.atan2(Fl[1], Fl[0]), math.atan2(Tl[1], Tl[0])
    if abs(a1 - a0) > math.pi: a1 += -2 * math.pi if a1 > a0 else 2 * math.pi
    arc = [r * np.array([math.cos(a0 + (a1 - a0) * i / 24), math.sin(a0 + (a1 - a0) * i / 24)]) for i in range(25)]
    # pied de la verticale de l'axe dans ce plan, au podium
    z0 = np.dot(V(0, 0, Z0) - Cp, v) if False else None
    pts3 = [Cp + p[0] * u + p[1] * v for p in arc]
    # descendre de T à la verticale (dans le plan de l'axe) jusqu'au podium : point du plan, sur l'axe, z = Z0
    Tb = pts3[-1].copy()
    # intersection de la droite {plan vitrage} ∩ {plan axe} ∩ {z = Z0}
    A = np.array([nf, nb, V(0, 0, 1)]); bvec = np.array([np.dot(nf, Cp), np.dot(nb, T), Z0])
    Pb = np.linalg.solve(A, bvec)
    pts3 = [q for q in pts3 if q[2] >= Z0 - 0.01] + [Pb]
    plaque(nom, "Vitrages", pts3, ep=0.15)

for paire, g in geo.items():
    for cote, (F, C) in (("g", (g['F'], g['C'])), ("d", (g['Fm'], g['Cm']))):
        try: vitrage(f"Vitrage {paire}{cote}", g['T'], F, C, g['K'], g['nb'])
        except Exception as e: print('vitrage', paire, cote, e, file=sys.stderr)


# --- coques latérales du faîte (entre la coque sud et la grande coque nord de chaque salle) et vitrages
#     entre coques : relations OSM round (tuiles) et spherical (verre) autour du faîte
def coque_laterale(nom, A, P1, P2):
    global n_coques
    n_coques += 1; corps = f"Coque {n_coques}"
    dehors = np.concatenate([(P1[:2] + P2[:2]) / 2 - A[:2], [0.0]]); dehors = unit(dehors) + V(0, 0, 0.6)
    g = (A + P1 + P2) / 3
    C = sphere3(A, P1, P2, g - 60 * unit(dehors))
    s.L.append({"command": "solid.sphere", "params": {"radius": mm(R), "center": [mm(c) for c in C], "operation": "new", "body_name": corps, "name": nom}})
    s.L.append({"command": "solid.sphere", "params": {"radius": mm(R - EP), "center": [mm(c) for c in C], "operation": "cut", "targets": [corps], "name": nom + " (creux)"}})
    n1 = np.cross(A - C, P1 - C); n1 = n1 if np.dot(P2 - C, n1) < 0 else -n1
    coupe_demi_espace(corps, C, n1, nom + " bord 1")
    n2 = np.cross(A - C, P2 - C); n2 = n2 if np.dot(P1 - C, n2) < 0 else -n2
    coupe_demi_espace(corps, C, n2, nom + " bord 2")
    coupe_demi_espace(corps, V(0, 0, Z0 - 0.3), V(0, 0, -1), nom + " podium")
P = lambda x, y, h=0.0: V(x, y, Z0 + h)
AO, AE = P(-14.16, 0.94, 26.0), P(27.0, -0.06, 19.5)
coque_laterale("Coque latérale ouest g", AO, P(-29.98, -15.97), P(-34.58, 0.88))
coque_laterale("Coque latérale ouest d", AO, P(0.35, -17.06), P(6.21, -0.58))
coque_laterale("Coque latérale est g", AE, P(11.34, -6.6), P(12.8, 5.1))
coque_laterale("Coque latérale est d", AE, P(32.35, -16.08), P(40.23, -7.29))
o, e = geo['O-S1'], geo['E-S1']; on, en = geo['O-N1'], geo['E-N1']
VERRES = [
    (o['K'], o['F'], P(-29.98, -15.97)), (o['K'], P(-29.98, -15.97), AO),
    (o['K'], o['Fm'], P(0.35, -17.06)), (o['K'], P(0.35, -17.06), AO),
    (P(-34.58, 0.88), AO, P(-35.84, 2.35)), (P(6.21, -0.58), P(7.57, 0.8), AO),
    (AO, P(-35.84, 2.35), P(-34.21, 14.41)), (AO, P(7.57, 0.8), P(6.77, 12.94)),
    (e['K'], e['F'], P(11.34, -6.6)), (e['K'], P(11.34, -6.6), AE),
    (e['K'], e['Fm'], P(32.35, -16.08)), (e['K'], P(32.35, -16.08), AE),
    (AE, P(12.8, 5.1), P(12.34, 7.05)), (P(40.23, -7.29), P(41.97, -6.33), AE),
    (AE, P(12.34, 7.05), P(17.16, 16.12)), (AE, P(41.97, -6.33), P(45.69, 3.22)),
]
for i, tri in enumerate(VERRES): plaque(f"Verre du faîte {i + 1}", "Vitrages", tri, ep=0.15)
BANDES = [
    (AO, on['K'], on['F']), (AO, on['F'], P(-34.21, 14.41)), (AO, on['K'], on['Fm']), (AO, on['Fm'], P(6.77, 12.94)),
    (AE, en['K'], en['F']), (AE, en['F'], P(17.16, 16.12)), (AE, en['K'], en['Fm']), (AE, en['Fm'], P(45.69, 3.22)),
]
for i, tri in enumerate(BANDES): plaque(f"Bande carrelée {i + 1}", "Bandes", tri, ep=0.6)

# --- marches monumentales : 20 marches de 0,325 m sur 1,1 m, le long du bord sud (sommets OSM 2 → 0)
MA, MB = np.array([-29.2, -79.2]), np.array([19.3, -90.7])
ee = (MB - MA) / np.linalg.norm(MB - MA); nn = np.array([-ee[1], ee[0]])
if nn[1] < 0: nn = -nn
NM, HM, GM = 20, Z0 / 20, 1.1
for j in range(1, NM):
    d = j * GM
    poly = [MA - 3 * ee - 2 * nn, MB + 6 * ee - 2 * nn, MB + 6 * ee + d * nn, MA - 3 * ee + d * nn]
    s.prisme(f"Marche {j}", "Podium", [[(float(q[0]), float(q[1])) for q in poly]], j * HM, (j + 1) * HM, operation="cut", monde=True)

s.couleur([f"Coque {i}" for i in range(1, n_coques + 1)], "#f1eee4", "Tuiles de Höganäs", rugo=0.35)
s.couleur(["Bandes"], "#f1eee4", "Tuiles (bandes)", rugo=0.35)
s.couleur(["Podium"], "#c2a596", "Granit de Tarana", rugo=0.9)
s.couleur(["Vitrages"], "#26333d", "Verre teinté", metal=0.3, rugo=0.15)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
