"""Vegetation, drawn as instances: pine0/pine1 (near and far version), dead0, grass0, shrub cards. usage: flora.py <out dir>"""
import sys
from sectors import *
from geoio import Writer
def spray(s, p, d, up, L, W, uv=((.0, .04), (1, .96))): # one branch card, slightly drooping
    d = nrm(d); w = nrm(np.cross(up, d)); q = p+d*L*.55-Z*L*.02; e = p+d*L-Z*L*.13; (a, b), (c, f) = uv; m = (a+c)/2
    P = [p-w*W*.5, p+w*W*.5, q-w*W*.5, q+w*W*.5, e-w*W*.5, e+w*W*.5]; n = nrm(np.cross(d, w)); n = n if n[2] > 0 else -n; s.emit(P, [nrm(n+d*.5*k) for k in (0, 0, .5, .5, 1, 1)], [(a, b), (a, f), (m, b), (m, f), (c, b), (c, f)], [(0, 2, 3), (0, 3, 1), (2, 4, 5), (2, 5, 3)], 'needles')
def pine(s, H, tiers, per, sub, seg):
    g = s.rng; s.tube([(0, 0, -.3), (.05, .03, H*.3), (-.04, .05, H*.62), (.02, 0, H*.97)], [.24, .17, .1, .02], 'bark', seg, step=H/4, caps=False)
    for i in range(tiers):
        t = i/(tiers-1); z = H*(.13+.85*t**.92); R = 2.7*(1-t)**.85*(1 if i % 2 else .84)+.28; n = max(3, round(per*(1-t*.55))); o = g.uniform(0, 6)
        for k in range(n):
            a = o+k/n*2*PI+g.uniform(-.25, .25); r = R*g.uniform(.78, 1.08)*(.45 if g.random() < .07 else 1); d = V(math.cos(a), math.sin(a), -.16-.12*(1-t)+.5*t*t); spray(s, V(0, 0, z), d, V(0, 0, 1), r, r*.72)
            if sub and r > .9: # a second, tilted card gives the bough depth
                spray(s, V(0, 0, z+.05)+nrm(d)*r*.12, d+V(0, 0, .10), nrm(V(-math.sin(a)*.55, math.cos(a)*.55, .85)), r*.86, r*.55)
        if not sub and i % 2: pass
def main(out):
    s = Sec('flora', (0, 0, 1, 1)); W = Writer(dict(name='flora'))
    with s.dynamic('pine0', (0, 0, 0)): pine(s, 12, 19, 9, True, 7)
    with s.dynamic('pine1', (0, 0, 0)): pine(s, 12, 9, 5, False, 4)
    with s.dynamic('dead0', (0, 0, 0)):
        g = s.rng; s.tube([(0, 0, -.2), (.1, 0, 2.4), (-.1, .15, 5), (.12, .1, 7.6)], [.2, .15, .1, .015], 'bark', 7, step=1.2, caps=False)
        for i in range(17): z = g.uniform(1.6, 7); a = g.uniform(0, 6.28); L = (8.2-z)*g.uniform(.22, .42); d = V(math.cos(a), math.sin(a), g.uniform(-.1, .55)); p = V(0, .1*z/7, z); e = p+d*L; s.tube([p, p+d*L*.5+V(0, 0, g.uniform(-.1, .12)), e], [.045*(1-z/9), .02, .004], 'bark', 4, step=9, caps=False); b = p+d*L*.55; s.tube([b, b+V(g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(.1, .5))], [.014, .003], 'bark', 3, step=9, caps=False)
    with s.dynamic('grass0', (0, 0, 0)):
        for k in range(3): a = k*PI/3+.2; d = V(math.cos(a), math.sin(a), 0); w = .78; P = [-d*w/2, d*w/2, d*w/2+V(0, 0, .62), -d*w/2+V(0, 0, .62)]; s.emit([p+V(0, 0, -.03) for p in P], [Z*.9+np.cross(d, Z)*.25]*4, [(0, .01), (1, .01), (1, .99), (0, .99)], [(0, 1, 2), (0, 2, 3)], 'grass')
    for k, d in s.dyn.items(): v, n, uv, f, m = d['bag'].arrays(); W.part(k, v, n, uv, f, m); print(k, len(f))
    W.save(f'{out}/geo/flora')
main(sys.argv[1])
