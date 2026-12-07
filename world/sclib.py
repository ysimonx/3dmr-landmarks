"""Petits générateurs de commandes SolidCraft (scripts pour `solidcraft-cli run`), repère du kit en mètres."""
import json, math

def mm(v): return round(float(v) * 1000)

class Script:
    def __init__(self, cap_deg=0.0, centre=(0.0, 0.0)):
        """Repère local (a, b) : a vers le cap `cap_deg` (degrés depuis le nord, sens horaire), b à 90° à droite."""
        self.L, self.n, self.vus = [], 0, set()
        t = math.radians(cap_deg); self.ea = (math.sin(t), math.cos(t)); self.eb = (math.cos(t), -math.sin(t))
        self.c = centre
    def xy(self, a, b):
        return (self.c[0] + a * self.ea[0] + b * self.eb[0], self.c[1] + a * self.ea[1] + b * self.eb[1])
    def op(self, corps, operation=None):
        if operation: return {"operation": operation, "targets": [corps]}
        if corps in self.vus: return {"operation": "join", "targets": [corps]}
        self.vus.add(corps); return {"operation": "new", "body_name": corps}
    def esq(self, plan, boucles):
        self.n += 1; nom = f"E{self.n}"
        self.L.append({"command": "sketch.create", "params": {"plane": plan, "name": nom}})
        for b in boucles:
            self.L.append({"command": "sketch.line", "params": {"points": [[mm(p), mm(q)] for p, q in b], "closed": True}})
        self.L.append({"command": "sketch.finish", "params": {}})
        return nom
    def prisme(self, nom, corps, boucles_ab, z0, z1, taper=None, operation=None, monde=False):
        """Boucles en (a, b) (ou en (x, y) si monde), extrudées de z0 à z1 ; taper en degrés (négatif : se resserre)."""
        bl = boucles_ab if monde else [[self.xy(a, b) for a, b in bo] for bo in boucles_ab]
        e = self.esq("XY", bl)
        p = {"sketch": e, "distance": mm(z1 - z0), "start_offset": mm(z0), "name": nom, **self.op(corps, operation)}
        if taper: p["taper"] = taper
        self.L.append({"command": "solid.extrude", "params": p})
    def rect(self, nom, corps, a0, a1, b0, b1, z0, z1, **kw):
        self.prisme(nom, corps, [[(a0, b0), (a1, b0), (a1, b1), (a0, b1)]], z0, z1, **kw)
    def poly_reg(self, nom, corps, ac, bc, r, n, z0, z1, rot=0.0, **kw):
        pts = [(ac + r * math.cos(rot + 2 * math.pi * i / n), bc + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]
        self.prisme(nom, corps, [pts], z0, z1, **kw)
    def vertical(self, nom, corps, origine_xyz, x_dir, boucles, epaisseur, operation=None, symetrique=True):
        """Esquisse dans le plan vertical passant par origine, axe x_dir (horizontal), y = haut ; extrudée en travers."""
        e = self.esq({"origin": [mm(v) for v in origine_xyz], "x_dir": [float(x_dir[0]), float(x_dir[1]), 0.0], "y_dir": [0.0, 0.0, 1.0]}, boucles)
        p = {"sketch": e, "distance": mm(epaisseur), "name": nom, **self.op(corps, operation)}
        if symetrique: p["direction"] = "symmetric"
        self.L.append({"command": "solid.extrude", "params": p})
    def couleur(self, corps, couleur, nom, metal=0.0, rugo=0.8):
        self.L.append({"command": "appearance.assign", "params": {"bodies": corps, "color": couleur, "name": nom,
                                                                  "pbr": {"metallic": metal, "roughness": rugo, "dielectric_ior": 1.5}}})
    def ecrire(self, chemin):
        json.dump({"commands": self.L}, open(chemin, "w"))
        return len(self.L)

def revolution(s, nom, corps, xc, yc, profil_rz, operation=None):
    """Profil (r, z) d'un solide de révolution autour de la verticale passant par (xc, yc), en mètres."""
    e = s.esq({"origin": [mm(xc), mm(yc), 0], "x_dir": [1.0, 0.0, 0.0], "y_dir": [0.0, 0.0, 1.0]}, [profil_rz])
    s.L.append({"command": "solid.revolve", "params": {"sketch": e, "axis": {"origin": [mm(xc), mm(yc), 0], "dir": [0, 0, 1]},
                                                       "angle": "360 deg", "name": nom, **s.op(corps, operation)}})

def arc_brise(w, z0, zs, zt, n=8):
    """Arc brisé (ouverture d'iwan) : largeur w, du bas z0, naissance zs, sommet zt ; coordonnées (x, z)."""
    pts = [(-w / 2, z0), (w / 2, z0), (w / 2, zs)]
    for i in range(1, n):
        u = 1 - i / n; pts.append((w / 2 * u, zs + (zt - zs) * (1 - u) ** 0.6))
    pts.append((0.0, zt))
    for i in range(n - 1, 0, -1):
        u = 1 - i / n; pts.append((-w / 2 * u, zs + (zt - zs) * (1 - u) ** 0.6))
    pts.append((-w / 2, zs))
    return pts
