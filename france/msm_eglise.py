"""Église abbatiale du Mont-Saint-Michel, dans son repère (u le long de l'axe, vers l'est-nord-est à
19,8° de l'est, mesuré sur les parties OSM ; v vers le nord ; origine au centre de la croisée,
(7,0 ; −2,8) m du kit, relevé sur le MNS). Cotes : MNS photogrammétrique IGN redressé dans l'axe
(façade ouest à u = −29,5, faîtages nef 23 m, transept 19,5 m, chœur 32,5 m, tour 38-40 m, chapelles
jusqu'à u = 34,5), plan de Corroyer (1877) pour les largeurs, et la hauteur publiée : 78,50 m du dallage
(78,60 m NGF) à la pointe de l'épée de saint Michel. Hauteurs h au-dessus du dallage ; z = 0,35 + h
dans le repère du kit (sol de l'ancre 78,25 m). Écrit msm-eglise.json."""
import json, math, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, Point

S = __import__('os').environ.get('WORK', 'work')
T = sys.argv[1]
O = (7.0, -2.8); TH = 19.8
ZF = 0.35
# Pied : le plus bas du RGE ALTI sous l'église, moins 1 m (les cryptes descendent jusqu'au rocher)
ex = json.load(open(f"{S}/msm-eglise-exclusion.json"))
emprise = shapely.union_all([Polygon(p) for p in ex["polygones"]] + [Point(*d[:2]).buffer(d[2]) for d in ex["disques"]])
loc = json.load(open(f"{S}/msm-local.json")); SOL = np.load(f"{S}/msm-sol.npy"); D, P = loc["du"], loc["pas"]
us_ = -D + P / 2 + P * np.arange(SOL.shape[1]); vs_ = D - P / 2 - P * np.arange(SOL.shape[0]); U_, V_ = np.meshgrid(us_, vs_)
ZB = float(SOL[shapely.contains_xy(emprise, U_, V_)].min()) - 1.0
print("pied de l'église", round(ZB, 2), "m (", round(ZB + 78.25, 1), "NGF )")
def z(h): return ZF + h
def mm(x): return round(x * 1000)
cmds = [{"command": "timeline.roll_to_end", "params": {}}] if False else []
vus = set()
def op(c):
    if c in vus: return {"operation": "join", "targets": [c]}
    vus.add(c); return {"operation": "new", "body_name": c}
def plan_u(a): return {"origin": [mm(a), 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}      # (v, z), normale +u
def plan_v(b): return {"origin": [0, mm(b), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}      # (u, z), normale −v
def esquisse(nom, plan, pts, offset=None):
    p = {"plane": plan, "name": f"Profil {nom}"}
    if offset is not None: p["offset"] = mm(offset)
    cmds.extend([{"command": "sketch.create", "params": p},
                 {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in pts], "closed": True}},
                 {"command": "sketch.finish", "params": {}}])
def extr(nom, dist, corps, **kw):
    cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(dist), "name": nom, **kw, **op(corps)}})
def prisme(nom, pts, z0, z1, corps, **kw):
    esquisse(nom, "XY", pts, offset=z0); extr(nom, z1 - z0, corps, **kw)
def boite(nom, u0, u1, v0, v1, z0, z1, corps, **kw):
    prisme(nom, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z0, z1, corps, **kw)
def tour(nom, uc, prof, corps, angle=360, x_dir=(0, 1, 0)):
    """Révolution autour de l'axe vertical en (uc, 0). À 180°, partie de +v, SolidCraft tourne vers +u (l'est) :
    partie de −v (v1, publiée sous le n° 89), l'abside et les chapelles allaient à l'ouest, dans le chœur."""
    cmds.extend([{"command": "sketch.create", "params": {"plane": {"origin": [mm(uc), 0, 0], "x_dir": list(x_dir), "y_dir": [0, 0, 1]}, "name": f"Profil {nom}"}},
                 {"command": "sketch.line", "params": {"points": [[mm(a), mm(b)] for a, b in prof], "closed": True}},
                 {"command": "sketch.finish", "params": {}},
                 {"command": "solid.revolve", "params": {"sketch": f"Profil {nom}", "axis": {"origin": [mm(uc), 0, 0], "dir": [0, 0, 1]}, "angle": f"{angle} deg", "name": nom, **op(corps)}}])

MURS, TOITS, FLECHE, OR = "Eglise", "Toits eglise", "Fleche", "Saint Michel"
# Nef (vaisseau central 12 m, bas-côtés de 5,5 m) : façade ouest à u = −29,5
U0, U1 = -29.5, -5.5
boite("Nef", U0, U1, -6, 6, ZB, z(17.5), MURS)
boite("Bas-côté nord", U0, U1, 6, 11.5, ZB, z(10), MURS)
boite("Bas-côté sud", U0, U1, -11.5, -6, ZB, z(10), MURS)
esquisse("Toit de la nef", plan_u(U0 - 0.3), [(-6.4, z(17.2)), (6.4, z(17.2)), (0, z(23))]); extr("Toit de la nef", U1 - U0 + 0.3, TOITS)
esquisse("Toit bas-côté nord", plan_u(U0 - 0.3), [(5.9, z(9.7)), (11.9, z(9.7)), (11.9, z(10.1)), (5.9, z(13.6))]); extr("Toit bas-côté nord", U1 - U0 + 0.3, TOITS)
esquisse("Toit bas-côté sud", plan_u(U0 - 0.3), [(-11.9, z(9.7)), (-5.9, z(9.7)), (-5.9, z(13.6)), (-11.9, z(10.1))]); extr("Toit bas-côté sud", U1 - U0 + 0.3, TOITS)
# Transept : bras de 12 m, de v = −21 à v = +20
T0, T1 = -5.5, 6.5
boite("Transept", T0, T1, -21, 20, ZB, z(14), MURS)
esquisse("Toit du transept", plan_v(20.3), [(T0 - 0.4, z(13.7)), (T1 + 0.4, z(13.7)), (0.5, z(19.5))]); extr("Toit du transept", 41.6, TOITS)
# Chœur gothique (1450-1521) : vaisseau de 13 m, travées droites jusqu'à u = 19,5, abside de 7 m de rayon
C1, RA = 19.5, 7.0
boite("Chœur", T1, C1, -6.5, 6.5, ZB, z(25), MURS)
tour("Abside", C1, [(0, ZB), (RA, ZB), (RA, z(25)), (0, z(25))], MURS, angle=180)
esquisse("Toit du chœur", plan_u(T1), [(-6.9, z(24.7)), (6.9, z(24.7)), (0, z(32.5))]); extr("Toit du chœur", C1 - T1, TOITS)
tour("Toit de l'abside", C1, [(0, z(24.7)), (RA + 0.4, z(24.7)), (0, z(32.5))], TOITS, angle=180)
# Déambulatoire et chapelles rayonnantes : jusqu'à 14,5 m de l'axe, 15 m autour de l'abside
RD = 15.0
boite("Déambulatoire nord", T1, C1, 6.5, 14.5, ZB, z(16), MURS)
boite("Déambulatoire sud", T1, C1, -14.5, -6.5, ZB, z(16), MURS)
tour("Chapelles rayonnantes", C1, [(RA - 0.2, ZB), (RD, ZB), (RD, z(16)), (RA - 0.2, z(16))], MURS, angle=180)
esquisse("Toit déambulatoire nord", plan_u(T1), [(6.4, z(15.7)), (14.8, z(15.7)), (14.8, z(16.1)), (6.4, z(21))]); extr("Toit déambulatoire nord", C1 - T1, TOITS)
esquisse("Toit déambulatoire sud", plan_u(T1), [(-14.8, z(15.7)), (-6.4, z(15.7)), (-6.4, z(21)), (-14.8, z(16.1))]); extr("Toit déambulatoire sud", C1 - T1, TOITS)
tour("Toit des chapelles", C1, [(RA - 0.2, z(15.7)), (RD + 0.3, z(15.7)), (RD + 0.3, z(16.1)), (RA - 0.2, z(21))], TOITS, angle=180)
# Culées et arcs-boutants : trois travées de chaque côté, cinq autour de l'abside
def culee(nom, cu, cv, du_, dv_):
    """Culée de 1,2 × 2 m orientée selon (du_, dv_) (vers l'extérieur), pinacle effilé au-dessus."""
    nx, ny = -dv_, du_
    pts = [(cu + a * du_ + b * nx, cv + a * dv_ + b * ny) for a, b in ((-1, -0.6), (1, -0.6), (1, 0.6), (-1, 0.6))]
    prisme(nom, pts, ZB, z(26), MURS)
    prisme(f"Pinacle {nom}", pts, z(26), z(31.5), MURS, taper="-5 deg")
def arc(nom, cu, cv, du_, dv_, r0, r1):
    """Arc-boutant : dalle inclinée dans le plan vertical radial, de la culée (r1) au chœur (r0)."""
    n = (dv_, -du_)
    o = (cu - 0.4 * n[0], cv - 0.4 * n[1])
    plan = {"origin": [mm(o[0]), mm(o[1]), 0], "x_dir": [du_, dv_, 0], "y_dir": [0, 0, 1]}
    esquisse(nom, plan, [(r0, z(23.6)), (r1, z(21.4)), (r1, z(22.8)), (r0, z(25.0))]); extr(nom, 0.8, MURS)
for k, uu in enumerate((9.6, 13.0, 16.4), 1):
    for sgn, cote in ((1, "nord"), (-1, "sud")):
        # culée de 14,6 à 16,6 m de l'axe, engagée de 0,1 m dans le mur du déambulatoire (14,5)
        culee(f"Culée {cote} {k}", uu, sgn * 15.6, 0, sgn)
        arc(f"Arc-boutant {cote} {k}", uu, 0, 0, sgn, 6.0, 15.2)
for k, phi in enumerate((-72, -36, 0, 36, 72), 1):
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    # engagées dans les chapelles (15 m) et l'abside (7 m) : un contact par une ligne laisserait des corps à part
    culee(f"Culée de l'abside {k}", C1 + 15.8 * c, 15.8 * s, c, s)
    arc(f"Arc-boutant de l'abside {k}", C1, 0, c, s, RA - 0.5, 15.3)
# Tour de la croisée (11 m) jusqu'à 40 m, balustrade, quatre pinacles d'angle
TU = 0.5
boite("Tour", TU - 5.5, TU + 5.5, -5.5, 5.5, ZB, z(40), MURS)
for k, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)), 1):
    cu, cv = TU + a * 4.9, b * 4.9
    boite(f"Pinacle de la tour {k}", cu - 0.6, cu + 0.6, cv - 0.6, cv + 0.6, z(40), z(47), MURS, taper="-4 deg")
# Flèche néogothique (Petitgrand, 1897) : octogone de 4 m de rayon, étage du beffroi jusqu'à 52 m, aiguille jusqu'à 73,5 m
def octo(r): return [(TU + r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
ap = lambda r: r * math.cos(math.radians(22.5))
prisme("Beffroi", octo(4.0), z(40), z(52), FLECHE, taper=f"-{math.degrees(math.atan((ap(4.0) - ap(3.0)) / 12)):.3f} deg")
prisme("Aiguille", octo(3.0), z(52), z(73.5), FLECHE, taper=f"-{math.degrees(math.atan((ap(3.0) - ap(0.25)) / 21.5)):.3f} deg")
# Clochetons au milieu des côtés de la tour, entre les pinacles d'angle (posés sur la plate-forme)
for k, (a, b) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1)), 1):
    cu, cv = TU + a * 4.9, b * 4.9
    boite(f"Clocheton {k}", cu - 0.4, cu + 0.4, cv - 0.4, cv + 0.4, z(40), z(46), MURS, taper="-3 deg")
# Saint Michel terrassant le dragon (Frémiet, 1897), doré : 73,5 → 78,5 m (pointe de l'épée)
tour("Saint Michel", TU, [(0, z(73.4)), (0.4, z(73.4)), (0.5, z(74.4)), (0.55, z(75.5)), (0.4, z(76.5)), (0.22, z(77.1)), (0.07, z(78.5)), (0, z(78.5))], OR)
corps = [MURS, TOITS, FLECHE, OR]
cmds.append({"command": "appearance.assign", "params": {"bodies": [MURS], "color": "#a8a194", "name": "Granit de Chausey", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
cmds.append({"command": "appearance.assign", "params": {"bodies": [TOITS], "color": "#4b525a", "name": "Ardoise", "pbr": {"metallic": 0.1, "roughness": 0.6, "dielectric_ior": 1.5}}})
cmds.append({"command": "appearance.assign", "params": {"bodies": [FLECHE], "color": "#555c63", "name": "Flèche", "pbr": {"metallic": 0.2, "roughness": 0.55, "dielectric_ior": 1.5}}})
cmds.append({"command": "appearance.assign", "params": {"bodies": [OR], "color": "#d4af37", "name": "Bronze doré", "pbr": {"metallic": 0.35, "roughness": 0.35, "dielectric_ior": 1.5}}})
cmds.append({"command": "solid.move", "params": {"bodies": corps, "axis": [0, 0, 1], "angle": f"{TH} deg", "origin": [0, 0, 0], "translate": [mm(O[0]), mm(O[1]), 0], "name": "Église dans le repère du kit"}})
json.dump({"commands": cmds}, open(f"{T}/msm-eglise.json", "w"))
print(len(cmds), "commandes")
