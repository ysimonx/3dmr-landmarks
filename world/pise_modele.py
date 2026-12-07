"""Tour de Pise (1173-1372), d'après les cotes publiées et l'emprise OSM relation/12982355 (pas de LiDAR
libre lisible en ligne en Italie).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (10.3966324, 43.7230066), un cercle de 8,28 m de rayon : le pied, marche comprise.
- Diamètre extérieur au pied 15,48 m ; hauteur 55,86 m côté bas, 56,67 m côté haut (publiées) ;
  inclinaison 3,97° vers le sud (après la stabilisation de 2001), sommet déporté de 3,9 m.
- Rez-de-chaussée à arcature aveugle (15 arcs), six galeries de 30 colonnes, chambre des cloches.
Tout est construit dans le repère incliné de la tour : révolution autour de son axe, colonnes
extrudées le long de l'axe depuis des esquisses perpendiculaires à lui.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, mm
t = math.radians(3.97)
D = (0.0, -math.sin(t), math.cos(t))        # axe de la tour, penché vers le sud
P = (0.0, math.cos(t), math.sin(t))         # perpendiculaire à l'axe, dans le plan nord-sud
O = (0.0, 0.0, -0.6)
s = Script(0.0)
def pt(h):
    return [O[i] + D[i] * h for i in range(3)]
def revol(nom, corps, profil):
    e = s.esq({"origin": [mm(v) for v in O], "x_dir": [1.0, 0.0, 0.0], "y_dir": list(D)}, [profil])
    s.L.append({"command": "solid.revolve", "params": {"sketch": e, "axis": {"origin": [mm(v) for v in O], "dir": list(D)},
                                                       "angle": "360 deg", "name": nom, **s.op(corps)}})
def colonnes(nom, corps, h0, h1, rayon, n, r_col, decal=0.0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + decal) / n
        cx, cy = rayon * math.cos(a), rayon * math.sin(a)
        pts.append([(cx + r_col * math.cos(2 * math.pi * k / 8), cy + r_col * math.sin(2 * math.pi * k / 8)) for k in range(8)])
    e = s.esq({"origin": [mm(v) for v in pt(h0)], "x_dir": [1.0, 0.0, 0.0], "y_dir": list(P)}, pts)
    s.L.append({"command": "solid.extrude", "params": {"sketch": e, "distance": mm(h1 - h0), "name": nom, **s.op(corps)}})
R0 = 7.74
NIV = [11.6, 18.65, 25.7, 32.75, 39.8, 46.85, 53.9]     # dessus des corniches : rez + 6 galeries de 7,05 m
prof = [(0.0, 0.0), (R0 + 0.5, 0.0), (R0 + 0.5, 1.2), (R0, 1.2), (R0, NIV[0] - 0.7), (R0 + 0.35, NIV[0] - 0.7), (R0 + 0.35, NIV[0])]
for k in range(1, 7):
    prof += [(6.25, NIV[k - 1]), (6.25, NIV[k] - 2.0), (7.6, NIV[k] - 2.0), (7.6, NIV[k] - 0.5), (R0 + 0.3, NIV[k] - 0.5), (R0 + 0.3, NIV[k])]
# chambre des cloches, plus étroite, et son toit en terrasse
prof += [(6.3, NIV[6]), (6.3, NIV[6] + 0.9), (5.4, NIV[6] + 0.9), (5.4, 57.0), (5.7, 57.0), (5.7, 57.4), (0.0, 57.4)]
revol("Tour", "Tour", prof)
colonnes("Pilastres du rez", "Tour", 1.2, NIV[0] - 0.7, R0, 15, 0.42)
for k in range(1, 7):
    colonnes(f"Colonnes {k}", "Tour", NIV[k - 1], NIV[k] - 2.0, 7.2, 30, 0.3, decal=0.5)
colonnes("Colonnes des cloches", "Tour", NIV[6] + 0.9, 56.0, 5.9, 16, 0.3, decal=0.5)
s.couleur(["Tour"], "#ece6d6", "Marbre de San Giuliano", rugo=0.6)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
