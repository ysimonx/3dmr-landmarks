"""lidar.npz (lon, lat) → coordonnées locales (x est, y nord, m) autour d'une ancre, ellipsoïde WGS84."""
import math, numpy as np
A, F = 6378137.0, 1 / 298.257223563
def rayons(lat):
    e2 = F * (2 - F); s = math.sin(math.radians(lat))
    N = A / math.sqrt(1 - e2 * s * s); M = A * (1 - e2) / (1 - e2 * s * s) ** 1.5
    return M, N
def vers_local(lon, lat, lon0, lat0):
    M, N = rayons(lat0)
    return np.radians(lon - lon0) * N * math.cos(math.radians(lat0)), np.radians(lat - lat0) * M
def vers_degres(x, y, lon0, lat0):
    M, N = rayons(lat0)
    return lon0 + np.degrees(x / (N * math.cos(math.radians(lat0)))), lat0 + np.degrees(y / M)
