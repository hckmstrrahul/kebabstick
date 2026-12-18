"""Redraws the two article figures that show the case: the cut-away section and the labels of the exploded view.
Run from the project root after make_web_model7.py and render.mjs (which writes at.json): python3 tools/article/figures.py, then build.py.
Needs numpy, trimesh, shapely."""
import json, pathlib, numpy as np, trimesh
from shapely.ops import unary_union
from shapely.geometry import box, Polygon
A = pathlib.Path(__file__).resolve().parent; F = json.loads((A / 'figs.json').read_text())
def meshes(p):
    s = trimesh.load(p); o = {}
    for n in s.graph.nodes_geometry:
        T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); m.merge_vertices(); o[n] = m
    return o
M = meshes('docs/model.glb')
def cut(m, x):
    s = m.section([1, 0, 0], [x, 0, 0])
    if s is None: return None
    p, _ = s.to_2D(to_2D=np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -x], [0, 0, 0, 1.]])); return unary_union(p.polygons_full).simplify(.03)
def path(g, f, d=1):
    o = ''
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.geom_type != 'Polygon': continue
        for r in [p.exterior, *p.interiors]: o += 'M'+'L'.join('%g %g' % tuple(round(v, d) for v in f(*c)) for c in r.coords[:-1])+'Z'
    return o
P = json.load(open('docs/parts.json'))['parts']; C = {p['name'].replace(' ', '_').replace('.', ''): p['colour'] for p in P}
# ---- section through the middle; 8 px per mm, front on the left
K = 8; X0, Z1 = 300, 107; f = lambda y, z: (X0+(y+47)*K, (Z1-z)*K+14); o = ''
fill = {'Case': '#3B665E', 'Lid': '#2C4D47', 'motor__body': '#b9c0c6', 'motor__box': '#2f7fd0', 'motor__shaft': '#a87f22', 'driver__pcb': '#2e8b57', 'driver__pins': '#4d555c', 'driver__chip': '#4d555c', 'driver__plug': '#eceae2', 'xiao__pcb': '#4d555c', 'xiao__can': '#b9c0c6', 'xiao__usb': '#b9c0c6', 'pot__body': '#b5703a', 'pot__bush': '#b9c0c6', 'pot__shaft': '#d4d8db', 'nut__nut': '#8c959c', 'knob__knob': '#A6A9AA', 'bar__bar': '#bfe0ee', 'Pedestal': '#2E6B4C'}
clip = box(-60, -1, 60, Z1-1)
def add(g, c):
    global o
    if g is None or g.is_empty: return
    o += '<path d="%s" fill="%s" fill-rule="evenodd" />' % (path(g.intersection(clip), f), c)
for n in ['motor__box', 'motor__body', 'driver__pcb', 'driver__pins', 'driver__chip', 'driver__plug', 'xiao__pcb', 'xiao__can', 'xiao__usb', 'pot__body', 'Case', 'pot__bush', 'pot__shaft', 'nut__nut', 'knob__knob', 'bar__bar', 'Lid', 'Pedestal', 'motor__shaft']: add(cut(M[n], 0), fill[n])
add(cut(M['led__2'], 2.3), '#ff5a3c')
# pedestal cover rings, same profiles as tools/pedestal_rings.py, 2 mm and 4 mm above the pedestal's wide step
arc = lambda cx, cz, r, n: [(cx+r*np.cos(i*np.pi/(n-1)*(.5 if n == 9 else 1)), cz+r*np.sin(i*np.pi/(n-1)*(.5 if n == 9 else 1))) for i in range(n)]
for prof, z in (([(16.7, 0), (19.4, 0), (19.7, .3), *arc(18.8, 1.1, .9, 9), (16.7, 2)], 73.8), ([(13.75, 0), (17.35, 0), *arc(15.55, .4, 1.8, 25)], 75.8)):
    for sd in (1, -1): add(Polygon([(sd*y, z+h) for y, h in prof]).buffer(0), '#C9A27C')
for n, m in M.items():
    k = n.replace('.', '')
    if k in C and k != 'Pedestal' and m.bounds[0][2] < Z1-1: add(cut(m, 0), C[k])
add(cut(M['rod__rod'], 0), '#8a6a1e')
def lab(tx, ty, t, y, z, side):
    x, yy = f(y, z); a = 'end' if side == 'l' else 'start'; gx = tx+(8 if side == 'l' else -8)
    return '<path d="M%g %gL%g %g" stroke="currentColor" stroke-width="1.5" fill="none"/><circle cx="%g" cy="%g" r="4.5" fill="currentColor" stroke="var(--bg)" stroke-width="2"/><text x="%g" y="%g" text-anchor="%s">%s</text>' % (gx, ty, x, yy, x, yy, tx, ty+6, a, t)
for t, ty, y, z in [('Brass rod', 110, 0, 98), ('Cover rings', 235, -18, 75), ('Knob', 430, -40, 47), ('Potentiometer', 540, -22, 37), ('Pad behind the pot', 630, -26.5, 31.5), ('Clear light bar', 760, -33.3, 13), ('LEDs', 850, -26.1, 8.5)]: o += lab(240, ty, t, y, z, 'l')
for t, ty, y, z in [('Beads', 60, 8.5, 102.6), ('Pedestal', 190, 9, 77), ('Lid', 285, 27, 67.5), ('Stepper motor', 400, 16, 52), ('Controller', 680, 26, 19), ('Driver board', 820, 3, 5.7)]: o += lab(1035, ty, t, y, z, 'r')
F['section'] = '<svg viewBox="60 0 1140 890" role="img" aria-label="Cut-away side view of the base. The motor hangs under the lid and its shaft plugs into the pedestal, which holds the brass rod and beads. The knob and light bar are on the front wall, and the potentiometer rests on a small pad behind it; the driver board and controller sit inside.">'+o+'</svg>'
# ---- labels on the exploded picture
at = json.loads((A / 'at.json').read_text()); a = {k: (v[0]+250, v[1]) for k, v in at['exploded'].items()}
def lead(x1, y1, x2, y2, t, s):
    return '<path d="M%g %gL%g %g" stroke="currentColor" stroke-width="2.5"/><circle cx="%g" cy="%g" r="7" fill="currentColor" stroke="var(--bg)" stroke-width="3"/><text x="%g" y="%g" text-anchor="%s">%s</text>' % (x1, y1, x2, y2, x2, y2, x1+(-14 if s == 'end' else 14), y1+12, s, t)
s = '<image href="img/exploded.webp?v=3" x="250" y="0" width="1500" height="1700"/>'
for k, t, ty, dx, dy in (('pedestal', 'Pedestal', 250, -90, 30), ('lid', 'Lid', 410, -200, 0), ('lid', 'Lid lock tab', 530, -142, 66), ('motor', 'Stepper motor', 660, -70, 20), ('screws', 'Printed screws', 780, -92, 24), ('xiao', 'Controller', 930, -50, 20), ('driver', 'Driver board', 1150, -80, 30), ('case', 'Case', 1330, -190, 0), ('plate', 'Nameplate', 1560, 0, 30)): s += lead(330, ty, a[k][0]+dx, a[k][1]+dy, t, 'end')
for k, t, ty, dx, dy in (('ring1', 'Cover rings', 130, 95, 0), ('pot', 'Potentiometer', 900, 50, 0), ('knob', 'Knob', 1480, 60, 0), ('bar', 'Light bar', 1650, 15, 30)): s += lead(1680, ty, a[k][0]+dx, a[k][1]+dy, t, 'start')
F['exploded'] = '<svg class="big" viewBox="0 0 2010 1700" role="img" aria-label="The base taken apart, with each printed and electronic part named.">'+s+'</svg>'
(A / 'figs.json').write_text(json.dumps(F)); print('section', len(F['section']), 'exploded', len(F['exploded']))
