"""Capitole des États-Unis (William Thornton, 1793 ; ailes et dôme de Thomas U. Walter, 1851-1866),
relevé au LiDAR USGS 3DEP MD-VA Sandy NCR 2014 (EPT, ≈ 6 points/m² ; classes 1 et 17 = sursol).

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/66418809
(-77.0090014, 38.8898134) au niveau du parvis est (26,9 m NAVD88 ; la hauteur publiée de 288 ft,
87,6 m, se compte depuis là).

Corps de bâtiment : tranches de la grille du sursol à 1 m (plus haut point par maille), fermées de
2 m (3 m pour les toits), ouvertes de 2 m, simplifiées à 0,8-1 m, découpées par l'emprise OSM : marches et terrasses de l'est de 0 à 6,4 m,
corps jusqu'aux égouts (19,2 m), toits plats ou à faible pente de 19,2 à 23,7 m en gradins de 0,8 m.
Modelés à part, d'après les coupes du LiDAR :
- dôme, centre (−5,3 ; 0,6) (rayon extérieur de l'attique le plus régulier sur 16 secteurs) : socle
  octogonal (apothème 21,8 m) et stylobate (rayon 20,9 m) jusqu'à 26,9 m, péristyle de 36 colonnes au
  rayon 18,9 m, entablement jusqu'au rayon 19,9 m (39,3 m), balustrade à 41,0 m (LiDAR 67,9 m NAVD88),
  attique au rayon 17,0 m jusqu'à 48,75 m, anneau à 51,3 m (rayon 15,45), coupole relevée au rayon (p75
  par anneau de 0,5 m) jusqu'à 65 m, 36 nervures, lanterne (rayon 3,95 m) jusqu'à 76,15 m, sa coupole
  à 78,4 m ;
  Statue de la Liberté armée (Thomas Crawford, 5,94 m) sur son globe, sommet à 87,6 m (publié ;
  dernier point LiDAR 87,1 m) ;
- frontons des trois portiques est : central (faîte est-ouest à 23,8 m, égouts à 20,0 m, y ±10,5),
  Sénat et Chambre (faîtes à 22,45 m en y ±89,25, égouts à 19,5 m, larges de 21,5 m) ; sous chacun,
  une loggia ouverte et deux rangs de huit colonnes corinthiennes ;
- deux coupoles basses sur les anciennes chambres (centres (−5,45 ; ±39,0)) : calotte du rayon
  10,6 m (21,4 m) au rayon 3,6 m (23,9 m), lanternon à 27,3-27,5 m.
"""
import json, math, sys
import numpy as np, shapely
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
sys.path.insert(0, __import__('os').environ.get('VUE3D_IGN', '../../vue-3d-ign'))
from sclib import Script, revolution
from raster_poly import fermer, ouvrir, polygones
from local import vers_local
from vue3d.modeles3d import emprises

D = __import__('os').environ.get('WORK', 'work') + '/capi/'
I = json.load(open(D + 'info.json')); L0, B0 = I['ancre']
H = np.load(D + 'haut.npy')            # grille 1 m, x0 = −70, y1 = 125, hauteurs au-dessus de 26,9 m
PAS, X0, Y1 = 1.0, -70.0, 125.0
P = emprises(json.load(open(D + 'el.json')))[0]
X, Y = vers_local(np.array(P.exterior.xy[0]), np.array(P.exterior.xy[1]), L0, B0)
EMP = shapely.Polygon(zip(X, Y)).buffer(0.8)
ny, nx = H.shape
XX, YY = np.meshgrid(X0 + (np.arange(nx) + 0.5) * PAS, Y1 - (np.arange(ny) + 0.5) * PAS)

DX, DY = -5.3, 0.6                      # axe du dôme
C, DO, SL = "Capitole", "Dôme", "Statue"
GABLES = [  # (nom, x0, x1, y0, y1, égout, faîte)
    ("Fronton central", 15.5, 31.8, -10.3, 10.7, 20.0, 23.8),
    ("Fronton du Sénat", 15.0, 38.6, 78.5, 100.0, 19.5, 22.45),
    ("Fronton de la Chambre", 15.0, 38.6, -100.0, -78.5, 19.5, 22.45),
]
PETITES = [(-5.45, 39.0), (-5.45, -38.7)]
# plafonds de la grille là où un volume est modelé à part
Hc = H.copy()
Hc = np.where(np.hypot(XX - DX, YY - DY) < 21.5, np.minimum(Hc, 21.0), Hc)
for nom, x0, x1, y0, y1, ze, zf in GABLES:
    Hc = np.where((XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1), np.minimum(Hc, ze - 0.2), Hc)
for cx, cy in PETITES:
    Hc = np.where(np.hypot(XX - cx, YY - cy) < 10.6, np.minimum(Hc, 20.5), Hc)

s = Script(0.0)
TRANCHES = [(0.4, -2.0, 0.8, 12), (1.6, 0.8, 2.0, 12), (2.8, 2.0, 3.2, 12), (4.0, 3.2, 4.4, 12), (5.2, 4.4, 5.6, 12),
            (6.0, 5.6, 6.4, 12), (15.0, 6.4, 19.2, 30), (19.6, 19.2, 20.0, 20), (20.4, 20.0, 20.8, 20), (21.2, 20.8, 21.6, 15),
            (22.0, 21.6, 22.4, 12), (22.8, 22.4, 23.2, 10), (23.4, 23.2, 23.7, 10)]
for k, (seuil, z0, z1, amin) in enumerate(TRANCHES):
    # toits (au-dessus de 19 m) lissés davantage : des formes nettes plutôt que l'escalier des mailles
    haut = z0 >= 19.0
    m = ouvrir(fermer(Hc >= seuil, 3 if haut else 2), 2)
    polys = [g.intersection(EMP) for g in polygones(m, X0, Y1, PAS, simpl=1.0 if haut else 0.8, aire_min=amin)]
    polys = [q for g in polys for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area >= amin]
    for i, q in enumerate(polys):
        q = q.simplify(0.6)
        boucles = [list(q.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in q.interiors if shapely.Polygon(r).area > 4]
        s.prisme(f"Tranche {k} {i}", C, boucles, z0, z1, monde=True)
    print(k, seuil, len(polys), 'polygones', round(sum(q.area for q in polys)), 'm²', file=sys.stderr)

def R(x0, x1, y0, y1): return [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
def cercle(xc, yc, r, n=16): return [[(xc + r * math.cos(2 * math.pi * i / n), yc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]]

# frontons : prismes triangulaires, faîtage est-ouest, posés sur un entablement
for nom, x0, x1, y0, y1, ze, zf in GABLES:
    yc = (y0 + y1) / 2
    s.prisme(f"Entablement {nom}", C, R(x0, x1, y0, y1), ze - 1.4, ze, monde=True)
    s.vertical(nom, C, ((x0 + x1) / 2, 0.0, 0.0), (0.0, 1.0),
               [[(y0 - 0.3, ze - 0.05), (y1 + 0.3, ze - 0.05), (y1 + 0.3, ze + 0.3), (yc, zf), (y0 - 0.3, ze + 0.3)]], x1 - x0)
# loggias ouvertes sous les frontons et deux rangs de huit colonnes corinthiennes
LOGGIAS = [  # (x0, x1, y centre, demi-largeur, sol, dessous de l'entablement, x des deux rangs)
    (24.0, 32.2, 0.2, 10.0, 6.4, 18.6, (31.0, 27.7)),
    (33.0, 39.0, 89.25, 10.3, 6.3, 18.1, (37.9, 34.8)),
    (33.0, 39.0, -89.25, 10.3, 6.3, 18.1, (37.9, 34.8)),
]
for j, (x0, x1, yc, dy, zs, zt, rangs) in enumerate(LOGGIAS):
    s.prisme(f"Loggia {j}", C, R(x0, x1, yc - dy, yc + dy), zs, zt, monde=True, operation="cut")
    for xr in rangs:
        for k in range(8):
            yk = yc + (k - 3.5) * 2.55
            s.prisme(f"Colonne {j} {xr} {k}", C, cercle(xr, yk, 0.6), zs - 0.05, zt - 0.7, monde=True, taper=-0.35)
            s.prisme(f"Chapiteau {j} {xr} {k}", C, R(xr - 0.75, xr + 0.75, yk - 0.75, yk + 0.75), zt - 0.75, zt + 0.05, monde=True)
# coupoles des anciennes chambres
for i, (cx, cy) in enumerate(PETITES):
    revolution(s, f"Coupole basse {i}", C, cx, cy, [(0, 20.3), (10.6, 20.3), (10.6, 21.4), (9.0, 22.1), (7.0, 23.0),
                                                     (5.0, 23.6), (3.6, 23.9), (3.6, 27.35), (0, 27.35)])

# ---- dôme ----
s.poly_reg("Socle du dôme", DO, DY, DX, 21.8 / math.cos(math.pi / 8), 8, 20.6, 25.9, rot=math.pi / 8)
revolution(s, "Stylobate du péristyle", DO, DX, DY, [(0, 25.8), (20.9, 25.8), (20.9, 26.9), (0, 26.9)])
revolution(s, "Tambour", DO, DX, DY, [(0, 26.8), (16.95, 26.8), (16.95, 48.25), (17.2, 48.25), (17.2, 48.75), (0, 48.75)])
for k in range(36):
    a = 2 * math.pi * (k + 0.5) / 36
    xk, yk = DX + 18.9 * math.cos(a), DY + 18.9 * math.sin(a)
    s.prisme(f"Colonne du péristyle {k}", DO, cercle(xk, yk, 0.55), 26.85, 37.9, monde=True, taper=-0.3)
    s.prisme(f"Chapiteau du péristyle {k}", DO, cercle(xk, yk, 0.75, 8), 37.85, 38.4, monde=True)
revolution(s, "Entablement du péristyle", DO, DX, DY, [(16.9, 38.35), (19.9, 38.35), (19.9, 39.3), (16.9, 39.3)])
revolution(s, "Balustrade du péristyle", DO, DX, DY, [(18.2, 39.25), (19.3, 39.25), (19.3, 41.0), (18.2, 41.0)])
PROFIL = [(13.75, 52.85), (13.25, 54.1), (12.75, 56.5), (12.25, 58.1), (11.75, 59.0), (11.25, 59.9), (10.75, 60.7),
          (10.25, 61.4), (9.75, 61.9), (9.25, 62.5), (8.75, 63.0), (8.25, 63.4), (7.75, 63.8), (7.25, 64.1),
          (6.75, 64.5), (6.25, 64.8)]
revolution(s, "Coupole", DO, DX, DY, [(0, 48.7), (15.45, 48.7), (15.45, 51.3), (14.6, 51.5), (14.2, 51.9)] + PROFIL
           + [(5.6, 65.0), (0, 65.0)])
# 36 nervures de la coupole (0,15 m au-dessus de la coque)
for k in range(36):
    a = 2 * math.pi * k / 36
    ux, uy = math.cos(a), math.sin(a)
    pts = [(r + 0.1, z + 0.15) for r, z in PROFIL] + [(r - 0.6, z - 0.4) for r, z in PROFIL[::-1]]
    s.vertical(f"Nervure {k}", DO, (DX, DY, 0.0), (ux, uy), [pts], 0.4)
revolution(s, "Socle de la lanterne", DO, DX, DY, [(0, 64.9), (5.4, 64.9), (5.4, 67.2), (0, 67.2)])
revolution(s, "Lanterne", DO, DX, DY, [(0, 67.1), (3.2, 67.1), (3.2, 75.35), (3.95, 75.35), (3.95, 76.15), (3.0, 76.5),
                                       (2.2, 77.2), (1.4, 78.2), (0, 78.4)])
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    s.prisme(f"Colonne de la lanterne {k}", DO, cercle(DX + 3.55 * math.cos(a), DY + 3.55 * math.sin(a), 0.25, 10), 67.15, 75.4, monde=True)
# globe et Statue de la Liberté armée (bronze)
revolution(s, "Piédestal", SL, DX, DY, [(0, 78.3), (1.0, 78.3), (1.0, 79.7), (0.8, 79.7), (0.8, 80.2), (0, 80.2)])
revolution(s, "Globe", SL, DX, DY, [(0, 80.15), (0.5, 80.25), (0.85, 80.6), (0.95, 80.95), (0.85, 81.3), (0.5, 81.6), (0, 81.66)])
revolution(s, "Statue", SL, DX, DY, [(0, 81.6), (0.95, 81.6), (0.9, 82.6), (0.78, 84.0), (0.62, 85.3), (0.42, 85.8),
                                     (0.38, 86.3), (0.42, 86.6), (0.3, 87.0), (0.12, 87.6), (0, 87.6)])
s.couleur([C], "#e9e5da", "Grès peint et marbre", rugo=0.7)
s.couleur([DO], "#f1eee7", "Fonte peinte en blanc", metal=0.1, rugo=0.5)
s.couleur([SL], "#4a463c", "Bronze", metal=0.7, rugo=0.45)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
