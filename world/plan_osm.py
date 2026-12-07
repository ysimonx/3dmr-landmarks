"""Plan PNG d'une emprise OSM et de ses parties (PIL), coordonnées locales en mètres, quadrillage tous les 10 m."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from local import vers_local
def geoms(x):
    if x['type'] == 'way': return [x['geometry']]
    return [m['geometry'] for m in x.get('members', []) if m.get('geometry')]
def plan(dos, sortie, ech=6, extra=None):
    lo, la = json.load(open(f'{dos}/ancre.json'))['ancre']
    el = json.load(open(f'{dos}/el.json')); parts = json.load(open(f'{dos}/parts.json'))['elements']
    tout = []
    for x in [el] + parts:
        for g in geoms(x):
            X, Y = vers_local(np.array([v['lon'] for v in g]), np.array([v['lat'] for v in g]), lo, la)
            tout.append((x, list(zip(X, Y))))
    P = np.array([p for _, l in tout for p in l]); x0, y0 = P.min(0) - 5; x1, y1 = P.max(0) + 5
    W, H = int((x1 - x0) * ech), int((y1 - y0) * ech)
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    f = lambda p: ((p[0] - x0) * ech, (y1 - p[1]) * ech)
    for gx in range(int(x0 // 10) * 10, int(x1) + 10, 10):
        d.line([f((gx, y0)), f((gx, y1))], fill=(220, 220, 220) if gx else (255, 150, 150)); d.text(f((gx + 0.3, y1 - 1)), str(gx), fill=(150, 150, 150))
    for gy in range(int(y0 // 10) * 10, int(y1) + 10, 10):
        d.line([f((x0, gy)), f((x1, gy))], fill=(220, 220, 220) if gy else (255, 150, 150)); d.text(f((x0 + 0.3, gy + 1)), str(gy), fill=(150, 150, 150))
    couleurs = [(200, 0, 0), (0, 120, 0), (0, 0, 200), (180, 100, 0), (150, 0, 150), (0, 140, 140), (100, 100, 100)]
    for i, (x, l) in enumerate(tout):
        c = (0, 0, 0) if x is el else couleurs[i % len(couleurs)]
        d.line([f(p) for p in l], fill=c, width=1 if x is el else 2)
        if x is not el:
            m = np.array(l).mean(0); d.text(f(m), f"{x['type'][0]}{x['id'] % 100000}", fill=c)
    for l, c in (extra or []):
        d.line([f(p) for p in l], fill=c, width=2)
    im.save(sortie)
if __name__ == '__main__':
    plan(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 6)
