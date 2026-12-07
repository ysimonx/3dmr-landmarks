"""Pont de Brooklyn (1883), relevé au LiDAR USGS 3DEP NY_NewYorkCity (EPT ; classe 17 = tablier).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/375157262
(-73.9963554, 40.7056893) au niveau de l'eau (classe 9 : −0,6 m NAVD88).
Axe : a au cap 136,44° (de Manhattan vers Brooklyn), b à sa droite ; origine du repère (a, b) au
milieu des tours, (−0,75 ; −0,2) m de l'ancre.
- Tours (sommet dense à 83,0 m ; publiées 84,3 m au-dessus des hautes eaux) : 15,9 × 40,5 m au
  sommet ; centres à a = −241,6 et +244,6 (486,2 m d'axe en axe, portée publiée 486,3 m),
  b = +0,25 et −0,9. Deux arcs brisés par tour, où passent les chaussées, du tablier à 73 m
  (ouvertures publiées de 117 pieds au-dessus de la chaussée).
- Câbles (pics des points au-dessus de 48 m) : b = −14,7 ; −2,5 ; +1,0 ; +13,2. Point bas 50,5 m au
  milieu, 73 m à 40 m des tours : selles à 83,0 m. Travées de rive (283,5 m publiés) : 66,5 m à
  59,5 m des tours, jusqu'aux ancrages.
- Chaussée (médiane des points sur ±20 m de large) : 42,1 m au milieu, 38,8 à ±200, 36,6 à ±280,
  32,2 à ±400, 28,0 à ±524 ; promenade centrale (9 m) et six poutres de rigidité jusqu'à +4,3 m.
- Ancrages publiés : 36 × 39 m.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, arc_brise

s = Script(136.44, (-0.75, -0.2))
TOURS = [(-241.6, 0.25, -1), (244.6, -0.9, 1)]       # (a, b, sens vers l'ancrage)
AM, ZB, ZS = 1.5, 50.5, 83.0                         # milieu de la travée, point bas, selles
CABLES = [-14.7, -2.5, 1.0, 13.2]
RIVE = 283.5
ROUTE = [(0, 42.1), (120, 41.0), (200, 38.8), (280, 36.6), (400, 32.2), (524, 28.0), (600, 26.0)]
def route(a):
    a = abs(a)
    for (a0, z0), (a1, z1) in zip(ROUTE, ROUTE[1:]):
        if a <= a1: return z0 + (z1 - z0) * (a - a0) / (a1 - a0)
    return ROUTE[-1][1]
dessus = lambda a: route(a) + 4.3
def cable(a):
    at, _, d = TOURS[0] if a < AM else TOURS[1]
    if (a - at) * d <= 0:   # travée centrale
        return ZB + (ZS - ZB) * ((a - AM) / (TOURS[1][0] - AM if a > AM else AM - TOURS[0][0])) ** 2
    t = abs(a - at); return ZS - 0.3023 * t + 4.19e-4 * t * t
A_FIN = [TOURS[0][0] - RIVE - 36.0, TOURS[1][0] + RIVE + 36.0]
plan = lambda b: (s.xy(0.0, b) + (0.0,))

# tours de granit et de calcaire, légèrement fruitées, corniche, deux arcs brisés
for i, (at, bt, d) in enumerate(TOURS):
    nom = f"Tour {'Manhattan' if i == 0 else 'Brooklyn'}"
    s.rect(nom, nom, at - 9.0, at + 9.0, bt - 21.35, bt + 21.35, -1.0, 80.5, taper=-0.7)
    s.rect(f"Corniche {i}", nom, at - 8.6, at + 8.6, bt - 20.9, bt + 20.9, 80.3, 83.0)
    for sb in (-1, 1):
        pts = [(bt + sb * 8.4 + x, z) for x, z in arc_brise(9.2, 35.0, 60.0, 73.0, n=10)]
        s.vertical(f"Arc {i}{sb}", nom, (*s.xy(at, 0.0), 0.0), s.eb, [pts], 24.0, operation="cut")
    # ancrage
    a0 = at + d * RIVE; a1 = a0 + d * 36.0
    an = f"Ancrage {'Manhattan' if i == 0 else 'Brooklyn'}"
    s.rect(an, an, min(a0, a1), max(a0, a1), -0.7 - 19.5, -0.7 + 19.5, -1.0, 31.5)
# tablier : chaussées basses, promenade surélevée au milieu et six poutres de rigidité jusqu'à +4,3 m
# (au milieu, les points de la chaussée sont à 42 m, ceux des poutres et de la promenade à 46-47 m)
A = [A_FIN[0] + k * (A_FIN[1] - A_FIN[0]) / 120 for k in range(121)]
def bande(nom, b, larg, bas, haut):
    s.vertical(nom, "Acier", plan(b), s.ea, [[(a, route(a) + haut) for a in A] + [(a, route(a) + bas) for a in reversed(A)]], larg)
bande("Tablier", -0.7, 26.0, -2.5, 0.4)
bande("Promenade", -0.7, 9.0, 0.0, 4.3)
for db, larg in ((-12.6, 0.8), (-8.5, 0.6), (8.5, 0.6), (12.6, 0.8)):
    bande(f"Poutre {db}", -0.7 + db, larg, 0.0, 4.3)
# suspentes (tous les 7,6 m), puis câbles, puis haubans en éventail depuis les tours
for bc in CABLES:
    boucles = []
    a = A_FIN[0] + 40.0
    while a < A_FIN[1] - 40.0:
        if all(abs(a - at) > 10.0 for at, _, _ in TOURS) and cable(a) > dessus(a) + 1.0:
            boucles.append([(a - 0.12, dessus(a) - 0.5), (a + 0.12, dessus(a) - 0.5), (a + 0.12, cable(a) + 0.1), (a - 0.12, cable(a) + 0.1)])
        a += 7.6
    s.vertical(f"Suspentes {bc}", "Acier", plan(bc), s.ea, boucles, 0.25)
    ac = [x for x in A if TOURS[0][0] - RIVE - 2 <= x <= TOURS[1][0] + RIVE + 2]
    s.vertical(f"Câble {bc}", "Acier", plan(bc), s.ea, [[(a, cable(a) + 0.3) for a in ac] + [(a, cable(a) - 0.3) for a in reversed(ac)]], 0.6)
    for at, _, _ in TOURS:
        for d in (-1, 1):
            boucles = []
            for k in range(10):
                zt = 66.0 + 1.4 * k; ab = at + d * (20.0 + 9.5 * k); zb = dessus(ab) - 0.3
                a0 = at + d * 8.0
                L = math.hypot(ab - a0, zt - zb); nx, nz = (zt - zb) / L * 0.13, (ab - a0) / L * 0.13   # demi-largeur, normale au hauban
                boucles.append([(a0 + nx, zt + nz), (ab + nx, zb + nz), (ab - nx, zb - nz), (a0 - nx, zt - nz)])
            s.vertical(f"Haubans {bc} {at} {d}", "Acier", plan(bc), s.ea, boucles, 0.25)
for nom in ("Tour Manhattan", "Tour Brooklyn", "Ancrage Manhattan", "Ancrage Brooklyn"):
    s.couleur([nom], "#b5ab98", "Granit et calcaire", rugo=0.9)
s.couleur(["Acier"], "#a8956f", "Acier peint (Brooklyn Bridge Tan)", metal=0.3, rugo=0.6)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
