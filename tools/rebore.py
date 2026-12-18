"""Opens up the rod holes in the bead parts 3MF in place (no SolidCraft rebuild needed).
usage: rebore.py models/source/Candlestick_120mm_beads_parts.3mf   then pack3.py tools/specs/beads_120mm_spec.json
Beads 3.25 mm (slide on a 3 mm rod by hand), pedestal 3.20 mm (light push), blind hole in the tip 3.25 mm (it is glued)."""
import sys, re, zipfile, numpy as np, trimesh
from mesh3mf import write3mf
BEAD, PED = 3.25, 3.20
t = zipfile.ZipFile(sys.argv[1]).read('3D/3dmodel.model').decode(); out = {}
for m in re.finditer(r'<object\b([^>]*)>(.*?)</object>', t, re.S):
    nm = re.search(r'name="([^"]*)"', m.group(1)).group(1)
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', m.group(2)), float); f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', m.group(2)), int)
    b = trimesh.Trimesh(v, f, process=True); r = np.hypot(b.vertices[:, 0], b.vertices[:, 1]); h = b.vertices[(r > 1.4) & (r < 1.7)][:, 2]      # the old hole wall
    z0, z1 = h.min(), h.max(); lo, hi = b.bounds[:, 2]
    if nm == 'High finial tip': z1 = z0+3.2      # blind, 3.2 mm deep (cs_gen5.py)
    a = z0-1 if z0 < lo+.01 else z0; c = z1+1 if z1 > hi-.01 else z1      # through holes are cut past the ends, blind ones keep their depth
    d = PED if nm == 'Pedestal' else BEAD
    n = trimesh.boolean.difference([b, trimesh.creation.cylinder(d/2, segment=[[0, 0, a], [0, 0, c]], sections=96)], engine='manifold'); n.merge_vertices()
    assert n.is_watertight and len(n.split(only_watertight=False)) == len(b.split(only_watertight=False)), nm
    print(nm, 'hole', d, 'z', round(a, 2), round(c, 2), 'cm3', round(b.volume/1000, 3), '->', round(n.volume/1000, 3)); out[nm] = n
write3mf(sys.argv[1], out)
