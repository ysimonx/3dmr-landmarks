"""Tower Bridge (Horace Jones, John Wolfe Barry, 1886-1894), d'après les cotes publiées et les
emprises et building:part OSM (way/378541210 et voisines). LiDAR de l'Environment Agency essayé :
le WCS répondait 429 (trop de requêtes), pas utilisé.

Repère du kit : X est, Y nord, Z haut, mm ; origine = centre de l'emprise OSM way/378541210
(-0.0753419, 51.5055426), Z 0 = niveau des hautes eaux (les hauteurs OSM et publiées y sont
rapportées : tablier fermé à 8,6 m, passerelles à 42 m, tours de 65 m).
- Axe du pont au cap 22,65° (rectangle minimal de l'emprise, 321 × 19,7 m), a vers la rive nord.
- Piles OSM (North/South Tower, hauteur 9) : a ∈ [−55,2 ; −33,8] et [27,1 ; 48,6], soit 60,9 m
  entre piles (publié : 61 m, 200 ft) ; tours a ∈ [−50 ; −39,5] et [32,8 ; 43,2], b ∈ [−10,5 ; 9,6].
- Tourelles d'angle (parties OSM 36-58 m, pyramidales), toit central jusqu'à 65 m (OSM et publié),
  pignons des parties OSM 934056832-835.
- Passerelles hautes (parties OSM 40-45 m, b ∈ [4,7 ; 9,3] et [−9,8 ; −5,8]) : 42 à 46 m (publié :
  42 m au-dessus des hautes eaux), poutres à treillis.
- Travées suspendues de 82,3 m (publié) jusqu'aux tours de rive (OSM a ∈ [130,2 ; 139,3], hauteur 22,
  symétrique au sud) ; chaînes paraboliques du haut des tours (44 m) au sommet des tours de rive
  (22 m), point bas à 14 m, suspentes tous les 5,5 m.
- Couleurs : pierre (granit de Cornouailles et pierre de Portland), acier bleu et blanc (1977).
"""
import json, math, sys
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sclib import Script, arc_brise
from local import vers_local

D = __import__('os').environ.get('WORK', 'work') + '/tbr/'
L0, B0 = json.load(open(D + 'info.json'))['ancre']
osm = {e['id']: e for e in json.load(open(D + 'autour.json'))['elements']}
def poly(i):
    e = osm[i]; x, y = vers_local(np.array([g['lon'] for g in e['geometry']]), np.array([g['lat'] for g in e['geometry']]), L0, B0)
    pts = [(float(a), float(b)) for a, b in zip(x[:-1], y[:-1])]
    return [p for k, p in enumerate(pts) if math.hypot(p[0] - pts[k - 1][0], p[1] - pts[k - 1][1]) > 0.02]

s = Script(22.65)
EA, EB = s.ea, s.eb
P, T = "Pierre", "Toits"
def orig(a, b, z=0.0):
    x, y = s.xy(a, b); return (x, y, z)

# piles dans la Tamise (emprises OSM), sous l'eau jusqu'à −4 m
s.prisme("Pile sud", P, [poly(367652791)], -4.0, 9.0, monde=True)
s.prisme("Pile nord", P, [poly(367652787)], -4.0, 9.0, monde=True)

TOURS = [(-50.0, -39.5, "sud"), (32.8, 43.2, "nord")]
B0T, B1T = -10.5, 9.6
for a0, a1, n in TOURS:
    ac = (a0 + a1) / 2
    s.rect(f"Tour {n}", P, a0, a1, B0T, B1T, 8.8, 47.0)
    s.rect(f"Corniche {n}", P, a0 - 0.3, a1 + 0.3, B0T - 0.3, B1T + 0.3, 46.4, 47.4)
    # tourelles d'angle octogonales et leurs flèches
    for aa in (a0 + 0.2, a1 - 0.2):
        for bb in (B0T + 0.3, B1T - 0.3):
            s.poly_reg(f"Tourelle {n} {aa:.1f} {bb:.1f}", P, aa, bb, 1.6, 8, 8.8, 50.5, rot=math.pi / 8)
            s.poly_reg(f"Flèche {n} {aa:.1f} {bb:.1f}", T, aa, bb, 1.75, 8, 50.3, 58.5, rot=math.pi / 8,
                       taper=-math.degrees(math.atan(1.55 / 8.2)))
    # toit central en croupe jusqu'à 63,5 m, puis épi jusqu'à 65 m
    s.rect(f"Toit {n}", T, ac - 3.45, ac + 3.45, B0T + 0.4, B1T - 0.4, 47.2, 63.5, taper=-math.degrees(math.atan(3.3 / 16.3)))
    s.poly_reg(f"Épi {n}", T, ac, (B0T + B1T) / 2, 0.6, 8, 63.0, 65.0, taper=-math.degrees(math.atan(0.5 / 2.0)))
    # pignon en long (partie OSM 934056834) et pignons en travers (934056832/835)
    bc = (B0T + B1T) / 2
    s.vertical(f"Pignon long {n}", T, orig(ac, bc), EB, [[(-3.0, 47.0), (3.0, 47.0), (3.0, 50.5), (0.0, 57.0), (-3.0, 50.5)]], 9.8)
    s.vertical(f"Pignon travers {n}", T, orig(ac, bc), EA, [[(-2.05, 46.8), (2.05, 46.8), (2.05, 49.0), (0.0, 54.0), (-2.05, 49.0)]], 0.1)
    s.L[-1]["params"]["distance"] = 20400
    # fenêtres en lancette, en creux de 0,6 m : 3 par registre sur les faces de la chaussée (20 m),
    # 2 sur les faces du fleuve (10,5 m)
    def lancettes(centres, tiers):
        out = []
        for z0, z1 in tiers:
            for c in centres:
                out.append([(x + c, z) for x, z in arc_brise(1.6, z0, z1 - 1.4, z1, n=5)])
        return out
    for af in (a0, a1):
        s.vertical(f"Fenêtres {n} {af:.1f}", P, orig(af, 0), EB, lancettes([bc - 6.0, bc, bc + 6.0], [(25.0, 31.0), (34.0, 41.0)]), 1.2, operation="cut")
    for bf in (B0T, B1T):
        s.vertical(f"Fenêtres {n} {bf:.1f}", P, orig(0, bf), EA, lancettes([ac - 2.6, ac + 2.6], [(14.0, 20.0), (25.0, 31.0), (34.0, 41.0)]), 1.2, operation="cut")
    # passage de la chaussée : arc brisé à travers la tour
    s.vertical(f"Portail {n}", P, orig(ac, bc), EB, [arc_brise(12.4, 8.6, 17.0, 22.5)], 12.0, operation="cut")

# tablier : chaussée continue entre les tours de rive, 8,6 à 9,6 m
s.rect("Chaussée", "Tablier", -137.4, 130.6, -9.2, 9.2, 8.6, 9.6)
# volées basculantes : poutres de rive en ventre de poisson, plus hautes contre les piles
for bb in (-9.0, 9.0):
    prof = [(-33.8, 9.9), (27.1, 9.9), (27.1, 5.6)]
    for k in range(1, 12):
        u = k / 12; a = 27.1 - u * 60.9
        prof.append((a, 8.4 - 2.8 * (1 - (2 * u - 1) ** 2) ** 0 * abs(2 * u - 1) ** 1.6))
    prof.append((-33.8, 5.6))
    s.vertical(f"Volée {bb:+.0f}", "Tablier", orig(0, bb), EA, [prof], 0.7)

# passerelles hautes à treillis
PAS = [(4.7, 9.3, "Passerelle est"), (-9.8, -5.8, "Passerelle ouest")]
for b0, b1, nom in PAS:
    s.rect(nom, nom, -39.5, 32.8, b0, b1, 42.0, 46.0)
tri = []
a, p = -38.9, 3.5
while a + p < 32.3:
    tri.append([(a + 0.35, 42.55), (a + p - 0.35, 42.55), (a + p / 2, 45.0)])
    tri.append([(a + p / 2 + 0.35, 45.45), (a + p * 1.5 - 0.35, 45.45), (a + p, 43.0)] if a + p * 1.5 < 32.3 else None)
    a += p
tri = [t for t in tri if t]
for b0, b1, nom in PAS:
    s.vertical(f"Treillis {nom}", nom, orig(0, (b0 + b1) / 2), EA, tri, 6.0, operation="cut")
    s.rect(f"Plancher {nom}", nom, -39.5, 32.8, b0 + 0.3, b1 - 0.3, 42.0, 42.5)

# tours de rive (nord d'après OSM 367654296, sud par symétrie autour du milieu des tours, a = −3,4)
for a0, a1, n in ((130.2, 139.3, "nord"), (-146.6, -137.5, "sud")):
    ac = (a0 + a1) / 2
    s.rect(f"Tour de rive {n}", P, a0, a1, -11.2, 11.8, -3.0, 20.5)
    s.rect(f"Créneaux {n}", P, a0 - 0.3, a1 + 0.3, -11.5, 12.1, 20.3, 22.0)
    for aa in (a0 + 0.4, a1 - 0.4):
        for bb in (-10.8, 11.4):
            s.poly_reg(f"Tourelle de rive {n} {aa:.1f} {bb:.1f}", P, aa, bb, 1.2, 8, -3.0, 23.5, rot=math.pi / 8)
            s.poly_reg(f"Flèche de rive {n} {aa:.1f} {bb:.1f}", T, aa, bb, 1.3, 8, 23.3, 27.5, rot=math.pi / 8,
                       taper=-math.degrees(math.atan(1.15 / 4.2)))
    s.vertical(f"Portail de rive {n}", P, orig(ac, 0.3), EB, [arc_brise(12.4, 8.6, 15.0, 19.0)], 11.0, operation="cut")
    # culée et rampe vers la rive
    sg = 1 if a0 > 0 else -1
    ae = 160.0 if sg > 0 else -160.6
    s.rect(f"Culée {n}", P, min(a1 if sg > 0 else a0, ae), max(a1 if sg > 0 else a0, ae), -9.5, 9.5, -3.0, 8.6)
    s.rect(f"Chaussée de rive {n}", "Tablier", min(a1 if sg > 0 else a0, ae) - 0.2, max(a1 if sg > 0 else a0, ae) + 0.2, -9.2, 9.2, 8.6, 9.6)

# chaînes des travées suspendues : du haut de la tour (44 m) au sommet de la tour de rive (22 m)
CHB = [7.0, -7.8]
for (t_face, r_face, n) in ((-50.0, -137.5, "sud"), (43.2, 130.2, "nord")):
    L = abs(r_face - t_face); uv = 0.659 * L; k = 30.0 / uv ** 2
    zc = lambda u: 14.0 + k * (u - uv) ** 2
    sg = 1 if r_face > t_face else -1
    for bb in CHB:
        nom = f"Chaîne {n} {'est' if bb > 0 else 'ouest'}"
        N = 24
        haut = [(t_face + sg * L * i / N, zc(L * i / N) + 1.2) for i in range(N + 1)]
        bas = [(t_face + sg * L * i / N, zc(L * i / N) - 1.2) for i in range(N, -1, -1)]
        # dans la tour et la tour de rive, de 1,5 m, pour que la chaîne les touche
        haut = [(t_face - sg * 1.5, haut[0][1])] + haut + [(r_face + sg * 1.5, haut[-1][1])]
        bas = [(r_face + sg * 1.5, bas[0][1])] + bas + [(t_face - sg * 1.5, bas[-1][1])]
        s.vertical(nom, nom, orig(0, bb), EA, [haut + bas], 0.8)
        u = 5.5
        while u < L - 3.0:
            zb = zc(u) - 1.2
            if zb > 10.4:
                a = t_face + sg * u
                s.vertical(f"Suspente {n} {bb:+.1f} {u:.1f}", nom, orig(0, bb), EA, [[(a - 0.18, 9.5), (a + 0.18, 9.5), (a + 0.18, zb + 0.3), (a - 0.18, zb + 0.3)]], 0.35)
            u += 5.5

s.couleur([P], "#cdc4b1", "Granit et pierre de Portland", rugo=0.9)
s.couleur([T], "#4f5a66", "Ardoise", rugo=0.7)
s.couleur(["Passerelle est", "Passerelle ouest"] + [f"Chaîne {n} {c}" for n in ("sud", "nord") for c in ("est", "ouest")], "#5b91c4", "Acier peint en bleu", metal=0.3, rugo=0.5)
s.couleur(["Tablier"], "#e8ecef", "Acier peint en blanc", metal=0.3, rugo=0.5)
print(s.ecrire(sys.argv[1]), "commandes", file=sys.stderr)
