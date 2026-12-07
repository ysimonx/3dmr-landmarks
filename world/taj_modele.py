"""Taj Mahal (1632-1653), d'après les cotes publiées et l'emprise OSM way/375257537 (le socle et les pieds
des minarets) ; pas de LiDAR libre en Inde.

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (78.0420989, 27.1750077)
au niveau du jardin. Centre du socle relevé sur l'emprise : (0 ; +0,15) ; côtés à −0,2° du nord (négligé).
- Socle : 94,7 m (emprise OSM ; publié 95 m), dessus à 6,6 m ; bastions octogonaux sous les minarets,
  centres à ± 48,2 m (emprise OSM).
- Mausolée : carré de 56,6 m aux angles abattus (pans de 16 m), toit à 36 m (parties OSM 36-36,5 m) ;
  pishtaq (cadre des grands arcs) jusqu'à 39 m ; grand iwan en arc brisé de 10,5 m de large et 25 m de
  haut, deux niveaux de niches de part et d'autre et sur les pans coupés.
- Coupole : tambour de 7,4 m de rayon jusqu'à 43 m, bulbe de 18,6 m de diamètre (publié : 18 m), haut à 65,3 m,
  épi doré jusqu'à 73 m (hauteur publiée).
- Quatre chhatris (parties OSM : dômes de 36,6 à 41 m), quatre minarets de 40 m au-dessus du socle
  (publiés), trois balcons.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution, arc_brise
C = (0.0, 0.15)
s = Script(0.0, centre=C)
ZS, ZT = 6.6, 36.0
s.rect("Socle", "Socle", -47.35, 47.35, -47.35, 47.35, -1.0, ZS)
for i, (a, b) in enumerate(((48.2, 48.2), (-48.2, 48.2), (-48.2, -48.2), (48.2, -48.2))):
    s.poly_reg(f"Bastion {i}", "Socle", a, b, 5.0, 8, -1.0, ZS, rot=math.pi / 8)
H, K = 28.3, 11.3
octo = [(H, -H + K), (H, H - K), (H - K, H), (-H + K, H), (-H, H - K), (-H, -H + K), (-H + K, -H), (H - K, -H)]
s.prisme("Mausolée", "Mausolée", [octo], ZS - 0.1, ZT)
for k in range(4):          # pishtaq : cadres des grands arcs, au-dessus du toit
    t = k * math.pi / 2; ca, sa = math.cos(t), math.sin(t)
    # le cadre en saillie de 0,6 m, du socle jusqu'au-dessus du toit, qui porte le grand arc
    loc = [(H - 2.5, -11.5), (H + 0.6, -11.5), (H + 0.6, 11.5), (H - 2.5, 11.5)]
    s.prisme(f"Pishtaq {k}", "Mausolée", [[(u * ca - v * sa, u * sa + v * ca) for u, v in loc]], ZS - 0.1, 39.0)
# iwans et niches : esquisses sur le plan de chaque face, extrudées de part et d'autre (seul le côté mur creuse)
def face(nom, cx, cy, nx, ny, boucles):
    # repère de l'esquisse : x le long de la face, y vers le haut
    s.vertical(nom, "Mausolée", (C[0] + cx, C[1] + cy, 0.0), (-ny, nx), boucles, 2 * PROF[nom.split()[0]], operation="cut")
PROF = {"Iwan": 4.5, "Niche": 1.8}
r2 = math.sqrt(2)
for k in range(4):
    t = k * math.pi / 2; nx, ny = math.cos(t), math.sin(t)
    face(f"Iwan {k}", H * nx, H * ny, nx, ny, [arc_brise(10.5, ZS + 0.6, ZS + 18.0, ZS + 25.0)])
    for dx in (-7.8, 7.8):
        for z0, zs, zt in ((ZS + 1.0, ZS + 9.0, ZS + 12.0), (ZS + 14.5, ZS + 22.5, ZS + 25.5)):
            face(f"Niche {k} {dx} {z0}", H * nx + dx * -ny, H * ny + dx * nx, nx, ny, [arc_brise(4.6, z0, zs, zt)])
for k in range(4):
    t = math.pi / 4 + k * math.pi / 2; nx, ny = math.cos(t), math.sin(t)
    d = (H + H - K) / 2 * r2               # distance du centre au milieu du pan coupé
    for z0, zs, zt in ((ZS + 1.0, ZS + 9.0, ZS + 12.0), (ZS + 14.5, ZS + 22.5, ZS + 25.5)):
        face(f"Niche c{k} {z0}", d * nx, d * ny, nx, ny, [arc_brise(5.6, z0, zs, zt)])
# coupole en bulbe
prof = [(0.0, ZT - 0.1), (7.4, ZT - 0.1), (7.4, 43.0), (8.3, 44.0), (9.1, 46.0), (9.3, 48.0), (9.1, 50.5), (8.4, 53.0),
        (7.2, 55.5), (5.6, 58.0), (3.8, 60.3), (2.2, 62.5), (1.2, 64.3), (0.9, 65.3), (0.0, 65.3)]
revolution(s, "Coupole", "Coupole", C[0], C[1], prof)
epi = [(0.0, 65.1), (0.9, 65.1), (0.6, 65.8), (0.9, 66.3), (0.4, 66.8), (0.7, 67.5), (0.3, 69.0), (0.5, 70.0), (0.15, 71.5),
       (0.35, 72.3), (0.0, 73.0)]
revolution(s, "Épi", "Épi", C[0], C[1], epi)
# chhatris : base octogonale ajourée (pleine ici), petit bulbe, épi
for i, (a, b) in enumerate(((16.0, 16.0), (-16.0, 16.0), (-16.0, -16.0), (16.0, -16.0))):
    s.poly_reg(f"Chhatri {i}", "Chhatris", a, b, 3.4, 8, ZT - 0.1, 41.0, rot=math.pi / 8)
    revolution(s, f"Dôme du chhatri {i}", "Chhatris", C[0] + a, C[1] + b,
               [(0.0, 40.9), (3.2, 40.9), (3.5, 42.0), (3.1, 43.6), (2.1, 45.0), (0.8, 46.0), (0.0, 46.3)])
    revolution(s, f"Épi du chhatri {i}", "Épi", C[0] + a, C[1] + b, [(0.0, 46.2), (0.25, 46.2), (0.12, 47.6), (0.0, 48.0)])
# minarets
for i, (a, b) in enumerate(((48.2, 48.2), (-48.2, 48.2), (-48.2, -48.2), (48.2, -48.2))):
    revolution(s, f"Minaret {i}", "Minarets", C[0] + a, C[1] + b,
               [(0.0, ZS - 0.1), (3.0, ZS - 0.1), (2.85, ZS + 11.0), (3.9, ZS + 11.2), (3.9, ZS + 12.0), (2.65, ZS + 12.0),
                (2.5, ZS + 22.0), (3.6, ZS + 22.2), (3.6, ZS + 23.0), (2.35, ZS + 23.0), (2.2, ZS + 33.0), (3.3, ZS + 33.2),
                (3.3, ZS + 34.0), (2.4, ZS + 34.0), (2.4, ZS + 36.3), (2.7, ZS + 36.6), (2.5, ZS + 37.8), (1.7, ZS + 39.0),
                (0.6, ZS + 39.7), (0.0, ZS + 40.0)])
s.couleur(["Socle", "Mausolée", "Coupole", "Chhatris", "Minarets"], "#f1ede4", "Marbre de Makrana", rugo=0.45)
s.couleur(["Épi"], "#c9a64b", "Bronze doré", metal=0.8, rugo=0.35)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
