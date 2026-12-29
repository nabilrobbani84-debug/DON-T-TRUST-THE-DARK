"""Builds the four survivors and three of the monsters from the CC0 MakeHuman base mesh, plus the shared motion library.
usage: characters.py <makehuman/data> <npm makehuman-data public/data> <cmu bvh dir> <out dir>"""
import sys, os, json, math, re, numpy as np
from PIL import Image
from scipy import ndimage as nd
from kit import Sector, V, X, Y, Z, nrm, frame, rotx, roty, rotz
from geoio import Writer
MH, PX, BVH, OUT = sys.argv[1:5]
# ---------------------------------------------------------------- base mesh and rig
verts, uvs, faces, grp = [], [], [], []; g = ''
for l in open(f'{MH}/3dobjs/base.obj'):
    t = l.split()
    if not t: continue
    if t[0] == 'v': verts.append([float(x) for x in t[1:4]])
    elif t[0] == 'vt': uvs.append([float(x) for x in t[1:3]])
    elif t[0] == 'g': g = t[1]
    elif t[0] == 'f': q = [[int(i) if i else 1 for i in p.split('/')[:2]] for p in t[1:]]; faces.append(([p[0]-1 for p in q], [(p[1] if len(p) > 1 else 1)-1 for p in q])); grp.append(g)
B0 = np.array(verts)*.1; UV = np.array(uvs); grp = np.array(grp); NV = len(B0)
RIG = json.load(open(f'{MH}/rigs/default.mhskel')); RW = json.load(open(f'{MH}/rigs/default_weights.mhw'))['weights']
BONES = ['root', 'spine1', 'spine2', 'chest', 'neck', 'head', 'jaw']+[f'{b}.{s}' for s in 'LR' for b in ('clav', 'uparm', 'loarm', 'hand', 'f1', 'f2', 'th', 'upleg', 'loleg', 'foot', 'toe')]
PAR = dict(root=None, spine1='root', spine2='spine1', chest='spine2', neck='chest', head='neck', jaw='head'); HEAD = dict(root='root', spine1='spine05', spine2='spine03', chest='spine01', neck='neck01', head='head', jaw='jaw')
for s in 'LR':
    for b, p, h in (('clav', 'chest', 'clavicle'), ('uparm', f'clav.{s}', 'upperarm01'), ('loarm', f'uparm.{s}', 'lowerarm01'), ('hand', f'loarm.{s}', 'wrist'), ('f1', f'hand.{s}', 'finger3-1'), ('f2', f'f1.{s}', 'finger3-2'), ('th', f'hand.{s}', 'finger1-1'), ('upleg', 'root', 'upperleg01'), ('loleg', f'upleg.{s}', 'lowerleg01'), ('foot', f'loleg.{s}', 'foot'), ('toe', f'foot.{s}', 'toe1-1')): PAR[f'{b}.{s}'] = p; HEAD[f'{b}.{s}'] = f'{h}.{s}'
def reduce(n):
    s = n[-1] if n[-2:] in ('.L', '.R') else ''; b = n[:-2] if s else n; q = lambda k: f'{k}.{s}'
    if re.match(r'finger1', b): return q('th')
    if re.match(r'finger\d-1', b): return q('f1')
    if re.match(r'finger\d-[23]', b): return q('f2')
    if re.match(r'(metacarpal|wrist)', b): return q('hand')
    if re.match(r'(clavicle|shoulder)', b): return q('clav')
    for a, k in (('upperarm', 'uparm'), ('lowerarm', 'loarm'), ('upperleg', 'upleg'), ('lowerleg', 'loleg'), ('foot', 'foot'), ('toe', 'toe')):
        if b.startswith(a): return q(k)
    return {'root': 'root', 'pelvis': 'root', 'spine05': 'spine1', 'spine04': 'spine1', 'spine03': 'spine2', 'spine02': 'spine2', 'spine01': 'chest', 'breast': 'chest', 'neck01': 'neck', 'neck02': 'neck', 'neck03': 'neck', 'jaw': 'jaw', 'tongue00': 'jaw'}.get(b, 'jaw' if b.startswith('tongue') else 'head')
W0 = np.zeros((NV, len(BONES)))
for n, l in RW.items():
    k = BONES.index(reduce(n))
    for i, w in l: W0[i, k] += w
bad = W0.sum(1) < 1e-6; W0[bad, 0] = 1; W0 /= W0.sum(1, keepdims=True)
def target(p):
    d = np.zeros((NV, 3))
    for l in open(f'{MH}/targets/{p}.target'):
        if l[0] != '#' and l.strip(): t = l.split(); d[int(t[0])] = [float(x) for x in t[1:4]]
    return d*.1
def body(rec): return B0+sum(target(p)*w for p, w in rec.items())
def joints(v): return {b: v[RIG['joints'][RIG['bones'][HEAD[b]]['head']]].mean(0) for b in BONES}
def stretch(v, J, S): # S: bone -> (length factor, thickness factor); keeps the skeleton connected
    kids = {b: [c for c in BONES if PAR[c] == b] for b in BONES}; main = dict(root='spine1', spine1='spine2', spine2='chest', chest='neck', neck='head'); N = {}; D = {}
    for b in BONES:
        c = main.get(b) or next((c for c in kids[b] if c.split('.')[0] in ('uparm', 'loarm', 'hand', 'f1', 'f2', 'loleg', 'foot', 'toe')), None); D[b] = nrm(J[c]-J[b]) if c else (D[PAR[b]] if b != 'jaw' else np.array([0, -.3, 1.])); D[b] = nrm(D[b])
    M = {}
    for b in BONES: l, r = S.get(b, S.get(b.split('.')[0], (1, 1))); d = D[b]; M[b] = np.eye(3)*r+np.outer(d, d)*(l-r); p = PAR[b]; N[b] = J[b] if p is None else N[p]+M[p]@(J[b]-J[p])
    out = sum(W0[:, i:i+1]*(N[b]+(v-J[b])@M[b].T) for i, b in enumerate(BONES)); lo = out[:13380, 1].min(); return out-[0, lo, 0], {b: N[b]-[0, lo, 0] for b in BONES}
# ---------------------------------------------------------------- proxies (clothes, hair, eyes)
def proxy(path): # three.js JSON v3 with barycentric references into the base mesh
    d = json.load(open(f'{PX}/proxies/{path}/{path.split("/")[-1]}.json')); F, T = [], []; f = d['faces']; uv = np.array(d['uvs'][0]).reshape(-1, 2) if d['uvs'] else np.zeros((1, 2)); i = 0
    while i < len(f):
        t = f[i]; i += 1; n = 4 if t & 1 else 3; a = f[i:i+n]; i += n
        if t & 2: i += 1
        if t & 4: i += 1
        b = [0]*n
        if t & 8: b = f[i:i+n]; i += n
        if t & 16: i += 1
        if t & 32: i += n
        if t & 64: i += 1
        if t & 128: i += n
        F.append(a); T.append(b)
    return dict(ref=np.array(d['ref_vIdxs']), w=np.array(d['weights'], float), off=np.array(d['offsets'], float)*.1, F=F, T=T, uv=uv)
def fit(p, v, grow=0):
    P = (v[p['ref']]*p['w'][..., None]).sum(1)+p['off']; Wt = (W0[p['ref']]*np.clip(p['w'], 0, 1)[..., None]).sum(1); return P, Wt/Wt.sum(1, keepdims=True)
class Model:
    def __init__(s, J): s.J = J; s.v, s.n, s.t, s.w, s.f, s.m = [], [], [], [], [], []; s.c = 0
    def add(s, P, F, T, uv, Wt, mat, grow=0):
        P = np.asarray(P, float); N = np.zeros_like(P)
        for q in F: a = P[q]; n = np.cross(a[2]-a[0], a[-1]-a[1]); N[q] += n
        N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12; P = P+N*grow; key = {}; out = []
        def k(i, j):
            if (i, j) not in key: key[(i, j)] = len(out); out.append((i, j))
            return key[(i, j)]
        tri = []
        for q, t in zip(F, T): e = [k(i, j) for i, j in zip(q, t)]; tri += [(e[0], e[1], e[2])]+([(e[0], e[2], e[3])] if len(e) == 4 else [])
        i, j = np.array(out).T; s.v.append(P[i]); s.n.append(N[i]); s.t.append(np.asarray(uv)[j]); s.w.append(Wt[i]); s.f.append(np.array(tri)+s.c); s.m += [mat]*len(tri); s.c += len(i)
    def gear(s, sec, bone): # rigid kit geometry (Z up, facing -Y) parented to one bone, or a weight function
        a = sec.props.arrays(); v = np.stack([a[0][:, 0], a[0][:, 2], -a[0][:, 1]], 1); n = np.stack([a[1][:, 0], a[1][:, 2], -a[1][:, 1]], 1)
        if callable(bone): w = bone(v)
        else: w = np.zeros((len(v), len(BONES))); w[:, BONES.index(bone)] = 1
        s.v.append(v); s.n.append(n); s.t.append(a[2]); s.w.append(w); s.f.append(a[3]+s.c); s.m += list(a[4]); s.c += len(v)
    def write(s, Wr, name, **kw):
        v, n, t, w = map(np.concatenate, (s.v, s.n, s.t, s.w)); ix = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, ix, 1); ww /= ww.sum(1, keepdims=True); q = np.floor(ww*255).astype(int); q[:, 0] += 255-q.sum(1)
        curl = {}
        for sd in 'LR': a = s.kn[sd]; curl[sd] = nrm(a[1]-a[0]).round(4).tolist()
        d = Wr.part(name, v, n, t, np.concatenate(s.f), s.m, swap=False, joints=[s.J[b].round(5).tolist() for b in BONES], curl=curl, **kw); d['ji'] = Wr.put(ix.astype(np.uint8)); d['jw'] = Wr.put(q.astype(np.uint8)); print(name, len(v), 'verts', sum(map(len, s.f)), 'tris', 'height', round(float(v[:, 1].max()), 2), sorted(set(s.m)), flush=True)
def knuckles(v): return {sd: [v[RIG['joints'][RIG['bones'][f'finger{k}-1.{sd}']['head']]].mean(0) for k in (2, 5)] for sd in 'LR'}
def sel(groups, keep=None): return [i for i in np.flatnonzero(np.isin(grp, groups)) if keep is None or keep(faces[i][0])]
IX = {b: i for i, b in enumerate(BONES)}
def wsum(names): return W0[:, [IX[n] for n in names]].sum(1)
HN = wsum(['head', 'jaw', 'neck']); HD = wsum([f'{b}.{s}' for s in 'LR' for b in ('hand', 'f1', 'f2', 'th')]); PALM = wsum([f'{b}.{s}' for s in 'LR' for b in ('hand', 'f1')])+.5*wsum(['th.L', 'th.R']); FORE = wsum(['loarm.L', 'loarm.R'])
eyeball = proxy('eyes/Low-Poly'); SUIT = proxy('clothes/male_casualsuit05')
def shell(P, axis, at, win, n=40, c=None, up=1): # outer radius of a point cloud around a vertical or lateral axis
    o = [i for i in range(3) if i != axis]; q = P[np.abs(P[:, axis]-at) < win][:, o]; c = q.mean(0) if c is None else c; d = q-c; a = np.arctan2(d[:, 1], d[:, 0]); r = np.linalg.norm(d, axis=1); th = np.linspace(-np.pi, np.pi, n, endpoint=False); R = np.array([max([rr for rr, aa in zip(r, a) if abs((aa-t+np.pi) % (2*np.pi)-np.pi) < 3.4*np.pi/n] or [0]) for t in th]); R[R == 0] = np.median(R[R > 0]); return c, th, nd.gaussian_filter1d(R, 1, mode='wrap')
def ribbon(sec, pts, nor, wd, mat, wdir, thick=.004):
    pts, nor = np.asarray(pts), np.asarray(nor); w = np.broadcast_to(wdir, pts.shape); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    a, b = pts-w*wd/2+nor*thick, pts+w*wd/2+nor*thick; v = np.concatenate([a, b, a-nor*thick*2, b-nor*thick*2]); n = len(pts); f = []
    for i in range(n-1): f += [(i, i+1, n+i+1), (i, n+i+1, n+i), (i, 2*n+i+1, i+1), (i, 2*n+i, 2*n+i+1), (n+i, n+i+1, 3*n+i+1), (n+i, 3*n+i+1, 3*n+i)]
    f = np.array(f); t = v[f[0]]
    if np.cross(t[1]-t[0], t[2]-t[0])@nor[0] < 0: f = f[:, ::-1]
    sec.emit(v, np.concatenate([nor, nor, -w, w]), np.concatenate([np.stack([L, 0*L], 1), np.stack([L, 0*L+wd], 1)]*2)/.25, f, mat)
K = lambda v: np.array([v[0], -v[2], v[1]]) # y-up -> kit axes
def survivor(name, rec, hair, extra):
    v = body(rec); v -= [0, v[:13380, 1].min(), 0]; J = joints(v); J0 = J; m = Model(J); m.kn = knuckles(v)
    hd = sel(['body'], lambda q: (HN[q].mean() > .55 or HD[q].mean() > .35 or (FORE[q].mean() > .7 and HD[q].max() > .02))); m.add(v, [faces[i][0] for i in hd], [faces[i][1] for i in hd], UV, W0, 'skin')
    for gp, mt in (('helper-upper-teeth', 'teeth'), ('helper-lower-teeth', 'teeth')): e = sel([gp]); m.add(v, [faces[i][0] for i in e], [faces[i][1] for i in e], UV, W0, mt)
    P, w = fit(eyeball, v); m.add(P, eyeball['F'], eyeball['T'], eyeball['uv'], w, 'eye')
    for path, mt in ((extra.get('brow', 'eyebrows/eyebrow001'), 'brow'), ('eyelashes/eyelashes02', 'lash'), (f'hair/{hair}', 'hair')): p = proxy(path); P, w = fit(p, v); m.add(P, p['F'], p['T'], p['uv'], w, mt)
    SP, sw_ = fit(SUIT, v); m.add(SP, SUIT['F'], SUIT['T'], SUIT['uv'], sw_, 'suit', .004)
    gl = sel(['body'], lambda q: PALM[q].mean() > .62 and HD[q].mean() > .5); m.add(v, [faces[i][0] for i in gl], [faces[i][1] for i in gl], UV*6, W0, 'glove', .0032)
    sh = proxy('clothes/shoes04'); P, w = fit(sh, v); m.add(P, sh['F'], sh['T'], sh['uv'], w, 'boot', .004)
    near = lambda q: sw_[np.argmin(((SP[None]-q[:, None])**2).sum(-1), 1)] if len(q) < 4000 else sw_[np.array([np.argmin(((SP-p)**2).sum(1)) for p in q])]
    G = lambda: Sector('g', (0, 0, 1, 1)); torso = SP[np.abs(SP[:, 0]) < .2*v[:, 1].max()/1.75]
    # boot shafts, belt with pouches, shoulder straps, collar, backpack
    for sd in 'LR':
        k = G(); an, kn = J[f'foot.{sd}'], J[f'loleg.{sd}']; leg = SP[(SP[:, 0]*(1 if sd == 'L' else -1) > 0) & (SP[:, 1] < kn[1])]; pr = []
        for y in np.linspace(an[1]-.03, an[1]+.17, 6): c, th, R = shell(leg, 1, max(y, leg[:, 1].min()+.02), .035, 18); pr.append((c, y, np.median(R)+.009))
        k.tube([K([c[0], y, c[1]]) for c, y, r in pr], [r for *_, r in pr], 'leather', 16, step=9, caps=False); [k.tube([K([c[0], y, c[1]])-Z*.006, K([c[0], y, c[1]])+Z*.006], r+.004, 'leather', 16, step=9) for c, y, r in pr[2::2]]; m.gear(k, near)
    k = G(); wy = J['spine1'][1]+.015; hip = SP[(np.abs(SP[:, 0]) < .24)]; c, th, R = shell(hip, 1, wy, .05, 40); ring = [K([c[0]+math.cos(t)*(r+.012), wy, c[1]+math.sin(t)*(r+.012)]) for t, r in zip(th, R)]; no = [nrm(K([math.cos(t), 0, math.sin(t)])) for t in th]; ribbon(k, ring+ring[:1], no+no[:1], .048, 'leather', Z)
    for a, (pw, ph, pd) in zip((-.35, .45, 2.7, 3.55, 1.95, 1.05), ((.09, .12, .045), (.08, .1, .04), (.1, .13, .05), (.11, .1, .05), (.05, .15, .035), (.06, .09, .035))):
        i = int(((a+np.pi) % (2*np.pi))/(2*np.pi)*40) % 40; f = no[i]; Rm = np.stack([np.cross(f, Z)*-1, f, Z], 1); p = ring[i]+f*pd*.5-Z*.03; k.box(p, (pw, pd, ph), 'webbing', .01, R=Rm); k.box(p+f*(pd*.5+.002)+Z*ph*.28, (pw+.004, .01, ph*.4), 'webbing', .003, R=Rm)
    f = no[int((np.pi/2+np.pi)/(2*np.pi)*40)]; k.box(ring[30]+f*.006, (.055, .01, .042), 'steel', .003); m.gear(k, near)
    k = G(); cy = J['chest'][1]-.02; cz = torso[np.abs(torso[:, 1]-cy) < .05][:, 2]; mid = (cz.max()+cz.min())/2
    for x in (-.105, .105):
        x *= v[:, 1].max()/1.75; q = SP[np.abs(SP[:, 0]-x) < .035]; q = q[q[:, 1] > cy-.26]; cc = np.array([cy-.06, mid]); d = q[:, 1:]-cc; an, rr = np.arctan2(d[:, 0], d[:, 1]), np.linalg.norm(d, axis=1); pt, nn = [], []
        for t in np.linspace(-.95, np.pi+.95, 26): r = max([b for a, b in zip(an, rr) if abs((a-t+np.pi) % (2*np.pi)-np.pi) < .26] or [.15]); pt.append((x, cc[0]+math.sin(t)*(r+.012), cc[1]+math.cos(t)*(r+.012))); nn.append((0, math.sin(t), math.cos(t)))
        pt = nd.gaussian_filter1d(np.array(pt), 1.2, axis=0); ribbon(k, [K(p) for p in pt], [K(p) for p in nn], .046, 'webbing', X, .005); k.box(K(pt[4])+K(nn[4])*.01, (.052, .016, .03), 'steel', .004); x > 0 and k.box(K(pt[7])+K(nn[7])*.02, (.05, .03, .09), 'rubber', .008)
    fz = SP[(np.abs(SP[:, 0]) < .05) & (np.abs(SP[:, 1]-cy+.05) < .05)][:, 2].max(); ribbon(k, [K((a, cy-.05, fz+.014-.25*a*a)) for a in np.linspace(-.105, .105, 7)], [K((0, 0, 1))]*7, .028, 'webbing', Z); m.gear(k, near)
    bz = SP[(np.abs(SP[:, 0]) < .1) & (np.abs(SP[:, 1]-cy) < .12)][:, 2].min(); k = G()
    with k.at(K((0, cy-.05, bz-.005))): k.box((0, .085, 0), (.29, .16, .4), 'pack', .035, sub=.12); k.box((0, .18, -.06), (.23, .06, .22), 'pack', .022, sub=.12); k.box((0, .1, .2), (.3, .19, .07), 'pack', .025, sub=.12); [k.box((q*.165, .08, -.09), (.05, .11, .2), 'pack', .018) for q in (-1, 1)]; [k.box((q*.08, .213, .02), (.022, .012, .36), 'webbing', .003) for q in (-1, 1)]; [k.box((q*.08, .222, -.02), (.03, .012, .02), 'steel', .003) for q in (-1, 1)]; k.tube([(-.13, .08, -.235), (.13, .08, -.235)], .05, extra.get('roll', 'webbing'), 14); k.tube([(-.04, .05, .24), (-.03, .05, .28), (.03, .05, .28), (.04, .05, .24)], .007, 'webbing', 6, bend=.02)
    m.gear(k, 'chest')
    k = G(); ny = J['neck'][1]-.005; nk = v[:13380][(HN[:13380] > .3)]; c, th, R = shell(nk, 1, ny+.035, .03, 24); rr = np.median(R); a = np.linspace(-np.pi*1.36, np.pi*.36, 22); hood = [K([c[0]+math.cos(t)*(rr+.045), ny+.004+.028*max(0, -math.sin(t))-.03*max(0, math.sin(t)), c[1]+.0+math.sin(t)*(rr+.04)]) for t in a]; k.tube(hood, [.02+.028*max(0, -math.sin(t))**.7+.008 for t in a], 'collar', 12, step=9); k.tube([p+Z*.018 for p in hood[3:-3]], [.018+.018*max(0, -math.sin(t)) for t in a[3:-3]], 'collar', 10, step=9); m.gear(k, lambda q: .75*near(q)*0+np.eye(len(BONES))[IX['chest']][None]*.8+np.eye(len(BONES))[IX['neck']][None]*.2)
    k = G(); eye = P0 = v[RIG['joints'][RIG['bones']['eye.L']['head']]].mean(0); hc = J['head']; top = v[:13380, 1].max(); ez = eye[2]
    if extra.get('glasses'):
        ex, ey = abs(eye[0]), eye[1]; gz = ez+.026
        for q in (-1, 1): k.tube([K((q*ex+.025*math.cos(t), ey-.002+.019*math.sin(t)*(1 if abs(math.sin(t)) < .8 else .95), gz)) for t in np.linspace(0, 2*np.pi, 21)], .0024, 'black', 6, step=9, caps=False); k.tube([K((q*(ex+.025), ey+.004, gz)), K((q*(ex+.042), ey+.004, gz-.02)), K((q*(ex+.045), ey, ez-.075))], .0022, 'black', 5, bend=.01)
        k.tube([K((-(ex-.025), ey+.003, gz+.001)), K((0, ey+.007, gz+.004)), K((ex-.025, ey+.003, gz+.001))], .0022, 'black', 6)
    if extra.get('headset'):
        ear = v[:13380][(v[:13380, 1] > eye[1]-.03) & (v[:13380, 1] < eye[1]+.02)][:, 0].max()+.004; zc = ez-.095; k.tube([K((math.cos(t)*(ear+.014), eye[1]-.01+math.sin(t)*(top-eye[1]+.034), zc)) for t in np.linspace(0, np.pi, 19)], .009, 'rubber', 8, step=9)
        for q in (-1, 1): k.lathe([(.001, -.016), (.036, -.016), (.04, 0), (.037, .016), (.02, .024), (.001, .024)], 'rubber', K((q*(ear+.008), eye[1]-.014, zc)), (q, 0, 0), seg=18); k.lathe([(.022, .022), (.02, .027), (.001, .027)], 'steel', K((q*(ear+.008), eye[1]-.014, zc)), (q, 0, 0), seg=14)
        k.tube([K((-(ear+.01), eye[1]-.03, zc)), K((-(ear+.012), eye[1]-.075, zc+.05)), K((-.03, eye[1]-.082, ez+.045))], .0025, 'rubber', 5, bend=.03); k.ball(K((-.028, eye[1]-.082, ez+.046)), .007, 'black', 8)
    if k.props.c: m.gear(k, 'head')
    k = G(); tag = extra.get('tag', 'tag_blue')
    if True: # shoulder patch on the wearer's left arm only: The Double wears it on the right
        a, b = J['uparm.L'], J['loarm.L']; q = a+(b-a)*.42; r = SP[np.linalg.norm(SP-q, axis=1) < .13]; out = nrm(np.cross(b-a, [0, 0, 1])); out = out if out[0] > 0 else -out; e = max((r-q)@out)+.002; p = K(q+out*e); f = K(out); u = nrm(K(b-a)); k.box(p, (.055, .008, .065), tag, .003, R=np.stack([np.cross(f, u), f, u], 1)); extra.get('cross') and [k.box(p+f*.0045, d, 'paint_white', 0, R=np.stack([np.cross(f, u), f, u], 1)) for d in ((.034, .002, .011), (.011, .002, .034))]
        m.gear(k, 'uparm.L')
    m.write(CH, name, suit=name, sex='f' if 'female' in next(iter(rec)) else 'm', eye=(eye[1], eye[2])); return v, J
F_ = lambda k, w: {f'macrodetails/{k}': w}
MALE = lambda mus, wt, h, asian=0: {'macrodetails/caucasian-male-young': 1-asian, **F_('asian-male-young', asian), f'macrodetails/universal-male-young-{mus}muscle-{wt}weight': 1, f'macrodetails/height/male-young-{mus}muscle-{wt}weight-maxheight': h}
FEM = lambda mus, wt, h, asian=0: {'macrodetails/caucasian-female-young': 1-asian, **F_('asian-female-young', asian), f'macrodetails/universal-female-young-{mus}muscle-{wt}weight': 1, f'macrodetails/height/female-young-{mus}muscle-{wt}weight-maxheight': h}
CH = Writer(dict(name='chars', bones=BONES, parent=[BONES.index(PAR[b]) if PAR[b] else -1 for b in BONES]))
ADAM, JA = survivor('adam', {**MALE('average', 'average', .04), 'chin/chin-width-incr': .35, 'head/head-rectangular': .5, 'nose/nose-hump-incr': .3}, 'short02', dict(tag='tag_blue', brow='eyebrows/eyebrow002'))
survivor('maya', {**FEM('average', 'average', .10, .35), 'head/head-oval': .6}, 'ponytail01', dict(tag='tag_red', cross=True, brow='eyebrows/eyebrow001', roll='pack'))
survivor('elias', {**MALE('average', 'average', .12), 'head/head-rectangular': .6, 'nose/nose-scale-horiz-incr': .25, 'chin/chin-height-incr': .3}, 'short04', dict(tag='tag_green', glasses=True, brow='eyebrows/eyebrow003'))
survivor('sarah', {**FEM('average', 'min', .14, .15), 'head/head-invertedtriangular': .4, 'chin/chin-triangle': .3}, 'bob01', dict(tag='tag_violet', headset=True, brow='eyebrows/eyebrow004'))
# ---------------------------------------------------------------- monsters
def monster(name, rec, S, parts, jaw=0):
    v = body(rec); v -= [0, v[:13380, 1].min(), 0]; J = joints(v)
    if jaw: a = jaw; R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); w = W0[:, IX['jaw']:IX['jaw']+1]; v = v*(1-w)+w*((v-J['jaw'])@R.T*[1, 1.12, 1]+J['jaw']+[0, -.012, 0])
    kn = None; v, J = stretch(v, J, S); m = Model(J); m.kn = knuckles(v); parts(m, v, J); m.write(CH, name); return v, J
def flesh(m, v, mt='flesh'): e = sel(['body']); m.add(v, [faces[i][0] for i in e], [faces[i][1] for i in e], UV, W0, mt)
def caller(m, v, J):
    flesh(m, v)
    for gp in ('helper-upper-teeth', 'helper-lower-teeth'): e = sel([gp]); m.add(v, [faces[i][0] for i in e], [faces[i][1] for i in e], UV, W0, 'teeth')
    P, w = fit(eyeball, v); m.add(P, eyeball['F'], eyeball['T'], eyeball['uv'], w, 'void', -.002)
    LG = wsum([f'{b}.{s}' for s in 'LR' for b in ('loarm', 'hand', 'f1', 'f2', 'th', 'loleg', 'foot', 'toe')])+HN; e = sel(['helper-tights'], lambda q: LG[q].max() < .5); m.add(v, [faces[i][0] for i in e], [faces[i][1] for i in e], UV*3, W0, 'rag', .012); e = sel(['helper-skirt']); m.add(v, [faces[i][0] for i in e], [faces[i][1] for i in e], UV*3, W0, 'rag', .015)
caller_v, _ = monster('caller', {**MALE('min', 'min', .3), 'head/head-scale-vert-incr': .8, 'head/head-scale-horiz-decr': .7}, {'loarm': (1.5, .82), 'uparm': (1.28, .8), 'hand': (1.35, .85), 'f1': (1.5, .8), 'f2': (1.6, .75), 'upleg': (1.2, .85), 'loleg': (1.32, .82), 'neck': (1.75, .72), 'chest': (1.05, .92), 'spine1': (1.15, .85), 'spine2': (1.1, .9)}, caller, .62)
def listener(m, v, J):
    flesh(m, v, 'flesh_dark'); e = sel(['helper-upper-teeth', 'helper-lower-teeth']); m.add(v, [faces[i][0] for i in e], [faces[i][1] for i in e], UV, W0, 'teeth'); k = Sector('ears', (0, 0, 1, 1)); r = k.rng; eye = v[RIG['joints'][RIG['bones']['eye.L']['head']]].mean(0); hc = K((0, eye[1]-.01, eye[2]-.1))
    with k.at(hc): k.ball((0, -.035, .02), (.082, .085, .052), 'flesh_dark', 16) # a plate of bone where the eyes should be
    for q in (-1, 1): # fanned, ribbed ears
        base = hc+V(q*.07, 0, .0); tips = []
        for i, a in enumerate(np.linspace(-.75, 1.45, 8)): L = (.2, .3, .38, .43, .44, .4, .33, .22)[i]; d = nrm(V(q*math.cos(a)*.86, .42+.1*math.sin(i), math.sin(a))); tip = base+d*L; mid = base+d*L*.55+V(q*.03, -.05, 0); k.tube([base, mid, tip], (.013, .007, .002), 'flesh_dark', 6, bend=.1); tips.append((base, mid, tip))
        for a, b in zip(tips[:-1], tips[1:]):
            for i in range(2): P = [a[i], a[i+1], b[i+1]*.94+a[i+1]*.06 if i else b[i+1], b[i]]; n = nrm(np.cross(P[1]-P[0], P[2]-P[0])); k.emit(P, [n]*4, [(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 1, 2), (0, 2, 3)], 'membrane'); k.emit(P, [-n]*4, [(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 2, 1), (0, 3, 2)], 'membrane')
        k.lathe([(.03, 0), (.05, .02), (.045, .045), (.02, .02), (.001, .0)], 'flesh_dark', base, V(q, .2, .1), seg=14)
    m.gear(k, 'head'); 
    for b, y0, y1, n in (('spine1', J['spine1'], J['spine2'], 3), ('spine2', J['spine2'], J['chest'], 4), ('chest', J['chest'], J['neck'], 4)):
        k = Sector('sp', (0, 0, 1, 1))
        for t in np.linspace(0, .9, n): p = y0+(y1-y0)*t; q = v[:13380][(np.abs(v[:13380, 0]) < .03) & (np.abs(v[:13380, 1]-p[1]) < .025)]; k.tube([K((0, p[1], q[:, 2].min()+.012)), K((0, p[1]-.03, q[:, 2].min()-.05))], (.017, .002), 'teeth', 7, step=9)
        m.gear(k, b)
monster('listener', {**MALE('max', 'min', 0), 'head/head-scale-depth-incr': .8}, {'loarm': (1.42, .95), 'uparm': (1.2, .95), 'hand': (1.35, 1), 'f1': (1.35, .95), 'f2': (1.6, .8), 'neck': (1.15, 1.05), 'loleg': (1.05, .92), 'foot': (1.25, 1)}, listener, .3)
def architect(m, v, J):
    flesh(m, v, 'shadow'); k = Sector('sh', (0, 0, 1, 1)); r = k.rng; c = K(J['chest'])
    for i in range(34): a = r.uniform(0, 6.28); p = c+V(math.cos(a)*r.uniform(.05, .3), .06+abs(math.sin(a))*.12, r.uniform(-.25, .32)); d = nrm(V(math.cos(a), .9, r.uniform(.1, 1.2))); L = r.uniform(.2, .75); k.tube([p, p+d*L*.5+V(0, 0, .05), p+d*L], (r.uniform(.02, .05), .02, .002), 'shadow', 6, bend=.1)
    m.gear(k, 'chest'); k = Sector('hd', (0, 0, 1, 1)); h = K(J['head'])
    for i in range(12): a = r.uniform(-1.3, 1.3); d = nrm(V(math.sin(a), .5, math.cos(a)*1.2)); L = r.uniform(.15, .5); k.tube([h+V(math.sin(a)*.06, .02, .1), h+V(math.sin(a)*.08, .04, .13)+d*L], (.022, .002), 'shadow', 6, step=9)
    m.gear(k, 'head')
monster('architect', {**MALE('max', 'average', 1.0)}, {'loarm': (1.45, 1.1), 'uparm': (1.2, 1.15), 'hand': (1.5, 1.1), 'f1': (1.5, .9), 'f2': (1.7, .7), 'head': (.85, .85), 'neck': (.8, 1.2), 'chest': (1.05, 1.18), 'clav': (1.25, 1.1), 'upleg': (1.1, .95), 'loleg': (1.2, .95)}, architect)
# ---------------------------------------------------------------- motion library: CMU mocap -> shared rig
def bvh(path):
    J, stack, cur, ch = [], [], None, 0; L = open(path, errors='ignore').read().split('MOTION'); end = False
    for l in L[0].splitlines():
        t = l.split()
        if not t: continue
        if t[0] in ('ROOT', 'JOINT'): cur = dict(n=t[1], p=stack[-1] if stack else -1, c=ch, ch=[]); J.append(cur); idx = len(J)-1
        elif t[0] == 'End': end = True; idx = -2
        elif t[0] == '{': stack.append(idx)
        elif t[0] == '}': stack.pop(); end = False
        elif t[0] == 'OFFSET': (J[stack[-2]].setdefault('end', [float(x) for x in t[1:4]]) if end else cur.__setitem__('o', np.array([float(x) for x in t[1:4]])))
        elif t[0] == 'CHANNELS': cur['ch'] = t[2:]; cur['c'] = ch; ch += int(t[1])
    m = L[1].split('Frame Time:')[1].split('\n', 1); D = np.array([[float(x) for x in r.split()] for r in m[1].splitlines() if r.strip()]); return J, D[1:], float(m[0])
def eul(a, ax): a = np.radians(a); c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a); return np.stack({'X': [o, z, z, z, c, -s, z, s, c], 'Y': [c, z, s, z, o, z, -s, z, c], 'Z': [c, -s, z, s, c, z, z, z, o]}[ax], -1).reshape(-1, 3, 3)
SRC = dict(root='Hips', spine1='LowerBack', spine2='Spine', chest='Spine1', neck='Neck1', head='Head')
for s, n in (('L', 'Left'), ('R', 'Right')): SRC.update({f'clav.{s}': n+'Shoulder', f'uparm.{s}': n+'Arm', f'loarm.{s}': n+'ForeArm', f'hand.{s}': n+'Hand', f'upleg.{s}': n+'UpLeg', f'loleg.{s}': n+'Leg', f'foot.{s}': n+'Foot', f'toe.{s}': n+'ToeBase'})
def align(a, b): a, b = nrm(a), nrm(b); v = np.cross(a, b); c = a@b; k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+k+k@k/(1+c+1e-9)
def quat(R): # stable matrix -> quaternion (x, y, z, w)
    m = R.reshape(-1, 3, 3); w = np.sqrt(np.maximum(0, 1+m[:, 0, 0]+m[:, 1, 1]+m[:, 2, 2]))/2; x = np.sqrt(np.maximum(0, 1+m[:, 0, 0]-m[:, 1, 1]-m[:, 2, 2]))/2; y = np.sqrt(np.maximum(0, 1-m[:, 0, 0]+m[:, 1, 1]-m[:, 2, 2]))/2; z = np.sqrt(np.maximum(0, 1-m[:, 0, 0]-m[:, 1, 1]+m[:, 2, 2]))/2
    x = np.copysign(x, m[:, 2, 1]-m[:, 1, 2]); y = np.copysign(y, m[:, 0, 2]-m[:, 2, 0]); z = np.copysign(z, m[:, 1, 0]-m[:, 0, 1]); q = np.stack([x, y, z, w], -1); return (q/np.linalg.norm(q, axis=-1, keepdims=True)).reshape(*R.shape[:-2], 4)
CLIPS = {}
def clip(name, file, a=0, b=None, loop='cycle', minlen=.8, maxlen=2.2, FPS=30, moving=0, low=9):
    J, D, dt = bvh(f'{BVH}/{file}.bvh'); D = D[a:b]; st = max(1, round(1/FPS/dt)); D = D[::st]; T = len(D); G = []; nm = {j['n']: i for i, j in enumerate(J)}; pos = []
    for j in J:
        R = np.tile(np.eye(3), (T, 1, 1)); p = np.tile(j['o'], (T, 1)).astype(float)
        for k, c in enumerate(j['ch']):
            if c.endswith('rotation'): R = R@eul(D[:, j['c']+k], c[0])
            else: p[:, 'XYZ'.index(c[0])] = D[:, j['c']+k]
        if j['p'] >= 0: q = G[j['p']]; pos.append(pos[j['p']]+np.einsum('tij,j->ti', q, j['o'])); G.append(q@R)
        else: pos.append(p); G.append(R)
    kid = lambda i: next((c['o'] for c in J if c['p'] == i and np.linalg.norm(c['o']) > 1e-3), J[i].get('end', [0, 1, 0])); restJ = [np.zeros(3)]
    for j in J[1:]: restJ.append(restJ[j['p']]+j['o'])
    leg = restJ[0][1]-restJ[nm['LeftFoot']][1]; hip = pos[0]; Gt = np.zeros((T, len(BONES), 3, 3)); tk = dict(uparm='loarm', loarm='hand', hand='f1', upleg='loleg', loleg='foot', foot='toe', clav='uparm')
    for i, bn in enumerate(BONES):
        base = bn.split('.')[0]
        if bn in SRC:
            s = nm[SRC[bn]]; A = np.eye(3)
            if base in tk and base not in ('clav', 'foot'): A = align(JA[f'{tk[base]}{bn[-2:]}']-JA[bn], kid(s))
            Gt[:, i] = G[s]@A
        elif bn == 'jaw': Gt[:, i] = Gt[:, IX['head']]
        elif base == 'toe': Gt[:, i] = Gt[:, IX[f'foot{bn[-2:]}']]
        else: Gt[:, i] = Gt[:, IX[f'hand{bn[-2:]}']]
    fwd = Gt[:, 0]@np.array([0, 0, 1.]); vel = (hip[-1]-hip[0])[[0, 2]]; run = np.linalg.norm(vel) > leg*.7
    par = [BONES.index(PAR[x]) if PAR[x] else -1 for x in BONES]
    # find the best loop on foot positions relative to the hips
    f = np.concatenate([(pos[nm[n]]-hip)/leg for n in ('LeftFoot', 'RightFoot', 'LeftHand', 'RightHand', 'LeftLeg', 'RightLeg', 'Head')], 1); hd = np.arctan2(*fwd[:, [0, 2]].T); c_, s_ = np.cos(hd), np.sin(hd); r = f.reshape(T, -1, 3); r = np.stack([r[..., 0]*c_[:, None]-r[..., 2]*s_[:, None], r[..., 1], r[..., 0]*s_[:, None]+r[..., 2]*c_[:, None]], -1).reshape(T, -1); dv = np.gradient(r, axis=0)*4
    lo, hi = int(minlen*FPS), int(maxlen*FPS); best = (1e9, 0, T-1); e = 6
    for i in range(3, T-lo-e, 1):
        if hip[i, 1]/leg > low: continue
        for j in range(i+lo, min(T-e, i+hi)):
            if moving and np.linalg.norm((hip[j]-hip[i])[[0, 2]])/leg < moving*(j-i)/FPS: continue
            q = ((r[i]-r[j])**2).sum()+((dv[i]-dv[j])**2).sum()
            if q < best[0]: best = (q, i, j)
    _, i, j = best; N = j-i; sp = np.linalg.norm((hip[j]-hip[i])[[0, 2]])/leg*(JA['upleg.L'][1]-JA['foot.L'][1])/(N/FPS); dr = math.atan2(*(hip[j]-hip[i])[[0, 2]]) if run else math.atan2(fwd[i:j, 0].mean(), fwd[i:j, 2].mean())
    Y_ = eul(np.array([-math.degrees(dr)]), 'Y')[0]; Gl = Y_@Gt[i:j+e]; Lc = np.stack([Gl[:, k] if par[k] < 0 else np.swapaxes(Gl[:, par[k]], 1, 2)@Gl[:, k] for k in range(len(BONES))], 1); q = quat(Lc)
    for t in range(1, len(q)): fl = (q[t]*q[t-1]).sum(-1) < 0; q[t][fl] *= -1
    out = q[:N].copy(); yy = hip[i:j+e, 1]/leg; ln = np.arange(len(yy)); xz = hip[i:j+e][:, [0, 2]]@np.array([[math.cos(dr), math.sin(dr)], [-math.sin(dr), math.cos(dr)]]); sway = xz[:, 0]-np.interp(ln, [0, N], [xz[0, 0], xz[N, 0]]) if N < len(xz) else 0*yy; y2, s2 = yy[:N].copy(), sway[:N]/leg
    for t in range(e): # blend the tail into the head so the loop closes
        w = 1-(t+1)/(e+1)*1.; o = q[N+t]; o = np.where((o*out[t]).sum(-1, keepdims=True) < 0, -o, o); m = o*w+out[t]*(1-w); out[t] = m/np.linalg.norm(m, axis=-1, keepdims=True); y2[t] = yy[N+t]*w+y2[t]*(1-w)
    # the CMU rest height differs from the standing pose: express hip height relative to straight legs + ankle
    ank = JA['foot.L'][1]/(JA['upleg.L'][1]-JA['foot.L'][1]); lowest = np.minimum(pos[nm['LeftFoot']][i:j, 1], pos[nm['RightFoot']][i:j, 1])/leg; base = np.percentile(lowest, 5); y3 = y2-base
    CLIPS[name] = dict(n=N, fps=FPS, speed=round(float(sp), 3), q=CH.put(np.round(out*32767).astype(np.int16)), hip=CH.put(np.stack([s2, y3], 1).astype(np.float32))); print('clip', name, file, 'frames', N, 'speed', round(sp, 2), 'm/s  loop err', round(float(best[0]), 4), 'hip', y3.min().round(2), y3.max().round(2), flush=True)
clip('idle', '77_02', minlen=3, maxlen=7); clip('look', '77_05', minlen=2, maxlen=4.1); clip('walk', '16_31', minlen=.9, maxlen=1.5, moving=.8); clip('run', '09_01', minlen=.55, maxlen=1.0, moving=2); clip('careful', '91_18', 0, 2400, minlen=1, maxlen=2.4, moving=.5); clip('scared', '91_32', 0, 2400, minlen=1, maxlen=2.4, moving=.5)
clip('crouch', '136_09', minlen=1, maxlen=2.6, moving=.5); clip('creep', '77_29', minlen=1, maxlen=3, moving=.4); clip('zombie', '104_41', minlen=1, maxlen=3, moving=.3); clip('drag', '91_25', 0, 2400, minlen=1, maxlen=2.6, moving=.4); clip('crawl', '111_03', minlen=.8, maxlen=3, moving=.25, low=.75)
CH.H['clips'] = CLIPS; CH.save(f'{OUT}/geo/chars'); print('chars', len(CH.buf)//1024, 'KB')
# ---------------------------------------------------------------- textures
if '--geo' in sys.argv: sys.exit()
R = np.random.default_rng(5)
def noise(n, s, seed): return nd.gaussian_filter(np.random.default_rng(seed).standard_normal((n, n)), s, mode='wrap')*s*3.5
def load(p, n=1024, mode='RGB'): return np.asarray(Image.open(p).convert(mode).resize((n, n), Image.LANCZOS))/255.
def save(a, f, q=88): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(f'{OUT}/chr/{f}.webp', quality=q, method=6)
def nmap(h, k): gx, gy = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k, (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; v = np.stack([-gx, gy, np.ones_like(h)], -1); return v/np.linalg.norm(v, axis=-1, keepdims=True)
n = 1024; pores = noise(n, .8, 1)*.5+noise(n, 2.2, 2)*.3; blot = noise(n, 26, 3)
C = f'{PX}/proxies/clothes/male_casualsuit05/textures/male_casualsuit05_'; d = load(C+'diffuse.png'); ao = load(C+'ao.png', mode='L'); nr = load(C+'normal.png')*2-1; hsv = np.asarray(Image.open(C+'diffuse.png').convert('RGB').convert('HSV').resize((n, n), Image.LANCZOS))/255.
lum = d.mean(-1); blue = nd.gaussian_filter(((hsv[..., 0] > .52) & (hsv[..., 0] < .72) & (hsv[..., 1] > .25)).astype(float), 1.5); jack = nd.gaussian_filter(((hsv[..., 0] > .2) & (hsv[..., 0] < .5) & (hsv[..., 1] < .35)).astype(float), 2.5); jack = np.clip(jack*1.4, 0, 1)*(1-blue); shirt = np.clip(1-blue-jack, 0, 1)
yy, xx = np.mgrid[0:n, 0:n]; weave = (np.sin(xx*np.pi/2.)*np.sin(yy*np.pi/2.))*.5; twill = np.sin((xx+yy)*np.pi/3.); dirt = np.clip(noise(n, 40, 8)*.5+noise(n, 9, 9)*.35, 0, 1)
hx = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
for nme, cj, cp, cs in (('adam', '35455a', '32332f', '1c1d20'), ('maya', 'b4b4ae', '34332f', '6d6f6e'), ('elias', '4f523a', '37352c', '2a2925'), ('sarah', '2e2f35', '26262a', '3b3434')):
    rel = lambda m: lum/max(1e-3, (lum*m).sum()/m.sum()); a = sum((np.clip(rel(m), 0, 2.2)**e)[..., None]*hx(c)*m[..., None] for m, c, e in ((jack, cj, 1.0), (blue, cp, .75), (shirt, cs, .5)))
    a *= (1+.10*weave*jack+.08*twill*blue)[..., None]*(.35+.65*ao)[..., None]; a = a*(1-.55*dirt[..., None])+np.array([.16, .12, .075])*.55*dirt[..., None]*.8; save(a**1.0, f'suit_{nme}', 86)
dn = nmap(noise(n, 1.0, 11)*.12+weave*.12+noise(n, 7, 12)*.5, 1.3); nn = np.stack([nr[..., 0]*1.3+dn[..., 0], nr[..., 1]*1.3+dn[..., 1], nr[..., 2]], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); save(nn*.5+.5, 'suit_n', 82)
def skin(src, f, tint=(1, 1, 1), beard=0):
    a = load(f'{PX}/skins/{src}'); a = a*(1+.05*pores[..., None])*(1+.05*blot[..., None]*[1, .6, .5])*np.array(tint); save(a, f); return a
sm = skin('young_caucasian_male/textures/young_lightskinned_male_diffuse2.png', 'skin_m', (.93, .88, .84)); skin('young_caucasian_female/textures/young_lightskinned_female_diffuse2.png', 'skin_f', (.95, .9, .87)); h = sm.mean(-1); save(nmap(pores*.35+blot*.05+(h-nd.gaussian_filter(h, 6))*6, 1.0)*.5+.5, 'skin_n', 80)
veins = np.exp(-(noise(n, 14, 21)/.06)**2)*.6; g = np.clip(sm.mean(-1, keepdims=True)*1.5, 0, 1); f1 = g*np.array([.62, .62, .56])*(1-.35*np.clip(blot, 0, 1))[..., None]; f1 = f1*(1-veins[..., None]*[.35, .25, .1]); save(f1*(1+.12*pores[..., None]), 'flesh'); f2 = g*np.array([.27, .22, .21])*(1+.3*blot[..., None])*(1-veins[..., None]*[.1, .4, .4]); save(f2*(1+.2*pores[..., None]), 'flesh_dark')
save(nmap(noise(n, 5, 31)*.9+noise(n, 1.2, 32)*.25+veins*1.2+noise(n, 16, 33)*2.2, 1.1)*.5+.5, 'flesh_n', 80)
for hr, tn in (('short02', .55), ('ponytail01', .42), ('short04', .62), ('bob01', .5)):
    a = load(f'{PX}/proxies/hair/{hr}/textures/{hr}_diffuse.png', 1024, 'RGBA'); l = a[..., :3].mean(-1, keepdims=True); l = l/max(.05, np.percentile(l[a[..., 3] > .5], 90)); a[..., :3] = np.clip(l, 0, 1.3)*np.array([.16, .115, .09])*tn*2; save(a, f'hair_{hr}', 84)
bw = np.zeros((512, 1024, 4)) # brows and lashes share one sheet per proxy
for i, k in enumerate(('eyebrows/eyebrow001', 'eyebrows/eyebrow002', 'eyebrows/eyebrow003', 'eyebrows/eyebrow004', 'eyelashes/eyelashes02')): a = load(f'{PX}/proxies/{k}/textures/{k.split("/")[1]}.png', 512, 'RGBA'); a[..., :3] = [.05, .035, .028]; save(a, k.split('/')[1].replace('eye', ''), 84)
save(load(f'{PX}/proxies/eyes/Low-Poly/textures/brown_eye.png', 512), 'eye'); a = noise(512, 3, 41)*.5+noise(512, 12, 42)*.7; b = nd.gaussian_filter1d(np.random.default_rng(43).standard_normal((512, 512)), 24, axis=0, mode='wrap')*9; al = (a+b*.25 < .55).astype(float); c = np.array([.33, .3, .24])*(1+.25*a[..., None])*(1-.4*np.clip(b, 0, 1)[..., None]); save(np.concatenate([c, nd.gaussian_filter(al, .7)[..., None]], -1), 'rag', 82); print('textures done')
