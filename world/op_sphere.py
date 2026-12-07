"""Ajuste la sphère (R = 75,2 m) d'une demi-coque de l'Opéra : pied F au podium (z = 0), arête K→T dans le
plan de l'axe ; bords T→F et K→F = arcs de grands cercles (nervures). Inconnues : centre C, hauteurs de T et K."""
import json, math
import numpy as np
R = 75.2
segs = json.load(open('op/segments.json'))
def chemin(a, b, interdits=()):
    """Polyligne OSM de a à b (sommets à 0,05 m près), par segments chaînés (largeur d'abord)."""
    pres = lambda p, q: abs(p[0] - q[0]) < 0.06 and abs(p[1] - q[1]) < 0.06
    from collections import deque
    file = deque([(tuple(a), [tuple(a)], set())])
    while file:
        p, ch, vus = file.popleft()
        if pres(p, b): return ch
        if len(vus) > 6: continue
        for k, v in segs.items():
            if k in vus or k in interdits: continue
            pts = [tuple(x) for x in v['pts']]
            for pp in (pts, pts[::-1]):
                if pres(pp[0], p):
                    file.append((pp[-1], ch + pp[1:], vus | {k}))
    return None
def z_sur(C, x, y):
    d2 = R * R - (x - C[0]) ** 2 - (y - C[1]) ** 2
    return C[2] + math.sqrt(max(d2, 0.0))
def residus(u, T, K, F, avant, arriere):
    cx, cy, cz, zT, zK = u; C = np.array([cx, cy, cz])
    Tp, Kp, Fp = np.array([*T, zT]), np.array([*K, zK]), np.array([*F, 0.0])
    r = [np.linalg.norm(C - Tp) - R, np.linalg.norm(C - Kp) - R, np.linalg.norm(C - Fp) - R]
    for pts, A in ((avant, Tp), (arriere, Kp)):
        n = np.cross(A - C, Fp - C); n /= np.linalg.norm(n)
        for x, y in pts:
            P = np.array([x, y, z_sur(C, x, y)]); r.append(float(n @ (P - C)))
    return np.array(r)
def ajuste(T, K, F, avant, arriere, u0):
    u = np.array(u0, float); lam = 1e-2
    for it in range(300):
        r = residus(u, T, K, F, avant, arriere); J = np.zeros((len(r), 5))
        for j in range(5):
            du = np.zeros(5); du[j] = 1e-4; J[:, j] = (residus(u + du, T, K, F, avant, arriere) - r) / 1e-4
        A = J.T @ J + lam * np.eye(5); pas = np.linalg.solve(A, -J.T @ r)
        u2 = u + pas
        if np.sum(residus(u2, T, K, F, avant, arriere) ** 2) < np.sum(r ** 2): u, lam = u2, lam * 0.5
        else: lam *= 4
        if np.linalg.norm(pas) < 1e-7: break
    return u, residus(u, T, K, F, avant, arriere)
