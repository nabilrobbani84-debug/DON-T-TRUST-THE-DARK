"""OpenImageDenoise lightmap filter. usage: denoise.py in.npy out.npy
OIDN_LIB: path to libOpenImageDenoise 1.4.3 (PyPI package "oidn"), which still carries the lightmap weights."""
import sys, os, ctypes, numpy as np
a = np.ascontiguousarray(np.load(sys.argv[1]), np.float32); P, S, I, C = ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_char_p
p = os.environ['OIDN_LIB']; ctypes.CDLL(os.path.dirname(p)+'/libtbb.so.12.5', mode=ctypes.RTLD_GLOBAL); L = ctypes.CDLL(p)
for f, r, t in (('oidnNewDevice', P, [I]), ('oidnCommitDevice', None, [P]), ('oidnNewFilter', P, [P, C]), ('oidnSetSharedFilterImage', None, [P, C, P, I, S, S, S, S, S]), ('oidnCommitFilter', None, [P]), ('oidnExecuteFilter', None, [P]), ('oidnGetDeviceError', I, [P, P])): q = getattr(L, f); q.restype = r; q.argtypes = t
d = L.oidnNewDevice(1); L.oidnCommitDevice(d); f = L.oidnNewFilter(d, b'RTLightmap'); o = np.zeros_like(a); h, w = a.shape[:2]
L.oidnSetSharedFilterImage(f, b'color', a.ctypes.data, 3, w, h, 0, 0, 0); L.oidnSetSharedFilterImage(f, b'output', o.ctypes.data, 3, w, h, 0, 0, 0); L.oidnCommitFilter(f); L.oidnExecuteFilter(f)
m = C(); e = L.oidnGetDeviceError(d, ctypes.byref(m))
if e: sys.exit(f'denoiser: {m.value}')
np.save(sys.argv[2], o)
