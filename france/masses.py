"""Génère un lot SolidCraft de masses extrudées (polygones shapely en mètres, repère du kit)
et calcule leur volume d'union par tranches. Usage : importé par un script de monument."""
import json
import shapely
from shapely.geometry import Polygon, MultiPolygon


def polygones(g):
    if g.is_empty:
        return []
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 0.5]


def volume(masses):
    """masses : [(géométrie, z0, z1)] ; volume de l'union, par tranches."""
    zs = sorted({z for _, a, b in masses for z in (a, b)})
    v = 0.0
    for a, b in zip(zs, zs[1:]):
        actives = [g for g, z0, z1 in masses if z0 <= a and z1 >= b]
        if actives:
            v += shapely.union_all(actives).area * (b - a)
    return v


def lot(masses, corps, premier=True, nom="Masse"):
    """Commandes : un croquis par polygone (anneaux extérieur et intérieurs), extrudé."""
    cmds = []
    k = 0
    for g, z0, z1 in masses:
        for p in polygones(g):
            k += 1
            n = f"{nom} {k}"
            cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": round(z0 * 1000), "name": f"Profil {n}"}})
            for anneau in [p.exterior, *p.interiors]:
                pts = []
                for x, y in list(anneau.coords)[:-1]:
                    q = [round(x * 1000), round(y * 1000)]
                    if not pts or q != pts[-1]:
                        pts.append(q)
                while len(pts) > 1 and pts[-1] == pts[0]:
                    pts.pop()
                cmds.append({"command": "sketch.line", "params": {"points": pts, "closed": True}})
            cmds.append({"command": "sketch.finish", "params": {}})
            params = {"distance": round((z1 - z0) * 1000), "name": n}
            if premier:
                params.update(operation="new", body_name=corps)
                premier = False
            else:
                params.update(operation="join", targets=[corps])
            cmds.append({"command": "solid.extrude", "params": params})
    return cmds
