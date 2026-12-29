"""Synthesises music stems, ambiences and effects from scratch. usage: sound.py <out dir> [music|amb|sfx]"""
import sys, json, subprocess, numpy as np, os
from scipy import signal as sg
OUT = sys.argv[1]; WHAT = sys.argv[2:] or ['music', 'amb', 'sfx']; SR = 44100; R = np.random.default_rng(9); os.makedirs(f'{OUT}/snd', exist_ok=True)
T = lambda d: np.arange(int(d*SR))/SR
def bp(x, lo, hi, o=2): return sg.sosfilt(sg.butter(o, [lo/(SR/2), min(hi, SR/2-100)/(SR/2)], 'band', output='sos'), x)
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f/(SR/2), output='sos'), x)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f/(SR/2), 'high', output='sos'), x)
def nz(d): return R.standard_normal(int(d*SR))
def env(d, a, r, p=2): t = T(d); return np.minimum(1, t/max(a, 1e-4))*np.maximum(0, 1-np.maximum(0, t-(d-r))/r)**p
def ex(d, k, a=.002): t = T(d); return np.minimum(1, t/a)*np.exp(-t*k)
def verb(x, rt=1.8, wet=.35, lpf=4500, pre=.012): n = int(rt*1.2*SR); ir = lp(R.standard_normal(n), lpf)*np.exp(-6.9*np.arange(n)/SR/rt); ir /= np.sqrt((ir**2).sum()); y = sg.fftconvolve(np.concatenate([np.zeros(int(pre*SR)), x]), ir); o = np.zeros(len(y)); o[:len(x)] = x; return o*(1-wet)+y*wet
def norm(x, p=.8): return x/(np.abs(x).max()+1e-9)*p
def reson(x, fs, q=40): return sum(sg.sosfilt(sg.butter(1, [f*(1-1/q)/(SR/2), f*(1+1/q)/(SR/2)], 'band', output='sos'), x)*a for f, a in fs)
def sweep(f0, f1, d, k=1): t = T(d); f = f0+(f1-f0)*(t/d)**k; return np.sin(2*np.pi*np.cumsum(f)/SR)
def mp3(x, name, br, pad=0): 
    x = np.atleast_2d(x); ch = x.shape[0]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libmp3lame', '-b:a', br, f'{OUT}/snd/{name}.mp3'], input=x.T.astype(np.float32).tobytes(), check=True)
LOOPS = {}
def loop(x, name, br='80k', p=.7): # x is periodic already: append a little of its own start so any encoder delay stays inside the material
    x = np.atleast_2d(x); x = x/np.abs(x).max()*p; e = int(.5*SR); mp3(np.concatenate([x, x[:, :e]], 1), name, br); LOOPS[name] = round(x.shape[1]/SR, 5); print(name, LOOPS[name], flush=True)
def wrap(L, ev): # mix one-shots into a circular buffer
    n = int(L*SR); o = np.zeros((2, n))
    for t, x, g, pan in ev: i = (int(t*SR)+np.arange(len(x))) % n; np.add.at(o[0], i, x*g*np.cos(pan*np.pi/2)); np.add.at(o[1], i, x*g*np.sin(pan*np.pi/2))
    return o
def tex(L, lo, hi, beta=0): n = int(L*SR); f = np.fft.rfftfreq(n, 1/SR); m = ((f > lo) & (f < hi))*np.maximum(f, 1)**(-beta/2); ph = R.random(len(f))*2*np.pi; x = np.fft.irfft(m*np.exp(1j*ph), n); return x/x.std()
def lfo(L, k, lo=0, hi=1, ph=0): return lo+(hi-lo)*(.5+.5*np.sin(2*np.pi*k*T(L)/L+ph))
hz = lambda m: 440*2**((m-69)/12)
def tone(L, f, parts, vib=0): f = round(f*L)/L; t = T(L); v = vib*np.sin(2*np.pi*round(5.1*L)/L*t+R.random()*6); return sum(a*np.sin(2*np.pi*f*h*t+v*h+R.random()*6.28) for h, a in parts)
def strings(L, notes, cut=1800, tr=0): # detuned bowed cluster
    o = np.zeros((2, int(L*SR)))
    for m in notes:
        for k in range(4):
            f = hz(m)*2**(R.uniform(-.12, .12)/12); x = tone(L, f, [(h, 1/h**1.25) for h in range(1, 14) if f*h < cut*2.2], .25)*lfo(L, R.integers(1, 5), .35, 1, R.random()*6)
            if tr: x *= .6+.4*np.sign(np.sin(2*np.pi*round(tr*L)/L*T(L)))*lfo(L, 3, .4, 1)
            p = R.random(); o[0] += x*np.cos(p*1.57); o[1] += x*np.sin(p*1.57)
    F = np.fft.rfft(o); fr = np.fft.rfftfreq(o.shape[1], 1/SR); return np.fft.irfft(F/(1+(fr/cut)**4), o.shape[1])
def piano(m, d=5, soft=1): f = hz(m); t = T(d); x = sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*t)*np.exp(-t*(.7+.42*h))/h**(1.1+soft) for h in range(1, 10)); return verb(x*np.minimum(1, t/.004)+lp(nz(d), 900)*np.exp(-t*60)*.1, 3.5, .5, 3000)
def boom(d=2.4, f=52): t = T(d); return np.tanh(np.sin(2*np.pi*np.cumsum(f*(.55+.9*np.exp(-t*16)))/SR)*np.exp(-t*2.4)*2.2)+lp(nz(d), 220)*np.exp(-t*9)*.6
def clank(d=1.6): x = nz(.02); x = np.concatenate([x*np.exp(-T(.02)*150), np.zeros(int((d-.02)*SR))]); fs = R.uniform(180, 3400, 9); return norm(reson(x, [(f, 1/(1+f/900)) for f in fs], 160))
if 'music' in WHAT:
    L = 32.; ev = [(t, piano(m, 6), .5, p) for t, m, p in ((1, 45, .4), (4.5, 52, .6), (9, 51, .5), (15.5, 45, .45), (18, 57, .6), (24, 50, .4), (26.5, 51, .6))]; dr = tone(L, 41.2, [(1, 1), (2, .35), (3, .12)])*lfo(L, 2, .5, 1)+tone(L, 61.9, [(1, .5), (2, .2)])*lfo(L, 3, .2, 1, 1); a = np.stack([dr+tex(L, 60, 420, 2)*.22*lfo(L, 1, .3, 1), dr+tex(L, 60, 420, 2)*.22*lfo(L, 1, .3, 1, 2)]); loop(a*.5+wrap(L, ev), 'm_explore', '96k')
    L = 24.; s = strings(L, (57, 58, 63, 64), 1500); rv = [(t, verb(piano(m, 4))[::-1][:int(6*SR)], .35, p) for t, m, p in ((2, 70, .2), (11, 69, .8), (17, 75, .5))]; pu = [(k*1.5, lp(boom(1.2, 44), 160), .5*(1 if k % 2 else .7), .5) for k in range(16)]; loop(s/np.abs(s).max()*.55+wrap(L, rv+pu)*.55, 'm_suspicion', '96k')
    L = 19.2; b = .6; s = strings(L, (45, 46, 52, 57, 58), 2600, 6.666); ev = [(k*b, boom(1.1, 58), .8 if k % 4 == 0 else .45, .5) for k in range(32)]+[(k*b*4+b*2.5, verb(clank(), 2, .4), .35, R.random()) for k in range(8)]; loop(s/np.abs(s).max()*.6+wrap(L, ev)*.5, 'm_danger', '96k')
    L = 14.4; b = .3; pat = [1, 0, .5, .4, .9, 0, .6, .3, 1, .4, 0, .7, .9, .5, .6, .8]; ev = []
    for k in range(48):
        g = pat[k % 16]
        if g: ev.append((k*b, boom(.7, 66 if k % 3 else 54), g*.9, .5)); ev.append((k*b, hp(nz(.12), 2500)*ex(.12, 45), g*.25, .3+.4*(k % 2)))
        if k % 12 == 7: ev.append((k*b, verb(clank(1.2), 1.5, .3), .7, R.random()))
    s = strings(L, (69, 70, 75, 76), 4200, 13.333); d = np.tanh(3*tone(L, 55, [(h, 1/h) for h in range(1, 9)]))*lfo(L, 12, .3, 1); loop(s/np.abs(s).max()*.45+np.stack([d, d])*.12+wrap(L, ev)*.55, 'm_hunt', '112k')
    L = 20.; n = int(L*SR); o = np.zeros((2, n))
    for k in range(11): f = R.uniform(190, 1900); x = tone(L, f, [(1, 1), (1.003, .8)])*lfo(L, int(R.integers(1, 9)), 0, 1, R.random()*6)**3; p = lfo(L, int(R.integers(1, 7)), 0, 1, R.random()*6); o += np.stack([x*np.cos(p*1.57), x*np.sin(p*1.57)])/(1+f/700)
    o += np.stack([tex(L, 200, 3000, 1)*lfo(L, 5, 0, 1)**4, tex(L, 200, 3000, 1)*lfo(L, 5, 0, 1, 3)**4])*.6; loop(o/np.abs(o).max()*.7+wrap(L, [(t, verb(piano(m, 3, .4), 4, .7)[::(1 if t > 9 else -1)], .5, p) for t, m, p in ((3, 83, .1), (8, 82, .9), (13.7, 89, .3), (17.1, 76, .7))]), 'm_break', '96k')
    L = 16.; b = .25; ev = [(k*b, boom(.5, 70 if k % 4 else 50), (1, .35, .55, .4)[k % 4], .5) for k in range(64)]+[(k*b, hp(nz(.07), 5000)*ex(.07, 70), .22, .25+.5*(k % 2)) for k in range(64)]+[(4*k, verb(clank(1), 2, .4), .5, .5) for k in range(4)]; ch = np.zeros((2, int(L*SR)))
    for i, nt in enumerate(((45, 52, 57, 60), (43, 50, 58, 62), (41, 48, 56, 60), (44, 52, 59, 64))): w = np.clip(1.2-np.abs(((T(L)/4-i-.5+2) % 4)-2)*2, 0, 1); ch += strings(L, nt, 3000, 4)*np.minimum(1, w*2)
    loop(ch/np.abs(ch).max()*.55+wrap(L, ev)*.5, 'm_escape', '112k')
if 'amb' in WHAT:
    st = lambda f: np.stack([f(), f()]); L = 22.; hum = lambda f, a=1: tone(L, f, [(1, a), (2, a*.5), (3, a*.3), (5, a*.12)])
    drip = lambda: (lambda f: verb(sweep(f, f*1.9, .05)*ex(.05, 60), 2.4, .6, 5000))(R.uniform(700, 1600)); knock = lambda: verb(lp(clank(1.4), 1400), 3.5, .75, 1800); creak = lambda: verb(norm(reson(nz(.9)*(R.random(int(.9*SR)) > .994)*env(.9, .3, .4), [(f, 1) for f in R.uniform(250, 1500, 5)], 50)), 3, .6, 2200)
    far = lambda: verb(lp(boom(1.8, 38), 120), 4, .8, 300)
    E = lambda n, f, g: [(R.uniform(0, L), f(), g*R.uniform(.4, 1), R.random()) for _ in range(n)]
    loop(st(lambda: tex(L, 30, 260, 2.4))*.5*lfo(L, 2, .6, 1)+hum(60, .10)+wrap(L, E(4, far, .9)+E(3, knock, .5)+E(3, creak, .4)), 'a_station', '64k', .5)
    loop(st(lambda: tex(L, 40, 200, 2))*.22+hum(120, .10)*lfo(L, 7, .6, 1)+st(lambda: tex(L, 6000, 9000))*.012+wrap(L, E(2, creak, .35)+E(2, far, .4)+E(4, drip, .15)), 'a_medical', '64k', .4)
    loop(st(lambda: tex(L, 30, 160, 2))*.3+st(lambda: tex(L, 300, 1200, 2))*.03*lfo(L, 3, .2, 1)+wrap(L, E(6, creak, .4)+E(2, knock, .3)), 'a_archive', '64k', .4)
    loop(st(lambda: tex(L, 2200, 7000, 1))*.06*lfo(L, 2, .1, 1)**2+st(lambda: tex(L, 40, 180, 2))*.4+hum(50, .12)+wrap(L, E(7, knock, .5)+E(5, drip, .3)+E(3, creak, .4)), 'a_pipes', '64k', .5)
    loop(st(lambda: tex(L, 200, 1500, 2.4))*.22*lfo(L, 4, .5, 1)+st(lambda: tex(L, 30, 110, 1))*.25+wrap(L, E(34, drip, .4)+E(3, knock, .35)+E(3, far, .7)), 'a_flooded', '64k', .5)
    loop(st(lambda: tex(L, 25, 140, 1.4))*.55*lfo(L, 11, .55, 1)+hum(55, .22)+hum(82.5, .10)*lfo(L, 3)+wrap(L, E(4, far, .9)+E(4, creak, .3)), 'a_core', '64k', .55)
    x = (tone(L, 440, [(1, 1), (3, .3)])+tone(L, 554, [(1, .8), (3, .2)]))*(np.sin(2*np.pi*round(.5*L)/L*T(L)) > 0); loop(lp(x, 1500)+np.roll(lp(x, 900), int(.18*SR))*.6, 'a_alarm', '48k', .4)
    x = tone(L, 98, [(h, 1/h) for h in range(1, 12)])*.4+tone(L, 49, [(1, 1), (2, .6)])+tex(L, 100, 2500, 1.5)*.25; loop(x*lfo(L, 44, .8, 1), 'a_generator', '56k', .5)
if 'sfx' in WHAT:
    S = {}
    def step(kind):
        t = .34; h, k = R.uniform(.85, 1.15), nz(t)
        if kind == 'tile': x = lp(k, 420*h)*ex(t, 38)*1.4+bp(k, 1300, 4200)*ex(t, 75)*.35+np.roll(bp(nz(t), 900, 3000)*ex(t, 60), int(.045*SR))*.22
        if kind == 'metal': x = lp(k, 350*h)*ex(t, 30)+reson(k*ex(t, 90), [(f*h, 1) for f in (310, 720, 1180, 2100)], 60)*2.6
        if kind == 'water': x = bp(k, 350, 2600)*env(t, .03, .28)*.9*(1+.7*np.sin(2*np.pi*R.uniform(20, 34)*T(t)))+sum(np.pad(sweep(f, f*1.7, .04)*ex(.04, 50), (int(o*SR), 0))[:int(t*SR)]*.3 if False else np.concatenate([np.zeros(int(o*SR)), sweep(f, f*1.7, .04)*ex(.04, 50), np.zeros(int(t*SR))])[:int(t*SR)]*.35 for f, o in ((500*h, .06), (820*h, .11), (640, .17)))
        if kind == 'debris': x = lp(k, 500)*ex(t, 35)+hp(k, 2600)*(R.random(len(k)) > .93)*ex(t, 16)*1.6
        return norm(x, .6)
    for kd in ('tile', 'metal', 'water', 'debris'):
        for i in range(4): S[f'step_{kd}{i}'] = step(kd)
    rail = lambda d, up: bp(nz(d), 180, 1400)*env(d, .08, .2)*(.6+.4*np.sin(2*np.pi*(13 if up else 11)*T(d)))+reson(nz(d)*env(d, .1, .2), [(430, 1), (870, .6), (1330, .4)], 70)*1.2
    S['door_open'] = norm(verb(np.concatenate([norm(clank(.3), .5)[:int(.12*SR)], rail(.75, 1), boom(.4, 70)*.5]), 1.4, .3)); S['door_close'] = norm(verb(np.concatenate([rail(.6, 0), boom(.6, 60)+clank(.6)*.5]), 1.8, .35)); S['door_locked'] = norm(np.concatenate([clank(.16), clank(.22)*.7]), .5)
    S['click'] = norm(np.concatenate([hp(nz(.012), 2000)*ex(.012, 300), np.zeros(int(.03*SR)), hp(nz(.02), 1500)*ex(.02, 260)*.6]), .4); S['pickup'] = norm(bp(nz(.22), 500, 3500)*env(.22, .04, .16)*.5+np.concatenate([np.zeros(int(.08*SR)), clank(.14)*.4]), .45); S['paper'] = norm(hp(nz(.5), 1800)*env(.5, .1, .35)*(.3+.7*np.abs(lp(nz(.5), 24)*9)), .35)
    S['fuse'] = norm(verb(np.concatenate([clank(.12)*.6, reson(nz(.35)*ex(.35, 7), [(100, 1), (200, .8), (1200, .3)], 20)*3+hp(nz(.35), 3500)*(R.random(int(.35*SR)) > .97)*2*ex(.35, 9)]), 1.2, .25), .7)
    t = T(6); S['gen_start'] = norm(verb(np.sin(2*np.pi*np.cumsum(18+86*(1-np.exp(-t*.7)))/SR)*np.minimum(1, t)*.8+sum(np.sin(2*np.pi*np.cumsum((18+86*(1-np.exp(-t*.7)))*h)/SR)/h for h in (2, 3, 5, 7))*np.minimum(1, t/2)*.35+bp(nz(6), 200, 2500)*np.minimum(1, t/4)*.2, 2, .3)*np.concatenate([np.ones(int(4.6*SR)), np.linspace(1, 0, len(verb(np.zeros(int(6*SR)), 2, .3))-int(4.6*SR))]), .8)
    S['lever'] = norm(verb(np.concatenate([rail(.18, 1)*.5, clank(.7)+boom(.7, 80)*.6]), 1.5, .3)); S['valve'] = norm(reson(nz(1.1)*env(1.1, .1, .3)*(.5+.5*np.sin(2*np.pi*3.2*T(1.1))), [(f, 1) for f in (720, 1130, 1660, 2350)], 90)+bp(nz(1.1), 2500, 7000)*env(1.1, .7, .3)*.02, .4)
    S['ping'] = norm(verb(sweep(1250, 1180, .12)*ex(.12, 24), 1.2, .45), .35); S['real'] = norm(np.concatenate([np.sin(2*np.pi*880*T(.09))*env(.09, .01, .05), np.sin(2*np.pi*1320*T(.2))*env(.2, .01, .17)]), .32); S['false'] = norm(sum(np.sign(np.sin(2*np.pi*f*T(.55))) for f in (147, 156, 211))*env(.55, .01, .2)*(np.sin(2*np.pi*14*T(.55)) > -.3), .36)
    S['heart'] = norm(np.concatenate([lp(boom(.3, 48), 130), lp(boom(.5, 42), 110)*.7]), .8); br = lambda d, lo, hi, a: bp(nz(d), lo, hi)*np.sin(np.pi*T(d)/d)**a
    S['breath'] = norm(np.concatenate([br(1.1, 500, 1900, 1.5)*.7, np.zeros(int(.25*SR)), br(1.4, 300, 1300, 1.3)]), .25); S['pant'] = norm(np.concatenate([br(.42, 700, 2800, 1.2), br(.5, 400, 1700, 1.1)]*2), .32); S['breath_rev'] = S['breath'][::-1].copy()
    S['static'] = norm(bp(nz(.9), 700, 5200)*env(.9, .02, .3)*(.4+.6*(lp(nz(.9), 40)*14 > 0)), .28); S['radio_on'] = norm(np.concatenate([sweep(900, 1500, .05), bp(nz(.16), 900, 4200)*ex(.16, 18)]), .25)
    vo = lambda d, f0, f1, forms, rough=.3: (lambda ph: sum(reson(sg.sawtooth(ph*2*np.pi)+R.standard_normal(len(ph))*rough, [(f, a)], q) for f, a, q in forms))(np.cumsum(np.interp(T(d)/d, np.linspace(0, 1, len(f0 if hasattr(f0, "__len__") else [0, 1])), f0 if hasattr(f0, '__len__') else [f0, f1])*(1+.03*lp(R.standard_normal(int(d*SR)), 18)*12))/SR)
    d = 1.9; S['caller_scream'] = norm(verb(np.tanh(4*norm(vo(d, [260, 720, 880, 540, 300], 0, ((820, 1, 5), (1500, .9, 7), (2900, .8, 9)), .9)*env(d, .03, .7)))+np.tanh(3*norm(vo(d, [131, 366, 432, 260, 140], 0, ((700, 1, 5), (1200, .8, 6)), .6)*env(d, .06, .8)))*.6, 2.4, .35, 6000), .85)
    d = 3.; S['caller_moan'] = norm(verb(vo(d, [118, 140, 126, 96], 0, ((480, 1, 5), (860, .6, 7), (2400, .15, 9)), .15)*env(d, .9, 1.2), 3.6, .65, 2600), .5); S['caller_hum'] = norm(verb(vo(4., [196, 196, 233, 220, 196, 165, 165], 0, ((300, 1, 4), (900, .25, 7)), .08)*env(4., .5, .9), 3.4, .6, 2200), .35)
    ck = lambda: np.concatenate([reson(nz(.03)*ex(.03, 200), [(R.uniform(1400, 2600), 1), (R.uniform(3000, 5200), .7)], 14)]); g = [np.concatenate([ck(), np.zeros(int(x*SR))]) for x in np.concatenate([np.linspace(.12, .02, 16), np.linspace(.02, .09, 7)])]; S['listener_click'] = norm(verb(np.concatenate(g), 1.6, .3, 6000), .55)
    d = 1.5; S['listener_growl'] = norm(verb(vo(d, [54, 71, 48], 0, ((240, 1, 3), (620, .7, 5), (1700, .35, 7)), .8)*env(d, .15, .5)*(.55+.45*np.sin(2*np.pi*27*T(d))), 1.5, .25), .7); S['listener_scream'] = norm(verb(np.tanh(4*norm(vo(1.6, [420, 1100, 1450, 900], 0, ((1700, 1, 6), (3300, 1, 8), (5200, .5, 9)), 1.2)*env(1.6, .02, .5)))+reson(nz(1.6)*env(1.6, .02, .4), [(90, 3)], 4), 2, .3, 8000), .8)
    d = 5.; S['architect'] = norm(verb(np.tanh(2.4*norm(vo(d, [32, 41, 36, 24], 0, ((90, 1.4, 3), (210, 1, 4), (430, .5, 6)), .5)))*env(d, 1.2, 1.6)+lp(nz(d), 90)*env(d, 1, 2)*.8, 4, .5, 900), .85)
    S['sting'] = norm(verb(sum(sg.sawtooth(2*np.pi*hz(m)*T(1.4)*(1+.002*np.sin(40*T(1.4)))) for m in (71, 72, 77, 78, 83))*ex(1.4, 2.4, .01)*.2+boom(1.4, 46), 3, .4), .7); S['whoosh'] = norm(bp(nz(1.2), 120, 900)*np.sin(np.pi*T(1.2)/1.2)**3, .5); S['lights_out'] = norm(verb(boom(1.6, 40)+hp(nz(1.6), 3000)*(R.random(int(1.6*SR)) > .996)*ex(1.6, 4)*4+reson(nz(1.6)*ex(1.6, 3), [(100, 2), (200, 1)], 30), 3, .4), .8)
    S['spark'] = norm(hp(nz(.5), 2500)*(R.random(int(.5*SR)) > .985)*ex(.5, 5)*3+reson(nz(.5)*ex(.5, 10), [(100, 1), (300, .6)], 20), .4); S['splash'] = norm(verb(bp(nz(.8), 250, 3200)*ex(.8, 6, .02), 1.4, .25), .6); S['bolt'] = norm(verb(np.concatenate([clank(.16), clank(.12)*.6, clank(.1)*.4, clank(.5)*.3]), 1.8, .3), .6); S['hit'] = norm(boom(.5, 74)+bp(nz(.5), 300, 2000)*ex(.5, 22)*.7, .8); S['flare'] = norm(hp(nz(2.4), 1500)*env(2.4, .05, 1)*(.7+.3*lp(nz(2.4), 30)*8), .3)
    S['train_doors'] = norm(verb(np.concatenate([np.sin(2*np.pi*740*T(.22))*env(.22, .01, .1), np.sin(2*np.pi*587*T(.4))*env(.4, .01, .3), rail(1.0, 1)*.6, boom(.5, 60)*.6]), 1.6, .3), .6); d = 7.; tr = lp(nz(d), 260)*1.2+sum(np.sin(2*np.pi*np.cumsum(30+T(d)*13)*h/SR)/h for h in (1, 2, 3, 4))*.3; S['train_go'] = norm(verb(tr*env(d, 2, 1.5)+bp(nz(d), 1000, 4000)*env(d, 3, 2)*.12, 2, .3), .7); S['tick'] = norm(np.sin(2*np.pi*1700*T(.03))*ex(.03, 120), .16); S['confirm'] = norm(np.sin(2*np.pi*220*T(.35))*ex(.35, 9)+np.sin(2*np.pi*331*T(.35))*ex(.35, 11)*.5, .3)
    out, idx, at = [], {}, 0
    for k, x in S.items(): x = np.asarray(x, float); f = min(300, len(x)//4); x[-f:] *= np.linspace(1, 0, f); idx[k] = [round(at/SR, 4), round(len(x)/SR, 4)]; out += [x, np.zeros(int(.1*SR))]; at += len(x)+int(.1*SR)
    mp3(np.concatenate(out), 'sfx', '96k'); json.dump(idx, open(f'{OUT}/snd/sfx.json', 'w')); print('sfx', len(S), round(at/SR), 's')
if LOOPS: p = f'{OUT}/snd/loops.json'; old = json.load(open(p)) if os.path.exists(p) else {}; old.update(LOOPS); json.dump(old, open(p, 'w'))
