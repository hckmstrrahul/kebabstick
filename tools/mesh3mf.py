"""write3mf(path, {name: trimesh}) in the plain layout pack3.py reads (same writer as case_wave6.py)"""
def write3mf(path, parts):
    import zipfile
    o = ''
    for i, (nm, m) in enumerate(parts.items(), 1):
        o += '<object id="%d" name="%s" type="model"><mesh><vertices>' % (i, nm) + ''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>' % tuple(v) for v in m.vertices) + '</vertices><triangles>' + ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(f) for f in m.faces) + '</triangles></mesh></object>'
    x = '<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>' + o + '</resources><build>' + ''.join('<item objectid="%d"/>' % i for i in range(1, len(parts)+1)) + '</build></model>'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="r" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', x)
