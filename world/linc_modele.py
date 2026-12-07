"""Lincoln Memorial — v2 : décor de l'attique ajouté.

Lincoln Memorial (Henry Bacon, Daniel Chester French, 1914-1922), relevé au LiDAR USGS 3DEP
MD-VA Sandy NCR 2014 (EPT, ≈ 5 points/m² ; classes 1 et 17 = sursol, 2 = sol).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/398769543
(-77.0501719, 38.8892721) au sol médian autour de la terrasse (10,3 m NAVD88).
Relevé (coupes est-ouest et nord-sud par le centre, max et médianes par mètre) :
- terrasse 14,0-14,5 m (3,9 m) de x −29,2 à 28,2 et de y −39,3 à 39,5, rampe douce vers le bâtiment
  (15,0 m à 4 m du soubassement) ; grand escalier à l'est de 14,5 à 10,7 m entre x 28 et 35,5, deux
  murs d'échiffre de y ±12 à ±13,9 jusqu'à x 36,5 ;
- soubassement à trois marches (0,85 m) à l'ouest, au nord et au sud, cinq plus larges à l'est ;
  stylobate à 17,55 m (7,25 m), emprise OSM 57,6 × 37,3 m ;
- corniche de l'entablement à 34,4 m (24,1 m), crête jusqu'à 35,3-35,7 m, bord à x −19,0 / 18,5 et
  y −29,4 / 29,8 : centre de l'édifice (−0,15 ; 0,1) ;
- attique de x −14 à 13,5 et y ±23,9, murs de 1,5 m jusqu'à 41,6-42,0 m (31,5 m) ; dedans, trois
  toits en bâtière à faîtage est-ouest (égout 38,6 m, faîtes 41,4 m au centre et 40,5 m aux côtés,
  noues à y ±10).
Cotes publiées : 36 colonnes doriques (12 sur les longs côtés, 8 sur les petits) de 13,4 m (44 ft)
et 2,28 m de diamètre au pied ; chambre centrale haute de 18,3 m (60 ft) ; statue assise de 5,8 m
(19 ft) sur un piédestal de 3,4 m (11 ft), face à l'est ; deux rangs de quatre colonnes ioniques
séparent la chambre centrale des chambres nord et sud.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script

s = Script(0.0)
CX, CY = -0.15, 0.1
M, T, ST, TO = "Mémorial", "Terrasse", "Statue", "Toit"

def R(x0, x1, y0, y1):
    return [[(CX + x0, CY + y0), (CX + x1, CY + y0), (CX + x1, CY + y1), (CX + x0, CY + y1)]]
def bloc(nom, corps, x0, x1, y0, y1, z0, z1, **kw):
    s.prisme(nom, corps, R(x0, x1, y0, y1), z0, z1, monde=True, **kw)
def cercle(xc, yc, r, n=20):
    return [[(CX + xc + r * math.cos(2 * math.pi * i / n), CY + yc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]]

HX, HY = 18.65, 28.8            # stylobate (emprise OSM)
Z_STY = 7.25                     # 17,55 m
# terrasse et rampe douce vers le soubassement
bloc("Terrasse", T, -29.05, 28.35, -39.4, 39.4, -1.0, 3.9)
bloc("Rampe", T, -(HX + 5.0), HX + 5.5, -(HY + 5.0), HY + 5.0, 3.85, 4.4)
# grand escalier à l'est : huit marches de 14,5 à 10,7 m, entre deux murs d'échiffre
for k in range(8):
    x0 = 28.3 + k * 0.9
    bloc(f"Marche est {k}", T, x0 - 0.2, x0 + 0.9, -12.0, 12.0, -0.5, 4.1 - 0.47 * (k + 1))
for sg in (-1, 1):
    bloc(f"Échiffre {sg}", T, 28.2, 36.5, min(sg * 12.0, sg * 13.9), max(sg * 12.0, sg * 13.9), -0.5, 4.3)
# soubassement : trois marches (cinq plus larges à l'est)
for k in range(3, 0, -1):
    bloc(f"Degré {k}", M, -(HX + 0.85 * k), HX + 1.25 * k, -(HY + 0.85 * k), HY + 0.85 * k, 4.3, Z_STY - 0.85 * k)
bloc("Stylobate", M, -HX, HX, -HY, HY, 4.3, Z_STY)
# colonnade : 12 colonnes sur les longs côtés (est et ouest), 8 sur les petits ; 36 en tout
P = 4.85
pos = set()
for k in range(12):
    yk = (k - 5.5) * P
    pos.add((-3.5 * P, yk)); pos.add((3.5 * P, yk))
for k in range(8):
    xk = (k - 3.5) * P
    pos.add((xk, -5.5 * P)); pos.add((xk, 5.5 * P))
assert len(pos) == 36
Z_CH = Z_STY + 13.4
tap = -math.degrees(math.atan((1.14 - 0.92) / 12.9))
for i, (xk, yk) in enumerate(sorted(pos)):
    s.prisme(f"Colonne {i}", M, cercle(xk, yk, 1.14, 20), Z_STY - 0.05, Z_CH - 0.5, monde=True, taper=tap)
    bloc(f"Abaque {i}", M, xk - 1.25, xk + 1.25, yk - 1.25, yk + 1.25, Z_CH - 0.55, Z_CH)
# entablement (architrave, frise des 36 États, corniche) et crête
HXE, HYE = 18.8, 29.5
bloc("Architrave", M, -(HXE - 0.7), HXE - 0.7, -(HYE - 0.7), HYE - 0.7, Z_CH - 0.02, Z_CH + 1.6)
bloc("Frise", M, -(HXE - 0.5), HXE - 0.5, -(HYE - 0.5), HYE - 0.5, Z_CH + 1.55, Z_CH + 2.9)
bloc("Corniche", M, -HXE, HXE, -HYE, HYE, Z_CH + 2.85, 24.1)
for nom, x0, x1, y0, y1 in (("Crête ouest", -HXE, -HXE + 0.9, -HYE, HYE), ("Crête est", HXE - 0.9, HXE, -HYE, HYE),
                            ("Crête sud", -HXE, HXE, -HYE, -HYE + 0.9), ("Crête nord", -HXE, HXE, HYE - 0.9, HYE)):
    bloc(nom, M, x0, x1, y0, y1, 24.05, 25.0)
# cella et attique (frise des 48 États), même emprise
AX0, AX1, AY = -13.85, 13.65, 23.9
bloc("Cella", M, AX0, AX1, -AY, AY, Z_STY - 0.05, 24.2)
bloc("Attique", M, AX0, AX1, -AY, AY, 24.1, 31.5)
bloc("Corniche de l'attique", M, AX0 - 0.35, AX1 + 0.35, -(AY + 0.35), AY + 0.35, 30.8, 31.5)
bloc("Socle de l'attique", M, AX0 - 0.25, AX1 + 0.25, -(AY + 0.25), AY + 0.25, 24.05, 24.9)
# Décor de l'attique (v2) : le LiDAR en donne la masse, les photos le décor. Les 48 États dans des
# panneaux (14 par long côté, 10 par petit), une frise de guirlandes tenues par des aigles au-dessus,
# un bandeau sous la corniche, et la corniche plus saillante.
FACES = (  # (nom, origine du plan vertical à 0,15 m devant la face, direction le long de la face, demi-longueur, axe)
    ("est", (CX + AX1 + 0.15, CY, 0.0), (0.0, 1.0), AY, "x+"),
    ("ouest", (CX + AX0 - 0.15, CY, 0.0), (0.0, 1.0), AY, "x-"),
    ("nord", (CX + (AX0 + AX1) / 2, CY + AY + 0.15, 0.0), (1.0, 0.0), (AX1 - AX0) / 2, "y+"),
    ("sud", (CX + (AX0 + AX1) / 2, CY - AY - 0.15, 0.0), (1.0, 0.0), (AX1 - AX0) / 2, "y-"),
)
NPAN = {"est": 14, "ouest": 14, "nord": 10, "sud": 10}
def sur_face(axe, u0, u1, p0, p1):
    """Rectangle sur une face : u le long de la face (depuis son milieu), p la profondeur (+ = dehors)."""
    if axe == "x+": return [(CX + AX1 + p0, CY + u0), (CX + AX1 + p1, CY + u0), (CX + AX1 + p1, CY + u1), (CX + AX1 + p0, CY + u1)]
    if axe == "x-": return [(CX + AX0 - p1, CY + u0), (CX + AX0 - p0, CY + u0), (CX + AX0 - p0, CY + u1), (CX + AX0 - p1, CY + u1)]
    xm = CX + (AX0 + AX1) / 2
    if axe == "y+": return [(xm + u0, CY + AY + p0), (xm + u1, CY + AY + p0), (xm + u1, CY + AY + p1), (xm + u0, CY + AY + p1)]
    return [(xm + u0, CY - AY - p1), (xm + u1, CY - AY - p1), (xm + u1, CY - AY - p0), (xm + u0, CY - AY - p0)]
for nom, orig, xd, demi, axe in FACES:
    n = NPAN[nom]; pas = 2 * (demi - 0.6) / n
    # panneaux des noms d'États, en creux de 0,12 m
    pans = [sur_face(axe, -demi + 0.6 + k * pas + 0.18, -demi + 0.6 + (k + 1) * pas - 0.18, -0.12, 0.05) for k in range(n)]
    s.prisme(f"Panneaux {nom}", M, pans, 25.9, 27.7, monde=True, operation="cut")
    # aigles aux limites des panneaux, en saillie de 0,35 m
    us = [-demi + 0.6 + k * pas for k in range(n + 1)]
    s.prisme(f"Aigles {nom}", M, [sur_face(axe, u - 0.32, u + 0.32, -0.05, 0.35) for u in us], 28.1, 29.9, monde=True)
    # guirlandes pendues d'un aigle à l'autre (0,3 m de saillie)
    boucles = []
    for a, b in zip(us[:-1], us[1:]):
        a, b = a + 0.3, b - 0.3
        haut = [(a + (b - a) * t / 10, 29.55 - 0.75 * math.sin(math.pi * t / 10)) for t in range(11)]
        bas = [(u, z - 0.4) for u, z in reversed(haut)]
        boucles.append(haut + bas)
    s.vertical(f"Guirlandes {nom}", M, orig, xd, boucles, 0.3)
# bandeau sous la corniche et corniche plus saillante
bloc("Bandeau de l'attique", M, AX0 - 0.2, AX1 + 0.2, -(AY + 0.2), AY + 0.2, 29.95, 30.3)
bloc("Larmier de l'attique", M, AX0 - 0.65, AX1 + 0.65, -(AY + 0.65), AY + 0.65, 30.9, 31.3)
# toits en bâtière dans l'attique (faîtages est-ouest)
bloc("Creux de l'attique", M, AX0 + 1.5, AX1 - 1.5, -(AY - 1.4), AY - 1.4, 28.3, 32.0, operation="cut")
ZE = 28.3
for nom, y0, y1, zf in (("Toit central", -9.9, 9.9, 31.1), ("Toit nord", 9.9, AY - 1.4, 30.2), ("Toit sud", -(AY - 1.4), -9.9, 30.2)):
    yc = (y0 + y1) / 2
    s.vertical(nom, TO, (CX + (AX0 + AX1) / 2, CY, 0.0), (0.0, 1.0),
               [[(y0, ZE - 0.3), (y1, ZE - 0.3), (y1, ZE), (yc, zf), (y0, ZE)]], (AX1 - AX0) - 3.0)
# chambre intérieure (plafond à 18,3 m du sol) et entrée à l'est
bloc("Chambre", M, AX0 + 2.0, AX1 - 2.0, -(AY - 2.0), AY - 2.0, Z_STY, Z_STY + 18.3, operation="cut")
bloc("Entrée", M, AX1 - 2.5, AX1 + 0.5, -5.4, 5.4, Z_STY, Z_STY + 13.2, operation="cut")
# colonnes ioniques entre les chambres
for sg in (-1, 1):
    for xk in (-8.4, -2.8, 2.8, 8.4):
        s.prisme(f"Ionique {sg} {xk}", M, cercle(xk - 0.1, sg * 9.9, 0.8, 16), Z_STY - 0.05, Z_STY + 18.35, monde=True)
# statue assise, face à l'est
bloc("Piédestal", ST, -10.0, -6.2, -2.4, 2.4, Z_STY - 0.05, Z_STY + 3.4)
Z_S = Z_STY + 3.4
bloc("Fauteuil", ST, -9.7, -6.9, -2.1, 2.1, Z_S - 0.05, Z_S + 3.2)
bloc("Jambes", ST, -7.0, -5.8, -1.0, 1.0, Z_S - 0.05, Z_S + 2.1)
bloc("Buste", ST, -9.0, -7.1, -1.1, 1.1, Z_S + 1.9, Z_S + 5.0)
s.prisme("Tête", ST, cercle(-7.9, 0.0, 0.42, 14), Z_S + 4.95, Z_S + 5.8, monde=True)
s.couleur([T], "#cbc5b6", "Granit et calcaire de la terrasse", rugo=0.9)
s.couleur([M], "#ece9e1", "Marbre Yule du Colorado", rugo=0.6)
s.couleur([TO], "#9fa3a3", "Verrières et plomb du toit", metal=0.2, rugo=0.5)
s.couleur([ST], "#f5f3ee", "Marbre blanc de Géorgie", rugo=0.5)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
