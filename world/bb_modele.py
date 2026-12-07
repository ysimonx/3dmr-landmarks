"""Tour Elizabeth (Big Ben, Londres, 1859), d'après les cotes publiées et l'emprise OSM way/123557148
(sans LiDAR libre dans le pipeline).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM (-0.1245735, 51.5007005)
au niveau du sol.
- Emprise OSM : faces à ±6,9-7,1 m du centre, contreforts d'angle jusqu'à ±7,4 m, axes au cap 6,4°
  (côtés relevés à 6,3-6,7° et 96,2-96,5°).
- Hauteur 96 m (publiée ; tag OSM height=96) ; cadrans de 7 m de diamètre centrés à 55 m (publiés) ;
  beffroi au-dessus de l'étage de l'horloge, flèche de fonte avec la lanterne d'Ayrton.
- Fût à panneaux gothiques perpendiculaires (trois registres de lancettes par face), aiguilles posées
  à 10 h 10.
"""
import math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, arc_brise

s = Script(6.4)
P = "Pierre"
s.rect("Socle", P, -7.1, 7.1, -7.1, 7.1, -0.5, 4.5)
s.rect("Fût", P, -6.8, 6.8, -6.8, 6.8, 4.3, 49.2)
for sa in (-1, 1):
    for sb in (-1, 1):
        s.rect(f"Contrefort {sa}{sb}", P, min(6.0 * sa, 7.4 * sa), max(6.0 * sa, 7.4 * sa), min(6.0 * sb, 7.4 * sb), max(6.0 * sb, 7.4 * sb), 4.3, 62.0)
s.rect("Corniche", P, -7.3, 7.3, -7.3, 7.3, 49.0, 50.6)
s.rect("Étage de l'horloge", P, -7.0, 7.0, -7.0, 7.0, 50.4, 61.4)
s.rect("Balcon", P, -7.5, 7.5, -7.5, 7.5, 61.2, 62.2)
s.rect("Beffroi", P, -6.4, 6.4, -6.4, 6.4, 62.0, 71.2)
s.rect("Parapet", P, -6.9, 6.9, -6.9, 6.9, 71.0, 72.6)
for sa in (-1, 1):   # pinacles d'angle du beffroi
    for sb in (-1, 1):
        s.rect(f"Pinacle {sa}{sb}", P, 5.6 * sa - 0.8, 5.6 * sa + 0.8, 5.6 * sb - 0.8, 5.6 * sb + 0.8, 62.0, 74.5)
        s.rect(f"Flèche du pinacle {sa}{sb}", P, 5.6 * sa - 0.8, 5.6 * sa + 0.8, 5.6 * sb - 0.8, 5.6 * sb + 0.8, 74.3, 77.5, taper=-13.0)
# faces : normale (na, nb) et direction en travers
FACES = [((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0))]
def plan_face(n, t, d):
    na, nb = n; ta, tb = t
    o = s.xy(na * d, nb * d)
    x = (ta * s.ea[0] + tb * s.eb[0], ta * s.ea[1] + tb * s.eb[1])
    return (o[0], o[1], 0.0), x
for k, (n, t) in enumerate(FACES):
    o, x = plan_face(n, t, 6.8)
    # lancettes du fût, trois registres
    lanc = []
    for z0, z1 in ((6.0, 18.5), (20.0, 32.5), (34.0, 47.0)):
        for c in (-4.2, -1.4, 1.4, 4.2):
            lanc.append([(c + px, pz) for px, pz in arc_brise(1.9, z0, z1 - 1.6, z1, n=6)])
    s.vertical(f"Lancettes {k}", P, o, x, lanc, 0.5, operation="cut")
    # baies du beffroi
    o2, x2 = plan_face(n, t, 6.4)
    s.vertical(f"Baies {k}", P, o2, x2, [[(c + px, pz) for px, pz in arc_brise(2.3, 63.2, 68.0, 70.2, n=6)] for c in (-3.3, 0.0, 3.3)], 1.6, operation="cut")
    # cadran : cadre doré, disque d'opaline, aiguilles à 10 h 10
    o3, x3 = plan_face(n, t, 7.05)
    s.vertical(f"Cadre {k}", f"Cadre {k}", o3, x3, [[(-4.1, 51.4), (4.1, 51.4), (4.1, 59.6), (-4.1, 59.6)]], 0.3)
    o4, x4 = plan_face(n, t, 7.25)
    s.vertical(f"Cadran {k}", f"Cadran {k}", o4, x4, [[(3.5 * math.cos(2 * math.pi * i / 48), 55.5 + 3.5 * math.sin(2 * math.pi * i / 48)) for i in range(48)]], 0.2)
    o5, x5 = plan_face(n, t, 7.4)
    ai = []
    for ang, L, w in ((math.radians(60), 2.7, 0.22), (math.radians(-60), 3.4, 0.14)):   # depuis 12 h, sens horaire vu de face
        dx, dz = math.sin(ang), math.cos(ang); nx, nz = dz * w, -dx * w
        ai.append([(-0.4 * dx + nx, 55.5 - 0.4 * dz + nz), (L * dx + nx, 55.5 + L * dz + nz), (L * dx - nx, 55.5 + L * dz - nz), (-0.4 * dx - nx, 55.5 - 0.4 * dz - nz)])
    s.vertical(f"Aiguille des heures {k}", f"Aiguilles {k}", o5, x5, [ai[1]], 0.12)
    s.vertical(f"Aiguille des minutes {k}", f"Aiguilles {k}", o5, x5, [ai[0]], 0.12)
# flèche de fonte, lucarnes, lanterne d'Ayrton, épi
F = "Flèche"
s.rect("Toit", F, -6.2, 6.2, -6.2, 6.2, 72.4, 85.6, taper=-19.5)
for k, (n, t) in enumerate(FACES):
    na, nb = n; ta, tb = t
    for c in (-1.6, 1.6):
        a0, b0 = na * 4.2 + ta * c, nb * 4.2 + tb * c
        a1, b1 = na * 5.4 + ta * c, nb * 5.4 + tb * c
        s.rect(f"Lucarne {k}{c}", F, min(a0, a1) - abs(ta) * 0.55, max(a0, a1) + abs(ta) * 0.55, min(b0, b1) - abs(tb) * 0.55, max(b0, b1) + abs(tb) * 0.55, 74.5, 77.0)
s.rect("Lanterne", F, -1.6, 1.6, -1.6, 1.6, 85.4, 89.6)
s.rect("Toit de la lanterne", F, -1.7, 1.7, -1.7, 1.7, 89.4, 93.0, taper=-24.0)
s.poly_reg("Épi", "Épi", 0.0, 0.0, 0.25, 8, 92.8, 96.0, taper=-3.5)
s.couleur([P], "#cdbd98", "Calcaire d'Anston", rugo=0.9)
s.couleur([F], "#3c4550", "Fonte peinte", metal=0.3, rugo=0.6)
s.couleur([f"Cadre {k}" for k in range(4)] + ["Épi"], "#c9a24a", "Dorure", metal=0.8, rugo=0.35)
s.couleur([f"Cadran {k}" for k in range(4)], "#f1ecdc", "Verre opalin", rugo=0.4)
s.couleur([f"Aiguilles {k}" for k in range(4)], "#1d1f22", "Fonte noire", metal=0.3, rugo=0.5)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
