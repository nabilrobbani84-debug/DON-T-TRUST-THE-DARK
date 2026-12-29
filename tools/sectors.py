"""The six sectors of Site 9 plus every movable object. World is metres, Z up, all floors at z = 0.
Light groups: 0 normal, 1 failing lamp (flickers), 2 lockdown red, 3 mains power (only after the generator is restored)."""
from kit import *
PI = math.pi
WALL = {'S': 0, 'N': PI, 'W': -PI/2, 'E': PI/2}
class Sec(Sector):
    def __init__(s, *a): super().__init__(*a); s.pts = {}
    def wall(s, side, x, y, z=0): return s.at((x, y, z), a=WALL[side])          # local +y points into the room
    def pt(s, k, *p): s.pts.setdefault(k, []).append([round(float(q), 3) for q in s.M[-1][0]@V(*p)+s.M[-1][1]])
    def doorway(s, side, x, y, w, h, mat='paint'):
        with s.wall(side, x, y):
            for q in (-1, 1): s.box((q*(w/2+.06), -.0, h/2), (.14, .3, h), mat, .012); [s.lathe([(.012, 0), (.012, .008), (.001, .012)], 'steel', (q*(w/2+.06), .15, z), Y, seg=6) for z in np.arange(.25, h, .5)]
            s.box((0, 0, h+.07), (w+.26, .3, .16), mat, .012); s.box((0, -.07, -.012), (w+.02, .3, .05), 'steel', .006)
    def frame4(s, side, x, y, z, w, h, mat, t=.06, d=.07):
        with s.wall(side, x, y, z): s.box((-w/2, d/2, 0), (t, d, h+t), mat); s.box((w/2, d/2, 0), (t, d, h+t), mat); s.box((0, d/2, h/2), (w-t, d, t), mat); s.box((0, d/2, -h/2), (w-t, d, t), mat)
    def beam(s, a, b, mat='paint', w=.3, h=.36): # I-beam under a ceiling
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b-a); c = (a+b)/2; al = math.atan2(*(b-a)[1::-1])
        with s.at(c, a=al): s.box((0, 0, h/2-.02), (L, w, .04), mat); s.box((0, 0, -h/2+.02), (L, w, .04), mat); s.box((0, 0, 0), (L, .05, h-.06), mat, .003)
    def column(s, x, y, h, mat='paint', w=.34):
        with s.at((x, y, 0)):
            for q in (-1, 1):
                s.box((0, q*w/2, h/2), (w, .035, h), mat, .004, sub=.5)
                for z in np.arange(.35, h-.2, .28): [s.lathe([(.017, 0), (.012, .01), (.001, .013)], mat, (p*.12, q*(w/2+.017), z), (0, q, 0), seg=6) for p in (-1, 1)]
            s.box((0, 0, h/2), (.05, w-.03, h), mat, .003, sub=.5); s.box((0, 0, .11), (w+.12, w+.12, .22), mat, .02); s.box((0, 0, h-.12), (w+.2, w+.2, .24), 'pipe', .02); s.solid(-w/2-.05, -w/2-.05, w/2+.05, w/2+.05, 0, 9)
    def bulkhead(s, side, x, y, z, col, P, g=0, em='e_warm0'):
        with s.wall(side, x, y, z):
            s.lathe([(.001, 0), (.12, 0), (.12, .05), (.095, .07)], 'steel', d=Y, seg=16); s.lathe([(.085, .06), (.08, .13), (.05, .18), (.001, .195)], em, d=Y, seg=14)
            for k in range(4): a = k*PI/4; s.tube([V(math.cos(a)*.1, .06, math.sin(a)*.1), V(math.cos(a)*.09, .16, math.sin(a)*.09), V(0, .215, 0), V(-math.cos(a)*.09, .16, -math.sin(a)*.09), V(-math.cos(a)*.1, .06, -math.sin(a)*.1)], .006, 'steel', 5, step=9, caps=False)
            s.light('bulkhead', (0, .3, 0), col, P, g, .1, 'point')
    def striplight(s, x, y, z, a, L, em, col=None, P=0, g=0, tilt=0):
        with s.at((x, y, z), R=rotz(a)@roty(tilt)):
            s.box((0, 0, .035), (L, .15, .05), 'paint_white'); s.tube([(-L/2+.04, 0, -.015), (L/2-.04, 0, -.015)], .017, em, 8, step=9); [s.box((q*(L/2-.03), 0, -.01), (.04, .05, .06), 'plastic') for q in (-1, 1)]
            if P: s.light('strip', (0, 0, -.06), col, P, g, L*.9, 'area', size_y=.1)
    def gauge(s, side, x, y, z, r=.16, em=None, needle=.6):
        with s.wall(side, x, y, z):
            s.lathe([(.001, 0), (r, 0), (r, .06), (r*.88, .075), (r*.86, .05), (.001, .05)], 'steel', d=Y, seg=26); s.lathe([(r*.84, .052), (.001, .054)], em or 'plastic', d=Y, seg=24)
            for k in range(11): a = -.75*PI+k*.15*PI; s.box((math.sin(a)*r*.7, .057, math.cos(a)*r*.7), (.006, .003, r*.18), 'black', 0, R=roty(a))
            s.box((math.sin(needle)*r*.28, .06, math.cos(needle)*r*.28), (.008, .003, r*.7), 'paint_red', 0, R=roty(needle)); s.lathe([(.012, .05), (.012, .066), (.001, .068)], 'steel', d=Y, seg=8)
    def junction(s, side, x, y, z, w=.4, h=.55, mat='steel'):
        with s.wall(side, x, y, z): s.box((0, .07, 0), (w, .14, h), mat, .012); s.box((0, .145, 0), (w-.05, .012, h-.05), mat, .004); s.box((w*.36, .158, 0), (.03, .02, .08), 'black'); [s.box((0, .155, h*.25-k*.03), (w*.5, .006, .012), 'black', 0) for k in range(4)]
    def conduit(s, pts, r=.018, mat='steel'):
        s.tube(pts, r, mat, 7, bend=.06, step=.6)
    def desk(s, x, y, a, w=1.6, d=.75):
        with s.at((x, y, 0), a=a):
            s.box((0, 0, .73), (w, d, .04), 'wood', .01); [s.box((q*(w/2-.22), 0, .36), (.4, d-.08, .7), 'paint', .01) for q in (-1, 1)]; [s.box((q*(w/2-.22), -d/2+.03, .58-k*.23), (.36, .02, .2), 'paint', .006) for q in (-1, 1) for k in range(3)]; [s.box((q*(w/2-.22), -d/2+.01, .58-k*.23), (.12, .025, .015), 'steel') for q in (-1, 1) for k in range(3)]; s.solid(-w/2, -d/2, w/2, d/2, 0, .75)
    def crt(s, x, y, z, a, em='black'):
        with s.at((x, y, z), a=a): s.box((0, .05, .2), (.42, .3, .36), 'plastic', .03); s.box((0, .24, .2), (.3, .14, .26), 'plastic', .03); s.box((0, -.105, .21), (.34, .015, .27), 'black', .01); s.quad((0, -.114, .21), X, Z, .3, .23, em); s.box((0, .05, .01), (.3, .26, .03), 'plastic')
    def chair(s, x, y, a, tip=False):
        with s.at((x, y, .24 if tip else 0), R=rotz(a)@(rotx(PI/2) if tip else np.eye(3))):
            s.box((0, 0, .45), (.42, .42, .04), 'fabric', .015); s.box((0, .2, .78), (.4, .035, .3), 'fabric', .015); [s.tube([(p*.18, .2, .92), (p*.18, .2, .44), (p*.19, .2, .01)], .012, 'steel', 6, bend=.05) for p in (-1, 1)]; [s.tube([(p*.18, -.18, .44), (p*.19, -.2, .01)], .012, 'steel', 6) for p in (-1, 1)]
    def locker(s, x, y, a, fallen=False, mat='paint'):
        R = rotz(a)@(rotx(PI/2)@rotz(0) if fallen else np.eye(3))
        with s.at((x, y, .23 if fallen else 0), R=R):
            s.box((0, 0, .9), (.45, .45, 1.8), mat, .01); s.box((0, -.232, .9), (.4, .015, 1.7), mat, .006); [s.box((0, -.242, 1.55-k*.05), (.2, .008, .015), 'black', 0) for k in range(5)]; s.box((.14, -.25, .95), (.03, .025, .12), 'steel')
        with s.at((x, y, 0), a=a): s.solid(-.23, -1.8 if fallen else -.23, .23, 0 if fallen else .23, 0, .45 if fallen else 1.8)
    def crate(s, x, y, z, a, w, d, h, mat='wood'):
        with s.at((x, y, z), a=a):
            s.box((0, 0, h/2), (w, d, h), mat, .006); [s.box((p*(w/2-.04), q*(d/2+.008), h/2), (.08, .018, h), mat, .004) for p in (-1, 1) for q in (-1, 1)]; [s.box((0, q*(d/2+.008), z2), (w-.16, .018, .08), mat, .004) for q in (-1, 1) for z2 in (.05, h-.05)]
            if z < .5: s.solid(-w/2, -d/2, w/2, d/2, 0, z+h)
    def carton(s, x, y, z, a, w=.4, d=.32, h=.27): 
        with s.at((x, y, z), a=a): s.box((0, 0, h/2), (w, d, h), 'paper', .006, sub=1); s.quad((0, -d/2-.003, h*.6), X, Z, w*.45, h*.35, 'decals', ((.27, .1), (.4, .2)))
    def barrel(s, x, y, a=0, mat='paint', lying=False):
        with s.at((x, y, .29 if lying else 0), R=rotz(a)@(rotx(PI/2) if lying else np.eye(3))): s.lathe([(.001, 0), (.28, 0), (.29, .02), (.28, .04), (.28, .28), (.295, .3), (.28, .32), (.28, .56), (.295, .58), (.28, .6), (.28, .84), (.29, .86), (.28, .88), (.26, .87), (.001, .87)], mat, seg=20)
        with s.at((x, y, 0), a=a): s.solid(-.27, -.88 if lying else -.27, .27, 0 if lying else .27, 0, .88)
    def vines(s, p, n, L, spread=.5):
        g = s.rng
        for _ in range(n):
            q = np.asarray(p, float)+V(g.uniform(-spread, spread), g.uniform(-.12, .12), 0); l = L*g.uniform(.4, 1); a, b = g.uniform(-.2, .2), g.uniform(-.12, .12); f = lambda t: q+V(a*t*t+.03*math.sin(t*9+a*30), b*t*t, -l*t); s.tube([f(t) for t in np.linspace(0, 1, 7)], .005, 'leaf', 4, step=9, caps=False)
            for t in np.arange(.05, 1, .055/l):
                h = g.uniform(0, 6.28); u = V(math.cos(h), math.sin(h), -.5); u = nrm(u); w = nrm(np.cross(u, Z)); c = f(t)+u*.035; m = nrm(np.cross(w, u)+.0); S = g.uniform(.7, 1.3)
                P = [c-u*.035*S, c+w*.02*S+m*.006, c+u*.04*S, c-w*.02*S+m*.006]; s.emit(P, [m]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], 'leaf')
    def straw(s, x, y, r, n, mat='straw', h=.05):
        g = s.rng
        for _ in range(n): a, q = g.uniform(0, 6.28), abs(g.gauss(0, .45)); q = min(q, 1.2); c = V(x+math.cos(a)*q*r, y+math.sin(a)*q*r*.7, g.uniform(.005, .02)+h*max(0, 1-q)*g.random()); d = nrm(V(g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-.12, .22))); l = g.uniform(.08, .22); w = nrm(np.cross(d, Z))*.0028; s.emit([c-d*l/2-w, c+d*l/2-w, c+d*l/2+w, c-d*l/2+w], [Z*.8+d*.1]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], mat)

def station():
    s = Sec('station', (-12, 0, 13, 14)); g = s.rng; h = 3.6; TX0, TX1 = -11.6, 6.6; DOORS = [(-8, -6.5), (-1.2, .3)]
    s.surf((-12, 0, 0), X, Y, 25, 11, 'floor_tile'); s.surf((-12, 11.1, h), X, -Y, 25, 11.1, 'concrete')
    s.room(-12, 0, 13, 11, h, 'wall_tile', None, None, {'S': [(-11, 0, -9, 2.35), (9.2, 0, 10.8, 2.35)], 'N': [(-12, 0, 13, h)], 'E': [(2.2, 0, 3.8, 2.35)]})
    # train alongside the platform: outer skin, cabin and seats
    hol = [(a-TX0, .0, b-TX0, 2.12) for a, b in DOORS]+[(x-TX0, 1.0, x+1.7-TX0, 1.85) for x in (-11.1, -5.6, -3.4, 1.2, 3.6)]; W = TX1-TX0; inv = [(W-c, b, W-a, d) for a, b, c, d in hol]
    s.surf((TX0, 11, 0), X, Z, W, 2.7, 'steel_train', hol); s.surf((TX1, 11.14, 0), -X, Z, W, 2.35, 'paint_white', inv); s.surf((TX0, 11.14, .001), X, Y, W, 2.4, 'steel'); s.surf((TX0, 13.54, 2.35), X, -Y, W, 2.4, 'paint_white'); s.surf((TX0, 13.54, 0), X, Z, W, 2.35, 'paint_white')
    s.surf((TX0, 11.14, 0), Y, Z, 2.4, 2.35, 'paint_white'); s.surf((TX1, 13.54, 0), -Y, Z, 2.4, 2.35, 'paint_white'); s.surf((-12, 11, 2.7), X, Z, 25, h-2.7, 'concrete'); s.surf((TX1, 11, 0), X, Z, 13-TX1, 2.7, 'wall_tile'); s.surf((-12, 11, 0), X, Z, .4, 2.7, 'concrete')
    s.col += [[-12, 11, -8, 11.14, 0, 9], [-6.5, 11, -1.2, 11.14, 0, 9], [.3, 11, 13, 11.14, 0, 9], [TX0-.2, 13.5, TX1+.2, 13.8, 0, 9], [TX0-.2, 11, TX0, 13.6, 0, 9], [TX1, 11, TX1+.2, 13.6, 0, 9]]
    for a, b in DOORS:
        for x in (a, b): s.box((x, 11.07, 1.06), (.09, .26, 2.14), 'steel', .01)
        s.box(((a+b)/2, 11.07, 2.17), (b-a+.14, .26, .1), 'steel', .01); s.box(((a+b)/2, 11.0, .0), (b-a, .4, .03), 'steel', .004)
        s.box((a-.42, 11.0, 1.07), (.74, .04, 2.05), 'steel_train', .012); s.quad((a-.42, 10.975, 1.45), X, Z, .42, .7, 'glass_dirty')
    for x in (-11.1, -5.6, -3.4, 1.2, 3.6):
        s.frame4('N', x+.85, 11, 1.425, 1.74, .88, 'steel_train', .07, .05); s.quad((x+.85, 11.06, 1.425), X, Z, 1.7, .85, 'glass_dirty', two=True)
    for z in (.42, .5, 2.02): s.box((-3.6+.6, 10.99, z), (15.5, .025, .035), 'steel', .004, sub=.6) if z > 1 else [s.box(((a+b)/2, 10.99, z), (b-a, .025, .035), 'steel', .004, sub=.6) for a, b in ((-11.5, -8.9), (-6.4, -2.1), (.4, 6.5))]
    for x in np.arange(-11.3, 6.5, .42): [s.lathe([(.012, 0), (.001, .009)], 'steel_train', (x, 11, z), -Y, seg=5) for z in (2.3, 2.6)]
    for x0, x1 in ((-11.3, -8.4), (-6, -1.7), (.8, 6.2)):
        s.box(((x0+x1)/2, 13.2, .43), (x1-x0, .5, .09), 'paint', .03, sub=.6); s.box(((x0+x1)/2, 13.46, .78), (x1-x0, .08, .5), 'paint', .03, sub=.6); s.box(((x0+x1)/2, 13.3, .2), (x1-x0, .3, .38), 'paint_dark', .01, sub=.8); s.solid(x0, 12.95, x1, 13.55, 0, .5)
        s.quad(((x0+x1)/2, 13.53, 1.5), X, Z, x1-x0-.3, .75, 'black')
        for x in np.arange(x0+.2, x1, 1.3): s.tube([(x, 12.9, .4), (x, 12.9, 2.34)], .016, 'steel', 7, step=.8)
        s.tube([(x0, 12.9, 2.02), (x1, 12.9, 2.02)], .014, 'steel', 7, step=.8)
    for x in (-9.6, -3.7, 3.2): s.box((x, 12.3, 2.33), (1.5, .3, .04), 'plastic'); s.quad((x, 12.3, 2.305), X, -Y, 1.4, .22, 'e_white3'); s.light('train', (x, 12.3, 2.25), (.9, 1, .92), 26, 3, 1.4, 'area', size_y=.25)
    s.papers(-11, 11.3, 6, 13, 14)
    # yellow edge line, curved tiled block on the right
    s.quad((-2.5, 10.62, .004), X, Y, 18, .34, 'paint_yellow', ((0, 0), (18, .34)))
    arc = [(7, 11), (7, 8.4)]+[(9.4-2.4*math.cos(t), 8.4-2.4*math.sin(t)) for t in np.linspace(.12, PI/2, 12)]+[(13, 6)]
    s.strip(arc, h, 'wall_tile'); s.strip(arc[:-1]+[(13, 5.99)], .16, 'paint_dark'); [s.solid(*q) for q in ((7, 8.4, 13, 11), (7.35, 7.1, 13, 8.4), (8.2, 6.3, 13, 7.1), (9.4, 6, 13, 6.3))]
    q = [(6.985+(p[0]-7)*.999, p[1]) if i < 2 else p for i, p in enumerate(arc)]; s.tube([(p[0]-.02, p[1]-.02, 2.05) for p in q], .022, 'steel', 7, step=.8); s.tube([(p[0]-.02, p[1]-.02, 2.35) for p in q], .016, 'steel', 6, step=.8); s.tube([(p[0]-.03, p[1]-.03, .19) for p in q], .03, 'paint_yellow', 7, step=.6)
    s.bulkhead('S', 10.1, 5.97+.0, 2.15, (1, .76, .4), 34); s.M.append((np.eye(3), np.zeros(3))); s.M.pop()
    with s.at((10.4, 6, 0), a=PI):
        for x in (0, .55, -.6): s.tube([(x, .03, 3.55), (x, .03, 1.2)], .014, 'steel', 6, step=.7)
        for x, z in ((-.75, 1.05), (-.33, 1.05), (.09, 1.05), (-.33, .62)): s.box((x, .08, z), (.36, .16, .36), 'steel', .012); [s.box((x, .163, z+.1-k*.05), (.26, .008, .02), 'black', 0) for k in range(5)]
        s.box((.62, .07, 1.12), (.3, .14, .5), 'paint', .012)
        s.box((-2.0, .05, 1.4), (.16, .09, .3), 'paint_red', .015); s.lathe([(.03, .09), (.03, .11), (.001, .115)], 'e_red0', (-2.0, 0, 1.42), Y, seg=12); s.light('call', (-2.0, .25, 1.45), (1, .06, .03), 2.2, 0, .05, 'point')
        s.box((-.2, .1, 2.95), (.5, .06, .42), 'steel'); [s.box((-.2, .13, 3.08-k*.055), (.42, .02, .02), 'black', 0) for k in range(6)]
    s.decal(11, (7.0-.01, 9.7, 1.75), -Y, Z, 1.6, 1.6); s.decal(11, (-11.995, 5.4, 1.9), Y, Z, 1.8, 1.8)
    # boarded service door next to the train
    # doorway to the lobby; the old folding gate is pushed aside beside it
    s.doorway('E', 13, 3, 1.6, 2.35); s.decal2(8, (12.985, 3, 2.86), -Y, Z, 1.25, .92*1.25); s.decal2(1, (12.985, 5.05, 1.7), -Y, Z, 1.0, 1.0)
    for y in np.linspace(1.35, 1.98, 9): s.box((12.86, y, 1.25), (.03, .022, 2.4), 'paint_yellow', .003, sub=.9)
    for i in range(8): y = 1.35+i*.08; [s.box((12.83, y+.04, z+.25), (.008, .024, .5), 'paint_yellow', 0, R=rotx(.16*(1 if i % 2 else -1)), sub=2) for z in (.25, .75, 1.6, 2.0)]
    s.solid(12.78, 1.3, 13, 2.02); s.striplight(12.3, 3, h-.55, PI/2, 1.0, 'e_white0', (.75, 1, .9), 16, 0)
    # structure
    for x in (-7, -1, 5):
        for y in (3.4, 8.2): s.column(x, y, h-.36)
    for y in (3.4, 8.2): s.beam((-12, y, h-.18), (13, y, h-.18), 'paint')
    for x in (-9.5, -4, 2, 8): s.beam((x, 0, h-.12), (x, 11, h-.12), 'pipe', .2, .24)
    for i, (y, r) in enumerate(((1.6, .09), (1.9, .06), (5.6, .11), (6.0, .07), (6.25, .05), (9.4, .08))): s.pipe([(-12, y, h-.5+.05*(i % 2)), (13 if y < 5 else 7.6, y, h-.5+.05*(i % 2))], r, 'pipe', 10, fl=[(0, .2), (0, .55), (0, .8)]); 
    for x in (-10, -6, -2, 2, 6): s.box((x, 5.95, h-.33), (.05, 1, .05), 'steel'); [s.tube([(x, y, h), (x, y, h-.33)], .008, 'steel', 5, step=9) for y in (5.5, 6.4)]
    s.box((-3, 7.1, h-.5), (9, .6, .4), 'steel', .01, sub=.7); [s.box((x, 7.1, h-.5), (.04, .66, .46), 'steel') for x in np.arange(-7.4, 1.6, 1.5)]; [s.box((-5.5, 7.1-.3+k*.1, h-.705), (.5, .02, .02), 'black') for k in range(7)]
    for _ in range(26): x, y = g.uniform(-11, 7), g.uniform(4, 10.7); s.cable((x, y, h-.35), (x+g.uniform(-3, 3), y+g.uniform(-2, 1.5), h-.35), g.uniform(.15, .75), g.choice((.007, .01, .014)))
    for x, y, l in ((-5.2, 9.6, 1.1), (-4.9, 9.4, .8), (.9, 9.9, 1.3), (1.2, 9.7, 1.0), (1.05, 9.9, .6), (8.6, 4.9, 1.0), (-10.5, 2.6, 1.6), (-10.2, 2.4, 1.2), (4, 5, .9)): s.hang((x, y, h-.3), l)
    with s.at((-9.2, 2.9, h)): s.tube([(0, 0, 0), (0, 0, -.55)], .009, 'rubber', 5); s.lathe([(.24, -.86), (.2, -.74), (.06, -.62), (.045, -.55), (.001, -.54)], 'steel', seg=22); s.lathe([(.235, -.85), (.19, -.74), (.05, -.62)][::-1], 'paint_white', seg=22); s.ball((0, 0, -.75), .05, 'e_warm0'); s.light('hang', (0, 0, -.84), (1, .82, .55), 24, 0, .1, 'spot', blend=.7, angle=2.4)
    # failing tube above the left door of the train, cold work light and arcing cables in the middle
    s.striplight(-7.2, 9.5, h-.55, 0, 1.4, 'e_white1', (.75, 1, .85), 34, 1); s.striplight(1.4, 9.55, h-.62, .12, 1.2, 'e_cyan0', (.3, .72, 1), 46, 0, .12); s.striplight(-2.2, 5, h-.6, 0, 1.4, 'black'); s.striplight(5, 5, h-.6, 0, 1.4, 'e_white3', (.85, 1, .95), 30, 3)
    s.light('spill', (-11, 10.2, 3), (.5, .22, .8), 6, 0, .5, 'area'); s.light('fill', (0, 5, 3.3), (.55, .7, .55), 5, 0, 6, 'area', size_y=5)
    for x, y in ((-11.8, 9.8), (4.2, .25), (12.7, 5.5)): s.lathe([(.07, 0), (.07, .02), (.055, .03), (.05, .1), (.001, .13)], 'e_red2', (x, y, 2.75), Z, seg=12); s.box((x, y, 2.72), (.16, .16, .05), 'paint_dark'); s.light('alarm', (x*.97, y*.96+.1, 2.7), (1, .05, .02), 26, 2, .1, 'point')
    # security checkpoint
    s.desk(-4.2, 1.35, PI, 1.9); s.crt(-4.6, 1.35, .75, PI+.2, 'e_static0'); s.crt(-3.8, 1.4, .75, PI-.25); s.chair(-4.1, .55, .3); s.chair(-2.2, 1.9, 1.1, True); s.light('crt', (-4.6, 1.75, 1.0), (.5, .8, 1), 1.6, 0, .2, 'area', d=(0, 1, 0)); s.papers(-6, .4, -2, 3, 26)
    for x in (-6.4, -5.95): s.locker(x, .27, 0+PI, mat='paint'); 
    for x in (.4, 1.6, 2.8): # turnstiles
        with s.at((x, 1.5, 0)): s.box((0, 0, .5), (.24, 1.1, 1.0), 'steel', .02); s.box((0, 0, 1.01), (.26, 1.14, .04), 'paint_dark', .01); [s.tube([(.12, 0, .8), (.12+.5*math.sin(t), 0, .8+.42*math.cos(t))], .016, 'steel', 7) for t in (PI/2, PI/2+2.1, PI/2-2.1)]; s.quad((0, -.555, .85), X, Z, .1, .06, 'e_red0'); s.solid(-.14, -.57, .14, .57, 0, 1.0)
    s.crate(-11.2, 9.6, 0, .1, .9, .7, .6); s.crate(-11.3, 9.5, .6, -.2, .6, .5, .4); s.crate(-10.3, 10.1, 0, .35, .5, .5, .45); s.crate(12.2, .8, 0, .15, .8, .8, .7); s.carton(11.5, .5, 0, .4); s.carton(12.2, .8, .7, .1); s.barrel(6.2, .5); s.barrel(6.85, .45, 0, 'paint_dark'); s.barrel(7.2, 1.3, 2.2, 'paint', True)
    s.heap(-11.3, 3.6, .8, 1.2, .3, 26); s.heap(4.8, 10.1, 1.3, .6, .18, 18, .03, .12); s.papers(-10, 3, 12, 10.5, 70); s.papers(6, 1, 12, 5, 22)
    # cameras, signs
    for x, y, a in ((-11.6, .5, -.7), (6.6, 10.6, 2.6)):
        with s.at((x, y, 2.9), R=rotz(a)@rotx(-.35)): s.box((0, .1, 0), (.12, .3, .12), 'plastic', .015); s.lathe([(.045, 0), (.045, .06), (.001, .06)], 'black', (0, .25, 0), Y, seg=12); s.tube([(0, -.02, 0), (0, -.14, .16)], .018, 'steel', 6)
    s.box((-1, 8.2-.6, 2.75), (2.4, .06, .5), 'paint_dark', .01); s.decal(12, (-1, 7.565, 2.7), X, Z, .9, .9); [s.tube([(-1+q, 7.6, 3), (-1+q, 7.6, 3.4)], .01, 'steel', 5) for q in (-.9, .9)]
    s.doorway('S', -10, 0, 2, 2.35); s.doorway('S', 10, 0, 1.6, 2.35); s.decal(9, (11.6, .012, 1.6), -X, Z, .55, .55); s.decal(2, (-3, 6.4, .006), X, Y, 2.2, 2.2); s.decal(2, (3.4, 3, .006), V(.6, .8, 0), V(-.8, .6, 0), 1.6, 1.6); s.decal(1, (-6.65, 3.2, .007), X, Y, 1.4, 1.4)
    s.pt('spawn', 2.2, 3.6, 0); s.pt('spawn', 3.4, 4.4, 0); s.pt('spawn', .9, 4.6, 0); s.pt('spawn', 2.4, 5.6, 0); s.pt('note', -3.95, 1.55, .76); s.pt('train', -3.4, 12.2, 0); s.pt('item', -11.2, 8.6, .02); s.pt('item', -4.2, 1.7, .76); s.pt('item', 5.9, 12.5, .02); s.pt('lurk', -11, 4.5, 0); s.pt('lurk', 6.3, 9.6, 0); s.pt('lurk', 12.2, 2, 0)
    return s

def medical():
    s = Sec('medical', (-17.3, -30, -8, -.25)); g = s.rng; h = 2.95; RM = [(-8.6, -3), (-14.6, -9), (-20.6, -15), (-26.6, -21)]; DY = [(a+b)/2 for a, b in RM]
    miss = [(.6, 6.6, 1.2, 7.2), (2.4, 4.8, 3.6, 5.4), (1.8, 14.4, 2.4, 15.6), (.6, 21, 1.8, 21.6), (2.4, 24.6, 3, 25.2), (3, 10.2, 3.6, 10.8)]
    s.room(-12, -30, -8, -.25, h, 'hosp_wall', 'hosp_floor', None, {'N': [(-11, 0, -9, 2.35)], 'S': [(-11.1, 0, -8.9, 2.35)], 'W': [(y-.55, 0, y+.55, 2.15) for y in DY]+[(y-2.4, 1.0, y-1.0, 2.05) for y in DY[1::2]], 'E': [(-14.7, 0, -13.3, 2.3)]})
    s.surf((-12, -.25, h), X, -Y, 4, 29.75, 'ceiling', miss); s.surf((-12, -.25, h+.7), X, -Y, 4, 29.75, 'concrete', dens=.5)
    for x0, y0, x1, y1 in miss:
        X0, Y0, X1, Y1 = -12+x0, -.25-y1, -12+x1, -.25-y0
        for _ in range(3): s.hang((g.uniform(X0+.1, X1-.1), g.uniform(Y0+.1, Y1-.1), h+.5), g.uniform(.5, 1.3), .008)
        s.pipe([(X0-.1, (Y0+Y1)/2, h+.4), (X1+.1, (Y0+Y1)/2, h+.4)], .06, 'pipe', 8); a = g.uniform(-.5, .5)
        s.box((X0+.15, Y0+.2, h-.13), (.58, .58, .015), 'plastic', .003, R=rotz(.1)@rotx(.45)); s.box((X0+g.uniform(-.3, .6), Y0+g.uniform(-.3, .6), .03), (.56, .5, .015), 'plastic', .003, R=rotz(a)@rotx(.06))
    for i, (a, b) in enumerate(RM):
        s.room(-17.25, a, -12.25, b, 2.8, 'hosp_wall', 'hosp_floor', 'ceiling', {'E': [(DY[i]-.55, 0, DY[i]+.55, 2.15)]+([(DY[i]-2.4, 1.0, DY[i]-1.0, 2.05)] if i % 2 else [])}); s.doorway('W', -12, DY[i], 1.1, 2.15, 'door_green'); s.box((-12.13, DY[i], 0), (.3, 1.1, .03), 'steel')
        with s.at((-11.62, DY[i]+.85, 2.4)): s.box((-.18, 0, 0), (.36, .04, .32), 'paint_dark', .006); s.decal(5+i, (-.18, -.022, 0), X, Z, .3, .3); s.decal(5+i, (-.18, .022, 0), -X, Z, .3, .3)
        with s.wall('W', -12, DY[i]-.85): s.box((0, .025, 1.2), (.09, .05, .14), 'plastic', .008); s.box((0, .055, 1.2), (.04, .02, .05), 'plastic')
    # strip fittings with louvres
    for y, em, col, P, gr in ((-3.4, 'black', 0, 0, 0), (-8.8, 'e_white1', (.8, .92, 1), 46, 1), (-14.2, 'black', 0, 0, 0), (-19.4, 'e_white3', (.85, .95, 1), 34, 3), (-23.8, 'e_white0', (.74, .86, 1), 62, 0), (-28.2, 'e_white0', (.74, .86, 1), 90, 0)):
        for dx in (-.0,):
            s.box((-10+dx, y, h-.012), (1.2, .6, .03), 'plastic', .004); s.quad((-10+dx, y, h-.03), X, -Y, 1.12, .52, em); [s.box((-10+dx, y-.26+k*.065, h-.05), (1.14, .008, .04), 'steel', 0, sub=2) for k in range(9)]; [s.box((-10+dx+q*.28, y, h-.05), (.008, .54, .04), 'steel', 0) for q in (-2, -1, 0, 1, 2)]
            if P: s.light('louvre', (-10+dx, y, h-.1), col, P, gr, 1.1, 'area', size_y=.5)
    s.light('fill', (-10, -14, 2.6), (.6, .75, 1), 5, 0, 3, 'area', size_y=20)
    for y in (-6, -22): s.lathe([(.06, 0), (.05, -.09), (.001, -.12)][::-1], 'e_red2', (-8.25, y, 2.55), Z, seg=12); s.box((-8.1, y, 2.58), (.3, .14, .08), 'paint_dark'); s.light('alarm', (-8.5, y, 2.45), (1, .05, .02), 24, 2, .1, 'point')
    # pipework and skirting along the walls
    s.pipe([(-11.9, -1, 2.75), (-11.9, -29.6, 2.75)], .05, 'pipe', 8, fl=[(0, .1), (0, .33), (0, .7)]); s.pipe([(-11.92, -1.6, 0), (-11.92, -1.6, 2.72)], .035, 'pipe', 8); s.pipe([(-8.1, -1, 2.7), (-8.1, -12.6, 2.7), (-8.1, -12.6, .1)], .04, 'pipe', 8); s.pipe([(-8.1, -29.5, 2.7), (-8.1, -15.4, 2.7), (-8.1, -15.4, .1)], .055, 'pipe', 9, fl=[(0, .5)])
    for x, sg in ((-8.03, 1),): [s.box((x, (a+b)/2, .07), (.03, b-a, .14), 'paint_dark', .004, sub=.8) for a, b in ((-30, -14.8), (-13.2, -.3))]; [s.box((x, (a+b)/2, .92), (.05, b-a, .12), 'wood', .012, sub=.8) for a, b in ((-29.6, -15.7), (-12.4, -.9))]
    ys = [-30, *sum(([a-.0, b] for a, b in []), [])]; ed = [-29.9]+sum(([y-.62, y+.62] for y in sorted(DY)), [])+[-.3]
    for a, b in zip(ed[::2], ed[1::2]): s.box((-11.97, (a+b)/2, .07), (.03, b-a, .14), 'paint_dark', .004, sub=.8)
    # corridor dressing
    def wheelchair(x, y, a):
        with s.at((x, y, 0), a=a):
            for q in (-1, 1):
                th = np.linspace(0, 2*PI, 25); s.tube([(q*.29, .05+.3*math.cos(t), .3+.3*math.sin(t)) for t in th], .013, 'rubber', 6, step=9, caps=False); s.tube([(q*.325, .05+.26*math.cos(t), .3+.26*math.sin(t)) for t in th], .008, 'steel', 5, step=9, caps=False); [s.tube([(q*.29, .05, .3), (q*.29, .05+.29*math.cos(t), .3+.29*math.sin(t))], .003, 'steel', 3, step=9, caps=False) for t in th[:-1:2]]
                s.tube([(q*.24, .42, .98), (q*.24, .3, .96), (q*.24, .24, .48), (q*.24, .24, .2)], .013, 'steel', 7, bend=.05); s.tube([(q*.25, .24, .72), (q*.25, -.2, .72), (q*.25, -.22, .3), (q*.2, -.42, .1)], .012, 'steel', 7, bend=.05); s.box((q*.25, .02, .735), (.05, .34, .03), 'rubber', .01); s.tube([(q*.24, .24, .48), (q*.24, -.22, .48)], .012, 'steel', 7); s.lathe([(.001, -.012), (.07, -.012), (.07, .012), (.001, .012)], 'rubber', (q*.2, -.22, .07), X, seg=14); s.box((q*.12, -.42, .1), (.16, .14, .012), 'steel')
            s.box((0, 0, .49), (.46, .44, .03), 'fabric', .012); s.box((0, .26, .76), (.46, .025, .42), 'fabric', .012, R=rotx(-.12)); s.solid(-.33, -.45, .33, .4, 0, .95)
    def trolley(x, y, a):
        with s.at((x, y, 0), a=a):
            for z in (.3, .82): s.box((0, 0, z), (.72, .44, .02), 'steel', .006); [s.tube([(-.36, q*.22, z+.09), (.36, q*.22, z+.09)], .008, 'steel', 6) for q in (-1, 1)]
            for p in (-1, 1): s.tube([(p*.36, -.22, .08), (p*.36, -.22, .95), (p*.36, .22, .95), (p*.36, .22, .08)], .011, 'steel', 7, bend=.07); [s.lathe([(.001, -.012), (.045, -.012), (.045, .012), (.001, .012)], 'rubber', (p*.36, q*.22, .046), X, seg=12) for q in (-1, 1)]
            for i in range(5): s.lathe([(.001, 0), (.028, 0), (.03, .1), (.012, .13), (.012, .16), (.001, .16)], ('glass_dirty', 'plastic', 'paint_dark')[i % 3], (-.25+i*.11, g.uniform(-.1, .1), .83), seg=10)
            s.box((.1, 0, .36), (.3, .22, .1), 'paint_white', .01); s.solid(-.38, -.24, .38, .24, 0, .95)
    def bed(x, y, a, mess=True):
        with s.at((x, y, 0), a=a):
            for q in (-1, 1):
                s.tube([(-.42, q*.98, .02), (-.42, q*.98, .95 if q > 0 else .75), (.42, q*.98, .95 if q > 0 else .75), (.42, q*.98, .02)], .016, 'paint_white', 8, bend=.08); [s.tube([(-.42+k*.14, q*.98, .5), (-.42+k*.14, q*.98, .94 if q > 0 else .74)], .007, 'paint_white', 5) for k in range(1, 6)]; s.tube([(q*.42, -.98, .42), (q*.42, .98, .42)], .015, 'paint_white', 7)
            s.box((0, 0, .52), (.82, 1.9, .16), 'fabric', .05, sub=.25); s.box((.03, .72, .65), (.52, .34, .12), 'fabric', .05, R=rotz(.15)); s.solid(-.45, -1, .45, 1, 0, .6)
            if mess: s.box((-.1, -.5, .61), (.8, .8, .05), 'fabric', .02, R=rotz(.2)@roty(.05)); s.decal(3, (.05, .1, .615), X, Y, .7, .7)
    def ivstand(x, y): 
        with s.at((x, y, 0)): s.tube([(0, 0, .06), (0, 0, 1.85)], .011, 'steel', 7); s.tube([(-.14, 0, 1.78), (-.14, 0, 1.84), (.14, 0, 1.84), (.14, 0, 1.78)], .006, 'steel', 5, bend=.03); [s.tube([(0, 0, .08), (.26*math.cos(k*1.257), .26*math.sin(k*1.257), .04)], .01, 'steel', 5) for k in range(5)]; s.box((.14, 0, 1.64), (.11, .03, .2), 'glass_dirty', .012); s.tube([(.14, 0, 1.54), (.12, .03, 1.1), (.2, .05, .7), (.1, .0, .02)], .004, 'plastic', 5, bend=.2)
    wheelchair(-10.4, -26.2, .55); trolley(-8.6, -25.2, 1.45); s.locker(-11.2, -18.4, PI/2+.18, True, 'paint'); s.lathe([(.001, 0), (.13, 0), (.135, .05), (.13, .3), (.07, .37), (.03, .38), (.03, .43), (.001, .43)], 'glass', (-9.0, -19.4, .13), V(1, .5, 0), seg=18)
    s.crate(-8.5, -28.6, 0, .1, .75, .6, .55, 'plastic'); s.box((-8.55, -20.8, .3), (.6, .6, .6), 'paint_dark', .02); s.solid(-8.85, -21.1, -8.25, -20.5, 0, .6); s.chair(-8.5, -4.2, -1.2); s.chair(-8.6, -5.0, -1.7); s.chair(-9.4, -7.6, .4, True); s.box((-11.5, -28.9, .4), (.35, .3, .8), 'plastic', .02); s.solid(-11.7, -29.1, -11.3, -28.7, 0, .8)
    s.lathe([(.001, 0), (.07, 0), (.075, .02), (.075, .38), (.05, .44), (.02, .46), (.02, .52), (.001, .52)], 'paint_red', (-11.72, -27.4, .0), seg=14); s.tube([(-11.72, -27.4, .5), (-11.6, -27.4, .54), (-11.58, -27.4, .3)], .01, 'rubber', 5, bend=.04)
    with s.at((-11.35, -21.3, 0), a=-.5): # a sewn toy left against the wall
        s.ball((0, 0, .13), (.1, .085, .12), 'plush', 14); s.ball((0, -.02, .3), .078, 'plush', 14); [s.ball((q*.06, -.01, .37), (.03, .018, .03), 'plush', 8) for q in (-1, 1)]; s.ball((0, -.09, .285), (.035, .03, .028), 'fabric', 8); [s.ball((q*.028, -.088, .325), .009, 'black', 6) for q in (-1, 1)]; [s.tube([(q*.08, -.01, .2), (q*.13, -.07, .11)], (.03, .035), 'plush', 8) for q in (-1, 1)]; [s.tube([(q*.05, -.03, .05), (q*.09, -.17, .04)], (.035, .045), 'plush', 8) for q in (-1, 1)]
    # rooms
    bed(-15.6, -4.3, PI/2); bed(-15.6, -7.2, PI/2, False); ivstand(-14.3, -3.7); trolley(-13.2, -8.1, 0); s.desk(-15.9, -13.9, 0, 1.5); s.crt(-15.7, -13.9, .75, .1); s.chair(-15.6, -13.0, 2.8); [s.locker(-16.95, y, PI/2) for y in (-9.4, -9.9, -10.4)]
    bed(-16.6, -17.8, 0); ivstand(-15.9, -18.8); wheelchair(-13.6, -19.6, 2.6); s.box((-14.7, -15.3, .45), (1.2, .5, .9), 'paint_white', .02); s.solid(-15.3, -15.55, -14.1, -15.05, 0, .9); bed(-14.9, -24.8, .25); bed(-16.7, -24.0, 0, False); trolley(-13.1, -21.8, 1.5)
    s.gauge('W', -17.24, -11.8, 1.55, .13)
    for (a, b), c, P, gr, e in zip(RM, ((.7, .9, .75), (.75, .85, 1), (.6, .8, 1), (.95, .8, .6)), (9, 12, 7, 8), (0, 1, 0, 0), ('e_dim0', 'e_white1', 'e_dim0', 'e_dim0')): s.box((-14.75, (a+b)/2, 2.78), (1.2, .3, .05), 'plastic'); s.quad((-14.75, (a+b)/2, 2.75), X, -Y, 1.1, .24, e); s.light('ward', (-14.75, (a+b)/2, 2.7), c, P, gr, 1.1, 'area', size_y=.3)
    s.box((-10, -29.86, 2.62), (.72, .1, .3), 'paint_dark', .01); s.quad((-10, -29.8, 2.62), -X, Z, .66, .25, 'e_exit0', ((0, 0), (1, 1))); s.light('exit', (-10, -29.5, 2.5), (1, .2, .12), 2.2, 0, .5, 'area', d=(0, 1, -.4))
    s.doorway('N', -10, -.25, 2, 2.35, 'door_green'); s.doorway('S', -10, -30, 2.2, 2.35, 'door_green'); s.doorway('E', -8, -14, 1.4, 2.3, 'door_green'); s.decal(15, (-8.015, -11.9, 1.75), Y, Z, .9, .9)
    s.papers(-11.8, -29, -8.2, -1, 60); [s.papers(-17, a+.2, -12.5, b-.2, 9) for a, b in RM]; s.heap(-8.7, -10.6, .6, .9, .16, 14, .03, .1); s.heap(-11.4, -2.6, .5, .7, .14, 12, .03, .1)
    s.decal(1, (-11.99, -21.9, .75), Y, Z, 1.3, 1.3); s.decal(0, (-10.9, -20.2, .006), X, Y, 1.8, 1.8); s.decal(3, (-9.3, -24.2, .006), X, Y, 1.3, 1.3); s.decal(2, (-9.2, -13.8, .006), X, Y, 2.2, 2.2); s.decal(0, (-8.03, -18.2, 1.2), -Y, Z, .9, .9); s.decal(3, (-15.6, -5.8, .006), X, Y, 1.2, 1.2); s.decal(2, (-15, -22, .006), X, Y, 1.7, 1.7)
    for p in ((-16.4, -3.4, .02), (-15.9, -13.65, .76), (-14.7, -15.35, .92), (-13.0, -25.9, .02)): s.pt('item', *p)
    s.pt('item', -8.55, -20.8, .62); s.pt('note', -15.5, -14.0, .76); s.pt('note', -14.4, -15.3, .92); s.pt('lurk', -10, -29, 0); s.pt('lurk', -16.6, -20.1, 0); s.pt('lurk', -11.4, -1.2, 0); s.pt('lurk', -16.7, -26, 0)
    return s

def archive():
    s = Sec('archive', (-7.75, -24, 5.75, -4)); g = s.rng; h = 3.0
    s.room(-7.75, -24, 5.75, -4, h, 'concrete', 'corefloor', 'concrete', {'W': [(-14.7, 0, -13.3, 2.3)], 'E': [(-9.7, 0, -8.3, 2.3)]})
    s.doorway('W', -7.75, -14, 1.4, 2.3); s.doorway('E', 5.75, -9, 1.4, 2.3)
    def shelf(x, y, L, full=.8): # double sided rack along y
        H = 2.4
        for q in np.arange(-L/2, L/2+.01, L/round(L/1.2)): [s.box((x+p*.3, y+q, H/2), (.04, .04, H), 'paint', .003, sub=.8) for p in (-1, 1)]
        for z in (.12, .68, 1.24, 1.8, 2.36): s.box((x, y, z), (.66, L, .03), 'paint', .004, sub=.7)
        for z in (.135, .695, 1.255, 1.815):
            q = -L/2+.25
            while q < L/2-.2:
                w = g.uniform(.26, .4)
                if g.random() < full: s.carton(x+g.uniform(-.06, .06), y+q, z, PI/2*g.choice((1, -1))+g.uniform(-.07, .07), w, g.uniform(.4, .56), g.uniform(.22, .36))
                elif g.random() < .6: n = g.randint(3, 7); [s.box((x-.12, y+q-.1+k*.045, z+.15), (.24, .035, .3), g.choice(('paint_red', 'paint_dark', 'paper', 'paint')), .003, sub=1) for k in range(n)]
                q += w+.06
        s.solid(x-.33, y-L/2-.02, x+.33, y+L/2+.02, 0, 2.4)
    for x in (-5.6, -3.4, -1.2, 1.0): shelf(x, -8.0, 5.6); shelf(x, -19.6, 6.4, .7)
    shelf(4.2, -19.6, 6.4); s.desk(3.6, -12.7, PI/2, 1.6); s.crt(3.75, -12.5, .75, PI/2+PI+.15, 'e_static0'); s.chair(2.8, -12.7, -1.4); s.light('crt', (3.3, -12.5, 1.0), (.5, .9, .7), 1.6, 0, .2, 'area', d=(-1, 0, 0))
    with s.at((3.5, -13.25, .75)): s.lathe([(.001, 0), (.08, 0), (.08, .015), (.012, .03), (.01, .3), (.001, .3)], 'steel', seg=14); s.lathe([(.1, .27), (.07, .34), (.001, .36)], 'paint', seg=14); s.ball((0, 0, .29), .035, 'e_green0', 8); s.light('desk', (0, 0, .24), (.75, 1, .55), 5, 0, .08, 'spot', angle=2.7)
    for x, y, em, col, P, gr in ((-2.3, -13.9, 'e_warm0', (1, .74, .4), 26, 0), (2.2, -7.8, 'e_warm1', (1, .7, .36), 24, 1), (-4.5, -19.4, 'e_warm0', (1, .72, .38), 16, 0), (2.4, -21.5, 'e_warm3', (1, .8, .5), 24, 3), (-6.6, -6.4, 'black', 0, 0, 0)):
        with s.at((x, y, h)): s.tube([(0, 0, 0), (0, 0, -.5)], .006, 'rubber', 5); s.lathe([(.02, -.6), (.025, -.5), (.001, -.49)], 'black', seg=10); s.ball((0, 0, -.645), (.042, .042, .055), em, 12); P and s.light('bulb', (0, 0, -.66), col, P, gr, .06, 'point')
    s.light('fill', (-1, -14, 2.8), (.8, .85, .55), 4, 0, 8, 'area', size_y=14)
    s.lathe([(.06, 0), (.05, .09), (.001, .12)], 'e_red2', (5.5, -14, 2.4), -X, seg=12); s.light('alarm', (5.2, -14, 2.4), (1, .05, .02), 34, 2, .1, 'point')
    for y in (-6.5, -11, -16.5, -22): s.beam((-7.75, y, h-.12), (5.75, y, h-.12), 'paint_dark', .2, .24)
    s.pipe([(-7.4, -4, 2.6), (-7.4, -24, 2.6)], .1, 'pipe', 12, fl=[(0, .2), (0, .7)]); s.pipe([(5.4, -10.5, 2.5), (5.4, -24, 2.5)], .07, 'pipe', 10, fl=[(0, .4)]); s.box((-2.3, -14.6, h-.3), (10, .5, .32), 'steel', .01, sub=.7)
    for x, y in ((-6.9, -12), (-6.8, -16.2), (5, -4.6), (5.2, -5.2), (4.7, -23.3), (0, -12.1)): [s.carton(x+g.uniform(-.05, .05), y+g.uniform(-.05, .05), z*.27, g.uniform(-.3, .3)) for z in range(g.randint(1, 3))]; s.solid(x-.3, y-.3, x+.3, y+.3, 0, .5)
    s.crate(-6.9, -22.8, 0, .1, .9, .7, .6); s.papers(-7.5, -23.6, 5.5, -4.3, 260); s.papers(-3, -16, 4, -11, 60); s.decal(15, (-7.735, -11.6, 1.7), Y, Z, 1.2, 1.2); s.decal(2, (-2, -14, .006), X, Y, 2.6, 2.6); s.decal(1, (3, -10.7, .007), X, Y, 1.5, 1.5)
    s.locker(-7.5, -17.6, PI/2); s.locker(-7.5, -18.1, PI/2)
    for p in ((-6.7, -4.6, .02), (3.4, -4.7, .02), (2.6, -23.4, .02), (-6.9, -22.8, .62), (-2.3, -23.4, .02)): s.pt('item', *p)
    s.pt('note', 3.6, -12.05, .76); s.pt('note', -2.3, -4.5, .02); s.pt('lurk', -7, -4.7, 0); s.pt('lurk', 2.6, -22.9, 0); s.pt('lurk', -4.5, -23.3, 0); s.pt('lurk', 2.6, -4.8, 0)
    return s

def pipes():
    s = Sec('pipes', (6, -14, 14, -.25)); g = s.rng; h = 3.7
    s.room(6, -14, 14, -.25, h, 'concrete', 'corefloor', 'concrete', {'N': [(9.2, 0, 10.8, 2.35)], 'S': [(9.3, 0, 10.7, 2.35)], 'W': [(-9.7, 0, -8.3, 2.3)]})
    s.doorway('N', 10, -.25, 1.6, 2.35); s.doorway('S', 10, -14, 1.4, 2.35, 'pipe'); s.doorway('W', 6, -9, 1.4, 2.3)
    # big runs: left and right walls, floor manifolds with hand wheels
    P = lambda pts, r, **k: s.pipe(pts, r, 'pipe', 18, **k)
    P([(6.4, -.4, 3.2), (6.4, -6.6, 3.2), (6.4, -6.6, .3)], .19, fl=[(0, .3), (0, .85), (1, .25), (1, .7)]); P([(6.75, -.4, 2.7), (6.75, -4.3, 2.7), (6.75, -4.3, .9), (6.75, -1.0, .9), (6.75, -1.0, 0)], .13, fl=[(0, .6), (1, .3), (1, .8), (2, .25), (2, .7)]); P([(6.35, -10.6, 0), (6.35, -10.6, 2.3), (6.35, -13.9, 2.3)], .16, fl=[(0, .35), (0, .8), (1, .5)])
    P([(13.45, -.4, 3.0), (13.45, -7.2, 3.0), (13.45, -7.2, 1.35), (12.6, -7.2, 1.35), (12.6, -7.2, 0)], .27, fl=[(0, .35), (0, .9), (1, .5), (3, .25), (3, .75)]); P([(13.5, -8.6, 0), (13.5, -8.6, 2.2), (13.5, -13.9, 2.2)], .2, fl=[(0, .3), (0, .75), (1, .4), (1, .8)]); P([(13.2, -1, .28), (13.2, -5.6, .28), (13.75, -5.6, .28)], .24, fl=[(0, .15), (0, .5), (0, .85)])
    P([(7.4, -14, 3.25), (7.4, -12.4, 3.25), (12.6, -12.4, 3.25), (12.6, -14, 3.25)], .12, fl=[(1, .25), (1, .75)]); P([(6, -7.6, 3.4), (14, -7.6, 3.4)], .1, fl=[(0, .3), (0, .6)]); P([(6, -3, 3.45), (14, -3, 3.45)], .07, fl=[(0, .5)])
    for c, ax, R in (((6.75+.25, -2.7, .9), X, .2), ((6.4+.34, -6.6, 1.55), X, .22), ((13.45-.42, -4.2, 3.0), -X, .2), ((12.6-.42, -7.2, .62), -X, .24), ((13.5-.34, -11, 2.2), -X, .2)): c = V(*c); s.tube([c-ax*.2, c], .03, 'steel', 8); s.wheel(c, ax, R, 'paint_red' if R > .21 else 'pipe')
    [s.solid(*q) for q in ((6, -6.9, 6.75, -6.3), (6.55, -4.5, 6.95, -.8), (6, -10.85, 6.6, -10.3), (12.25, -7.55, 14, -6.85), (12.9, -5.9, 14, -.8), (13.2, -8.9, 14, -8.3))]
    s.gauge('W', 6, -5.4, 1.6, .15, needle=.9); s.gauge('E', 14, -10, 1.55, .17, needle=-.8); s.gauge('E', 14, -10.5, 1.5, .11, needle=.3); s.junction('E', 14, -12.2, 1.4, .5, .7); s.conduit([(13.95, -12.2, 1.75), (13.95, -12.2, 3.6)]); s.conduit([(13.95, -12.35, 1.05), (13.95, -12.35, .1)])
    # tank
    with s.at((7.2, -12.6, 0)): s.lathe([(.001, 0), (.62, 0), (.64, .04), (.64, .08), (.6, .1), (.6, 1.6), (.64, 1.62), (.64, 1.68), (.6, 1.7), (.45, 1.95), (.15, 2.08), (.001, 2.1)], 'pipe', seg=26); s.bolts((0, 0, 1.68), Z, .62, 22, .012); s.pipe([(0, 0, 2.05), (0, 0, 3.6)], .08, 'pipe', 10, fl=[(0, .3)]); s.solid(-.6, -.6, .6, .6)
    # hatch frame, buttress ribs, rubble, vines
    for q in (-1, 1): s.box((10+q*.98, -13.88, 1.3), (.24, .24, 2.7), 'rustwall', .02); [s.box((10+q*.98, -13.72, z), (.2, .1, .1), 'rustwall', .02, R=rotx(.5)) for z in np.arange(.25, 2.5, .28)]
    s.box((10, -13.88, 2.72), (2.3, .26, .26), 'rustwall', .02); s.beam((6, -12, h-.16), (14, -12, h-.16), 'paint_dark'); s.beam((6, -5, h-.16), (14, -5, h-.16), 'paint_dark'); s.box((8.0, -11.6, 1.8), (.2, .2, 3.6), 'pipe', .015); s.solid(7.88, -11.72, 8.12, -11.48); s.box((8.0, -11.6, 3.2), (.34, .34, .3), 'pipe', .02)
    s.heap(7.1, -8.2+.9, .0, .0, 0, 0); s.heap(7.3, -11.3, 1.0, 1.0, .35, 46); s.heap(12.9, -10.2, 1.1, 2.4, .45, 90, .05, .3); s.heap(12.6, -13.1, 1.2, .8, .3, 34); s.heap(8.1, -3.8, .7, 1.4, .12, 30, .03, .12); s.heap(11.9, -2.4, .7, 1.6, .16, 34, .03, .14); s.solid(12.3, -11.8, 14, -8.9, 0, .4); s.solid(12.1, -13.9, 14, -12.7, 0, .3); s.solid(6, -12, 7.6, -10.9, 0, .4)
    s.vines((12.6, -12.1, 3.55), 22, 1.7, .9); s.vines((8.2, -12.1, 3.55), 14, 1.2, .9); s.vines((13.4, -6.2, 3.6), 14, 1.3, .5); s.vines((6.3, -3.6, 3.6), 14, 1.6, .25); s.vines((6.5, -8, 3.6), 10, 1.0, .4); s.vines((10, -12.0, 3.5), 9, .45, 1.6); s.vines((6.4, -10.7, 2.4), 8, .8, .3)
    # lantern
    with s.at((10, -11.0, h)): s.tube([(0, 0, 0), (0, 0, -.3)], .012, 'steel', 6); s.lathe([(.1, -.34), (.05, -.28), (.001, -.27)], 'steel', seg=14); s.lathe([(.001, -.6), (.075, -.58), (.085, -.36), (.001, -.35)], 'e_warm0', seg=14); [s.tube([(.095*math.cos(k), .095*math.sin(k), -.34), (.085*math.cos(k), .085*math.sin(k), -.6)], .005, 'steel', 4) for k in np.arange(0, 6.2, PI/3)]; s.lathe([(.095, -.62), (.095, -.6), (.001, -.6)], 'steel', seg=14); s.light('lantern', (0, 0, -.7), (1, .78, .44), 62, 0, .12, 'point')
    s.bulkhead('E', 14, -6.2+.0, 2.35, (1, .74, .4), 16, 1, 'e_warm1'); s.striplight(10, -3.6, h-.4, 0, 1.3, 'e_white3', (1, .92, .75), 40, 3); s.light('hatch', (10, -13.6, 1.3), (.2, .7, .78), 9, 0, 1.1, 'area', d=(0, 1, 0), size_y=1.9); s.light('fill', (10, -5, 3.4), (.9, .7, .45), 5, 0, 5, 'area', size_y=8)
    s.lathe([(.06, 0), (.05, .09), (.001, .12)], 'e_red2', (6.05, -11.6+4.0, 2.7), X, seg=12); s.light('alarm', (6.4, -7.6, 2.7), (1, .05, .02), 34, 2, .1, 'point')
    s.decal(9, (8.55, -13.985, 1.7), -X, Z, .55, .55); s.decal(2, (9.6, -7, .006), X, Y, 2.6, 2.6); s.decal(2, (10.4, -12.4, .006), X, Y, 2, 2); s.papers(7.5, -12, 12, -1, 16); s.crate(8.1, -.75, 0, .05, .7, .6, .5); s.barrel(11.9, -.8, 0, 'paint_dark')
    for p in ((7.3, -.7, .02), (12.9, -6.2, .02), (6.4, -7.7, .02), (8.4, -13.5, .02), (11.4, -13.5, .02)): s.pt('item', *p)
    s.pt('note', 8.1, -.75, .52); s.pt('valve', 7.0, -2.7, .9); s.pt('valve', 6.74, -6.6, 1.55); s.pt('valve', 12.18, -7.2, .62); s.pt('lurk', 6.7, -13.4, 0); s.pt('lurk', 12, -4, 0); s.pt('lurk', 7.6, -8, 0)
    return s

def flooded():
    s = Sec('flooded', (8, -30, 18, -14.25)); g = s.rng; h = 3.1
    s.room(8, -30, 12, -14.25, h, 'rustwall', 'corefloor', 'rustwall', {'N': [(9.3, 0, 10.7, 2.35)], 'S': [(9.2, 0, 10.8, 2.35)], 'E': [(-24.6, 0, -22.4, 2.4)]}); s.room(12.25, -27, 18, -20, 2.9, 'rustwall', 'corefloor', 'rustwall', {'W': [(-24.6, 0, -22.4, 2.4)], 'E': [(-24.6, 0, -23.2, 2.35)]}); s.doorway('E', 18, -23.9, 1.4, 2.35, 'rustwall')
    s.doorway('N', 10, -14.25, 1.4, 2.35, 'pipe'); s.doorway('S', 10, -30, 1.6, 2.35); s.doorway('E', 12, -23.5, 2.2, 2.4, 'rustwall'); s.box((12.13, -23.5, 0), (.3, 2.2, .03), 'steel')
    # hull ribs and plates
    for y in np.arange(-16, -29.9, -2.3):
        if abs(y+23.5) > 1.3: s.box((11.88, y, h/2), (.24, .16, h), 'rustwall', .015); s.box((11.75, y, h/2), (.03, .3, h), 'rustwall', .006); s.solid(11.72, y-.15, 12, y+.15)
        s.box((8.12, y, h/2), (.24, .16, h), 'rustwall', .015); s.box((8.25, y, h/2), (.03, .3, h), 'rustwall', .006); s.solid(8, y-.15, 8.28, y+.15); s.box((10, y, h-.1), (4, .16, .2), 'rustwall', .015); [s.lathe([(.015, 0), (.001, .012)], 'steel', (8.268, y+q*.11, z), X, seg=5) for q in (-1, 1) for z in np.arange(.2, 3, .3)]
    # round pressure hatch on the right wall, instrument housings
    with s.wall('E', 12, -18.3): s.lathe([(1.05, 0), (1.05, .1), (.92, .12), (.9, .05), (.001, .05)], 'rustwall', (0, 0, 1.45), Y, seg=36); s.lathe([(.88, .05), (.82, .16), (.4, .24), (.001, .26)], 'rustwall', (0, 0, 1.45), Y, seg=36); s.bolts((0, .1, 1.45), Y, .985, 20, .022); s.wheel((0, .36, 1.45), Y, .3, 'pipe', .017); s.box((1.02, .1, 1.45), (.3, .2, .34), 'steel', .02); s.box((-1.0, .1, 1.7), (.22, .22, .5), 'steel', .02); s.tube([(.0, .2, 1.45), (0, .36, 1.45)], .035, 'steel', 8)
    s.gauge('E', 12, -20.4, 1.35, .2, needle=-.9); s.tube([(11.86, -20.4, 1.15), (11.86, -20.4, .3), (11.6, -20.5, .1)], .025, 'steel', 7, bend=.08); s.gauge('E', 12, -26.2, 1.6, .14); 
    with s.wall('W', 8, -17.6): s.box((0, .22, 1.25), (1.1, .44, 1.5), 'rustwall', .025); s.box((0, .455, 1.35), (.9, .03, 1.1), 'paint_dark', .012); [s.box((-.33+k*.16, .475, .95), (.05, .02, .05), ('e_red0' if k == 1 else 'black'), .006) for k in range(5)]; s.solid(-.55, 0, .55, .46, 0, 2)
    with s.at((8.475, -17.6, 1.5)): s.lathe([(.2, 0), (.2, .05), (.17, .065), (.165, .04), (.001, .04)], 'steel', d=X, seg=28); s.lathe([(.162, .042), (.001, .045)], 'e_gauge0', d=X, seg=24); s.box((.052, .02, .05), (.004, .008, .13), 'black', 0, R=rotx(.4))
    s.light('gauge', (8.75, -17.6, 1.5), (.35, .95, .85), 1.2, 0, .2, 'area', d=(1, 0, 0))
    s.pipe([(8.3, -14.4, 2.6), (8.3, -29.8, 2.6)], .1, 'pipe', 12, fl=[(0, .15), (0, .5), (0, .8)]); s.pipe([(8.35, -19.2, 2.55), (8.35, -19.2, 1.2), (8.75, -19.2, 1.0)], .07, 'pipe', 10, fl=[(0, .6)]); s.pipe([(8.4, -24, .22), (8.4, -29.6, .22)], .14, 'pipe', 14, fl=[(0, .3), (0, .8)]); s.pipe([(11.6, -14.6, 2.75), (11.6, -21.6, 2.75)], .06, 'pipe', 9, fl=[(0, .5)]); s.pipe([(11.7, -28.8, .1), (11.0, -27.4, .12)], .07, 'pipe', 10); s.solid(8, -29.8, 8.6, -23.8, 0, .4)
    for _ in range(22): x = g.choice((8.6, 11.4))+g.uniform(-.3, .3); y = g.uniform(-29, -16); s.cable((x, y, h-.15), (x+g.uniform(-.5, .5), y+g.uniform(-2.4, 2.4), h-.15), g.uniform(.3, 1.2), g.choice((.01, .014, .02)))
    for x, y, l in ((8.8, -16.6, .9), (9.0, -16.8, .6), (11.3, -17.2, .8), (11.2, -19.4, 1.1), (9.1, -21.7, 1.2), (10.8, -25, .9), (8.7, -28, 1.3)): s.hang((x, y, h-.1), l, .012)
    for y0, y1 in ((-16.2, -17.6), (-20.6, -22.2), (-25.2, -28)): s.tube([(11.6, y0, .06), (11.3, (y0+y1)/2, .05), (11.65, y1, .07)], .035, 'rubber', 7, bend=.5)
    # cold tubes: hanging at an angle
    s.striplight(8.75, -18.9, 2.5, PI/2-.15, .9, 'e_cyan0', (.18, .72, 1), 34, 0, .5); s.striplight(11.35, -22.0+.2, 2.55, PI/2+.12, .9, 'e_cyan1', (.18, .72, 1), 34, 1, -.45); s.striplight(8.8, -26.4, 2.6, PI/2, .9, 'e_cyan0', (.2, .75, 1), 30, 0, .15); s.striplight(10, -29.2, 2.8, 0, 1.2, 'e_cyan0', (.3, .78, 1), 60, 0); s.striplight(15.1, -23.5, 2.7, .1, 1.2, 'e_cyan1', (.25, .85, .8), 30, 1, .1); s.light('fill', (10, -22, 2.8), (.2, .55, .8), 5, 0, 3, 'area', size_y=12)
    s.striplight(10, -16, 2.85, 0, 1.2, 'e_white3', (.6, .9, 1), 24, 3)
    s.lathe([(.06, 0), (.05, .09), (.001, .12)], 'e_red2', (8.05, -22.6, 2.4), X, seg=12); s.light('alarm', (8.4, -22.6, 2.3), (1, .05, .02), 34, 2, .1, 'point')
    # drowned laboratory
    s.desk(17.3, -21.5, -PI/2, 1.8); s.crt(17.4, -21.8, .75, -PI/2, 'e_static0'); s.locker(17.7, -25.9, -PI/2, mat='rustwall'); s.locker(17.7, -26.4, -PI/2, mat='rustwall'); s.barrel(12.9, -26.3, 0, 'paint_yellow'); s.barrel(13.6, -26.5, 0, 'paint_dark'); s.barrel(14.4, -25.7, 1.2, 'paint_yellow', True)
    for x in (13.4, 14.8, 16.2): s.lathe([(.001, 0), (.45, 0), (.47, .06), (.47, .2), (.42, .22)], 'rustwall', (x, -20.65, 0), seg=24); s.lathe([(.4, .2), (.4, 2.2)], 'glass_dirty', (x, -20.65, 0), seg=24); s.lathe([(.47, 2.2), (.47, 2.45), (.3, 2.6), (.001, 2.62)], 'rustwall', (x, -20.65, 0), seg=24); s.pipe([(x, -20.65, 2.6), (x, -20.65, 2.9)], .08, 'pipe', 9); s.solid(x-.45, -21.1, x+.45, -20.2)
    s.light('crt', (16.9, -21.8, 1), (.4, .85, .9), 2, 0, .25, 'area', d=(-1, 0, 0)); s.box((15.3, -24.9, .16), (.9, .5, .3), 'steel', .02, R=rotz(.5)); s.papers(12.6, -26.6, 17.6, -21.3, 30, .05); s.papers(8.6, -29, 11.4, -15, 26, .05); s.heap(11.4, -28.4, .5, .9, .2, 18, .05, .16)
    for p in ((17.3, -21.0, .76), (12.7, -20.4+.0, .06), (16.9, -26.5, .06), (11.5, -16.9+.3, .06), (8.6, -23.2, .06)): s.pt('item', *p)
    s.pt('note', 17.2, -22.2, .76); s.pt('note', 15.3, -24.9, .33); s.pt('lurk', 10, -29.2, 0); s.pt('lurk', 17, -24.5, 0); s.pt('lurk', 9, -15, 0)
    return s

def core():
    s = Sec('core', (-14, -50, 14, -30.25)); g = s.rng; h = 6.4
    s.surf((-14, -30.25, h), X, -Y, 28, 19.75, 'darkmetal', [(12.6, 3.55, 15.4, 6.35)]); s.room(-14, -50, 14, -30.25, h, 'darkmetal', 'corefloor', None, {'N': [(-11.1, 0, -8.9, 2.35), (9.2, 0, 10.8, 2.35)], 'E': [(-41.6, 0, -40.0, 2.35)]}); s.doorway('N', -10, -30.25, 2.2, 2.35); s.doorway('N', 10, -30.25, 1.6, 2.35); s.doorway('E', 14, -40.8, 1.6, 2.35)
    # stacked ceiling rings
    def rings(x, y, R, z, em, P, gr, col):
        with s.at((x, y, z)):
            pr = [(R*1.12, .0), (R*1.12, -.35), (R*1.02, -.5), (R*.98, -.36), (R*.86, -.42), (R*.84, -.62), (R*.74, -.7), (R*.72, -.5), (R*.6, -.55), (R*.57, -.78), (R*.46, -.84), (R*.43, -.62), (R*.3, -.66), (R*.27, -.86), (R*.2, -.88), (R*.18, -.8), (.001, -.8)]; s.lathe(pr[::-1], 'darkmetal', seg=56, flat=.7)
            s.lathe([(R*.17, -.83), (.001, -.84)][::-1], em, seg=30); th = np.linspace(0, 2*PI, 57); s.tube([(R*.66*math.cos(t), R*.66*math.sin(t), -.6) for t in th], .035, 'e_orange3' if gr != 0 else 'e_orange0', 6, step=9, caps=False); s.tube([(R*.38*math.cos(t), R*.38*math.sin(t), -.75) for t in th], .02, em, 6, step=9, caps=False)
            for k in range(40): a = k/40*2*PI; s.box((R*1.07*math.cos(a), R*1.07*math.sin(a), -.48), (.05, .1, .05), 'steel', .005, R=rotz(a))
            for k in range(8): a = k/8*2*PI+.2; s.box((R*.92*math.cos(a), R*.92*math.sin(a), -.42), (.3, .1, .1), 'steel', .01, R=rotz(a)); s.tube([(R*.5*math.cos(a), R*.5*math.sin(a), -.8), (R*.95*math.cos(a+.1), R*.95*math.sin(a+.1), -.5)], .02, 'rubber', 5, step=9)
            P and s.light('ring', (0, 0, -.95), col, P, gr, R*.5, 'area')
    rings(-2.6, -44.4, 3.0, h-.4, 'e_white0', 120, 0, (.86, 1, .9)); rings(-10.2, -44.9, 2.3, h-1.1, 'e_white3', 170, 3, (.95, 1, .9)); rings(9.8, -36.2, 2.2, h-1.3, 'e_white1', 70, 1, (.95, 1, .85)); rings(9.4, -45.6, 2.4, h-1.2, 'e_white3', 150, 3, (1, .95, .8))
    # wall pilasters with amber slits
    for side, xs, c in (('N', (-6.4, -2, 2.4, 6.6), -30.25), ('S', (-11.5, -7, -2.4, 2.4, 7, 11.5), -50)):
        for x in xs:
            with s.wall(side, x, c):
                s.box((0, .2, h/2-.4), (1.0, .4, h-.8), 'darkmetal', .03, sub=.8); s.box((0, .44, 2.6), (.5, .1, 3.4), 'darkmetal', .02, sub=.8); s.solid(-.5, 0, .5, .46)
                if x in (6.6, -7, 2.4, 11.5): [s.box((0, .5, 2.0+k*.42), (.14, .03, .36), 'e_amber0', .01) for k in range(4)]; s.light('slit', (0, .7, 2.7), (1, .66, .3), 15, 0, .2, 'area', d=(0, -1 if side == 'N' else 1, 0), size_y=1.7)
                [s.box((q*.38, .43, .5+k*.6), (.08, .06, .3), 'steel', .01) for q in (-1, 1) for k in range(8)]
    for side, ys, c in (('W', (-34, -38.5, -43, -47.4), -14), ('E', (-34, -38.5, -43, -47.4), 14)):
        for y in ys:
            with s.wall(side, c, y):
                s.box((0, .2, h/2-.4), (1.0, .4, h-.8), 'darkmetal', .03, sub=.8); s.solid(-.5, 0, .5, .4); s.lathe([(.5, 0), (.5, .12), (.38, .16), (.36, .06), (.001, .06)], 'steel', (0, .4, 3.4), Y, seg=22); [s.tube([(q*.3, .45, .1), (q*.3, .45, 2.7), (q*.2, .42, 3.0)], .05, 'pipe', 8, bend=.15) for q in (-1, 1)]
                if y in (-38.5, -47.4): [s.box((0, .43, 1.1+k*.36), (.16, .04, .3), 'e_amber0', .01) for k in range(4)]; s.light('slit', (0, .7, 1.7), (1, .62, .26), 13, 0, .2, 'area', d=(1 if side == 'W' else -1, 0, 0), size_y=1.4)
    # containment tank on a rolling bed
    TX, TY = -3.2, -39.6
    with s.at((TX, TY, 0), a=.18):
        # stepped plinth; four listening horns lean in towards the glass
        s.box((0, 0, .2), (4.5, 2.9, .4), 'concrete', .04, sub=.5); s.box((0, 0, .6), (4.0, 2.4, .42), 'concrete', .04, sub=.5); s.box((0, 0, 1.05), (3.7, 2.1, .5), 'darkmetal', .03, sub=.5); [s.box((x, q*1.07, 1.05), (.12, .06, .52), 'steel', .01) for x in np.arange(-1.6, 1.7, .4) for q in (-1, 1)]
        for p in (-1, 1):
            for q in (-1, 1):
                hp = V(p*2.75, q*1.75, 1.9); hd = nrm(V(-p*.9, -q*.62, .12)); s.lathe([(.05, -.9), (.07, -.5), (.12, -.15), (.22, .15), (.42, .38), (.6, .46), (.62, .48), (.59, .475), (.4, .4), (.2, .17), (.1, -.15), (.03, -.5)], 'brass', hp, hd, seg=30); s.tube([hp-hd*.85, hp-hd*1.15-Z*.25, V(p*3.0, q*1.95, .9), V(p*3.0, q*1.95, .04)], .05, 'pipe', 10, bend=.2); s.lathe([(.001, 0), (.28, 0), (.26, .05), (.08, .08), (.06, .2)], 'steel', (p*3.0, q*1.95, 0), seg=18); s.solid(p*3.0-.25, q*1.95-.25, p*3.0+.25, q*1.95+.25)
        for p in (-1, 1):
            for q in (-1, 1): s.box((p*1.75, q*.95, 2.35), (.09, .09, 2.2), 'steel', .01)
        for z in (1.32, 3.42): [s.box((0, q*.95, z), (3.5, .1, .1), 'steel', .01) for q in (-1, 1)]; [s.box((p*1.75, 0, z), (.1, 1.9, .1), 'steel', .01) for p in (-1, 1)]
        s.box((0, 0, 3.5), (3.7, 2.05, .12), 'darkmetal', .02, sub=.5); s.quad((0, -.93, 2.38), X, Z, 3.4, 2.0, 'glass', two=True); s.quad((0, .93, 2.38), -X, Z, 3.4, 2.0, 'glass', two=True); s.quad((1.73, 0, 2.38), Y, Z, 1.8, 2.0, 'glass', two=True); s.quad((-1.73, 0, 2.38), -Y, Z, 1.8, 2.0, 'glass', two=True)
        s.box((0, 0, 1.85), (3.38, 1.8, 1.0), 'tankwater', 0, sub=.3)
        # what is left of the first listener: a seated husk grown over with roots
        s.tube([(-.2, 0, 1.4), (-.1, 0, 1.95), (.05, 0, 2.35)], (.32, .36, .2), 'rubble', 14); s.ball((.12, -.05, 2.62), (.2, .19, .25), 'rubble', 16); s.tube([(.0, .28, 2.3), (.35, .5, 1.95), (.7, .3, 1.75)], (.1, .07, .05), 'rubble', 9, bend=.15); s.tube([(.0, -.28, 2.3), (.4, -.55, 2.0), (.85, -.4, 1.8)], (.1, .07, .05), 'rubble', 9, bend=.15)
        for k in range(26): a = g.uniform(0, 6.28); s.tube([(.1+.15*math.cos(a), .15*math.sin(a), g.uniform(2.3, 2.8)), (.1+.5*math.cos(a+.4), .5*math.sin(a+.4), g.uniform(1.9, 2.9)), (g.uniform(-1.5, 1.5), g.uniform(-.8, .8), g.choice((1.4, 3.35)))], g.uniform(.008, .025), 'leaf', 5, bend=.3)
        s.light('tank', (0, 0, 3.3), (.35, 1, .55), 42, 0, 1.6, 'area'); s.quad((0, 0, 3.43), X, -Y, 2.6, .3, 'e_green0'); [s.tube([(x, .9, 3.5), (x+.3, 1.6, 4.4), (x*.4, 1.0, 5.5)], .05, 'rubber', 7, bend=.5) for x in (-1.2, -.7, .9)]
        s.solid(-2.25, -1.45, 2.25, 1.45, 0, 3.5)
    # generator: horizontal turbine with a ring of status lamps facing the hall
    GX, GY = 4.6, -40.4
    with s.at((GX, GY, 0), a=-.12):
        ax = X; prof = [(.001, -2.9), (.5, -2.9), (.95, -2.75), (1.1, -2.5), (1.0, -2.3), (.95, -1.5), (.82, -1.2), (.82, -.4), (.78, -.35)]; s.lathe(prof, 'darkmetal', (0, 0, 1.75), ax, seg=36); s.lathe([(.78, .85), (.84, .9), (.9, 1.0), (.95, 2.2), (1.12, 2.4), (1.12, 2.75), (.9, 2.95), (.4, 3.0), (.001, 3.0)], 'darkmetal', (0, 0, 1.75), ax, seg=36); s.lathe([(.6, -.4), (.6, .9)], 'e_cyan3', (0, 0, 1.75), ax, seg=26)
        for k in range(22): a = k/22*2*PI; s.box((.25, math.cos(a)*.7, 1.75+math.sin(a)*.7), (1.24, .05, .09), 'steel', .006, R=rotx(a)); s.box((-1.9, math.cos(a)*.99, 1.75+math.sin(a)*.99), (.9, .06, .07), 'steel', .008, R=rotx(a)); s.box((1.6, math.cos(a)*.95, 1.75+math.sin(a)*.95), (1.0, .06, .05), 'steel', .008, R=rotx(a))
        for x in (-2.4, -1.2, 1.1, 2.4): s.lathe([(1.02, -.05), (1.08, -.05), (1.08, .05), (1.02, .05)], 'steel', (x, 0, 1.75), ax, seg=36, flat=.9); s.bolts((x+.05, 0, 1.75), ax, 1.05, 20, .015)
        for x in (-1.9, 1.7): s.box((x, 0, .45), (.5, 1.5, .9), 'darkmetal', .03); s.box((x, 0, .06), (.8, 1.9, .12), 'steel', .02)
        s.lathe([(.56, 0), (.56, .12), (.48, .16), (.46, .1), (.001, .1)], 'darkmetal', (.3, -.86, 1.75), -Y, seg=30)
        s.box((.3, -1.2, .5), (1.5, .55, .5), 'darkmetal', .03); s.box((.3, -1.2, .78), (1.4, .5, .08), 'steel', .01); s.pipe([(-2.9, 0, 1.75), (-3.6, 0, 1.75), (-3.9, .3, .1)], .14, 'pipe', 12, fl=[(0, .5)]); s.solid(-2.95, -1.0, 3.05, 1.0, 0, 3); s.solid(-.45, -1.48, 1.05, -.9, 0, .8)
        s.light('gen', (.25, -.9, 1.9), (.12, .85, 1), 34, 3, .8, 'area', d=(0, -1, 0)); s.light('genidle', (.3, -1.2, 1.75), (.1, .7, .85), 3.5, 0, .5, 'area', d=(0, -1, 0)); s.pt('generator', .3, -1.75, 1.2); s.pt('ring', .3, -1.0, 1.75)
        for q in (-1.6, 2.0): s.tube([(q, 0, 2.7), (q+.3, .3, 4.2), (q, .8, 6.0)], .07, 'rubber', 8, bend=.6)
    # control console: the final decision is made here
    with s.at((0, -47.2, 0), a=0):
        s.box((0, 0, .5), (3.2, .9, 1.0), 'darkmetal', .03, sub=.6); s.box((0, .12, 1.08), (3.1, .7, .1), 'steel', .01, R=rotx(-.25), sub=.6); s.box((0, -.4, 1.5), (3.2, .2, 1.1), 'darkmetal', .03, sub=.6)
        for k in range(3): s.box((-1.05+k*1.05, -.28, 1.6), (.9, .06, .66), 'black', .02); s.quad((-1.05+k*1.05, -.245, 1.6), -X, Z, .82, .58, ('e_static3', 'e_static0', 'e_static3')[k])
        for k in range(26): s.box((-1.4+(k % 13)*.23, .05+.2*(k//13), 1.17-.05*(k//13)), (.06, .05, .03), g.choice(('paint_red', 'plastic', 'e_amber3', 'black', 'e_green3')), .006)
        for q in (-.35, .35): s.lathe([(.001, 0), (.2, 0), (.2, .02), (.06, .025), (.055, .05), (.001, .05)], 'steel', (q, -.27, 2.32), Y, seg=24)
        s.box((0, -.34, 2.3), (1.3, .14, .56), 'steel', .02); s.light('console', (0, .1, 1.6), (.5, .85, .8), 5, 0, .8, 'area', d=(0, 1, 0)); s.solid(-1.65, -.55, 1.65, .5, 0, 1.6); s.pt('console', 0, .95, 1.1)
    # lockdown, cases, reels, scrap, straw
    for x, y in ((-13.6, -36), (13.6, -41), (0, -49.7)): s.lathe([(.09, 0), (.075, .12), (.001, .16)], 'e_red2', (x, y, 4.4), Z, seg=12); s.light('alarm', (x*.94, y*.985, 4.3), (1, .05, .02), 120, 2, .2, 'point')
    s.light('fill', (0, -40, 5), (.75, .85, .55), 16, 0, 12, 'area', size_y=9)
    for x, y, a, w, d, hh, m in ((-9.5, -34.6, .1, 1.5, .8, .55, 'darkmetal'), (-9.3, -34.5, .15, 1.4, .7, .4, 'steel'), (11.8, -48, -.1, 1.6, 1.0, .8, 'darkmetal'), (11.9, -33.2, .1, 1.2, .8, .7, 'darkmetal'), (-12.2, -45.4, 1.5, 1.4, .8, .7, 'darkmetal')):
        with s.at((x, y, .55 if hh == .4 else 0), a=a): s.box((0, 0, hh/2), (w, d, hh), m, .03); [s.box((q*w*.36, 0, hh/2), (.08, d+.03, hh+.02), 'steel', .01) for q in (-1, 1)]; [s.box((q*w*.2, -d/2-.015, hh*.75), (.12, .03, .08), 'steel', .006) for q in (-1, 1)]; hh != .4 and s.solid(-w/2, -d/2, w/2, d/2, 0, hh)
    for _ in range(38):
        x, y = g.gauss(-3.4, 2.0), g.gauss(-42.2, .9); r, w = g.uniform(.07, .19), g.uniform(.05, .16); ax = nrm(V(g.uniform(-1, 1), g.uniform(-1, 1), g.choice((0, 0, 3)))); s.lathe([(r*.35, -w), (r, -w), (r, -w*.7), (r*.6, -w*.65), (r*.6, w*.65), (r, w*.7), (r, w), (r*.35, w)], g.choice(('pipe', 'darkmetal', 'steel')), (x, y, r*.8 if abs(ax[2]) < .5 else w), ax, seg=14, flat=.8)
    for x, y, r, n in ((-3.6, -42.6, 2.6, 900), (-7.4, -40.2, 1.8, 420), (1.2, -44.6, 2.4, 620), (7.6, -43.4, 2.2, 520), (-9, -37.4, 1.8, 330), (9.6, -39.4, 1.6, 260), (4.5, -36.3, 1.7, 260)): s.straw(x, y, r, n)
    for x0, y0, x1, y1 in ((-7, -36, 1.5, -44), (2.6, -39, 9, -47), (-12, -33, -6, -41)): m = V((x0+x1)/2+1, (y0+y1)/2, .03); s.tube([(x0, y0, .03), m, (x1, y1, .03)], .03, 'rubber', 6, bend=1.6)
    s.barrel(12.8, -35.2, 0, 'paint_dark'); s.barrel(12.9, -36, 0, 'paint_yellow'); s.barrel(-12.7, -31.4, 0, 'paint_dark'); s.box((-12.6, -48.6, .9), (1.4, 1.2, 1.8), 'darkmetal', .04); s.solid(-13.3, -49.2, -11.9, -48, 0, 1.8); s.papers(-12, -49, 12, -31, 40); s.decal(12, (-10, -30.26, 2.95), X, Z, .8, .8); s.decal(0, (-.8, -45.7, .006), X, Y, 1.9, 1.9); s.decal(2, (6, -36, .006), X, Y, 3, 3)
    for p in ((-12.9, -33, .02), (12.6, -46.6, .02), (-9.4, -48.9, .02), (6.3, -48.9, .02)): s.pt('item', *p)
    s.pt('note', 11.9, -33.2, .72); s.pt('note', -12.2, -45.4, .72); s.pt('lurk', -12.8, -49.3+1.9, 0); s.pt('lurk', 12.6, -44.8, 0); s.pt('lurk', 0, -32, 0); s.pt('architect', 0, -48.9+.6, 0)
    return s

def movable(): # doors, pickups, handheld tools: no baked light
    s = Sec('movable', (0, 0, 1, 1))
    def leaf(w, h, mat, win=None, t=.07, em=None, rib=True):
        s.box((0, 0, h/2), (w, t, h), mat, .012, sub=.5)
        for q in (-1, 1):
            if rib: s.box((0, q*(t/2+.008), .28), (w-.12, .02, .3), 'steel', .006); s.box((0, q*(t/2+.008), h-.16), (w-.12, .02, .16), mat, .006)
            if win: x, z, ww, hh = win; [s.box((x+p*(ww/2+.02), q*(t/2+.008), z), (.05, .025, hh+.09), 'steel', .006) for p in (-1, 1)]; [s.box((x, q*(t/2+.008), z+p*(hh/2+.02)), (ww, .025, .05), 'steel', .006) for p in (-1, 1)]; s.quad((x, q*(t/2+.004), z), X*q*-1, Z, ww, hh, em or 'glass_dirty')
            s.box((w/2-.12, q*(t/2+.035), 1.02), (.03, .07, .2), 'steel', .008); s.box((w/2-.12, q*(t/2+.01), 1.02), (.09, .02, .28), 'steel', .006)
    with s.dynamic('door_green', (0, 0, 0)): leaf(1.04, 2.3, 'door_green', (0, 1.62, .34, .46))
    with s.dynamic('door_ward', (0, 0, 0)): leaf(1.12, 2.14, 'door_green', (0, 1.6, .34, .46))
    with s.dynamic('door_steel', (0, 0, 0)): leaf(1.62, 2.34, 'paint'); [s.box((0, q*.05, 1.3), (1.3, .03, .1), 'steel', .01, R=roty(.5*p)) for q in (-1, 1) for p in (-1, 1)]
    with s.dynamic('door_lobby', (0, 0, 0)):
        for x in (-.62, .62): s.box((x, 0, 1.28), (.1, .06, 2.52), 'paint_dark', .01, sub=.6)
        for z, k in ((.13, .24), (1.05, .08), (2.5, .1)): s.box((0, 0, z), (1.16, .06, k), 'paint_dark', .01, sub=.6)
        s.quad((0, 0, 1.76), X, Z, 1.16, 1.36, 'glass_dirty', two=True); s.quad((0, 0, .63), X, Z, 1.16, .76, 'glass_dirty', two=True); [s.tube([(.5, q*.07, .8), (.5, q*.07, 1.4)], .015, 'steel', 7) for q in (-1, 1)]
    with s.dynamic('door_hatch', (0, 0, 0)): leaf(1.42, 2.34, 'rustwall', (0, 1.3, .9, 1.7), .11, 'e_water0', False); [s.box((q*.66, .07, z), (.1, .06, .16), 'steel', .01) for q in (-1, 1) for z in (.3, .9, 1.5, 2.1)]; s.wheel((.62-.15, .14, 1.05), Y, .11, 'steel', .01)
    with s.dynamic('boards', (0, 0, 0)): [s.box((0, k*.02, .5+k*.38), (1.7, .035, .17), 'wood', .006, R=roty(a)) for k, a in enumerate((.18, -.32, .1, -.15))]
    with s.dynamic('fuse', (0, 0, 0)): s.lathe([(.001, -.09), (.03, -.09), (.032, -.05), (.026, -.045), (.026, .045), (.032, .05), (.03, .09), (.001, .09)], 'steel', d=X, c=(0, 0, .034), seg=16); s.lathe([(.027, -.044), (.0275, .044)], 'e_fuse0', d=X, c=(0, 0, .034), seg=16)
    with s.dynamic('battery', (0, 0, 0)): s.box((0, 0, .035), (.13, .07, .07), 'paint_yellow', .008); s.box((0, 0, .074), (.12, .06, .01), 'black', .003); [s.lathe([(.008, 0), (.008, .015), (.001, .016)], 'steel', (q*.035, 0, .078), seg=8) for q in (-1, 1)]
    with s.dynamic('medkit', (0, 0, 0)): s.box((0, 0, .09), (.3, .2, .16), 'paint_red', .02); s.box((0, -.102, .09), (.1, .006, .03), 'paint_white', 0); s.box((0, -.102, .09), (.03, .006, .1), 'paint_white', 0); s.box((0, 0, .172), (.1, .03, .008), 'paint_white', 0); s.box((0, 0, .172), (.03, .1, .008), 'paint_white', 0); s.tube([(-.06, 0, .17), (-.06, 0, .2), (.06, 0, .2), (.06, 0, .17)], .008, 'black', 6, bend=.02)
    with s.dynamic('flare', (0, 0, 0)): s.tube([(-.13, 0, .02), (.1, 0, .02)], .018, 'paint_red', 10); s.tube([(.1, 0, .02), (.13, 0, .02)], .02, 'black', 10)
    with s.dynamic('note', (0, 0, 0)): s.quad((0, 0, .004), X, Y, .21, .297, 'decals', ((.252, .002), (.498, .248))); s.quad((.02, .01, .006), V(.97, .2, 0), V(-.2, .97, 0), .21, .297, 'decals', ((.252, .002), (.498, .248)))
    with s.dynamic('tape', (0, 0, 0)): 
        for z in (0, .02): s.lathe([(.02, z), (.13, z), (.13, z+.003), (.02, z+.003)], 'steel', seg=26)
        s.lathe([(.05, .003), (.11, .003), (.11, .02), (.05, .02)], 'pipe', seg=26); s.lathe([(.02, .0), (.045, 0), (.045, .024), (.02, .024)], 'plastic', seg=16)
    with s.dynamic('lamp_dot', (0, 0, 0)): s.lathe([(.05, 0), (.05, .02), (.035, .035), (.001, .04)], 'e_cyan', d=(0, -1, 0), seg=14)
    with s.dynamic('lever', (0, 0, 0)): s.box((0, .03, 0), (.18, .06, .3), 'paint_yellow', .012); s.tube([(0, .06, 0), (0, .12, .02), (0, .16, .2)], .014, 'steel', 8, bend=.03); s.ball((0, .16, .21), .028, 'paint_red', 10)
    with s.dynamic('valve', (0, 0, 0)): s.wheel((0, 0, 0), Y, .2, 'paint_red', .016)
    with s.dynamic('bolt', (0, 0, 0)): s.lathe([(.001, 0), (.022, 0), (.022, .015), (.011, .016), (.011, .08), (.001, .08)], 'steel', seg=6)
    with s.dynamic('flashlight', (0, 0, 0)): # points along -y
        s.lathe([(.001, -.12), (.017, -.12), (.019, -.115), (.019, .02), (.021, .03), (.021, .05), (.03, .075), (.031, .1), (.028, .102), (.026, .095), (.001, .085)], 'black', d=(0, -1, 0), seg=22, flat=.7); s.lathe([(.026, .09), (.001, .092)], 'e_lens', d=(0, -1, 0), seg=18); [s.lathe([(.0195, z), (.0205, z+.002), (.0195, z+.004)], 'black', d=(0, -1, 0), seg=16) for z in np.arange(-.1, 0, .012)]; s.box((0, -.03, .021), (.01, .016, .005), 'paint_red', .002)
    with s.dynamic('meter', (0, 0, 0)): # echo meter: a rugged handheld with a screen and two horns, screen faces +y/up
        s.box((0, 0, 0), (.092, .028, .15), 'paint_dark', .008); s.box((0, .0145, .025), (.078, .004, .066), 'black', .002); s.quad((0, .0172, .025), -X, Z, .07, .058, 'e_screen'); [s.box((-.024+k*.024, .016, -.035), (.014, .006, .009), ('paint_red', 'plastic', 'plastic')[k], .002) for k in range(3)]; s.box((0, .016, -.055), (.05, .006, .01), 'paint_yellow', .002)
        for q in (-1, 1): s.lathe([(.008, 0), (.01, .03), (.022, .05), (.024, .052), (.02, .05), (.006, .03)], 'steel', (q*.028, 0, .07), Z, seg=14); s.box((q*.05, 0, 0), (.012, .034, .12), 'rubber', .004)
    return s
SECTORS = dict(station=station, medical=medical, archive=archive, pipes=pipes, flooded=flooded, core=core, movable=movable)
import sectors_env as _env; SECTORS.update(_env.SECTORS); SECTORS.update(_env.richer(dict(SECTORS)))
