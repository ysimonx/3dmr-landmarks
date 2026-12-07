"""Gateway Arch (Saint-Louis, 1965), d'après l'équation publiée et calée au LiDAR USGS 3DEP
USGS_LPC_MO_StLouis_2017_LAS_2018 (EPT).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM relation/12813920
(-90.1849346, 38.6246989) au sol (LiDAR 136,17 m).
- Ligne des centres de gravité (NPS, en pieds) : y = 693,8597 − 68,7672·cosh(0,0100333·x), |x| ≤ 299,2239.
- Section : triangle équilatéral d'aire Q = 125,1406·cosh(0,0100333·x) pied² (côté 54 pieds au pied,
  17 au sommet), un côté à l'extrados : sommet extérieur à 625 + 4,9 = 629,9 pieds (192,0 m ; dernier
  point LiDAR 191,78 m).
- Plan de l'arche au cap 18,0°, ajusté sur les 2 216 points à plus de 25 m (distance au centre de la
  section rapportée au rayon circonscrit ; aucun au-delà de 1,15) ; centre en (−3,39 ; −10,19) m : les
  points extrêmes de chaque tranche de 15 m étaient 2,5 m plus loin au sud-sud-ouest qu'au nord-nord-est.
- 49 sections perpendiculaires à la ligne des centres, lissées (solid.loft), coupées au sol.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, mm

F = 0.3048
A, C, LX = 68.7672, 0.0100333, 299.2239
CX, CY, CAP = -3.39, -10.19, math.radians(18.0)
e = (math.sin(CAP), math.cos(CAP)); n = (math.cos(CAP), -math.sin(CAP))
s = Script()
N = 49
# sections plus serrées aux pieds, où la courbure du profil et la section changent vite
xs = [(LX + 2.0) * math.sin(math.pi / 2 * (-1 + 2 * i / (N - 1))) for i in range(N)]
secs = []
for i, xf in enumerate(xs):
    yf = 693.8597 - A * math.cosh(C * xf)
    dy = -A * C * math.sinh(C * xf)
    q = 125.1406 * math.cosh(C * xf); sd = math.sqrt(4 * q / math.sqrt(3)) * F
    nl = math.hypot(dy, 1.0); Nu, Nz = -dy / nl, 1.0 / nl        # normale vers l'extérieur de l'arche
    u, z = xf * F, yf * F
    o = (CX + u * e[0], CY + u * e[1], z)
    ydir = (Nu * e[0], Nu * e[1], Nz)
    h = sd / (2 * math.sqrt(3))
    tri = [(-sd / 2, h), (sd / 2, h), (0.0, -2 * h)]               # côté plat à l'extrados
    nom = s.esq({"origin": [mm(v) for v in o], "x_dir": [n[0], n[1], 0.0], "y_dir": list(ydir)}, [tri])
    secs.append({"sketch": nom})
s.L.append({"command": "solid.loft", "params": {"sections": secs, "name": "Arche", "operation": "new", "body_name": "Gateway Arch"}})
s.rect("Sous le sol", "Gateway Arch", -150, 150, -150, 150, -30, 0, operation="cut")
s.couleur(["Gateway Arch"], "#c9ccce", "Acier inoxydable 304", metal=0.5, rugo=0.35)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
