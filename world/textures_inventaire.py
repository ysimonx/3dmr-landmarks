"""Matières de tous les modèles publiés : nom, couleur, nombre de triangles."""
import sys, os, glob, collections
sys.path.insert(0, os.path.dirname(__file__))
from glb import lire, accesseur

racine = __import__('os').environ.get('MODELES', '.')
fichiers = sorted(glob.glob(f"{racine}/monde/*/*.glb"))
tous = collections.Counter()
for f in fichiers:
    g, b = lire(f)
    mats = g.get("materials", [])
    tri = collections.Counter()
    for m in g["meshes"]:
        for p in m["primitives"]:
            n = g["accessors"][p["indices"]]["count"] // 3 if "indices" in p else g["accessors"][p["attributes"]["POSITION"]]["count"] // 3
            tri[p.get("material", -1)] += n
    attrs = set(k for m in g["meshes"] for p in m["primitives"] for k in p["attributes"])
    print(f"{os.path.relpath(f, racine)} {os.path.getsize(f)//1024} Ko {sorted(attrs)} nœuds={len(g.get('nodes',[]))}")
    for i, m in enumerate(mats):
        pbr = m.get("pbrMetallicRoughness", {})
        c = [round(x, 2) for x in pbr.get("baseColorFactor", [1, 1, 1, 1])]
        print(f"   {m.get('name','?'):30s} {c} met={pbr.get('metallicFactor',1)} rug={pbr.get('roughnessFactor',1)} tri={tri[i]}")
        tous[m.get("name", "?")] += 1
print(len(fichiers), "fichiers")
print(tous.most_common())
