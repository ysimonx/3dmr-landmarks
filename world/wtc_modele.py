"""One World Trade Center (SOM, 2014), relevé au LiDAR USGS 3DEP NY_NewYorkCity (EPT ; façades de verre :
peu d'échos sur les murs, les toits sont bien vus).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/713565776
(-74.0131894, 40.7129992) au sol médian du LiDAR (2,76 m). Axes : a au cap 27,4° (côtés de l'emprise OSM,
27,46° et 117,28°), b à 117,4°.
- Socle : carré de 63,2 m (LiDAR −30,9 depuis l'axe ; publié 61 m, plus les ailettes de verre), dessus à 56,7 m.
- Tour : huit faces triangulaires, du carré du socle au carré tourné de 45° du toit ; sommets du toit à
  29,0 m de l'axe (LiDAR 28,7 et 29,3), toit à 417 m (pic des points ; publié 417), centre (+0,8 ; +0,8).
- Couronne jusqu'à 428,5 m (pic des points à 428), demi-largeur 22 m ; flèche jusqu'à 541,3 m (publiée ;
  dernier point LiDAR 542 m), anneaux de la flèche relevés à 457, 472, 484, 496, 508 et 521 m.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script
t = math.radians(27.4)
ua, va = 0.8, 0.8
C = (ua * math.sin(t) + va * math.cos(t), ua * math.cos(t) - va * math.sin(t))
s = Script(27.4, centre=C)
B, R, ZP, ZR = 31.6, 29.0, 56.7, 417.0
s.rect("Socle", "Socle", -B, B, -B, B, -1.0, ZP)
s.rect("Fût", "Tour", -B, B, -B, B, ZP - 0.05, ZR)
def monde_dir(a, b):
    return (a * s.ea[0] + b * s.eb[0], a * s.ea[1] + b * s.eb[1])
r2 = math.sqrt(2)
for nom, (na, nb), s0, s1 in [
        *[(f"Face {k}", d, B, R) for k, d in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1)))],
        *[(f"Face d{k}", (d[0] / r2, d[1] / r2), B * r2, R / r2) for k, d in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))]]:
    def sz(z): return s0 + (s1 - s0) * (z - ZP) / (ZR - ZP)
    za, zb = ZP - 1, ZR + 1
    poly = [(-120.0, za), (sz(za), za), (sz(zb), zb), (-120.0, zb)]
    s.vertical(nom, "Tour", (C[0], C[1], 0.0), monde_dir(na, nb), [poly], 240.0, operation="intersect")
s.poly_reg("Couronne", "Couronne", 0, 0, 22.4, 16, ZR - 0.05, 428.5)
s.poly_reg("Flèche", "Flèche", 0, 0, 3.2, 12, 428.3, 541.3, taper=-math.degrees(math.atan(2.8 / (541.3 - 428.3))))
for zr in (457, 472, 484, 496, 508, 521):
    rr = 3.2 - 2.8 * (zr - 428.3) / (541.3 - 428.3) + 1.2
    s.poly_reg(f"Anneau {zr}", "Flèche", 0, 0, rr, 12, zr - 0.4, zr + 0.4)
s.couleur(["Tour"], "#8fa3b3", "Verre", metal=0.5, rugo=0.15)
s.couleur(["Socle"], "#b9c3c9", "Ailettes de verre", metal=0.4, rugo=0.3)
s.couleur(["Couronne", "Flèche"], "#d9dcdd", "Acier", metal=0.6, rugo=0.4)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
