"""Transamerica Pyramid (William Pereira, 1972), relevée au LiDAR USGS 3DEP CA_SanFrancisco_1_B23 (EPT, 2023,
≈ 30 points/m² ; classe 1 = sursol, 2 = sol). Ancre : centre de l'emprise OSM (way/24222973), sol 5,18 m.

Relevé (hauteurs au-dessus du sol) :
- emprise carrée de 54,5 m tournée de 9° ; axe de la pyramide en (u, v) = (0,85 ; −0,35) avec
  u = x cos 9° + y sin 9°, v = −x sin 9° + y cos 9° ;
- demi-côté 21,8 − 0,0892 (h − 34) sur les quatre faces (5,1°), droit jusqu'au sommet relevé à 259,9 m
  (260 m publiés), demi-côté 1,65 à 259,5 m ;
- ailes est (ascenseurs) et ouest (escaliers, fumées) : faces extérieures verticales à |u − 0,85| = 13,65,
  largeur v ± 3,75, sortent de la pyramide vers 126 m ; toit 203,8 m au bord, 205,6 m contre la pyramide ;
- base : colonnes inclinées, demi-largeur 27,4 à 5 m, 25,9 à 10 m, 24,75 à 14 m, 23,35 à 18 m ;
  au-dessus de 18 m la pente générale.
Les points jusqu'à u ≈ 28,9 sous 30 m à l'est sont les arbres de Redwood Park : ignorés.
"""
import math, sys

SP = __import__('os').environ.get('WORK', 'work')
sys.path.insert(0, SP)
from sclib import Script

C9, S9 = math.cos(math.radians(9)), math.sin(math.radians(9))
EU, EV = (C9, S9), (-S9, C9)                    # directions u et v dans le repère monde (x est, y nord)
UC, VC = 0.85, -0.35
AX = (UC * C9 - VC * S9, UC * S9 + VC * C9)      # axe de la pyramide, monde
PENTE = 0.0892                                   # demi-côté perdu par mètre de hauteur (5,1°)
TAPER = -math.degrees(math.atan(PENTE))
def hw(h): return 21.8 - PENTE * (h - 34.0)
def W(u, v): return (AX[0] + u * EU[0] + v * EV[0], AX[1] + u * EU[1] + v * EV[1])
def carre(d): return [W(-d, -d), W(d, -d), W(d, d), W(-d, d)]

s = Script(0.0)
T, V = "Transamerica", "Vitrages"
H0, HS = 17.0, 259.9

# Corps de la pyramide, du transfert de la base au toit du 48e (205 m) ; au-dessus, la flèche, ses faces
# 0,4 m en retrait (relevé : 5,61 contre 6,10 à 208 m, 2,92 contre 3,25 à 240 m, 1,48 contre 1,82 à 256 m).
HT, RF = 205.0, 0.4
s.prisme("Pyramide", T, [carre(hw(H0))], H0, HT, taper=TAPER, monde=True)
s.prisme("Flèche", T, [carre(hw(HT) - RF)], HT - 0.2, HS, taper=TAPER, monde=True)
s.prisme("Poutre de transfert", T, [carre(hw(H0) + 0.25)], H0 - 0.3, H0 + 1.0, monde=True)

# Arêtes chanfreinées : sur la diagonale, le LiDAR s'arrête 0,87 m avant l'angle du carré de 40 à 120 m
# (29,05 contre 29,88 à 40 m, 18,92 contre 19,79 à 120 m), 0,25 m sur la flèche. Le chanfrein garde sa
# largeur en montant : une découpe par arête, profil (diagonale, z), et non un tronc à huit pans dépouillé.
R2 = math.sqrt(2)
DIAG = [(EU[0] * sa + EV[0] * sb, EU[1] * sa + EV[1] * sb) for sa, sb in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
def chanfreins(corps, retrait, nom):
    for k, dg in enumerate(DIAG):
        dg = (dg[0] / R2, dg[1] / R2)
        bas = [(hw(z) * R2 - 0.87 - retrait * R2, z) for z in (H0 - 0.5, HT)]
        haut = [((hw(z) - RF) * R2 - 0.25, z) for z in (HT, HS + 0.5)]
        prof = bas + haut + [(40.0, HS + 0.5), (40.0, H0 - 0.5)]
        s.vertical(f"{nom} {k}", corps, (AX[0], AX[1], 0.0), dg, [prof], 4.0, operation="cut")
chanfreins(T, 0.0, "Chanfrein")

# Ailes : profil (u, z) extrudé de 7,5 m en v, l'est puis l'ouest par symétrie.
for sg, nom in ((1, "Aile est (ascenseurs)"), (-1, "Aile ouest (escaliers)")):
    prof = [(0.0, 100.0), (13.65, 100.0), (13.65, 203.8), (6.0, 205.8), (0.0, 205.8)]
    s.vertical(nom, T, (AX[0], AX[1], 0.0), (sg * EU[0], sg * EU[1]), [prof], 7.5)

# Colonnes de la base, en Y : face extérieure de 29,6 m au sol à 23,5 m à 17 m (relevé, 0,36 m par mètre :
# 27,1 à 7 m, 25,6 à 11 m, 24,2 à 15 m). Coupes du LiDAR le long de chaque face : vers 8,5 m, des grappes
# en t = 0, ±9, ±18 ; vers 12,5 m, un pas régulier de 4,5 m ; vers 15,5 m, des grappes en t = ±4,5, ±13,5,
# ±22,5. D'où un fût en t = 9 j jusqu'à 6 m, puis deux bras vers les nœuds hauts. Esquisses dans le plan
# incliné de la face (au milieu de l'épaisseur de 1,6 m), une par famille de pièces pour qu'aucune boucle
# n'en chevauche une autre.
faces = [(EU, EV), (EV, (-EU[0], -EU[1])), ((-EU[0], -EU[1]), (-EV[0], -EV[1])), ((-EV[0], -EV[1]), EU)]
FRUIT, EP = 0.359, 1.6
def ext(z): return 23.5 + FRUIT * (H0 - z)
NS = math.hypot(1.0, FRUIT)
ZN, ZH = 6.0, H0 + 0.6                           # nœud des Y, haut des bras (dans la poutre de transfert)
def plan_incline(n, t):
    o = ext(0.0) - EP / 2
    return {"origin": [round((AX[0] + o * n[0]) * 1000), round((AX[1] + o * n[1]) * 1000), 0],
            "x_dir": [t[0], t[1], 0.0], "y_dir": [-FRUIT * n[0] / NS, -FRUIT * n[1] / NS, 1.0 / NS]}
def piece(t0, z0, t1, z1, w):
    return [(t0 - w / 2, z0 * NS), (t0 + w / 2, z0 * NS), (t1 + w / 2, z1 * NS), (t1 - w / 2, z1 * NS)]
# Poutre en anneau aux nœuds des Y : entre les fûts, un dessus plat à 6,1 m de n = 25,5 à 27,2 sur les
# quatre faces (déciles 5,6 / 6,1 / 6,2 m) ; dessous la place, au travers des bras le sol.
def octogone(d, c):
    pts = []
    for sa, sb in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        pts += [W(sa * d, sb * (d - c)), W(sa * (d - c), sb * d)] if sa * sb > 0 else [W(sa * (d - c), sb * d), W(sa * d, sb * (d - c))]
    return pts
s.prisme("Poutre des nœuds", T, [octogone(27.25, 1.23), carre(25.5)], 5.3, 6.15, monde=True)
for k, (n, t) in enumerate(faces):
    fam = {"fûts": [piece(tb, -0.5, tb, ZN + 0.8, 1.8) for tb in (-18, -9, 0, 9, 18)],
           "bras gauches": [piece(tb, ZN, tb - 4.5, ZH, 1.5) for tb in (-18, -9, 0, 9, 18)],
           "bras droits": [piece(tb, ZN, tb + 4.5, ZH, 1.5) for tb in (-18, -9, 0, 9, 18)]}
    for nom, boucles in fam.items():
        e = s.esq(plan_incline(n, t), boucles)
        s.L.append({"command": "solid.extrude", "params": {"sketch": e, "distance": round(EP * 1000),
                    "direction": "symmetric", "name": f"Colonnes {k} {nom}", **s.op(T)}})
    dg = ((n[0] + t[0]) / R2, (n[1] + t[1]) / R2)
    col = [(ext(-0.5), -0.5), (ext(-0.5) - EP, -0.5), (ext(ZH) - EP, ZH), (ext(ZH), ZH)]
    s.vertical(f"Colonne d'angle {k}", T, (AX[0], AX[1], 0.0), dg, [[(a * R2 - 0.87, z) for a, z in col]], 2.0)

# Fenêtres : 3 678 publiées. Une esquisse par face et par étage, posée sur la face à mi-hauteur de
# la fenêtre, découpe symétrique de 1 m ; le verre est un tronc de pyramide 0,35 m en retrait.
PAS_ETAGE, LARG, HAUT, PAS = 3.96, 0.9, 1.8, 1.524
fen = 0
etages = [21.0 + PAS_ETAGE * k for k in range(45)]
for k, (n, t) in enumerate(faces):
    aile = k in (0, 2)                           # faces ±u : les ailes y sortent au-dessus de 126 m
    for z in etages:
        if z + HAUT > 198.0: break
        nc = hw(z + HAUT / 2)
        m = int((2 * nc - 3.0) // PAS)
        if m < 2: continue
        mg = -m * PAS / 2
        boucles = []
        for i in range(m):
            u0 = mg + i * PAS + (PAS - LARG) / 2
            if aile and z > 118.0 and abs(u0 + LARG / 2) < 3.75 + LARG / 2 + 0.4: continue
            boucles.append([(u0, z), (u0 + LARG, z), (u0 + LARG, z + HAUT), (u0, z + HAUT)])
        if not boucles: continue
        fen += len(boucles)
        s.vertical(f"Fenêtres {k}-{z:.0f}", T, (AX[0] + nc * n[0], AX[1] + nc * n[1], 0.0), t, boucles, 1.0,
                   operation="cut")

s.prisme("Verre", V, [carre(hw(H0) - 0.35)], H0 + 0.8, 200.0, taper=TAPER, monde=True)
chanfreins(V, 0.35, "Chanfrein du verre")
s.prisme("Hall vitré", V, [carre(20.5)], -0.5, H0 + 1.9, monde=True)
s.couleur([T], "#e8e6df", "Quartz concassé", rugo=0.8)
s.couleur([V], "#2a3036", "Verre", metal=0.1, rugo=0.3)
print(s.ecrire(sys.argv[1]), "commandes,", fen, "fenêtres", file=sys.stderr)
