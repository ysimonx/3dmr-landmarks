"""Lot SolidCraft générique depuis <préfixe>-toits.json (pans_auto.py) : chaque zone
extrudée depuis Z0 jusqu'à son plan, un seul corps, dessus colorés, puis tourné et posé
dans le repère du kit (prep_toit.py).

    python gen_modele.py <préfixe> <dossier MCP> <Z0> <corps> <couleur murs> <couleur toits>

Écrit <préfixe>-modele.json, <préfixe>-couleurs.json et <préfixe>-calage.json, et
le volume attendu (grille de 0,1 m)."""
import json, sys
import numpy as np
import shapely
from shapely.geometry import Polygon

S = __import__('os').environ.get('WORK', 'work')
PRE, T, Z0, CORPS, MURS, TOITS = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
rep = json.load(open(f"{S}/{PRE}-repere.json")); ANGLE, (CX, CY) = rep["angle"], rep["centre"]
d = json.load(open(f"{S}/{PRE}-toits.json"))

def mm(x): return round(x * 1000)
def anneau(pts):
    out = []
    for x, y in (pts[:-1] if pts[0] == pts[-1] else pts):
        q = [mm(x), mm(y)]
        if not out or q != out[-1]:
            out.append(q)
    while len(out) > 1 and out[-1] == out[0]:
        out.pop()
    return out

GROUPE = int(__import__("os").environ.get("GROUPE", 20))   # zones par corps : des unions sur de petits corps (1 : aucune union, quand le noyau les refuse)
LOT = int(__import__("os").environ.get("LOT", GROUPE))     # zones par fichier de lot
lots, cmds = [], [{"command": "new_design", "params": {}}]
couleurs, pieces, corps_de = [], [], []
for k, z in enumerate(d["zones"]):
    g = k // GROUPE; corps = f"{CORPS} {g + 1}"
    if k and k % LOT == 0:
        lots.append(cmds); cmds = []
    polys = [Polygon(p, t).buffer(0) for p, t in zip(z["polygones"], z["trous"])]
    polys = [q for p in polys for q in getattr(p, "geoms", [p]) if q.area >= 1.0]
    if not polys:
        continue
    a, b, c = z["plan"]; nom = f"Pan {k + 1}"
    cmds.append({"command": "sketch.create", "params": {"plane": "XY", "offset": mm(Z0), "name": f"Profil {nom}"}})
    for p in polys:
        for r in [p.exterior, *p.interiors]:
            pts = anneau(list(r.coords))
            if len(pts) >= 3:
                cmds.append({"command": "sketch.line", "params": {"points": pts, "closed": True}})
    cmds.append({"command": "sketch.finish", "params": {}})
    op = {"operation": "new", "body_name": corps} if k % GROUPE == 0 else {"operation": "join", "targets": [corps]}
    if abs(a) < 1e-9 and abs(b) < 1e-9:
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "distance": mm(c - Z0), "name": nom, **op}})
    else:
        q = polys[0].representative_point(); zf = lambda x, y: a * x + b * y + c
        cmds.append({"command": "construct.plane.three_points", "params": {
            "a": {"point": [mm(q.x), mm(q.y), mm(zf(q.x, q.y))]}, "b": {"point": [mm(q.x + 10), mm(q.y), mm(zf(q.x + 10, q.y))]},
            "c": {"point": [mm(q.x), mm(q.y + 10), mm(zf(q.x, q.y + 10))]}, "name": f"Plan {nom}"}})
        cmds.append({"command": "solid.extrude", "params": {"sketch": f"Profil {nom}", "to": {"plane": f"Plan {nom}"}, "name": nom, **op}})
    for p in polys:
        r = p.representative_point(); couleurs.append(([mm(r.x), mm(r.y), mm(a * r.x + b * r.y + c)], corps))
        pieces.append((p, (a, b, c), g))
lots.append(cmds)
tous = sorted({c for _, c in couleurs}, key=lambda c: int(c.rsplit(" ", 1)[1]))
lots[-1].append({"command": "appearance.assign", "params": {"bodies": tous, "color": MURS, "name": "Murs", "pbr": {"metallic": 0, "roughness": 0.85, "dielectric_ior": 1.5}}})
for g, l in enumerate(lots):
    json.dump({"commands": l}, open(f"{T}/{PRE}-modele-{g + 1}.json", "w"))
json.dump({"commands": [{"command": "appearance.assign", "params": {"faces": [p], "body": cp, "color": TOITS, "name": "Toits",
                                                                     "pbr": {"metallic": 0.15, "roughness": 0.55, "dielectric_ior": 1.5}}} for p, cp in couleurs]},
          open(f"{T}/{PRE}-couleurs.json", "w"))
json.dump({"commands": [{"command": "solid.move", "params": {"bodies": tous, "axis": [0, 0, 1], "angle": f"{-ANGLE} deg", "origin": [0, 0, 0],
                                                              "translate": [mm(CX), mm(CY), 0], "name": "Orientation et calage LiDAR"}}]},
          open(f"{T}/{PRE}-calage.json", "w"))
# Volume attendu : max des plans sur l'union, grille de 0,1 m
vols = []
for G in sorted({gg for _, _, gg in pieces}):
  pg = [(p, pl) for p, pl, gg in pieces if gg == G]
  if not pg:
      vols.append(0.0); continue
  x0, y0, x1, y1 = shapely.union_all([p for p, _ in pg]).bounds
  xs = np.arange(x0, x1, 0.1) + 0.05; ys = np.arange(y0, y1, 0.1) + 0.05
  v = 0.0
  for j in range(0, ys.size, 400):
      X, Y = np.meshgrid(xs, ys[j:j + 400]); Zm = np.full(X.shape, -np.inf)
      for p, (a, b, c) in pg:
          bx = p.bounds
          sel = (X >= bx[0]) & (X <= bx[2]) & (Y >= bx[1]) & (Y <= bx[3])
          if not sel.any():
              continue
          m = np.zeros(X.shape, bool); m[sel] = shapely.contains_xy(p, X[sel], Y[sel])
          Zm[m] = np.maximum(Zm[m], a * X[m] + b * Y[m] + c)
      ok = np.isfinite(Zm); v += float(np.sum(Zm[ok] - Z0) * 0.01)

  vols.append(v)
print(f"{len(lots)} lots, {len(couleurs)} dessus ; volumes attendus par corps :", [round(x) for x in vols], "total", round(sum(vols)))
json.dump({"volumes": vols}, open(f"{S}/{PRE}-volume.json", "w"))
