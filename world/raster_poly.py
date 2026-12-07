"""Masque raster → polygones shapely (lignes de cellules réunies), et outils morphologiques sans scipy."""
import numpy as np, shapely
from shapely.geometry import box

def dilater(m, n=1):
    for _ in range(n):
        p = np.pad(m, 1); m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m
def eroder(m, n=1):
    for _ in range(n):
        p = np.pad(m, 1, constant_values=True); m = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return m
def fermer(m, n=1): return eroder(dilater(m, n), n)
def ouvrir(m, n=1): return dilater(eroder(m, n), n)

def polygones(m, x0, y1, pas, simpl=0.6, aire_min=20.0):
    """m[i, j] : ligne i vers le sud depuis y1, colonne j vers l'est depuis x0."""
    boites = []
    for i in range(m.shape[0]):
        r = m[i]
        if not r.any(): continue
        d = np.diff(np.concatenate([[0], r.astype(np.int8), [0]]))
        for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
            boites.append(box(x0 + a * pas, y1 - (i + 1) * pas, x0 + b * pas, y1 - i * pas))
    u = shapely.union_all(boites).simplify(simpl)
    geoms = list(u.geoms) if hasattr(u, "geoms") else [u]
    out = []
    for g in geoms:
        if g.area < aire_min: continue
        ints = [r for r in g.interiors if shapely.Polygon(r).area >= aire_min]
        out.append(shapely.Polygon(g.exterior, ints))
    return out
