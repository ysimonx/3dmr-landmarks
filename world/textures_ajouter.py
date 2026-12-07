"""Ajoute des textures PBR (ambientCG, CC0) à un .glb exporté par SolidCraft.

    python textures_ajouter.py entree.glb sortie.glb [--taille 1024] [--famille "Nom de matière=famille" ...]
        [--texture "famille=asset,largeur,hauteur,contraste[,normale]" ...]

Les exports n'ont ni coordonnées de texture ni images, mais une matière nommée par
surface (« Travertin », « Plomb »…). Pour chaque matière :
- la famille est déduite du nom (règles plus bas, surchargeables) ;
- les UV sont projetées sur une boîte, à l'échelle réelle : chaque triangle prend
  l'axe dominant de sa normale, les sommets partagés par deux axes sont dédoublés ;
- la couleur de base est la texture ramenée à sa seule luminance, multipliée par la
  couleur d'origine de la matière : la teinte moyenne choisie au modelage ne change pas ;
- la normale (convention OpenGL, celle de glTF), la rugosité, et l'occlusion et la
  métallicité quand ambientCG les donne, sont celles de la famille, la rugosité recalée pour que sa moyenne reste celle de la matière.
Le verre et les petites matières sans famille restent tels quels.
"""
import argparse, io, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import lire, accesseur, ecrire

TEXTURES = __import__('os').environ.get('AMBIENTCG', 'textures/ambientcg')

# famille : (asset ambientCG, largeur et hauteur d'une répétition en mètres, contraste gardé
#            [, force de la normale, 1 par défaut])
# Les tailles suivent les dimensions publiées par ambientCG quand il y en a
# (Bricks085 240 × 120 cm, Bricks094 180 × 90, Concrete034 110 × 55, Tiles143 200 × 200),
# sinon l'échelle visible de l'aperçu.
FAMILLES = {
    # pierre lisse, sans joints : les dalles de Tiles143 faisaient « tapisserie », les
    # assises de Bricks066 « travail de maçon » (Yannick, 6 décembre) ; une patine seule
    "pierre":      ("Plaster001",      6.0, 6.0, 0.5, 0.4),
    "marbre":      ("Marble014",       2.5, 2.5, 0.6),
    "roche":       ("Rock058",         2.0, 2.0, 0.9),
    "brique_tuf":  ("Bricks094",       1.8, 0.9, 0.8),
    "brique":      ("Bricks085",       2.4, 1.2, 0.8),
    "beton":       ("Concrete034",     2.2, 1.1, 0.6),
    "enduit":      ("Plaster001",      2.0, 2.0, 0.6),
    "metal":       ("Metal032",        1.0, 1.0, 0.5),
    "metal_peint": ("Metal027",        1.0, 1.0, 0.5),
    "ardoise":     ("RoofingTiles003", 2.0, 2.0, 0.8),
    "tuiles":      ("RoofingTiles006", 3.2, 3.2, 0.8),
    "bois":        ("Planks037A",      2.0, 2.0, 0.8),
    "enrobe":      ("Asphalt031",      3.0, 3.0, 0.6),
    "ceramique":   ("Tiles107",        0.6, 0.6, 0.5),
}

# Règles dans l'ordre : la première qui trouve un de ses mots dans le nom l'emporte.
REGLES = [
    (None, ["verre", "verrière", "vitr", "fenêtre", "cadran", "piscine", "haubans", "flèche"]),
    ("marbre", ["marbre"]),
    ("roche", ["sarsen", "pierres bleues", "dolérite"]),
    ("brique_tuf", ["brique et tuf"]),
    ("brique", ["brique"]),
    ("ceramique", ["tuiles de", "tuiles (", "trencad", "céramique"]),
    ("ardoise", ["ardoise"]),
    ("pierre", ["calcaire", "grès", "granit", "travertin", "pierre", "murs", "dalles",
                 "souches", "tuffeau"]),
    ("beton", ["béton", "quartz", "nacelle", "noyau", "centre commercial", "skypark"]),
    ("enduit", ["enduit"]),
    ("bois", ["bois"]),
    ("enrobe", ["enrobé"]),
    ("metal_peint", ["peint", "toiture", "international orange", "skytree white", "antennes"]),
    ("metal", ["acier", "inox", "alu", "argent", "bronze", "dorure", "doré", "fonte",
               "métal", "nirosta", "ornements", "persiennes", "plomb", "feuille d'or"]),
]


def famille_de(materiau):
    nom = materiau.get("name", "").lower()
    if nom == "eau":   # le mot seul : « eau » est aussi dans « château »
        return None
    for fam, mots in REGLES:
        if any(m in nom for m in mots):
            return fam
    pbr = materiau.get("pbrMetallicRoughness", {})
    # « Toits » des premiers modèles français : la couleur dit la couverture
    # (tuiles rouges de Gordes, pierre claire du Sacré-Cœur, ardoise ailleurs)
    if nom == "toits":
        r, g, b = pbr.get("baseColorFactor", [1, 1, 1])[:3]
        return "tuiles" if r > 1.8 * g else "pierre" if (r + g + b) / 3 > 0.5 else "ardoise"
    # « Couleur #… » (Saint-Basile) : métal si la matière l'est, enduit sinon
    if nom.startswith("couleur"):
        return "metal" if pbr.get("metallicFactor", 1) >= 0.5 else "enduit"
    return None


def srgb_vers_lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_vers_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def jpeg(tableau, qualite=85):
    tampon = io.BytesIO()
    Image.fromarray(tableau).save(tampon, "JPEG", quality=qualite, optimize=True)
    return tampon.getvalue()


class Famille:
    def __init__(self, cle, taille):
        asset, self.lu, self.lv, self.contraste, *reste = FAMILLES[cle]
        self.echelle_normale = reste[0] if reste else 1.0
        base = f"{TEXTURES}/{asset}/{asset}_1K-JPG"
        couleur = Image.open(base + "_Color.jpg").convert("RGB")
        if taille != 1024:
            couleur = couleur.resize((couleur.width * taille // 1024, couleur.height * taille // 1024), Image.LANCZOS)
        lin = srgb_vers_lin(np.asarray(couleur) / 255.0)
        lum = 0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2]
        detail = lum / lum.mean()
        self.detail = 1 + self.contraste * (detail - 1)
        normale = Image.open(base + "_NormalGL.jpg").convert("RGB")
        rugosite = Image.open(base + "_Roughness.jpg").convert("L")
        if taille != 1024:
            normale = normale.resize(couleur.size, Image.LANCZOS)
            rugosite = rugosite.resize(couleur.size, Image.LANCZOS)
        self.normale = jpeg(np.asarray(normale), 90)
        r = np.asarray(rugosite) / 255.0
        # moyenne ramenée à 0,9 : roughnessFactor = cible / 0,9 reste dans [0, 1]
        r = np.clip(r * (0.9 / max(r.mean(), 1e-3)), 0, 1)
        # une seule image « ORM » (occlusion R, rugosité G, métallicité B), rangement de glTF ;
        # occlusion et métallicité seulement quand ambientCG les donne (Tordanik, forum, n° 8)
        mr = np.full(r.shape + (3,), 255, np.uint8)
        mr[..., 1] = np.round(r * 255).astype(np.uint8)
        self.occlusion = False
        for suffixe, canal in (("_AmbientOcclusion.jpg", 0), ("_Metalness.jpg", 2)):
            if os.path.exists(base + suffixe):
                carte = Image.open(base + suffixe).convert("L").resize((r.shape[1], r.shape[0]), Image.LANCZOS)
                mr[..., canal] = np.asarray(carte)
                self.occlusion |= canal == 0
        self.metal_rugosite = jpeg(mr, 90)

    def couleur(self, facteur):
        lin = np.asarray(facteur[:3], np.float64)[None, None, :] * self.detail[..., None]
        return jpeg(np.round(lin_vers_srgb(lin) * 255).astype(np.uint8))


def projeter(P, idx, lu, lv):
    """UV en boîte, en mètres (positions en mm, Z haut). Rend positions-sources, indices, uv."""
    tri = idx.reshape(-1, 3)
    a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    n = np.cross(b.astype(np.float64) - a, c.astype(np.float64) - a)
    axe = np.abs(n).argmax(1)
    cle = tri.astype(np.int64) * 3 + axe[:, None]
    uniques, inverse = np.unique(cle.ravel(), return_inverse=True)
    sommet = uniques // 3
    ax = uniques % 3
    p = P[sommet].astype(np.float64) / 1000.0
    u = np.where(ax == 0, p[:, 1], p[:, 0])
    v = np.where(ax == 2, p[:, 1], p[:, 2])
    uv = np.stack([u / lu, -v / lv], 1).astype(np.float32)
    return sommet, inverse.astype(np.uint32), uv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entree"); ap.add_argument("sortie")
    ap.add_argument("--taille", type=int, default=1024)
    ap.add_argument("--famille", action="append", default=[], help="« Nom de matière=famille » (famille vide : rien)")
    ap.add_argument("--texture", action="append", default=[], help="« famille=asset,largeur,hauteur,contraste » pour essayer une autre texture")
    args = ap.parse_args()
    forcees = dict(f.split("=", 1) for f in args.famille)
    for f in args.texture:
        cle, val = f.split("=", 1)
        asset, *nombres = val.split(",")
        FAMILLES[cle] = (asset, *map(float, nombres))

    g, binaire = lire(args.entree)
    familles, choix = {}, {}
    for i, m in enumerate(g.get("materials", [])):
        fam = forcees.get(m.get("name"), famille_de(m)) or None
        choix[i] = fam
        if fam and fam not in familles:
            familles[fam] = Famille(fam, args.taille)
        print(f"  {m.get('name')!r:42} → {fam or '(inchangée)'}")

    vues, accs, morceaux = [], [], []
    taille = [0]

    def ajouter(octets, cible=None):
        pad = (-taille[0]) % 4
        if pad:
            morceaux.append(b"\0" * pad); taille[0] += pad
        vue = {"buffer": 0, "byteOffset": taille[0], "byteLength": len(octets)}
        if cible:
            vue["target"] = cible
        vues.append(vue); morceaux.append(octets); taille[0] += len(octets)
        return len(vues) - 1

    def accesseur_neuf(arr, type_, comp, cible, minmax=False):
        a = {"bufferView": ajouter(np.ascontiguousarray(arr).tobytes(), cible),
             "componentType": comp, "count": int(arr.shape[0]), "type": type_}
        if minmax:
            a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
        accs.append(a)
        return len(accs) - 1

    for mesh in g["meshes"]:
        for prim in mesh["primitives"]:
            attrs = {k: accesseur(g, binaire, v) for k, v in prim["attributes"].items()}
            P = attrs["POSITION"]
            idx = accesseur(g, binaire, prim["indices"]).ravel() if "indices" in prim else np.arange(len(P), dtype=np.uint32)
            fam = choix.get(prim.get("material"))
            if fam:
                lu, lv = familles[fam].lu, familles[fam].lv
                sommet, idx, uv = projeter(P, idx, lu, lv)
                attrs = {k: v[sommet] for k, v in attrs.items()}
                attrs["TEXCOORD_0"] = uv
            nouv = {}
            for k, v in attrs.items():
                v = v.astype(np.float32)
                nouv[k] = accesseur_neuf(v, {2: "VEC2", 3: "VEC3", 4: "VEC4"}[v.shape[1]], 5126, 34962, k == "POSITION")
            prim["attributes"] = nouv
            prim["indices"] = accesseur_neuf(idx.astype(np.uint32), "SCALAR", 5125, 34963)

    images, textures = [], []

    def texture(octets):
        images.append({"bufferView": ajouter(octets), "mimeType": "image/jpeg"})
        textures.append({"sampler": 0, "source": len(images) - 1})
        return len(textures) - 1

    par_famille = {}
    for fam, f in familles.items():
        par_famille[fam] = (texture(f.normale), texture(f.metal_rugosite))
    for i, m in enumerate(g.get("materials", [])):
        fam = choix[i]
        if not fam:
            continue
        pbr = m.setdefault("pbrMetallicRoughness", {})
        facteur = pbr.get("baseColorFactor", [1, 1, 1, 1])
        pbr["baseColorTexture"] = {"index": texture(familles[fam].couleur(facteur))}
        pbr["baseColorFactor"] = [1.0, 1.0, 1.0, facteur[3]]
        cible = pbr.get("roughnessFactor", 1.0)
        pbr["roughnessFactor"] = round(min(1.0, cible / 0.9), 4)
        pbr["metallicRoughnessTexture"] = {"index": par_famille[fam][1]}
        if familles[fam].occlusion:
            m["occlusionTexture"] = {"index": par_famille[fam][1]}
        m["normalTexture"] = {"index": par_famille[fam][0]}
        if familles[fam].echelle_normale != 1.0:
            m["normalTexture"]["scale"] = familles[fam].echelle_normale
        # dit aux rendus que la texture est générique : vue-3d-ign y plaque encore
        # la photo aérienne sur ce qui regarde le ciel (couches/modeles3d.js)
        m.setdefault("extras", {})["texture"] = {"source": "ambientCG", "asset": FAMILLES[fam][0], "licence": "CC0"}

    g["bufferViews"] = vues
    g["accessors"] = accs
    g["images"] = images
    g["textures"] = textures
    g["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
    binaire = b"".join(morceaux)
    g["buffers"] = [{"byteLength": len(binaire)}]
    g["asset"]["generator"] = g["asset"].get("generator", "") + " + textures ambientCG (CC0)"
    ecrire(args.sortie, g, binaire)
    print(f"{args.sortie} : {os.path.getsize(args.entree)//1024} Ko → {os.path.getsize(args.sortie)//1024} Ko")


if __name__ == "__main__":
    main()
