# Plan au sol de la verrière de grand_palais.py (nef, transept, bouts, dôme, jupe de la croisée).
BOUT = [(0, 1.0, 1.0), (6, 0.97, 0.75), (12, 0.85, 0.49), (17, 0.5, 0.05)]
NEF = (-80.0, 78.0)
TRANSEPT = (-52.0, 39.0)
plan_verre = shapely.union_all([
    box(-21.5, NEF[0], 21.5, NEF[1]), box(TRANSEPT[0], -21.5, TRANSEPT[1], 21.5), Point(0, 0).buffer(18.5, 64),
    Point(0, 0).buffer(31, 64).intersection(box(-22.5, -22.5, 22.5, 22.5)),
    Polygon([(-21.5 * kw, NEF[0] - s) for s, kw, _ in BOUT] + [(21.5 * kw, NEF[0] - s) for s, kw, _ in reversed(BOUT)]),
    Polygon([(-21.5 * kw, NEF[1] + s) for s, kw, _ in BOUT] + [(21.5 * kw, NEF[1] + s) for s, kw, _ in reversed(BOUT)]),
    Polygon([(TRANSEPT[0] - s, -21.5 * kw) for s, kw, _ in BOUT] + [(TRANSEPT[0] - s, 21.5 * kw) for s, kw, _ in reversed(BOUT)]),
])
