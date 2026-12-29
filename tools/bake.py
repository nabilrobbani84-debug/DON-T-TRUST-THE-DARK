"""Bakes global illumination for one sector with Cycles and writes geometry + light for the game.
usage: bake.py <sector> <out dir> [--preview file.png x y z tx ty tz fov]  [--size 2048] [--spp 96]"""
import sys, os, json, numpy as np, time
from sectors import *
import bpy
from scipy import ndimage as nd
from PIL import Image
name, OUT = sys.argv[1:3]; A = sys.argv
opt = lambda k, d: int(A[A.index(k)+1]) if k in A else d
GAMMA = 2.5; DEC = ('decals', 'decals2', 'growth')

# --- denoiser: a separate process, because its TBB differs from Blender's
def denoise(img):
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d: np.save(d+'/a.npy', np.ascontiguousarray(img, np.float32)); subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__))+'/denoise.py', d+'/a.npy', d+'/b.npy'], check=True); return np.load(d+'/b.npy')

# --- shelf packing of wall/floor charts into a square atlas
def pack(charts, N):
    lo, hi, best = 1., 400., None
    for _ in range(26):
        k = (lo+hi)/2; pad = 4; q = [(max(4, round(w*k)), max(4, round(h*k))) for w, h in charts]; rot = [w < h for w, h in q]; r = [(h, w) if t else (w, h) for (w, h), t in zip(q, rot)]; order = sorted(range(len(r)), key=lambda i: -r[i][1]); shelves = []; pos = {}; y = pad; ok = all(w+2*pad <= N for w, h in r)
        for i in order:
            w, h = r[i]; s = next((s for s in shelves if s[0]+w+pad <= N and h <= s[2]), None)
            if not s: s = [pad, y, h]; shelves.append(s); y += h+pad
            pos[i] = (s[0], s[1]); s[0] += w+pad
        if ok and y <= N: best = (k, [(*pos[i], *r[i], rot[i]) for i in range(len(r))]); lo = k
        else: hi = k
    return best

def mesh(nm, v, n, f, mats, uv=None):
    v = np.asarray(v, np.float32); f = np.asarray(f, np.int32); me = bpy.data.meshes.new(nm); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    names = sorted(set(mats)); ix = {m: i for i, m in enumerate(names)}; ob = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(ob)
    for m in names: me.materials.append(material(m))
    me.polygons.foreach_set('material_index', np.array([ix[m] for m in mats], np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if uv is not None: l = me.uv_layers.new(name='lm'); l.data.foreach_set('uv', np.asarray(uv, np.float32)[f.ravel()].ravel())
    me.normals_split_custom_set_from_vertices(np.asarray(n, np.float32).tolist()); return ob
CACHE = {}
def material(m):
    if m in CACHE: return CACHE[m]
    M = bpy.data.materials.new(m); M.use_nodes = True; t = M.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial')
    if m.startswith('e_') and PREVIEW: b = t.nodes.new('ShaderNodeEmission'); c = {'warm': (1, .7, .35), 'cyan': (.2, .75, 1), 'white': (.85, .95, 1), 'red': (1, .05, .02), 'green': (.3, 1, .4), 'amber': (1, .5, .15), 'orange': (1, .3, .08)}.get(m[2:-1], (.3, .5, .6)); b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = 5 if m[-1] in '01' else 0
    elif m in ('glass', 'glass_dirty', 'tankwater', 'bluetank', 'greentank', 'fence'): b = t.nodes.new('ShaderNodeMixShader'); d = t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*MATS[m][1], 1); tr = t.nodes.new('ShaderNodeBsdfTransparent'); b.inputs[0].default_value = .15 if m == 'glass' else .3 if m == 'fence' else .5; t.links.new(tr.outputs[0], b.inputs[1]); t.links.new(d.outputs[0], b.inputs[2])
    else: b = t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*(MATS[m][1] if m in MATS else (.3, .3, .3)), 1)
    t.links.new(b.outputs[0], o.inputs[0]); CACHE[m] = M; return M

PREVIEW = '--preview' in A
s = SECTORS[name]()
EXP = float(A[A.index('--exp')+1]) if '--exp' in A else 2.2; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = opt('--threads', 4)
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = next((n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'), None)
if bg: bg.inputs[1].default_value = 0
cy.max_bounces = 6; cy.diffuse_bounces = 5; cy.transparent_max_bounces = 6; cy.sample_clamp_indirect = 8; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_adaptive_sampling = False

N = opt('--size', 2048); k, place = pack(s.charts, N)
av, an, auv, alm, af, am = [], [], [], [], [], []; c = 0
for P, n, uv, ch, q, m in s.quads:
    x, y, w, h, rot = place[ch]; q = np.asarray(q); n = np.broadcast_to(n, (4, 3)); e = .5; r = np.stack([x+e+(q[:, 1] if rot else q[:, 0])*(w-2*e), y+e+(q[:, 0] if rot else q[:, 1])*(h-2*e)], 1)/N
    av.append(P); an.append(n); auv.append(uv); alm.append(r); af += [(c, c+1, c+2), (c, c+2, c+3)]; am += [m, m]; c += 4
av, an, auv, alm, af, am = np.concatenate(av), np.concatenate(an), np.concatenate(auv), np.concatenate(alm), np.array(af), np.array(am)
pv, pn, puv, pf, pm = s.props.arrays(); pn = pn/np.linalg.norm(pn, axis=1, keepdims=True)
arch = mesh('arch', av, an, af, am, alm); keep = np.array([not (m.startswith('e_') or m in DEC) for m in pm]); props = mesh('props', pv, pn, pf[keep], pm[keep])
if s.occ: # trees are drawn as instances, so the bake sees a cone in their place
    ov, of = [], []; th = np.arange(8)/8*2*np.pi
    for x, y, r, z0, z1 in s.occ: o = len(ov); ov += [(x+r*math.cos(t), y+r*math.sin(t), z0) for t in th]+[(x, y, z1)]; of += [(o+i, o+(i+1) % 8, o+8) for i in range(8)]
    mesh('occ', ov, np.tile([0, 0, 1.], (len(ov), 1)), of, ['needles']*len(of))
def sky(on): bg.inputs[0].default_value = (*(s.sky or (0, 0, 0)), 1); bg.inputs[1].default_value = 1 if on and s.sky else 0 # night sky belongs to the moon group
lights = {0: [], 1: [], 2: [], 3: []}
for l in s.lights:
    t = {'area': 'AREA', 'point': 'POINT', 'spot': 'SPOT', 'sun': 'SUN'}[l['kind']]; d = bpy.data.lights.new(l['name'], t); d.energy = l['P']; d.color = l['col']
    if t == 'AREA': d.shape = 'RECTANGLE'; d.size = l['size']; d.size_y = l['size_y'] or l['size']
    elif t == 'SUN': d.angle = l['size']
    else: d.shadow_soft_size = l['size']
    if t == 'SPOT': d.spot_size = l['angle']; d.spot_blend = l['blend']
    z = -nrm(np.array(l['d'], float)); u = np.array(l['u']); u = nrm(u-z*(u@z)) if abs(u@z) < .95 else frame(z)[:, 0]; R = np.stack([u, np.cross(z, u), z], 1); o = bpy.data.objects.new(l['name'], d); T = np.eye(4); T[:3, :3] = R; T[:3, 3] = l['p']; o.matrix_world = __import__('mathutils').Matrix(T.tolist()); bpy.context.collection.objects.link(o); lights[l['g']].append(o)

if PREVIEW:
    i = A.index('--preview'); f = A[i+1]; p = [float(x) for x in A[i+2:i+9]]; em = mesh('em', pv, pn, pf[~keep & (~np.isin(pm, DEC))], pm[~keep & (~np.isin(pm, DEC))]) if (~keep & (~np.isin(pm, DEC))).any() else None
    if em: em.visible_diffuse = em.visible_shadow = False
    cam = bpy.data.cameras.new('c'); cam.angle = math.radians(p[6]); co = bpy.data.objects.new('c', cam); from mathutils import Vector; co.location = p[:3]; co.rotation_euler = (Vector(p[3:6])-Vector(p[:3])).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(co); sc.camera = co
    for o in lights[2]+([] if s.sky else lights[3]): o.hide_render = True
    sky(True)
    sc.render.resolution_x, sc.render.resolution_y = 800, 450; cy.samples = opt('--spp', 32); cy.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = EXP; sc.render.filepath = f; bpy.ops.render.render(write_still=True); sys.exit()

# light probes: an octahedron per grid point, six normals = an ambient cube
x0, y0, x1, y1 = [*s.bounds[:2], *s.bounds[2:]]; nx, ny = max(2, round((x1-x0)/1.6)+1), max(2, round((y1-y0)/1.6)+1); zs = (.35, 1.5); gx, gy = np.linspace(x0+.35, x1-.35, nx), np.linspace(y0+.35, y1-.35, ny)
oc = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float); fo = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
gp = np.array([(x, y, z) for z in zs for y in gy for x in gx]); qv = (gp[:, None]+oc[None]*.02).reshape(-1, 3); probe = mesh('probe', qv, np.tile(oc, (len(gp), 1)), (fo[None]+np.arange(len(gp))[:, None, None]*6).reshape(-1, 3), ['plastic']*(8*len(gp)))
for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(probe, a, False)

b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 0; b.use_clear = True
def only(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def bake_image(size, spp):
    im = bpy.data.images.new('t', size, size, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; nodes = []; im.generated_color = (0, 0, 0, 0)
    for m in arch.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; nodes.append((m, n))
    b.target = 'IMAGE_TEXTURES'; cy.samples = spp; only(arch); bpy.ops.object.bake(type='DIFFUSE'); a = np.empty(size*size*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size, size, 4); [m.node_tree.nodes.remove(n) for m, n in nodes]; bpy.data.images.remove(im)
    hole = a[..., 3] < .5
    if hole.any(): j, i = nd.distance_transform_edt(hole, return_distances=False, return_indices=True); a = a[j, i]
    return denoise(np.nan_to_num(a[..., :3]))
def bake_verts(o, spp): # four times the samples: few points, and no denoiser behind them
    at = o.data.color_attributes.new('b', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; b.target = 'VERTEX_COLORS'; cy.samples = spp*4; only(o); bpy.ops.object.bake(type='DIFFUSE'); a = np.empty(len(o.data.vertices)*4, np.float32); at.data.foreach_get('color', a); o.data.color_attributes.remove(at); return np.nan_to_num(a.reshape(-1, 4)[:, :3])
dm = np.isin(pm, DEC); dec = mesh('dec', pv, pn, pf[dm], ['plastic']*int(dm.sum())) if dm.any() else None; dv = np.unique(pf[dm]) if dm.any() else None # decals are transparent to Cycles, so their light comes from an opaque, invisible twin
if dec:
    for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(dec, a, False)
S = opt('--spp', 96); lm, vc, pc = {}, {}, {}
lum = lambda a: a@np.array([.2126, .7152, .0722]); used = np.unique(pf)
for g in range(4):
    t = time.time(); [setattr(o, 'hide_render', h != g) for h in lights for o in lights[h]]
    sky(g == 3)
    if not lights[g] and not (g == 3 and s.sky): lm[g], vc[g], pc[g] = np.zeros((N//2, N//2, 3)), np.zeros((len(pv), 3)), np.zeros((len(qv), 3)); continue
    lm[g] = bake_image(N if g == 0 else N//2, S); vc[g] = bake_verts(props, S*2);
    if dec: vc[g][dv] = bake_verts(dec, S*3)[dv]
    pc[g] = bake_verts(probe, S*5); print(name, 'group', g, 'mean', lm[g].mean().round(4), 'max', lm[g].max().round(2), f'{time.time()-t:.0f}s', flush=True)
def enc(x, k): return np.clip((np.maximum(x, 0)/k)**(1/GAMMA)*255+.5, 0, 255).astype(np.uint8)
def scale(*a): return float(max(1e-4, *[np.percentile(q, 99.95) if q.size else 0 for q in a]))
K0 = scale(lm[0], vc[0]); tint = {}; K = [K0]
for g in (1, 2, 3): c = lm[g].reshape(-1, 3).sum(0); tint[g] = (c/max(lum(c), 1e-9)).round(4).tolist() if c.sum() > 0 else [1, 1, 1]; lm[g] = lum(lm[g]); vc[g] = lum(vc[g]); pc[g] = lum(pc[g]); K.append(scale(lm[g], vc[g]))
os.makedirs(f'{OUT}/lm', exist_ok=True); os.makedirs(f'{OUT}/geo', exist_ok=True)
Image.fromarray(enc(lm[0], K0)[::-1]).save(f'{OUT}/lm/{name}_0.webp', quality=93, method=6); Image.fromarray(np.stack([enc(lm[g], K[g]) for g in (1, 2, 3)], -1)[::-1]).save(f'{OUT}/lm/{name}_1.webp', quality=90, method=6)

# --- geometry
from geoio import Writer
W = Writer(dict(name=name, bounds=s.bounds, K=[round(x, 5) for x in K], tint=[tint[1], tint[2], tint[3]], gamma=GAMMA, density=round(k, 1), out=s.out, sky=int(bool(s.sky)), inst=s.inst, col=s.col, pts=s.pts, lights=[{q: l[q] for q in ('p', 'col', 'P', 'g', 'kind', 'size', 'name')} for l in s.lights])); H, put, part = W.H, W.put, W.part
part('arch', av, an, auv, af, am, alm); part('props', pv, pn, puv, pf, pm, None, enc(vc[0], K0), np.stack([enc(vc[g], K[g]) for g in (1, 2, 3)], 1))
Q = lambda a, k: enc(a, k); perm = [0, 1, 4, 5, 3, 2] # ambient cube faces in three.js axes: +x -x +y -y +z -z
p0 = Q(pc[0], K0).reshape(-1, 6, 3)[:, perm]; p1 = np.stack([Q(pc[g], K[g]) for g in (1, 2, 3)], 1).reshape(-1, 6, 3)[:, perm]; H['probe'] = dict(nx=nx, ny=ny, zs=zs, x=[float(gx[0]), float(gx[-1])], y=[float(gy[0]), float(gy[-1])], p0=put(p0), p1=put(p1))
W.save(f'{OUT}/geo/{name}'); print(name, 'texels/m', round(k, 1), 'bin', len(W.buf)//1024, 'KB', 'K', H['K'], flush=True)
