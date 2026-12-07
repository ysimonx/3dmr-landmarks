"""Willis Tower (ex-Sears Tower, 1973), relevée au LiDAR USGS 3DEP IL 4County Cook 2017 (EPT).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/380868216 (l'îlot
entier, -87.6359606, 41.8787349), au sol médian du LiDAR (181,6 m) ; la tour est à (+6,1 ; +15,9).
- Neuf tubes de 22,87 m (68,6 m publiés au total), cap −1,1° (côtés de l'emprise OSM) ;
- dessus des tubes (pic de l'histogramme des points, médiane à ± 3 m) : 199,9 m (50e étage),
  263,2 m (66e), 359,15 m (90e), 435,6 m (108e) ; disposition relevée : NO 199,9, N 359,2, NE 263,2 /
  O 435,6, C 435,6, E 359,1 / SO 263,2, S 359,1, SE 199,9 ;
- antennes : ouest jusqu'à 525,5 m (point LiDAR le plus haut ; publiée 527 m), est jusqu'à 512 m
  (point le plus haut vu), au-dessus des tubes O et C.
"""
import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script
s = Script(-1.1, centre=(6.1, 15.9))
T = 22.87
H = {(-1, 1): 199.9, (0, 1): 359.2, (1, 1): 263.2, (-1, 0): 435.6, (0, 0): 435.6, (1, 0): 359.1,
     (-1, -1): 263.2, (0, -1): 359.1, (1, -1): 199.9}
# a = est (cap 88,9°)… Script(cap) donne a vers le cap : ici a vers le nord (−1,1°), b vers l'est.
for (i, j), h in H.items():
    s.rect(f"Tube {i} {j}", "Tour", (j - 0.5) * T, (j + 0.5) * T, (i - 0.5) * T, (i + 0.5) * T, -1.0, h)
# étages techniques : bandeaux de persiennes, plus clairs, en léger relief (0,15 m)
for z0, z1, hmin in ((90.0, 97.0, 0), (199.9 - 0.1, 199.9, 999), (255.0, 263.0, 263.1), (350.0, 359.0, 359.0), (424.0, 432.0, 435.5)):
    if hmin == 999: continue
    for (i, j), h in H.items():
        if h >= hmin:
            s.rect(f"Persiennes {z0} {i} {j}", "Persiennes", (j - 0.5) * T - 0.15, (j + 0.5) * T + 0.15, (i - 0.5) * T - 0.15, (i + 0.5) * T + 0.15, z0, z1)
for nom, a, b, haut in (("Antenne ouest", 0.2, -24.8 - 0.0, 525.5), ("Antenne est", 0.2, 2.0, 512.0)):
    s.poly_reg(f"Pied {nom}", "Antennes", a, b, 2.6, 12, 435.4, 446.0, taper=-3.0)
    s.poly_reg(nom, "Antennes", a, b, 1.6, 12, 445.8, haut, taper=-(1.4 / (haut - 445.8)) * 57.2958)
s.couleur(["Tour"], "#25272b", "Aluminium noir et verre bronze", metal=0.3, rugo=0.35)
s.couleur(["Persiennes"], "#4a4d52", "Persiennes", metal=0.3, rugo=0.6)
s.couleur(["Antennes"], "#e8e8e4", "Antennes", metal=0.2, rugo=0.5)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
