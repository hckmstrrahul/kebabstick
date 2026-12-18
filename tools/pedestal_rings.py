"""Two flat-bottomed rings that glue onto the pedestal's two flat steps and hide the print marks there.
usage: pedestal_rings.py OUT.3mf      (then pack3.py tools/specs/beads_120mm_spec.json)"""
import sys, math, numpy as np, trimesh, zipfile
ZC = 60.8                                   # pedestal underside, as in cs_gen5.py
Z1, Z2 = ZC+3.0, ZC+4.9                     # the two steps: r 16.5 to 19.4 and r 13.6 to 16
H1, H2 = 2.0, 2.2                           # lower ring ends 0.1 above the upper step, so the upper ring sits on its clean top
A = np.linspace(0, math.pi/2, 13)
def lathe(p, z): m = trimesh.creation.revolve(np.array(p+[p[0]]), sections=256); m.apply_translation([0, 0, z]); assert m.is_watertight; return m
c, r0 = 19.7, .9                            # outer edge covers the step's edge; top corner radius
lower = lathe([(16.7, 0), (c-.3, 0), (c, .3)]+[(c-r0+r0*math.cos(a), H1-r0+r0*math.sin(a)) for a in A]+[(16.7, H1)], Z1)
ri, ro = 13.75, 17.35; m, w = (ri+ro)/2, (ro-ri)/2; b = .4
upper = lathe([(ri, 0), (ro, 0)]+[(m+w*math.cos(a), b+(H2-b)*math.sin(a)) for a in np.linspace(0, math.pi, 41)], Z1+H1)
PARTS = [('Pedestal ring lower', lower), ('Pedestal ring upper', upper)]
if __name__ == '__main__':
    o = b_ = ''
    for i, (n, g) in enumerate(PARTS, 1):
        if g.volume < 0: g.invert()
        print(n, g.bounds.round(2).tolist(), 'mm3', round(g.volume, 1))
        o += '<object id="%d" name="%s" type="model"><mesh><vertices>' % (i, n)+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>' % tuple(v) for v in g.vertices)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(f) for f in g.faces)+'</triangles></mesh></object>'
        b_ += '<item objectid="%d"/>' % i
    with zipfile.ZipFile(sys.argv[1], 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="r" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', '<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'+o+'</resources><build>'+b_+'</build></model>')
