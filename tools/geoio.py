"""Compact geometry container: quantised attributes, triangles grouped by material, three.js axes (x, z, -y)."""
import json, numpy as np
sw = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
class Writer:
    def __init__(s, H): s.H = dict(H, parts=[]); s.buf = bytearray()
    def put(s, a):
        while len(s.buf) % 4: s.buf.append(0)
        o = len(s.buf); s.buf.extend(np.ascontiguousarray(a).tobytes()); return [o, int(np.size(a))]
    def part(s, kind, v, n, uv, f, m, lmuv=None, c0=None, c1=None, swap=True, **extra):
        S = sw if swap else (lambda q: q); v = S(np.asarray(v, float)); n = S(np.asarray(n, float)); m = np.asarray(m); f = np.asarray(f); lo, hi = v.min(0), v.max(0); sz = np.maximum(hi-lo, 1e-6); us = max(1e-3, float(np.abs(uv).max())); names = sorted(set(m.tolist())); ix = {q: i for i, q in enumerate(names)}
        o = np.argsort(np.array([ix[x] for x in m.tolist()]), kind='stable'); f = f[o]; m = m[o]; g = []; st = 0
        for q in names: c = int((m == q).sum()); g.append([str(q), st*3, c*3]); st += c
        d = dict(kind=kind, lo=lo.round(5).tolist(), size=sz.round(5).tolist(), uvs=us, groups=g, n=len(v), **extra); four = lambda a: np.concatenate([a, np.zeros((len(a), 1), a.dtype)], 1)
        d['pos'] = s.put(four(np.round((v-lo)/sz*65535).astype(np.uint16))); d['nrm'] = s.put(four(np.round(n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-9)*127).astype(np.int8))); d['uv'] = s.put(np.round(np.asarray(uv)/us*32767).astype(np.int16)); d['idx'] = s.put(f.astype(np.uint32))
        if lmuv is not None: d['lm'] = s.put(np.round(lmuv*65535).astype(np.uint16))
        one = lambda c: np.concatenate([c, np.full((len(v), 1), 255, np.uint8)], 1)
        if c0 is not None: d['c0'] = s.put(one(c0)); d['c1'] = s.put(one(c1))
        s.H['parts'].append(d); return d
    def save(s, path): open(path+'.bin', 'wb').write(s.buf); json.dump(s.H, open(path+'.json', 'w'), separators=(',', ':'))
