"""Builds the PBR texture library (albedo, normal, ORM) as tileable WebP.
CC0 scans (Poly Haven / ambientCG) supply the base where they exist; rust, grime, cracks and tiles are synthesised."""
import sys, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from scipy.spatial import cKDTree
FIT, ENV, OUT = sys.argv[1:4]
only = sys.argv[4:]

def fbm(n, beta=2.0, seed=0, lo=1, hi=None, ax=1.0, ay=1.0):
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.standard_normal((n, n)))
    ky = np.fft.fftfreq(n)[:, None]*n*ay; kx = np.fft.rfftfreq(n)[None]*n*ax
    k = np.hypot(kx, ky); k[0, 0] = 1; a = k**(-beta/2*1.0); a[k < lo] = 0
    if hi: a = a*np.exp(-(k/hi)**4)
    a[0, 0] = 0; x = np.fft.irfft2(f*a, (n, n)); x -= x.mean(); x /= x.std()+1e-9
    return x
def n01(x, c=0.0, w=1.0): return 1/(1+np.exp(-(x-c)/w*4))
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def warp(img, dx, dy):
    n = img.shape[0]; y, x = np.mgrid[0:n, 0:n].astype(float)
    if img.ndim == 3: return np.stack([nd.map_coordinates(img[..., i], [y+dy, x+dx], order=1, mode='wrap') for i in range(img.shape[2])], -1)
    return nd.map_coordinates(img, [y+dy, x+dx], order=1, mode='wrap')
def worley(n, cnt, seed):
    p = np.random.default_rng(seed).random((cnt, 2))*n
    q = np.concatenate([p+np.array([i, j])*n for i in (-1, 0, 1) for j in (-1, 0, 1)])
    y, x = np.mgrid[0:n, 0:n]; d, i = cKDTree(q).query(np.stack([y.ravel(), x.ravel()], 1), k=2, workers=1)
    return d[:, 0].reshape(n, n), d[:, 1].reshape(n, n), (i[:, 0] % cnt).reshape(n, n)
def blur(x, s): return nd.gaussian_filter(x, s, mode='wrap') if x.ndim == 2 else np.stack([nd.gaussian_filter(x[..., i], s, mode='wrap') for i in range(x.shape[2])], -1)
def normal(h, k):
    gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k
    v = np.stack([-gx, gy, np.ones_like(h)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); return v
def nmix(a, b): v = np.stack([a[..., 0]+b[..., 0], a[..., 1]+b[..., 1], a[..., 2]*b[..., 2]], -1); return v/np.linalg.norm(v, axis=-1, keepdims=True)
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def lerp(a, b, t): t = t[..., None] if np.ndim(t) == 2 and (np.ndim(a) == 3 or np.ndim(b) == 3 or np.shape(a) == (3,)) else t; return a*(1-t)+b*t
def fill(n, c): return np.ones((n, n, 3))*rgb(c)
def load(p, n, rot=0):
    im = Image.open(p).convert('RGB').resize((n, n), Image.LANCZOS)
    return np.rot90(np.asarray(im)/255., rot).copy()
def scan(name, n, rot=0):
    d = load(f'{FIT}/{name}__diff.jpg.webp', n, rot); a = load(f'{FIT}/{name}__arm.jpg.webp', n, rot)
    v = load(f'{FIT}/{name}__nor_gl.jpg.webp', n, rot)*2-1
    if rot % 4 == 1: v = np.stack([-v[..., 1], v[..., 0], v[..., 2]], -1)
    return d, a, v
def save(name, alb, nor, ao, rough, metal, q=84, only_a=False, size=None):
    f = lambda a: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8))
    n = alb.shape[0]; ao, rough, metal = [np.broadcast_to(np.asarray(x, float), (n, n)) for x in (ao, rough, metal)]
    im = f(alb); im = im.resize((size, size), Image.LANCZOS) if size else im
    im.save(f'{OUT}/{name}_a.webp', quality=q, method=6)
    if not only_a:
        f(nor*.5+.5).save(f'{OUT}/{name}_n.webp', quality=76, method=6)
        o = f(np.stack([ao, rough, metal], -1)); o.resize((n//2, n//2), Image.LANCZOS).save(f'{OUT}/{name}_r.webp', quality=80, method=6)
    print(name, 'mean', (alb.reshape(-1, 3).mean(0)).round(3).tolist(), flush=True)

RUST = [rgb('#2a130b'), rgb('#5a2811'), rgb('#8a451c'), rgb('#3a1c10')]
def rustcol(n, s):
    a, b, c = n01(fbm(n, 1.6, s), 0, 2), n01(fbm(n, 1.1, s+1, 8), .2, 2), n01(fbm(n, 2.2, s+2), .3, 2)
    return lerp(lerp(lerp(RUST[0], RUST[1], a), RUST[2], b*.7), RUST[3], c*.5)
def drips(n, s, dens=.0): # vertical streaks, darker below their source
    a = fbm(n, 2.3, s, 2, 200, ax=1.0, ay=9.0)+.35*fbm(n, 2, s+50, 2); return n01(a, .75+dens, 1.1)
def cracks(n, cnt, s, w=1.6, wob=14):
    d1, d2, _ = worley(n, cnt, s); e = d2-d1; e = warp(e, fbm(n, 2.4, s+1)*wob, fbm(n, 2.4, s+2)*wob); return 1-ss(0, w, e)

def paint(name, col, n=1024, seed=0, chip=.9, rough=.45, dirt=.5, rust=1.0, var=.12, metal=0.0, q=80, only_a=False, size=None):
    """painted steel: chips expose rust, streaks run down, edges of chips lift"""
    base = lerp(rgb(col)*(1-var), rgb(col)*(1+var), n01(fbm(n, 2, seed), 0, 2))
    m = fbm(n, 1.75, seed+3)+.35*fbm(n, 1.0, seed+4, 20); c = ss(chip, chip+.16, m); halo = ss(chip-.5, chip+.1, m)
    r = rustcol(n, seed+9); dr = drips(n, seed+6)*.6; g = n01(fbm(n, 1.8, seed+7), .4, 1.6)
    a = lerp(base, r*.7+base*.25, halo*.45*rust); a = lerp(a, r, c); a = lerp(a, a*rgb('#5b4630')*1.1, np.clip(dr*rust*.55, 0, 1)); a = lerp(a, a*.42, g*dirt)
    h = -c*1.0+.35*c*fbm(n, 1.1, seed+8, 12)*.35+.03*fbm(n, 1.2, seed+5, 30)-.05*blur(c, 3)
    save(name, a, normal(h, 2.2), 1-.35*blur(c, 2), rough+.42*c+.22*g*dirt+.05*fbm(n, 1.2, seed+2, 10), metal*(1-c), q, only_a, size)

def tiles(n, cnt, gap, seed, jit=.0, bev=2.5):
    s = n/cnt; y, x = np.mgrid[0:n, 0:n]; u, v = x % s, y % s; ix, iy = (x//s).astype(int), (y//s).astype(int)
    e = np.minimum(np.minimum(u, s-u), np.minimum(v, s-v)); w = fbm(n, 1.6, seed, 6)*.7; g = 1-ss(gap/2, gap/2+bev, e+w)
    r = np.random.default_rng(seed).random((cnt, cnt, 3)); return g, r[iy % cnt, ix % cnt], e

def m_floor_tile():
    n = 1024; g, id, e = tiles(n, 4, 5, 11); d1, d2, ci = worley(n, 9000, 12); sp = np.random.default_rng(3).random(9000)[ci]
    base = lerp(rgb('#3d3f3c'), rgb('#5c5b53'), id[..., 0]); base = lerp(base, rgb('#8a8778'), (sp > .8)*.5*(d1 < 3)); base = lerp(base, rgb('#1e1f1d'), (sp < .2)*.55)
    gr = n01(fbm(n, 2, 13), .15, 1.6); st = n01(fbm(n, 1.5, 14, 3), .9, .8); ck = cracks(n, 22, 15, 1.7)*(id[..., 1] > .55)
    a = lerp(base, rgb('#17140f'), gr*.6); a = lerp(a, rgb('#2c2013'), st*.6); a = lerp(a, rgb('#0b0a08'), np.clip(g+ck*.9, 0, 1)*.88)
    h = -g*1.4-ck*.9+id[..., 2]*.35+.035*fbm(n, 1, 16, 20); chip = ss(1.1, 1.5, fbm(n, 1.5, 17, 6))*ss(26, 6, e); a = lerp(a, rgb('#6a665a')*.7, chip*.6); h -= chip*.7
    save('floor_tile', a, normal(h, 1.9), 1-.6*blur(g, 2), np.clip(.34+.32*gr+.25*st+.35*g+.1*fbm(n, 1.4, 18, 4)*.4, .1, 1), 0)
def m_wall_tile():
    n = 1024; g, id, e = tiles(n, 8, 5, 21); base = lerp(rgb('#8c8a72'), rgb('#aaa68a'), id[..., 0]); base = lerp(base, rgb('#6f6d56'), (id[..., 1] > .86)*.8)
    dr = drips(n, 22); gr = n01(fbm(n, 2, 23), .3, 1.5); ck = cracks(n, 60, 24, 1.5)*(id[..., 2] > .8); miss = (id[..., 2] < .02).astype(float)
    a = lerp(base, base*rgb('#7a6540'), np.clip(dr*.7+gr*.4, 0, 1)); a = lerp(a, rgb('#1d1a12'), np.clip(g*.93+ck*.7, 0, 1)); a = lerp(a, rgb('#4b463a'), miss*.9)
    h = -g*1.8-ck*.6+id[..., 0]*.2-miss*1.7+.02*fbm(n, 1, 25, 20); edge = ss(18, 4, e)*(1-g)
    save('wall_tile', lerp(a, a*.6, edge*.35), normal(h, 2.2), 1-.7*blur(g, 2), np.clip(.2+.5*g+.3*gr+.22*dr+.5*miss, .08, 1), 0)
def m_hosp_wall():
    # one repeat is 3 m x 3 m: painted dado below 1.35 m, chalky plaster above, both peeling
    n = 2048; d, arm, nv = scan('wall.plaster-white', n//2); d, arm, nv = [np.tile(x, (2, 2, 1)) for x in (d, arm, nv)]
    hgt = 1-(np.arange(n)+.5)/n; H = np.repeat(hgt[:, None], n, 1)*3
    lum = d.mean(-1); lum = lum/lum.mean(); up = lum[..., None]*rgb('#8d9294'); lo = (lum**.6)[..., None]*rgb('#4d6156')
    pn = fbm(n, 1.9, 31)+.3*fbm(n, 1.1, 32, 24); band = H < 1.35+.004*fbm(n, 1.5, 33); peel = ss(1.0, 1.05, pn); peel2 = ss(.45, .5, pn)*(~band)
    a = np.where(band[..., None], lo, up); a = lerp(a, (lum[..., None])*rgb('#6d6d66'), peel2*.75); a = lerp(a, (lum[..., None])*rgb('#4a463c'), peel)
    dr = drips(n, 34, .15); gr = n01(fbm(n, 2, 35), .3, 1.5); foot = ss(.55, 0, H+.12*fbm(n, 1.6, 36, 2)); top = ss(2.3, 3, H+.2*fbm(n, 1.6, 37, 2))
    a = lerp(a, a*rgb('#6a5b42'), np.clip(dr*.5+gr*.35+top*.55, 0, 1)); a = lerp(a, a*.3, foot*.8); ck = cracks(n, 14, 38, 2.2, 26)*(fbm(n, 2, 39) > .3); a = lerp(a, a*.2, ck*.8)
    edge = blur(np.maximum(peel, peel2*.6), 1)-np.maximum(peel, peel2*.6)
    h = -(peel+peel2*.5)*1.0-ck*1.0+.10*fbm(n, 1.1, 40, 40)*.4; a = lerp(a, np.minimum(a*1.35, 1), np.clip(edge*1.8, 0, 1)*.6)
    # scratched graffiti
    im = Image.new('L', (n, n), 0); dw = ImageDraw.Draw(im); rg = np.random.default_rng(5)
    for t, x, y, s in [('DON\'T LISTEN', 260, 900, 70), ('it knows my voice', 1180, 980, 54), ('RUN', 760, 760, 96), ('she is not Maya', 1500, 700, 46), ('4 went in', 300, 1300, 60), ('5 came out', 420, 1380, 60)]:
        for dx, dy in rg.integers(-2, 3, (5, 2)): dw.text((x+dx, y+dy), t, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s), fill=120)
    sc = warp(np.asarray(im.filter(ImageFilter.GaussianBlur(.8)))/255., fbm(n, 2.2, 41)*9, fbm(n, 2.2, 42)*9)*(fbm(n, 1, 43, 30) > -.6); a = lerp(a, a*.25, sc*1.3)
    save('hosp_wall', a, nmix(normal(h, 1.8), nv*np.array([.8, .8, 1])), 1-.4*np.clip(peel+ck, 0, 1), np.clip(np.where(band, .38, .75)+.3*peel+.2*gr, .15, 1), 0, 82)
def m_ceiling():
    n = 1024; g, id, e = tiles(n, 2, 12, 51, bev=2); holes = ss(.9, 1.4, fbm(n, .6, 52, 60, 220)); worm = ss(1.0, 1.3, fbm(n, 1.0, 53, 30, 120))
    st = n01(fbm(n, 2.1, 54), .55, .8); ring = np.exp(-((fbm(n, 2.4, 55)-.6)/.08)**2)
    a = lerp(lerp(rgb('#a5a59c'), rgb('#bdbcb1'), id[..., 0]), rgb('#4a463d'), np.clip(holes*.6+worm*.5, 0, 1)); a = lerp(a, a*rgb('#8a6d42'), st*.75); a = lerp(a, rgb('#4d3a20'), ring*.35)
    f = 1-ss(8, 10, e); a = lerp(a, rgb('#8f918c'), f*.9); h = -holes*.8-worm*.7+f*2.0
    save('ceiling', a, normal(h, 1.2), 1-.4*np.clip(holes+worm, 0, 1), .85-.35*f, 0)
def m_hosp_floor():
    n = 1024; g, id, e = tiles(n, 4, 7, 61); ck = cracks(n, 34, 62, 2.0)*(id[..., 1] > .3); gr = n01(fbm(n, 1.9, 63), .1, 1.4); mud = n01(fbm(n, 1.6, 64, 2), .7, .8)
    base = lerp(rgb('#7c8184'), rgb('#94989a'), id[..., 0]); base = base*(1+.06*fbm(n, 1.1, 65, 12)[..., None]*.6); a = lerp(base, rgb('#2b2a26'), gr*.55); a = lerp(a, rgb('#1c1a16'), mud*.75); a = lerp(a, rgb('#0a0a09'), np.clip(g+ck, 0, 1)*.9)
    h = -g*1.6-ck*1.2+id[..., 2]*1.6+.06*fbm(n, 1, 66, 16)+mud*.4
    save('hosp_floor', a, normal(h, 1.7), 1-.65*blur(np.clip(g+ck, 0, 1), 2), np.clip(.3+.3*gr+.3*mud+.3*g, .08, 1), 0)
def m_concrete():
    n = 1024; d, arm, nv = scan('wall.concrete', n, 1); L = d.mean(-1); L = L/L.mean(); dr = drips(n, 71); gr = n01(fbm(n, 2, 72), .2, 1.5); ck = cracks(n, 7, 73, 2, 30)*(fbm(n, 2, 74) > .2)
    a = (L**1.3)[..., None]*lerp(rgb('#6d6254'), rgb('#7d7466'), n01(fbm(n, 2, 75))); a = lerp(a, a*rgb('#4a3a28'), np.clip(dr*.6+gr*.35, 0, 1)); a = lerp(a, a*.3, ck*.7); mo = ss(.8, 1.6, fbm(n, 1.7, 76)); a = lerp(a, rgb('#23261a'), mo*.5)
    save('concrete', a, nmix(nv*np.array([1.3, 1.3, 1]), normal(-ck+.12*fbm(n, 1.1, 77, 16)*.6, 1.4)), 1-.5*ck, np.clip(arm[..., 1]*.95-.18*dr+.05, .2, 1), 0)
def m_rustwall():
    # corroded blue-grey hull plate: paint survives in islands
    n = 1024; m = fbm(n, 1.8, 81)+.35*fbm(n, 1, 82, 20)+.5*fbm(n, 1.5, 83, 3, 200, ax=.5, ay=3); c = ss(-.15, .12, m); r = rustcol(n, 84); r2 = rustcol(n, 90)*1.5
    p = lerp(rgb('#41525a'), rgb('#5d6f73'), n01(fbm(n, 2, 85))); a = lerp(p, r, c); a = lerp(a, r2, ss(1, 1.6, fbm(n, 1.4, 86, 6))*c*.7); dr = drips(n, 87); a = lerp(a, a*rgb('#4a3324'), dr*.7); a = lerp(a, a*.35, n01(fbm(n, 2, 88), .6, 1)*.7)
    h = -c*.9+c*.45*fbm(n, 1.2, 89, 10)*.5
    save('rustwall', a, normal(h, 2.4), 1-.4*blur(c, 2)*.6, np.clip(.32+.42*c+.1*fbm(n, 1.4, 91, 4)*.4, .1, 1), .15*(1-c))
def m_darkmetal():
    # core cladding: 1 m plates with recessed seams, ribs and bolts
    n = 1024; y, x = np.mgrid[0:n, 0:n]; h = np.zeros((n, n)); s = n//2
    e = np.minimum(np.minimum(x % s, s-x % s), np.minimum(y % s, s-y % s)); seam = 1-ss(3, 7, e); inset = ss(34, 40, e); rib = ((x//22) % 2)*((y//s+x//s) % 2)*(e > 60)
    h = -seam*2-inset*.8+rib*.8
    for cx in range(20, n, 118):
        for off in (20, s-20): h += 1.2*np.exp(-(((x-cx+n/2) % n-n/2)**2+((y % s)-off)**2)/22.)
    gr = n01(fbm(n, 1.8, 101), .1, 1.4); sc = ss(1.7, 2.2, np.abs(fbm(n, 1.0, 102, 6, 400, ax=.12, ay=3))); wear = ss(.5, 1.2, fbm(n, 1.4, 103, 5))*ss(10, 2, np.abs(e-37))
    a = lerp(rgb('#2f302c'), rgb('#474538'), n01(fbm(n, 2, 104))); a = lerp(a, rgb('#120f0a'), np.clip(gr*.6+seam*.8, 0, 1)); a = lerp(a, rgb('#9a8b68'), np.clip(sc*.4+wear*.7, 0, 1)); a = lerp(a, rustcol(n, 105)*.8, ss(1.2, 1.7, fbm(n, 1.6, 106))*.8)
    save('darkmetal', a, normal(h, 1.1), 1-.6*blur(seam, 3), np.clip(.33+.32*gr-.12*wear, .12, 1), .75)
def m_corefloor():
    n = 1024; y, x = np.mgrid[0:n, 0:n]; s = n//2; e = np.minimum(np.minimum(x % s, s-x % s), np.minimum(y % s, s-y % s)); seam = 1-ss(3, 8, e); id = np.random.default_rng(4).random((2, 2))[y//s % 2, x//s % 2]
    gr = n01(fbm(n, 1.8, 111), 0, 1.4); ck = cracks(n, 9, 112, 2, 30); a = lerp(rgb('#57503f'), rgb('#746a50'), id); a = a*(1+.08*fbm(n, 1.2, 113, 8)[..., None]*.6); a = lerp(a, rgb('#1b170f'), gr*.7); a = lerp(a, rgb('#080705'), np.clip(seam+ck*.7, 0, 1)*.9)
    save('corefloor', a, normal(-seam*1.8-ck*.8+.05*fbm(n, 1, 114, 20)+id*.5, 1.5), 1-.6*blur(seam, 3), np.clip(.22+.42*gr+.3*seam, .08, 1), .1)
def m_rubble():
    n = 1024; d = load(f'{ENV}/rock_05_2k_jpg/rock_05_diff_2k.jpg', n); v = load(f'{ENV}/rock_05_2k_jpg/rock_05_nor_2k.jpg', n)*2-1; v[..., 1] *= 1; r = load(f'{ENV}/rock_05_2k_jpg/rock_05_rough_2k.jpg', n)[..., 0]
    a = d*.62+d.mean(-1, keepdims=True)*.2; save('rubble', a*rgb('#c9b9a0'), v, 1, r, 0)
def m_wood():
    n = 1024; d, arm, v = scan('floor.walnut', n); gr = n01(fbm(n, 1.8, 121), .2, 1.5); save('wood', lerp(d*1.35*rgb('#e0c49a'), d*.35, gr*.6), v, arm[..., 0], arm[..., 1], 0)
def m_fabric():
    n = 512; d, arm, v = scan('fabric.linen', n); L = d.mean(-1); st = n01(fbm(n, 2, 131), .4, 1); a = (L/L.mean())[..., None]*rgb('#8f8c80'); a = lerp(a, a*rgb('#7a5c38'), st*.6); save('fabric', a, v, arm[..., 0], arm[..., 1], 0)
def m_plastic():
    n = 512; st = n01(fbm(n, 2, 141), .3, 1.2); sc = ss(1.8, 2.3, np.abs(fbm(n, .9, 142, 10))); save('plastic', lerp(fill(n, '#b9b6a8'), rgb('#4a3f2c'), st*.45+sc*.2), normal(.03*fbm(n, 1, 143, 20)-sc*.2, 1), 1, np.clip(.42+.25*st+.2*sc, 0, 1), 0)
def m_steel():
    n = 1024; c = load(f'{ENV}/Metal009_2K-JPG/Metal009_2K_Color.jpg', n); r = load(f'{ENV}/Metal009_2K-JPG/Metal009_2K_Roughness.jpg', n)[..., 0]; v = load(f'{ENV}/Metal009_2K-JPG/Metal009_2K_Normal.jpg', n)*2-1
    ru = ss(.9, 1.4, fbm(n, 1.6, 151)+.3*fbm(n, 1, 152, 20)); gr = n01(fbm(n, 1.9, 153), .3, 1.4); a = lerp(c*.95, rgb('#241d14'), gr*.55); a = lerp(a, rustcol(n, 154), ru); save('steel', a, nmix(v, normal(-ru*.6+.2*ru*fbm(n, 1.1, 155, 12), 1.6)), 1-.3*ru, np.clip(r*.8+.12+.3*gr+.35*ru, 0, 1), .9*(1-ru)*(1-.5*gr))
def m_grunge():
    # RGBA world-space variation: broad stains, vertical drips, fine breakup, puddle mask
    n = 256; f = lambda x: (np.clip(x, 0, 1)*255).astype(np.uint8)
    Image.fromarray(np.stack([f(n01(fbm(n, 2.2, 161), 0, 1.6)), f(drips(n, 162)), f(n01(fbm(n, 1.2, 163, 6), 0, 2)), f(n01(fbm(n, 2.6, 164, 1, 60), .1, .9))], -1), 'RGBA').save(f'{OUT}/grunge.png'); print('grunge')
def m_decals():
    # 2048 atlas, 4x4 cells of 512: signage, blood, stains, papers
    N = 2048; c = 512; at = np.zeros((N, N, 4)); B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def put(i, a): y, x = divmod(i, 4); at[y*c:(y+1)*c, x*c:(x+1)*c] = a
    def splat(seed, col, big=.9, arc=False):
        r = np.random.default_rng(seed); yy, xx = np.mgrid[0:c, 0:c]/c-.5; m = np.zeros((c, c)); nn = fbm(c, 1.7, seed)
        for _ in range(420):
            if arc: t = r.random(); px, py = -.42+t*.8, .32-.5*np.sin(t*2.1)+r.normal(0, .05); s = abs(r.normal(0, .016))+.002
            else: ang, rad = r.random()*6.28, abs(r.normal(0, .19)); px, py = np.cos(ang)*rad, np.sin(ang)*rad; s = abs(r.normal(0, .022))*(1-rad)+.002
            st = 1+r.random()*(2.5 if arc else .8); m = np.maximum(m, 1-np.hypot((xx-px)/st, yy-py)/s)
        if not arc: m = np.maximum(m, (1-np.hypot(xx, yy)/(.2*big)+nn*.22))
        al = ss(.0, .25, m+.05*nn)*ss(.5, .44, np.maximum(abs(xx), abs(yy))); cl = lerp(rgb(col)*.55, rgb(col), n01(fbm(c, 1.5, seed+1), 0, 2)); return np.concatenate([cl, al[..., None]*.93], -1)
    def text(lines, fg, bg=None, border=None, wear=.8, seed=1, alpha_bg=1):
        im = Image.new('RGB', (c, c), tuple(int(v*255) for v in rgb(bg or '#000000'))); ma = Image.new('L', (c, c), int(255*alpha_bg) if bg else 0); d, dm = ImageDraw.Draw(im), ImageDraw.Draw(ma); fc = tuple(int(v*255) for v in rgb(fg))
        if border: d.rectangle([14, 14, c-15, c-15], outline=fc, width=border)
        for t, y, s in lines:
            f = ImageFont.truetype(B, s); w = d.textlength(t, font=f); d.text(((c-w)/2, y), t, font=f, fill=fc); dm.text(((c-w)/2, y), t, font=f, fill=255)
        a = np.asarray(im)/255.; al = np.asarray(ma)/255.; w = ss(wear, wear+.5, fbm(c, 1.5, seed+70)); g = n01(fbm(c, 2, seed+71), .3, 1.5); return np.concatenate([lerp(a, a*.35, g*.7), (al*(1-w))[..., None]], -1)
    put(0, splat(1, '#4a0705')); put(1, splat(2, '#520806', arc=True)); put(2, splat(3, '#1a130b', 1.3)); put(3, splat(8, '#3d0504', 1.2))
    put(4, text([('EXIT', 170, 170)], '#f3e9df', '#8e1f16', 0, 1.6, 2)); put(5, text([('31', 120, 230)], '#cfd2cc', '#20272a', 0, 1.8, 3)); put(6, text([('32', 120, 230)], '#cfd2cc', '#20272a', 0, 1.8, 4)); put(7, text([('33', 120, 230)], '#cfd2cc', '#20272a', 0, 1.8, 5))
    put(8, text([('34', 120, 230)], '#cfd2cc', '#20272a', 0, 1.8, 6)); put(9, text([('DANGER', 70, 92), ('HIGH VOLTAGE', 210, 54), ('AUTHORISED ONLY', 330, 42)], '#16130c', '#c79a1c', 12, 1.2, 7))
    put(10, text([('SECTOR', 90, 88), ('B', 190, 230)], '#c9cdb9', None, 0, .7, 8)); put(11, text([('ORPHEUS', 130, 88), ('SITE 9', 250, 110)], '#c4c0a4', None, 0, .7, 9)); put(12, text([('CORE', 150, 150), ('NO UNACCOMPANIED', 330, 40)], '#d08a3a', None, 0, .8, 10))
    p = np.concatenate([lerp(rgb('#8d8570'), rgb('#b9b19a'), n01(fbm(c, 1.7, 20))), np.ones((c, c, 1))], -1); im = Image.new('L', (c, c), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(6)
    for y in range(60, 460, 17):
        x = 46
        while x < 440: w = int(r.integers(12, 60)); d.rectangle([x, y, min(x+w, 466), y+6], fill=150) if r.random() > .06 else None; x += w+8
    ink = np.asarray(im)/255.; q = p.copy(); q[..., :3] = lerp(p[..., :3], rgb('#2a2824'), ink*.8); put(13, q)
    q = p.copy(); q[..., :3] *= lerp(np.ones(3), rgb('#8a5a36'), n01(fbm(c, 2, 21), .4, 1)); im = Image.new('L', (c, c), 0); d = ImageDraw.Draw(im); [d.ellipse([256-k, 230-k, 256+k, 230+k], outline=170, width=5) for k in (40, 85, 130)]; d.text((120, 400), 'WHO SPOKE FIRST?', font=ImageFont.truetype(B, 28), fill=200); q[..., :3] = lerp(q[..., :3], rgb('#241a16'), np.asarray(im)[..., None]/255.*.9 if False else np.asarray(im)/255.*.9); put(14, q)
    put(15, text([('ARCHIVE', 170, 100), ('RECORDS 1961-1987', 310, 42)], '#c9c4a6', None, 0, .8, 12))
    Image.fromarray((np.clip(at, 0, 1)*255).astype(np.uint8), 'RGBA').resize((1536, 1536), Image.LANCZOS).save(f'{OUT}/decals.webp', quality=84, method=6); print('decals')
JOBS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('m_')}
P = lambda *a, **k: (lambda: paint(*a, **k))
K = dict(seed=200, chip=1.25, rough=.44, dirt=.6)
PJ = {'paint': dict(col='#2f4636', **K), 'door_green': dict(col='#4c6052', only_a=True, **K), 'pipe': dict(col='#6b4b3a', only_a=True, **K), 'paint_white': dict(col='#a7aaa2', only_a=True, **K), 'paint_dark': dict(col='#2b2e2d', only_a=True, size=512, **K),
      'paint_red': dict(col='#7d1d14', only_a=True, size=512, **K), 'paint_yellow': dict(col='#a8842a', only_a=True, size=512, **K), 'steel_train': dict(col='#7d857f', seed=220, chip=1.6, rough=.36, dirt=.75, metal=.35)}
def run(k):
    if k in PJ: paint(k, **PJ[k])
    else: JOBS[k]()
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(run, only or [*PJ, *JOBS]))
