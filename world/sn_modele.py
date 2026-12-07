"""Space Needle (Seattle, 1962), relevée au LiDAR USGS 3DEP WA_KingCo_1_2021 (EPT).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/12903132
(-122.3493036, 47.6205063) au niveau du sol (sol LiDAR 41,77 m). Axe de la tour en (0,6 ; −0,3).
Profil radial relevé (p98 du rayon par tranche de 2 à 3 m) :
- trois paires de pieds aux caps 58°, 178°, 298° (pics des points à ±12,5° de chaque paire) ;
  rayon 14,9 m à 18 m, 12,3 à 36, 9,7 à 60, 7,0 à 87, 5,5 à 96, 4,5 de 104 à 116 m (taille) ;
- niveau SkyLine (30 m) : couronne jusqu'à 15,9 m ;
- tête : dessous de 144 à 152 m, toit du restaurant et de la terrasse à 156 m (rayon 21,8, le
  diamètre publié est de 42 m), 160 m (18,1), 162 (13,0), 164-166 (7,8), 168 (6,0), 170 (5,6) ;
- flèche jusqu'à 184,4 m (dernier point 184,47 ; publiée 184 m).
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution, mm

XC, YC = 0.6, -0.3
s = Script()
C = "Space Needle"
# tête (restaurant tournant et terrasse), de révolution
revolution(s, "Tête", C, XC, YC, [(0, 139.0), (9.5, 139.0), (16.0, 146.0), (21.6, 150.5), (21.8, 156.3),
                                  (18.3, 156.8), (18.1, 160.3), (13.0, 162.4), (7.8, 163.6), (7.8, 166.8),
                                  (6.0, 168.4), (5.6, 170.2), (2.2, 171.2), (0, 171.2)])
# halo : l'anneau qui ceinture la tête au niveau du restaurant
revolution(s, "Halo", C, XC, YC, [(21.0, 149.6), (25.4, 149.6), (25.4, 150.6), (21.0, 150.6)])
# vitrage du restaurant (152 m) et de la terrasse (158 m), corps à part pour sa couleur
revolution(s, "Vitrage restaurant", "Vitrages", XC, YC, [(21.75, 151.3), (22.0, 151.3), (22.0, 155.6), (21.75, 155.6)])
revolution(s, "Vitrage terrasse", "Vitrages", XC, YC, [(18.0, 157.0), (18.45, 157.0), (18.45, 159.8), (18.0, 159.8)])
# noyau des ascenseurs
s.poly_reg("Noyau", C, YC, XC, 3.4, 16, -0.5, 141.0)  # (a, b) = (y, x) au cap 0
# pieds : rayon de l'axe d'un pied r(z), demi-écart dans la paire t(z)
RZ = [(-0.5, 15.6), (18, 14.2), (36, 11.6), (60, 9.0), (87, 6.4), (100, 4.9), (112, 4.0), (122, 4.6), (132, 6.8), (141, 10.0)]
TZ = {-0.5: 2.9, 18: 2.6, 36: 2.4, 60: 2.2, 87: 1.8, 100: 1.4, 112: 1.1, 122: 1.2, 132: 1.5, 141: 1.8}
W = 1.5  # section d'un pied, m
for k in range(3):
    th = math.radians(58.3 + 120 * k)
    u, v = (math.sin(th), math.cos(th)), (math.cos(th), -math.sin(th))
    for sg in (-1, 1):
        P = [(XC + r * u[0] + sg * TZ[z] * v[0], YC + r * u[1] + sg * TZ[z] * v[1], z) for z, r in RZ]
        for i in range(len(P) - 1, 0, -1):  # du haut vers le bas : chaque tronçon touche le précédent
            (x1, y1, z1), (x0, y0, z0) = P[i], P[i - 1]
            dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ex = (dx / L, dy / L)
            dz = z1 - z0; Ls = math.hypot(L, dz); nx, nz = -dz / Ls * W / 2, L / Ls * W / 2   # normale dans le plan
            ax, az = L / Ls * 0.6, dz / Ls * 0.6   # recouvrement aux nœuds
            q = [(-ax + nx, -az + nz), (L + ax + nx, dz + az + nz), (L + ax - nx, dz + az - nz), (-ax - nx, -az - nz)]
            q = [(a, b + z0) for a, b in q]
            s.vertical(f"Pied {k}{'ab'[sg > 0]} {i}", C, (x0, y0, 0), ex, [q], W)
# flèche (paratonnerre et balise), de 171 à 184,4 m
s.poly_reg("Flèche", C, YC, XC, 1.0, 12, 170.9, 184.4, taper=-3.2)
# niveau SkyLine (30 m) : couronne qui lie les pieds
revolution(s, "SkyLine", C, XC, YC, [(10.0, 29.5), (15.9, 29.5), (15.9, 33.3), (10.0, 33.3)])
s.couleur([C], "#ecebe6", "Acier peint blanc", metal=0.2, rugo=0.55)
s.couleur(["Vitrages"], "#3a4652", "Verre", metal=0.3, rugo=0.15)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
