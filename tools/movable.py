"""Exports doors, pickups and handheld tools (no baked light). usage: movable.py <out dir>"""
import sys, numpy as np
from sectors import *
from geoio import Writer
s = SECTORS['movable'](); W = Writer(dict(name='movable'))
for k, d in s.dyn.items(): v, n, uv, f, m = d['bag'].arrays(); W.part(k, v, n, uv, f, m)
W.save(f'{sys.argv[1]}/geo/movable'); print('movable', len(W.buf)//1024, 'KB', list(s.dyn))
