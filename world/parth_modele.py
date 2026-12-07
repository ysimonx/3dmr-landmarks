"""Parthénon (Ictinos, Callicratès, Phidias, 447-432 av. J.-C.), dans son état actuel de ruine, d'après les
cotes publiées et l'emprise OSM way/910010406 (pas de LiDAR libre lisible en ligne en Grèce).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (23.7266176, 37.9715034).
- Emprise OSM : rectangle de 72,68 × 33,78 m, grand axe au cap 77,06° (mesuré) : la marche du bas de la
  crépis ; stylobate de 69,5 × 30,9 m (publié), deux marches de 0,8 et 0,7 m de giron, 0,52 m de haut.
- Péristyle de 8 × 17 colonnes doriques : 10,43 m de haut chapiteau compris, 1,905 m de diamètre au pied,
  20 cannelures (fût à 20 pans), entraxe 4,29 m, 3,68 m aux angles (contraction d'angle) ; axes des
  colonnes d'angle à 1,05 m du bord du stylobate.
- Entablement de 3,29 m (architrave et frise de 1,35 m, corniche) : 13,72 m au-dessus du stylobate
  (hauteur publiée) ; frontons de pente 13,7°.
- État actuel, simplifié : pas de toit ; colonnade nord entière (anastylose 2001-2014), entablement
  complet aux bouts seulement ; colonnade sud ouverte au milieu (colonnes 7 à 11 depuis l'est réduites
  à deux tambours) ; fronton ouest presque entier, fronton est ouvert au centre ; du sekos, le mur
  ouest à grande porte et les six colonnes du porche ouest avec leur architrave, des murs longs bas,
  du porche est des tambours.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, mm

s = Script(77.06)          # a vers l'est (façade principale), b vers le sud
M = "Parthénon"
Z0 = 1.56                  # dessus du stylobate
# crépis : trois marches
for i, (la, lb) in enumerate([(72.68, 33.78), (71.08, 32.38), (69.5, 30.9)]):
    s.rect(f"Marche {i + 1}", M, -la / 2, la / 2, -lb / 2, lb / 2, -0.6 if i == 0 else 0.52 * i - 0.05, 0.52 * (i + 1))

# positions des colonnes
def axes(n, demi):
    """n axes sur [-demi, demi], contraction des deux entrecolonnements d'angle (3,68 m)."""
    s_ = (2 * demi - 2 * 3.68) / (n - 3)
    return [-demi, -demi + 3.68] + [-demi + 3.68 + s_ * k for k in range(1, n - 3)] + [demi - 3.68, demi]
AL, BL = 69.5 / 2 - 1.05, 30.9 / 2 - 1.05
XA = axes(17, AL)            # le long des côtés, d'ouest (−) en est (+)
YB = axes(8, BL)             # en façade, du nord (−) au sud (+)
colonnes = {}                # (a, b) → hauteur du fût conservée (None : entière)
for b in YB:
    colonnes[(AL, b)] = None; colonnes[(-AL, b)] = None
for i, a in enumerate(XA):
    colonnes[(a, -BL)] = None                        # nord : entière
    rang_est = 16 - i                                # 0 = colonne d'angle est
    colonnes[(a, BL)] = 1.8 if 6 <= rang_est <= 10 else None

def poly(ac, bc, r, n=20, rot=0.0):
    return [(ac + r * math.cos(rot + 2 * math.pi * k / n), bc + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]
H_FUT, H_ECH, H_ABA = 9.57, 0.50, 0.36
entieres = [p for p, h in colonnes.items() if h is None]
tronquees = [p for p, h in colonnes.items() if h is not None]
s.prisme("Fûts", M, [poly(a, b, 0.952) for a, b in entieres], Z0 - 0.02, Z0 + H_FUT, taper=-1.27)
s.prisme("Échines", M, [poly(a, b, 0.742) for a, b in entieres], Z0 + H_FUT - 0.02, Z0 + H_FUT + H_ECH, taper=27.0)
s.prisme("Abaques", M, [[(a - 1.0, b - 1.0), (a + 1.0, b - 1.0), (a + 1.0, b + 1.0), (a - 1.0, b + 1.0)] for a, b in entieres],
         Z0 + H_FUT + H_ECH - 0.02, Z0 + 10.43)
s.prisme("Tambours sud", M, [poly(a, b, 0.952) for a, b in tronquees], Z0 - 0.02, Z0 + 1.8, taper=-1.27)

# entablement : architrave (10,43-11,78), frise (11,78-13,13), corniche (13,13-13,72)
ZA, ZF, ZC, ZT = Z0 + 10.43, Z0 + 11.78, Z0 + 13.13, Z0 + 13.72
E = 0.9                      # demi-largeur de l'architrave autour des axes
def poutre(a0, a1, b0, b1, z0, z1, nom, sail=0.0):
    s.rect(nom, M, min(a0, a1) - sail, max(a0, a1) + sail, min(b0, b1) - sail, max(b0, b1) + sail, z0, z1)
# façades : architrave, frise et corniche sur toute la largeur
for sg, nom in ((1, "est"), (-1, "ouest")):
    a = sg * AL
    poutre(a - E, a + E, -BL - E, BL + E, ZA - 0.02, ZF, f"Architrave {nom}")
    poutre(a - E + 0.05, a + E - 0.05, -BL - E + 0.05, BL + E - 0.05, ZF - 0.02, ZC, f"Frise {nom}")
    poutre(a - E, a + E, -BL - E, BL + E, ZC - 0.02, ZT, f"Corniche {nom}", sail=0.6)
# nord : architrave tout du long, frise et corniche sur les quatre travées de chaque bout
poutre(-AL, AL, -BL - E, -BL + E, ZA - 0.02, ZF, "Architrave nord")
for a0, a1 in ((XA[0], XA[4]), (XA[12], XA[16])):
    poutre(a0, a1, -BL - E + 0.05, -BL + E - 0.05, ZF - 0.02, ZC, "Frise nord")
    poutre(a0, a1, -BL - E, -BL + E, ZC - 0.02, ZT, "Corniche nord", sail=0.6)
# sud : entablement entier au-dessus des colonnes conservées, rien au-dessus de la brèche
for a0, a1 in ((XA[0], XA[6]), (XA[11], XA[16])):
    poutre(a0, a1, BL - E, BL + E, ZA - 0.02, ZF, "Architrave sud")
    poutre(a0, a1, BL - E + 0.05, BL + E - 0.05, ZF - 0.02, ZC, "Frise sud")
    poutre(a0, a1, BL - E, BL + E, ZC - 0.02, ZT, "Corniche sud", sail=0.6)
# triglyphes en façade : au-dessus de chaque colonne et de chaque entrecolonnement
tri = []
for sg in (1, -1):
    a = sg * (AL + E)
    pos = sorted(set(YB + [(YB[k] + YB[k + 1]) / 2 for k in range(7)]))
    for b in pos:
        tri.append([(a - sg * 0.1, b - 0.42), (a + sg * 0.12, b - 0.42), (a + sg * 0.12, b + 0.42), (a - sg * 0.1, b + 0.42)])
s.prisme("Triglyphes", M, tri, ZF, ZC - 0.05)

# frontons : tympan en retrait et corniche rampante, pente 13,7°
HW, HP = 15.45 + 0.6, 3.9
def fronton(sg, nom, breche):
    """Tympan de 0,9 à 2,4 m derrière le nu de la frise, corniches rampantes de +0,6 à −1,8 m."""
    nu = sg * (AL + E)
    def plan(a):
        o = s.xy(a, 0.0)
        return {"origin": [mm(o[0]), mm(o[1]), mm(ZT)], "x_dir": [s.eb[0], s.eb[1], 0.0], "y_dir": [0.0, 0.0, 1.0]}
    def sym(nom_, a, boucles, ep, op):
        s.L.append({"command": "solid.extrude", "params": {"sketch": s.esq(plan(a), boucles), "distance": mm(ep), "direction": "symmetric",
                                                           "name": nom_, **op}})
    sym(f"Tympan {nom}", nu - sg * 1.65, [[(-HW + 0.9, 0.0), (HW - 0.9, 0.0), (0.0, HP - 0.55)]], 1.5, s.op(M))
    sym(f"Corniches rampantes {nom}", nu - sg * 0.6, [[(-HW, 0.0), (0.0, HP), (0.0, HP - 0.75), (-HW + 1.2, 0.0)],
                                                      [(HW, 0.0), (0.0, HP), (0.0, HP - 0.75), (HW - 1.2, 0.0)]], 2.4, s.op(M))
    if breche:
        sym(f"Brèche du fronton {nom}", nu, [[(-3.5, 0.05), (3.5, 0.05), (3.5, HP + 1), (-3.5, HP + 1)]], 7.0,
            {"operation": "cut", "targets": [M]})
fronton(1, "est", True)
fronton(-1, "ouest", False)

# sekos : plate-forme intérieure, murs bas, mur ouest et porche ouest
s.rect("Plate-forme du sekos", M, -30.2, 30.2, -11.6, 11.6, Z0 - 0.05, Z0 + 0.7)
ZS = Z0 + 0.7
s.rect("Mur long nord, ouest", M, -23.4, 0.0, -10.85, -9.65, ZS - 0.02, ZS + 2.6)
s.rect("Mur long nord, est", M, 0.0, 23.4, -10.85, -9.65, ZS - 0.02, ZS + 1.2)
s.rect("Mur long sud", M, -23.4, 23.4, 9.65, 10.85, ZS - 0.02, ZS + 1.2)
s.rect("Mur est", M, 22.2, 23.4, -10.85, 10.85, ZS - 0.02, ZS + 0.8)
s.rect("Mur ouest", M, -23.4, -22.2, -10.85, 10.85, ZS - 0.02, ZS + 12.3)
s.L.append({"command": "solid.extrude", "params": {
    "sketch": s.esq("XY", [[s.xy(-24.0, -2.45), s.xy(-21.6, -2.45), s.xy(-21.6, 2.45), s.xy(-24.0, 2.45)]]),
    "distance": mm(10.0), "start_offset": mm(ZS), "name": "Grande porte ouest", "operation": "cut", "targets": [M]}})
PORCHE = [-9.75, -5.85, -1.95, 1.95, 5.85, 9.75]
s.prisme("Colonnes du porche ouest", M, [poly(-26.2, b, 0.85) for b in PORCHE], ZS - 0.02, ZS + 9.2, taper=-1.27)
s.prisme("Chapiteaux du porche ouest", M, [[(-26.2 - 0.9, b - 0.9), (-26.2 + 0.9, b - 0.9), (-26.2 + 0.9, b + 0.9), (-26.2 - 0.9, b + 0.9)] for b in PORCHE],
         ZS + 9.18, ZS + 9.8)
s.rect("Architrave du porche ouest", M, -27.05, -25.35, -10.85, 10.85, ZS + 9.78, ZS + 11.1)
s.prisme("Tambours du porche est", M, [poly(26.2, b, 0.85) for b in PORCHE], ZS - 0.02, ZS + 1.1, taper=-1.27)

s.couleur([M], "#e6dccb", "Marbre du Pentélique", rugo=0.75)
print(s.ecrire(sys.argv[1]), "commandes ;", len(entieres), "colonnes entières,", len(tronquees), "tronquées", file=sys.stderr)
