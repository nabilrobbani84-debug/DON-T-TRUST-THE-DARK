"""Outdoor and lobby materials added by the environment upgrade. Same arguments as textures.py: FIT ENV OUT [only ...]"""
import math
from textures import *
B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; C = 'DejaVuSansCondensed-Bold'
def pat(n, k, s, lo=0, w=2): return n01(fbm(n, k, s), lo, w)

def e_asphalt():
    # 4 m: bound aggregate, a trench patch, sealed cracks, tyre polish
    n = 1024; d1, d2, ci = worley(n, 26000, 301); r = np.random.default_rng(3).random(26000)[ci]; stone = 1-ss(1.2, 3.2, d1)
    a = lerp(rgb('#23231f'), rgb('#3c3b36'), pat(n, 1.6, 302)); a = lerp(a, lerp(rgb('#4d4b45'), rgb('#77736a'), r), stone*.75*(r > .35)); y, x = np.mgrid[0:n, 0:n]
    pw = fbm(n, 2.2, 303)*7; pt = ((x > 610+pw) & (x < 850+pw)).astype(float); a = lerp(a, a*rgb('#c4c0bb')*.62, pt); e = np.exp(-((x-610-pw)/4)**2)+np.exp(-((x-850-pw)/4)**2)
    ck = np.maximum(cracks(n, 16, 304, 2.6, 34)*ss(-.6, .1, fbm(n, 2, 305)), cracks(n, 120, 306, 1.6, 12)*ss(.75, 1.05, fbm(n, 2, 307))); a = lerp(a, rgb('#070706'), np.clip(ck*.95+e*.6, 0, 1))
    mud = ss(.6, 1.8, fbm(n, 1.8, 308)); a = lerp(a, rgb('#2f271a'), mud*.55); h = stone*.55*(1-pt*.5)-ck*2.6-e*1.0-pt*.35+.12*fbm(n, 1.1, 309, 20)*.5
    save('asphalt', a, normal(h, 1.5), 1-.6*blur(np.clip(ck, 0, 1), 1), np.clip(.72-.12*r*stone+.15*mud+.1*ck, .2, 1), 0, 80)
def e_brut():
    # 4 m of board-marked concrete: 8 boards, tie holes every metre, water run-off, lost corners
    n = 1024; d, arm, nv = scan('floor.concrete', n); L = d.mean(-1); L = L/L.mean(); y, x = np.mgrid[0:n, 0:n]; b = 128; w = fbm(n, 2, 311)*1.2; v = (y+w) % b; e = np.minimum(v, b-v); id = np.random.default_rng(5).random(8)[((y+w)//b).astype(int) % 8]
    grain = fbm(n, 1.1, 312, 2, 300, ax=.12, ay=3.2); seam = 1-ss(1.2, 3.4, e); lip = np.exp(-((e-4)/2.2)**2)
    a = (L**1.2)[..., None]*lerp(rgb('#5b5b57'), rgb('#72716a'), id); a = a*(1+.07*grain[..., None]); hole = np.zeros((n, n))
    for cy in range(64, n, 256):
        for cx in range(128, n, 256): hole = np.maximum(hole, 1-ss(6, 9, np.hypot(x-cx, y-cy)))
    dr = drips(n, 313, .05); dr2 = drips(n, 314, .5); gr = pat(n, 2.1, 315, .2, 1.5); sp = ss(1.25, 1.5, fbm(n, 1.5, 316, 5))
    a = lerp(a, a*rgb('#4a463c')*1.2, np.clip(dr*.75+gr*.4, 0, 1)); a = lerp(a, a*rgb('#7d5a3a'), dr2*.5); a = lerp(a, rgb('#1a1916'), np.clip(seam*.75+hole*.95, 0, 1)); a = lerp(a, rgb('#4c4942'), sp*.8)
    ck = cracks(n, 5, 317, 2, 40)*(fbm(n, 2, 318) > .3); a = lerp(a, a*.25, ck*.8)
    save('brut', a, nmix(nv*np.array([.8, .8, 1]), normal(-seam*1.4+lip*.7+id*1.1+grain*.10-hole*3-sp*1.6-ck, 1.5)), 1-.5*np.clip(seam+hole, 0, 1), np.clip(arm[..., 1]*.5+.42-.12*dr, .25, 1), 0, 80)
def e_forest():
    n = 1024; p = f'{ENV}/forrest_ground_03_2k_jpg/forrest_ground_03_'; d = load(p+'diff_2k.jpg', n); v = load(p+'nor_2k.jpg', n)*2-1; r = load(p+'rough_2k.jpg', n)[..., 0]; ao = load(p+'AO_2k.jpg', n)[..., 0]
    wet = ss(-.2, 1.2, fbm(n, 2, 321)); L = d.mean(-1, keepdims=True); d = d*.45+L*.4; a = lerp(d*rgb('#b9b09a'), d*rgb('#5d5648')*.8, wet*.8); save('forest', a, v, ao, np.clip(r-.25*wet, .15, 1), 0, 80)
def e_bark():
    n = 512; p = f'{ENV}/bark_brown_02_2k_jpg/bark_brown_02_'; d = load(p+'diff_2k.jpg', n); v = load(p+'nor_2k.jpg', n)*2-1; r = load(p+'rough_2k.jpg', n)[..., 0]; save('bark', d*rgb('#a59a8c'), v, 1, r, 0, 80)
def e_terrazzo():
    # 2.4 m = 2 x 2 slabs of 1.2 m, brass-grey joints, polish worn off along the paths
    n = 1024; d, arm, nv = scan('floor.terrazzo', n); L = d/d.mean((0, 1)); g, id, e = tiles(n, 2, 7, 331, bev=2); gr = pat(n, 1.9, 332, .1, 1.5); st = pat(n, 1.6, 333, .9, .8); ck = cracks(n, 9, 334, 2, 34)*(id[..., 1] > .35)
    chk = (id[..., 0] > .5).astype(float); a = L*lerp(rgb('#4f4d48'), rgb('#7d786c'), id[..., 0]*.7+chk*.3); a = lerp(a, a*rgb('#5a4c38'), gr*.55); a = lerp(a, rgb('#1d1914'), st*.5); a = lerp(a, rgb('#0b0a09'), np.clip(g*.9+ck*.85, 0, 1))
    save('terrazzo', a, normal(-g*1.4-ck*1.1+id[..., 2]*.5+.03*fbm(n, 1, 335, 20), 1.4), 1-.6*blur(np.clip(g+ck, 0, 1), 1), np.clip(.2+.36*gr+.25*st+.4*g+.3*ck, .07, 1), 0, 82)
def e_container():
    # 2.4 m of corrugated steel: ribs every 0.3 m, paint worn at the crests
    n = 1024; y, x = np.mgrid[0:n, 0:n]; p = (x % 128)/128; h = ss(.12, .3, p)-ss(.62, .8, p); crest = np.exp(-((p-.3)/.05)**2)+np.exp(-((p-.62)/.05)**2); m = fbm(n, 1.75, 341)+.35*fbm(n, 1, 342, 20)+crest*.55; c = ss(1.05, 1.25, m); ha = ss(.5, 1.15, m)
    base = lerp(rgb('#56392c'), rgb('#6e4a38'), pat(n, 2, 343)); r = rustcol(n, 344); a = lerp(base, r, ha*.6); a = lerp(a, r*1.15, c); dr = drips(n, 345, .1); a = lerp(a, a*rgb('#4b3626'), dr*.8); a = a*(.72+.28*h)[..., None]; a = lerp(a, a*.35, pat(n, 2, 346, .5, 1.2)*.6)
    save('container', a, normal(h*9-c*.5, 1.5), .55+.45*h, np.clip(.45+.35*ha+.1*dr, .1, 1), 0, 80)
def rgba(name, a, n, q=82): Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8), 'RGBA').resize((n, n), Image.LANCZOS).save(f'{OUT}/{name}.webp', quality=q, method=6, exact=True); print(name)
def spread(col, al): # carry colour into the transparent area so mip levels do not pick up black
    k = np.maximum(al, 1e-3)[..., None]; b = np.stack([blur(col[..., i]*k[..., 0], 14) for i in range(3)], -1)/np.maximum(blur(k[..., 0], 14), 1e-3)[..., None]; return lerp(b, col, np.clip(al*3, 0, 1))
def e_needles():
    # one pine bough, stem left to right
    n = 1024; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = np.random.default_rng(351)
    def twig(x, y, a, L, w, dep):
        px, py = x, y; k = int(L/7)
        for i in range(k):
            t = i/k; a += g.normal(0, .02); qx, qy = px+math.cos(a)*7, py+math.sin(a)*7; d.line([px, py, qx, qy], fill=(58, 44, 30, 255), width=max(1, int(w*(1-t*.8))))
            for sg in (-1, 1):
                for _ in range(3):
                    b = a+sg*g.uniform(.45, 1.05); l = g.uniform(34, 62)*(1-.45*t); c = g.random(); s = .55+.45*g.random(); col = (int((38+26*c)*s), int((58+30*c)*s), int((34+12*c)*s), 255); d.line([px, py, px+math.cos(b)*l, py+math.sin(b)*l], fill=col, width=3)
            if dep and i % 9 == 5 and t < .86: twig(qx, qy, a+(1 if (i//9) % 2 else -1)*g.uniform(.5, .8), L*(1-t)*.62+40, w*.6, dep-1)
            px, py = qx, qy
    twig(6, n/2, 0, n*.94, 11, 1); a = np.asarray(im)/255.; a = np.concatenate([spread(a[..., :3], a[..., 3]), a[..., 3:]], -1); rgba('needles', a, 512)
def e_grass():
    n = 1024; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = np.random.default_rng(361)
    for i in range(150): # one tight root, blades arching outwards and drooping at the tip
        x = n/2+np.clip(g.normal(0, .035), -.08, .08)*n; o = np.clip(g.normal(0, .2), -.44, .44); L = g.uniform(.35, .97)*(1-abs(o)*.75)*n; w = g.uniform(5, 11); k = g.uniform(.05, .3)*abs(o)/.3; P = [(x+o*n*t**1.7, n-L*(t*(1+k)-k*t**3)) for t in np.linspace(0, 1, 13)]; c = g.random(); s = g.uniform(.55, 1.15); col = tuple(int(v*s) for v in ((84, 80, 42) if c < .6 else (62, 74, 36) if c < .85 else (112, 96, 60)))+(255,)
        for j, (p, q) in enumerate(zip(P[:-1], P[1:])): d.line([p, q], fill=col, width=max(1, int(w*(1-j/13))))
    a = np.asarray(im)/255.; a = np.concatenate([spread(a[..., :3], a[..., 3]), a[..., 3:]], -1); rgba('grass', a, 512)
def e_fence():
    # 0.6 m of chain link, 60 mm mesh
    n = 1024; y, x = np.mgrid[0:n, 0:n]; s = n/10; u, v = ((x+y)/s) % 1, ((x-y)/s) % 1; ov = ((x//(s/2)).astype(int)+(y//(s/2)).astype(int)) % 2; a1, a2 = 1-ss(.055, .085, np.minimum(u, 1-u)), 1-ss(.055, .085, np.minimum(v, 1-v)); al = np.maximum(a1, a2); sh = np.where(ov, a1, a2); r = rustcol(n, 371)
    c = lerp(lerp(rgb('#555a58'), rgb('#8a8f8b'), sh), r*1.2, ss(-.2, .6, fbm(n, 1.7, 372))*.85); a = np.concatenate([np.broadcast_to(c, (n, n, 3)), al[..., None]], -1); rgba('fence', a, 512)
def e_hazard():
    n = 256; y, x = np.mgrid[0:n, 0:n]; k = ((x+y)//64) % 2; a = lerp(rgb('#14130f'), rgb('#a9801c'), k.astype(float)); a = lerp(a, rustcol(n, 381), ss(.6, 1, fbm(n, 1.7, 382))*.8); a = lerp(a, a*.4, pat(n, 2, 383, .3, 1.2)*.6); save('hazard', a, None, 1, .5, 0, 82, True)
def e_growth():
    # moss and algae climbing from the floor: solid at the foot, frayed fingers, then loose spots
    n = 1024; y, x = np.mgrid[0:n, 0:n]/n; t = 1-y; d = load(f'{ENV}/mossy_rock_2k_jpg/mossy_rock_diff_2k.jpg', n); L = d.mean(-1, keepdims=True)
    side = ss(0, .22, x)*ss(1, .78, x); reach = side*(.42+.20*fbm(n, 2.0, 461))+.05*fbm(n, 1.3, 462, 12); f = reach-t+.10*fbm(n, 1.1, 463, 30)
    al = ss(-.03, .09, f); spots = ss(1.25, 1.7, fbm(n, 1.5, 464, 26))*ss(-.42, -.02, f)*side; al = np.clip(np.maximum(al*(.80+.12*fbm(n, 1.2, 465, 20)), spots*.85), 0, 1)
    c = lerp(rgb('#1c2611'), rgb('#4d5c28'), np.clip(L*1.5, 0, 1)[..., 0]*.7+.3*pat(n, 1.6, 466)); c = lerp(c, rgb('#5f5a34'), ss(.5, 1.6, fbm(n, 1.8, 467))*.5); c = c*(.65+.35*ss(0, .3, f))[..., None]
    Image.fromarray((np.clip(np.concatenate([c, al[..., None]], -1), 0, 1)*255).astype(np.uint8), 'RGBA').save(f'{OUT}/growth.webp', quality=84, method=6); print('growth')
def e_decals2():
    N = 2048; c = 512; at = np.zeros((N, N, 4)); FB = lambda s: ImageFont.truetype(B, s)
    def put(i, a): y, x = divmod(i, 4); at[y*c:(y+1)*c, x*c:(x+1)*c] = a
    def draw(f, fg, bg=None, wear=.9, seed=1, dirt=.7, q=2):
        im = Image.new('RGB', (c*q, c*q), tuple(int(v*255) for v in rgb(bg or '#000000'))); ma = Image.new('L', (c*q, c*q), 255 if bg else 0); D, M = ImageDraw.Draw(im), ImageDraw.Draw(ma); T = lambda h: tuple(int(v*255) for v in rgb(h))
        class K:
            def line(s, p, col=fg, w=6): D.line([v*q for v in p], fill=T(col), width=w*q); M.line([v*q for v in p], fill=255, width=w*q)
            def ring(s, x, y, r, w=6, col=fg): b = [(x-r)*q, (y-r)*q, (x+r)*q, (y+r)*q]; D.ellipse(b, outline=T(col), width=w*q); M.ellipse(b, outline=255, width=w*q)
            def disc(s, x, y, r, col=fg): b = [(x-r)*q, (y-r)*q, (x+r)*q, (y+r)*q]; D.ellipse(b, fill=T(col)); M.ellipse(b, fill=255)
            def arc(s, x, y, r, a, b, w=6, col=fg): bb = [(x-r)*q, (y-r)*q, (x+r)*q, (y+r)*q]; D.arc(bb, a, b, fill=T(col), width=w*q); M.arc(bb, a, b, fill=255, width=w*q)
            def rect(s, x0, y0, x1, y1, col=fg, w=0): b = [x0*q, y0*q, x1*q, y1*q]; (D.rectangle(b, outline=T(col), width=w*q), M.rectangle(b, outline=255, width=w*q)) if w else (D.rectangle(b, fill=T(col)), M.rectangle(b, fill=255))
            def poly(s, P, col=fg): P = [(x*q, y*q) for x, y in P]; D.polygon(P, fill=T(col)); M.polygon(P, fill=255)
            def text(s, t, x, y, z, col=fg): f = FB(z*q); w = D.textlength(t, font=f); D.text((x*q-w/2, y*q), t, font=f, fill=T(col)); M.text((x*q-w/2, y*q), t, font=f, fill=255)
        f(K()); a = np.asarray(im.resize((c, c), Image.LANCZOS))/255.; al = np.asarray(ma.resize((c, c), Image.LANCZOS))/255.; w = ss(wear, wear+.5, fbm(c, 1.5, seed+400)); g = pat(c, 2, seed+420, .3, 1.5); return np.concatenate([lerp(a, a*.35, g*dirt), (al*(1-w))[..., None]], -1)
    def emblem(k): # a listening ear reduced to rings: one wave leaves, two come back
        k.disc(256, 256, 246, '#2c3330'); k.ring(256, 256, 244, 9); k.ring(256, 256, 176, 5); k.disc(256, 256, 34)
        for i, r in enumerate((66, 98, 130)): k.arc(256, 256, r, -62, 62, 11); k.arc(256, 256, r, 118, 242, 11 if i < 2 else 5)
        k.rect(247, 80, 265, 210); k.rect(247, 302, 265, 432)
        for i, ch in enumerate('ORPHEUS RESEARCH'): pass
        k.text('ORPHEUS', 256, 28, 46); k.text('SITE NINE', 256, 440, 40)
    def fmap(k):
        k.rect(12, 12, 500, 500, w=6); k.text('SITE 9 · LEVEL B', 256, 26, 34); 
        for x0, y0, x1, y1 in ((60, 100, 200, 170), (60, 190, 110, 380), (130, 210, 230, 330), (250, 190, 320, 280), (250, 300, 300, 390), (60, 400, 300, 470), (230, 100, 330, 170), (350, 90, 460, 200), (360, 230, 450, 330), (320, 400, 410, 470)): k.rect(x0, y0, x1, y1, w=5)
        k.disc(290, 135, 11, '#b32a1c'); k.text('YOU ARE HERE', 256, 356+122, 1)
    def panel(k):
        k.rect(0, 0, 512, 512, '#2f3532'); r = np.random.default_rng(9); k.rect(24, 24, 300, 190, '#0d1a17'); k.line([34, 120, 90, 118, 110, 60, 130, 160, 150, 100, 290, 104], '#5fd1a8', 4)
        for i in range(4): k.disc(345+(i % 2)*92, 66+(i//2)*88, 34, '#c9c4b1'); k.line([345+(i % 2)*92, 66+(i//2)*88, 345+(i % 2)*92+20, 48+(i//2)*88], '#8c2016', 5)
        for i in range(40): x, y = 34+(i % 10)*46, 226+(i//10)*46; k.rect(x, y, x+30, y+30, ('#8f8a78', '#6d1c13', '#8f8a78', '#a3801f', '#3c4541', '#8f8a78')[r.integers(6)])
        for i in range(3): k.rect(34+i*150, 424, 160+i*150, 486, '#171b19'); k.rect(44+i*150, 448, 150+i*150, 456, '#a9a48f'); k.rect(60+i*150+20*i, 432, 76+i*150+20*i, 476, '#a9a48f')
    def poster(k): k.rect(20, 10, 492, 500, '#7f7b66'); k.rect(40, 30, 472, 300, '#26433f'); k.ring(256, 170, 100, 10, '#c5bf9f'); k.ring(256, 170, 60, 10, '#c5bf9f'); k.disc(256, 170, 20, '#b3402a'); k.text('SPEAK ONLY', 256, 322, 56, '#1b1a15'); k.text('WHEN SEEN', 256, 384, 56, '#1b1a15'); k.text('SITE 9 SAFETY OFFICE', 256, 456, 24, '#1b1a15')
    put(0, draw(emblem, '#c9c2a2', None, 1.5, 1, .5)); put(1, draw(lambda k: k.text('B2', 256, 80, 300), '#c3bfae', None, .55, 2)); put(5, draw(lambda k: (k.rect(12, 12, 500, 500, w=14), k.text('RESTRICTED', 256, 110, 66), k.text('AREA', 256, 190, 110), k.text('LETHAL FORCE NOT REQUIRED', 256, 356, 26), k.text('IT ALREADY LISTENS', 256, 396, 30)), '#d8d2bd', '#7d1c13', 1.3, 5)); put(4, draw(lambda k: (k.poly([(256, 40), (484, 440), (28, 440)], '#c4931d'), k.poly([(256, 96), (436, 414), (76, 414)], '#17150f'), k.poly([(256, 118), (418, 404), (94, 404)], '#c4931d'), k.rect(240, 200, 272, 320, '#17150f'), k.disc(256, 356, 20, '#17150f')), '#c4931d', None, 1.2, 4))
    put(6, draw(fmap, '#1c2b2c', '#a7a38d', 1.8, 6, .5)); put(7, draw(lambda k: (k.ring(256, 256, 244, 22), k.rect(150, 130, 196, 382), k.rect(316, 130, 362, 382), k.rect(190, 233, 320, 279)), '#c9c6b4', None, .75, 7, .5)); put(8, draw(lambda k: (k.rect(10, 150, 502, 362, '#1f4a3c'), k.rect(20, 160, 492, 352, w=5), k.text('LOBBY', 200, 200, 84), k.poly([(400, 200), (470, 256), (400, 312)]), k.rect(350, 240, 410, 272)), '#d3cfb8', None, 1.5, 8)); put(9, draw(panel, '#a9a48f', None, 2.2, 9, .55)); put(10, draw(poster, '#7f7b66', None, 1.25, 10, .6))
    put(11, draw(lambda k: (k.rect(8, 130, 504, 382, '#b08a22'), k.rect(20, 142, 492, 370, '#17150f', 8), k.text('CONTAINMENT', 256, 176, 50, '#17150f'), k.text('CELLS 1-6', 256, 246, 50, '#17150f'), k.text('NO SPEECH BEYOND THIS LINE', 256, 320, 24, '#17150f')), '#b08a22', None, 1.3, 11)); put(12, draw(lambda k: (k.ring(256, 256, 236, 16), k.text('GATE', 256, 130, 96), k.text('01', 256, 230, 160)), '#c9c6b4', None, .8, 12))
    # hand: palm, four dragged fingers, thumb
    yy, xx = np.mgrid[0:c, 0:c].astype(float); nn = fbm(c, 1.4, 431); m = 1-np.hypot((xx-250)/72, (yy-250)/80)
    for i, (x, l, a) in enumerate(((196, 112, -.16), (236, 134, -.04), (278, 124, .08), (316, 96, .22), (150, 74, -.95))):
        for t in np.linspace(0, 1, 26): px, py = (x+math.sin(a)*l*t, (190 if i < 4 else 262)-math.cos(a)*l*t); m = np.maximum(m, .55-np.hypot(xx-px, yy-py)/(38-8*t)+.18)
    for i, x in enumerate((205, 243, 281, 318)): m = np.maximum(m, (.42-abs(xx-x-6*np.sin(yy/40))/34)-1.4*(1-ss(300, 340, yy)*ss(500, 360, yy)))
    al = ss(.0, .16, m+.16*nn-.02)*ss(-.12, .02, m)*(1-.6*ss(.4, 1.3, nn)); put(2, np.concatenate([lerp(rgb('#2a0402'), rgb('#5a0a07'), pat(c, 1.5, 432)), al[..., None]*.95], -1))
    # cracked glass: radial lines joined by rings
    im = Image.new('L', (c*2, c*2), 0); d = ImageDraw.Draw(im); g = np.random.default_rng(11); cx, cy = 520, 480; R = []
    for i in range(19):
        a = i/19*6.283+g.normal(0, .1); p = [(cx, cy)]
        for r in range(40, 760, 60): a += g.normal(0, .06); p.append((cx+math.cos(a)*r, cy+math.sin(a)*r))
        d.line(p, fill=235, width=4); R.append(p)
    for k in (1, 2, 3, 5, 7, 9):
        for i in range(19):
            if g.random() < .72-.05*k: d.line([R[i][k], R[(i+1) % 19][k]], fill=170, width=3)
    d.ellipse([cx-26, cy-26, cx+26, cy+26], fill=255); al = np.asarray(im.resize((c, c), Image.LANCZOS))/255.; edge = ss(256, 190, np.maximum(abs(xx-256), abs(yy-256))); put(3, np.concatenate([np.full((c, c, 3), .62), (al*.8*edge)[..., None]], -1))
    # ground crack, cobweb, rust run
    ck = cracks(c, 5, 441, 2.4, 40); ed = ss(250, 170, np.hypot(xx-256, yy-256)+fbm(c, 1.8, 442)*20); put(13, np.concatenate([np.full((c, c, 3), .012), (ck*ed)[..., None]*.95], -1))
    im = Image.new('L', (c*2, c*2), 0); d = ImageDraw.Draw(im); P = []
    for i in range(10): a = i/9*math.pi/2; L = 940*(.8+.2*g.random()); P.append([(math.cos(a)*L*t, math.sin(a)*L*t) for t in np.linspace(.04, 1, 14)]); d.line([P[-1][0], P[-1][-1]], fill=150, width=2)
    for k in range(1, 13):
        for i in range(9):
            if g.random() < .9: a, b = P[i][k], P[i+1][k]; m = ((a[0]+b[0])/2*.93, (a[1]+b[1])/2*.93); d.line([a, m, b], fill=int(130-5*k), width=2)
    al = np.asarray(im.resize((c, c), Image.LANCZOS))/255.; put(14, np.concatenate([np.full((c, c, 3), .5), (al*.8)[..., None]], -1))
    dr = ss(.35, 1.4, fbm(c, 2.2, 451, 2, 200, ax=1, ay=12))*ss(0, 40, yy)*ss(512, 120, yy)*ss(256, 150, abs(xx-256)); put(15, np.concatenate([lerp(rgb('#3a1a0c'), rgb('#6b3417'), pat(c, 1.4, 452)), dr[..., None]*.85], -1))
    Image.fromarray((np.clip(at, 0, 1)*255).astype(np.uint8), 'RGBA').resize((1536, 1536), Image.LANCZOS).save(f'{OUT}/decals2.webp', quality=84, method=6); print('decals2')
J2 = {k[2:]: v for k, v in list(globals().items()) if k.startswith('e_')}
def run2(k): J2[k]()
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(run2, only or [*J2]))
