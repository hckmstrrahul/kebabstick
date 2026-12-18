"""120 mm stepper candlestick: writes SolidCraft command scripts + a parts list.
usage: cs_gen5.py OUT_DIR   ->  beads.json, case.json, gauge.json, parts.json
Z=0 is the table. Lid top is z=60, candle is z=60..180. Front of the case is -Y."""
import sys, json, math, os
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
# ---- fits (mm) ----
ROD = 3.0; ROD_FIT = 0.25          # bead hole = ROD + ROD_FIT. 3.10 needed a lot of force on the real rod (Dec 19); the 3MF parts were re-bored by tools/rebore.py, not rebuilt
SH_D, SH_F = 5.0, 3.0; SH_FIT = 0.15   # 28BYJ-48 shaft diameter / across flats
# ---- heights ----
ZLID0, ZLID = 55.0, 60.0           # lid slab; motor face sits at ZLID0
SHAFT_TIP = ZLID0 + 10.0
ZC = ZLID + 0.8                    # pedestal underside, clear of the lid
ZROD = 66.4                        # bottom of the rod hole in the pedestal
ZB = ZROD + 10.0                   # pedestal top, first bead
ZTOP = 180.0
R4 = lambda v: round(v, 4)
RED, MINT, BLUE, ORANGE, BEIGE, GOLD, BLACK = '#DE4343', '#A9D8C0', '#0078BF', '#F47A20', '#E3D3B4', '#D9A83A', '#1B1B1D'

class Script:
    def __init__(s, tag): s.c = []; s.tag = tag; s.n = 0
    def add(s, cmd, **p): s.c.append({'command': cmd, 'params': p})
    def lathe(s, name, segs, z0=0.0, flip=None):
        """segs: ('line',pts) / ('spline',pts) in (r,z); flip=H mirrors z -> H-z"""
        f = (lambda p: [R4(p[0]), R4(flip - p[1])]) if flip else (lambda p: [R4(p[0]), R4(p[1])])
        s.add('sketch.create', plane={'origin': [0, 0, R4(z0)], 'x_dir': [1, 0, 0], 'y_dir': [0, 0, 1]}, name=name + ' profile')
        for k, pts in segs:
            s.add('sketch.line' if k == 'line' else 'sketch.spline.fit_point', points=[f(p) for p in pts])
        s.add('sketch.finish')
        s.add('solid.revolve', sketch=name + ' profile', axis='Z', operation='new', name=name, body_name=name)
    def prism(s, name, poly, z, h, op='new', target=None, feat=None):
        feat = feat or name; s.n += 1
        polys = list(poly.geoms) if poly.geom_type == 'MultiPolygon' else [poly]
        d = ''
        for g in polys:
            for ring in [g.exterior] + list(g.interiors):
                d += 'M' + ' L'.join('%.4f %.4f' % (150 + x, 150 - y) for x, y in list(ring.coords)[:-1]) + ' Z '
        path = os.path.join(OUT, '%s_%03d.svg' % (s.tag, s.n))
        open(path, 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="300mm" height="300mm" viewBox="0 0 300 300">\n<path fill-rule="evenodd" d="%s"/>\n</svg>\n' % d)
        s.add('sketch.create', plane='XY', name=feat + ' outline')
        s.add('sketch.insert_svg', path=path, at=[0, 0], align='center', size_from='viewbox', width=300)
        s.add('sketch.finish')
        kw = dict(sketch=feat + ' outline', start_offset=R4(z), distance=R4(h), operation=op, name=feat)
        if op == 'new': kw['body_name'] = name
        else: kw['targets'] = [target or name]
        s.add('solid.extrude', **kw)
    def cyl(s, name, r, base, h, op='new', target=None, feat=None, axis=None):
        kw = dict(radius=r, height=R4(h) if not isinstance(h, str) else h, base=[R4(b) for b in base], operation=op, name=feat or name)
        if axis: kw['axis'] = axis
        if op == 'new': kw['body_name'] = name
        else: kw['targets'] = target if isinstance(target, list) else [target or name]
        s.add('solid.cylinder', **kw)
    def box(s, name, lo, hi, op='new', target=None, feat=None):
        kw = dict(length=R4(hi[0]-lo[0]), width=R4(hi[1]-lo[1]), height=R4(hi[2]-lo[2]), corner=[R4(v) for v in lo], operation=op, name=feat or name)
        if op == 'new': kw['body_name'] = name
        else: kw['targets'] = [target or name]
        s.add('solid.box', **kw)
    def save(s): json.dump({'commands': s.c}, open(os.path.join(OUT, s.tag + '.json'), 'w'))

rrect = lambda hx, hy, r: box(-hx+r, -hy+r, hx-r, hy-r).buffer(r, quad_segs=12)

# =============================== BEADS ===============================
DISC = 1.6      # order-flow disc thickness
FLOWS = [(1.2,7.0),(11.5,16.0),(170.4,287.9),(76.0,345.4),(216.8,326.5),(91.7,161.3),(43.1,26.0),(0.6,1.8)]
PRICE = ['119.39','119.95','120.50','121.06','121.62','122.17','122.73','123.29']
SEG_R = [8.6, 7.4, 9.2, 7.0, 8.8, 7.8]; SEG_N = [12, 10, 14, 8, 12, 10]
parts = []      # (name, colour, z0, height, flip_for_print, note)

def beads(seg_h, emit=True):
    s = Script('beads'); z = ZB; parts.clear(); holes = []
    def reg(name, col, h, flip=False, note='', adv=True, hole=True):
        nonlocal z
        parts.append(dict(name=name, colour=col, z=R4(z), h=R4(h), flip=flip, note=note))
        if hole: holes.append(name)
        if adv: z += h
    n = [0]
    def ball(r, h, col):      # truncated sphere bead
        n[0] += 1; nm = 'Spacer bead %d' % n[0]; c = math.sqrt(max(r*r - h*h/4, 0))
        pts = [(math.sqrt(r*r - (t-h/2)**2), t) for t in [h*k/8 for k in range(9)]]
        s.lathe(nm, [('line', [(pts[0]), (0, 0), (0, h), pts[-1]]), ('spline', pts)], z); reg(nm, col, h)
    def lathe(nm, col, segs, h, flip=False, note=''):
        s.lathe(nm, segs, z, flip=h if flip else None); reg(nm, col, h, flip, note)
    def disc(nm, col, r, h, c=0.4):
        lathe(nm, col, [('line', [(0,0),(r-c,0),(r,c),(r,h-c),(r-c,h),(0,h),(0,0)])], h)
    def dome(h, r):     # wide flat face down, waisted, small top
        prof = [(r,0),(r*.96,h*.15),(r*.76,h*.32),(r*.62,h*.46),(r*.63,h*.56),(r*.70,h*.68),(r*.64,h*.82),(3.2,h)]
        return [('line', [(3.2,h),(0,h),(0,0),(r,0)]), ('spline', prof)]
    def bowl(h, r):     # small end down, wide face up
        prof = [(3.2,0),(r*.50,h*.30),(r*.74,h*.55),(r*.94,h*.80),(r,h)]
        return [('line', [(r,h),(0,h),(0,0),(3.2,0)]), ('spline', prof)]
    def flare(h, r0, r1): return [('line', [(0,0),(r0-.5,0),(r0,.5),(r0,1.2)]), ('spline', [(r0,1.2),(r0-(r0-r1)*.45,h*.48),(r0-(r0-r1)*.8,h*.74),(r1,h-.4)]), ('line', [(r1,h-.4),(r1,h),(0,h),(0,0)])]
    def torus(nm, R):
        rt, cut = 1.9, 0.5; h = 2*(rt-cut); ring = [(R + rt*math.cos(a), h/2 + rt*math.sin(a)) for a in [math.radians(-47.5+95*k/8) for k in range(9)]]
        e = math.sqrt(rt*rt - (h/2)**2); ring[0] = (R+e, 0); ring[-1] = (R+e, h)
        lathe(nm, BEIGE, [('line', [ring[-1],(0,h),(0,0),ring[0]]), ('spline', ring)], h)
    # lower wick
    lathe('Low finial dome', BLUE, dome(4.4, 9.5), 4.4, True, 'narrow end down')
    lathe('Low finial bowl', GOLD, bowl(3.4, 9.5), 3.4, True, 'wide end down')
    ball(4.2, 3.2, BEIGE)
    disc('Low test disc', ORANGE, 7.0, 1.8)
    ball(3.6, 2.0, BEIGE)
    torus('Bollinger lower', 9.2)
    ball(4.6, 2.6, BEIGE)
    lathe('Body flare low', RED, flare(5.0, 14.5, 8.8), 5.0, False, 'wide end down')
    def flow(i, small=False):
        rr = (lambda v: 9.8 + 7.2*(v/345.4)**0.8) if not small else (lambda v: 5.6 + v*.3)
        hub = 5.4 if not small else 4.2
        for k, (side, col) in enumerate((('buy', MINT), ('sell', BLUE))):
            r = rr(FLOWS[i][k]); nm = 'Flow %s %s' % (PRICE[i], side); m = DISC/2
            halfp = Point(0,0).buffer(r, quad_segs=32).intersection(box(0.05,-40,40,40) if k == 0 else box(-40,-40,-0.05,40))
            lo, hi = (0, m) if k == 0 else (m, DISC)
            core = Point(0,0).buffer(hub, quad_segs=24)
            s.prism(nm, unary_union([halfp, core]), z+lo, m)                        # layer with the hub
            s.prism(nm, halfp.difference(core.buffer(0.12)), z+(m if k == 0 else 0), m, 'join', nm, nm+' rim')
            reg(nm, col, DISC, k == 1, 'hub down' if k == 0 else 'hub up, sits on the mint half', adv=(k == 1))
    def seg(i):
        r, cnt = SEG_R[i], SEG_N[i]; nm = 'Body segment %d' % (i+1)
        g = Point(0,0).buffer(r, quad_segs=32)
        g = g.difference(unary_union([Point((r+.55)*math.cos(2*math.pi*k/cnt), (r+.55)*math.sin(2*math.pi*k/cnt)).buffer(1.25, quad_segs=8) for k in range(cnt)]))
        s.prism(nm, g, z, seg_h); reg(nm, RED, seg_h)
    flow(0); seg(0); flow(1); seg(1); flow(2); seg(2)
    ball(4.8, 1.4, BEIGE)
    # pearl ring: 20 pearls on a spoked web, one flat printable face
    PR, pr, nm = 11.6, 1.75, 'Avg price pearls'
    web = unary_union([Point(0,0).buffer(3.6, quad_segs=16), Point(0,0).buffer(PR+.6, quad_segs=32).difference(Point(0,0).buffer(PR-.6, quad_segs=32))] +
                      [affinity.rotate(box(0,-.8,PR,.8), 72*k+9, origin=(0,0)) for k in range(5)])
    s.prism(nm, web, z, 1.4)
    s.cyl(nm, 4.4, [0,0,z], 3.0, 'join', nm, 'Pearl hub')
    for k in range(20):
        a = 2*math.pi*k/20
        s.add('solid.sphere', radius=pr, center=[R4(PR*math.cos(a)), R4(PR*math.sin(a)), R4(z+1.25)], operation='join', targets=[nm], name='Pearl %d' % (k+1))
    s.box(nm, (-20,-20,z-4), (20,20,z), 'cut', nm, 'Pearl flat base')
    reg(nm, GOLD, 3.0, False, 'flat side down')
    ball(4.8, 1.4, BEIGE)
    flow(3); seg(3); flow(4); seg(4); flow(5); seg(5); flow(6)
    lathe('Body flare high', RED, flare(5.0, 13.5, 8.4), 5.0, True, 'wide end up')
    # upper wick
    flow(7, True)
    ball(3.8, 2.0, BEIGE)
    for nm, col, ang, lo, note in (('EMA 21 bar', ORANGE, 45, 0, 'notch up'), ('EMA 9 bar', GOLD, -45, 1.2, 'notch down, crosses the orange bar')):
        b = affinity.rotate(rrect(10.5, 3.2, 1.0), ang, origin=(0,0)); mid = affinity.rotate(box(-3.3,-5,3.3,5), ang, origin=(0,0))
        s.prism(nm, b, z+lo, 1.2)
        s.prism(nm, b.difference(mid), z+(1.2 if lo == 0 else 0), 1.2, 'join', nm, nm+' ends')
        reg(nm, col, 2.4, lo > 0, note, adv=lo > 0)
    ball(3.6, 1.6, BEIGE)
    pol = lambda f: Polygon([(f(a)*math.cos(a), f(a)*math.sin(a)) for a in [2*math.pi*k/288 for k in range(288)]])
    sma = pol(lambda a: 10.6 + 1.3*math.cos(8*a)); s.prism('SMA 20 flower', sma, z, 1.6); s.prism('SMA 20 flower', sma.buffer(-.5), z+1.6, .4, 'join', None, 'SMA top'); reg('SMA 20 flower', ORANGE, 2.0)
    ball(4.4, 1.4, BEIGE)
    st = pol(lambda a: 9.0*(.72 + .28*abs(math.cos(2.5*a))**.5)).buffer(-.25).buffer(.25); s.prism('SuperTrend flower', st, z, 1.8); reg('SuperTrend flower', GOLD, 1.8)
    R, h = 5.6, 3.0; rt = math.sqrt(R*R - h*h)
    lathe('SuperTrend dome', BLUE, [('line', [(rt,h),(0,h),(0,0),(R,0)]), ('spline', [(math.sqrt(R*R-t*t), t) for t in [h*k/6 for k in range(7)]])], h, False, 'flat side down')
    ball(3.4, 1.6, BEIGE)
    torus('Bollinger upper', 7.4)
    ball(4.0, 2.0, BEIGE)
    s.prism('High test bar', affinity.rotate(rrect(8.6, 3.4, 1.2), 45, origin=(0,0)), z, 1.8); reg('High test bar', ORANGE, 1.8)
    lathe('High finial bowl', BLUE, bowl(3.2, 8.0), 3.2, True, 'wide end up')
    lathe('High finial dome', GOLD, dome(4.4, 8.0), 4.4, False, 'wide end down')
    ztip = z
    lathe('High finial tip', RED, [('line', [(0,6),(0,0),(3.2,0)]), ('spline', [(3.2,0),(3.7,1.1),(3.55,2.2),(2.7,3.5),(1.5,4.8),(.5,5.8),(.25,6)]), ('line', [(.25,6),(0,6)])], 6.0, False, 'glue on: caps the rod')
    if not emit: return z
    # pedestal ("bead base"): drops on the motor shaft, holds the rod
    ped = [('line', [(0,ZC-3.8),(6.6,ZC-3.8),(7.0,ZC-3.4),(7.0,ZC),(19.2,ZC),(20,ZC+.8),(20,ZC+2.4),(19.4,ZC+3.0),(16.5,ZC+3.0),(16.5,ZC+4.4),(16.0,ZC+4.9),(13.6,ZC+4.9)]),
           ('spline', [(13.6,ZC+4.9),(10.4,ZC+6.4),(7.6,ZC+8.8),(6.0,ZC+11.6),(5.6,ZC+13.2)]), ('line', [(5.6,ZC+13.2),(6.4,ZC+14.0),(6.4,ZB-.4),(6.0,ZB),(0,ZB),(0,ZC-3.8)])]
    s.lathe('Pedestal', ped, 0)
    s.cyl('Pedestal', (SH_D+.4)/2, [0,0,ZC-4.3], ZLID0+4.2-(ZC-4.3), 'cut', None, 'Shaft bore, round part')
    dd = Point(0,0).buffer((SH_D+SH_FIT)/2, quad_segs=16).intersection(box(-5,-(SH_F+SH_FIT)/2,5,(SH_F+SH_FIT)/2))
    s.prism('Pedestal', dd, ZC-4.3, SHAFT_TIP+.3-(ZC-4.3), 'cut', None, 'Shaft bore, two flats')
    s.cyl('Pedestal', (ROD+ROD_FIT)/2, [0,0,ZROD], 12, 'cut', None, 'Pedestal rod hole')
    s.cyl('', (ROD+ROD_FIT)/2, [0,0,ZB-1], ztip+3.2-ZB+1, 'cut', holes, 'Rod hole through the beads')
    parts.insert(0, dict(name='Pedestal', colour=GOLD, z=R4(ZC-3.8), h=R4(ZB-ZC+3.8), flip=True, note='push onto the motor shaft, flats lined up'))
    for c in (RED, MINT, BLUE, ORANGE, BEIGE, GOLD): s.add('appearance.assign', bodies=[p['name'] for p in parts if p['colour'] == c], color=c)
    s.save(); return z, ztip
lo, hi = 1.0, 8.0
for _ in range(50):
    m = (lo+hi)/2
    if beads(m, False) > ZTOP: hi = m
    else: lo = m
top, ztip = beads(lo); rod_len = math.floor(ztip + 3.0 - ZROD - .4)

# =============================== CASE ================================
s = Script('case'); W = 33.0; CORE = 32.0; WALL = 2.4; RC = 13.0; KZ = 36.0; FT = 6.0
core = rrect(CORE, CORE, RC); ring = core.exterior; L = ring.length; N = round(L/3.15); ribs = []
for k in range(N):
    p = ring.interpolate(L*(k+.5)/N)
    if p.y < -CORE + .6 and abs(p.x) < 20.5: continue
    cx, cy = p.x*(1-.3/math.hypot(p.x,p.y)), p.y*(1-.3/math.hypot(p.x,p.y)); ribs.append(Point(cx, cy).buffer(1.3, quad_segs=6))
front = box(-19.5,-W,19.5,-20)
outline = unary_union([core, front] + ribs).buffer(.25, quad_segs=3).buffer(-.25, quad_segs=3).simplify(.005)
cav = rrect(CORE-WALL, CORE-WALL, RC-WALL).intersection(box(-40,-W+FT,40,40))
s.prism('Case', core.buffer(-.4).union(box(-18.9,-W+.6,18.9,-20)), 0, .8); s.prism('Case', outline, .8, ZLID0-.8, 'join', None, 'Reeded wall')
s.prism('Case', cav, 2.4, 60, 'cut', None, 'Cavity')
# driver board (31 x 35 mm, measured) lies flat, LED edge against a thinned front wall; 45 degree roof so it prints without supports
FI = -W+2.8; BX = -2.9; BZ = 2.4+2.5
s.box('Case', (-19,FI,2.4), (19,-W+FT+.5,16.6), 'cut', None, 'Board pocket')
for k in range(8): s.box('Case', (-19,FI+.4*(k+1),16.6+.4*k), (19,-W+FT+.5,17.0+.4*k), 'cut', None, 'Pocket roof %d' % (k+1))
for k, (x0,y0) in enumerate(((BX-15.5,FI),(BX+11.5,FI),(BX-15.5,FI+31.2),(BX+11.5,FI+31.2))): s.box('Case', (x0,y0-.01 if k<2 else y0,2.0), (x0+4,y0+4,BZ), 'join', None, 'Board pad %d' % (k+1))
for k, x in enumerate((BX-15.5-.25-1.6, BX+15.5+.25)): s.box('Case', (x,FI+24,2.0), (x+1.6,FI+35.4,BZ+2.4), 'join', None, 'Board side stop %d' % (k+1))
s.box('Case', (BX-15.5,FI+35.4,2.0), (BX-9.5,FI+37,BZ+2.4), 'join', None, 'Board back stop')
# light bar window: opening plus a shallow step for the bar's flange
pill = lambda hx, z0, z1, y0, y1, r, what: [s.box('Case', (-hx+r,y0,z0), (hx-r,y1,z1), 'cut', None, what+' a'), s.box('Case', (-hx,y0,z0+r), (hx,y1,z1-r), 'cut', None, what+' b')] + [s.cyl('Case', r, [sx*(hx-r),y0,zc], y1-y0, 'cut', None, what+' c%d%d' % (sx,i), [0,1,0]) for sx in (-1,1) for i,zc in enumerate((z0+r,z1-r))]
pill(14.0, 7.5, 16.2, -W-1, FI+.6, 1.5, 'Light window'); pill(15.0, 6.5, 17.2, -W-1, -W+1.2, 2.5, 'Light flange step')
Y = [0,1,0]
s.cyl('Case', 16.8, [0,-W-1,KZ], 4.4, 'cut', None, 'Knob recess', Y)
s.cyl('Case', 3.65, [0,-W-1,KZ], 12, 'cut', None, 'Potentiometer bushing hole', Y)
for k, (x, z0) in enumerate(((7.8,0),(-7.8,0),(0,7.8),(0,-7.8))):     # anti-turn tab may sit on any side; all hidden by the knob
    a, b = (1.0, 1.8) if x else (1.8, 1.0)
    s.box('Case', (x-a,-W+3,KZ+z0-b), (x+a,-W+FT+1,KZ+z0+b), 'cut', None, 'Pot tab slot %d' % (k+1))
XX = 0.0; XZ = 18.4    # XIAO platform: board 21 x 17.5, USB-C through the back wall
yi = CORE-WALL
s.box('Case', (XX-5.5, yi-23.0, 2.0), (XX+5.5, yi+.5, XZ), 'join', None, 'XIAO platform')
s.box('Case', (XX-5.5, yi-23.2, 2.0), (XX+5.5, yi-21.2, XZ+2.0), 'join', None, 'XIAO end stop')
s.box('Case', (XX-7, yi-14, 12), (XX+7, yi-10, 14.5), 'cut', None, 'Zip-tie slot')
s.box('Case', (XX-5, yi-1, XZ+.6), (XX+5, W+3, XZ+5.2), 'cut', None, 'USB-C opening')
s.box('Case', (XX-7, yi+1.5, XZ-1.4), (XX+7, W+3, XZ+7.2), 'cut', None, 'USB-C plug recess')
for k in range(5): s.box('Case', (-13+5*k+2, yi-2, 34), (-13+5*k+4, W+3, 48), 'cut', None, 'Vent %d' % (k+1))
s.prism('Lid', rrect(W, W, 14.0), ZLID0, ZLID-ZLID0-.8); s.prism('Lid', rrect(W-.4, W-.4, 13.6), ZLID-.8, .4, 'join', None, 'Lid edge 1'); s.prism('Lid', rrect(W-.8, W-.8, 13.2), ZLID-.4, .4, 'join', None, 'Lid edge 2')
lip = cav.buffer(-.2); lipr = lip.difference(lip.buffer(-1.6))
s.prism('Lid', lipr, ZLID0-4, 4.0, 'join', None, 'Lid lip')
s.box('Lid', (-15,18,ZLID0-5), (15,32,ZLID0), 'cut', None, 'Open back for the motor wires')
s.cyl('Lid', 8.2, [0,0,ZLID0-1], 8, 'cut', None, 'Shaft opening')
for k, x in enumerate((-17.5, 17.5)): s.cyl('Lid', 1.3, [x,8,ZLID0-.5], 4.3, 'cut', None, 'Motor screw pilot %d' % (k+1))
# light bar, modelled as printed: front face on the bed. x = x, y = height on the case, z = depth into the case
LY = 60.0; rr = lambda hx, z0, z1, r: box(-hx+r, LY+z0+r, hx-r, LY+z1-r).buffer(r, quad_segs=8)
s.prism('Light bar', rr(14.85, 6.65, 17.05, 2.35), 0, 1.1)
s.prism('Light bar', rr(13.85, 7.65, 16.05, 1.35), 1.1, 5.2-1.1, 'join', None, 'Bar body')       # stops 1 mm short of the LEDs
s.prism('Light bar', rr(13.85, 14.2, 16.05, .5), 5.2, 6.3, 'join', None, 'Bar roof over the LEDs')
# optional knob helpers, parked beside the case
s.box('Slit key', (45,0,0), (51,5.2,.9))
s.cyl('Knob adapter', 5.2, [60,0,0], 13.4); s.cyl('Knob adapter', 2.95, [60,0,13.4], 7.4, 'join', None, 'Adapter post')
s.box('Knob adapter', (62.4,-5,13.4), (66,5,21), 'cut', None, 'Adapter post flat')
s.cyl('Knob adapter', 3.05, [60,0,-1], 13.4, 'cut', None, 'Adapter socket')
s.add('appearance.assign', bodies=['Light bar'], color='#E8F1F4'); s.add('appearance.assign', bodies=['Case'], color=BEIGE); s.add('appearance.assign', bodies=['Lid','Slit key','Knob adapter'], color=BLACK); s.save()

# =============================== GAUGE ===============================
g = Script('gauge'); pl = box(-36,-9,36,9).buffer(2); holes = []
for k, d in enumerate((3.0,3.05,3.1,3.15,3.2,3.3)): holes.append(Point(-32+9*k,-4).buffer(d/2, quad_segs=24))
for k, f in enumerate((.05,.15,.25,.35)): holes.append(affinity.translate(Point(0,0).buffer((SH_D+f)/2, quad_segs=16).intersection(box(-5,-(SH_F+f)/2,5,(SH_F+f)/2)), -30+11*k, 4.5))
holes.append(Point(17,4.5).buffer(3.65, quad_segs=24)); holes.append(Point(30,-1).buffer(3.05, quad_segs=24))
g.prism('Fit gauge', pl.difference(unary_union(holes)), 0, 5); g.box('Fit gauge', (-40,-11.1,-1), (-35,-6,6), 'cut', None, 'Corner mark: smallest holes start here'); g.save()
json.dump(dict(parts=parts, top=R4(top), ztip=R4(ztip), rod_len=rod_len, seg_h=R4(lo), n_beads=len(parts)-1), open(os.path.join(OUT,'parts.json'),'w'), indent=1)
print('segment height', R4(lo), 'top', R4(top), 'rod', rod_len, 'beads', len(parts)-1)
