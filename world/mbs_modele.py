"""Marina Bay Sands (Moshe Safdie, 2010), d'après les cotes publiées et les emprises OSM (pas de LiDAR libre à Singapour).

Repère du kit : X est, Y nord, Z haut, mm ; origine = le nœud OSM node/4302905987 (tourism=hotel,
« Marina Bay Sands », wikidata Q548679), 103.8607226 / 1.2836965, au sol. C'est l'objet qui porte le nom
de l'ensemble : les trois tours (way/116801004, 172307472, 172307471) et le SkyPark (way/116800998) sont
quatre chemins distincts, et le modèle les couvre tous.

- Tours : trois tours de 55 étages, 193 m (OSM ; 194 m publiés), centres sur les emprises OSM, axes au cap
  35°, 25,3° et 17° (emprises de T1 et T2, tangente du SkyPark pour T3, dont l'emprise est incomplète).
  Chaque tour = deux jambes en « château de cartes » : la jambe est droite, la jambe ouest courbe, écartées
  de 49 m au sol (largeur des emprises : 52 et 50,5 m), réunies vers 78 m (23e étage) au-dessus de l'atrium.
  Longueur le long de l'axe : 56 m (emprises 58,7 et 61,1 m, atrium compris).
- SkyPark : emprise OSM (340 m, porte-à-faux d'environ 67 m au nord au-delà de la tour 3), plateau de
  193 à 199 m ; piscine à débordement de 146 m sur le
  bord ouest ; trois pavillons jusqu'à 205 m (OSM : 207 m au plus haut).
- Atrium bas entre les tours : parties OSM way/827847308 (18 m) et way/827847309 (13 m).
"""
import json, math, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script
from shapely.geometry import Polygon, LineString

D = __import__('os').environ.get('WORK', 'work') + '/mbs/'
W = json.load(open(D + 'parts.json'))['ways']
def poly(k): return Polygon(W[k]['xy']).buffer(0)
s = Script(0.0)

H_T = 193.0
# Tours : (nom, emprise OSM, cap de l'axe)
TOURS = [("Tour 1", '116801004', 35.0), ("Tour 2", '172307472', 25.3), ("Tour 3", '172307471', 17.0)]
LONG = 56.0
def profil_tour():
    """Coupe (u, z) d'une tour, u vers la droite de l'axe (est-sud-est) : jambe est droite, jambe ouest courbe qui
    s'appuie sur elle. Le SkyPark déborde de 15 m à l'ouest de l'axe des emprises et de 22 m à l'est : le haut de la
    tour (u de −5 à 23 m) est donc à l'est, et c'est la jambe ouest qui se penche."""
    n, zj = 14, 78.0
    int_o = [(-12.0 + 22.0 * (z / zj) ** 1.35, z) for z in [zj * (n - i) / n for i in range(n + 1)]]   # jonction → sol
    ext_o = [(-(5.0 + 21.0 * (1 - z / 120.0) ** 2), z) for z in [120.0 * i / n for i in range(n + 1)]]  # sol → 120 m
    return [(23.0, 0.0)] + [(10.0, 0.0)] + int_o + ext_o + [(-5.0, H_T), (23.0, H_T)]
PROF = profil_tour()
for nom, k, cap in TOURS:
    c = poly(k).centroid
    t = math.radians(cap)
    u = (math.cos(t), -math.sin(t))
    if k == '172307471':          # emprise incomplète : centre ramené sous le SkyPark, à 103 m de la tour 2 le long de l'arc
        c2 = poly('172307472').centroid
        cx, cy = c2.x + 103.0 * math.sin(math.radians(21.0)), c2.y + 103.0 * math.cos(math.radians(21.0))
    else:
        cx, cy = c.x, c.y
    s.vertical(nom, nom, (cx, cy, 0.0), u, [PROF], LONG)
# SkyPark : emprise OSM, plateau de 193 à 199 m
sp = poly('116800998')
spl = [(float(x), float(y)) for x, y in list(sp.exterior.coords)[:-1]]
s.prisme("Plateau", "SkyPark", [spl], 192.8, 199.0, monde=True)
# piscine à débordement le long du bord ouest (tours 1 à 3) : bande de 146 m, 1 m de creux
# axe des tours (T1 → T2 → T3), décalé de 8 m vers l'ouest : la piscine longe le bord ouest, côté ville, sur 146 m
axe = LineString([(-70.4, -132.0), (-60.0, -113.4), (-3.4, -11.9), (33.5, 84.3)])
axe_o = axe.offset_curve(8.0)
from shapely.ops import substring
ligne = substring(axe_o, 5.0, 151.0)
piscine = sp.buffer(-2.0).intersection(ligne.buffer(5.0, cap_style=2))
pis = [(float(x), float(y)) for x, y in list(piscine.exterior.coords)[:-1]]
s.prisme("Piscine creusée", "SkyPark", [pis], 198.0, 199.2, monde=True, operation="cut")
s.prisme("Eau", "Eau", [pis], 198.0, 198.85, monde=True)
# pavillons sur le plateau (restaurant au nord, club au sud, salons au centre)
for nom, (x, y), (a, b), h in (("Pavillon nord", (36.0, 120.0), (14.0, 22.0), 205.0), ("Pavillon centre", (8.0, 10.0), (12.0, 18.0), 203.0),
                               ("Pavillon sud", (-48.0, -100.0), (12.0, 18.0), 204.0)):
    t = math.radians(22.0); ea = (math.sin(t), math.cos(t)); eb = (math.cos(t), -math.sin(t))
    q = [(x + sa * b / 2 * ea[0] + sb * a / 2 * eb[0], y + sa * b / 2 * ea[1] + sb * a / 2 * eb[1]) for sa, sb in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
    s.prisme(nom, "SkyPark", [q], 198.9, h, monde=True)
# atrium bas entre les tours
for nom, k, h in (("Atrium sud", '827847308', 18.0), ("Atrium nord", '827847309', 13.0)):
    q = [(float(x), float(y)) for x, y in list(poly(k).exterior.coords)[:-1]]
    s.prisme(nom, nom, [q], -0.2, h, monde=True)
s.couleur(["Tour 1", "Tour 2", "Tour 3"], "#9fb1bd", "Verre et bandeaux des tours", metal=0.3, rugo=0.35)
s.couleur(["SkyPark"], "#e4e4df", "SkyPark", rugo=0.6)
s.couleur(["Eau"], "#3d9fc4", "Piscine", rugo=0.1)
s.couleur(["Atrium sud", "Atrium nord"], "#7f97a6", "Verrière de l'atrium", metal=0.2, rugo=0.3)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
