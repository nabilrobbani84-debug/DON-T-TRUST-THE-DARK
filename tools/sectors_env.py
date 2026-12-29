"""Areas added by the environment upgrade: everything around and above the original station. Same axes, same light groups, except
that sectors with a night sky use group 3 for moon and sky, which never go out."""
from sectors import *
MOON = V(-.80, .48, .36); SKYC = (.036, .050, .074); MOONC = (.62, .78, 1.0)
def sq(a, b, t): t = min(1, max(0, (t-a)/(b-a))); return t*t*(3-2*t)
_G = np.random.default_rng(77).random((64, 64))
def vnoise(x, y): # smooth value noise, shared by terrain and rock
    x0, y0 = math.floor(x), math.floor(y); fx, fy = x-x0, y-y0; fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy); g = lambda i, j: _G[i % 64, j % 64]; return (g(x0, y0)*(1-fx)+g(x0+1, y0)*fx)*(1-fy)+(g(x0, y0+1)*(1-fx)+g(x0+1, y0+1)*fx)*fy
class Out(Sec):
    def night(s, moon=.8): s.out = 1; s.sky = SKYC; s.sun(-MOON, MOONC, moon, .03)
    def terrain(s, x0, y0, x1, y1, f, mat='forest', step=1.2, flip=False):
        nx, ny = max(2, round((x1-x0)/step)+1), max(2, round((y1-y0)/step)+1); xs, ys = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny); P = np.array([[(x, y, f(x, y)) for x in xs] for y in ys]); s.sheet(P, mat, P[..., :2]/tile(mat), flip)
    def chain(s, a, b, h=2.5, wire=True, gap=2.9, solid=True, lean=0): # chain-link run with posts and barbed wire
        a, b = V(*a, 0), V(*b, 0); L = np.linalg.norm(b-a); u = (b-a)/L; n = max(1, round(L/gap)); w = V(-u[1], u[0], 0); T = tile('fence'); s.quad((a+b)/2+Z*(h/2+.04), u, Z, L, h, 'fence', ((0, 0), (L/T, h/T)))
        for i in range(n+1):
            p = a+u*L*i/n; s.tube([p, p+Z*(h+.05)], .032, 'steel', 6, step=1.2); wire and s.tube([p+Z*(h+.03), p+Z*(h+.42)+w*.26], .018, 'steel', 5, step=9)
        s.tube([a+Z*h, b+Z*h], .02, 'steel', 5, step=2.5); s.tube([a+Z*.08, b+Z*.08], .014, 'steel', 4, step=2.5)
        if wire:
            for k in (.12, .25, .4): s.tube([a+Z*(h+.03+k)+w*.66*k, b+Z*(h+.03+k)+w*.66*k], .006, 'steel', 3, step=1.4, caps=False)
        if solid: lo, hi = np.minimum(a, b)-.12, np.maximum(a, b)+.12; s.col.append([*np.round(lo[:2], 3).tolist(), *np.round(hi[:2], 3).tolist(), 0, 9])
    def pine(s, x, y, k=1.0, h=0): s.grow('pine', x, y, h, None, k); s.occ.append((x, y, 1.9*k, h+1.6*k, h+12*k))
    def woods(s, x0, y0, x1, y1, n, keep=lambda x, y: True, f=lambda x, y: 0, dmin=2.6, big=(.75, 1.3), dead=.12): # poisson-like scatter
        g = s.rng; P = []; tries = 0
        while len(P) < n and tries < n*40:
            tries += 1; x, y = g.uniform(x0, x1), g.uniform(y0, y1)
            if not keep(x, y) or any((x-a)**2+(y-b)**2 < dmin*dmin for a, b in P): continue
            P.append((x, y)); s.grow('dead', x, y, f(x, y), None, g.uniform(.7, 1.15)) if g.random() < dead else s.pine(x, y, g.uniform(*big), f(x, y))
    def weeds(s, x0, y0, x1, y1, n, f=lambda x, y: 0, k=(.6, 1.35)): g = s.rng; [(lambda x, y: s.grow('grass', x, y, f(x, y), None, g.uniform(*k)))(g.uniform(x0, x1), g.uniform(y0, y1)) for _ in range(n)]
    def lamp(s, x, y, a, h=6, col=(1, .55, .2), P=260, g=0, em='e_sodium0', arm=1.5): # street lamp; a is where the arm points
        s.lathe([(.16, 0), (.16, .35), (.09, .42), (.075, h*.5), (.055, h)], 'paint_dark', (x, y, 0), seg=10); s.solid(x-.17, y-.17, x+.17, y+.17); d = V(math.cos(a), math.sin(a), 0); p = V(x, y, h); s.tube([p-Z*.1, p+Z*.32+d*.35, p+Z*.4+d*arm], .035, 'paint_dark', 7, bend=.2)
        with s.at(p+Z*.38+d*(arm+.25), a=a): s.box((0, 0, 0), (.72, .27, .12), 'paint_dark', .03); s.box((.02, 0, -.068), (.52, .2, .025), em, .004); P and s.light('lamp', (0, 0, -.14), col, P, g, .4, 'spot', angle=2.5, blend=.7)
    def beacon(s, p, P=16, r=.09): p = np.asarray(p, float); s.lathe([(r*1.2, 0), (r*1.2, .03), (r, .04), (r*.95, .13), (r*.5, .2), (.001, .22)], 'e_red2', p, seg=12); s.light('beacon', p+Z*.24, (1, .05, .02), P, 2, .1, 'point')
    def jersey(s, x, y, a, L=2.4):
        with s.at((x, y, 0), a=a):
            pr = [(-.3, 0), (-.3, .08), (-.16, .33), (-.09, .82), (.09, .82), (.16, .33), (.3, .08), (.3, 0)]; m = 5; P = np.array([[(L*(i/m-.5), q[0], q[1]) for q in pr] for i in range(m+1)]); s.sheet(P, 'brut', np.stack([P[..., 0], np.broadcast_to(np.cumsum([0, .08, .28, .5, .18, .5, .28, .08]), P.shape[:2])], -1)/3, True)
            for q in (-1, 1): s.emit([(q*L/2, *p) for p in pr], [X*q]*8, [np.array(p)/3 for p in pr], [t if q < 0 else t[::-1] for t in ((0, 7, 1), (1, 7, 6), (1, 6, 2), (2, 6, 5), (2, 5, 3), (3, 5, 4))], 'brut')
            s.quad((0, -.128, .56), X, nrm(V(0, .07, .5)), L*.9, .2, 'hazard', ((0, 0), (L*.9/.8, .25))); s.solid(-L/2, -.3, L/2, .3, 0, .85)
    def lattice(s, x, y, h, w0, w1, n, mat='steel', r=.045, z0=0): # tapering four-legged tower
        c = lambda t, q: V(x+q[0]*(w0+(w1-w0)*t)/2, y+q[1]*(w0+(w1-w0)*t)/2, z0+h*t); Q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for q in Q: s.tube([c(0, q), c(1, q)], r, mat, 6, step=h/n)
        for i in range(n):
            a, b = i/n, (i+1)/n
            for k in range(4): p, q = Q[k], Q[(k+1) % 4]; s.tube([c(a, p), c(b, q)], r*.45, mat, 4, step=9, caps=False); s.tube([c(a, q), c(b, p)], r*.45, mat, 4, step=9, caps=False); s.tube([c(b, p), c(b, q)], r*.6, mat, 5, step=9, caps=False)
    def cctv(s, p, a, tilt=-.35, broken=False):
        with s.at(p, R=rotz(a)@rotx(-1.25 if broken else tilt)): s.box((0, .13, 0), (.13, .34, .12), 'plastic', .015); s.box((0, .15, .075), (.16, .4, .012), 'plastic', .003); s.lathe([(.045, 0), (.045, .05), (.001, .05)], 'black', (0, .3, 0), Y, seg=12); broken or s.tube([(0, -.03, 0), (0, -.16, .1)], .018, 'steel', 6)
        broken and s.tube([np.asarray(p, float)+V(0, 0, .02), np.asarray(p, float)+V(.05, .03, .25), np.asarray(p, float)+V(0, 0, .5)], .008, 'rubber', 5, step=9)
    def drum(s, *a, **k): s.barrel(*a, **k)
    def car(s, x, y, a, door=True):
        with s.at((x, y, 0), a=a): # nose at -x
            L = [(-2.16, .60, .70), (-2.10, .72, .80), (-1.85, .80, .84), (-1.2, .905, .86), (-.72, .955, .865), (0, .96, .87), (.9, .955, .865), (1.45, .95, .86), (1.95, .92, .82), (2.14, .84, .74), (2.18, .70, .66)]; arch = lambda u: max([math.sqrt(max(0, .37**2-(u-c)**2)) for c in (-1.32, 1.3)])
            us = sorted({*[q[0] for q in L], *[c+d for c in (-1.32, 1.3) for d in (-.37, -.33, -.24, -.12, 0, .12, .24, .33, .37)]}); rows = []
            for u in us:
                zt, w = np.interp(u, [q[0] for q in L], [q[1] for q in L]), np.interp(u, [q[0] for q in L], [q[2] for q in L]); b = max(.24, .30+arch(u)-.02) if arch(u) > 0 else .24; half = [(w*.985, b), (w, max(b+.02, .42)), (w*1.0, max(b+.04, .6)), (w*.975, max(b+.05, zt-.11)), (w*.93, zt-.02), (w*.62, zt+.015), (0, zt+.03)]; rows.append([(u, -p, q) for p, q in half]+[(u, p, q) for p, q in half[::-1][1:]])
            P = np.array(rows); s.sheet(P, 'carpaint', np.stack([P[..., 0], P[..., 1]+P[..., 2]], -1)/1.6, True)
            s.sheet(np.array([[(-2.17, y, z) for y in (-.7, 0, .7)] for z in (.26, .45, .62)]), 'paint_dark', None, True); s.box((-2.2, 0, .37), (.16, 1.66, .15), 'steel', .03); s.box((2.2, 0, .40), (.14, 1.7, .16), 'steel', .03); s.sheet(np.array([[(2.18, y, z) for y in (-.7, 0, .7)] for z in (.26, .45, .68)]), 'carpaint'); s.box((-2.185, 0, .58), (.03, 1.0, .13), 'black', .004)
            for q in (-1, 1): s.box((-2.17, q*.63, .585), (.05, .2, .13), 'glass', .01); s.box((2.17, q*.66, .62), (.05, .26, .11), 'paint_red', .01); s.box((-.62, q*.99, .93), (.1, .16, .1), 'paint_dark', .02)
            top = [(-.38, 1.36), (.05, 1.40), (.75, 1.39), (1.02, 1.34)]; rf = np.array([[(u, v*.60, z-.035*abs(v)**3) for v in (-1, -.8, -.4, 0, .4, .8, 1)] for u, z in top]); s.sheet(rf, 'carpaint', rf[..., :2]/1.6, True)
            s.sheet(np.array([[(-.95, v*.76, .935) for v in (-1, 0, 1)], [(-.38, v*.60, 1.345) for v in (-1, 0, 1)]]), 'glass_dirty', None, True); s.sheet(np.array([[(1.02, v*.6, 1.32) for v in (-1, 0, 1)], [(1.5, v*.74, .95) for v in (-1, 0, 1)]]), 'glass_dirty', None, True); s.decal2(3, (-.665, .2, 1.145), -Y, nrm(V(.57, 0, .41)), .75, .6, 2)
            for q in (-1, 1):
                B, T = [(-.95, .90), (.1, .905), (1.5, .90)], [(-.38, 1.33), (.12, 1.36), (1.02, 1.31)]
                for i in range(2): P = [V(B[i][0]+.03, q*.86, B[i][1]), V(B[i+1][0]-.03, q*.86, B[i+1][1]), V(T[i+1][0]-.02, q*.61, T[i+1][1]), V(T[i][0]+.02, q*.61, T[i][1])]; n = nrm(np.cross(P[1]-P[0], P[3]-P[0]))*(-q); n = n if n[1]*q > 0 else -n; s.emit(P, [n]*4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)] if q < 0 else [(0, 2, 1), (0, 3, 2)], 'glass_dirty' if (i or q > 0) else 'black')
                for b, t in zip(B, T): s.tube([(b[0], q*.87, b[1]-.03), (t[0], q*.605, t[1]+.01)], .035, 'carpaint', 6, step=9)
                s.tube([(T[0][0], q*.605, T[0][1]), (T[1][0], q*.61, T[1][1]), (T[2][0], q*.605, T[2][1])], .03, 'carpaint', 6, step=9)
                for u, fl in ((-1.32, 0), (1.3, .04 if q < 0 else 0)): s.lathe([(.001, -.09), (.2, -.09), (.2, -.07), (.3, -.10), (.325, -.06), (.325, .06), (.3, .10), (.2, .08), (.001, .07)], 'rubber', (u, q*.76, .315-fl), (0, q, 0), seg=20); s.lathe([(.2, .078), (.16, .055), (.05, .085), (.001, .09)], 'steel', (u, q*.76, .315-fl), (0, q, 0), seg=14)
            s.solid(-2.25, -.95, 2.25, .95, 0, 1.3)

def entrance():
    s = Out('entrance', (77, -8, 112, 28)); g = s.rng; s.night(); yc = 9.6; X0, X1 = 77, 112
    ht = lambda x, y: (sq(4.4, -3, y)*1.7+sq(15.6, 23, y)*2.3)*sq(96.6, 100, x)+max(0, x-108)*.12+(sq(-7, -14, y)+sq(27, 35, y))*1.8+.35*(vnoise(x*.35, y*.35)-.3)*(sq(-6.6, -9, y)+sq(26.6, 29, y)+sq(97, 99, x)*(sq(4.6, 3, y)+sq(15.4, 17, y)))
    # road, kerbs, ground
    s.surf((X0, 6.1, 0), X, Y, X1+4-X0, 7, 'asphalt'); [s.surf((X0, y, 0), X, Y, X1+4-X0, .5, 'brut', dens=.7) for y in (5.6, 13.1)]; s.surf((X0, -7.6, 0), X, Y, 19.2, 13.2, 'forest', dens=.7); s.surf((X0, 13.6, 0), X, Y, 19.2, 14, 'forest', dens=.7)
    for y in (6.1, 13.1): s.box((96.5, y, .02), (X1+4-X0, .14, .16), 'brut', .02, sub=1.6)
    s.terrain(96.2, -22, 124, 5.6, ht); s.terrain(96.2, 13.6, 124, 42, ht); s.terrain(68, 27.6, 96.2, 42, ht, step=1.8); s.terrain(68, -22, 96.2, -7.6, ht, step=1.8); s.terrain(116, 5.6, 124, 13.6, lambda x, y: ht(x, y)+.3, step=1)
    # boundary wall towards the main yard
    for a, b in ((-8, 5.0), (14.2, 28)): s.mass(76.85, a, 0, 77.15, b, 2.9, 'brut', 'NSEWT'); s.box((77, (a+b)/2, 2.95), (.44, b-a, .1), 'brut', .02, sub=1.2); s.col.append([76.8, a, 77.2, b, 0, 9]); s.tube([(77, a, 3.2), (77, b, 3.2)], .006, 'steel', 3, step=2); s.tube([(77, a, 3.36), (77, b, 3.36)], .006, 'steel', 3, step=2); [s.tube([(77, y, 3), (77, y, 3.4)], .015, 'steel', 5) for y in np.arange(a+.2, b, 2.4)]
    for y in (5.1, 14.1): s.box((77, y, 1.7), (.8, .8, 3.4), 'brut', .03, sub=.6); s.box((77, y, 3.44), (.96, .96, .1), 'brut', .02); s.solid(76.6, y-.4, 77.4, y+.4); s.beacon((77, y, 3.5), 10)
    s.decal2(12, (77.155, 16.6, 1.6), Y, Z, 1.8, 1.8); s.decal2(15, (77.155, 20, 1.9), Y, Z, 1.6, 1.9); s.decal2(15, (77.155, 2.6, 1.9), Y, Z, 1.6, 1.9); s.decal2(5, (77.155, 2.2, 1.6), Y, Z, 1.1, 1.1)
    # fence line, pillars, sliding gate left half open
    s.chain((96, 5.2), (96, -7.6)); s.chain((96, 27.6), (96, 14.0)); s.chain((96, -7.6), (77.2, -7.6)); s.chain((77.2, 27.6), (96, 27.6))
    for y in (5.55, 13.65): s.box((96, y, 1.6), (.62, .62, 3.2), 'brut', .03, sub=.5); s.box((96, y, 3.24), (.76, .76, .08), 'brut', .02); s.solid(95.68, y-.32, 96.32, y+.32); s.quad((96.318, y, 1.0), Y, Z, .6, .55, 'hazard', ((0, 0), (.75, .7))); s.beacon((96, y, 3.28), 14)
    with s.at((96.52, 14.35, 0)): # panel spans local y -3.5..3.5
        for y in (-3.5, -1.17, 1.17, 3.5): s.box((0, y, 1.34), (.07, .07, 2.42), 'paint', .008, sub=.7)
        for z in (.16, 1.3, 2.52): s.box((0, 0, z), (.07, 7.05, .07), 'paint', .008, sub=1)
        s.quad((.0, 0, 1.34), Y, Z, 7, 2.3, 'fence', ((0, 0), (7/.6, 2.3/.6))); [s.tube([(0, a, .2), (0, b, 2.5)], .018, 'paint', 5, step=9) for a, b in ((-3.4, -1.25), (1.25, 3.4))]; [s.lathe([(.001, -.03), (.09, -.03), (.09, .03), (.001, .03)], 'steel', (0, y, .09), X, seg=14) for y in (-3.1, 0, 3.1)]
        s.box((.05, -2.3, 1.55), (.012, .62, .62), 'plastic', .004); s.decal2(4, (.058, -2.3, 1.57), Y, Z, .56, .56); s.box((.05, .0, 1.5), (.012, .92, .92), 'plastic', .004); s.decal2(5, (.058, 0, 1.5), Y, Z, .88, .88); s.solid(-.1, -3.55, .1, 3.55)
    s.box((96.52, 12.6, .02), (.12, 13.6, .035), 'steel', .004, sub=1.5); s.box((95.5, 14.6, .42), (.5, .7, .84), 'paint_dark', .02); s.box((95.24, 14.6, .55), (.02, .4, .3), 'steel'); s.solid(95.2, 14.2, 95.8, 15)
    s.box((94.5, 5.45, .55), (.42, .42, 1.1), 'paint_yellow', .03); s.solid(94.25, 5.2, 94.75, 5.7); s.box((94.5, 5.45, 1.14), (.46, .46, .08), 'paint_dark', .02)
    with s.at((94.5, 5.45, 1.0), R=rotx(1.02)): s.box((0, 2.75, 0), (.07, 5.6, .12), 'paint_white', .01); [s.box((0, .5+k*1.1, 0), (.076, .5, .126), 'paint_red', .01) for k in range(5)]; s.box((0, -.45, 0), (.24, .5, .3), 'steel', .02)
    s.box((96.36, 5.55, 1.55), (.05, .3, .42), 'steel', .01); s.quad((96.387, 5.55, 1.62), Y, Z, .2, .12, 'e_red0'); s.box((96.39, 5.55, 1.45), (.01, .2, .14), 'black', 0)
    # guard post
    gx0, gx1, gy0, gy1 = 89.4, 93.8, 14.3, 18.1; s.mass(gx0-.2, gy0-.2, 0, gx1+.2, gy1+.2, 2.95, 'brut', 'NSEW', 1.3, {'S': [(90.2, 1.0, 92.8, 2.15)], 'E': [(15.1, 1.0, 17.2, 2.15)], 'W': [(15.0, 0, 16.05, 2.15)]})
    s.room(gx0, gy0, gx1, gy1, 2.6, 'wall_tile', 'corefloor', 'ceiling', {'S': [(90.2, 1.0, 92.8, 2.15)], 'E': [(15.1, 1.0, 17.2, 2.15)], 'W': [(15.0, 0, 16.05, 2.15)]}, z0=.002)
    s.box(((gx0+gx1)/2, (gy0+gy1)/2, 3.05), (5.6, 5.0, .22), 'brut', .02, sub=.8); s.box(((gx0+gx1)/2, (gy0+gy1)/2, 3.2), (5.2, 4.6, .1), 'paint_dark', .02, sub=1)
    for side, x, y, w in (('S', 91.5, gy0-.2, 2.6), ('E', gx1+.2, 16.15, 2.1)):
        with s.at((x, y, 1.575), a={'S': 0, 'E': PI/2}[side]):
            for q in (-1, 1): s.box((q*(w/2-.03), .1, 0), (.06, .24, 1.15), 'paint', .008); s.box((0, .1, q*.55), (w, .24, .05), 'paint', .008)
            s.box((0, .1, 0), (.045, .08, 1.1), 'paint', .006); s.quad((-w/4, .1, 0), X, Z, w/2-.06, 1.06, 'glass_dirty', two=True); s.quad((w/4, .1, 0), X, Z, w/2-.06, 1.06, 'glass', two=True); s.decal2(3, (w/4, .09, .05), X, Z, 1.0, 1.0); s.box((0, -.08, -.6), (w+.2, .3, .05), 'brut', .01)
    s.box((gx0-.1, 14.98, 1.08), (.26, .06, 2.16), 'paint', .01); s.box((gx0-.1, 16.07, 1.08), (.26, .06, 2.16), 'paint', .01); s.box((gx0-.1, 15.52, 2.17), (.26, 1.14, .06), 'paint', .01)
    with s.at((gx0-.2, 16.08, 0), a=2.5): s.box((.5, 0, 1.06), (1.0, .05, 2.06), 'door_green', .008); s.box((.5, -.03, 1.6), (.36, .02, .5), 'glass_dirty', .003); s.box((.9, -.05, 1.0), (.03, .06, .16), 'steel')
    s.solid(88.2, 16.0, 89.2, 16.85)
    s.box((91.5, gy0+.38, .82), (3.4, .7, .05), 'wood', .01); [s.box((x, gy0+.38, .4), (.05, .62, .8), 'paint', .008) for x in (89.95, 91.5, 93.05)]; s.solid(89.7, gy0, 93.3, gy0+.75); s.crt(92.6, gy0+.42, .845, PI, 'e_static0'); s.crt(90.3, gy0+.42, .845, PI+.25); s.chair(91.7, 15.6, 2.6); s.papers(89.7, 15.2, 93.4, 17.9, 12); s.papers(90.7, gy0+.1, 92.1, gy0+.6, 4, .85)
    s.box((91.35, gy0+.45, .87), (.2, .16, .05), 'plastic', .01); s.tube([(91.27, gy0+.45, .93), (91.43, gy0+.45, .93)], .02, 'black', 7); s.lathe([(.001, 0), (.035, 0), (.038, .09), (.03, .09), (.03, .01), (.001, .01)], 'paint_white', (91.9, gy0+.55, .845), seg=12)
    s.locker(93.5, 17.7, -PI/2+PI); s.box((90.6, gy1-.06, 1.5), (1.3, .05, .9), 'wood', .01); s.decal2(6, (90.6, gy1-.09, 1.5), -X, Z, .84, .84); s.decal2(9, (gx0+.012, 17.2, 1.4), Y, Z, .7, .7); s.striplight(91.6, 16.2, 2.55, 0, 1.2, 'e_warm0', (1, .74, .42), 46, 0); s.decal2(2, (gx0-.21, 14.72, 1.25), -Y, Z, .34, .34)
    s.decal2(15, (89.6, gy0-.21, 1.6), X, Z, .8, 1.6); s.decal2(12, (93.35, gy0-.21, 1.55), X, Z, .75, .75)
    with s.at((93.4, gy0-.2, 1.9), a=PI): s.box((-.0, .06, .55), (.16, .12, .2), 'steel', .01)
    s.conduit([(gx1+.2, 14.6, .3), (94.6, 14.6, .3), (95.2, 14.6, .3)], .03); s.conduit([(gx1+.22, 17.6, 2.8), (gx1+.22, 17.6, .2), (95.4, 17.9, .06), (95.7, 22, .05)], .025, 'rubber')
    # watchtower
    s.lattice(91.5, 1.2, 6.2, 3.0, 2.4, 4); [s.box((91.5+q*1.5, 1.2+p*1.5, .12), (.6, .6, .28), 'brut', .03) for q in (-1, 1) for p in (-1, 1)]; [s.solid(91.5+q*1.5-.25, 1.2+p*1.5-.25, 91.5+q*1.5+.25, 1.2+p*1.5+.25) for q in (-1, 1) for p in (-1, 1)]
    with s.at((91.5, 1.2, 6.2)):
        s.box((0, 0, .05), (3.5, 3.5, .12), 'steel', .01, sub=.8); [s.box((0, q*1.2, .62), (2.44, .06, 1.05), 'paint', .01) for q in (-1, 1)]; [s.box((q*1.2, 0, .62), (.06, 2.44, 1.05), 'paint', .01) for q in (-1, 1)]; [s.box((p*1.2, q*1.2, 1.25), (.1, .1, 2.4), 'paint', .01) for p in (-1, 1) for q in (-1, 1)]
        for q in (-1, 1): s.quad((0, q*1.2, 1.7), X*-q, Z, 2.3, 1.1, 'glass_dirty', two=True); s.quad((q*1.2, 0, 1.7), Y*q, Z, 2.3, 1.1, 'glass_dirty', two=True); s.box((0, q*1.2, 1.7), (.05, .05, 1.1), 'paint'); s.box((q*1.2, 0, 1.7), (.05, .05, 1.1), 'paint')
        s.box((0, 0, 2.5), (3.2, 3.2, .12), 'paint_dark', .02, sub=.9); s.box((0, 0, 2.62), (2.4, 2.4, .12), 'paint_dark', .02); s.quad((0, 0, 2.43), X, -Y, 1.2, .3, 'e_warm0'); s.light('tower', (0, 0, 2.3), (1, .66, .32), 40, 0, .6, 'area', size_y=.3)
        for q in (-1, 1): s.tube([(q*1.7, -1.7, .1), (q*1.7, -1.7, 1.1), (q*1.7, 1.7, 1.1), (q*1.7, 1.7, .1)], .022, 'steel', 6, step=2); s.tube([(-1.7, q*1.7, 1.1), (1.7, q*1.7, 1.1)], .022, 'steel', 6, step=2)
        s.beacon((0, 0, 2.7), 24, .12); s.tube([(.9, .9, 2.6), (.9, .9, 4.6)], .018, 'steel', 5, step=1)
        with s.at((1.5, 1.45, 1.25), R=rotz(-.42)@rotx(-.36)): s.lathe([(.001, -.22), (.16, -.2), (.24, .0), (.26, .16), (.23, .16), (.001, .14)], 'paint_dark', (0, .2, 0), Y, seg=18); s.lathe([(.225, .165), (.001, .17)], 'e_white0', (0, .2, 0), Y, seg=18)
        s.light('search', (1.62, 1.85, 1.15), (.86, .95, 1), 420, 0, .22, 'spot', d=nrm(V(.42, .72, -.52)).tolist(), angle=.5, blend=.5)
    s.tube([(90.1, -.45, 0), (90.1, -.45, 7.2)], .022, 'steel', 6, step=1.2); s.tube([(90.5, -.45, 0), (90.5, -.45, 7.2)], .022, 'steel', 6, step=1.2); [s.tube([(90.1, -.45, z), (90.5, -.45, z)], .013, 'steel', 5, step=9) for z in np.arange(.3, 7.2, .3)]
    # lamps: one steady, one failing, one dead
    s.lamp(84.2, 14.6, -PI/2, 6, P=520); s.lamp(98.6, 14.7, -PI/2-.15, 6, (1, .62, .28), 560, 1, 'e_sodium1'); s.lamp(105.5, 4.6, PI/2, 6, P=0, em='black')
    s.cable((84.2, 14.6, 5.9), (98.6, 14.7, 5.9), .9, .014, n=16); s.cable((84.2, 14.6, 5.8), (77, 14.1, 3.4), .5, .012); s.cable((98.6, 14.7, 5.9), (112, 15.4, 6.6), .9, .014, n=16); s.cable((91.5, gy0+1, 3.2), (91.7, 14.6, 5.15), .1, .01)
    s.tube([(94.9, 14.0, 0), (94.9, 14.0, 4.1)], .05, 'steel', 8, step=1); s.solid(94.8, 13.9, 95, 14.1); s.cctv((94.9, 13.9, 4.0), PI*.9); s.cctv((94.98, 13.78, 3.35), -.9, broken=True); s.lathe([(.06, 0), (.06, .3), (.001, .3)], 'paint_dark', (94.9, 14, 4.1), seg=8)
    # wreck, road block, litter
    s.car(100.6, 7.5, .16); s.papers(98, 6.4, 103.5, 9.5, 9, .008); s.box((102.9, 9.35, .13), (.62, .42, .24), 'paint_dark', .03); s.box((103.6, 9.0, .1), (.5, .36, .2), 'fabric', .04)
    for x, y, a in ((109.4, 6.9, 1.35), (109.7, 9.5, 1.62), (109.3, 12.1, 1.78)): s.jersey(x, y, a)
    s.col.append([109.3, 4, 110.2, 15.4, 0, 9])
    s.tube([(107.9, 13.6, 0), (107.9, 13.6, 2.3)], .035, 'steel', 6); s.box((107.92, 13.6, 1.75), (.02, .95, .95), 'plastic', .004); s.decal2(5, (107.935, 13.6, 1.75), Y, Z, .9, .9); s.decal2(4, (107.905, 13.6, 1.75), -Y, Z, .8, .8); s.solid(107.8, 13.5, 108, 13.7)
    with s.at((112.5, 9, .5), R=rotz(1.35)@roty(PI/2-.06)): s.tube([(0, 0, -7), (.1, 0, -2), (0, .1, 5)], [.3, .26, .12], 'bark', 9, step=1.5)
    for x0, x1, y in ((96.4, 109.2, 4.9), (96.4, 109.2, 14.9)): # guard rail keeps cars and people on the road
        P = np.array([[(x, y+q, z) for q, z in ((0, .48), (.05*(1 if y < 9 else -1), .55), (0, .62), (.05*(1 if y < 9 else -1), .69), (0, .76))] for x in np.arange(x0, x1+.1, 1.6)]); s.sheet(P, 'steel', None, y > 9); s.sheet(P-V(0, .004, 0)*(1 if y < 9 else -1), 'steel', None, y < 9); [s.box((x, y-(.06 if y < 9 else -.06), .38), (.12, .07, .8), 'steel', .006) for x in np.arange(x0+.2, x1, 2.4)]; s.solid(x0, y-.15, x1, y+.15)
    s.crate(87.4, 17.5, 0, .2, 1.1, .8, .7); s.drum(86.4, 18.1); s.drum(85.8, 17.6, 0, 'paint_dark'); s.drum(86.1, 3.0, 1.1, 'paint', True); s.jersey(88.2, 4.7, .05); s.jersey(85.4, 4.6, -.08); s.heap(79.6, 3.6, 1.4, 1.1, .4, 22, .06, .26)
    s.pipe([(77.3, 21.5, .35), (88.4, 21.5, .35), (88.4, 27, .35)], .16, 'pipe', 14, fl=[(0, .3), (0, .7), (1, .5)]); [s.box((x, 21.5, .1), (.3, .5, .2), 'brut', .02) for x in (78.5, 82, 86)]; s.col.append([77.3, 21.2, 88.7, 21.8, 0, .6]); s.col.append([88.1, 21.5, 88.7, 27, 0, .6])
    for _ in range(16): s.decal2(13, (g.uniform(78, 108), g.uniform(7, 12.2), .003), rotz(a := g.uniform(0, 6.28))@X, rotz(a)@Y, *(2*[g.uniform(1.4, 2.8)]))
    [s.decal(2, (g.uniform(78, 108), g.uniform(7.4, 11.8), .005+i*.0004), X, Y, 2.4, 2.4) for i in range(7)]
    for i in range(12): s.box((78.6+i*2.9, 9.6+g.uniform(-.02, .02), .004), (1.3, .11, .003), 'paint_yellow', 0, sub=1.4) if i not in (4, 9) else None
    s.quad((94.0, 8.4, .006), X, Y, .34, 4.3, 'paint_white', ((0, 0), (.3, 3.6)))
    # vegetation
    s.woods(97, 16.6, 122, 40, 52, f=ht); s.woods(97, -21, 122, 3.2, 50, f=ht); s.woods(68, 29.2, 96, 41, 38, f=ht); s.woods(68, -21, 96, -9.4, 34, f=ht); s.woods(116.5, 5, 123, 14.5, 8, f=ht); [s.pine(*q) for q in ((80.2, 24.4, 1.05), (84.4, 25.6, .9), (94.3, 24.9, 1.1), (81.2, -4.6, 1.15), (87.6, -5.6, .95), (79.0, 19.2, .8))]; [s.solid(q[0]-.25, q[1]-.25, q[0]+.25, q[1]+.25) for q in ((80.2, 24.4), (84.4, 25.6), (94.3, 24.9), (81.2, -4.6), (87.6, -5.6), (79.0, 19.2))]
    s.weeds(77.6, 13.9, 88.6, 27, 90); s.weeds(77.6, -7, 95.6, 5.0, 110); s.weeds(94.4, 15.4, 95.8, 27, 26); s.weeds(77.5, 13.15, 109, 13.75, 60, k=(.4, .9)); s.weeds(77.5, 5.5, 109, 6.05, 60, k=(.4, .9)); s.weeds(97, 15, 112, 20, 80, ht); s.weeds(97, -1, 112, 4.8, 80, ht); s.weeds(80, 7, 108, 12.4, 16, k=(.25, .5)); s.weeds(108, 6, 116, 13, 24, k=(.6, 1.1))
    for _ in range(26): x, y = g.uniform(97, 112), g.choice((g.uniform(1, 4.4), g.uniform(15.4, 19))); s.rock((x, y, ht(x, y)), g.uniform(.12, .5))
    for p in ((90.0, 14.62, .85), (90.0, 17.6, .02), (84.6, 18.4, .02), (103.1, 10.2, .02), (86.6, 3.7, .02)): s.pt('item', *p)
    kit(s, 'radio', (92.1, 14.8, .845), .4); kit(s, 'badge', (91.1, 14.9, .848), -.3); kit(s, 'hat', (93.4, 17.7, 1.8), .6); s.pt('note', 91.9, 14.75, .85); s.pt('lurk', 81.2, 19.9, 0); s.pt('lurk', 94, 20.6, 0); s.pt('lurk', 83, -5, 0); s.pt('lurk', 106.5, 11.5, 0); s.pt('lurk', 94, -5, 0); return s

def lobby():
    s = Out('lobby', (13.25, 0, 37, 19)); g = s.rng; s.sky = SKYC; s.sun(-MOON, MOONC, 1.5, .02); x0, x1, y0, y1, h = 17, 37, .6, 18.6, 7.2; yc = 9.6; CX = (20.5, 24.5, 28.5, 32.5); CY = (5.2, 14.0); WX = (22.5, 26.5, 30.5, 34.6)
    win = [(x-.95, 1.15, x+.95, 6.3) for x in WX]
    # passage from the station
    s.room(13.25, 1.2, 17, 4.8, 2.7, 'brut', 'terrazzo', 'ceiling', {'W': [(2.2, 0, 3.8, 2.35)], 'E': [(1.2, 0, 4.8, 2.7)]}); s.doorway('W', 13.25, 3, 1.6, 2.35)
    s.room(x0, y0, x1, y1, h, 'brut', 'terrazzo', 'brut', {'W': [(1.2, 0, 4.8, 2.7), (14.6, 0, 17.8, 2.7)], 'E': [(8.3, 0, 10.9, 2.6), (6.2, .5, 8.1, 2.6), (11.1, .5, 13.0, 2.6), (6.2, 3.2, 13.0, 6.3)], 'N': win, 'S': win})
    s.box((17.0, 3, 2.78), (.3, 3.9, .18), 'paint_dark', .01, sub=.8); s.striplight(14.6, 3, 2.62, PI/2, 1.2, 'e_white0', (.8, 1, .92), 40, 0); s.striplight(16.2, 3, 2.62, PI/2, 1.2, 'black')
    # columns and coffered ceiling
    for x in CX:
        for y in CY: s.mass(x-.4, y-.4, 0, x+.4, y+.4, h, 'brut', 'NSEW', 1.2); s.solid(x-.4, y-.4, x+.4, y+.4); s.box((x, y, .13), (.92, .92, .26), 'paint_dark', .02); s.box((x, y, h-.75), (1.0, 1.0, .1), 'brut', .02)
        s.mass(x-.25, y0, h-.7, x+.25, y1, h, 'brut', 'EWB', .8)
    for y in CY: s.mass(x0, y-.25, h-.55, x1, y+.25, h, 'brut', 'NSB', .8)
    # tall windows: mullions, sills, dirty glass, two broken panes
    for i, x in enumerate(WX):
        for q, y in ((-1, y0), (1, y1)):
            with s.at((x, y, 0), a=0 if q < 0 else PI):
                for u in (-.95, 0, .95): s.box((u, -.1, 3.725), (.07, .2, 5.15), 'paint_dark', .008, sub=1)
                for z in (1.15, 2.85, 4.55, 6.3): s.box((0, -.1, z), (1.9, .2, .07), 'paint_dark', .008, sub=1)
                s.box((0, .08, 1.1), (2.2, .4, .07), 'brut', .012); s.box((0, -.14, 1.02), (2.0, .1, .1), 'brut')
                for u in (-.475, .475):
                    for k, z in enumerate((2.0, 3.7, 5.42)):
                        if (i, q, u > 0, k) in ((1, 1, True, 0), (2, -1, False, 1), (3, 1, False, 2)): s.decal2(3, (u, -.1, z), X, Z, 1.2, 1.7); continue
                        s.quad((u, -.1, z), X, Z, .88, 1.66, 'glass_dirty', two=True)
        if i in (1,): [s.quad((x+.5+g.uniform(-.5, .5), y1-.35-g.random()*.8, .012), rotz(a := g.uniform(0, 6))@X, rotz(a)@Y, g.uniform(.05, .16), g.uniform(.05, .2), 'glass') for _ in range(16)]
    # ground and trees outside the glass
    s.surf((14, 18.9, -.6), X, Y, 23.2, 14, 'forest', dens=.12); s.surf((17, -13, -.6), X, Y, 20.2, 13.2, 'forest', dens=.12); [s.pine(*q) for q in ((20, 24.5, .95, -.6), (23.8, 28, 1.2, -.6), (27.6, 23.8, .85, -.6), (31.8, 26.4, 1.1, -.6), (35, 30, 1.25, -.6), (17, 29, 1.2, -.6), (21.5, -5, .95, -.6), (26, -8, 1.15, -.6), (30.2, -4.6, .85, -.6), (34.4, -8.5, 1.1, -.6))]; s.weeds(18, 19, 36, 21.6, 34, lambda x, y: -.6, (.9, 1.5)); s.weeds(18, -2.6, 36, .1, 34, lambda x, y: -.6, (.9, 1.5))
    # west wall: emblem, timber panel, closed lifts
    s.box((17.05, yc, 2.15), (.1, 8.2, 4.3-.0), 'wood', .01, sub=.8); [s.box((17.11, y, 2.15), (.03, .03, 4.3), 'paint_dark', 0, sub=1.5) for y in np.arange(yc-3.4, yc+3.5, 1.7)]; s.box((17.08, yc, 4.34), (.18, 8.3, .1), 'steel', .01, sub=1)
    s.lathe([(1.86, 0), (1.86, .06), (1.78, .16), (1.74, .16), (1.74, .13), (.001, .13)], 'paint_dark', (17.12, yc, 4.55), X, seg=48); s.decal2(0, (17.262, yc, 4.55), Y, Z, 3.42, 3.42); s.tube([(17.1, yc+1.93*math.cos(t), 4.55+1.93*math.sin(t)) for t in np.linspace(0, 2*PI, 41)], .014, 'e_warm0', 6, step=9, caps=False); s.light('halo', (17.5, yc, 4.55), (1, .74, .40), 9, 0, 3.2, 'area', d=(-1, 0, 0))
    for y in (15.4, 17.0): # lifts
        s.box((16.93, y, 1.25), (.08, 1.36, 2.5), 'steel', .008); s.box((16.98, y+(.34 if y < 16 else .2), 1.22), (.05, .66, 2.4), 'steel_train', .006); s.box((16.98, y-(.34 if y < 16 else .5), 1.22), (.05, .66 if y < 16 else .4, 2.4), 'steel_train', .006); y > 16 and s.quad((16.965, y-.16, 1.22), Y, Z, .3, 2.4, 'black')
        s.box((17.04, y, 2.86), (.06, .7, .2), 'paint_dark', .01); s.quad((17.075, y, 2.86), Y, Z, .3, .12, 'e_red0' if y < 16 else 'black')
    s.surf((16.88, 14.6, 0), Y, Z, 3.2, 2.7, 'paint_dark', dens=.5); s.col.append([16.6, 14.5, 17.02, 17.9, 0, 9]); s.box((17.0, 16.2, 1.25), (.2, .22, 2.6), 'brut', .01); s.box((17.12, 16.2, 1.15), (.02, .1, .16), 'steel'); s.box((17, 16.2, 2.76), (.26, 3.4, .14), 'paint_dark', .01, sub=.8)
    # reception: a curved counter
    arc = [(20.9-1.15*(1-math.cos(t)), yc+3.1*math.sin(t)/math.sin(1.05)) for t in np.linspace(-1.05, 1.05, 9)]
    for i, (a, b) in enumerate(zip(arc[:-1], arc[1:])):
        a, b = V(*a, 0), V(*b, 0); L = np.linalg.norm(b-a); al = math.atan2(*(b-a)[1::-1]); c = (a+b)/2
        with s.at(c, a=al): s.box((0, 0, .52), (L+.03, .09, 1.04), 'wood', .006, sub=.4); s.box((0, -.06, .1), (L+.03, .06, .2), 'paint_dark', .006); s.box((0, .1, 1.07), (L+.06, .46, .05), 'brut', .012); s.box((0, .42, .76), (L-.06, .7, .035), 'wood', .008); s.box((0, -.07, .62), (L-.1, .02, .035), 'steel', .004); s.solid(-L/2, -.14, L/2, .7, 0, 1.08)
        with s.at(c, a=al): i in (2, 5) and s.crt(-.05, .42, .78, PI, 'e_static0' if i == 2 else 'black'); i == 4 and s.box((0, .35, .8), (.42, .3, .05), 'plastic', .01)
    s.light('desk', (20.1, 8.3, 1.25), (.5, .85, .95), 2.2, 0, .25, 'area', d=(-1, 0, 0)); s.chair(19.3, 8.6, -1.2); s.chair(18.6, 11.4, 2.2, True); s.papers(17.6, 6.6, 20.4, 12.6, 26); s.papers(20.3, 8, 20.9, 11.2, 5, 1.1); s.decal2(0, (20.965, yc, .56), Y, Z, .62, .62)
    with s.at((20.55, 11.0, 1.1)): s.lathe([(.001, 0), (.07, 0), (.07, .012), (.01, .025), (.008, .26), (.001, .26)], 'brass', seg=14); s.lathe([(.12, .2), (.085, .3), (.001, .315)], 'paint', seg=18); s.ball((0, 0, .235), .035, 'e_warm0', 8); s.light('banker', (0, 0, .19), (1, .72, .38), 9, 0, .06, 'spot', angle=2.7)
    # waiting area: beam seats in facing rows, planters, map, posters
    def seats(x, y, a, n=4, broke=()):
        with s.at((x, y, 0), a=a):
            s.box((0, .02, .33), (n*.6, .07, .06), 'steel', .008); [s.box((q*(n*.3-.35), .02, .16), (.05, .5, .04), 'steel', .008) or s.box((q*(n*.3-.35), .02, .17), (.05, .06, .3), 'steel') for q in (-1, 1)]
            for i in range(n):
                u = (i-(n-1)/2)*.6
                if i in broke: continue
                s.box((u, -.02, .42), (.52, .5, .07), 'fabric', .03); s.box((u, .24, .7), (.52, .07, .5), 'fabric', .03, R=rotx(-.16)); s.tube([(u-.28, .2, .42), (u-.28, .2, .62), (u-.28, -.2, .62), (u-.28, -.2, .42)], .014, 'steel', 5, bend=.05)
            s.solid(-n*.3, -.28, n*.3, .34, 0, .95)
    seats(26.5, 6.4, 0); seats(26.5, 3.2, PI, broke=(2,)); seats(30.5, 6.4, 0); seats(26.5, 12.8, PI); seats(26.5, 16.0, 0, broke=(0, 1)); seats(30.5, 12.8, PI, broke=(3,)); seats(30.7, 16.0, 0)
    with s.at((28.0, 13.6, .3), R=rotz(.5)@rotx(1.9)): s.box((0, 0, 0), (.52, .5, .07), 'fabric', .03)
    for x, y, d in ((22.5, 5.2, 1), (22.5, 14.0, 1), (34.7, 5.2, 0), (34.7, 14.0, 1)):
        s.box((x, y, .3), (1.5, .8, .6), 'brut', .03, sub=.5); s.box((x, y, .585), (1.32, .62, .06), 'rubble', .01); s.solid(x-.75, y-.4, x+.75, y+.4, 0, .6); [s.grow('dead', x+q*.35, y+g.uniform(-.1, .1), .55, None, g.uniform(.2, .3)) for q in (-1, .2, 1)]; s.weeds(x-.6, y-.2, x+.6, y+.2, 6, lambda x, y: .6, (.35, .8))
    with s.at((28.5, 5.2, 0)): s.box((.0, .43, 1.6), (.7, .03, .95), 'paint_dark', .006); s.decal2(6, (0, .45, 1.6), -X, Z, .64, .86)
    with s.at((28.5, 14.0, 0)): s.box((.0, -.43, 1.6), (.7, .03, .95), 'paint_dark', .006); s.decal2(10, (0, -.45, 1.6), X, Z, .66, .88)
    with s.at((24.5, 14.0, 0)): s.box((.43, 0, 1.6), (.03, .7, .95), 'paint_dark', .006); s.decal2(10, (.45, 0, 1.6), Y, Z, .66, .88)
    with s.at((24.5, 5.2, 0)): s.decal2(2, (.412, -.02, 1.42), Y, Z, .36, .36)
    s.decal2(1, (17.012, 15.9, 4.6), Y, Z, 1.7, 1.7); s.decal2(1, (36.988, 3.2, 4.4), -Y, Z, 1.7, 1.7)
    # front doors: frame, glazing, mat
    for y in (6.15, 8.2, 11.0, 13.05): s.box((37.0, y, 1.33), (.26, .12, 2.66), 'paint_dark', .01, sub=.8)
    for z in (2.66, 3.15, 6.34): s.box((37.0, yc, z), (.26, 7.0, .12), 'paint_dark', .01, sub=.8)
    for y in (7.18, 12.02): s.quad((37.0, y, 1.55), Y, Z, 1.86, 2.1, 'glass_dirty', two=True); s.box((37, y, .48), (.26, 1.9, .06), 'paint_dark', .01)
    for i in range(1, 4): s.box((37, 6.2+i*1.7, 4.75), (.12, .06, 3.1), 'paint_dark', .008, sub=1)
    for i in range(4): i != 2 and s.quad((37.0, 7.05+i*1.7, 4.75), Y, Z, 1.62, 3.0, 'glass_dirty', two=True)
    s.decal2(3, (37.0, 10.45, 4.75), -Y, Z, 1.6, 2.9); s.quad((35.7, yc, .006), X, Y, 1.7, 2.8, 'rubber', ((0, 0), (1, 1))); s.box((36.96, yc, 2.95), (.05, 1.0, .26), 'paint_dark', .01); s.quad((36.93, yc, 2.95), -Y, Z, .9, .2, 'e_exit0', ((0, 0), (1, 1)))
    # fallen ring lamp, two still hanging
    def ring(x, y, z, r, em, P, g_=0, R=None, col=(.82, .95, 1)):
        with s.at((x, y, z), R=np.eye(3) if R is None else R):
            th = np.linspace(0, 2*PI, 33); s.tube([(r*math.cos(t), r*math.sin(t), 0) for t in th], .055, 'paint_dark', 8, step=9, caps=False); s.tube([(r*math.cos(t), r*math.sin(t), -.05) for t in th], .03, em, 6, step=9, caps=False)
            if P: s.light('ring', (0, 0, -.12), col, P, g_, r*1.7, 'area')
    for x, em, P, gr in ((22.6, 'e_white0', 170, 0), (34.4, 'e_white1', 150, 1)): ring(x, yc, 5.2, 1.15, em, P, gr); [s.tube([(x+1.15*math.cos(t), yc+1.15*math.sin(t), 5.2), (x, yc, h)], .006, 'steel', 4, step=9) for t in (.5, 2.6, 4.7)]
    ring(28.9, 10.7, .62, 1.15, 'black', 0, 0, rotz(.6)@roty(.52)); s.tube([(28.6, 9.7, 7.2), (28.65, 9.8, 5.4), (28.8, 9.75, 4.1)], .006, 'steel', 4, step=.6); s.tube([(29.5, 10, 1.1), (29.9, 9.4, .3), (30.5, 9.2, .01), (31.2, 9.5, .01)], .007, 'steel', 4, step=.4); s.solid(28.0, 10.0, 29.9, 11.6, 0, .9); s.heap(28.6, 10.6, 1.1, .9, .08, 26, .02, .09, 'paint_white')
    # light: a few downlights, red lockdown lamps
    for x, y, em, P, gr in ((18.4, 3.0, 'e_warm0', 90, 0), (26.5, 2.4, 'e_warm0', 110, 0), (30.5, 16.8, 'e_warm0', 110, 0), (22.5, 17, 'black', 0, 0), (34.5, 2.4, 'black', 0, 0), (26.5, 16.8, 'black', 0, 0), (30.5, 2.4, 'black', 0, 0)):
        s.lathe([(.001, -.02), (.12, -.02), (.12, -.2), (.15, -.22), (.15, .02)][::-1], 'paint_dark', (x, y, h-.02), seg=18); s.lathe([(.115, -.19), (.001, -.185)], em, (x, y, h-.02), seg=16); P and s.light('down', (x, y, h-.3), (1, .8, .54) if 'warm' in em else (.8, .96, 1), P, gr, .2, 'spot', angle=1.5, blend=.8)
    for x, y in ((17.1, 13.75), (17.1, 5.45)): s.lathe([(.08, 0), (.08, .03), (.06, .05), (.05, .13), (.001, .16)], 'e_red2', (x+.02, y, 3.4), X, seg=12); s.light('alarm', (x+.4, y, 3.4), (1, .05, .02), 60, 2, .12, 'point')
    for y in (5.2, 14): s.lathe([(.08, 0), (.08, .03), (.06, .05), (.05, .13), (.001, .16)], 'e_red2', (36.98, y, 3.4), -X, seg=12); s.light('alarm', (36.6, y, 3.4), (1, .05, .02), 60, 2, .12, 'point')
    s.light('fill', (27, yc, 6.8), (.6, .74, .8), 20, 0, 12, 'area', size_y=9)
    # what people left behind
    for x, y, a, m in ((31.6, 7.9, .4, 'fabric'), (32.3, 8.1, 1.2, 'paint_red'), (23.2, 11.9, -.4, 'paint_dark')):
        with s.at((x, y, 0), a=a): s.box((0, 0, .29), (.5, .22, .5), m, .04); s.box((0, 0, .57), (.2, .03, .06), 'steel', .01); [s.lathe([(.001, -.02), (.035, -.02), (.035, .02), (.001, .02)], 'rubber', (q*.2, 0, .035), X, seg=8) for q in (-1, 1)]; s.solid(-.25, -.12, .25, .12, 0, .55)
    s.lathe([(.17, 0), (.17, .02), (.13, .03), (.03, .5), (.001, .52)], 'paint_yellow', (24.3, 8.0, 0), seg=14)
    s.carton(18.0, 5.4, 0, .2); s.carton(18.5, 5.5, 0, -.4); s.carton(18.1, 5.45, .27, .5); s.solid(17.7, 5.1, 18.8, 5.8, 0, .5); s.crate(35.9, 17.6, 0, .15, .9, .7, .7); s.crate(36.0, 1.6, 0, -.1, .8, .8, .6); s.papers(18, 1, 36.6, 18.2, 130); s.papers(21, 7, 27, 12, 40); s.heap(24.6, 17.6, 1.2, .6, .2, 16, .03, .14)
    [s.decal(2, (g.uniform(19, 35), g.uniform(2, 17), .005+i*.0004), X, Y, 2.8, 2.8) for i in range(9)]; [s.decal(1, (g.uniform(19, 35), g.uniform(2, 17), .0095+i*.0004), X, Y, 1.6, 1.6) for i in range(4)]; [s.decal2(13, (g.uniform(19, 35), g.uniform(2, 17), .004), rotz(a := g.uniform(0, 6.28))@X, rotz(a)@Y, 2, 2) for _ in range(6)]
    for x, y, w in ((17.012, 6.9-1.3, 1.4), (17.012, 13.6, 1.3)): s.decal2(15, (x, y, 5.4), Y, Z, w, 2.4)
    for x in (24.5, 32.5): s.decal2(15, (x, y1-.012, 5.0), -X, Z, 1.3, 2.4); s.decal2(15, (x, y0+.012, 5.0), X, Z, 1.3, 2.4)
    s.cctv((20.95, 14.0, 4.2), -1.2); s.cctv((36.8, 5.0, 4.3), PI*.4, broken=True); s.conduit([(36.96, 5.2, 3.4), (36.96, 5.2, 6.9), (36.96, 1, 6.9)], .02); s.conduit([(17.04, 13.75, 3.4), (17.04, 13.75, 6.9)], .02)
    for x, y, l in ((28.6, 9.4, 1.6), (28.9, 9.9, 2.2), (34, 4, 1.1), (19.5, 15.4, 1.4)): s.hang((x, y, h), l, .009, .4)
    for p in ((20.6, 9.0, 1.11), (30.2, 6.35, .47), (26.9, 16.0, .47), (35.8, 17.6, .72), (18.2, 1.3, .02)): s.pt('item', *p)
    s.pt('note', 20.75, 10.4, 1.1); s.pt('lurk', 35.6, 3.6, 0); s.pt('lurk', 18.4, 17.4, 0); s.pt('lurk', 32.6, 17.4, 0); s.pt('lurk', 22.6, 1.6, 0); s.pt('lurk', 18.1, 9.6, 0); return s

def truck(s, x, y, a): # box lorry, nose at -x
    with s.at((x, y, 0), a=a):
        s.box((1.2, 0, 2.15), (4.9, 2.34, 2.5), 'container', .03, sub=.6); [s.box((q, 0, 2.15), (.1, 2.42, 2.6), 'steel', .01, sub=.8) for q in (-1.24, 3.66)]; s.box((.6, 0, .78), (6.6, .9, .2), 'paint_dark', .02, sub=.8); s.box((3.7, 0, .62), (.08, 2.2, .16), 'hazard', .01)
        P = np.array([[(u, v*w, z) for v in (-1, -.6, 0, .6, 1)] for u, w, z in ((-3.32, 1.06, .55), (-3.36, 1.08, 1.0), (-3.3, 1.08, 1.45))]); s.sheet(P, 'paint', None, True); s.box((-2.35, 0, 1.0), (1.86, 2.16, .95), 'paint', .05, sub=.5); s.box((-2.0, 0, 2.62), (1.3, 1.96, .1), 'paint', .04)
        for q in (-1, 1): s.box((-1.45, q*1.02, 2.0), (.16, .08, 1.2), 'paint', .02); s.tube([(-3.2, q*1.0, 1.46), (-2.62, q*.95, 2.6)], .045, 'paint', 6, step=9); s.quad((-2.15, q*1.0, 2.02), X*-q, Z, 1.2, 1.05, 'glass_dirty', two=True); s.box((-3.38, q*.78, .82), (.06, .3, .2), 'glass', .02); s.tube([(-3.1, q*1.05, 1.5), (-3.2, q*1.35, 1.7), (-3.2, q*1.35, 2.1)], .014, 'steel', 5); s.box((-3.2, q*1.37, 1.9), (.05, .16, .34), 'paint_dark', .015)
        s.sheet(np.array([[(-3.26, v*.98, 1.5) for v in (-1, 0, 1)], [(-2.62, v*.9, 2.56) for v in (-1, 0, 1)]]), 'glass_dirty', None, True); s.box((-3.42, 0, .55), (.14, 2.2, .26), 'steel', .03); [s.box((-3.385, 0, .95+k*.1), (.03, 1.1, .04), 'black', .003) for k in range(4)]
        for u in (-2.35, 2.35):
            for q in (-1, 1): s.lathe([(.001, -.14), (.26, -.14), (.42, -.13), (.45, -.08), (.45, .08), (.42, .13), (.27, .1), (.2, .04), (.001, .05)], 'rubber', (u, q*.95, .45), (0, q, 0), seg=22)
        s.solid(-3.5, -1.2, 3.7, 1.2, 0, 3.3)
def dish(s, p, d, R, mat='paint_white'): # parabolic antenna with ribs, feed and struts
    d = nrm(np.asarray(d, float)); f = R*.8; pr = [(r, r*r/(4*f)) for r in np.linspace(.001, R, 9)]; s.lathe(pr[::-1], mat, p, d, seg=40, flat=-1); s.lathe([(r, z-.05) for r, z in pr], 'steel', p, d, seg=40, flat=-1); fr = frame(d); p = np.asarray(p, float); W = lambda r, a, z: p+fr[:, 0]*r*math.cos(a)+fr[:, 1]*r*math.sin(a)+d*z
    s.tube([W(R, a, R*R/(4*f)) for a in np.linspace(0, 2*PI, 41)], .07, 'steel', 6, step=9, caps=False); [s.tube([W(r, a, r*r/(4*f)-.18-.35*(1-r/R)) for r in (.6, R*.5, R)], .05, 'steel', 5, step=9) for a in np.arange(12)/12*2*PI]; [s.tube([W(r, a, r*r/(4*f)-.22) for a in np.linspace(0, 2*PI, 31)], .04, 'steel', 5, step=9, caps=False) for r in (R*.4, R*.72)]
    [s.tube([W(R*.86, a, (R*.86)**2/(4*f)), W(.25, a, f)], .045, 'steel', 6, step=2) for a in (.5, .5+2.094, .5+4.189)]; s.lathe([(.001, f-.35), (.34, f-.3), (.4, f), (.24, f+.3), (.001, f+.4)], 'paint_dark', p, d, seg=16); return p+d*(f+.5)

def exterior():
    s = Out('exterior', (37.25, -14, 77, 34)); g = s.rng; s.night(); FX = 37.25; yc = 9.6
    isl = [(47.5, 18, 62.5, 29.5), (62.5, -4, 74.5, 3.6)]; s.surf((FX, -14.1, 0), X, Y, 77-FX, 48.1, 'asphalt', [(a-FX, b+14.1, c-FX, d+14.1) for a, b, c, d in isl])
    for a, b, c, d in isl:
        s.surf((a, b, 0), X, Y, c-a, d-b, 'forest', dens=.6); [s.box(((a+c)/2, y, .06), (c-a+.3, .16, .22), 'brut', .025, sub=1.2) for y in (b, d)]; [s.box((x, (b+d)/2, .06), (.16, d-b, .22), 'brut', .025, sub=1.2) for x in (a, c)]
    # main block with the lobby front, overhanging upper floors on piers
    DOOR = [(8.3, 0, 10.9, 2.6), (6.2, .5, 8.1, 2.6), (11.1, .5, 13.0, 2.6), (6.2, 3.2, 13.0, 6.3)]; s.mass(20, -6, 0, FX, 27, 7.4, 'brut', 'E', 1.0, {'E': DOOR}); s.mass(22, -4.4, 7.4, 40.6, 24.4, 13.4, 'brut', 'NSEB', .8, {}); s.surf((22, -4.4, 13.4), X, Y, 18.6, 28.8, 'brut', dens=.25); s.surf((20, -6, 7.4), X, Y, 17.25, 33, 'brut', dens=.2)
    s.col += [[36.9, -14, FX, 8.3, 0, 9], [36.9, 10.9, FX, 34, 0, 9]]
    for y in (-3.2, 2.2, 6.0, 13.2, 17.0, 22.6): s.mass(39.0, y-.45, 0, 40.0, y+.45, 7.4, 'brut', 'NSEW', 1.0); s.solid(39.0, y-.45, 40.0, y+.45); s.box((39.5, y, .1), (1.16, 1.06, .22), 'brut', .03)
    s.box((40.62, 10, 13.5), (.5, 29.2, .5), 'brut', .03, sub=1); s.box((40.62, 10, 7.55), (.36, 28.9, .4), 'brut', .03, sub=1)
    for i in range(17): s.box((40.95, -4.2+i*1.775, 10.5), (.75, .36, 5.6), 'brut', .025, sub=.9)
    lit = {2: 'e_win0', 5: 'e_win0', 6: 'e_win1', 11: 'e_winc0', 13: 'e_win0'}
    for i in range(16):
        y = -4.2+(i+.5)*1.775
        for z in (9.15, 11.9): e = lit.get(i) if z < 10 else {8: 'e_win0', 3: 'e_winc0'}.get(i); s.quad((40.63, y, z), Y, Z, 1.36, 1.9, e or 'glass'); e or s.quad((40.615, y, z), Y, Z, 1.36, 1.9, 'black'); s.box((40.66, y, z), (.05, .05, 1.9), 'paint_dark', 0, sub=2); s.box((40.66, y, z-.5), (.05, 1.36, .05), 'paint_dark', 0, sub=2); e and s.light('win', (41.0, y, z), (1, .66, .32) if 'winc' not in e else (.6, .85, 1), 7, int(e[-1]), .9, 'area', d=(1, 0, -.3))
        if i in (4, 9, 14): s.decal2(3, (40.655, y, 9.2), Y, Z, 1.36, 1.7)
    for y in (0.4, 19.6, 24.6): # ground floor strip windows under the overhang
        s.box((FX+.03, y, 2.6), (.12, 2.6, 1.5), 'paint_dark', .015); s.quad((FX+.1, y, 2.6), Y, Z, 2.4, 1.3, 'e_win0' if y > 24 else 'black'); s.quad((FX+.105, y, 2.6), Y, Z, 2.4, 1.3, 'glass_dirty'); [s.box((FX+.13, y+q, 2.6), (.05, .05, 1.35), 'steel', .004) for q in (-.6, 0, .6)]
    s.light('win', (FX+.6, 24.6, 2.6), (1, .66, .32), 14, 0, 1.6, 'area', d=(1, 0, -.4))
    for y in (6.15, 8.2, 11.0, 13.05): s.box((FX-.05, y, 1.33), (.34, .14, 2.66), 'paint_dark', .01, sub=.8)
    for z in (2.66, 3.15, 6.34): s.box((FX-.05, yc, z), (.34, 7.0, .14), 'paint_dark', .01, sub=.8)
    s.box((38.4, yc, 2.95), (2.4, 5.0, .16), 'brut', .02, sub=.6); s.quad((38.4, yc, 2.865), X, -Y, 1.2, .3, 'e_white0'); s.light('canopy', (38.5, yc, 2.8), (.86, .95, 1), 60, 0, 1.2, 'area')
    s.lathe([(1.5, 0), (1.5, .1), (.001, .1)], 'paint_dark', (FX, 15.6, 5.5), X, seg=36); s.decal2(0, (FX+.11, 15.6, 5.5), Y, Z, 2.8, 2.8); s.decal2(1, (FX+.01, 3.9, 5.4), Y, Z, 2.4, 2.4); s.decal2(5, (FX+.01, 5.2, 1.7), Y, Z, .9, .9); [s.decal2(15, (FX+.012, y, z), Y, Z, 1.8, 3) for y, z in ((-2, 5.7), (21.6, 5.7), (26, 5.8), (14.0, 6))]
    # tower, roof plant and the big dish
    s.mass(24, 12.6, 13.4, 35.5, 23.6, 27, 'brut', 'NSET', .45); [s.box((35.65, 13.6+i*1.8, 20.2), (.5, .5, 13.6), 'brut', .03, sub=2.5) for i in range(6)]
    for i, z in ((0, 15.6), (1, 18.6), (2, 18.6), (3, 21.6), (4, 15.6), (2, 24.4), (0, 24.4), (4, 21.6), (1, 15.6), (3, 24.4)): e = {(2, 18.6): 'e_win0', (0, 24.4): 'e_winc0'}.get((i, z)); s.quad((35.52, 14.5+i*1.8, z), Y, Z, 1.2, 1.6, e or 'black')
    for q in ((35.4, 12.8), (35.4, 23.4)): s.beacon((*q, 27.05), 60, .2)
    s.beacon((40.6, -4.3, 13.8), 34, .15); s.beacon((40.6, 24.3, 13.8), 34, .15); s.lattice(31, 18, 7, 1.6, .5, 4, z0=27, r=.05); s.beacon((31, 18, 34), 30, .16); [s.tube([(31+q, 18, 28+k*1.6), (31+q, 18, 30.4+k*1.6)], .03, 'steel', 5) for k, q in enumerate((-.9, .9, -.7))]
    s.lathe([(2.6, 0), (2.6, .5), (1.7, .7), (1.5, 2.6), (1.7, 2.9), (.001, 3)], 'brut', (34.8, 2.6, 13.4), seg=24); s.box((34.8, 2.6, 16.8), (1.6, 2.2, 1.5), 'paint_dark', .06); tip = dish(s, (35.6, 2.9, 18.3), (.72, .28, .62), 5.8); s.beacon(tip, 26, .12); s.tube([(34.6, 2.0, 16.6), (35.2, 2.6, 17.9)], .3, 'steel', 10); s.box((28, 8, 14.2), (3.4, 2.2, 1.6), 'steel', .04); s.box((37.6, 11.2, 14.1), (2.6, 1.6, 1.4), 'steel', .04); [s.lathe([(.5, 0), (.5, .2), (.42, .25), (.001, .25)], 'paint_dark', (37.6+q, 11.2, 14.8), seg=16) for q in (-.6, .6)]
    s.light('dishwash', (39.6, -.6, 14.2), (.72, .86, 1), 3600, 0, .4, 'spot', d=nrm(V(-.72, .52, .75)).tolist(), angle=1.5, blend=.7, vol=0)
    # loading dock, lower wing and lorry
    s.mass(30, -14, 0, 43, -6, 5.2, 'brut', 'NE', .9, {'E': [(-13.2, 0, -10.4, 3.4), (-9.6, 0, -6.8, 3.4)]}); s.surf((30, -14, 5.2), X, Y, 13, 8, 'brut', dens=.2); s.col.append([FX, -14, 43, -6, 0, 9])
    for y in (-11.8, -8.2):
        P = np.array([[(42.72+.035*math.cos(z*22), y+q, z) for q in (-1.4, 0, 1.4)] for z in np.linspace(0 if y < -9 else .7, 3.4, 48 if y < -9 else 38)]); s.sheet(P, 'steel', None, False); [s.box((42.9, y+q*1.45, 1.7), (.3, .1, 3.4), 'hazard', .01, sub=.8) for q in (-1, 1)]; s.box((42.9, y, 3.46), (.34, 3.0, .14), 'paint_dark', .01); s.box((43.02, y, 4.1), (.06, 1.0, .5), 'paint_dark', .01); s.lathe([(.12, 0), (.1, .16), (.001, .2)], 'e_warm0' if y < -9 else 'black', (43.05, y, 3.86), V(1, 0, -.6), seg=12)
    s.quad((42.6, -8.2, .35), Y, Z, 2.8, .72, 'black'); s.light('dock', (43.5, -11.8, 3.7), (1, .7, .36), 46, 0, .3, 'spot', d=(.4, 0, -1), angle=2.2, blend=.6); s.box((41.4, -9.8, 5.35), (3.4, 7.4, .2), 'brut', .02, sub=1); [s.box((43.25, y, .45), (.5, .28, .3), 'rubber', .04) for y in (-13, -10.6, -9.4, -7)]
    truck(s, 48.2, -11.7, PI); s.crate(45.0, -7.6, 0, .1, 1.1, .9, .8); s.crate(45.1, -7.5, .8, -.15, .8, .7, .55); s.crate(46.4, -7.3, 0, .4, .9, .9, .7); s.drum(44.2, -6.7); s.drum(47.8, -7.6, 0, 'paint_yellow'); s.papers(43.5, -13, 48, -7, 14)
    # north wing
    s.mass(30, 27, 0, 41, 34, 4.6, 'brut', 'ES', .8); s.surf((30, 27, 4.6), X, Y, 11, 7, 'brut', dens=.2); s.col.append([FX, 27, 41, 34, 0, 9]); s.box((41.05, 30.4, 1.1), (.12, 1.3, 2.2), 'door_green', .015); s.box((41.12, 30.4, 1.6), (.04, .4, .5), 'glass_dirty', .004); s.box((41.3, 30.4, 2.5), (.9, 1.8, .08), 'steel', .01); s.bulkhead('W', 41.02, 29.3, 2.4, (1, .74, .4), 26); s.junction('W', 41, 32, 1.5, .6, .8); s.junction('W', 41, 32.8, 1.4, .4, .6); s.conduit([(41.05, 32, 1.9), (41.05, 32, 4.5)], .03); s.decal2(4, (41.17, 32, 1.55), Y, Z, .34, .34)
    # yard walls and gates to the other areas
    def wall(a, b, y, up):
        s.mass(a, y-.15, 0, b, y+.15, 3.1, 'brut', 'NSEWT', .8); s.box(((a+b)/2, y, 3.14), (b-a, .44, .1), 'brut', .02, sub=1.2); s.col.append([a, y-.2, b, y+.2, 0, 9]); [s.tube([(a, y, 3.35+k*.17), (b, y, 3.35+k*.17)], .006, 'steel', 3, step=2.2) for k in (0, 1)]; [s.tube([(x, y, 3.1), (x, y, 3.6)], .015, 'steel', 4) for x in np.arange(a+.3, b, 2.4)]
    wall(41, 57.3, 34.15, 1); wall(62.7, 77, 34.15, 1); wall(43, 50.4, -14.15, 0); wall(57.6, 77, -14.15, 0)
    for x, y in ((57.3, 34.1), (62.7, 34.1), (50.4, -14.1), (57.6, -14.1)): s.box((x, y, 1.8), (.7, .7, 3.6), 'brut', .03, sub=.6); s.box((x, y, 3.64), (.86, .86, .1), 'brut', .02); s.solid(x-.35, y-.35, x+.35, y+.35); s.beacon((x, y, 3.7), 11)
    s.decal2(7, (56.2, 33.985, 1.8), X, Z, 1.5, 1.5); s.decal2(4, (59.0, -13.985, 1.8), -X, Z, 1.1, 1.1); s.decal2(5, (49.2, -13.985, 1.7), -X, Z, 1.1, 1.1); s.tube([(50.4, -14.1, 3.3), (57.6, -14.1, 3.3)], .07, 'paint_yellow', 8, step=1); s.tube([(57.3, 34.1, 3.3), (62.7, 34.1, 3.3)], .07, 'paint_yellow', 8, step=1)
    # sign, island, mast
    s.box((55, 16.4, 1.7), (4.6, .7, 3.4), 'brut', .05, sub=.4); s.box((55, 16.4, .1), (5.2, 1.3, .24), 'brut', .03); s.decal2(0, (54.1, 16.04, 1.95), X, Z, 2.1, 2.1); s.decal2(1, (56.3, 16.04, 1.6), X, Z, 1.2, 1.2); s.solid(52.7, 16.0, 57.3, 16.8); s.box((54.1, 15.2, .1), (.5, .25, .16), 'paint_dark', .02); s.light('signwash', (54.6, 14.9, .25), (1, .8, .5), 40, 0, .15, 'spot', d=nrm(V(.05, .75, .75)).tolist(), angle=1.7, blend=.6, vol=0)
    s.lattice(69.5, 27.5, 21, 2.2, .7, 9, r=.05); s.box((69.5, 27.5, .15), (3.0, 3.0, .3), 'brut', .03); s.solid(68.1, 26.1, 70.9, 28.9); s.beacon((69.5, 27.5, 21), 70, .18); s.beacon((70.2, 27.5, 11), 26, .11); [s.tube([(69.5, 27.5, 17), (69.5+q*7, 27.5+p*5.6, .1)], .012, 'steel', 4, step=4) for q in (-1, 1) for p in (-1, 1)]; dish(s, (70.1, 27.0, 13.5), (.6, -.75, .15), .9); dish(s, (69.0, 26.9, 15.2), (-.8, -.6, .1), .7); s.box((72.6, 30.6, 1.2), (2.6, 2.2, 2.4), 'container', .03, sub=.6); s.solid(71.3, 29.5, 73.9, 31.7); s.cable((71.3, 30, 2.2), (69.9, 28, 3.2), .3, .02)
    # generator and transformer cage
    s.chain((64, -12.8), (64, -6.2), 2.4); s.chain((74.6, -12.8), (74.6, -6.2), 2.4); s.chain((74.6, -6.2), (64, -6.2), 2.4); s.col.append([64, -14, 74.6, -6.1, 0, 9]); s.box((69.3, -9.6, .1), (10, 6.4, .2), 'brut', .02, sub=1.2)
    with s.at((67.0, -10, .2)): # transformer
        s.box((0, 0, 1.1), (1.7, 2.2, 1.9), 'paint', .05, sub=.5); [s.box((q*1.12, -.9+k*.225, 1.05), (.5, .03, 1.5), 'paint', .004, sub=.8) for q in (-1, 1) for k in range(9)]; s.tube([(-.6, -1.2, 2.5), (-.6, 1.0, 2.5)], .28, 'paint', 12, step=.7); [s.tube([(-.6, y, 2.0), (-.6, y, 2.35)], .06, 'paint', 6) for y in (-.8, .6)]
        for y in (-.7, 0, .7): s.lathe([(.06, 2.05), (.13, 2.1), (.07, 2.16), (.13, 2.24), (.07, 2.3), (.12, 2.38), (.06, 2.44), (.1, 2.52), (.04, 2.58), (.03, 2.8)], 'plastic', (.35, y, 0), seg=12); s.cable((.35, y, 2.8), (5.4, y*.8+.6, 6.4), .5, .012)
        s.quad((.0, 1.105, 1.2), -X, Z, .7, .7, 'steel'); s.decal2(4, (0, 1.112, 1.2), -X, Z, .6, .6)
    with s.at((71.4, -10.2, .2)): # diesel set
        s.box((0, 0, 1.15), (2.0, 4.2, 1.9), 'container', .04, sub=.5); s.box((0, 0, .1), (2.2, 4.5, .2), 'paint_dark', .02); [s.box((-1.02, -1.4+k*.14, 1.3), (.03, .05, 1.1), 'black', 0) for k in range(9)]; s.box((-1.03, 1.2, 1.3), (.05, .9, 1.1), 'paint', .01); s.quad((-1.062, 1.2, 1.5), -Y, Z, .5, .3, 'e_gauge0'); s.quad((-1.062, 1.2, 1.12), -Y, Z, .1, .08, 'e_red0'); s.pipe([(.3, 1.4, 2.0), (.3, 1.4, 3.0), (.3, .9, 3.3)], .11, 'pipe', 10); s.light('genset', (-1.6, 1.2, 1.5), (.4, .95, .8), 3, 0, .4, 'area', d=(-1, 0, 0))
    s.decal2(5, (66.5, -6.13, 1.4), -X, Z, .9, .9); s.box((66.5, -6.165, 1.4), (.92, .02, .92), 'plastic', .003); s.lathe([(.13, 0), (.1, 7.4)], 'bark', (72.4, -9.4+5.6, 0), seg=9); s.box((72.4, -3.8, 6.8), (2.0, .12, .14), 'wood', .01); s.solid(72.2, -4, 72.6, -3.6); [s.cable((72.4+q*.8, -3.8, 6.95), (40.9, 3+q*2, 13.2), 2.4, .013, n=18) for q in (-1, 0, 1)]
    s.cable((64, -7, .05), (58, -2, .03), 0, .03, n=6); s.tube([(64, -7, .04), (60, -4.5, .04), (56, -5.4, .04), (49, -4.8, .04), (43, -5.6, .05)], .035, 'rubber', 6, bend=1.4)
    # lamps
    s.lamp(46.2, 16.2, -PI/2, 7, P=560); s.lamp(60.6, 4.6, PI/2+.5, 7, (1, .6, .26), 560, 0); s.lamp(74.6, 14.6, -PI*.75, 7, (1, .62, .3), 460, 1, 'e_sodium1'); s.lamp(47.6, -4.2, .4, 7, P=0, em='black'); s.lamp(64.4, 31.4, -PI/2-.4, 7, P=480)
    s.box((40.95, -1.0, 7.0), (.4, .5, .3), 'paint_dark', .02); s.light('flood', (41.2, 0, 6.9), (.84, .94, 1), 380, 0, .3, 'spot', d=nrm(V(.7, .1, -.7)).tolist(), angle=1.7, blend=.6); s.quad((41.16, -1.0, 6.98), Y, Z, .4, .22, 'e_white0'); s.cctv((40.2, 6.0, 5.4), -PI/2-.4); s.cctv((40.2, 13.2, 5.4), -PI/2+.5, broken=True)
    for x, y, d, P, c in ((44.6, -1.8, (-.42, .16, .9), 1500, (.80, .90, 1)), (44.6, 20.8, (-.42, -.12, .9), 1300, (.80, .90, 1)), (43.0, 9.6, (-.24, .12, .96), 700, (1, .74, .46))): # floods set in the yard, thrown up the front
        s.box((x, y, .12), (.5, .6, .24), 'brut', .03); s.box((x-.02, y, .36), (.2, .5, .32), 'paint_dark', .03, R=roty(-.45)); s.quad((x-.13, y, .43), Y, V(-.43, 0, .9)@np.diag((-1, 1, 1)), .42, .24, 'e_white0'); s.solid(x-.25, y-.3, x+.25, y+.3, 0, .55); s.light('flood', (x-.2, y, .6), c, P, 0, .3, 'spot', d=nrm(V(*d)).tolist(), angle=1.75, blend=.7, vol=.4)
    s.light('towerwash', (39.6, 18, 13.9), (.78, .88, 1), 900, 0, .3, 'spot', d=nrm(V(-.42, 0, .9)).tolist(), angle=1.5, blend=.7, vol=0); s.box((39.6, 18, 13.65), (.4, .7, .4), 'paint_dark', .03)
    # street furniture, wrecks, storm debris
    s.car(68.2, 20.6, -.5); s.car(66.6, 16.9, -.34+PI); s.jersey(44.4, 3.2, 1.2); s.jersey(45.4, 5.6, .9); s.drum(43.8, 15.4); s.drum(44.5, 15.9, 0, 'paint_dark'); s.drum(58.8, 30.6, .7, 'paint', True); [s.box((42.6+i*1.15, 24.9, .55), (.1, .1, 1.1), 'paint_yellow', .01) for i in range(4)]
    for x, y in ((41.6, 7.0), (41.6, 12.2)): s.box((x, y, .38), (.7, 1.8, .76), 'brut', .04, sub=.5); s.weeds(x-.25, y-.7, x+.25, y+.7, 6, lambda x, y: .74, (.6, 1.1)); s.solid(x-.35, y-.9, x+.35, y+.9, 0, .8)
    for i in range(5): s.lathe([(.055, 0), (.055, .8), (.03, .85), (.001, .86)], 'paint_yellow', (42.4, 7.4+i*1.1, 0), seg=10); s.solid(42.33, 7.33+i*1.1, 42.47, 7.47+i*1.1, 0, .85)
    for _ in range(15): s.decal2(13, (g.uniform(43, 75), g.uniform(-5, 16), .003), rotz(a := g.uniform(0, 6.28))@X, rotz(a)@Y, *(2*[g.uniform(1.6, 3)]))
    [s.decal(2, (g.uniform(43, 75), g.uniform(4, 15), .005+i*.0004), X, Y, 2.8, 2.8) for i in range(8)]; [s.box((46+i*3, 9.6, .004), (1.4, .12, .003), 'paint_yellow', 0, sub=1.5) for i in range(11) if i not in (3, 6, 7)]; s.papers(42, 3, 60, 16, 24, .006)
    s.woods(48.6, 19.2, 61.6, 28.6, 9, dmin=3.2, big=(.55, .9), dead=.45); s.woods(63.6, -3, 73.4, 2.6, 5, dmin=3, big=(.6, .95), dead=.3); [s.solid(q[0]-.22, q[1]-.22, q[0]+.22, q[1]+.22) for k in ('pine', 'dead') for q in s.inst[k]]; s.woods(41.5, 35.5, 57, 41, 12, f=lambda x, y: -1.2); s.woods(64, 35.5, 78, 41, 9, f=lambda x, y: -1.2)
    s.weeds(48, 18.4, 62, 29.2, 110); s.weeds(63, -3.6, 74, 3.2, 80); s.weeds(43.2, 33.0, 57, 33.9, 30); s.weeds(63, 33.0, 76.6, 33.9, 24); s.weeds(58, -13.9, 76, -13.2, 18); s.weeds(37.5, 14, 39, 26, 16, k=(.4, .9)); s.weeds(76.2, 15, 76.8, 33, 26); s.weeds(76.2, -13, 76.8, 4.4, 24); s.weeds(44, 0, 74, 16, 16, k=(.25, .55))
    [s.rock((g.uniform(48.5, 61.5), g.uniform(19, 28.6), 0), g.uniform(.15, .5)) for _ in range(12)]; s.heap(42.0, 26.0, 1.0, .8, .4, 20, .08, .26); s.solid(41.3, 25.4, 42.8, 26.6, 0, .4)
    for p in ((45.05, -7.5, 1.36), (56.2, 15.5, .02), (71.4, 18.9, .02), (42.2, 31.4, .02), (62.2, -5.2, .02)): s.pt('item', *p)
    s.pt('note', 41.6, 12.9, .78); s.pt('lurk', 75, 31, 0); s.pt('lurk', 75.4, -5, 0); s.pt('lurk', 42.6, 20.4, 0); s.pt('lurk', 52, -8.6, 0); s.pt('lurk', 64, 24, 0); return s

def industrial():
    s = Out('industrial', (42, -46, 77, -14)); g = s.rng; s.night(); s.surf((41, -47, 0), X, Y, 37, 32.9, 'asphalt')
    # cliff on the west side, with the cave mouth at y -30..-26
    cl = lambda y, z: 42.15-1.6*(vnoise(y*.33+7, z*.4)-.45)-.7*(vnoise(y*1.1, z*1.2+9)-.5)-.18*(vnoise(y*3.3, z*3.1)-.5)-z*.16
    def cliff(y0, y1, z0, z1): ny, nz = max(3, round((y1-y0)/.55)), max(3, round((z1-z0)/.55)); P = np.array([[(cl(y, z), y, z) for y in np.linspace(y0, y1, ny+1)] for z in np.linspace(z0, z1, nz+1)]); s.sheet(P, 'cavewall', np.stack([P[..., 1], P[..., 2]], -1)/2.6)
    cliff(-47, -30.1, -.2, 11); cliff(-25.9, -13, -.2, 11); cliff(-30.1, -25.9, 3.5, 11); s.col += [[40.6, -47, 42.2, -30, 0, 9], [40.6, -26, 42.2, -14, 0, 9]]; s.terrain(24, -47, 41.2, -13, lambda x, y: 10.6+1.4*vnoise(x*.2, y*.2), step=2.4)
    for y, z, r in ((-30.4, .3, .9), (-30.7, 1.4, .8), (-30.3, 2.4, .75), (-29.6, 3.5, .8), (-28.2, 3.9, .9), (-26.6, 3.6, .85), (-25.7, 2.5, .8), (-25.4, 1.3, .85), (-25.6, .3, .95)): s.rock((41.9, y, z), r, 'cavewall', .9)
    for i in range(8): y = -30.1+i*.6; s.tube([(41.8, y, 4.6), (42.1, y+g.uniform(-.1, .1), 4.0), (42.0, y+g.uniform(-.2, .2), 3.5-g.uniform(.3, 1.2))], [.05, .035, .01], 'bark', 5, step=.5)
    # storage: domed tank and three silos
    with s.at((50.4, -39.6, 0)):
        R, H = 4.8, 7.2; s.lathe([(R+.5, 0), (R+.5, .3), (R, .3), (R, H*.33), (R+.05, H*.34), (R, H*.35), (R, H*.66), (R+.05, H*.67), (R, H*.68), (R, H)]+[(R*math.cos(t), H+R*.46*math.sin(t)) for t in np.linspace(.12, PI/2-.001, 8)], 'rustwall', seg=44, flat=.86); s.solid(-R*.9, -R*.9, R*.9, R*.9); s.solid(-R*1.05, -R*.45, R*1.05, R*.45); s.solid(-R*.45, -R*1.05, R*.45, R*1.05)
        for t in np.arange(20)/20*2*PI: s.box((math.cos(t)*(R+.06), math.sin(t)*(R+.06), H/2+.1), (.1, .14, H), 'rustwall', .01, R=rotz(t), sub=1.4)
        s.tube([((R+.75)*math.cos(t), (R+.75)*math.sin(t), H+1.0) for t in np.linspace(0, 2*PI, 37)], .03, 'steel', 5, step=9, caps=False); s.tube([((R+.75)*math.cos(t), (R+.75)*math.sin(t), H+.5) for t in np.linspace(0, 2*PI, 37)], .02, 'steel', 5, step=9, caps=False); s.lathe([(R, H-.08), (R+.8, H-.08), (R+.8, H), (R, H)], 'steel', seg=36, flat=.9); [s.tube([((R+.75)*math.cos(t), (R+.75)*math.sin(t), H), ((R+.75)*math.cos(t), (R+.75)*math.sin(t), H+1)], .022, 'steel', 5, step=2) for t in np.arange(18)/18*2*PI]
        for i in range(34): t = .2+i*.052; z = .2+i*.205; s.box(((R+.62)*math.cos(t), (R+.62)*math.sin(t), z), (.9, .3, .05), 'steel', .004, R=rotz(t))
        for q in (1.0, 0): s.tube([((R+1.05)*math.cos(.2+i*.052), (R+1.05)*math.sin(.2+i*.052), .2+i*.205+q) for i in range(0, 35, 2)], .022, 'steel', 5, step=9)
        s.lathe([(.7, H+R*.45), (.7, H+R*.52), (.001, H+R*.53)], 'steel', seg=16); s.decal2(4, (R*.985, 1.2, 2.0), nrm(V(-.24, 1, 0)), Z, 1.4, 1.4)
        s.pipe([(R*.8, R*.7, .9), (R*1.05, R*1.2, .9), (R*1.05, 9.5, .9), (R*1.05, 9.5, 4.3)], .22, 'pipe', 16, fl=[(0, .8), (1, .2), (1, .75), (2, .4)]); s.wheel((R*1.05+.5, 7.2, .9), X, .28); s.tube([(R*1.05, 7.2, .9), (R*1.05+.5, 7.2, .9)], .045, 'steel', 8); s.box((R*1.05, 8.4, .35), (.4, .6, .7), 'brut', .03); s.solid(R*1.05-.35, R*1.1, R*1.05+.35, 9.8, 0, 1.2)
    for i, (x, h) in enumerate(((61.6, 13), (66.4, 15), (71.2, 13.6))):
        with s.at((x, -42.2, 0)):
            R = 2.05; s.lathe([(R+.2, 0), (R+.2, .4), (R, .4), *[(R+(.03 if k % 2 else 0), .4+(h-.4)*k/12) for k in range(1, 13)], (R*.5, h+.9), (.3, h+1.1), (.001, h+1.15)], 'steel_train' if i != 1 else 'rustwall', seg=34, flat=.8); s.solid(-R, -R, R, R); [s.tube([(-R-.12, q*.22, .3), (-R-.12, q*.22, h+.9)], .02, 'steel', 5, step=2) for q in (-1, 1)] if i == 0 else None
            [s.tube([(R*1.02*math.cos(t), R*1.02*math.sin(t), z) for t in np.linspace(0, 2*PI, 31)], .045, 'steel', 6, step=9, caps=False) for z in (h*.3, h*.62, h*.9)]; s.decal2((1, 4, 12)[i], (0, R+.03, 3.0), -X, Z, 1.7, 1.7); s.decal2(15, (.3, R+.04, 6.4), -X, Z, 1.6, 3.2); s.pipe([(0, 0, h+1.1), (0, 0, h+1.8), (4.8 if i < 2 else 1.2, 0, h+1.8)], .13, 'pipe', 9, fl=[(1, .5)]); s.beacon((0, -.8, h+.9), 26, .13)
    zc = 8.0; s.box((66.4, -39.7, zc), (13.2, 1.0, .07), 'steel', .006, sub=1.4); [s.tube([(59.8, y, zc+q), (73, y, zc+q)], .022, 'steel', 5, step=2.4) for y in (-40.15, -39.25) for q in (.55, 1.05)]; [s.tube([(x, y, zc), (x, y, zc+1.05)], .02, 'steel', 5) for x in np.arange(59.8, 73.1, 1.65) for y in (-40.15, -39.25)]; [s.beam((x, -40.1, zc-.16), (x, -39.2, zc-.16), 'paint', .16, .2) for x in (61.6, 66.4, 71.2)]
    s.lattice(74.0, -37.6, 8, 2.0, 2.0, 5, 'paint', .055); s.solid(73, -38.6, 75, -36.6); [s.box((74.0+(-1)**k*.0, -37.6, .1+k*1.6), (1.9, 1.9, .05), 'steel', .004, sub=1) for k in range(1, 6)]; [s.tube([(73.2+q*.0, -38.3 if k % 2 else -36.9, .1+k*1.6), (74.8, -38.3 if k % 2 else -36.9, .1+(k+1)*1.6)], .05, 'steel', 5, step=9) for k in range(5) for q in (0,)]
    # chimney
    s.lathe([(1.7, 0), (1.7, .5), (1.35, .6), (1.1, 12), (.92, 24), (1.05, 24.2), (1.05, 24.7), (.8, 24.7), (.8, 23)], 'brut', (73, -29.6, 0), seg=26); s.solid(71.6, -31, 74.4, -28.2); [s.lathe([(r, z), (r+.04, z), (r+.04, z+.12), (r, z+.12)], 'steel', (73, -29.6, 0), seg=24) for r, z in ((1.22, 7), (1.08, 13), (.99, 19))]; [s.beacon((73+q*1.1, -29.6, 23), 40, .14) for q in (-1, 1)]; s.pipe([(73, -29.6, 3.0), (69.2, -29.6, 3.0), (69.2, -29.6, 1.2)], .42, 'rustwall', 18, fl=[(0, .5), (1, .4)])
    # pipe rack through the yard, 4.2 m clear
    for x in (46.5, 52, 57.5, 63, 68.5): [s.box((x, y, 2.35), (.26, .26, 4.7), 'paint', .015, sub=.8) for y in (-26.6, -24.2)]; s.box((x, -25.4, 4.3), (.24, 3.0, .26), 'paint', .015); s.box((x, -25.4, 5.3), (.2, 3.0, .2), 'paint', .015); [s.box((x, y, 5.0), (.2, .2, .9), 'paint', .01) for y in (-26.6, -24.2)]; [s.box((x, y, .12), (.55, .55, .26), 'brut', .02) for y in (-26.6, -24.2)]; [s.solid(x-.25, y-.25, x+.25, y+.25) for y in (-26.6, -24.2)]
    for y, r, z, m in ((-26.2, .26, 4.7, 'rustwall'), (-25.55, .2, 4.64, 'pipe'), (-25.0, .14, 4.58, 'steel'), (-24.55, .17, 4.6, 'pipe'), (-26.0, .15, 5.56, 'pipe'), (-25.4, .2, 5.6, 'rustwall'), (-24.8, .11, 5.52, 'steel')): s.pipe([(43, y, z), (74.5, y, z)], r, m, 14, fl=[(0, .1), (0, .33), (0, .55), (0, .8)])
    s.pipe([(55.44, -30.1, 4.3), (55.44, -26.2, 4.7)], .22, 'pipe', 14); s.pipe([(61.6, -40, 2.0), (61.6, -37.4, 2.0), (61.6, -37.4, 4.64), (61.6, -25.55, 4.64)], .17, 'pipe', 12, fl=[(0, .6), (1, .3), (1, .8), (2, .3), (2, .7)]); s.pipe([(66.4, -40, 1.6), (66.4, -36.5, 1.6), (66.4, -36.5, 5.0), (66.4, -25.4, 5.0)], .15, 'pipe', 12, fl=[(1, .4), (2, .4)]); s.wheel((61.6, -36.95, 1.5), Y, .24); s.solid(61.2, -40, 62, -37); s.solid(66, -40, 66.8, -36.2)
    # pumps with motors, control cabinets, machine hall skid
    for i, x in enumerate((55.0, 58.4, 61.8)):
        with s.at((x, -31.6, 0)):
            s.box((0, 0, .16), (1.5, 2.9, .32), 'brut', .03); s.tube([(0, -1.2, .85), (0, .1, .85)], .38, 'paint', 18, step=.5); [s.box((.39*math.cos(t), -.55, .85+.39*math.sin(t)), (.05, 1.1, .02), 'paint', .003, R=roty(-t)) for t in np.arange(14)/14*2*PI]; s.tube([(0, .1, .85), (0, .5, .85)], .09, 'steel', 10); s.lathe([(.001, -.3), (.44, -.3), (.5, -.12), (.5, .12), (.44, .3), (.001, .3)], 'pipe', (0, .82, .85), Y, seg=24); s.box((0, -.5, 1.32), (.34, .3, .22), 'paint', .02); s.pipe([(0, .82, 1.3), (0, .82, 2.6), (0, 5.2, 2.6), (0, 5.2, 4.4)], .15, 'pipe', 12, fl=[(0, .3), (0, .75), (1, .4), (2, .5)]); s.wheel((.42, .82, 1.95), X, .2); s.tube([(0, .82, 1.95), (.42, .82, 1.95)], .03, 'steel', 6); s.solid(-.75, -1.45, .75, 1.45, 0, 1.4); s.bolts((0, .52, .85), -Y, .38, 10, .016)
    for i, x in enumerate((47.0, 47.9, 48.8, 49.7)):
        with s.at((x, -29.2, 0), a=PI): s.box((0, 0, 1.0), (.88, .5, 2.0), 'paint', .015); s.box((0, -.26, 1.0), (.8, .02, 1.86), 'paint', .006); (s.decal2(9, (0, -.272, 1.4), X, Z, .7, .7) if i in (0, 2) else s.quad((0, -.273, 1.55), X, Z, .4, .22, 'e_gauge0' if i == 1 else 'black')); [s.box((-.2+k*.2, -.28, 1.2), (.05, .02, .05), ('e_red0', 'e_green0', 'black')[(k+i) % 3], .005) for k in range(3)]; s.box((.32, -.29, .95), (.03, .04, .16), 'steel')
    s.solid(46.5, -29.5, 50.2, -28.9); s.box((48.35, -28.95, 2.3), (4.2, 1.2, .07), 'steel', .01); s.light('panel', (48.3, -28.4, 1.5), (.5, .9, .75), 3, 0, .6, 'area', d=(0, 1, 0)); [s.conduit([(46.8+i*.9, -29.2, 2.0), (46.8+i*.9, -29.2, 2.6), (46.8+i*.9, -27, 4.1)], .025) for i in range(4)]
    # containers
    def cont(x, y, a, m='container', z=0, L=6.0, open=False):
        with s.at((x, y, z), a=a):
            zs = np.linspace(-L/2+.1, L/2-.1, 61); P = lambda q: np.array([[(u, q*(1.18+.02*((i//2) % 2)), h) for i, u in enumerate(zs)] for h in (.14, 1.35, 2.5)]); s.sheet(P(-1), m, None, False); s.sheet(P(1), m, None, True); s.box((0, 0, 2.55), (L, 2.4, .08), m, .01, sub=1); s.box((0, 0, .08), (L, 2.4, .14), 'paint_dark', .01, sub=1.5); [s.box((p*(L/2-.05), q*1.17, 1.3), (.12, .1, 2.6), m, .01, sub=.9) for p in (-1, 1) for q in (-1, 1)]; ends = lambda q: s.sheet(np.array([[(q*(L/2-.03-.015*((i//2) % 2)), v, h) for i, v in enumerate(np.linspace(-1.1, 1.1, 21))] for h in (.17, .8, 1.35, 1.9, 2.49)]), m, None, q < 0); ends(-1)
            if not open: ends(1); [s.tube([(L/2+.02, q, .2), (L/2+.02, q, 2.45)], .02, 'steel', 6, step=.8) for q in (-.8, -.3, .3, .8)]; [s.box((L/2+.03, q, 1.1), (.04, .3, .04), 'steel', .004) for q in (-.55, .55)]
            else: [s.box((L/2+.56, q*1.55, 1.32), (1.1, .06, 2.36), m, .01, R=rotz(q*.6)) for q in (-1, 1)]; s.quad((L/2-.4, 0, 1.3), Y, Z, 2.2, 2.3, 'black')
            z < 1 and s.solid(-L/2, -1.22, L/2+(.1), 1.22)
    cont(47.4, -18.2, 0, 'rustwall'); cont(47.8, -20.8, .04, 'container', open=True); cont(47.6, -18.4, .03, 'container', 2.62); cont(72.6, -18.4, PI/2, 'container'); cont(69.9, -18.6, PI/2+.05, 'rustwall')
    # perimeter, lamps
    s.chain((77, -46.4), (77, -14.3), 2.6); s.chain((42, -46.4), (77, -46.4), 2.6); s.col.append([41, -47, 78, -46.3, 0, 9])
    s.lamp(56.2, -17.4, -PI/2, 6.5, P=560); s.lamp(65.4, -33.6, PI/2+.7, 6.5, P=560); s.lamp(45.0, -33.2, 0, 6.5, (1, .6, .28), 420, 1, 'e_sodium1')
    for x, y, z, c, P in ((55, -34.2, 2.6, (1, .55, .2), 60), (66.4, -39.4, 7.6, (1, .55, .2), 90), (53.6, -34.6, 6.6, (1, .55, .2), 80), (70.6, -29.2, 2.8, (1, .5, .18), 50)): s.lathe([(.13, 0), (.13, .05), (.1, .12), (.001, .2)][::-1], 'paint_dark', (x, y, z+.1), seg=12); s.ball((x, y, z), .075, 'e_sodium0', 10); s.light('work', (x, y, z-.12), c, P, 0, .12, 'point')
    s.tube([(55, -34.2, 0), (55, -34.2, 2.75)], .04, 'steel', 7); s.solid(54.9, -34.3, 55.1, -34.1)
    # floor: puddles, hoses, leaks, drums
    [s.decal(2, (g.uniform(45, 74), g.uniform(-37, -16), .005+i*.0003), X, Y, 3, 3) for i in range(12)]; [s.decal(1, (x, y, .009), X, Y, 2.2, 2.2) for x, y in ((55, -30), (61.8, -30.4), (56, -35))]; [s.decal2(13, (g.uniform(45, 74), g.uniform(-36, -16), .003), X, Y, 2.6, 2.6) for _ in range(10)]
    for pts in (((55.7, -30.0), (57.2, -28.4), (60, -28.8), (62.2, -29.6)), ((50, -21.4), (53, -20.2), (56, -21.8), (60, -20.8), (69.6, -21.4)), ((47, -30), (48.4, -31.8), (52, -31.0), (54.2, -31.6))): s.tube([(*p, .04) for p in pts], .04, 'rubber', 6, bend=.9)
    for x, y, m, l in ((63.6, -20.0, 'paint_yellow', 0), (64.2, -20.4, 'paint_dark', 0), (63.9, -19.4, 'paint_yellow', 0), (65.6, -19.6, 'paint', 1), (52.4, -28.6, 'paint_dark', 0), (75.8, -25.0, 'paint', 0), (75.6, -25.8, 'paint_yellow', 0)): s.drum(x, y, g.uniform(0, 3), m, bool(l))
    s.crate(59.4, -17.8, 0, .2, 1.2, .9, .8); s.crate(59.5, -17.7, .8, -.1, .8, .7, .5); s.crate(60.9, -17.2, 0, -.3, .9, .9, .7); s.heap(44.4, -36.6, 1.4, 2.2, .7, 34, .1, .5); s.heap(43.8, -31.6, 1.0, 1.0, .5, 18, .1, .4); s.heap(43.6, -24.4, .9, 1.0, .5, 18, .1, .4); s.solid(42, -38.4, 45.2, -34.8, 0, .7); s.weeds(75.6, -45, 76.8, -15, 46); s.weeds(43, -45.8, 60, -44.8, 26); s.weeds(42.6, -24.6, 44.2, -15, 26); s.weeds(50, -34, 72, -16, 14, k=(.25, .5))
    s.woods(78.4, -47, 90, -15, 34); s.woods(43, -60, 92, -48.4, 44); s.woods(26, -46, 39, -15, 26, f=lambda x, y: 10.8, dmin=3); s.pts.setdefault('steam', []).append([55.44, -29.0, 4.6, 1]); s.pts.setdefault('steam', []).append([58.4, -30.8, 1.4, .7]); s.pts.setdefault('steam', []).append([69.2, -29.6, 1.0, 1.2]); s.pts.setdefault('steam', []).append([73, -29.6, 24.8, 3.2]); s.pts.setdefault('steam', []).append([63, -25.2, 4.6, .8])
    for p in ((59.5, -17.7, 1.32), (52.0, -21.0, .02), (75.6, -27.2, .02), (57, -34.0, .02), (63.9, -37.2, .02)): s.pt('item', *p)
    kit(s, 'gas', (52.9, -28.3, 0)); kit(s, 'gas', (53.2, -28.6, 0), 2); kit(s, 'hat', (60.9, -17.2, .7), 1); s.pt('note', 50.9, -28.4, .02); s.pt('lurk', 75.8, -34, 0); s.pt('lurk', 44.2, -40, 0); s.pt('lurk', 58, -44.6, 0); s.pt('lurk', 66, -22, 0); s.pt('lurk', 44, -22.6, 0); return s

def helicopter(s, x, y, a):
    with s.at((x, y, 0), a=a): # nose at -x
        L = [(-3.1, .05, .05, 1.15), (-2.9, .42, .36, 1.18), (-2.4, .78, .66, 1.28), (-1.6, 1.02, .92, 1.45), (-.4, 1.12, 1.05, 1.58), (1.0, 1.1, 1.05, 1.62), (1.9, .92, .86, 1.78), (2.6, .55, .52, 2.0), (3.3, .32, .32, 2.12), (5.4, .2, .22, 2.28), (7.3, .13, .15, 2.42)]; th = np.linspace(0, 2*PI, 25); se = lambda c: math.copysign(abs(c)**.78, c)
        P = np.array([[(u, w*se(math.sin(t)), c-h*se(math.cos(t))) for t in th] for u, w, h, c in L]); s.sheet(P, 'paint_dark', np.stack([P[..., 0], np.broadcast_to(th*.9, P.shape[:2])], -1)/1.6)
        n = 9; W = [(-2.93, .40, .38, 1.2), (-2.4, .795, .68, 1.28), (-1.6, 1.035, .935, 1.45), (-.75, 1.105, 1.03, 1.55)]; t2 = np.linspace(PI*.42, PI*1.58, 15); Q = np.array([[(u, w*1.005*se(math.sin(t)), c-h*1.005*se(math.cos(t))) for t in t2] for u, w, h, c in W]); s.sheet(Q, 'black'); s.sheet(np.array([[(u, w*1.012*se(math.sin(t)), c-h*1.012*se(math.cos(t))) for t in t2] for u, w, h, c in W]), 'glass')
        for t in (PI*.42, PI*.72, PI, PI*1.28, PI*1.58): s.tube([(u, w*1.01*se(math.sin(t)), c-h*1.01*se(math.cos(t))) for u, w, h, c in W], .025, 'paint_dark', 5, step=9)
        for q in (-1, 1):
            s.box((.35, q*1.1, 1.55), (1.7, .05, 1.35), 'paint_dark', .02, sub=.5); s.quad((.35, q*1.13, 1.82), X*-q, Z, 1.1, .62, 'glass_dirty'); s.box((1.05, q*1.14, 1.3), (.16, .03, .05), 'steel', .006)
            s.tube([(-2.4, q*1.15, .32), (-2.1, q*1.15, .08), (1.9, q*1.15, .08)], .05, 'steel', 8, bend=.3); [s.tube([(u, q*1.15, .08), (u, q*.75, .75)], .04, 'steel', 6) for u in (-1.2, 1.1)]; s.box((6.7, q*.7, 2.45), (.7, 1.1, .05), 'paint_dark', .01)
        s.box((.7, 0, 2.95), (2.6, 1.0, .6), 'paint_dark', .14, sub=.4); s.tube([(.3, 0, 3.2), (.3, 0, 3.75)], .1, 'steel', 10); s.lathe([(.001, -.09), (.3, -.07), (.3, .07), (.001, .12)], 'steel', (.3, 0, 3.72), seg=16); s.tube([(1.9, -.25, 2.95), (2.5, -.3, 2.9)], .16, 'steel', 10)
        for k in range(4): b = k*PI/2+.35; d = V(math.cos(b), math.sin(b), 0); pts = [V(.3, 0, 3.74)+d*r-Z*(.012*r*r) for r in np.linspace(.3, 5.6, 9)]; w = V(-d[1], d[0], 0)*.14; Pn = np.array([[p-w, p, p+w] for p in pts]); s.sheet(Pn, 'paint_dark', None, True); s.sheet(Pn-Z*.03, 'paint_dark')
        s.box((7.35, 0, 3.0), (.7, .07, 1.5), 'paint_dark', .02, R=roty(.35), sub=.5); s.lathe([(.001, -.04), (.1, -.03), (.1, .04), (.001, .05)], 'steel', (7.4, .16, 2.6), Y, seg=10); [s.box((7.4+math.cos(b)*.42, .2, 2.6+math.sin(b)*.42), (.86, .015, .1), 'paint_dark', .004, R=roty(-b)) for b in (.6, .6+PI)]
        s.beacon((.9, 0, 3.26), 10, .07); s.solid(-3.0, -1.2, 2.6, 1.2, 0, 3); s.solid(2.6, -.3, 7.6, .3, 0, 3)
def helipad():
    s = Out('helipad', (46, 34, 76, 62)); g = s.rng; s.night(.9); cx, cy, R = 60, 51.5, 10.5; x0, x1, y0, y1 = cx-R, cx+R, cy-R, cy+R
    s.surf((x0, y0, 0), X, Y, 2*R, 2*R, 'pad'); s.surf((57.4, 34.0, 0), X, Y, 5.2, y0-34, 'pad')
    s.mass(x0, y0, -.7, x1, y1, 0, 'brut', 'NSEW', .7); [s.box((x, cy, -.35), (.3, 2*R, .7), 'brut', .03, sub=1.6) for x in (x0-.1, x1+.1)]; [s.box((cx, y, -.35), (2*R, .3, .7), 'brut', .03, sub=1.6) for y in (y1+.1,)]; [s.box((57.3+q*5.4, 37.5, -.3), (.24, 7, .7), 'brut', .03, sub=1.4) for q in (0, 1)]
    for x in (x0+2, cx, x1-2):
        for y in (y0+2, cy, y1-2): s.mass(x-.6, y-.6, -7, x+.6, y+.6, -.7, 'brut', 'NSEW', .4)
    ht = lambda x, y: -4.6+2.2*sq(41, 36, y)+1.6*vnoise(x*.16, y*.16)-1.4*sq(56, 74, y); s.terrain(38, 34.4, 86, 78, ht, step=1.8)
    # painted markings: touchdown ring, H, chevrons
    def ring(r, w, m, z): th = np.linspace(0, 2*PI, 73); s.sheet(np.array([[(cx+q*math.cos(t), cy+q*math.sin(t), z) for t in th] for q in (r+w, r)]), m, np.array([[(t*r/1.2, q) for t in th] for q in (0, w)]))
    ring(7.0, .42, 'paint_yellow', .004); ring(9.4, .16, 'paint_white', .004); s.decal2(7, (cx, cy, .004), X, Y, 7.6, 7.6); [s.decal2(13, (g.uniform(x0+1, x1-1), g.uniform(y0+1, y1-1), .006), X, Y, 2.6, 2.6) for _ in range(8)]; [s.decal(2, (g.uniform(x0+2, x1-2), g.uniform(y0+2, y1-2), .007+i*.0004), X, Y, 3, 3) for i in range(7)]; s.quad((60, 38.6, .005), X, Y, 4.2, .3, 'paint_yellow', ((0, 0), (3.5, .25)))
    # perimeter: steady red lamps, catch netting, rails along the bridge
    per = [(x0+.35, y) for y in np.linspace(y0+.35, y1-.35, 7)]+[(x1-.35, y) for y in np.linspace(y0+.35, y1-.35, 7)]+[(x, y1-.35) for x in np.linspace(x0+.35, x1-.35, 7)[1:-1]]+[(x, y0+.35) for x in np.linspace(x0+.35, x1-.35, 7)[1:-1] if abs(x-60) > 2.6]
    for i, (x, y) in enumerate(per): s.lathe([(.17, 0), (.17, .07), (.12, .1), (.001, .1)], 'paint_dark', (x, y, 0), seg=14); s.lathe([(.105, .1), (.11, .24), (.075, .33), (.001, .36)], 'e_red0', (x, y, 0), seg=14); [s.tube([(x+.13*math.cos(k), y+.13*math.sin(k), .08), (x+.13*math.cos(k), y+.13*math.sin(k), .3), (x, y, .4)], .008, 'steel', 4, step=9) for k in (0, 1.57, 3.14, 4.71)]; s.light('pad', (x, y, .5), (1, .07, .03), 26, 0, .07, 'point')
    T = tile('fence')
    for a, b, o in (((x0, y0), (x0, y1), V(-1.3, 0, .35)), ((x1, y1), (x1, y0), V(1.3, 0, .35)), ((x1, y1), (x0, y1), V(0, 1.3, .35))):
        a, b = V(*a, -.12), V(*b, -.12); L = np.linalg.norm(b-a); s.emit([a, b, b+o, a+o], [Z]*4, [(0, 0), (L/T, 0), (L/T, 1.35/T), (0, 1.35/T)], [(0, 1, 2), (0, 2, 3)], 'fence'); s.tube([a+o, b+o], .03, 'steel', 6, step=2.4); [s.tube([a+(b-a)*t, a+(b-a)*t+o], .028, 'steel', 5) for t in np.linspace(0, 1, 9)]
    def rail(a, b):
        a, b = V(*a, 0), V(*b, 0); [s.tube([a+Z*z, b+Z*z], .024, 'paint_yellow', 6, step=1.6) for z in (.55, 1.08)]; n = max(1, round(np.linalg.norm(b-a)/1.4)); [s.tube([a+(b-a)*i/n, a+(b-a)*i/n+Z*1.08], .024, 'paint_yellow', 6) for i in range(n+1)]
    for x in (57.45, 62.55): rail((x, 34.4), (x, y0)); s.solid(x-.1, 34, x+.1, y0+.1)
    rail((x0+.1, y0+.06), (57.45, y0+.06)); rail((62.55, y0+.06), (x1-.1, y0+.06)); s.col += [[x0, y0-.15, 57.5, y0+.15, 0, 9], [62.5, y0-.15, x1, y0+.15, 0, 9], [x0-.4, y0, x0+.02, y1, 0, 9], [x1-.02, y0, x1+.4, y1, 0, 9], [x0, y1-.02, x1, y1+.4, 0, 9]]
    helicopter(s, cx+.4, cy+.6, .62)
    # service corner: shed, floodlights, fuel bowser, windsock, crash box
    with s.at((68.0, 43.4, 0)): s.box((0, 0, 1.2), (2.8, 2.6, 2.4), 'container', .03, sub=.6); s.box((0, 0, 2.46), (3.1, 2.9, .12), 'paint_dark', .02); s.box((-1.43, .2, 1.05), (.06, .95, 2.0), 'door_green', .01); s.box((-1.44, -.85, 1.5), (.05, .6, .6), 'paint_dark', .01); s.quad((-1.47, -.85, 1.5), -Y, Z, .5, .5, 'e_win0'); s.light('hut', (-1.8, -.85, 1.6), (1, .68, .34), 12, 0, .5, 'area', d=(-1, 0, -.4)); s.solid(-1.4, -1.3, 1.4, 1.3)
    for x, y, a, P in ((x0+.9, y1-.9, -PI/4, 1500), (x1-.9, y1-.9, -PI*.75, 1000)):
        s.tube([(x, y, 0), (x, y, 5.2)], .07, 'steel', 8, step=1.2); s.solid(x-.12, y-.12, x+.12, y+.12); d = V(math.cos(a), math.sin(a), 0); w = V(-d[1], d[0], 0)
        s.tube([V(x, y, 5.1)-w*.6, V(x, y, 5.1)+w*.6], .04, 'steel', 6)
        for q in (-.42, .42):
            with s.at(V(x, y, 5.25)+w*q+d*.12, R=rotz(a-PI/2)@rotx(-.6)): s.box((0, 0, 0), (.6, .18, .44), 'paint_dark', .02); s.quad((0, .094, 0), -X, Z, .52, .36, 'e_white0' if P else 'black')
        P and s.light('flood', V(x, y, 5.2)+d*.5, (.86, .95, 1), P, 0, .4, 'spot', d=(d*.8-Z*.62).tolist(), angle=1.6, blend=.6)
    s.box((66.9, 44.2, 2.72), (.5, .24, .36), 'paint_dark', .02, R=rotz(.75)); s.quad((66.8, 44.33, 2.72), nrm(V(-.73, -.68, 0)), Z, .44, .3, 'e_warm0'); s.light('flood', (66.6, 44.5, 2.75), (1, .84, .62), 620, 0, .3, 'spot', d=nrm(V(-.62, .76, -.14)).tolist(), angle=1.15, blend=.6, vol=.4)
    s.tube([(x0+1, y0+1, 0), (x0+1, y0+1, 4.4)], .04, 'steel', 7, step=1.2); s.solid(x0+.9, y0+.9, x0+1.1, y0+1.1); s.tube([(x0+1, y0+1, 4.3), (x0+1.6, y0+1.2, 4.2), (x0+2.4, y0+1.4, 3.8), (x0+2.9, y0+1.5, 3.3)], [.2, .19, .14, .08], 'paint_red', 12, step=.4, caps=False)
    with s.at((52.4, 44.6, 0), a=.3): s.tube([(-1.1, 0, .95), (1.1, 0, .95)], .55, 'paint_yellow', 18, step=.5); s.box((0, 0, .32), (2.4, .9, .12), 'paint_dark', .02); [s.lathe([(.001, -.07), (.24, -.07), (.24, .07), (.001, .07)], 'rubber', (u, q*.5, .24), Y, seg=14) for u in (-.75, .75) for q in (-1, 1)]; s.box((1.35, 0, .85), (.4, .7, .7), 'paint', .02); s.tube([(1.5, .3, .7), (2.0, .7, .05), (3.0, .9, .04), (3.8, .2, .04), (4.6, .5, .04)], .035, 'rubber', 6, bend=.4); s.solid(-1.3, -.6, 1.6, .6, 0, 1.5); s.decal2(4, (0, -.556, .98), X, Z, .5, .5)
    s.box((51.2, 48.2, .6), (.5, 1.1, 1.2), 'paint_red', .03); s.solid(50.9, 47.6, 51.5, 48.8, 0, 1.2); s.crate(53.0, 59.6, 0, .2, 1.2, .8, .6, 'paint'); s.crate(54.4, 60.1, 0, -.2, .9, .7, .5, 'paint'); s.crate(66.6, 46.4, 0, .5, .8, .6, .5); s.papers(52, 43, 69, 60, 14, .006); s.drum(69.3, 46.2, 0, 'paint_yellow')
    s.woods(39, 36, 56.4, 40.0, 16, f=ht, dmin=2.4); s.woods(64, 36, 84, 40.0, 14, f=ht, dmin=2.4); s.woods(38, 41, 47, 78, 34, f=ht); s.woods(73, 41, 86, 78, 34, f=ht); s.woods(47, 64.6, 73, 78, 24, f=ht, big=(.7, 1.1)); s.weeds(57.6, 34.4, 62.4, 40, 10, k=(.25, .5)); s.weeds(x0+.4, y0+.4, x1-.4, y1-.4, 22, k=(.2, .45))
    for p in ((66.6, 46.4, .52), (54.65, 60.3, .52), (51.6, 49.2, .02), (69.2, 60.2, .02), (57, 49, .02)): s.pt('item', *p)
    kit(s, 'case', (56.4, 50.2, 0), .5); kit(s, 'aid', (55.7, 50.6, 0), 1.1); kit(s, 'radio', (54.3, 60.0, .5), 1); s.solid(56, 49.9, 56.8, 50.5, 0, .35); s.pt('note', 53.0, 59.6, .62); s.pt('lurk', 68.6, 57.6, 0); s.pt('lurk', 51.4, 57, 0); s.pt('lurk', 65.4, 42.6, 0); return s

CAVE = [(42.6, -28.0, 2.0, 3.3), (39.5, -28.6, 1.9, 3.0), (36.4, -29.8, 1.8, 2.8), (33.4, -29.0, 2.2, 3.2), (30.6, -27.0, 3.3, 4.6), (27.8, -26.6, 3.4, 4.7), (25.2, -28.0, 2.3, 3.3), (22.8, -28.2, 1.7, 2.7), (20.6, -26.0, 1.6, 2.6), (19.2, -24.2, 1.35, 2.5), (17.9, -23.9, 1.1, 2.42)]
def cave():
    s = Out('cave', (18.1, -34, 42, -19)); g = s.rng; s.sky = None; s.out = 0; C = np.array(CAVE)
    t = np.linspace(0, len(C)-1, 96); from numpy import interp; f = lambda k: np.convolve(np.pad(interp(t, np.arange(len(C)), C[:, k]), 3, 'edge'), np.ones(7)/7, 'valid'); px, py, w, h = f(0), f(1), f(2), f(3); px[0], py[0] = C[0, :2]; px[-1], py[-1] = C[-1, :2]
    d = np.stack([np.gradient(px), np.gradient(py)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1); th = np.linspace(-.16*PI, 1.16*PI, 46); rows = []
    for i in range(len(px)):
        r = []; edge = min(1, i/3, (len(px)-1-i)/4)
        for a in th:
            c, q = math.cos(a), math.sin(a); u = math.copysign(abs(c)**.8, c); X1, Y1 = px[i]+n[i, 0]*w[i]*u, py[i]+n[i, 1]*w[i]*u; Z1 = h[i]*(math.copysign(abs(q)**.85, q) if q > 0 else q*.55); k = 1+edge*(.62*(vnoise(X1*.55+Z1*.5+3, Y1*.55-Z1*.4+11)-.5)+.34*(vnoise(X1*1.5+Z1*1.3, Y1*1.5+Z1)-.5)+.17*(vnoise(X1*4.1-Z1*3.1, Y1*4.1+Z1*3.7)-.5)+.08*(vnoise(X1*9+Z1*7, Y1*9-Z1*8)-.5)); r.append((px[i]+n[i, 0]*w[i]*u*k, py[i]+n[i, 1]*w[i]*u*k, Z1*k if Z1 > 0 else Z1))
        rows.append(r)
    P = np.array(rows); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px), np.diff(py)))]); per = np.linspace(0, 9, len(th)); s.sheet(P, 'cavewall', np.stack(np.broadcast_arrays(L[:, None], per[None]), -1)/2.6, True); s.surf((17.6, -34, 0), X, Y, 25, 14, 'cavefloor')
    free = lambda x, y: (np.hypot(px-x, py-y)-w*.93).min() < 0
    for j in range(38): # blocked cells, merged into runs
        y = -34+j*.4; a = None
        for i in range(62):
            x = 18.25+i*.4; b = i < 61 and x < 42 and not free(x, y+.2)
            if b and a is None: a = x-.2
            if not b and a is not None: s.col.append([round(a, 2), round(y, 2), round(x-.2, 2), round(y+.4, 2), 0, 9]); a = None
    # timber sets, cable with bulbs, work lamps, rubble, roots
    for i in (7, 20, 64, 74): 
        c, a = V(px[i], py[i], 0), math.atan2(d[i, 1], d[i, 0])
        with s.at(c, a=a): W_ = w[i]*.84; H_ = h[i]*.8; [s.box((g.uniform(-.05, .05), q*W_, H_/2), (.2, .2, H_), 'wood', .02, R=rotx(q*.05), sub=.5) for q in (-1, 1)]; s.box((0, 0, H_+.05), (.22, W_*2+.4, .22), 'wood', .02, sub=.5); [s.solid(-.12, q*W_-.12, .12, q*W_+.12) for q in (-1, 1)]
    cab = [V(px[i]+n[i, 0]*w[i]*.45, py[i]+n[i, 1]*w[i]*.45, h[i]*.80) for i in range(1, 94, 6)]; [s.cable(a, b, .22, .012, n=7) for a, b in zip(cab[:-1], cab[1:])]
    for i, em, gr, P0 in ((1, 'e_sodium0', 0, 26), (4, 'black', 0, 0), (6, 'e_sodium1', 1, 26), (9, 'e_sodium0', 0, 24), (12, 'e_sodium0', 0, 22), (14, 'black', 0, 0)): p = cab[i]; s.tube([p, p-Z*.16], .008, 'rubber', 4); s.lathe([(.05, -.16), (.05, -.22), (.02, -.24), (.001, -.24)][::-1], 'paint_dark', p, seg=10); s.ball(p-Z*.28, (.045, .045, .06), em, 10); [s.tube([p+V(math.cos(k)*.05, math.sin(k)*.05, -.22), p+V(math.cos(k)*.075, math.sin(k)*.075, -.29), p-Z*.37], .004, 'steel', 4, step=9) for k in (0, 1.57, 3.14, 4.71)]; P0 and s.light('bulb', p-Z*.32, (1, .52, .19), P0, gr, .06, 'point')
    for x, y, a, P0 in ((28.9, -24.6, -1.2, 130), (34.6, -30.2, 2.2, 80)): # tripod work lamps throw light through the chamber
        s.solid(x-.2, y-.2, x+.2, y+.2, 0, 1.4); [s.tube([(x, y, 1.05), (x+.38*math.cos(k), y+.38*math.sin(k), 0)], .016, 'paint_yellow', 5) for k in (0.3, 2.4, 4.5)]
        with s.at((x, y, 1.3), R=rotz(a)): s.box((0, 0, 0), (.34, .16, .26), 'paint_yellow', .02); s.quad((0, .083, 0), -X, Z, .29, .2, 'e_sodium0'); s.light('work', (0, .2, 0), (1, .55, .22), P0, 0, .22, 'area', d=(s.M[-1][0]@V(0, 1, .12)).tolist())
    for _ in range(70): i = g.randrange(4, 90); q = g.choice((-1, 1))*g.uniform(.72, .98); s.rock((px[i]+n[i, 0]*w[i]*q, py[i]+n[i, 1]*w[i]*q, 0), g.uniform(.08, .42), 'cavewall', .8)
    for _ in range(46): i = g.randrange(8, 88); q = g.uniform(-.75, .75); zt = h[i]*math.sqrt(1-q*q)*.92; l = g.uniform(.15, .75); x, y = px[i]+n[i, 0]*w[i]*q, py[i]+n[i, 1]*w[i]*q; s.lathe([(.001, -l), (l*.05, -l*.7), (l*.12, -l*.3), (l*.26, .1), (l*.3, .35)], 'cavewall', (x, y, zt), V(g.uniform(-.08, .08), g.uniform(-.08, .08), 1), seg=7)
    for _ in range(26): i = g.randrange(2, 60); q = g.uniform(-.8, .8); x, y, z = px[i]+n[i, 0]*w[i]*q, py[i]+n[i, 1]*w[i]*q, h[i]*math.sqrt(1-q*q)*.98; l = g.uniform(.4, 1.5); s.tube([V(x, y, z+.2), V(x+g.uniform(-.2, .2), y+g.uniform(-.2, .2), z-l*.4), V(x+g.uniform(-.35, .35), y+g.uniform(-.35, .35), z-l)], [.03, .018, .004], 'bark', 5, step=.3, caps=False)
    s.crate(27.2, -29.0, 0, .3, .9, .7, .6); s.crate(26.4, -24.9, 0, -.4, .8, .6, .5); s.drum(30.6, -29.4, 0, 'paint_dark'); s.lathe([(.17, 0), (.17, .02), (.15, .08), (.1, .15), (.001, .18)], 'paint_yellow', (27.15, -28.95, .6), seg=18); s.tube([(27.0, -28.95, .64), (27.1, -28.8, .8), (27.25, -28.8, .8), (27.3, -28.95, .64)], .014, 'black', 5, bend=.08); s.papers(26, -28.4, 31, -25.2, 8); s.box((29.6, -28.9, .03), (1.2, .1, .04), 'steel', .005, R=rotz(.7))
    s.doorway('W', 18.25, -23.9, 1.4, 2.35, 'rustwall'); s.surf((18.24, -26.5, 0), Y, Z, 5, 3.2, 'rustwall', [(1.9, 0, 3.3, 2.35)]); s.decal2(4, (18.27, -22.7, 1.6), Y, Z, .5, .5); s.light('fill', (29, -27, 3.9), (.9, .62, .4), 5, 0, 5, 'area'); s.light('mouth', (41.6, -28, 1.8), (.55, .72, 1), 16, 0, 2.6, 'area', d=(-1, 0, 0)); s.lathe([(.06, 0), (.05, .09), (.001, .12)], 'e_red2', (18.3, -25.0, 2.5), X, seg=12); s.light('alarm', (18.8, -25, 2.45), (1, .05, .02), 14, 2, .1, 'point'); [s.decal(2, (x, y, .005), X, Y, 2.6, 2.6) for x, y in ((38, -29), (31, -27), (24.6, -28.2))]
    for p in ((27.52, -29.12, .62), (26.4, -24.9, .52), (31.6, -25.2, .02), (33.2, -30.2, .02)): s.pt('item', *p)
    s.pt('note', 30.2, -28.2, .02); s.pt('lurk', 29.6, -25.0, 0); s.pt('lurk', 22.6, -28.2, 0); s.pt('lurk', 36.6, -29.6, 0); return s

def containment():
    s = Sec('containment', (14.25, -50, 32, -34)); g = s.rng; h = 6.0; cx, cy = 23, -42; X0, X1, Y0, Y1 = 14.25, 32, -50, -34
    s.room(X0, Y0, X1, Y1, h, 'darkmetal', 'corefloor', 'darkmetal', {'W': [(-41.6, 0, -40.0, 2.35)], 'E': [(-45.2, 1.0, -38.8, 2.7)]}); s.doorway('W', X0, -40.8, 1.6, 2.35)
    # the tube
    def tube_(x, y, R, H, liquid, em, P, col, lamp=0):
        with s.at((x, y, 0)):
            s.lathe([(R+.75, 0), (R+.75, .16), (R+.5, .2), (R+.45, .55), (R+.2, .7), (R+.12, .95), (R, 1.0)], 'darkmetal', seg=48, flat=.8); s.lathe([(R, 1.0+H), (R+.15, 1.02+H), (R+.3, 1.3+H), (R+.3, 1.8+H), (R*.7, 2.2+H), (R*.7, 6-.01)], 'darkmetal', seg=48, flat=.8); s.lathe([(R*.985, 1.0), (R*.985, 1+H)], 'glass', seg=44); s.lathe([(R*.93, 1.0), (R*.93, .93+H), (.001, .94+H)], liquid, seg=44, flat=.6)
            s.lathe([(R*.9, .96), (.001, .97)], em, seg=36); [s.box(((R+.08)*math.cos(t), (R+.08)*math.sin(t), 1+H/2), (.12, .1, H+.1), 'steel', .01, R=rotz(t), sub=.8) for t in np.arange(8)/8*2*PI+.2]
            [s.tube([((R+.1)*math.cos(t), (R+.1)*math.sin(t), z) for t in np.linspace(0, 2*PI, 45)], .035, 'steel', 6, step=9, caps=False) for z in (1.02, 1+H*.5, 1+H)]; s.tube([((R+.64)*math.cos(t), (R+.64)*math.sin(t), .2) for t in np.linspace(0, 2*PI, 49)], .02, em, 5, step=9, caps=False); s.light('tube', (0, 0, 1.0+H*.45), col, P, 0, R*.7, 'point'); s.light('tubefloor', (0, 0, .9+H), col, P*.4, 0, R, 'area')
    tube_(cx, cy, 1.5, 3.4, 'greentank', 'e_toxic0', 300, (.24, 1, .36)); s.solid(cx-1.9, cy-1.9, cx+1.9, cy+1.9); s.solid(cx-2.25, cy-1, cx+2.25, cy+1); s.solid(cx-1, cy-2.25, cx+1, cy+2.25)
    with s.at((cx, cy, 1.55), a=2.2): # the subject: folded, tethered, too many ribs
        s.tube([(0, 0, .5), (.1, 0, .85), (.02, 0, 1.25), (-.16, 0, 1.5)], [.17, .2, .22, .1], 'flesh', 12, bend=.2); s.ball((-.3, 0, 1.62), (.17, .13, .2), 'flesh', 14); [s.tube([(.02, q*.14, 1.32), (.12, q*.34, 1.0), (-.18, q*.3, .72), (-.36, q*.12, .95)], [.07, .06, .045, .025], 'flesh', 8, bend=.15) for q in (-1, 1)]; [s.tube([(.02, q*.1, .52), (-.42, q*.18, .66), (-.2, q*.16, .16), (-.34, q*.14, -.02)], [.1, .085, .055, .03], 'flesh', 8, bend=.16) for q in (-1, 1)]; [s.tube([(.21*math.cos(t)+.06, .21*math.sin(t), .88+k*.075) for t in np.linspace(-1.9, 1.9, 9)], .012, 'flesh', 5, step=9) for k in range(6)]
        for k in range(9): t = k*.7; s.tube([(.1*math.cos(t), .1*math.sin(t), 1.2+.05*k), (.5*math.cos(t+.5), .5*math.sin(t+.5), 1.9), (.4*math.cos(t+.8), .4*math.sin(t+.8), 2.85)], .014, 'rubber', 5, bend=.5)
    [s.ball((cx+g.uniform(-1, 1), cy+g.uniform(-1, 1), g.uniform(1.3, 4)), g.uniform(.012, .035), 'glass', 6) for _ in range(40)]
    # ring floor, trench and cables to the tube
    for r, w_, m in ((2.9, .12, 'paint_yellow'), (4.6, .28, 'steel')): th = np.linspace(0, 2*PI, 65); s.sheet(np.array([[(cx+q*math.cos(t), cy+q*math.sin(t), .005) for t in th] for q in (r+w_, r)]), m, np.array([[(t*r/1.2, q) for t in th] for q in (0, w_)]))
    for k in range(10): a = k*PI/5+.31; d = V(math.cos(a), math.sin(a), 0); w = V(-d[1], d[0], 0); c = V(cx, cy, 0); s.tube([c+d*2.1+Z*.3, c+d*2.5+Z*.05, c+d*3.6+w*g.uniform(-.4, .4)+Z*.045, c+d*g.uniform(4.6, 5.6)+w*g.uniform(-.9, .9)+Z*.045], .045, 'rubber', 7, bend=.3)
    for k in range(6): a = k*PI/3+.5; d = V(math.cos(a), math.sin(a), 0); c = V(cx, cy, 0); s.pipe([c+d*1.35+Z*5.4, c+d*3.0+Z*5.4, c+d*(7.4 if abs(d[0]) > .6 else 7.2)+Z*5.4], .1, 'pipe', 10, fl=[(1, .3)])
    # cells along both long walls: thick glass, one breached
    for q, yw in ((-1, Y0), (1, Y1)):
        for i, x in enumerate((17.6, 22.9, 28.2)):
            br = (q, i) == (1, 2); W_, D_ = 4.4, 2.5
            with s.at((x, yw, 0), a=0 if q < 0 else PI):
                s.surf(tuple(s.M[-1][0]@V(-W_/2, .012, .15)+s.M[-1][1]), s.M[-1][0]@X, Z, W_, 3.0, 'hosp_wall', dens=.8); [s.box((p*(W_/2+.12), D_/2, 1.7), (.24, D_, 3.4), 'darkmetal', .02, sub=.8) for p in (-1, 1)]; s.box((0, D_/2, 3.4), (W_+.5, D_+.1, .3), 'darkmetal', .02, sub=.8); s.box((0, D_, 3.05), (W_, .16, .42), 'darkmetal', .02, sub=.8); s.box((0, D_, .14), (W_, .2, .28), 'darkmetal', .02, sub=.8); s.box((0, D_/2, .05), (W_, D_, .1), 'hosp_floor', 0, sub=.8)
                [s.box((p*W_*.5, D_, 1.55), (.12, .2, 2.7), 'steel', .01) for p in (-1, -.02, 1)]
                for p in (-1, 1):
                    if br and p > 0: s.decal2(3, (p*W_/4, D_+.02, 1.6), -X, Z, 2.0, 2.4); [s.quad((g.uniform(.2, 2.1), D_+g.uniform(-.8, 1.3), .112 if g.random() < .4 else .012), rotz(a := g.uniform(0, 6))@X, rotz(a)@Y, g.uniform(.06, .3), g.uniform(.05, .26), 'glass') for _ in range(26)]; continue
                    s.quad((p*W_/4, D_-.03, 1.55), -X, Z, W_/2-.1, 2.6, 'glass_dirty', two=True); s.quad((p*W_/4, D_+.03, 1.55), -X, Z, W_/2-.1, 2.6, 'glass', two=True)
                s.box((-1.5, .5, .42), (1.0, .8, .1), 'steel', .02); s.box((-1.5, .5, .5), (.96, .76, .1), 'fabric', .03); s.box((1.6, .35, .4), (.45, .45, .7), 'steel', .03); s.quad((0, 1.2, 3.23), X, -Y, 1.4, .3, 'e_white1' if i == 1 else 'black' if br else 'e_dim0'); s.light('cell', (0, 1.2, 3.1), (.8, .95, 1), 26 if i == 1 else 9, 1 if i == 1 else 0, 1.2, 'area', size_y=.3)
                s.box((W_/2+.1, D_+.14, 1.35), (.24, .1, .42), 'steel', .015); s.quad((W_/2+.1, D_+.195, 1.45), -X, Z, .15, .1, 'e_red0' if br else 'e_green0'); s.quad((0, D_+.085, 3.05), -X, Z, W_-.1, .13, 'hazard', ((0, 0), ((W_-.1)/.8, .16))); s.decal2(2, (-1.2, D_+.045, 1.25), -X, Z, .34, .34) if i == 0 else None; (br or i == 0) and [s.decal2(2, (u, .02, z), X, Z, .4, .4) for u, z in ((-.9, 1.3), (-.4, 1.7), (.5, 1.2))]
                s.solid(-W_/2-.24, 0, W_/2+.24, D_+.12)
    # observation booth behind the east window
    s.room(32.25, -46, 35.6, -38, 2.9, 'hosp_wall', 'corefloor', 'ceiling', {'W': [(-45.2, 1.0, -38.8, 2.7)]}); [s.box((32.12, y, 1.85), (.34, .1, 1.8), 'steel', .01) for y in (-45.2, -43.07, -40.93, -38.8)]; [s.box((32.12, -42, z), (.34, 6.5, .1), 'steel', .01, sub=1) for z in (.97, 2.73)]; [s.quad((32.12, y, 1.85), -Y, Z, 2.05, 1.66, 'glass_dirty', two=True) for y in (-44.13, -42, -39.87)]; s.decal2(3, (32.1, -39.87, 1.85), -Y, Z, 1.9, 1.6); s.box((33.1, -42, .8), (.8, 6.6, .06), 'steel', .01, sub=.8); [s.crt(33.1, y, .83, PI/2, e) for y, e in ((-44.4, 'e_static0'), (-42.6, 'black'), (-40.4, 'e_static0'))]; s.chair(34.1, -42.4, -1.2); s.quad((34.2, -42, 2.86), X, -Y, .3, 1.3, 'e_warm0'); s.light('booth', (34.2, -42, 2.7), (1, .72, .4), 30, 0, 1, 'area')
    # consoles facing the tube
    for x, y, a, e in ((18.4, -44.6, -.9, 0), (18.6, -38.6, -2.3, 1), (27.6, -45.6, .85, 0), (28.6, -38.2, 2.4, 2)):
        with s.at((x, y, 0), a=a): # operator side is -y
            s.box((0, 0, .45), (1.9, .75, .9), 'darkmetal', .03, sub=.5); s.box((0, -.1, .97), (1.86, .7, .08), 'steel', .01, R=rotx(.3)); s.decal2(9, (-.45, -.12, 1.012), X, nrm(V(0, .95, .3)), .62, .56); s.decal2(9, (.32, -.12, 1.012), X, nrm(V(0, .95, .3)), .62, .56); s.box((0, .28, 1.3), (1.86, .14, .62), 'darkmetal', .02); [s.quad((q*.56, .205, 1.32), X, Z, .7, .44, 'e_static0' if (e+q) % 2 == 0 else 'e_gauge0' if e != 1 else 'black') for q in (-1, 1)]; s.solid(-.95, -.4, .95, .38, 0, 1.6); s.light('console', (0, -.1, 1.45), (.45, .95, .7), 2.6, 0, .6, 'area', d=(s.M[-1][0]@V(0, -1, -.3)).tolist())
    s.chair(17.6, -45.2, 2.4, True); s.chair(29.4, -37.4, -.8)
    # wall gear, signs, lamps
    s.decal2(11, (X0+.012, -38.2, 2.7), Y, Z, 1.7, 1.7); s.decal2(4, (X0+.012, -43.4, 2.2), Y, Z, .9, .9); [s.junction('W', X0, y, 1.4, .6, .8) for y in (-45.6, -46.6)]; [s.conduit([(X0+.05, y, 1.8), (X0+.05, y, 5.8)], .028) for y in (-45.7, -45.5, -46.6)]; s.gauge('W', X0, -36.6, 1.6, .16)
    for x in (18.7, 23, 27.3): s.beam((x, Y0, h-.2), (x, Y1, h-.2), 'darkmetal', .24, .36)
    s.pipe([(X0+.3, -34.3, 4.4), (X1-.3, -34.3, 4.4)], .16, 'pipe', 12, fl=[(0, .2), (0, .5), (0, .8)]); s.pipe([(X0+.3, -49.7, 4.6), (X1-.3, -49.7, 4.6)], .13, 'pipe', 12, fl=[(0, .3), (0, .7)]); s.pipe([(X1-.3, -35.4, 0), (X1-.3, -35.4, 4.6), (X1-.3, -48.6, 4.6), (X1-.3, -48.6, 0)], .14, 'pipe', 12, fl=[(0, .3), (1, .3), (1, .7), (2, .6)])
    for x, y, d in ((X0+.05, -40.8, X), (22.9, Y1-2.75, -Y), (22.9, Y0+2.75, Y), (X1-.05, -37.6, -X)): s.lathe([(.08, 0), (.08, .03), (.06, .05), (.05, .13), (.001, .16)], 'e_red2', (x, y, 3.0 if abs(d[0]) else 3.8), d, seg=12); s.light('alarm', V(x, y, 3.0 if abs(d[0]) else 3.8)+d*.4, (1, .05, .02), 46, 2, .12, 'point')
    s.lathe([(.08, 0), (.08, .03), (.06, .05), (.05, .13), (.001, .16)], 'e_red0', (X0+.05, -42.4, 2.8), X, seg=12); s.light('warn', (X0+.5, -42.4, 2.8), (1, .06, .03), 12, 0, .1, 'point')
    for x, y, em, c, P, gr in ((16.4, -42, 'e_white3', (.85, .95, 1), 60, 3), (30.2, -42, 'e_white3', (.85, .95, 1), 60, 3), (23, -37.6, 'black', 0, 0, 0)): s.striplight(x, y, h-.6, PI/2, 1.6, em, c or None, P, gr)
    s.light('fill', (23, -42, 5.6), (.6, .85, .7), 10, 0, 9, 'area', size_y=9)
    s.barrel(15.2, -48.9, 0, 'paint_yellow'); s.crate(31.2, -46.9, 0, .1, .8, .7, .55, 'paint'); s.crate(15.0, -35.0, 0, .2, .9, .7, .6, 'paint'); s.papers(15.5, -47, 31, -37, 40); s.heap(27.4, -37.0, 1.1, .7, .1, 26, .02, .1); [s.decal(2, (g.uniform(16, 30), g.uniform(-46, -38), .006+i*.0004), X, Y, 2.6, 2.6) for i in range(7)]; s.decal(0, (27.0, -38.6, .012), X, Y, 1.7, 1.7); s.decal(3, (25.2, -39.0, .012), X, Y, 1.2, 1.2); [s.hang((x, y, h), l, .012, .4) for x, y, l in ((19, -37, 1.6), (27.5, -46.4, 1.9), (27.8, -46.1, 1.2), (20.4, -46, 1.4))]
    for p in ((15.0, -35.0, .62), (31.45, -47.1, .57), (15.3, -47.7, .02), (30.8, -37.0, .02)): s.pt('item', *p)
    kit(s, 'mask', (31.1, -46.7, .55), -2.2); kit(s, 'mask', (18.0, -43.7, .02), 2.4); kit(s, 'pad', (33.0, -41.5, .835), .5); kit(s, 'badge', (20.6, -44.9, .012), 1.2); s.pt('note', 19.4, -46.4, .02); s.pt('lurk', 31, -45, 0); s.pt('lurk', 16, -46.6, 0); s.pt('lurk', 30.4, -39.4, 0); s.pt('lurk', 23, -46.2, 0); return s
SECTORS = dict(entrance=entrance, lobby=lobby, exterior=exterior, industrial=industrial, helipad=helipad, cave=cave, containment=containment)

# --- the props the location sheet names, small enough to hold
def kit(s, k, p, a=0, R=None):
    with s.at(p, R=rotz(a) if R is None else R):
        if k == 'aid': s.box((0, 0, .11), (.34, .13, .22), 'paint_red', .02); s.box((0, -.067, .11), (.12, .004, .036), 'paper', 0); s.box((0, -.067, .11), (.036, .005, .12), 'paper', 0); s.tube([(-.06, 0, .22), (-.05, 0, .255), (.05, 0, .255), (.06, 0, .22)], .008, 'black', 5, bend=.02)
        elif k == 'radio': s.box((0, 0, .075), (.062, .036, .15), 'black', .008); s.tube([(.02, 0, .15), (.02, 0, .27)], .006, 'rubber', 6); s.box((0, -.02, .1), (.04, .004, .03), 'steel', 0); [s.box((0, -.02, .055-q*.012), (.04, .004, .004), 'steel', 0) for q in range(4)]; s.lathe([(.009, 0), (.009, .014), (.001, .014)], 'steel', (-.015, 0, .15), seg=8)
        elif k == 'badge': s.box((0, 0, .002), (.056, .088, .003), 'plastic', .001); s.quad((0, .008, .0042), X, Y, .03, .036, 'paint_dark'); s.quad((0, -.026, .0042), X, Y, .044, .008, 'paint_red'); s.tube([(0, .044, .002), (.05, .15, .003), (-.02, .24, .003), (-.09, .15, .003), (0, .046, .003)], .004, 'paint_red', 4, bend=.05)
        elif k == 'mask': s.ball((0, 0, .11), (.085, .095, .115), 'rubber', 14); [s.lathe([(.001, 0), (.036, 0), (.036, .014), (.028, .018), (.001, .017)], 'glass', (q*.036, -.076, .135), V(q*.25, -1, .1), seg=14) for q in (-1, 1)]; s.lathe([(.04, 0), (.044, .02), (.044, .07), (.03, .075), (.001, .075)], 'paint', (0, -.085, .06), V(0, -1, -.5), seg=14)
        elif k == 'case': s.box((0, 0, .17), (.62, .42, .32), 'paint', .025); s.box((0, 0, .235), (.63, .43, .012), 'black', 0); [s.box((q*.2, -.215, .235), (.05, .02, .06), 'steel', .004) for q in (-1, 1)]; s.tube([(-.08, -.22, .17), (-.07, -.255, .16), (.07, -.255, .16), (.08, -.22, .17)], .01, 'black', 6, bend=.02); s.quad((.2, -.2125, .12), X, Z, .13, .09, 'hazard', ((0, 0), (.2, .14)))
        elif k == 'gas': s.lathe([(.001, 0), (.13, 0), (.14, .02), (.14, .42), (.12, .5), (.05, .56), (.04, .6), (.001, .6)], 'paint_yellow', seg=18); s.lathe([(.11, .56), (.11, .68), (.1, .68), (.1, .56)], 'paint_yellow', a0=.6, a1=5.7, seg=14); s.lathe([(.02, .6), (.02, .65), (.03, .65), (.03, .67), (.001, .67)], 'brass', seg=8)
        elif k == 'pad': s.box((0, 0, .012), (.17, .24, .022), 'black', .006); s.quad((0, .02, .0245), X, Y, .14, .16, 'e_gauge0'); [s.box((q*.04, -.095, .026), (.022, .014, .004), 'steel', 0) for q in (-1, 0, 1)]
        elif k == 'hat': s.lathe([(.17, 0), (.17, .02), (.15, .08), (.1, .15), (.001, .18)], 'paint_yellow', seg=20); s.tube([(-.16, 0, .06), (-.13, 0, .2), (.13, 0, .2), (.16, 0, .06)], .012, 'black', 6, bend=.06); [s.lathe([(.001, 0), (.04, 0), (.045, .02), (.04, .045), (.001, .045)], 'paint_red', (q*.15, 0, .04), (q, 0, 0), seg=12) for q in (-1, 1)]
def moss(s, side, x, y, w, h, n=6): # growth creeping up a wall: a cut-out layer, so its edge frays instead of ending in a line
    g = s.rng; f = g.random() < .5; h *= 1.35; m = max(4, round(w/.25))
    with s.wall(side, x, y):
        P = np.array([[(-w/2+w*i/m, .009, .005+h*k/n) for i in range(m+1)] for k in range(n+1)]); uv = np.array([[((1-i/m if f else i/m), k/n) for i in range(m+1)] for k in range(n+1)]); s.sheet(P, 'growth', uv, True)
def richer(old): # the original six rooms, same plan, with what the location sheet asks for
    def medical():
        s = old['medical'](); g = s.rng
        for y in (-13.5, -25.5): # observation glass into the wards
            for x in (-12.0, -12.25): s.box((x, y, .97), (.1, 1.52, .07), 'steel', .008); s.box((x, y, 2.08), (.1, 1.52, .07), 'steel', .008); [s.box((x, y+q*.73, 1.525), (.1, .07, 1.1), 'steel', .008) for q in (-1, 1)]
            s.box((-12.125, y, .99), (.3, 1.4, .02), 'steel', .004); s.quad((-12.12, y, 1.525), Y, Z, 1.4, 1.05, 'glass', two=True); [s.box((-12.125, y, 1.02+k*.07), (.02, 1.36, .035), 'plastic', .002, R=roty(.7)) for k in range(0, 5)] if y < -20 else s.decal2(2, (-12.1, y+.25, 1.55), Y, Z, .32, .32)
        def monitor(x, y, a, on=True):
            with s.at((x, y, 0), a=a): s.tube([(0, 0, .05), (0, 0, 1.18)], .02, 'steel', 7); [s.tube([(0, 0, .07), (.26*math.cos(k), .26*math.sin(k), .035)], .014, 'steel', 5) for k in np.arange(5)*1.257]; s.box((0, 0, 1.36), (.38, .26, .3), 'plastic', .02); s.box((0, -.132, 1.37), (.32, .01, .24), 'black', .004); s.quad((-.02, -.139, 1.39), X, Z, .25, .17, 'e_gauge0' if on else 'black'); [s.box((-.12+k*.06, -.139, 1.265), (.03, .012, .02), ('paint_red', 'plastic', 'steel')[k % 3], .003) for k in range(5)]; s.tube([(.1, .1, 1.22), (.25, .2, .8), (.4, -.1, .55), (.55, -.3, .62)], .006, 'rubber', 5, bend=.2); s.solid(-.2, -.2, .2, .2, 0, 1.5); on and s.light('crt', (0, -.35, 1.4), (.3, .9, .7), 1.2, 0, .2, 'area', d=(s.M[-1][0]@V(0, -1, 0)).tolist())
        def surgical(x, y, z, P):
            with s.at((x, y, z)): s.tube([(0, 0, 0), (0, 0, -.3), (.45, .1, -.45), (.45, .1, -.62)], .028, 'plastic', 8, bend=.08); s.lathe([(.001, -.6), (.12, -.61), (.42, -.72), (.43, -.78), (.4, -.79), (.001, -.77)], 'plastic', (.45, .1, 0), seg=28); [s.lathe([(.085, -.795), (.001, -.79)], 'e_white0' if P else 'black', (.45+.25*math.cos(k), .1+.25*math.sin(k), 0), seg=12) for k in np.arange(5)*1.257]; P and s.light('surgical', (.45, .1, -.84), (.86, .95, 1), P, 0, .3, 'spot', angle=1.5, blend=.6)
        def cabinet(x, y, a):
            with s.at((x, y, 0), a=a): s.box((0, .16, .95), (.95, .03, 1.9), 'paint_white', .006); [s.box((q*.46, 0, .95), (.03, .34, 1.9), 'paint_white', .006) for q in (-1, 1)]; [s.box((0, 0, z), (.92, .33, .025), 'paint_white', .004) for z in (.05, .5, .95, 1.4, 1.88)]; s.box((0, -.17, .28), (.92, .015, .44), 'paint_white', .004); s.quad((-.235, -.172, 1.2), X, Z, .45, 1.32, 'glass_dirty'); s.box((.6, -.33, 1.2), (.45, .02, 1.34), 'paint_white', .004, R=rotz(-.9)); [s.lathe([(.001, 0), (.03, 0), (.032, .1), (.014, .13), (.014, .16), (.001, .16)], ('glass_dirty', 'plastic', 'paint_dark', 'paper')[g.randrange(4)], (-.38+i*.085, g.uniform(-.06, .08), z), seg=8) for z in (.515, .965, 1.415) for i in range(9) if g.random() < .7]; s.solid(-.48, -.18, .48, .18, 0, 1.9)
        def gurney(x, y, a, body=False):
            with s.at((x, y, 0), a=a): s.box((0, 0, .8), (.66, 1.95, .05), 'steel', .01, sub=.5); s.box((0, 0, .87), (.6, 1.88, .1), 'plastic', .04, sub=.4); s.box((0, -.05, .3), (.5, 1.6, .03), 'steel', .006, sub=.6); [s.tube([(p*.28, q*.8, .1), (p*.28, q*.8, .8)], .018, 'steel', 6) for p in (-1, 1) for q in (-1, 1)]; [s.lathe([(.001, -.018), (.075, -.018), (.075, .018), (.001, .018)], 'rubber', (p*.28, q*.8, .076), X, seg=14) for p in (-1, 1) for q in (-1, 1)]; [s.tube([(p*.37, -.6, .86), (p*.37, -.6, 1.12), (p*.37, .5, 1.12), (p*.37, .5, .86)], .011, 'steel', 6, bend=.05) for p in (-1, 1)]; s.solid(-.4, -1, .4, 1, 0, 1); body and [s.sheet(np.array([[(u, v, .93+max(0, .22*math.cos(u*4.6))*(.55+.45*math.cos((v-.1)*2.1)**2)*(1 if abs(v) < .92 else .3)+.01*g.random()) for u in np.linspace(-.38, .38, 9)] for v in np.linspace(-.98, .98, 17)]), 'fabric')]
        gurney(-11.45, -9.0+.0, .04); gurney(-8.55, -17.0, -.05, True); gurney(-8.6, -22.7, .12)
        monitor(-14.4, -4.9, -.7); monitor(-16.6, -20.1+.0, 2.6, False); monitor(-14.6, -23.25, .5); surgical(-15.3, -24.9, 2.8, 46); surgical(-15.6, -7.1, 2.8, 0); cabinet(-13.4, -14.4, PI); cabinet(-13.3, -3.2, 0); cabinet(-12.85, -26.4, PI)
        # isolation curtain, wall lamps in red, kit on the wall
        P = np.array([[(-13.6-.05*math.sin(v*24), -17.2+(-v*1.9), z) for v in np.linspace(0, 1, 46)] for z in (.25, 1.2, 2.2)]); s.sheet(P-V(.006, 0, 0), 'fabric'); s.sheet(P, 'fabric', None, True); s.tube([(-13.6, -15.2, 2.24), (-13.6, -20.4, 2.24)], .014, 'steel', 6, step=1)
        for x, y, d in ((-8.06, -10.0, -X), (-11.94, -15.6, X), (-8.06, -26.6, -X)): s.lathe([(.09, 0), (.09, .03), (.075, .04), (.07, .12), (.04, .16), (.001, .17)], 'e_red0', (x, y, 2.25), d, seg=14); s.light('red', V(x, y, 2.25)+d*.3, (1, .05, .03), 11, 0, .1, 'point')
        with s.at((-8.03, -16.2, 1.35), a=PI/2*-1): s.box((0, .0, .16), (.44, .05, .42), 'paint_white', .008); kit(s, 'aid', (0, -.07, .02))
        kit(s, 'pad', (-15.4, -13.8, .755), .4); kit(s, 'gas', (-16.9, -8.2, 0)); [s.decal2(2, (-11.99, y, 1.3), Y, Z, .34, .34) for y in (-7.1, -19.6)]
        return s
    def archive():
        s = old['archive'](); g = s.rng
        # reading table in the middle aisle with the lamp the whole room hangs on
        with s.at((-1.8, -12.7, 0), a=.06):
            s.box((0, 0, .75), (2.3, .95, .05), 'wood', .012, sub=.4); [s.box((q*1.0, 0, .37), (.09, .85, .74), 'wood', .012) for q in (-1, 1)]; s.box((0, .38, .5), (1.95, .04, .4), 'wood', .01); s.solid(-1.15, -.48, 1.15, .48, 0, .8); s.crt(-.55, .12, .775, 0, 'e_static0'); s.box((-.55, -.3, .795), (.42, .17, .035), 'plastic', .008); [s.box((-.72+k*.055, -.33+r*.045, .816), (.042, .034, .012), 'paper', .003) for k in range(7) for r in range(3)]
            with s.at((.35, .22, .775)): s.lathe([(.001, 0), (.1, 0), (.1, .015), (.015, .03), (.012, .36), (.001, .36)], 'brass', seg=18); s.lathe([(.17, .3), (.12, .42), (.03, .45), (.001, .455)], 'paint', seg=22); s.ball((0, 0, .34), .04, 'e_warm0', 8); s.light('reading', (0, 0, .27), (1, .68, .34), 30, 0, .1, 'spot', angle=2.75, blend=.5)
            s.papers(-.1, -.4, 1.05, .15, 9, .778); [s.box((.8+g.uniform(-.03, .03), .2, .795+k*.045), (.26, .34, .04), g.choice(('paint_red', 'paint_dark', 'paper', 'paint')), .004, R=rotz(g.uniform(-.2, .2))) for k in range(6)]; kit(s, 'badge', (.05, -.3, .778), .7); kit(s, 'radio', (.62, -.22, .775), -.5)
        s.chair(-2.1, -13.75, .3); s.light('crt', (-2.35, -13.1, 1.0), (.5, .85, .9), 1.4, 0, .2, 'area', d=(0, -1, 0))
        def files(x, y, a, n=3, open=None): # filing cabinets
            for i in range(n):
                with s.at((x, y, 0), a=a): 
                    with s.at(((i-(n-1)/2)*.48, 0, 0)): s.box((0, 0, .68), (.46, .6, 1.36), 'paint', .01); [(s.box((0, -.302-(.3 if (i, k) == open else 0), .2+k*.33), (.42, .02 if (i, k) != open else .62, .29), 'paint', .005), s.box((0, -.32-(.6 if (i, k) == open else 0), .24+k*.33), (.12, .025, .02), 'steel', .003), s.box((0, -.315-(.6 if (i, k) == open else 0), .3+k*.33), (.1, .006, .04), 'paper', 0)) for k in range(4)]
            with s.at((x, y, 0), a=a): s.solid(-n*.24, -.62 if open else -.33, n*.24, .3, 0, 1.36)
        files(-.6, -4.35, 0, 3, (1, 2)); files(.6, -23.65, PI, 2); [s.box((-.9+g.uniform(-.2, .7), -4.4, 1.37+.06*k), (.3, .22, .055), 'paper', .004, R=rotz(g.uniform(-.4, .4))) for k in range(3)]
        for x, y, u, w in ((-7.74, -4.02, Y*-1, 1.3), (5.74, -23.98, Y, 1.2), (-7.74, -23.98, Y, 1.4)): s.decal2(14, (x, y+(-.6 if y > -10 else .6), 2.4), u if x < 0 else -u, Z, w, w)
        s.decal2(6, (-7.735, -10.2, 1.6), Y, Z, 1.0, 1.0); [s.tube([(q+2.15, -16.5, .02), (q+2.15, -17.5, 2.45)], .02, 'wood', 6) for q in (-.2, .2)]; [s.tube([(1.95, -16.5-k*.13, .02+k*.316), (2.35, -16.5-k*.13, .02+k*.316)], .014, 'wood', 5) for k in range(1, 8)]
        return s
    def pipes():
        s = old['pipes'](); g = s.rng
        # generator set on a skid in the middle of the hall, still turning over
        with s.at((9.9, -5.5, 0)):
            s.box((0, 0, .14), (1.35, 2.9, .28), 'brut', .03, sub=.5); [s.box((q*.5, 0, .34), (.14, 2.7, .14), 'paint_dark', .01, sub=.6) for q in (-1, 1)]; s.lathe([(.001, -1.3), (.42, -1.3), (.55, -1.2), (.55, -.35), (.5, -.3), (.5, -.12), (.62, -.08), (.62, .1), (.5, .14), (.5, 1.0), (.42, 1.12), (.2, 1.16), (.001, 1.16)], 'rustwall', (0, 0, 1.0), Y, seg=30); [s.lathe([(.56, y-.04), (.6, y-.04), (.6, y+.04), (.56, y+.04)], 'steel', (0, 0, 1.0), Y, seg=30, flat=.9) for y in (-1.1, -.42)]
            s.lathe([(.505, .3), (.505, .86)], 'e_orange0', (0, 0, 1.0), Y, seg=26); [s.box((.53*math.cos(t), .58, 1.0+.53*math.sin(t)), (.05, .62, .05), 'steel', .006, R=roty(-t)) for t in np.arange(16)/16*2*PI]; [s.box((0, y, .5), (1.0, .2, .5), 'paint_dark', .02) for y in (-.8, .8)]
            s.pipe([(0, -.8, 1.5), (0, -.8, 2.5), (1.2, -.8, 2.5), (1.2, -.8, 3.35)], .13, 'pipe', 12, fl=[(0, .4), (1, .5)]); s.pipe([(-.3, .7, 1.5), (-.3, .7, 3.3)], .09, 'pipe', 10, fl=[(0, .3), (0, .8)]); s.wheel((-.3, .4, 2.1), -Y, .16); s.tube([(-.3, .7, 2.1), (-.3, .4, 2.1)], .025, 'steel', 6); [s.tube([(q*.3, 1.05, .9), (q*.4, 1.5, .5), (q*.7-.2, 1.7, .05), (q*1.2-.8, 2.8, .04), (-1.6, 3.7, .05)], .035, 'rubber', 7, bend=.3) for q in (-1, 0, 1)]
            s.solid(-.68, -1.45, .68, 1.45, 0, 1.6); s.light('burner', (-.75, .55, 1.0), (1, .42, .1), 24, 0, .5, 'area', d=(-1, 0, .1)); s.light('burner', (.75, .55, 1.0), (1, .42, .1), 24, 0, .5, 'area', d=(1, 0, .1)); s.decal2(4, (0, -1.312, 1.0), X, Z, .42, .42)
        # switchboard and transformer against the west side
        with s.at((11.3, -.55, 0), a=0): # panels beside the north door
            [s.box((q*.62, .0, 1.0), (.6, .42, 2.0), 'paint', .012) for q in (0, 1)]; [s.box((q*.62, -.215, 1.0), (.54, .015, 1.88), 'paint', .005) for q in (0, 1)]; s.decal2(9, (0, -.225, 1.45), X, Z, .5, .5); s.decal2(4, (.62, -.225, 1.5), X, Z, .34, .34); [s.box((-.18+k*.09, -.23, 1.08), (.035, .02, .035), ('e_red0', 'e_amber0', 'e_green0', 'black')[k % 4], .004) for k in range(5)]; s.box((.62, -.25, 1.0), (.07, .09, .26), 'paint_red', .01); s.solid(-.31, -.24, .94, .22)
            [s.conduit([(-.2+k*.16, 0, 2.0), (-.2+k*.16, 0, 3.55)], .02) for k in range(3)]
        with s.at((8.1, -.72, .5)): kit(s, 'case', (0, 0, .0), .1)
        # high gantry along the east pipes, ladder, caged lamps
        zc = 2.78; s.box((11.9, -6.4, zc), (.95, 10.6, .05), 'steel', .004, sub=.7); [s.box((11.9, y, zc-.07), (.95, .06, .12), 'paint', .006) for y in np.arange(-11.4, -1, 1.7)]; [s.tube([(x, -11.6, zc+q), (x, -1.2, zc+q)], .018, 'paint_yellow', 6, step=1) for x in (11.45, 12.35) for q in (.42, .8)]; [s.tube([(x, y, zc), (x, y, zc+.8)], .018, 'paint_yellow', 5) for x in (11.45, 12.35) for y in np.arange(-11.6, -1, 1.73)]; [s.tube([(q, -11.75, 0), (q, -11.75, zc+.8)], .02, 'steel', 6, step=.6) for q in (11.7, 12.1)]; [s.tube([(11.7, -11.75, z), (12.1, -11.75, z)], .012, 'steel', 5) for z in np.arange(.3, zc, .3)]
        for x, y, z, P in ((8.7, -8.3, 2.7, 18), (12.9, -3.0, 2.2, 14)): s.tube([(x, y, z+.06), (x, y, 3.5)], .012, 'steel', 5); s.lathe([(.12, .02), (.06, .1), (.001, .11)], 'paint_dark', (x, y, z), seg=14); s.ball((x, y, z-.03), (.05, .05, .07), 'e_orange0', 10); s.light('caged', (x, y, z-.14), (1, .45, .13), P, 0, .07, 'point')
        # a cut feeder arcing against the wall, technician's note
        s.tube([(13.92, -12.2, 2.0), (13.5, -12.0, 1.9), (13.35, -11.9, 1.45), (13.6, -11.8, 1.12)], .02, 'rubber', 6, bend=.2); s.ball((13.6, -11.8, 1.1), .02, 'e_plasma1', 6); s.light('arc', (13.55, -11.75, 1.2), (.6, .8, 1), 9, 1, .04, 'point'); s.quad((11.92, -.785, 1.72), X, Z, .15, .2, 'decals', ((.252, .002), (.498, .248))); kit(s, 'gas', (8.9, -.62, 0)); kit(s, 'gas', (9.05, -.95, 0), 1); [s.decal2(15, (x, y, 2.2), u, Z, 1.2, 1.9) for x, y, u in ((6.012, -4.0, Y), (13.988, -8.0+.3, -Y), (13.988, -1.8, -Y))]
        s.pts.setdefault('steam', []).extend([[9.6, -4.8, 2.4, .5], [6.75, -4.3, 2.0, .45], [12.6, -7.2, 1.35, .5]]); return s
    def flooded():
        s = old['flooded'](); g = s.rng
        for side, x, y, w, h in (('W', 8, -15.6, 1.3, .8), ('W', 8, -21.8, 2.0, 1.1), ('W', 8, -26.4, 1.8, .7), ('E', 12, -16.7, 1.6, .9), ('E', 12, -21.2, 1.4, .8), ('E', 12, -27.6, 2.2, 1.2), ('S', 14.6, -27, 2.4, .9), ('E', 18, -21.6, 1.9, .8), ('S', 11.4, -30, .9, 1.0)): moss(s, side, x, y, w, h)
        for x, y, z, l in ((8.32, -16.9, 2.5, 2.48), (11.62, -20.7, 2.7, 2.68), (8.36, -25.2, 2.52, 2.5), (14.2, -20.9, 2.6, 2.58)): # leaks: a thin sheet of falling water with a wet collar where it lands
            [s.tube([(x+q*.025, y+q*.02, z), (x+q*.03+.05, y+q*.04, z-l*.5), (x+q*.045+.07, y+q*.03, z-l)], [.011, .008, .015], 'glass', 5, step=.3, caps=False) for q in (-1, 0, 1)]
        [s.decal2(15, (x, y, 1.9), u, Z, 1.1, 2.1) for x, y, u in ((8.012, -20.2, Y), (8.012, -28.0, Y), (11.988, -25.7, -Y))]; s.decal2(1, (11.988, -15.4, 1.75), -Y, Z, .95, .95); s.decal2(4, (8.012, -23.0, 1.6), Y, Z, .5, .5)
        s.striplight(14.2, -25.6, 2.72, .25, 1.0, 'e_cyan0', (.2, .8, 1), 26, 0, .2); s.striplight(11.3, -15.2, 2.6, PI/2, .8, 'e_cyan0', (.2, .75, 1), 20, 0, .3); s.lathe([(.08, 0), (.08, .03), (.06, .05), (.05, .13), (.001, .16)], 'e_green0', (17.94, -24.9, 2.5), -X, seg=12); s.light('exit', (17.5, -24.9, 2.4), (.3, 1, .5), 5, 0, .1, 'point')
        kit(s, 'hat', (13.0, -22.4, .03), .7); kit(s, 'case', (12.9, -20.7, .0), .3); s.solid(12.55, -20.95, 13.25, -20.4, 0, .4); s.pts.setdefault('steam', []).append([8.4, -21.5, .9, .35]); return s
    def core():
        s = old['core'](); g = s.rng; cx, cy, h = 0, -35.2, 6.4; th = np.linspace(0, 2*PI, 57); C = lambda r, z, m, rad=.03, seg=6: s.tube([(cx+r*math.cos(t), cy+r*math.sin(t), z) for t in th], rad, m, seg, step=9, caps=False)
        with s.at((cx, cy, 0)):
            # ring crown under the ceiling, open at the hub, and the shaft above it
            s.lathe([(1.38, 6.42), (1.38, 5.55), (1.6, 5.3), (1.9, 5.42), (2.0, 5.75), (2.5, 5.62), (2.6, 5.35), (3.0, 5.3), (3.1, 5.7), (3.6, 5.78), (3.7, 5.55), (4.2, 5.62), (4.35, 6.0), (4.5, 6.42)], 'darkmetal', seg=56, flat=.7); H = 16; s.lathe([(1.4, H), (1.4, 6.3)][::1], 'darkmetal', seg=40)
            for z in np.arange(7, H, 1.5): s.lathe([(1.4, z+.12), (1.24, z+.09), (1.24, z-.09), (1.4, z-.12)], 'steel', seg=40, flat=.7); 
            # the column: glass sleeve around a burning core
            R = .82; s.lathe([(2.05, 0), (2.05, .14), (1.75, .2), (1.65, .55), (1.3, .72), (1.2, 1.0), (.95, 1.12), (R, 1.14)], 'darkmetal', seg=52, flat=.8); s.lathe([(R, 1.14), (R, H-1)], 'bluetank', seg=36); s.lathe([(.27, 1.1), (.16, 1.6), (.12, 3.0), (.19, 4.4), (.12, 6), (.16, 9), (.12, 12), (.14, H-.5)], 'e_blue0', seg=16); [s.tube([(.5*math.cos(z*1.5+q), .5*math.sin(z*1.5+q), z) for z in np.arange(1.15, 6.2, .22)], .014, 'e_plasma0', 5, step=9, caps=False) for q in (0, PI)]
            for z in (1.2, 2.45, 3.7, 4.95): s.lathe([(R+.02, z-.09), (R+.17, z-.06), (R+.17, z+.06), (R+.02, z+.09)], 'steel', seg=36, flat=.8)
            for t in np.arange(6)/6*2*PI+.25:
                d = V(math.cos(t), math.sin(t), 0); w = V(-d[1], d[0], 0); s.box(d*(R+.2)+Z*3.3, (.12, .16, 4.4), 'darkmetal', .015, R=rotz(t), sub=.6); s.tube([d*1.85+Z*.2, d*1.55+Z*1.6, d*1.05+Z*2.3], .055, 'steel', 7, bend=.2); s.tube([d*2.9+Z*5.35, d*2.2+Z*4.3, d*1.0+Z*3.75], .06, 'rubber', 8, bend=.5); s.tube([d*3.9+w*.4+Z*5.6, d*2.6+w*.3+Z*4.2, d*1.9+w*.2+Z*2.0, d*2.4+w*.5+Z*.06, d*3.4+w*1.1+Z*.05], .045, 'rubber', 7, bend=.6)
            [C2 for C2 in ()]; s.solid(-1.45, -1.45, 1.45, 1.45); s.solid(-2.0, -.8, 2.0, .8); s.solid(-.8, -2.0, .8, 2.0)
            # service ring at 3 m with rails, hung from the crown
            s.lathe([(1.75, 2.98), (2.75, 2.98), (2.75, 3.04), (1.75, 3.04)], 'steel', seg=48, flat=.9); [s.tube([(2.72*math.cos(t), 2.72*math.sin(t), z) for t in th[2:52]], .022, 'paint_yellow', 6, step=9) for z in (3.5, 3.95)]; [s.tube([(2.72*math.cos(t), 2.72*math.sin(t), 3.0), (2.72*math.cos(t), 2.72*math.sin(t), 3.95)], .02, 'paint_yellow', 5) for t in np.arange(16)/16*2*PI if .3 < t < 5.7]; [s.tube([(2.6*math.cos(t), 2.6*math.sin(t), 3.0), (2.9*math.cos(t), 2.9*math.sin(t), 5.5)], .03, 'steel', 6, step=.8) for t in np.arange(6)/6*2*PI+.7]
            [s.box((2.25*math.cos(t), 2.25*math.sin(t), 2.94), (.95, .07, .1), 'darkmetal', .008, R=rotz(t)) for t in np.arange(12)/12*2*PI]
        C(1.72, .24, 'e_violet0', .022); C(3.35, 5.52, 'e_violet0', .03); C(2.25, 5.5, 'e_blue0', .025); C(1.28, 8.5, 'e_blue0', .02); C(1.28, 11.5, 'e_red0', .02)
        for z, P in ((1.9, 46), (3.4, 46), (4.7, 40)): s.light('column', (cx, cy, z), (.34, .66, 1), P, 0, .5, 'point')
        s.light('shaft', (cx, cy, 10.5), (.34, .62, 1), 60, 0, .6, 'point'); s.light('violet', (cx, cy, 5.0), (.55, .22, 1), 26, 0, 3.0, 'area')
        for x, y, d in ((-5.6, -30.35, -Y), (5.2, -30.35, -Y), (-13.9, -36.2, X), (13.9, -36.4, -X), (-9.0, -49.9, Y), (9.4, -49.9, Y)): s.box(V(x, y, .28)+d*.06, (.7, .16, .2) if abs(d[1]) else (.16, .7, .2), 'paint_dark', .02); s.box(V(x, y, .39)+d*.06, (.6, .09, .03) if abs(d[1]) else (.09, .6, .03), 'e_red0', .004); s.light('uplight', V(x, y, .5)+d*.25, (1, .06, .05), 30, 0, .4, 'spot', d=(Z*.96-d*.1).tolist(), angle=1.9, blend=.8)
        # heavy cable runs from the column to the generator and the tank
        for a, b, m in (((1.6, -36.4), (3.0, -39.2), .5), ((1.7, -35.9), (4.2, -39.2), .9), ((-1.5, -36.5), (-2.4, -38.2), .3)): p, q = V(*a, .07), V(*b, .07); s.tube([p, (p+q)/2+V(m, .3, 0), q], .07, 'rubber', 8, bend=.8)
        kit(s, 'mask', (11.6, -48.0, .8), .5); kit(s, 'radio', (-9.6, -34.5, .95), .4); return s
    return dict(medical=medical, archive=archive, pipes=pipes, flooded=flooded, core=core)
