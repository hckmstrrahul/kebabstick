"""Wave-rib stepper case, ribs on the front too (flat only round the knob and the light bar), snap-lock lid. usage: case_wave6.py OUT.3mf   (needs numpy, trimesh, shapely, manifold3d)
Same insides as the reeded case in cs_gen5.py. Z=0 table, front = -Y. All parts single colour."""
import sys, math, numpy as np, trimesh
from shapely.geometry import box, Point, Polygon, LineString
from shapely.ops import unary_union
from shapely.affinity import translate
from trimesh.creation import extrude_polygon, cylinder
W, KZ, FT = 33.0, 40.0, 6.0; CAV = 29.6; HC, HL = 65.0, 70.0; RIB = 2.6      # Dec 19: 10 mm taller, knob 4 mm higher
N_RIBS, SWEEP = 36, 3.2
U = lambda *a: trimesh.boolean.union(list(a), engine='manifold')
D = lambda a, *b: trimesh.boolean.difference([a] + list(b), engine='manifold')
bx = lambda lo, hi: trimesh.creation.box(bounds=[lo, hi])
cyl = lambda r, p, q, n=96: cylinder(r, segment=[p, q], sections=n)
rr = lambda x0, x1, y0, y1, r: box(x0+r, y0+r, x1-r, y1-r).buffer(r, quad_segs=24)
def ex(poly, z0, z1):
    m = extrude_polygon(poly, z1-z0, engine='earcut'); m.apply_translation([0, 0, z0]); return m
def front(poly, y0, y1):
    """polygon in (x, z) -> solid between y0 and y1"""
    m = ex(poly, 0, y1-y0); v = m.vertices.copy(); m.vertices = np.c_[v[:, 0], y1 - v[:, 2], v[:, 1]]
    if m.volume < 0: m.invert()
    return m
pill = lambda hx, z0, z1, g=0: rr(-hx-g, hx+g, z0-g, z1+g, (z1-z0)/2+g-.001)

# ---- printed motor screws: the motor's two ear holes are 4 mm (user-measured), 31 mm between their edges, so 35 mm between centres ----
PITCH, TR, TD, TCLR, TH_DEEP = 1.4, 1.85, .55, .18, 4.2      # screw thread radius / depth, radial clearance, depth of the lid thread
def thread(z0, z1, grow=0.0, taper=0.0):
    """right-hand coarse thread along +z as one solid"""
    na, zz = 72, np.linspace(z0, z1, int((z1-z0)/.07)+2); a = np.arange(na)*2*math.pi/na; V = []
    for z in zz:
        t = (z/PITCH - a/(2*math.pi)) % 1; h = np.clip((.5-abs(t-.5)-.11)/.28, 0, 1)      # 0 root, 1 crest
        r = TR-TD+TD*h+grow - (max(0, z-(z1-taper))*.9 if taper else 0)
        V.append(np.c_[r*np.cos(a), r*np.sin(a), np.full(na, z)])
    m = len(zz); V = np.vstack(V+[[[0, 0, z0]], [[0, 0, z1]]]); i = np.arange(na); q = (i+1) % na; F = []
    for j in range(m-1): F += [np.c_[j*na+i, j*na+q, (j+1)*na+q], np.c_[j*na+i, (j+1)*na+q, (j+1)*na+i]]
    F += [np.c_[np.full(na, m*na), q, i], np.c_[np.full(na, m*na+1), (m-1)*na+i, (m-1)*na+q]]
    t = trimesh.Trimesh(V, np.vstack(F)); assert t.is_watertight and t.volume > 0; return t
def threaded_hole(x, y, z):      # opens downwards at height z
    h = U(thread(-.6, TH_DEEP, TCLR), trimesh.creation.revolve([[0, -.6], [2.75, -.6], [1.6, .55], [0, .55]], sections=72)); h.apply_translation([x, y, z]); return h
HEAD_R, HEAD_H = 2.8, 2.0
def screw():
    """ordinary slotted screw, printed standing on its head: head z=0..2, then 0.8 ear + 4 mm in the lid"""
    h = U(cyl(HEAD_R-.4, [0, 0, 0], [0, 0, .21], 72), cyl(HEAD_R-.2, [0, 0, .2], [0, 0, .41], 72), cyl(HEAD_R, [0, 0, .4], [0, 0, HEAD_H], 72))
    t = thread(-.5, 4.8, 0, .7); t.apply_translation([0, 0, HEAD_H])
    return D(U(h, t), bx([-5, -.55, -1], [5, .55, 1.1]))      # straight slot for a small flat screwdriver

# ---- wave shell ----
base = rr(-32, 32, -W, 32, 12.5); ring = base.exterior; n = 960
p = np.array([ring.interpolate((i+.5)/n, normalized=True).coords[0] for i in range(n)])
if Polygon(p).exterior.is_ccw is False: p = p[::-1]
t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; nrm = np.c_[t[:, 1], -t[:, 0]]
k0 = np.argmin(abs(p[:, 0]) + (p[:, 1] < 0)*99); s = (np.arange(n) - k0)/n      # s = 0 at the middle of the back
wt = np.clip((p[:, 1]+W-.2)/10, 0, 1); wt = wt*wt*(3-2*wt); side = np.sign(p[:, 0])*np.minimum(1, abs(p[:, 0])/14)
def amp(z):
    """rib height 0..1 at height z: full on the sides and back; on the front it fades to flat over 4 mm round the knob and the light bar"""
    x = p[:, 0]; dk = np.hypot(x, z-KZ) - 13.5; db = np.hypot(np.maximum(abs(x)-9.65, 0), z-11.85) - 6.35
    m = np.clip(np.minimum(dk, db)/4, 0, 1); return wt + (1-wt)*m*m*(3-2*m)
zs = np.unique(np.r_[0, .4, .8, np.linspace(.8, HC, 131)]); V = []
for z in zs:
    u = z/HC; e = u*u*(3-2*u)
    d = RIB*amp(z)*abs(np.sin(math.pi*(N_RIBS*s + SWEEP*e*side)))**.8 - .4*max(0, 1-z/.8)
    V.append(np.c_[p + nrm*d[:, None], np.full(n, z)])
V = np.vstack(V + [[[0, 0, 0]], [[0, 0, HC]]]); F = []; R = len(zs); b, c = R*n, R*n+1
for j in range(R-1):
    i = np.arange(n); q = (i+1) % n; a0, a1 = j*n, (j+1)*n
    F += [np.c_[a0+i, a0+q, a1+q], np.c_[a0+i, a1+q, a1+i]]
i = np.arange(n); q = (i+1) % n; F += [np.c_[np.full(n, b), q, i], np.c_[np.full(n, c), (R-1)*n+i, (R-1)*n+q]]
shell = trimesh.Trimesh(V, np.vstack(F)); assert shell.is_watertight and shell.volume > 0

def side_prism(poly, y0, y1):
    """polygon in (x, z) -> solid between y0 and y1"""
    m = ex(poly, 0, y1-y0); v = m.vertices.copy(); m.vertices = np.c_[v[:, 0], y0 + v[:, 2], v[:, 1]]
    if m.volume < 0: m.invert()
    return m

# ---- case ----
cav = rr(-CAV, CAV, -CAV, CAV, 10.6).intersection(box(-40, -W+FT, 40, 40))
FI = -W+2.8; FWD = 1.7; BX = -2.9; BZ = 4.9; XZ = 18.4; yi = CAV
case = D(shell, ex(cav, 2.4, HC+5), bx([-19, FI, 2.4], [19, -W+FT+.5, 16.6]), *[bx([-19, FI+.4*(k+1), 16.5+.4*k], [19, -W+FT+.5, 17.0+.4*k]) for k in range(8)])
add = [bx([x, y-.01, 2], [x+4, y+4, BZ]) for x, y in ((BX-15.5, FI), (BX+11.5, FI), (BX-15.5, FI+31.2-FWD), (BX+11.5, FI+31.2-FWD))]
add += [bx([x, FI+24-FWD, 2], [x+1.6, FI+35.4-FWD, BZ+2.4]) for x in (BX-17.35, BX+15.75)] + [bx([BX-15.5, FI+35.4-FWD, 2], [BX-9.5, FI+37-FWD, BZ+2.4])]
add += [bx([-5.5, yi-23, 2], [5.5, yi+.5, XZ]), bx([-5.5, yi-23.2, 2], [5.5, yi-21.2, XZ+2])]
# potentiometer: two raised pads inside the front wall. The pot body rests on them, 7 mm behind the front face, so 8 mm of its 15 mm shaft
# comes out (0.7 mm between knob and case) and the thread ends 0.5 mm inside. The nut still goes on from the front, in the round recess.
PAD = 1.0; add += [bx([-9, -W+FT-.01, KZ+sd*4.6], [9, -W+FT+PAD, KZ+sd*9.5]) if sd > 0 else bx([-9, -W+FT-.01, KZ-9.5], [9, -W+FT+PAD, KZ-4.6]) for sd in (1, -1)]
case = U(case, *add); Y0 = -W-4
cut = [bx([BX-15.9, FI-FWD-.05, BZ-.2], [BX+15.9, FI+.5, BZ+1.9]), bx([-9.7, FI-FWD-.05, BZ+1.8], [9.7, FI+.5, 7.6]), front(pill(14, 7.5, 16.2), Y0, FI+.6), front(pill(15, 6.5, 17.2), Y0, -W+1.2),
       cyl(9.2, [0, Y0, KZ], [0, -W+3.4, KZ]), cyl(3.65, [0, Y0, KZ], [0, -W+11, KZ])]
for x, z in ((7.8, 0), (-7.8, 0), (0, 7.8), (0, -7.8)):
    a, b_ = (1.0, 1.8) if x else (1.8, 1.0); cut.append(bx([x-a, -W+3, KZ+z-b_], [x+a, -W+FT+PAD+.5, KZ+z+b_]))
cut += [bx([-7, yi-14, 12], [7, yi-10, 14.5]), bx([-5, yi-1, XZ+.6], [5, W+4, XZ+5.2]), bx([-7, yi+1.5, XZ-1.4], [7, W+4, XZ+7.2])]
cut += [bx([-11+5*k, yi-2, 40], [-9+5*k, W+4, 58]) for k in range(5)]
# lid lock: a pocket in each side wall for the hook on the lid's spring tab
LKY, LX = 5.0, CAV-.2
cut += [side_prism(Polygon([(sd*(CAV-.1), HC-12.8), (sd*(CAV+1.0), HC-12.8), (sd*(CAV+1.0), HC-11.4), (sd*CAV, HC-10.4), (sd*(CAV-.1), HC-10.4)]), -LKY-.7, LKY+.7) for sd in (1, -1)]
case = D(case, *cut)

# ---- lid ----
lo = base.buffer(RIB, quad_segs=24); steps = 7
lid = U(ex(lo, HC, HL-1.4), *[ex(lo.buffer(-.2*(k+1)), HL-1.4+.2*k-.01, HL-1.4+.2*(k+1)) for k in range(steps)])
lip = cav.buffer(-.2); gaps = unary_union([box(sd*26 if sd > 0 else -31, -LKY-1.2, 31 if sd > 0 else -26, LKY+1.2) for sd in (1, -1)])
lid = U(lid, *[ex(g, HC-4, HC+.5) for g in lip.difference(lip.buffer(-1.6)).difference(gaps).geoms])
# spring tabs, one each side: 1.2 mm thick, 14 mm long, with a 0.8 mm hook that clicks into the pocket in the case wall (0.6 mm of bite); pull the lid up firmly to open
def tab(sd):
    xo, xi, z0 = LX, LX-1.2, HC-14
    P = [(xo, HC+.3), (xi-1.5, HC+.3), (xi-1.5, HC), (xi, HC-1.5), (xi, z0+.5), (xi+.4, z0), (xo, z0), (xo, HC-12.8), (xo+.8, HC-11.7), (xo+.8, HC-11.2), (xo, HC-10.4)]
    return side_prism(Polygon([(sd*x, z) for x, z in P]), -LKY, LKY)
lid = U(lid, tab(1), tab(-1))
lid = D(lid, bx([-15, 18, HC-5], [15, 32, HC]), cyl(8.2, [0, 0, HC-1], [0, 0, HL+2]), *[threaded_hole(x, 8, HC) for x in (-17.5, 17.5)])

# ---- light bar, as printed: front face on the bed, y = case height + 60, z = depth ----
OUTB = .8; py = lambda hx, z0, z1, g=0: translate(pill(hx, z0, z1, g), 0, 60)
bar = U(*[ex(py(14.85, 6.65, 17.05, -.8+.2*k), .2*k, .2*k+.21) for k in range(4)], ex(py(14.85, 6.65, 17.05), .8, OUTB+1.1),
        ex(py(13.85, 7.65, 16.05), OUTB+1, OUTB+3.5), ex(py(13.85, 7.65, 16.05).intersection(box(-9.6, 75.15, 9.6, 90)), OUTB+3.4, OUTB+9.6))
FACE = .8      # hollow: thin front window, 0.9 mm side walls, open at the back; the shelf sits above the upward-pointing LEDs
bar = D(bar, ex(py(13.85, 7.65, 16.05, -.9), FACE, OUTB+12))

# ---- ribbed knob, 24 mm, printed face down; flat face; the marker dot is stuck on top at any angle ----
# user-measured shaft: 5.5 mm diameter, 15 mm out of the pot (6.5 thread + 8.5 turning splined part), 1.6 mm slot across the tip
KR, KH, SLOT = 12.0, 10.5, 1.6
TIP = KH - 7.3                                     # shaft tip rests here, 7.3 mm in from the back of the knob
rib = lambda r: Polygon([((r-1.2+1.2*abs(math.cos(8*a)))*math.cos(a), (r-1.2+1.2*abs(math.cos(8*a)))*math.sin(a)) for a in np.linspace(0, 2*math.pi, 480, endpoint=False)])
def knob(shaft, dimple):
    """keyed bore for a splined shaft; dimple on the back marks the 6 mm spare"""
    r = (shaft+.18)/2; c = lambda q: Point(0, 0).buffer(q, quad_segs=32)
    b = U(*[ex(rib(KR-1.2+.2*k), .2*k, .2*k+.21) for k in range(6)], ex(rib(KR), 1.2, KH))
    b = D(b, ex(c(r), TIP, KH+1), ex(c(r+.5), KH-1.7, KH+1), ex(c(4.2), KH-1.2, KH+1), *([cyl(1.1, [0, 7.6, KH-.8], [0, 7.6, KH+1], 32)] if dimple else []))
    return U(b, bx([-r-.4, -SLOT/2+.12, TIP-.5], [r+.4, SLOT/2-.12, TIP+2.8]))
k1, k2 = knob(5.5, False), knob(6.0, True); k1.apply_translation([80, 0, 0]); k2.apply_translation([115, 0, 0])
# ---- optional knob styles (Dec 19, user's reference photo: a drum with wide round-topped flutes and a plain face). Same keyed 5.5 mm bore, no marker on the face.
# Dimples on the back tell them apart: 2 = fluted, 3 = fine flutes, 4 = ten-sided; the 6 mm ones have one more dimple on the opposite side. Printed face down like the others.
def knob_style(kind, h, dimples, x, shaft=5.5):
    r = (shaft+.18)/2; tip = h - 7.3; c = lambda q, n=48: Point(0, 0).buffer(q, quad_segs=n)
    if kind == 'ten':
        out = lambda q: Polygon([(q*math.cos(math.radians(36*i)), q*math.sin(math.radians(36*i))) for i in range(10)]).buffer(-1.6).buffer(1.6, quad_segs=16)
        b = U(*[ex(out(12.5-1.0+.2*k), .2*k, .2*k+.21) for k in range(5)], ex(out(12.5), 1.0, h))
    else:
        n, rc, deep, z0 = (12, 4.5, 1.1, 3.2) if kind == 'flute' else (20, 2.6, .8, 2.4)      # flutes, cutter radius, depth, where the flute starts above the face
        b = U(*[ex(c(KR-1.2+.2*k), .2*k, .2*k+.21) for k in range(6)], ex(c(KR), 1.2, h))
        d = KR + rc - deep; zc = z0 + math.sqrt(rc*rc - (d-KR)**2)                             # the ball end gives each flute its round top
        for i in range(n):
            t = 2*math.pi*(i+.5)/n; q = [d*math.cos(t), d*math.sin(t)]
            b = D(b, U(cyl(rc, q+[zc], q+[h+1], 64), trimesh.creation.icosphere(subdivisions=3, radius=rc).apply_translation(q+[zc])))
    dm = [cyl(1.0, [7.6*math.sin(math.radians(a)), 7.6*math.cos(math.radians(a)), h-.8], [7.6*math.sin(math.radians(a)), 7.6*math.cos(math.radians(a)), h+1], 32) for a in [(k-(dimples-1)/2)*24 for k in range(dimples)] + ([180] if shaft == 6.0 else [])]      # 6 mm: one more dimple on the opposite side
    b = D(b, ex(c(r, 32), tip, h+1), ex(c(r+.5, 32), h-1.7, h+1), ex(c(4.2, 32), h-1.2, h+1), *dm)
    b = U(b, bx([-r-.4, -SLOT/2+.12, tip-.5], [r+.4, SLOT/2-.12, tip+2.8])); b.apply_translation([x, -40 if shaft == 5.5 else -80, 0]); return b
styles = {'Knob fluted': knob_style('flute', 14.0, 2, 80), 'Knob fine flutes': knob_style('fine', 12.0, 3, 115), 'Knob ten-sided': knob_style('ten', 10.5, 4, 150),
          'Knob fluted 6 mm': knob_style('flute', 14.0, 2, 80, 6.0), 'Knob fine flutes 6 mm': knob_style('fine', 12.0, 3, 115, 6.0), 'Knob ten-sided 6 mm': knob_style('ten', 10.5, 4, 150, 6.0)}
def dot(x):
    m = U(ex(Point(0, 0).buffer(1.6, quad_segs=24), 0, .8), ex(Point(0, 0).buffer(1.35, quad_segs=24), .79, 1.0)); m.apply_translation([x, 40, 0]); return m
screws = {}
for k in range(6):
    m = screw(); m.apply_translation([80+9*k, 60, 0]); screws['Motor screw %d' % (k+1)] = m
# ---- slide-on jacket, a full ring in two halves: the front (petal panel round the knob) slides on from the front, the back drops down from above;
# they hook together in the middle of each side ----
JT, JS, JH, DIP, LOW, RND, RH = 3.8, 4.2, HC-.2, 2.0, KZ+10.8, 1.3, 12.7      # stand-off from the case outline at the front / sides, top, rib depth inside, lower edge, edge rounding, knob hole
def ribs_at(z):
    u = np.clip(z/HC, 0, 1); e = u*u*(3-2*u); return RIB*amp(z)*abs(np.sin(math.pi*(N_RIBS*s + SWEEP*e*side)))**.8
_rz = np.linspace(0, HC, 276); _raw = np.array([ribs_at(z) for z in _rz]); _zi = lambda z: int(round(np.clip(z, 0, HC)/HC*275))
_env = np.maximum.accumulate(_raw[::-1], axis=0)[::-1]      # back half: every rib a point meets on its way down
def _slide(d):
    """front half: every rib a point meets on its way back; the short arms may click .6 mm into the last grooves"""
    o = d.copy(); X = abs(p[:, 0])+abs(nrm[:, 0])*d
    for sd in (-1, 1):
        i = np.where((np.sign(p[:, 0]) == sd) & (abs(nrm[:, 0]) > .15) & (p[:, 1] < 12))[0]; i = i[np.argsort(p[i, 1])]
        o[i] = np.maximum(d[i], (np.maximum.accumulate(X[i])-.6*np.clip((p[i, 1]+20)/22, 0, 1)**2-abs(p[i, 0]))/abs(nrm[i, 0]))
    return o
def skin(d):
    """closed solid over the case outline from a list of (height, offset)"""
    V = np.vstack([np.c_[p + nrm*np.broadcast_to(o, n)[:, None], np.full(n, z)] for z, o in d]+[[[0, 0, d[0][0]]], [[0, 0, d[-1][0]]]]); R = len(d); i = np.arange(n); q = (i+1) % n; F = []
    for j in range(R-1): F += [np.c_[j*n+i, j*n+q, (j+1)*n+q], np.c_[j*n+i, (j+1)*n+q, (j+1)*n+i]]
    F += [np.c_[np.full(n, R*n), q, i], np.c_[np.full(n, R*n+1), (R-1)*n+i, (R-1)*n+q]]
    t = trimesh.Trimesh(V, np.vstack(F)); assert t.is_watertight and t.volume > 0; return t
inner = lambda f: skin([(z, np.maximum(f(z), (RIB-DIP)*wt) + .1 + .12*wt) for z in np.linspace(-1, JH+1, 222)])
ease = lambda r, g: max(0, r*(1-.0603)-math.sqrt(r*r-g*g))      # rounding that meets the flat face at 20 degrees, so the face stays truly flat
def outer(lo):
    o = []
    for z in np.linspace(lo, JH, int((JH-lo)/.1)+1):
        g, g2 = np.clip(RND-(z-LOW), 0, RND) if lo == LOW else 0, max(0, z-(JH-1.55))      # rounded edges; the top starts at 45 degrees because it is on the bed when printed
        o.append((z, JT+(JS-JT)*wt-ease(RND, g)*(1-.4*wt)-ease(2.2, g2)*(1-.4*wt)))
    return skin(o)
YF = -W-JT
# panel: an even ring of 16 petals round the plain knob hole, flowing into the band with soft corners; one smooth rounding on every front edge
def petals(r, a, dip):
    """16 petals that just cover the old tick marks; the bottom two are up to `dip` shorter, to stay clear of the light bar"""
    P = []
    for q in np.linspace(0, 2*math.pi, 960, endpoint=False):
        w = float(np.clip((27-abs(math.degrees(q)-180))/15, 0, 1)); k = r-a+a*abs(math.sin(8*q))-dip*w*w*(3-2*w); P.append((k*math.sin(q), KZ+k*math.cos(q)))
    return Polygon(P)
hole = lambda r: Point(0, KZ).buffer(r, quad_segs=64); band = rr(-40, 40, LOW, 90, 6); XF = 19.2      # the case front is flat out to here
bib = unary_union([hole(17.2).intersection(box(-30, KZ-6, 30, 90)), band]).buffer(2.6, quad_segs=24).buffer(-2.6, quad_segs=24).union(petals(18.8, .8, .95)).buffer(.5, quad_segs=24).buffer(-.8, quad_segs=24).buffer(.3, quad_segs=24)
def rounded(poly, hr, y0, y1, r, rh):
    """outline in (x, z) with a round hole, as a solid whose front edges (y0) are rounded; every level uses the same evenly spaced points, so the surface is smooth"""
    from trimesh.creation import triangulate_polygon
    e = Polygon(poly.exterior).exterior; m = int(e.length/.14); C = np.array([e.interpolate((i+.5)/m, normalized=True).coords[0] for i in range(m)])
    if not Polygon(C).exterior.is_ccw: C = C[::-1]
    C = C + np.random.default_rng(1).normal(0, 2e-6, C.shape)      # earcut drops points that lie exactly on a line, which would leave cracks
    t = sum(np.roll(C, -k, 0)-np.roll(C, k, 0) for k in (1, 2, 3)); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.c_[-t[:, 1], t[:, 0]]      # inwards
    a = np.linspace(0, 2*math.pi, 360, endpoint=False); H = np.c_[np.cos(a), np.sin(a)]; qs = np.radians(np.linspace(0, 70, 11))
    lev = lambda r: [(y1, 0.)]+[(y0+r*(math.sin(qs[-1])-math.sin(q)), r*(1-math.cos(q))) for q in qs]; lv = lev(r); V, F, o = [], [], 0
    for lv, f in ((lev(r), lambda i: C+N*i), (lev(rh), lambda i: [0, KZ]+H*(hr+i))):
        n_ = len(f(0)); j = np.arange(n_); q = (j+1) % n_
        for k, (y, i) in enumerate(lv):
            c = f(i); V.append(np.c_[c[:, 0], np.full(n_, y), c[:, 1]])
            if k: u, w = o+(k-1)*n_, o+k*n_; F += [np.c_[u+j, u+q, w+q], np.c_[u+j, w+q, w+j]]
        o += n_*len(lv)
    V = np.vstack(V); L = len(lv); nc = len(C)
    for k in (0, L-1):      # flat back and front
        i0 = np.arange(k*nc, (k+1)*nc); i1 = np.arange(L*nc+k*360, L*nc+(k+1)*360); v, f = triangulate_polygon(Polygon(V[i0][:, [0, 2]], [V[i1][:, [0, 2]]]), engine='earcut')
        ids = np.r_[i0, i1]; from scipy.spatial import cKDTree as T; F.append(ids[T(V[ids][:, [0, 2]]).query(v)[1]][f])
    m_ = trimesh.Trimesh(V, np.vstack(F), process=False); m_.update_faces(m_.nondegenerate_faces()); trimesh.repair.fix_normals(m_)
    assert m_.is_watertight and m_.volume > 0, 'panel not closed'; return m_
_zz = np.linspace(JH-1.55, JH, 17); _top = Polygon([(-30, 0), (YF-.004, 0)]+[(YF-.004+ease(2.2, z-JH+1.55), z) for z in _zz]+[(-30, JH)])      # same top edge as the band
_prof = extrude_polygon(_top, 2*XF, engine='earcut'); _prof.vertices = np.c_[_prof.vertices[:, 2]-XF, _prof.vertices[:, 0], _prof.vertices[:, 1]]; _prof.invert() if _prof.volume < 0 else 0
bib_o = bib; bib = bib.difference(hole(RH))
sheet = trimesh.boolean.intersection([rounded(bib_o, RH, YF, -W+1.5, RND, .6), _prof], engine='manifold')
ringf = D(U(D(outer(LOW), bx([-XF+.01, -60, 0], [XF-.01, 0, 90])), sheet), inner(lambda z: _slide(_raw[_zi(z)])))
ringb = D(outer(LOW), inner(lambda z: _env[_zi(z)]))
# hook joint, seen from the side: the back half has a tooth that drops into a slot in the front half; V-shaped slot sides stop either half springing outwards
YJ, TW, PW, ZB, ZP = 0.0, 5.0, 4.0, HC-5.6, HC-3.0; XV = 32+(RIB+JS)/2+.1      # middle, tooth and post widths, slot floor, top of the post, middle of the wall
def joint(g):
    """the space that belongs to the back half, shrunk by g"""
    o = [bx([-60, YJ+TW/2+PW+g, 0], [60, 60, 90])]
    for sd in (-1, 1):
        a, b_ = YJ-TW/2+g, YJ+TW/2-g
        o.append(ex(Polygon([(sd*28, a+.4), (sd*(XV-.6), a+.3), (sd*XV, a-.15), (sd*(XV+.6), a+.3), (sd*40, a+.4), (sd*40, b_-.4), (sd*(XV+.6), b_-.3), (sd*XV, b_+.15), (sd*(XV-.6), b_-.3), (sd*28, b_-.4)]), ZB+g, 90))
        o.append(bx([min(sd*28, sd*40), YJ, ZP+g], [max(sd*28, sd*40), YJ+TW/2+PW+g+.5, 90]))
    return U(*o)
jfront = D(ringf, joint(-.06)); jback = trimesh.boolean.intersection([ringb, joint(.06)], engine='manifold')
# ---- optional legend base (Dec 20, user's request): a flat tray the case stands in. A low rim follows the ribs so the case drops into place;
# the floor under the case carries a raised cheat sheet for the knob, the signals and stock mode. Lift the Kebabstick off to read it.
LEGEND = [('KNOB', 1), ('TURN = SPEED', 0), ('HOLD AT 0 FOR 5 S = STOCK MODE', 0),
          ('SIGNAL', 1), ('1 TWITCH, 1 SWEEP = STOCK ON', 0), ('1 SHAKE, 1 BLINK = NO WI-FI', 0), ('2 SHAKES, 2 BLINKS = MARKET SHUT', 0),
          ('STOCK PRICE', 1), ('UP = MOTOR CLOCKWISE', 0), ('DOWN = MOTOR ANTICLOCKWISE', 0), ('BIG MOVE = FASTER', 0)]
PREVIEW = {}
ART = [('knob', 'SPEED', 0), ('zero', '0 FOR 5 S = STOCK', 0), ('go', 'STOCK MODE ON', 1), ('shake', 'NO WI-FI', 0), ('shake2', 'MARKET SHUT', 0),
       ('cw', 'PRICE UP', 1), ('ccw', 'PRICE DOWN', 0), ('fast', 'BIG MOVE = FASTER', 0)]      # line-art option: picture, words, new group
def icon(kind):
    """0.8 mm line drawings, about 11 x 5 mm, centred on (0, 0)"""
    ln = lambda pts, w=.8: LineString(pts).buffer(w/2, quad_segs=8)
    def head(tip, ang, sz=1.9):
        a = math.radians(ang); f = lambda d, r: (tip[0]+r*math.cos(a+math.radians(d)), tip[1]+r*math.sin(a+math.radians(d)))
        return Polygon([f(0, sz*.55), f(140, sz), f(-140, sz)])
    def arc(c, r, a0, a1):
        pts = [(c[0]+r*math.cos(math.radians(a)), c[1]+r*math.sin(math.radians(a))) for a in np.linspace(a0, a1, 40)]
        return unary_union([ln(pts), head(pts[-1], a1 + (90 if a1 > a0 else -90), 2.1)])
    ring = lambda c, r: Point(c).buffer(r, quad_segs=24).difference(Point(c).buffer(r-.8, quad_segs=24))
    arrow = lambda x0, x1, y, both=False: unary_union([ln([(x0+(1 if both else 0), y), (x1-1, y)]), head((x1, y), 0)] + ([head((x0, y), 180)] if both else []))
    if kind == 'knob':   return unary_union([ring((-2.5, 0), 2.6), ln([(-2.5, 0), (-1.4, 1.4)]), arc((-2.5, 0), 4.3, 38, -30)])
    if kind == 'zero':   return unary_union([ring((-2.5, 0), 2.6), ln([(-2.5, 0), (-3.8, -1.3)]), ln([(1.6, -2.2), (1.6, 2.2)]), ln([(3.4, -2.2), (3.4, 2.2)])])      # knob at zero, and a pause sign for the wait
    if kind == 'go':     return arrow(-5, 5, 0)
    if kind == 'shake':  return arrow(-5, 5, 0, True)
    if kind == 'shake2': return unary_union([arrow(-5, 5, 1.7, True), arrow(-5, 5, -1.7, True)])
    if kind == 'cw':     return arc((0, 0), 2.5, 200, -80)
    if kind == 'ccw':    return arc((0, 0), 2.5, -20, 260)
    return unary_union([ln([(x-1.6, 2.2), (x+1.2, 0), (x-1.6, -2.2)]) for x in (-2.2, 1.2, 4.6)])
def legend_base(x0, y0, flat_front=False, art=False):
    """returns (tray, text). The text is its own part so it can print in a second colour. flat_front = the first case, which had no ribs on the front"""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from shapely.affinity import scale as sc
    fp = FontProperties(fname='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')
    edge = lambda t: TextPath((0, 0), t + '|', size=10, prop=fp).vertices[:, 0].max(); adv = {}; TRACK = .6      # extra space after every letter, in tenths of the font size, so bold letters do not merge when printed
    def word(t):                 # set letter by letter
        g = []; x = 0.0
        for ch in t:
            for loop in TextPath((x, 0), ch, size=10, prop=fp).to_polygons(closed_only=True):
                if len(loop) > 3: g.append(Polygon(loop).buffer(0))
            if ch not in adv: adv[ch] = edge(ch) - edge('')
            x += adv[ch] + TRACK
        o = Polygon()
        for q in g: o = o.symmetric_difference(q)
        return o
    capH = word('H').bounds[3]; rows = [(word(t), h) for t, h in LEGEND]
    if art:      # pictures down the left, a few words beside each
        k = 3.6/capH; PITCH, GAP = 6.5, 3.0; out = []; y = (PITCH*(len(ART)-1) + GAP*sum(h for *_, h in ART))/2 - .5
        for kind, t, gap in ART:
            if gap: out.append(box(-27.5, y + (PITCH-GAP)/2 - .3, 27.5, y + (PITCH-GAP)/2 + .3))
            y -= GAP if gap else 0
            out += [translate(icon(kind), -21.5, y), translate(sc(word(t), k, k, origin=(0, 0)), -13, y - 1.8)]; y -= PITCH
        rows = []
    CAP, PITCH, WIDE, GAP, BOLD = 3.6, 4.8, 55.6, 2.2, .06      # BOLD = every stroke thickened by twice this, so thin strokes get two full passes of a 0.4 mm nozzle      # GAP = extra space above the second and third headings
    k = min(CAP/capH, (WIDE+2.6)/max([g.bounds[2] for g, _ in rows] + [1])); out = out if art else []; top = (PITCH*(len(rows)-1) + GAP*(sum(h for _, h in rows)-1))/2 - .5 - CAP/2; y = top + GAP      # the long lines are in the middle, away from the round corners, so they may run 2.6 mm further right
    for i, (g, head) in enumerate(rows):
        y -= GAP if head else 0
        g = translate(sc(g, k, k, origin=(0, 0)), -WIDE/2, y); out.append(g)
        if head: out.append(box(g.bounds[2]+1.6, y + 1.0, WIDE/2, y + 1.6))      # a rule from the heading to the right edge
        y -= PITCH
    thin = unary_union(out); text = thin.buffer(BOLD, quad_segs=4)
    holes = lambda g: sum(len(q.interiors) for q in (g.geoms if hasattr(g, 'geoms') else [g]))
    print('legend: cap height %.2f mm, letters %d -> %d pieces, holes %d -> %d' % (capH*k, len(thin.geoms), len(text.geoms), holes(thin), holes(text)))
    assert holes(text) == holes(thin), 'bold closed up a letter'
    foot = Polygon(p + nrm*(RIB*(wt if flat_front else amp(.8))*abs(np.sin(math.pi*N_RIBS*s))**.8)[:, None]).buffer(.35, quad_segs=8)                  # the case outline just above its bottom edge, plus clearance
    assert text.within(Polygon(p).buffer(-.8)), 'legend text too close to the rim'
    PREVIEW[(flat_front, art)] = text
    outer = base.buffer(RIB+.35+2.4, quad_segs=32); FL, RIM, TXT = 1.6, 1.4, .48
    if flat_front: outer = outer.intersection(box(-60, -W-2.75, 60, 60)).buffer(-6).buffer(6, quad_segs=32)      # same rim width at the flat front
    m = U(ex(outer.buffer(-.4), 0, .21), ex(outer.buffer(-.2), .2, .41), ex(outer, .4, FL),
          *[ex(g, FL-.01, FL+RIM-.4) for g in [outer.difference(foot)]], ex(outer.buffer(-.2).difference(foot), FL+RIM-.41, FL+RIM-.2), ex(outer.buffer(-.4).difference(foot), FL+RIM-.21, FL+RIM))
    tx = trimesh.util.concatenate([ex(g, FL, FL+TXT) for g in (text.geoms if hasattr(text, 'geoms') else [text])])
    m.apply_translation([x0, y0, 0]); tx.apply_translation([x0, y0, 0]); return m, tx
legend, legend_t = legend_base(0, -130); legend_f, legend_ft = legend_base(90, -130, True); legend_base(0, 0, False, True)      # the last call only makes the line-art preview
parts = {'Case': case, 'Lid': lid, 'Light bar': bar, 'Knob 5.5 mm': k1, 'Knob 6 mm spare': k2, **screws, 'Marker dot': dot(80), 'Marker dot spare 1': dot(88), 'Marker dot spare 2': dot(96), 'Jacket front': jfront, 'Jacket back': jback, **styles, 'Legend base': legend, 'Legend text': legend_t, 'Legend base flat front': legend_f, 'Legend text flat front': legend_ft}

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
if __name__ == '__main__':
    for nm, m in parts.items():
        m.merge_vertices(); k = len(m.split(only_watertight=False))
        print('ok ' if m.is_watertight and (k == 1 or nm.startswith('Legend text')) and m.volume > 0 else 'BAD', nm, 'pieces', k, 'cm3', round(m.volume/1000, 2), 'tris', len(m.faces), m.bounds.round(2).tolist())
    write3mf(sys.argv[1], parts)
