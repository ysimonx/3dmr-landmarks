"""Oriental Pearl Tower (Shanghai, Jiang Huancheng, 1994), d'après les cotes publiées et les building:part
OSM autour de way/40778038 (sans LiDAR libre).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/40778038
(121.4952621, 31.2418937) au niveau du sol.
- Trois colonnes de 9 m de diamètre (parts r_eq 4,70 m) à 9,2 m de l'axe, caps 80,3°, 202,4°, 321,3°,
  du sol jusque dans la sphère haute.
- Trois piliers inclinés de 7 m (parts r_eq 3,29, sections horizontales circulaires) aux caps 21,6°,
  138,4°, 261,9° : distance à l'axe = 56,9 − 0,581 z (ajustée sur 10 tronçons, résidu 0,5 m), jusque
  dans la sphère basse.
- Sphère basse : centre 96,5 m, diamètre 50 m (publié ; parts 72-121 m) ; cinq petites sphères de 22 m
  aux centres des parts (145, 167,4, 189,9, 212,3, 234,8 m) ; sphère haute de 45 m centrée à 275 m
  (parts 252,9-297,1, belvédère à 263 m publié) ; fût 297-348 m ; « Space Module » de 14 m centré
  à 348 m (dernier étage à 351 m publié) ; antenne de 137 m jusqu'à 468 m (publié), en deux tronçons
  (parts 347,7-406,2 r 2,6 et 406,2-468 r 1,6).
- Socle : l'emprise OSM limitée au disque de 28 m (hall d'entrée entre les colonnes), 8 m de haut.
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, revolution, mm
from shapely.geometry import Polygon, Point

D = __import__('os').environ.get('WORK', 'work') + '/opt/'
el = json.load(open(D + 'el.json'))
AX = (-0.2, -0.05)
s = Script(0.0)
def pt(cap, r, c=AX):
    t = math.radians(cap); return (c[0] + r * math.sin(t), c[1] + r * math.cos(t))
def cercle(c, r, n=32):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def sphere(nom, corps, zc, R):
    s.L.append({"command": "solid.sphere", "params": {"radius": mm(R), "center": [mm(AX[0]), mm(AX[1]), mm(zc)], **s.op(corps), "name": nom}})

B = "Béton"
# socle : emprise OSM dans le disque de 28 m
socle = Polygon(el['emprise']).buffer(0).intersection(Point(AX).buffer(28.0, 64)).simplify(0.3)
if socle.geom_type != 'Polygon': socle = max(socle.geoms, key=lambda g: g.area)
s.prisme("Socle", B, [list(socle.exterior.coords)[:-1]], -1.0, 8.0, monde=True)
# trois colonnes
for k, cap in enumerate((80.3, 202.4, 321.3)):
    s.prisme(f"Colonne {k + 1}", B, [cercle(pt(cap, 9.15), 4.6)], 7.8, 278.0, monde=True)
# sphère basse (sur les colonnes) puis les trois piliers inclinés, qui y plongent
SPH = "#c2185b"
for k, cap in enumerate((21.6, 138.4, 261.9)):
    secs = []
    for z in (-1.0, 88.0):
        c = pt(cap, 56.9 - 0.581 * z)
        secs.append({"sketch": s.esq({"origin": [0, 0, mm(z)], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 1.0, 0.0]}, [cercle(c, 3.4, 28)])})
    s.L.append({"command": "solid.loft", "params": {"sections": secs, "name": f"Pilier incliné {k + 1}", **s.op(B)}})
# fût au-dessus de la sphère haute
s.poly_reg("Fût haut", B, AX[1], AX[0], 4.7, 24, 290.0, 349.0)
# sphères, chacune son corps
sphere("Sphère basse", "Sphère basse", 96.5, 25.0)
for k, zc in enumerate((145.0, 167.4, 189.9, 212.3, 234.8)):
    sphere(f"Petite sphère {k + 1}", f"Petite sphère {k + 1}", zc, 11.2)
sphere("Sphère haute", "Sphère haute", 275.0, 22.5)
sphere("Space Module", "Space Module", 348.0, 7.0)
# bandeaux argentés (cerclages) des deux grandes sphères, au-dessus et au-dessous de la ceinture vitrée
for nom, zc, R in (("basse", 96.5, 25.0), ("haute", 275.0, 22.5)):
    for dz in (-0.42, 0.42):
        z = zc + dz * R; r = math.sqrt(R * R - (dz * R) ** 2) + 0.25
        revolution(s, f"Cerclage {nom} {dz}", f"Cerclage {nom} {dz}", AX[0], AX[1], [(r - 1.2, z - 0.6), (r, z - 0.6), (r, z + 0.6), (r - 1.2, z + 0.6)])
# antenne de 137 m
AN = "Antenne"
s.poly_reg("Antenne 1", AN, AX[1], AX[0], 2.6, 16, 354.0, 406.4, taper=-math.degrees(math.atan(0.5 / 52.4)))
s.poly_reg("Antenne 2", AN, AX[1], AX[0], 1.6, 16, 406.2, 468.0, taper=-math.degrees(math.atan(1.2 / 61.8)))
s.couleur([B], "#d8d4cc", "Béton clair", rugo=0.85)
s.couleur(["Sphère basse", "Sphère haute", "Space Module"] + [f"Petite sphère {k + 1}" for k in range(5)], SPH, "Verre rose", metal=0.25, rugo=0.3)
s.couleur([f"Cerclage {n} {d}" for n in ("basse", "haute") for d in (-0.42, 0.42)], "#c9cdd2", "Argent", metal=0.7, rugo=0.35)
s.couleur([AN], "#bfc3c6", "Acier", metal=0.6, rugo=0.4)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
