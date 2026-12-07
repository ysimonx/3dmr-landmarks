"""CN Tower (Toronto, 1976), d'après les cotes publiées et l'emprise OSM way/32742038 et ses building:part
(sans LiDAR libre dans le pipeline).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (-79.3870872, 43.6425896)
au niveau du sol.
- Emprise OSM : fût hexagonal (côtés de 9,3 et 11,3-11,9 m, apothème ≈ 9,2 m) et trois pieds dont les bouts
  sont à 28,7-29,4 m du centre, aux caps 52,3°, 172,2° et 292,4° (52,3° + 120° k) ; largeur 9,3 m à la
  racine, 5,9 m au bout ; building:part des pieds jusqu'à 330 m (toit en appentis).
- Nacelle principale : building:part 330-338 (r 21,3), 338-360 (r 23,3), 360-370 (r 19,2) ; cotes
  publiées : radômes des faisceaux hertziens à 338 m, plancher de verre et terrasse à 342 m, belvédère à
  346 m, restaurant tournant à 351 m, toit de l'EdgeWalk à 356 m.
- The Top (ancien SkyPod) à 446,5-447 m (part 440-457, r 11,7) ; antenne métallique de 102 m jusqu'à
  553,33 m (publié).
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution, mm

C = (0.0, 0.0)
CAP_PIED = 52.3
s = Script(0.0)

def pt(cap, r, c=C):
    t = math.radians(cap); return (c[0] + r * math.sin(t), c[1] + r * math.cos(t))

def hexagone(apo):
    R = apo / math.cos(math.radians(30))
    return [pt(CAP_PIED - 30 + 60 * k, R) for k in range(6)]

A0, A1, A2 = 9.2, 6.0, 4.6          # apothème du fût au sol, à 335 m, à 447 m
Z1, Z2 = 335.0, 447.0
apo = lambda z: A0 + (A1 - A0) * z / Z1 if z <= Z1 else A1 + (A2 - A1) * (z - Z1) / (Z2 - Z1)
B = "Béton"
s.prisme("Fût bas", B, [hexagone(A0)], -1.0, Z1, taper=-math.degrees(math.atan((A0 - A1) / Z1)), monde=True)
s.prisme("Fût haut", B, [hexagone(A1)], Z1 - 0.2, Z2 + 8.0, taper=-math.degrees(math.atan((A1 - A2) / (Z2 - Z1))), monde=True)

# trois pieds : sections horizontales lissées (loft), du bout au sol (29 m) jusqu'à se fondre dans le fût
ZS = [0, 25, 50, 80, 110, 140, 170, 200, 230, 260, 285, 305, 318, 326]
for k in range(3):
    cap = CAP_PIED + 120 * k
    secs = []
    for z in ZS:
        a = apo(z); ext = 19.8 * (1 - z / 330.0) ** 1.25 + 0.35
        w_rac = 1.1547 * a * 0.9 / 2; w_bout = w_rac * 0.62
        u0, u1 = a - 3.0, a + ext
        def p(u, v):
            t = math.radians(cap); return (C[0] + u * math.sin(t) + v * math.cos(t), C[1] + u * math.cos(t) - v * math.sin(t))
        quad = [p(u0, -w_rac), p(u1, -w_bout), p(u1, w_bout), p(u0, w_rac)]
        secs.append({"sketch": s.esq({"origin": [0, 0, mm(z)], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 1.0, 0.0]}, [quad])})
    s.L.append({"command": "solid.loft", "params": {"sections": secs, "name": f"Pied {k + 1}", **s.op(B)}})

# nacelle principale : bol des radômes, bandeau vitré, toit de l'EdgeWalk, coiffe
revolution(s, "Bol des radômes", "Nacelle", C[0], C[1],
           [(0, 321.0), (8.5, 321.0), (13.0, 325.0), (18.0, 329.5), (21.6, 334.0), (22.9, 338.0), (22.9, 339.2), (0, 339.2)])
revolution(s, "Étages du belvédère", "Nacelle", C[0], C[1], [(0, 339.0), (21.6, 339.0), (21.6, 354.2), (0, 354.2)])
revolution(s, "Toit de l'EdgeWalk", "Nacelle", C[0], C[1],
           [(0, 354.0), (23.3, 354.0), (23.3, 356.4), (19.4, 356.4), (19.2, 362.0), (14.0, 366.5), (8.5, 369.0), (0, 369.0)])
revolution(s, "Vitrages de la nacelle", "Vitrages", C[0], C[1],
           [(21.4, 339.2), (22.2, 339.2), (22.9, 342.0), (23.0, 345.5), (22.4, 346.2), (23.1, 350.8), (22.6, 354.1), (21.4, 354.1)])
# The Top : petite nacelle à 446,5 m
revolution(s, "The Top", "Nacelle", C[0], C[1],
           [(0, 438.5), (6.0, 438.5), (9.5, 441.0), (11.6, 444.0), (11.7, 452.5), (10.2, 455.5), (6.5, 457.5), (0, 457.5)])
revolution(s, "Vitrages du Top", "Vitrages", C[0], C[1], [(11.0, 445.0), (11.9, 445.0), (11.9, 450.5), (11.0, 450.5)])
# antenne de 102 m, en tronçons qui se resserrent
AN = "Antenne"
for i, (z0, z1, r0, r1) in enumerate([(454.0, 490.0, 3.4, 3.0), (489.8, 515.0, 2.5, 2.2), (514.8, 535.0, 1.8, 1.5), (534.8, 553.33, 1.1, 0.35)]):
    t = -math.degrees(math.atan((r0 - r1) * math.cos(math.pi / 12) / (z1 - z0)))
    s.poly_reg(f"Antenne {i + 1}", AN, 0.0, 0.0, r0, 12, z0, z1, taper=t)
s.couleur([B], "#bdb6a8", "Béton", rugo=0.9)
s.couleur(["Nacelle"], "#dcdad3", "Nacelle", rugo=0.7)
s.couleur(["Vitrages"], "#2f3d47", "Verre", metal=0.3, rugo=0.25)
s.couleur([AN], "#b4b4ae", "Acier peint", metal=0.3, rugo=0.5)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
