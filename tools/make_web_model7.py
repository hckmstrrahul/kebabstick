"""Rebuilds docs/model.glb for the Dec 19 case (65 mm + 5 mm lid, knob at 40, no speed marks). Run from the project root.
Beads, pedestal: taken from the existing docs/model.glb and lifted to the new lid height. Case parts: models/source/Candlestick_wave_case_parts.3mf."""
import sys, json, re, zipfile, numpy as np, trimesh
from trimesh.creation import cylinder, box
HC, K = 65.0, 40.0; GALAXY, SILVER, MGREEN = '#3B665E', '#A6A9AA', '#2E6B4C'
def load(f):
    t = zipfile.ZipFile(f).read('3D/3dmodel.model').decode(); o = {}
    for m in re.finditer(r'<object\b([^>]*)>(.*?)</object>', t, re.S):
        v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', m.group(2)), float); f_ = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', m.group(2)), int)
        o[re.search(r'name="([^"]*)"', m.group(1)).group(1)] = trimesh.Trimesh(v, f_, process=True)
    return o
C = load('models/source/Candlestick_wave_case_parts.3mf'); old = trimesh.load('docs/model.glb'); P = json.load(open('docs/parts.json')); sc = trimesh.Scene()
def add(m, n, c, metal=0.0, rough=.6):
    rgb = [int(c[i:i+2], 16) for i in (1, 3, 5)]; m = m.copy(); m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=c, baseColorFactor=rgb+[255], metallicFactor=metal, roughnessFactor=rough)); sc.add_geometry(m, node_name=n, geom_name=n)
beads = {}
for node in old.graph.nodes_geometry:
    T, g = old.graph[node]
    if '__' in node or node in ('Case', 'Lid'): continue
    m = old.geometry[g].copy(); m.apply_transform(T); beads[node] = m
dz = HC + 2.0 - beads['Pedestal'].bounds[0][2]      # the pedestal starts 2 mm above the case top
for node, m in beads.items():
    m.apply_translation([0, 0, dz]); sc.add_geometry(m, node_name=node, geom_name=node)
for q in P['parts']: q['z'] = round(q['z']+dz, 4)
P['top'] = round(P['top']+dz, 4); P['ztip'] = round(P['ztip']+dz, 4)
add(C['Case'], 'Case', GALAXY, 0, .65); add(C['Lid'], 'Lid', GALAXY, 0, .65)
cy = lambda r, p, q: cylinder(r, segment=[p, q], sections=48); bx = lambda lo, hi: box(bounds=[lo, hi])
U = lambda *a: trimesh.boolean.union(list(a), engine='manifold'); D = lambda a, *b: trimesh.boolean.difference([a]+list(b), engine='manifold')
add(D(U(cy(15, [0, 8, HC-16], [0, 8, HC]), cy(14, [0, 8, HC-20], [0, 8, HC-15.5]), cy(4.5, [0, 0, HC-1], [0, 0, HC+1.5]), cy(3.5, [-17.5, 8, HC-.8], [-17.5, 8, HC]), cy(3.5, [17.5, 8, HC-.8], [17.5, 8, HC]), bx([-17.5, 4.5, HC-.8], [17.5, 11.5, HC])), cy(2.1, [-17.5, 8, HC-5], [-17.5, 8, HC+5]), cy(2.1, [17.5, 8, HC-5], [17.5, 8, HC+5])), 'motor__body', '#B9C0C6', .6, .35)
add(bx([-7.5, 18, HC-18], [7.5, 26, HC-1]), 'motor__box', '#2F7FD0')
add(U(cy(2.5, [0, 0, HC], [0, 0, HC+4]), trimesh.boolean.intersection([cy(2.5, [0, 0, HC+3.9], [0, 0, HC+10]), bx([-3, -1.5, HC+3], [3, 1.5, HC+11])], engine='manifold')), 'motor__shaft', '#D8B25A', .7, .3)
add(bx([-18.4, -31.8, 4.9], [12.6, 3.2, 6.5]), 'driver__pcb', '#1F8A4C'); add(bx([-13, -12.7, 6.5], [8, -5.7, 10.5]), 'driver__chip', '#16181B'); add(bx([-9, -22.7, 6.5], [6, -16.7, 13.5]), 'driver__plug', '#F2F2EC'); add(bx([-9, -.7, 6.5], [9, 1.8, 15]), 'driver__pins', '#2B2D31')
for k, x in enumerate((-6.9, -2.3, 2.3, 6.9)): add(U(cy(1.5, [x, -26.1, 6.5], [x, -26.1, 12]), trimesh.creation.icosphere(subdivisions=3, radius=1.5).apply_translation([x, -26.1, 12])), 'led__%d' % k, '#FF5A3C')
b = C['Light bar'].copy(); v = b.vertices.copy(); b.vertices = np.c_[v[:, 0], v[:, 2]-33.8, v[:, 1]-60]
if b.volume < 0: b.invert()
add(b, 'bar__bar', '#DCE9EE', 0, .25)
add(bx([-8.75, 8.6, 18.4], [8.75, 29.6, 19.6]), 'xiao__pcb', '#17191C'); add(bx([-6.2, 10.5, 19.6], [6.2, 21.5, 21.6]), 'xiao__can', '#C3CAD0', .6, .35); add(bx([-4.5, 23.2, 19.6], [4.5, 31, 22.8]), 'xiao__usb', '#C3CAD0', .7, .3)
# potentiometer: body on the two pads (7 mm behind the front face), 15 mm shaft, 8 mm of it outside
add(U(cy(8.5, [0, -25.9, K], [0, -17, K]), bx([-19, -24.5, K-7], [-7, -23, K+7])), 'pot__body', '#C9752B'); add(cy(3.5, [0, -32.5, K], [0, -25.9, K]), 'pot__bush', '#C3CAD0', .7, .35); add(D(cy(3, [0, -41, K], [0, -32.4, K]), bx([-.5, -42, K-6], [.5, -34, K+6])), 'pot__shaft', '#D5DADE', .7, .35)
add(cylinder(5.8, segment=[[0, -31.6, K], [0, -29.65, K]], sections=6), 'nut__nut', '#AEB6BD', .8, .3)
def put(n, node, c, f):
    m = C[n].copy(); m.vertices = f(m.vertices)
    if m.volume < 0: m.invert()
    add(m, node, c)
q = np.radians(-45); rot = lambda x, z: (x*np.cos(q)-z*np.sin(q), x*np.sin(q)+z*np.cos(q)); KF = -44.2      # knob face
def kn(v):
    x, z = rot(v[:, 0]-80, v[:, 1]); return np.c_[x, KF+v[:, 2], z+K]
put('Knob 5.5 mm', 'knob__knob', SILVER, kn); put('Marker dot', 'knob__pointer', MGREEN, lambda v: (lambda x, z: np.c_[x, KF-v[:, 2], z+K])(*rot(v[:, 0]-80, v[:, 1]-40+7.6)))
for k, x in enumerate((-17.5, 17.5)): put('Motor screw 1', 'screws__%d' % k, SILVER, lambda v, x=x: np.c_[v[:, 0]-80+x, v[:, 1]-60+8, v[:, 2]-2+HC-.8])
add(cy(1.5, [0, 0, HC+11.45], [0, 0, HC+11.45+P['rod_len']]), 'rod__rod', '#D8A94A', .8, .25)
# optional legend base: the case stands on its raised text, 2.08 mm above the tray's underside. Only the build guide shows it.
for n, node, c in (('Legend base', 'legend__tray', GALAXY), ('Legend text', 'legend__text', SILVER)): put(n, node, c, lambda v: np.c_[v[:, 0], v[:, 1]+130, v[:, 2]-2.08])
sc.export('docs/model.glb'); json.dump(P, open('docs/parts.json', 'w')); print('beads lifted by', dz, 'nodes', len(sc.graph.nodes_geometry))
