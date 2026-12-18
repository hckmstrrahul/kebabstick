"""usage: make_jacket_web.py CASE_PARTS.3mf docs/jacket.glb  -> jacket in its fitted position, for docs/jacket.html"""
import sys, re, zipfile, numpy as np, trimesh
t = zipfile.ZipFile(sys.argv[1]).read('3D/3dmodel.model').decode(); sc = trimesh.Scene()
for nm, node, f in [('Jacket front', 'panel', lambda v: v), ('Jacket back', 'back', lambda v: v), ('Groove filler', 'filler', lambda v: np.c_[v[:, 0]-180, -32.44-v[:, 2], v[:, 1]-40])]:
    b = re.search(r'<object\b[^>]*name="%s"[^>]*>(.*?)</object>' % nm, t, re.S)[1]
    v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', b), float); q = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', b), int)
    m = trimesh.Trimesh(f(v), q)
    if m.volume < 0: m.invert()
    sc.add_geometry(m, node_name=node, geom_name=node)
sc.export(sys.argv[2])
