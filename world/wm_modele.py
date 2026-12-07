"""Washington Monument (Robert Mills, 1848-1884), cotes publiées contrôlées au LiDAR USGS 3DEP
(MD-VA Sandy NCR 2014, EPT).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/766761337
(-77.0352433, 38.8894839) au sol médian alentour (11,75 m) ; le pied est 0,42 m plus haut (LiDAR).
- Fût carré de 16,80 m au pied (OSM 17,0 ; LiDAR 15,4 m à 40 m de haut, attendu 15,15), 10,51 m à
  152,4 m (500 ft), pyramidion jusqu'à 169,29 m au-dessus du pied (publié ; LiDAR 168,8 m, la pointe
  n'est pas vue) ; centre (−0,1 ; −0,1), côtés au nord (emprise OSM : −0,2°).
- Changement de teinte du marbre à 45,7 m (150 ft, reprise des travaux en 1879) ; deux fenêtres par
  face sous le pyramidion.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script
s = Script(0.0, centre=(-0.1, -0.1))
Z0, B, T, H1, H = 0.42, 16.80, 10.51, 152.4, 169.29
pente = (B - T) / 2 / H1
def cote(h): return B - 2 * pente * h
tap = -math.degrees(math.atan(pente))
for nom, h0, h1 in (("Fût bas", -1.0, 45.7), ("Fût haut", 45.7, H1)):
    c = cote(max(h0, 0)) / 2 + (pente * 1.0 if h0 < 0 else 0)
    s.rect(nom, nom, -c, c, -c, c, Z0 + h0, Z0 + h1, taper=tap)
hp = H - H1
s.rect("Pyramidion", "Fût haut", -T / 2, T / 2, -T / 2, T / 2, Z0 + H1 - 0.02, Z0 + H - 0.03,
       taper=-math.degrees(math.atan((T / 2) / hp)))
s.rect("Pointe", "Pointe", -0.25, 0.25, -0.25, 0.25, Z0 + H - 0.75, Z0 + H, taper=-18.0)
# fenêtres d'observation : deux par face, à 150 m
for k in range(4):
    ang = k * math.pi / 2; nx, ny = math.cos(ang), math.sin(ang)
    for dx in (-1.2, 1.2):
        half = cote(150.0) / 2
        cx, cy = half * nx - dx * ny, half * ny + dx * nx
        s.vertical(f"Fenêtre {k} {dx}", "Fût haut", (-0.1 + cx, -0.1 + cy, 0.0), (-ny, nx),
                   [[(-0.45, Z0 + 149.3), (0.45, Z0 + 149.3), (0.45, Z0 + 150.9), (-0.45, Z0 + 150.9)]], 1.2, operation="cut")
s.couleur(["Fût bas"], "#ebe6dc", "Marbre du Maryland (1848-1854)", rugo=0.6)
s.couleur(["Fût haut"], "#ddd5c6", "Marbre de Cockeysville (1879-1884)", rugo=0.6)
s.couleur(["Pointe"], "#b9bcbe", "Aluminium", metal=0.8, rugo=0.3)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
