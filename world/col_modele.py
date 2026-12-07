"""Colisée (amphithéâtre Flavien, 70-80), d'après les cotes publiées et l'emprise OSM relation/1834818
(pas de LiDAR libre lisible en ligne en Italie).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (12.4923463, 41.8902669),
au niveau du sol.
- Ellipse extérieure 188 × 156 m, arène 86 × 54 m (publiées) : l'arène est l'ellipse extérieure
  décalée de 51 m vers l'intérieur, à 0,0 m près aux sommets des axes.
- Ellipse ajustée sur l'arc nord de l'emprise OSM, celui où l'anneau extérieur subsiste (70 points,
  axes imposés 188 × 156) : centre (−2,72 ; −7,93) par rapport à l'ancre, grand axe au cap 108,3°,
  écart quadratique 0,38 m, au plus 1,55 m. L'arc conservé va du paramètre −169,4° à −14,9°
  (bouts mesurés sur l'emprise : 34 travées de 80) ; ailleurs l'emprise suit l'anneau intérieur,
  12 à 15 m en retrait (mesuré) : posé à 13,5 m.
- Façade : trois ordres d'arcades (toscan, ionique, corinthien) de 80 arches et un attique à
  pilastres, fenêtres une travée sur deux et consoles des mâts du velarium (trois par travée) ;
  ordres de 10,50, 11,85 et 11,60 m, attique jusqu'à 48,5 m (hauteur actuelle publiée).
- Éperons de brique aux deux bouts de l'arc : Stern (1806) à l'est, Valadier (1820-1826) à l'ouest.
- Cavea en ruine : gradins réduits à cinq paliers concentriques, murs rayonnants aux limites des
  travées ; arène découverte sur l'hypogée (6 m sous l'arène), plancher reconstitué au bout est.
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, mm

A, B = 94.0, 78.0
CX, CY, CAP = -2.72, -7.93, 108.32
T1, T2 = math.radians(-169.4), math.radians(-14.9)          # arc nord conservé
s = Script(CAP, (CX, CY))

def P(t, d=0.0):
    """Point (a, b) de l'ellipse extérieure au paramètre t, décalé de d vers l'intérieur."""
    n = (math.cos(t) / A, math.sin(t) / B); l = math.hypot(*n)
    return (A * math.cos(t) - d * n[0] / l, B * math.sin(t) - d * n[1] / l)
def N(t):
    n = (math.cos(t) / A, math.sin(t) / B); l = math.hypot(*n); return (n[0] / l, n[1] / l)
def Tg(t):
    v = (-A * math.sin(t), B * math.cos(t)); l = math.hypot(*v); return (v[0] / l, v[1] / l)
def ab_monde(v):   # direction (a, b) → direction monde (x, y)
    return (v[0] * s.ea[0] + v[1] * s.eb[0], v[0] * s.ea[1] + v[1] * s.eb[1])

# abscisse curviligne : 80 travées égales, une travée centrée sur le grand axe (t = 0)
TT = [-math.pi + 2 * math.pi * i / 20000 for i in range(20001)]
S = [0.0]
for i in range(1, len(TT)):
    a0, b0 = P(TT[i - 1]); a1, b1 = P(TT[i]); S.append(S[-1] + math.hypot(a1 - a0, b1 - b0))
LT = S[-1]; S0 = S[10000]
def t_de_s(x):
    x = (x + S0) % LT
    lo, hi = 0, len(S) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if S[m] <= x: lo = m
        else: hi = m
    return TT[lo] + (TT[hi] - TT[lo]) * (x - S[lo]) / (S[hi] - S[lo])
BAIE = LT / 80
centres = [t_de_s(k * BAIE) for k in range(80)]
limites = [t_de_s((k + 0.5) * BAIE) for k in range(80)]
def dans(t, ta, tb, marge=0.0):
    """t dans l'arc [ta, tb] parcouru dans le sens croissant (modulo 2π)."""
    L = (tb - ta) % (2 * math.pi); x = (t - ta) % (2 * math.pi)
    return marge <= x <= L - marge

def bande(ta, tb, d0, d1, pas=math.radians(1.0)):
    while tb < ta: tb += 2 * math.pi
    n = max(2, int(abs(tb - ta) / pas) + 1)
    ts = [ta + (tb - ta) * i / (n - 1) for i in range(n)]
    return [P(t, d0) for t in ts] + [P(t, d1) for t in ts[::-1]]
def anneau(d0, d1, n=360):
    ts = [2 * math.pi * i / n for i in range(n)]
    return [[P(t, d0) for t in ts], [P(t, d1) for t in ts][::-1]]
def courbe(d, n=360):
    return [P(2 * math.pi * i / n, d) for i in range(n)]

def coupe_verticale(nom, cibles, t, d, boucles, epaisseur):
    """Esquisse dans le plan vertical tangent à l'ellipse en (t, d), extrudée en travers (le long de la normale)."""
    a, b = P(t, d); o = s.xy(a, b)
    e = s.esq({"origin": [mm(o[0]), mm(o[1]), 0], "x_dir": [*ab_monde(Tg(t)), 0.0], "y_dir": [0.0, 0.0, 1.0]}, boucles)
    s.L.append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(epaisseur), "direction": "symmetric",
                                                       "name": nom, "operation": "cut", "targets": cibles}})
def arc_plein(w, z0, zn, n=10):
    """Arche en plein cintre : largeur w, du bas z0, naissance zn ; coordonnées (x, z)."""
    r = w / 2
    return [(-r, z0), (r, z0)] + [(r * math.cos(math.pi * i / n), zn + r * math.sin(math.pi * i / n)) for i in range(n + 1)]

# ---------------------------------------------------------------- ruines (cavea, anneau intérieur, arène)
R = "Ruines"
s.prisme("Arène basse", R, [courbe(51.0)], -7.0, -6.0)
s.prisme("Podium", R, anneau(47.0, 51.0), -7.0, 4.0)
PALIERS = [(40.0, 47.0, 6.5), (32.0, 40.0, 11.0), (24.0, 32.0, 16.5), (16.5, 24.0, 22.0)]
for i, (d0, d1, h) in enumerate(PALIERS):
    s.prisme(f"Palier {i + 1}", R, anneau(d0, d1), -1.0, h)
# murs rayonnants aux limites des travées, en saillie de 2,5 m sur chaque palier (la ruine des voûtes)
for i, (d0, d1, h) in enumerate(PALIERS + [(47.0, 51.0, 4.0)]):
    murs = []
    for t in limites:
        ta, tb = t - 0.4 / 70, t + 0.4 / 70
        murs.append([P(ta, d0 + 0.2), P(tb, d0 + 0.2), P(tb, d1 - 0.2), P(ta, d1 - 0.2)])
    s.prisme(f"Murs rayonnants {i + 1}", R, murs, h - 0.2, h + (2.5 if i < 4 else 1.2))
# arc nord : les galeries derrière la façade, voûtées jusqu'au troisième ordre
s.prisme("Galeries nord", R, [bande(T1, T2, 2.3, 16.6)], -1.0, 33.0)
# arc sud : l'anneau intérieur, à nu depuis la chute de l'anneau extérieur, ruiné au-dessus du deuxième ordre
TS1, TS2 = T2, T1 + 2 * math.pi
s.prisme("Anneau intérieur", R, [bande(TS1, TS2, 13.5, 16.6)], -1.0, 24.0)
RUINE = [3.0, 6.5, 1.5, 8.0, 4.5, 0.0, 5.5, 2.0, 7.0, 3.5]
groupes = {}
sud = [k for k in range(80) if dans(centres[k], TS1, TS2, 0.03)]
for j, k in enumerate(sud):
    h = RUINE[(j // 3) % len(RUINE)]
    if h > 0:
        ta, tb = limites[k - 1], limites[k]
        if dans(ta, TS1, TS2) and dans(tb, TS1, TS2):
            groupes.setdefault(h, []).append(bande(ta, tb, 13.5, 16.6, math.radians(0.5)))
for h, bl in sorted(groupes.items()):
    s.prisme(f"Ruine à {24 + h:.1f} m", R, bl, 23.8, 24.0 + h)
for j, k in enumerate(sud):
    zt = 24.0 + RUINE[(j // 3) % len(RUINE)]
    boucles = [arc_plein(4.0, -0.5, 5.0)]
    if zt > 19.5: boucles.append(arc_plein(4.0, 11.6, 16.0))
    coupe_verticale(f"Arches intérieures {k}", [R], centres[k], 15.0, boucles, 6.0)
# hypogée : murs parallèles au grand axe, dans l'arène retraitée de 3 m ; plancher reconstitué au bout est
murs = []
for bb in (2.2, 5.5, 9.0, 12.5, 16.0, 19.5, 22.5):
    for sg in (-1, 1):
        y0, y1 = sg * bb - 0.45, sg * bb + 0.45
        ym = max(abs(y0), abs(y1))
        if ym >= 24.0: continue
        am = 40.0 * math.sqrt(1 - (ym / 24.0) ** 2)
        murs.append([(-am, y0), (am, y0), (am, y1), (-am, y1)])
s.prisme("Murs de l'hypogée", R, murs, -6.2, -0.3)
arene = courbe(51.0, 720)
plancher = [p for p in arene if p[0] >= 24.0]
plancher.sort(key=lambda p: math.atan2(p[1], p[0]))
s.prisme("Plancher reconstitué", "Plancher", [plancher], -0.4, 0.0)

# ---------------------------------------------------------------- façade de l'arc nord
F = "Façade"
s.prisme("Mur extérieur", F, [bande(T1, T2, 0.0, 2.4)], -1.0, 48.5)
for i, (z0, z1, sail) in enumerate([(9.3, 10.5, 0.45), (21.1, 22.35, 0.45), (32.7, 33.95, 0.45), (33.95, 34.9, 0.2), (47.4, 48.5, 0.6)]):
    s.prisme(f"Corniche {i + 1}", F, [bande(T1, T2, -sail, 1.0)], z0, z1)
nord = [k for k in range(80) if dans(centres[k], T1, T2, 0.045)]
bornes = [k for k in range(80) if dans(limites[k], T1, T2, 0.02)]
def demi_colonne(t, r, n=10):
    a, b = P(t); nx, ny = N(t); tx, ty = Tg(t)
    pts = [(a + nx * 0.3 + tx * r, b + ny * 0.3 + ty * r)]
    for i in range(n + 1):
        u = math.pi * i / n
        pts.append((a - nx * r * math.sin(u) + tx * r * math.cos(u), b - ny * r * math.sin(u) + ty * r * math.cos(u)))
    pts.append((a + nx * 0.3 - tx * r, b + ny * 0.3 - ty * r))
    return pts
for i, (z0, z1, r) in enumerate([(-1.0, 9.3, 0.48), (10.5, 21.1, 0.45), (22.35, 32.7, 0.42)]):
    s.prisme(f"Demi-colonnes {i + 1}", F, [demi_colonne(limites[k], r) for k in bornes], z0, z1)
def pilastre(t, w=0.9, sail=0.25):
    a, b = P(t); nx, ny = N(t); tx, ty = Tg(t)
    return [(a + nx * 0.3 + tx * w / 2, b + ny * 0.3 + ty * w / 2), (a - nx * sail + tx * w / 2, b - ny * sail + ty * w / 2),
            (a - nx * sail - tx * w / 2, b - ny * sail - ty * w / 2), (a + nx * 0.3 - tx * w / 2, b + ny * 0.3 - ty * w / 2)]
s.prisme("Pilastres de l'attique", F, [pilastre(limites[k]) for k in bornes], 34.9, 47.4)
consoles = []
for k in nord:
    for dx in (-2.2, 0.0, 2.2):
        t = centres[k] + dx / BAIE * (limites[k] - centres[k]) * 2
        consoles.append(pilastre(t, 0.5, 0.5))
s.prisme("Consoles du velarium", F, consoles, 44.6, 45.3)
for k in nord:
    boucles = [arc_plein(4.2, -0.5, 4.95), arc_plein(4.2, 12.1, 16.3), arc_plein(4.2, 23.95, 28.0)]
    if k % 2 == 0:
        boucles.append([(-0.75, 38.0), (0.75, 38.0), (0.75, 40.4), (-0.75, 40.4)])
    coupe_verticale(f"Arches {k}", [F, R], centres[k], 3.2, boucles, 6.4)

# ---------------------------------------------------------------- éperons de brique
def eperon(nom, t, sens, profil):
    a, b = P(t, 8.3); o = s.xy(a, b); tx, ty = Tg(t)
    e = s.esq({"origin": [mm(o[0]), mm(o[1]), 0], "x_dir": [*ab_monde((sens * tx, sens * ty)), 0.0], "y_dir": [0.0, 0.0, 1.0]}, [profil])
    s.L.append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(17.2), "direction": "symmetric",
                                                       "name": nom, **s.op("Éperons")}})
eperon("Éperon Stern", T2, 1, [(-0.5, -1.0), (13.0, -1.0), (2.0, 46.0), (-0.5, 48.0)])
eperon("Éperon Valadier", T1, -1, [(-0.5, -1.0), (11.0, -1.0), (11.0, 10.5), (8.0, 10.5), (8.0, 22.35), (5.0, 22.35),
                                   (5.0, 33.95), (2.5, 33.95), (2.5, 46.0), (-0.5, 48.0)])

s.couleur([F], "#d9cdb2", "Travertin", rugo=0.85)
s.couleur([R], "#b99c80", "Brique et tuf", rugo=0.9)
s.couleur(["Éperons"], "#a4684e", "Brique", rugo=0.9)
s.couleur(["Plancher"], "#8b6b4c", "Bois", rugo=0.8)
print(s.ecrire(sys.argv[1]), "commandes ;", len(nord), "travées au nord,", len(sud), "au sud", file=sys.stderr)
