"""Dog ears (thin peel-off pads) that hold the two jacket halves to the bed; they print upside down, so the bed is at z = 64.8 (top of the 65 mm case).
usage: jacket_ears.py OUT.3mf     (then pack3.py tools/specs/case_stepper_spec.json). The ears are extra parts of the jacket objects, print only."""
import sys, trimesh
from shapely.geometry import Point, box
from shapely.ops import unary_union
from mesh3mf import write3mf
TOP, T = 64.8, .32                         # two layers: 0.2 + 0.12
def pads(L, keep):
    out = []
    for x, y, r in L:
        g = Point(x, y).buffer(r, quad_segs=24).intersection(keep); out.append(g)
    g = unary_union(out); ms = []
    for p in getattr(g, 'geoms', [g]):
        m = trimesh.creation.extrude_polygon(p, T, engine='earcut'); m.apply_translation([0, 0, TOP-T]); assert m.is_watertight; ms.append(m)
    return trimesh.util.concatenate(ms)
sym = lambda L: L+[(-x, y, r) for x, y, r in L if x]
front = pads(sym([(0, -38, 10), (17, -37, 8), (32, -31, 9), (36, -10, 8)]), box(-60, -60, 60, -2.6))     # clear of the hook slots
back = pads(sym([(0, 35, 8), (31, 31, 8), (36, 13, 7)]), box(-60, 7, 60, 60))
write3mf(sys.argv[1], {'Ears front': front, 'Ears back': back})
