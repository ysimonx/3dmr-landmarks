"""Lecture et écriture minimales d'un .glb (glTF 2.0 binaire), sans dépendance."""
import json, struct
import numpy as np

COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def lire(chemin):
    data = open(chemin, "rb").read()
    magic, version, longueur = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "pas un glb"
    pos, gltf, binaire = 12, None, b""
    while pos < longueur:
        n, typ = struct.unpack_from("<II", data, pos)
        morceau = data[pos + 8:pos + 8 + n]
        if typ == 0x4E4F534A:
            gltf = json.loads(morceau)
        elif typ == 0x004E4942:
            binaire = morceau
        pos += 8 + n
    return gltf, binaire


def accesseur(gltf, binaire, i):
    a = gltf["accessors"][i]
    bv = gltf["bufferViews"][a["bufferView"]]
    dt = COMP[a["componentType"]]
    nc = NCOMP[a["type"]]
    debut = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    pas = bv.get("byteStride")
    taille = np.dtype(dt).itemsize * nc
    if pas and pas != taille:
        brut = np.frombuffer(binaire, np.uint8, a["count"] * pas, debut).reshape(-1, pas)[:, :taille]
        return np.ascontiguousarray(brut).view(dt).reshape(a["count"], nc)
    arr = np.frombuffer(binaire, dt, a["count"] * nc, debut)
    return arr.reshape(a["count"], nc) if nc > 1 else arr.copy()


def ecrire(chemin, gltf, binaire):
    js = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    binaire = binaire + b"\0" * ((4 - len(binaire) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(binaire)
    with open(chemin, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(binaire), 0x004E4942)); f.write(binaire)
