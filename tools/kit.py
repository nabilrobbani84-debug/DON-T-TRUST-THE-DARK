"""Small modelling kit. Architecture goes into a lightmap atlas ('arch'); dense props carry baked light per vertex ('props');
moving objects ('dyn') carry no baked light and are lit analytically at run time. Units are metres, Z up."""
import numpy as np, math, random
from contextlib import contextmanager
V = lambda *a: np.array(a, float)
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
# material: (metres per texture repeat, mean albedo used while baking)
MATS = {'floor_tile': (2.4, (.10, .095, .08)), 'wall_tile': (1.2, (.36, .34, .25)), 'hosp_wall': (3, (.27, .29, .26)), 'ceiling': (1.2, (.45, .43, .37)), 'hosp_floor': (2.4, (.27, .275, .27)),
        'concrete': (2.6, (.24, .21, .17)), 'rustwall': (2.2, (.16, .13, .11)), 'darkmetal': (2.0, (.13, .12, .095)), 'corefloor': (2.4, (.20, .18, .13)), 'rubble': (2.0, (.24, .19, .14)), 'wood': (1.6, (.24, .18, .12)),
        'fabric': (.6, (.40, .38, .33)), 'plastic': (.8, (.5, .48, .43)), 'steel': (1.2, (.36, .34, .33)), 'steel_train': (1.8, (.28, .29, .27)), 'paint': (1.2, (.10, .14, .095)), 'tankwater': (1, (.02, .08, .05)), 'door_green': (1.8, (.17, .21, .165)),
        'pipe': (1.2, (.22, .14, .1)), 'paint_white': (1.2, (.42, .41, .37)), 'paint_dark': (1.2, (.09, .085, .08)), 'paint_red': (1.0, (.3, .05, .03)), 'paint_yellow': (1.0, (.42, .29, .06)),
        'rubber': (1, (.02, .02, .02)), 'leaf': (1, (.05, .07, .025)), 'straw': (1, (.30, .21, .09)), 'paper': (1, (.5, .47, .39)), 'plush': (1, (.25, .12, .06)), 'glass': (1, (.03, .04, .04)), 'glass_dirty': (1, (.25, .27, .25)),
        'brass': (1.2, (.32, .22, .1)), 'black': (1, (.01, .01, .01)), 'decals': (1, (.2, .2, .2))}
MATS.update({'asphalt': (4, (.075, .072, .066)), 'brut': (4, (.17, .17, .165)), 'forest': (3, (.075, .068, .052)), 'moss': (2.5, (.13, .14, .10)), 'bark': (1, (.10, .08, .06)), 'terrazzo': (2.4, (.14, .135, .12)), 'container': (2.4, (.13, .08, .06)), 'hazard': (.8, (.2, .16, .05)),
             'needles': (1, (.03, .045, .025)), 'grass': (1, (.06, .06, .03)), 'fence': (.6, (.2, .19, .18)), 'decals2': (1, (.2, .2, .2)), 'bluetank': (1, (.05, .16, .22)), 'greentank': (1, (.03, .16, .07)), 'flesh': (1, (.2, .1, .08)), 'cavewall': (2.6, (.15, .125, .1)), 'cavefloor': (2.6, (.11, .095, .08)), 'pad': (3, (.15, .155, .155)), 'carpaint': (1.6, (.12, .1, .085))})
def emis(name): return name.startswith('e_')
def tile(m): return MATS[m][0] if m in MATS else 1.0

def rotz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def rotx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c.real]])
def roty(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def nrm(v): return v/(np.linalg.norm(v)+1e-12)
def frame(d): # rotation whose Z column is d
    d = nrm(np.asarray(d, float)); a = X if abs(d[2]) > .9 else Z; u = nrm(np.cross(a, d)); return np.stack([u, np.cross(d, u), d], 1)

class Bag:
    def __init__(s): s.v, s.n, s.uv, s.f, s.m, s.c = [], [], [], [], [], 0
    def add(s, v, n, uv, f, m):
        v = np.asarray(v, float); f = np.asarray(f, int).reshape(-1, 3); s.v.append(v); s.n.append(np.asarray(n, float)); s.uv.append(np.asarray(uv, float)); s.f.append(f+s.c); s.m += [m]*len(f); s.c += len(v)
    def arrays(s): return (np.concatenate(s.v), np.concatenate(s.n), np.concatenate(s.uv), np.concatenate(s.f), np.array(s.m)) if s.c else None

class Sector:
    def __init__(s, name, box): s.name, s.bounds = name, box; s.props = Bag(); s.quads = []; s.charts = []; s.lights = []; s.col = []; s.dyn = {}; s.M = [(np.eye(3), np.zeros(3))]; s.target = s.props; s.rng = random.Random(name); s.out = 0; s.sky = None; s.inst = {}; s.occ = []
    # --- transforms
    @contextmanager
    def at(s, p=(0, 0, 0), R=None, a=0, scale=1):
        R0, t0 = s.M[-1]; R = rotz(a) if R is None else R; s.M.append((R0@R*scale, R0@np.asarray(p, float)+t0)); yield; s.M.pop()
    @contextmanager
    def dynamic(s, name, origin, a=0, **meta):
        b = Bag(); old, m = s.target, s.M; s.target, s.M = b, [(np.eye(3), np.zeros(3))]; yield; s.target, s.M = old, m; s.dyn[name] = dict(bag=b, origin=tuple(origin), a=a, **meta)
    def emit(s, v, n, uv, f, m):
        R, t = s.M[-1]; k = np.linalg.norm(R[:, 0]); s.target.add(np.asarray(v)@R.T+t, np.asarray(n)@(R/k).T, uv, f, m)
    def solid(s, x0, y0, x1, y1, h0=0, h1=9, tag=None): # collision footprint in current frame (axis aligned after transform)
        R, t = s.M[-1]; c = np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]])@R.T+t; s.col.append([*c[:, :2].min(0).round(3).tolist(), *c[:, :2].max(0).round(3).tolist(), h0, h1]+([tag] if tag else []))
    # --- architecture (lightmapped)
    def surf(s, o, u, v, W, H, mat, holes=(), dens=1.0, vworld=True):
        o, u, v = map(lambda q: np.asarray(q, float), (o, u, v)); n = np.cross(u, v); us = sorted({0, W, *[h[0] for h in holes], *[h[2] for h in holes]}); vs = sorted({0, H, *[h[1] for h in holes], *[h[3] for h in holes]})
        us = [x for x in us if 0 <= x <= W]; vs = [x for x in vs if 0 <= x <= H]; ch = len(s.charts); s.charts.append((W*dens, H*dens)); T = tile(mat); au, av = np.abs(u), np.abs(v)
        for i in range(len(us)-1):
            for j in range(len(vs)-1):
                a, b, c, d = us[i], vs[j], us[i+1], vs[j+1]; mu, mv = (a+c)/2, (b+d)/2
                if any(h[0] < mu < h[2] and h[1] < mv < h[3] for h in holes): continue
                P = [o+u*p+v*q for p, q in ((a, b), (c, b), (c, d), (a, d))]; s.quads.append((np.array(P), n, np.array([[p@au, p@av] for p in P])/T, ch, np.array([[a/W, b/H], [c/W, b/H], [c/W, d/H], [a/W, d/H]]), mat))
    def strip(s, pts, H, mat, z0=0, dens=1.0): # vertical wall following a 2D polyline (left side is the visible side), one chart, smooth normals
        p = np.array(pts, float); seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)]); W = L[-1]; ch = len(s.charts); s.charts.append((W*dens, H*dens)); T = tile(mat)
        d = np.diff(p, axis=0)/seg[:, None]; fn = np.stack([d[:, 1], -d[:, 0], 0*seg], 1)
        for i in range(len(seg)):
            soft = lambda a, b: nrm(fn[a]+fn[b]) if 0 <= a < len(fn) and 0 <= b < len(fn) and fn[a]@fn[b] > .8 else fn[i]
            n0, n1 = soft(i-1, i), soft(i, i+1); P = np.array([[*p[i], z0], [*p[i+1], z0], [*p[i+1], z0+H], [*p[i], z0+H]])
            s.quads.append((P, np.array([n0, n1, n1, n0]), np.array([[L[i], z0], [L[i+1], z0], [L[i+1], z0+H], [L[i], z0+H]])/T, ch, np.array([[L[i]/W, 0], [L[i+1]/W, 0], [L[i+1]/W, 1], [L[i]/W, 1]]), mat))
    def room(s, x0, y0, x1, y1, h, wall, floor, ceil=None, holes={}, z0=0): # holes: side -> [(from, bottom, to, top)] along +x or +y
        W, D = x1-x0, y1-y0
        if floor: s.surf((x0, y0, z0), X, Y, W, D, floor)
        if ceil: s.surf((x0, y1, z0+h), X, -Y, W, D, ceil)
        hs = lambda k, off, L, flip: [((L-(b-off)) if flip else a-off, z, (L-(a-off)) if flip else b-off, t) for a, z, b, t in holes.get(k, [])]
        s.surf((x1, y0, z0), -X, Z, W, h, wall, hs('S', x0, W, True)); s.surf((x0, y1, z0), X, Z, W, h, wall, hs('N', x0, W, False))
        s.surf((x0, y0, z0), Y, Z, D, h, wall, hs('W', y0, D, False)); s.surf((x1, y1, z0), -Y, Z, D, h, wall, hs('E', y0, D, True))
        for k, (ax0, ax1, y, vert) in {'S': (x0, x1, y0, 0), 'N': (x0, x1, y1, 0), 'W': (y0, y1, x0, 1), 'E': (y0, y1, x1, 1)}.items():
            cut = sorted((a, b) for a, z, b, t in holes.get(k, []) if z < .5); p = ax0; T = .25; sgn = {'S': -1, 'W': -1, 'N': 1, 'E': 1}[k]
            for a, b in cut+[(ax1, ax1)]:
                if a > p+.01: lo, hi = sorted((y, y+sgn*T)); s.col.append([p, lo, a, hi, 0, 9] if not vert else [lo, p, hi, a, 0, 9])
                p = max(p, b)
    # --- props
    def box(s, c, d, mat, bev=.008, sub=.45, R=None):
        c, d = np.asarray(c, float), np.asarray(d, float)/2; b = min(bev, d.min()*.45); Vv, N, U, F = [], [], [], []; T = tile(mat); k = 0; R = np.eye(3) if R is None else R
        def grid(P, n, uvs, nu, nv):
            nonlocal k
            for j in range(nv+1):
                for i in range(nu+1): a, e = i/nu, j/nv; w = [(1-a)*(1-e), a*(1-e), a*e, (1-a)*e]; Vv.append(sum(w[q]*P[q] for q in range(4))); N.append(nrm(sum(w[q]*n[q] for q in range(4)))); U.append(sum(w[q]*uvs[q] for q in range(4)))
            for j in range(nv):
                for i in range(nu): a = k+j*(nu+1)+i; F.extend([(a, a+1, a+nu+2), (a, a+nu+2, a+nu+1)])
            k += (nu+1)*(nv+1)
        seg = [max(1, int(math.ceil(2*d[i]/sub))) for i in range(3)]; E = np.eye(3)
        fc = {}
        for ax in range(3):
            for sg in (1, -1):
                u, v = (ax+1) % 3, (ax+2) % 3; n = E[ax]*sg; q = []
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): su = su*sg; p = E[ax]*sg*d[ax]+E[u]*su*(d[u]-b)+E[v]*sv*(d[v]-b); q.append(p); fc[(ax, sg, su, sv)] = p
                uv = [np.array([p[1], p[2]] if ax == 0 else [p[0], p[2]] if ax == 1 else [p[0], p[1]])+(c[[1, 2]] if ax == 0 else c[[0, 2]] if ax == 1 else c[[0, 1]]) for p in q]; grid(q, [n]*4, [x/T for x in uv], seg[u], seg[v])
        if b > .0015:
            for ax in range(3): # chamfer strips between faces u and v along axis ax
                u, v = (ax+1) % 3, (ax+2) % 3
                for su in (1, -1):
                    for sv in (1, -1):
                        g = lambda face, sa: fc[(u, su, sv, sa)] if face == 0 else fc[(v, sv, sa, su)]
                        q = [g(0, -1), g(0, 1), g(1, 1), g(1, -1)]; n = [E[u]*su, E[u]*su, E[v]*sv, E[v]*sv]
                        if np.cross(q[1]-q[0], q[3]-q[0])@(n[0]+n[2]) < 0: q, n = q[::-1], n[::-1]
                        grid(q, n, [np.array([p[ax]+c[ax], p[u]])/T for p in q], seg[ax] if abs((q[1]-q[0])[ax]) > 1e-6 else 1, 1)
            for sx in (1, -1):
                for sy in (1, -1):
                    for sz in (1, -1):
                        sg = (sx, sy, sz); P = [fc[(a, sg[a], sg[(a+1) % 3], sg[(a+2) % 3])] for a in range(3)]; n = [E[a]*sg[a] for a in range(3)]
                        if np.cross(P[1]-P[0], P[2]-P[0])@sum(n) < 0: P, n = P[::-1], n[::-1]
                        Vv.extend(P); N.extend(n); U.extend([p[:2]/T for p in P]); F.append((k, k+1, k+2)); k += 3
        s.emit(np.array(Vv)@R.T+c, np.array(N)@R.T, U, F, mat)
    def tube(s, pts, r, mat, seg=10, step=.5, caps=True, bend=None):
        p = np.array(pts, float)
        if bend: # round the corners
            q = [p[0]]
            for i in range(1, len(p)-1):
                a, b, c = p[i-1], p[i], p[i+1]; d0, d1 = nrm(a-b), nrm(c-b); l = min(bend, np.linalg.norm(a-b)*.49, np.linalg.norm(c-b)*.49); A, B = b+d0*l, b+d1*l
                for t in np.linspace(0, 1, 6): q.append((1-t)**2*A+2*t*(1-t)*b+t*t*B)
            q.append(p[-1]); p = np.array(q)
        o = [p[0]]
        for a, b in zip(p[:-1], p[1:]): n = max(1, int(np.linalg.norm(b-a)/step)); o += [a+(b-a)*(i+1)/n for i in range(n)]
        p = np.array(o); t = np.gradient(p, axis=0) if len(p) > 2 else np.array([p[1]-p[0]]*2); t = t/np.linalg.norm(t, axis=1, keepdims=True); fr = frame(t[0]); u = fr[:, 0]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); T = tile(mat)
        th = np.linspace(0, 2*np.pi, seg+1); rr = np.broadcast_to(r, len(p)) if np.ndim(r) == 0 else np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r); Vv, N, U = [], [], []
        for i in range(len(p)): u = nrm(u-t[i]*(u@t[i])); w = np.cross(t[i], u); d = np.cos(th)[:, None]*u+np.sin(th)[:, None]*w; Vv.append(p[i]+d*rr[i]); N.append(d); U.append(np.stack([th/(2*np.pi)*max(1, round(2*np.pi*rr[i]/T*2)/2 or .5), np.full(seg+1, L[i]/T)], 1))
        F = []; m = seg+1
        for i in range(len(p)-1):
            for j in range(seg): a = i*m+j; F += [(a, a+1, a+m+1), (a, a+m+1, a+m)]
        s.emit(np.concatenate(Vv), np.concatenate(N), np.concatenate(U), F, mat)
        if caps:
            for i, sg in ((0, -1), (-1, 1)): ring = Vv[i][:-1]; s.emit(np.concatenate([[p[i]], ring]), np.tile(t[i]*sg, (seg+1, 1)), np.concatenate([[[.5, .5]], .5+.5*np.stack([np.cos(th[:-1]), np.sin(th[:-1])], 1)*rr[i]/T]), [(0, 1+(j+1) % seg, 1+j) if sg < 0 else (0, 1+j, 1+(j+1) % seg) for j in range(seg)], mat)
    def lathe(s, prof, mat, c=(0, 0, 0), d=(0, 0, 1), seg=20, a0=0, a1=2*math.pi, flat=.6): # prof [(r, z)], outward = left of travel going up
        pr = np.array(prof, float); fr = frame(d); th = np.linspace(a0, a1, seg+1); T = tile(mat); c = np.asarray(c, float); Vv, N, U, F = [], [], [], []; k = 0; dp = np.diff(pr, axis=0); fn = np.stack([dp[:, 1], -dp[:, 0]], 1); fn /= np.linalg.norm(fn, axis=1, keepdims=True)+1e-9; L = np.concatenate([[0], np.cumsum(np.hypot(*dp.T))])
        for i in range(len(pr)-1):
            sm = lambda a, b: nrm(fn[a]+fn[b]) if 0 <= a < len(fn) and 0 <= b < len(fn) and fn[a]@fn[b] > flat else fn[i]
            for q, nn in ((i, sm(i-1, i)), (i+1, sm(i, i+1))):
                rd = np.cos(th)[:, None]*fr[:, 0]+np.sin(th)[:, None]*fr[:, 1]; Vv.append(c+rd*pr[q, 0]+fr[:, 2]*pr[q, 1]); N.append(rd*nn[0]+fr[:, 2]*nn[1]); U.append(np.stack([th*max(pr[:, 0].max(), .05)/T, np.full(seg+1, L[q]/T)], 1))
            for j in range(seg): a = k+j; m = seg+1; F += [(a, a+1, a+m+1), (a, a+m+1, a+m)]
            k += 2*(seg+1)
        s.emit(np.concatenate(Vv), np.concatenate(N), np.concatenate(U), F, mat)
    def ball(s, c, r, mat, seg=12): r = np.broadcast_to(np.asarray(r, float), 3); th = np.linspace(-np.pi/2, np.pi/2, seg//2+1); n0 = len(s.target.v); s.lathe([(max(1e-4, math.cos(t)), math.sin(t)) for t in th], mat, seg=seg, flat=-1); s.target.v[n0] = 0*s.target.v[n0]; R, t = s.M[-1]; ph = np.linspace(0, 2*np.pi, seg+1); q = []; nn = []; [(q.append(np.stack([np.cos(ph)*math.cos(a), np.sin(ph)*math.cos(a), np.full(seg+1, math.sin(a))], 1))) for i in range(len(th)-1) for a in (th[i], th[i+1])]; q = np.concatenate(q); s.target.v[n0] = (q*r+np.asarray(c, float))@R.T+t; n = q/r; n /= np.linalg.norm(n, axis=1, keepdims=True); s.target.n[n0] = n@(R/np.linalg.norm(R[:, 0])).T
    def quad(s, c, u, v, w, h, mat, uv=((0, 0), (1, 1)), two=False):
        c, u, v = [np.asarray(q, float) for q in (c, u, v)]; n = np.cross(u, v); P = [c-u*w/2-v*h/2, c+u*w/2-v*h/2, c+u*w/2+v*h/2, c-u*w/2+v*h/2]; (a, b), (e, f) = uv; U = [(a, b), (e, b), (e, f), (a, f)]; s.emit(P, [n]*4, U, [(0, 1, 2), (0, 2, 3)], mat)
        if two: s.emit(P, [-n]*4, U, [(0, 2, 1), (0, 3, 2)], mat)
    def decal(s, cell, c, u, v, w, h): y, x = divmod(cell, 4); s.quad(np.asarray(c, float)+np.cross(np.asarray(u, float), np.asarray(v, float))*.006, u, v, w, h, 'decals', ((x/4+.002, 1-(y+1)/4+.002), ((x+1)/4-.002, 1-y/4-.002)))
    def decal2(s, cell, c, u, v, w, h, k=1): y, x = divmod(cell, 4); s.quad(np.asarray(c, float)+np.cross(np.asarray(u, float), np.asarray(v, float))*.007*k, u, v, w, h, 'decals2', ((x/4+.002, 1-(y+1)/4+.002), ((x+1)/4-.002, 1-y/4-.002)))
    def sun(s, d, col, P, size=.02, group=3): d = nrm(np.asarray(d, float)); c = V((s.bounds[0]+s.bounds[2])/2, (s.bounds[1]+s.bounds[3])/2, 0); s.lights.append(dict(u=[1, 0, 0], name='sun', p=(c-d*200).tolist(), col=col, P=P, g=group, size=size, size_y=None, kind='sun', d=d.tolist(), r=0, flick=0, blend=0, angle=0, spec=1, vol=0))
    def mass(s, x0, y0, z0, x1, y1, z1, mat, faces='NSEWT', dens=1.0, holes={}): # a plain building volume, lightmapped; holes: side -> [(from, bottom, to, top)] in world x or y and z
        W, D, H = x1-x0, y1-y0, z1-z0; hs = lambda k, f: [f(*q) for q in holes.get(k, [])]
        if 'S' in faces: s.surf((x0, y0, z0), X, Z, W, H, mat, hs('S', lambda a, z, b, t: (a-x0, z-z0, b-x0, t-z0)), dens)
        if 'N' in faces: s.surf((x1, y1, z0), -X, Z, W, H, mat, hs('N', lambda a, z, b, t: (x1-b, z-z0, x1-a, t-z0)), dens)
        if 'E' in faces: s.surf((x1, y0, z0), Y, Z, D, H, mat, hs('E', lambda a, z, b, t: (a-y0, z-z0, b-y0, t-z0)), dens)
        if 'W' in faces: s.surf((x0, y1, z0), -Y, Z, D, H, mat, hs('W', lambda a, z, b, t: (y1-b, z-z0, y1-a, t-z0)), dens)
        if 'T' in faces: s.surf((x0, y0, z1), X, Y, W, D, mat, dens=dens*.5)
        if 'B' in faces: s.surf((x0, y1, z0), X, -Y, W, D, mat, dens=dens)
    def grow(s, kind, x, y, h=0, a=None, k=1.0): s.inst.setdefault(kind, []).append([round(float(x), 2), round(float(y), 2), round(float(h), 2), round(s.rng.uniform(0, 6.28) if a is None else a, 2), round(float(k), 3)])
    def sheet(s, P, mat, uv=None, flip=False, T=None): # smooth-shaded grid of points [rows][cols][3]
        P = np.asarray(P, float); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True)+1e-9; N = -N if flip else N; r, c = P.shape[:2]; T = T or tile(mat)
        if uv is None: L = np.cumsum(np.concatenate([np.zeros((r, 1)), np.linalg.norm(np.diff(P, axis=1), axis=-1)], 1), 1); M = np.cumsum(np.concatenate([np.zeros((1, c)), np.linalg.norm(np.diff(P, axis=0), axis=-1)], 0), 0); uv = np.stack([np.broadcast_to(L[r//2], (r, c)), np.broadcast_to(M[:, c//2:c//2+1], (r, c))], -1)/T
        i = (np.arange(r-1)[:, None]*c+np.arange(c-1)).ravel(); F = np.concatenate([np.stack([i, i+1, i+c+1], 1), np.stack([i, i+c+1, i+c], 1)]); F = F[:, ::-1] if flip else F; s.emit(P.reshape(-1, 3), N.reshape(-1, 3), np.asarray(uv).reshape(-1, 2), F, mat)
    def light(s, name, p, col, P, group=0, size=.3, kind='area', d=(0, 0, -1), size_y=None, r=8, flick=0, blend=.6, angle=2.6, spec=1, vol=1): s.lights.append(dict(u=nrm(s.M[-1][0]@X).tolist(), name=name, p=[float(x) for x in s.M[-1][0]@np.asarray(p, float)+s.M[-1][1]], col=col, P=P, g=group, size=size, size_y=size_y, kind=kind, d=list(d), r=r, flick=flick, blend=blend, angle=angle, spec=spec, vol=vol))
    # --- assemblies
    def bolts(s, c, axis, R, n, r=.014, mat='steel'):
        fr = frame(axis)
        for i in range(n): a = i/n*2*math.pi; s.lathe([(r, 0), (r, r*.9), (0.0005, r*.95)], mat, np.asarray(c, float)+fr[:, 0]*math.cos(a)*R+fr[:, 1]*math.sin(a)*R, axis, seg=6)
    def flange(s, c, axis, r, mat='pipe', t=.05): a = nrm(np.asarray(axis, float)); c = np.asarray(c, float); s.lathe([(r*.98, -t/2), (r*1.38, -t/2), (r*1.38, t/2), (r*.98, t/2)], mat, c, a, seg=22, flat=.9); s.bolts(c+a*t/2, a, r*1.2, max(6, int(r*50)), min(.016, r*.12))
    def pipe(s, pts, r, mat='pipe', seg=16, bend=None, fl=()):
        s.tube(pts, r, mat, seg, bend=bend or r*2.2, step=.4); p = np.array(pts, float)
        for f in fl: # (segment index, fraction)
            i, t = f; s.flange(p[i]+(p[i+1]-p[i])*t, p[i+1]-p[i], r, mat)
    def wheel(s, c, axis, R=.2, mat='paint_red', r=.014):
        fr = frame(axis); c = np.asarray(c, float); th = np.linspace(0, 2*np.pi, 25); s.tube([c+fr[:, 0]*math.cos(t)*R+fr[:, 1]*math.sin(t)*R for t in th], r, mat, 8, step=9, caps=False)
        for k in range(4): a = k*math.pi/2+.4; s.tube([c, c+(fr[:, 0]*math.cos(a)+fr[:, 1]*math.sin(a))*R], r*.75, mat, 6, step=9)
        s.lathe([(.001, -.03), (.035, -.03), (.035, .03), (.001, .03)], mat, c, axis, seg=10)
    def cable(s, a, b, sag=.3, r=.012, mat='rubber', n=10, seg=5): a, b = np.asarray(a, float), np.asarray(b, float); s.tube([a+(b-a)*t-Z*sag*4*t*(1-t) for t in np.linspace(0, 1, n)], r, mat, seg, step=9, caps=False)
    def hang(s, p, L, r=.01, curl=.15): # loose cable hanging from the ceiling
        g = s.rng; p = np.asarray(p, float); a, b = g.uniform(-curl, curl), g.uniform(-curl, curl); s.tube([p+V(a*t*t+.05*math.sin(t*5+a*9), b*t*t+.05*math.cos(t*4), -L*t) for t in np.linspace(0, 1, 8)], r, 'rubber', 5, step=9)
    def papers(s, x0, y0, x1, y1, n, z=.004):
        g = s.rng
        for _ in range(n): a, tl = g.uniform(0, 6.28), g.uniform(0, .12); s.quad((g.uniform(x0, x1), g.uniform(y0, y1), z+tl*.15+g.uniform(0, .006)), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), tl), .21, .297, 'decals', ((.252, .002), (.498, .248)) if g.random() < .8 else ((.502, .002), (.748, .248)))
    def rock(s, c, r, mat='rubble', flat=.6):
        g = s.rng; n = 7; pts = []; N = []; F = []; q = [(g.uniform(.6, 1), i) for i in range(n)]; top = [np.array([math.cos(i/n*6.283)*w*r*.75, math.sin(i/n*6.283)*w*r*.75, r*flat*g.uniform(.7, 1.1)]) for w, i in q]; bot = [np.array([math.cos(i/n*6.283+.2)*w*r*1.1, math.sin(i/n*6.283+.2)*w*r*1.1, -r*.15]) for w, i in q]; R = rotz(g.uniform(0, 6))@rotx(g.uniform(-.35, .35)); T = tile(mat); k = 0
        tr = [(top[i], top[(i+1) % n], sum(top)/n+V(0, 0, r*.08)) for i in range(n)]+[(bot[i], bot[(i+1) % n], top[(i+1) % n]) for i in range(n)]+[(bot[i], top[(i+1) % n], top[i]) for i in range(n)]
        for t in tr: m = np.cross(t[1]-t[0], t[2]-t[0]); m = nrm(m); pts += t; N += [m]*3; F.append((k, k+1, k+2)); k += 3
        P = np.array(pts); w = np.abs(np.array(N)); U = np.where(w[:, 2:] > .6, P[:, :2], np.where(w[:, :1] > w[:, 1:2], P[:, 1:], P[:, ::2]))/T+g.random(); s.emit(P@R.T+np.asarray(c, float), np.array(N)@R.T, U, F, mat)
    def heap(s, cx, cy, rx, ry, h, n, r0=.05, r1=.22, mat='rubble'):
        g = s.rng
        for _ in range(n): a, q = g.uniform(0, 6.28), g.random()**.7; z = h*max(0, 1-q)**1.3; r = g.uniform(r0, r1)*(1-.5*q); s.rock((cx+math.cos(a)*q*rx, cy+math.sin(a)*q*ry, z), r, mat)
