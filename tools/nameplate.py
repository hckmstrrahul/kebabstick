"""Nameplate options as real-size outlines (mm). usage: nameplate.py docs/nameplates.json [font id, OUT.3mf]   (needs numpy, shapely 2, fonttools)
ink = raised silver lettering and outline, plate = green base. Everything is centred on 0,0."""
import sys, json, math, numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, transform
from shapely.affinity import translate, rotate, scale
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
SUP = '/System/Library/Fonts/Supplemental/'
NAME, DATE, DEV = 'KEBABSTICK', 'NOV–DEC 2026', 'RCB × SHREYA'
def font(f, style):
    for d in (SUP, '/System/Library/Fonts/'):
        try: c = TTCollection(d+f).fonts if f.endswith('ttc') else [TTFont(d+f)]
        except FileNotFoundError: continue
        for t in c:
            if t['name'].getDebugName(2) == style or t['name'].getDebugName(4) == style or t['name'].getDebugName(17) == style: return t
        raise SystemExit('styles in %s: %s' % (f, [(t['name'].getDebugName(4), t['name'].getDebugName(17)) for t in c]))
def outline(t, ch):
    gs, g = t.getGlyphSet(), t.getBestCmap()[ord(ch)]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen); L, cur = [], []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'curveTo':
            p = [cur[-1], *a]; u = np.linspace(0, 1, 13)[1:, None]; P = [np.array(q) for q in p]
            cur += [tuple(x) for x in (1-u)**3*P[0]+3*u*(1-u)**2*P[1]+3*u*u*(1-u)*P[2]+u**3*P[3]]
        elif op == 'qCurveTo':
            q = list(a)
            for i in range(len(q)-1):
                e = q[i+1] if i == len(q)-2 else ((q[i][0]+q[i+1][0])/2, (q[i][1]+q[i+1][1])/2); s = cur[-1]
                for u in np.linspace(0, 1, 9)[1:]: cur.append(tuple((1-u)**2*s[k]+2*u*(1-u)*q[i][k]+u*u*e[k] for k in (0, 1)))
        elif op in ('closePath', 'endPath') and len(cur) > 2: L.append(cur); cur = []
    r = Polygon()
    for c in sorted((Polygon(c).buffer(0) for c in L), key=lambda p: -p.area): r = r.symmetric_difference(c)
    return r, gs[g].width
def glyphs(txt, t, cap, track=0, bold=0):
    """list of (shape with its middle at x=0, centre x); text centred on 0, baseline y=0"""
    H = outline(t, 'H')[0].bounds[3]; k = cap/H; x = 0; o = []
    for ch in txt:
        g, w = outline(t, ch) if ch != ' ' else (Polygon(), outline(t, 'n')[1]*.42); w = w*k+track
        o.append((translate(scale(g, k, k, origin=(0, 0)), -(w-track)/2, 0).buffer(bold), x+(w-track)/2)); x += w
    return [(g, c-(x-track)/2) for g, c in o], x-track
def straight(*a, **k):
    g, w = glyphs(*a, **k); return unary_union([translate(s, c, 0) for s, c in g])
def fit(txt, t, cap, width, **k):
    g = straight(txt, t, cap, **k); b = g.bounds; return scale(translate(g, -(b[0]+b[2])/2, 0), width/(b[2]-b[0]), 1, origin=(0, 0))
def arched(txt, t, cap, r, y, top=True, **k):
    """text along a circle of radius r; its baseline crosses x=0 at height y"""
    g, w = glyphs(txt, t, cap, **k); o = []
    for s, c in g:
        a = c/r
        o.append(translate(rotate(s, -math.degrees(a) if top else math.degrees(a), origin=(0, 0)), r*math.sin(a), y-r*(1-math.cos(a)) if top else y+r*(1-math.cos(a))))
    return unary_union(o)
def even(txt, t, cap, r, y, width, top=True, gap=.36, word=.95, bold=.02):
    """small curved line set to an exact width: equal gaps between letters, letters only narrowed if they must be"""
    W = txt.split(' '); k = cap/outline(t, 'H')[0].bounds[3]; G = [[scale(outline(t, c)[0], k, k, origin=(0, 0)).buffer(.07 if c == '×' else 0) for c in w] for w in W]; wd = lambda g: g.bounds[2]-g.bounds[0]
    n = sum(len(w)-1 for w in W); tot = sum(wd(g) for w in G for g in w); sx = min(1, (width-n*gap-(len(W)-1)*word)/tot); gp = (width-tot*sx-(len(W)-1)*word)/(n+(len(W)-1)*.6)
    word += gp*.6 if sx == 1 else 0; gp = gp if sx == 1 else gap; x = -(tot*sx+n*gp+(len(W)-1)*word-.3*('YA' in txt))/2; o = []; print('  ', txt, 'letter width x%.2f, gap %.2f' % (sx, gp))
    for w, ws in zip(G, W):
        for i, g in enumerate(w):
            if ws[i-1:i+1] == 'YA': x -= .3          # these two lean away from each other
            b = wd(g)*sx; a = (x+b/2)/r; g = scale(translate(g, -(g.bounds[0]+g.bounds[2])/2, 0), sx, 1, origin=(0, 0)).buffer(bold)
            o.append(translate(rotate(g, -math.degrees(a) if top else math.degrees(a), origin=(0, 0)), r*math.sin(a), y-r*(1-math.cos(a)) if top else y+r*(1-math.cos(a)))); x += b+gp
        x += word-gp
    return unary_union(o)
def warp(g, f): return transform(lambda x, y: (x, np.asarray(y)+f(np.asarray(x))), g.segmentize(.15)).buffer(0)
line = lambda p, w=.55: LineString(p).buffer(w/2)
ring = lambda p, w=.55: p.buffer(w/2, join_style=1).difference(p.buffer(-w/2, join_style=1))
arc = lambda r, y, x0, x1, top=True, w=.5: line([(x, y-(r-math.sqrt(r*r-x*x)) if top else y+(r-math.sqrt(r*r-x*x))) for x in np.linspace(x0, x1, 80)], w)
turn = lambda g: rotate(g, 180, origin=(0, 0))
def scroll(x, y, L, flip=1, w=.5, curl=1.75, sq=.72):
    s = np.linspace(-1, 1, 240); h = curl*math.pi*np.abs(s)**2.3; hx = np.cumsum(np.cos(h)); hy = np.cumsum(np.sin(h)*np.sign(s)*0+np.sin(h))
    p = np.c_[hx-hx.mean(), (hy-hy[120])*1.0]; p *= L/np.ptp(p[:, 0]); p[:, 1] = (p[:, 1]-(p[:, 1].max()+p[:, 1].min())/2)*sq; return line(p*[1, flip]+[x, y], w)
def curls(x, y, cx=1.85, cy=.2, r=.74, w=.45):
    """S-shaped flourish with an open curl at each end"""
    q = np.radians(np.linspace(-90, 175, 60)); c = np.c_[cx+r*np.cos(q), cy+r*np.sin(q)]; u = np.linspace(0, 1, 40)[:, None]
    a, b = -c[0], c[0]; m = np.array([1.9, 0]); s = (1-u)**3*a+3*u*(1-u)**2*(a+m)+3*u*u*(1-u)*(b-m)+u**3*b
    return line(np.r_[-c[::-1], s, c]+[x, y], w)
def diamond(x, y, r): return Polygon([(x-r, y), (x, y+r), (x+r, y), (x, y-r)])
def finish(ink, body, lip=.5, rim=.7, gap=1.0, smooth=4):
    """offset border: the plate follows the artwork, with a silver line just inside its edge"""
    p = body.buffer(smooth, quad_segs=24).buffer(gap+rim+lip-smooth, quad_segs=24); p = Polygon(p.exterior) if p.geom_type == 'Polygon' else Polygon(p.convex_hull.exterior)
    return unary_union([ink, p.buffer(-lip).difference(p.buffer(-lip-rim))]), p
slab, sans = font('Rockwell.ttc', 'Bold'), font('DIN Alternate Bold.ttf', 'Bold')
cop = font('Copperplate.ttc', 'Bold')

def caps(txt, t, cap, width, gap=.42, word=1.3, bold=.02):
    """all caps set to an exact width with even gaps, so letters never touch; middle of the letters at y=0. The x is drawn, not a glyph"""
    G = []
    for ch in txt.replace(' ', ''):
        if ch == '×': a = cap*.21; G.append((unary_union([line([(-a, -a), (a, a)], .66), line([(-a, a), (a, -a)], .66)]), 1)); continue
        g = outline(t, ch)[0]; k = cap/outline(t, 'H')[0].bounds[3]; G.append((translate(scale(g, k, k, origin=(0, 0)), 0, -cap/2), 0))
    gaps = [word if G[i][1] or G[i+1][1] else gap-(.3 if txt.replace(' ', '')[i:i+2] == 'YA' else 0) for i in range(len(G)-1)]; wd = lambda g: g.bounds[2]-g.bounds[0]
    sx = (width-sum(gaps)-sum(wd(g) for g, x in G if x))/sum(wd(g) for g, x in G if not x); x = -width/2; o = []
    for i, (g, isx) in enumerate(G):
        if not isx: g = scale(g, sx, 1, origin=(0, 0)).buffer(bold)
        o.append(translate(g, x-g.bounds[0], 0)); x += wd(g)+(gaps[i] if i < len(gaps) else 0)
    return unary_union(o)
WIDE = 32.0      # finished width, mm. Strokes below are drawn so they end up at least 0.42 mm wide for a 0.4 mm nozzle
def wave(t):
    L, H, A = 18.5, 3.65, 1.5; f = lambda x: -A*np.sin(np.pi*np.asarray(x)/(1.3*L))
    xs = np.linspace(-L, L, 160); band = Polygon([*zip(xs, f(xs)+H), *zip(xs[::-1], f(xs[::-1])-H)]).buffer(-.9).buffer(.9)
    # ribbon end: folds at the side, then runs on behind the band as one strip with a swallow-tail cut, shaded at the fold
    w, D, e = 11.6, 2.55, f(-L)-H; cx = np.linspace(-L, -L+w, 80); u = (cx+L)/w; top = f(cx)-H; low = top-D*(1-.12*u)
    cres = Polygon([*zip(cx, top+1.5), (cx[-1], top[-1]), (cx[-1]-1.15, (top[-1]+low[-1])/2), *zip(cx[::-1], low[::-1])]); cres = cres.difference(box(-L-1, -20, -L+1, 20)).union(cres.intersection(box(-L-1, -20, -L+1.5, 20)).buffer(-.5).buffer(.5))
    hat = unary_union([line([(x, f(x)-H), (x, f(x)-H-D*h)], .56) for x, h in zip(-L+1.75+np.arange(4)*1.35, (1, 1, .7, .4))]).intersection(cres)
    tail = unary_union([ring(cres, .58), hat]).difference(band)
    nm = warp(caps(NAME, t, 4.5, 32.4, gap=.55, bold=.07), f); ink = [ring(band, .6), tail, turn(tail), nm]
    body = unary_union([band, cres, turn(cres)]); keep = body.buffer(.6); Y, C = 8.4, 2.6
    d, v = even(DATE, sans, C, 40, Y, 26.0, gap=.5, bold=.05), even(DEV, sans, C, 40, -Y-C, 25.6, top=False, gap=.5, bold=.05)
    deco = unary_union([arc(40, Y-1.05, -8.6, 8.6, w=.56), arc(40, Y-2.3, -4.2, -.9, w=.56), curls(3.4, 5.42, cy=.12, r=.64, w=.54)]).difference(keep)
    deco = unary_union([g for g in getattr(deco, 'geoms', [deco]) if g.area > .5])
    hull = d.convex_hull; ink, p = finish(unary_union([*ink, d, v, deco, turn(deco)]), unary_union([body, hull, turn(hull), scale(hull, -1, 1, origin=(0, 0)), turn(scale(hull, -1, 1, origin=(0, 0)))]), gap=.9); k = WIDE/(p.bounds[2]-p.bounds[0]); return scale(ink, k, k, origin=(0, 0)), scale(p, k, k, origin=(0, 0))

def seal():
    a, b = 17.0, 11.6; N = 240; e = lambda g: Polygon([((a+g)*math.cos(q), (b+g)*math.sin(q)) for q in np.linspace(0, 2*math.pi, N, endpoint=False)])
    H, L = 3.75, 17.6; band = box(-L, -H, L, H)
    def tail(s):
        back = Polygon([(s*(L-3.2), -H-1.7), (s*20.9, -H-1.7), (s*19.5, -1.7+.05), (s*20.9, H-1.7), (s*(L-3.2), H-1.7)]); fold = Polygon([(s*L, -H), (s*(L-3.2), -H), (s*(L-3.2), -H-1.7)])
        return back, fold
    T = [tail(-1), tail(1)]; backs = unary_union([x[0] for x in T]); folds = unary_union([x[1] for x in T]); rib = unary_union([band, backs, folds])
    ink = [ring(e(-.3), .55).difference(rib.buffer(.6)), ring(band, .6), unary_union([ring(x[0]) for x in T]).difference(unary_union([band, folds])), folds, translate(fit(NAME, slab, 4.2, 31.4, track=.3, bold=.02), 0, -1.65)]
    t, d = arched(DATE, sans, 2.25, 26, 7.2, track=.22, bold=.02), arched(DEV, sans, 2.25, 26, -7.2-2.25, top=False, track=.35, bold=.02)
    ink += [t, d, diamond(0, 5.45, .75), line([(-5, 5.4), (-1.8, 5.4)], .5), line([(1.8, 5.4), (5, 5.4)], .5), diamond(0, -5.5+.05, .75), line([(-5, -5.4), (-1.8, -5.4)], .5), line([(1.8, -5.4), (5, -5.4)], .5)]
    return finish(unary_union(ink), unary_union([e(0), rib]), smooth=2.5)

def arch():
    R = 46; L, H = 20.2, 3.95; f = lambda x: np.sqrt(R*R-np.asarray(x)**2)-R+2.4
    xs = np.linspace(-L, L, 120); band = Polygon([*zip(xs, f(xs)+H), *zip(xs[::-1], f(xs[::-1])-H)]).buffer(-.7).buffer(.7)
    ink = [ring(band, .6), warp(translate(fit(NAME, slab, 4.5, 35.4, track=.3, bold=.02), 0, -1.7), f)]; c = []
    for x, lo, hi, a, b, up in ((-6.8, 7.2, 10.2, 8.0, 9.5, 0), (-3.4, 7.3, 11.1, 8.0, 10.3, 1), (0, 7.8, 12.0, 8.7, 10.9, 0), (3.4, 8.2, 12.9, 9.2, 11.9, 1), (6.8, 8.4, 13.3, 9.9, 12.5, 1)):
        c += [line([(x, lo-.1), (x, hi)], .5)]; bd = box(x-1.05, a, x+1.05, b); c.append(bd if up else ring(bd, .5)); 
        if not up: c[-2] = c[-2].difference(bd.buffer(-.2))
    for s in (-1, 1): c.append(scale(scroll(13.6, 8.0, 5.4), s, 1, origin=(0, 0)))
    t, v = arched(DATE, sans, 2.4, 46, -5.2, track=.45, bold=.02), arched(DEV, sans, 2.4, 46, -8.9, track=.5, bold=.02)
    ink += c+[t, v]
    return finish(unary_union(ink), unary_union([band, unary_union([c[-1], c[-2]]).convex_hull, scale(Point(0, 5.5).buffer(1, quad_segs=48), 14.5, 8.9), t.convex_hull, v.convex_hull, Polygon([(-16, -5), (16, -5), (13, -10.2), (-13, -10.2)])]))

def maker():
    W, H, r = 20.9, 10.6, 3.2; b = box(-W, -H, W, H)
    for x in (-W, W):
        for y in (-H, H): b = b.difference(Point(x, y).buffer(r, quad_segs=24))
    i = b.buffer(-.9, join_style=2); ink = [ring(i, .5), translate(fit(NAME, slab, 4.8, 36.6, track=.3, bold=.02), 0, .6)]
    ink += [translate(fit(DATE, sans, 2.4, 15.8, track=.4, bold=.06), -9.4, -7.0), translate(fit(DEV, sans, 2.4, 13.8, track=.4, bold=.06), 9.0, -7.0)]
    ink += [line([(-16.5, -2.2), (-2.2, -2.2)], .5), line([(2.2, -2.2), (16.5, -2.2)], .5), diamond(0, -2.2, 1.05), diamond(0, -5.8, .7)]
    ink += [scroll(4.7, 7.65, 5.4, sq=.62), scale(scroll(4.7, 7.65, 5.4, sq=.62), -1, 1, origin=(0, 0)), diamond(0, 7.65, .75)]
    for x in (-W, W):
        for y in (-H, H): ink.append(Point(x*.972, y*.945).buffer(.75))
    return finish(unary_union(ink), box(-W, -H, W, H).buffer(-1.5).buffer(1.5), smooth=.5)

OPTS = [('iowan', 'A. Old Style', 'Heavy old book lettering with curved, pointed serifs. The sturdiest mix of vintage and readable.', lambda: wave(font('Iowan Old Style.ttc', 'Iowan Old Style Black'))),
        ('baskerville', 'B. Baskerville (chosen)', 'A classic from the 1750s, with more contrast between thick and thin strokes.', lambda: wave(font('Baskerville.ttc', 'Baskerville Bold'))),
        ('clarendon', 'C. Clarendon', 'Victorian poster lettering with curled feet on the R.', lambda: wave(font('SuperClarendon.ttc', 'Superclarendon Bold'))),
        ('copper', 'D. Copperplate', 'Even strokes with tiny pointed serifs. Closest to the lettering in your picture.', lambda: wave(font('Copperplate.ttc', 'Copperplate Bold')))]
def solid(o, path, base=.84, up=.40):
    """two-part 3MF source: base and raised lettering. Heights sit on layer lines for 0.2 mm first + 0.08 mm layers"""
    import trimesh
    ps = Polygon(o['plate']); ink = [Polygon(p['o'], p['h']) for p in o['ink']]
    up_ = [trimesh.creation.extrude_polygon(p, up, engine='earcut') for p in ink]; [m.apply_translation([0, 0, base]) for m in up_]
    from mesh3mf import write3mf
    write3mf(path, {'Badge base': trimesh.creation.extrude_polygon(ps, base, engine='earcut'), 'Badge lettering': trimesh.util.concatenate(up_)})
if __name__ == '__main__':
    out = []
    for id, name, note, fn in OPTS:
        ink, plate = fn(); ink = ink.buffer(0).simplify(.008); c = plate.envelope.centroid; ink, plate = translate(ink, -c.x, -c.y), translate(plate, -c.x, -c.y).simplify(.008)
        ps = [p for p in getattr(ink, 'geoms', [ink]) if p.area > .02]; x0, y0, x1, y1 = plate.bounds
        thin = ink.difference(ink.buffer(-.17).buffer(.19)).area/ink.area; gaps = plate.difference(ink); g2 = gaps.difference(gaps.buffer(-.15).buffer(.17)).area
        print(id, 'size %.1f x %.1f' % (x1-x0, y1-y0), 'pieces', len(ps), 'smallest %.2f mm2' % min(p.area for p in ps), 'ink thinner than .34: %.1f%%' % (100*thin), 'gaps under .3: %.2f mm2' % g2, 'inside plate', plate.buffer(.02).covers(ink))
        R3 = lambda r: [[round(a, 3), round(b, 3)] for a, b in r.coords[:-1]]
        out.append(dict(id=id, name=name, note=note, size=[round(x1-x0, 1), round(y1-y0, 1)], plate=R3(plate.exterior), ink=[dict(o=R3(p.exterior), h=[R3(q) for q in p.interiors if Polygon(q).area > .01]) for p in ps]))
    json.dump(out, open(sys.argv[1], 'w'))
    if len(sys.argv) > 3: solid(next(o for o in out if o['id'] == sys.argv[2]), sys.argv[3])
