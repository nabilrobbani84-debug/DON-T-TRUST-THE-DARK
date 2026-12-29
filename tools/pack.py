"""pack.py : build/geo/*.bin -> web/assets/geo/*.data.json
Hosted pages serve unknown binary types as downloads that public visitors do not get, so geometry ships as base64 text inside JSON (as glTF does)."""
import base64, glob, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
for f in sorted(glob.glob(R + '/build/geo/*.bin')):
    b = open(f, 'rb').read(); n = os.path.basename(f)[:-4]
    with open(f'{R}/web/assets/geo/{n}.data.json', 'w') as o: json.dump({'encoding': 'base64', 'length': len(b), 'data': base64.b64encode(b).decode()}, o, separators=(',', ':'))
    print(n, len(b))
# download sizes, so the loading bar is right whichever areas are fetched first
W = R + '/web/assets'; size = lambda p: os.path.getsize(p) if os.path.exists(p) else 0
sector = {os.path.basename(f)[:-7]: size(f"{W}/geo/{os.path.basename(f)[:-7]}.data.json")+size(f"{W}/lm/{os.path.basename(f)[:-7]}_0.webp")+size(f"{W}/lm/{os.path.basename(f)[:-7]}_1.webp") for f in glob.glob(W + '/lm/*_0.webp')}
base = sum(size(f'{W}/geo/{n}.data.json') for n in ('chars', 'movable', 'flora'))
json.dump(dict(base=base, sector=sector), open(W + '/geo/index.json', 'w'), separators=(',', ':'))
