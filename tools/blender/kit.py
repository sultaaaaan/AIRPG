"""Shared toolkit for the AIRPG model generators (Blender 4.2 or newer, or `pip install bpy`).

Conventions
  * Blender space: +X = character's right, +Y = forward, +Z = up, metres.
    The glTF exporter turns that into Godot's -Z forward / +Y up.
  * Every mesh uses ONE material. UV.x packs the colour slot and the look of the
    shared atlas (assets/castle/atlas/atlas.json) as (slot + (look + .5) / 64) / 16,
    UV.y is the baked shade * SHADE and COLOR_0 the final default colour, so Godot
    can recolour a slot (skin, cloth, hair ...) without extra draw calls.
    UV2 is the surface in metres, fibres and strands run along U.
  * LOOKS says which look a slot gets; a model changes it with Builder.looks.
  * Animations are sampled from parametric poses with IK feet and hands.
"""
import bpy, bmesh, json, math, os, random
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree

FPS = 20
SKIN, HAIR, CLOTH, CLOTH2, LEATHER, METAL, GOLD, WHITE, DARK, BONE, SKIN2, GLOW, WOOD, ACCENT, DMETAL, LEATHER2 = range(16)
DEFAULT_PALETTE = ['#d9a066', '#4a3222', '#5a6b8c', '#e4dccb', '#6b4427', '#a8b0b8', '#d9a83a', '#f2ecdc',
                   '#17141a', '#d8cba6', '#c98f6a', '#ffb640', '#7a5230', '#8c2f2f', '#3c4048', '#3d2a1c']

V = Vector
ATLAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'castle', 'atlas', 'atlas.json')
KINDS = [k['name'] for k in json.load(open(ATLAS, encoding='utf-8'))['kinds']]
# Look of every slot, in the order of the slots.
LOOKS = ['skin', 'fur', 'weave', 'weave', 'leather', 'steel', 'steel', 'bone',
         'plain', 'bone', 'skin', 'plain', 'haft', 'weave', 'steel', 'leather']
# How far a surface is bent out of its perfect shape, metres.
ROUGH = dict(skin=.003, fur=.007, weave=.007, leather=.004, steel=.0016, haft=.003, bone=.003, scales=.004, mail=.004, thatch=.01, bark=.01)
SHADE = .8     # room above 1 for worn edges


def grim(h, keep=.44, top=.54):
    """A colour of this world: dusty, never bright. Palettes may be written fresh."""
    r, g, b = (int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4))
    grey = .35 * r + .50 * g + .15 * b
    r, g, b = (grey + (c - grey) * keep for c in (r, g, b))
    k = min(1, top / max(r, g, b, .01)) * .92
    return '#%02x%02x%02x' % tuple(int(max(0, min(1, c * k * w)) * 255 + .5) for c, w in zip((r, g, b), (1.02, 1, .95)))


def pal(**kw):
    p = list(DEFAULT_PALETTE)
    for k, v in kw.items():
        p[globals()[k.upper()]] = v
    return [h if i == GLOW else grim(h) if i in (SKIN, SKIN2, HAIR, WHITE, BONE) else grim(h, .40, .42) for i, h in enumerate(p)]


def lin(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def spow(v, e):
    return math.copysign(abs(v) ** e, v)


# ---------------------------------------------------------------- weights

def W(bone):
    return lambda p: {bone: 1.0}


class Chain:
    """Blends weights along a chain of bones, soft at every joint."""

    def __init__(self, rig, names, blend=0.05):
        self.b = [(n, V(rig.bones[n][0]), V(rig.bones[n][1])) for n in names]
        self.blend = blend

    def __call__(self, p):
        w = {self.b[0][0]: 1.0}
        for i in range(1, len(self.b)):
            n, h, t = self.b[i]
            _, h0, t0 = self.b[i - 1]
            d = ((t - h).normalized() + (h - h0).normalized())
            d = d.normalized() if d.length > 1e-4 else (t - h).normalized()
            k = smooth(((p - h).dot(d) + self.blend) / (2 * self.blend))
            for key in w:
                w[key] *= 1 - k
            w[n] = k
        return {k: v for k, v in w.items() if v > 0.01}


def mixw(a, b, f):
    """Blend two weight functions with factor f(p) in 0..1 (1 = b)."""
    def fn(p):
        k = max(0.0, min(1.0, f(p)))
        out = {}
        for n, v in a(p).items():
            out[n] = out.get(n, 0) + v * (1 - k)
        for n, v in b(p).items():
            out[n] = out.get(n, 0) + v * k
        return {n: v for n, v in out.items() if v > 0.01}
    return fn


# ---------------------------------------------------------------- mesh builder

class Part:
    def __init__(self):
        self.v, self.f, self.slot, self.w, self.shade, self.uv = [], [], [], [], [], []


class Builder:
    def __init__(self, seed=1):
        self.groups = {}
        self.group = 'Body'
        self.rng = random.Random(seed)
        self.looks = {}      # slot -> name of a look

    def use(self, name):
        self.group = name
        return self

    def add(self, verts, faces, slot, wf, shade=1.0, uv=None):
        """uv(k) -> corners of face k in metres; without it the surface is projected from the sides."""
        g = self.groups.setdefault(self.group, Part())
        base = len(g.v)
        for p in verts:
            p = V(p)
            g.v.append(p)
            g.w.append(wf(p))
            g.shade.append(shade(p) if callable(shade) else shade)
        for k, f in enumerate(faces):
            g.f.append([base + i for i in f])
            g.slot.append(slot(k) if callable(slot) else slot)
            g.uv.append(uv[k] if uv and k < len(uv) else None)

    # -- lofted tube ----------------------------------------------------------
    def tube(self, path, radii, slot, wf, n=10, ref=(1, 0, 0), p=2.0, caps=('round', 'round'),
             mod=None, shade=1.0, dome=0.55, frames=None, flow=1):
        path = [V(c) for c in path]
        radii = [(r, r) if not isinstance(r, (tuple, list)) else r for r in radii]
        ref = V(ref)
        verts, faces, fslots = [], [], []
        m = len(path)
        axes = []
        for i in range(m):
            if frames:
                s, u = V(frames[i][0]), V(frames[i][1])
                t = s.cross(u)
            else:
                t = path[min(m - 1, i + 1)] - path[max(0, i - 1)]
                if t.length < 1e-6:
                    t = V((0, 0, 1))
                t.normalize()
                s = ref - t * ref.dot(t)
                if s.length < 1e-3:
                    s = V((0, 1, 0)) - t * t.y
                s.normalize()
                u = t.cross(s)
            axes.append((s, u, t))
        for i in range(m):
            s, u, t = axes[i]
            rx, ry = radii[i]
            pw = p[i] if isinstance(p, (list, tuple)) else p
            for j in range(n):
                a = 2 * math.pi * j / n
                k = mod(i, a) if mod else 1.0
                off = V((0, 0, 0))
                if isinstance(k, tuple):
                    k, off = k[0], V(k[1])
                verts.append(path[i] + s * (rx * k * spow(math.cos(a), 2 / pw))
                             + u * (ry * k * spow(math.sin(a), 2 / pw)) + off)
        run = [0.0]
        for i in range(1, m):
            run.append(run[-1] + (path[i] - path[i - 1]).length * flow)
        turn = 2 * math.pi * sum(r[0] + r[1] for r in radii) / (2 * m)
        uv = []
        for i in range(m - 1):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                faces.append([a, b, b + n, a + n])
                fslots.append(slot(i, j) if callable(slot) else slot)
                q0, q1 = turn * j / n, turn * (j + 1) / n
                uv.append([(run[i], q0), (run[i], q1), (run[i + 1], q1), (run[i + 1], q0)])
        for end in (0, 1):
            kind = caps[end]
            if not kind:
                continue
            i = 0 if end == 0 else m - 1
            s, u, t = axes[i]
            sign = -1 if end == 0 else 1
            idx = [i * n + j for j in range(n)]
            r = min(radii[i])
            sl = slot(0 if end == 0 else m - 2, 0) if callable(slot) else slot
            if kind == 'round' and r > 0.004:
                ring = len(verts)
                for j in range(n):
                    verts.append(path[i] + (verts[idx[j]] - path[i]) * 0.66 + t * sign * r * dome * 0.72)
                for j in range(n):
                    a, b, c, d = idx[j], idx[(j + 1) % n], ring + (j + 1) % n, ring + j
                    faces.append([a, b, c, d] if end else [b, a, d, c])
                    fslots.append(sl)
                idx = [ring + j for j in range(n)]
                apex = path[i] + t * sign * r * dome
            else:
                apex = path[i]
            verts.append(apex)
            for j in range(n):
                a, b = idx[j], idx[(j + 1) % n]
                faces.append([a, b, len(verts) - 1] if end else [b, a, len(verts) - 1])
                fslots.append(sl)
        self.add(verts, faces, lambda k: fslots[k], wf, shade, uv)

    # -- deformed ellipsoid ---------------------------------------------------
    def ball(self, c, r, slot, wf, seg=12, rings=8, fn=None, shade=1.0, rot=None):
        c = V(c)
        r = (r, r, r) if not isinstance(r, (tuple, list)) else r
        verts, faces = [], []

        def put(d):
            q = V((d.x * r[0], d.y * r[1], d.z * r[2]))
            if fn:
                q = V(fn(d, q))
            if rot:
                q = rot @ q
            verts.append(c + q)
        put(V((0, 0, -1)))
        for i in range(1, rings):
            th = math.pi * i / rings
            for j in range(seg):
                a = 2 * math.pi * j / seg
                put(V((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), -math.cos(th))))
        put(V((0, 0, 1)))
        for j in range(seg):
            faces.append([0, 1 + (j + 1) % seg, 1 + j])
        for i in range(rings - 2):
            for j in range(seg):
                a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
                faces.append([a, b, b + seg, a + seg])
        last = len(verts) - 1
        o = 1 + (rings - 2) * seg
        for j in range(seg):
            faces.append([o + j, o + (j + 1) % seg, last])
        self.add(verts, faces, slot, wf, shade)

    # -- bevelled box ---------------------------------------------------------
    def box(self, c, size, slot, wf, rot=None, bevel=0.15, taper=(1, 1), shade=1.0):
        c = V(c)
        hx, hy, hz = [s / 2 for s in size]
        b = min(hx, hy, hz) * bevel * 2
        lay = [(-hz, b), (-hz + b, 0), (hz - b, 0), (hz, b)]
        verts, faces = [], []
        for z, ins in lay:
            tx = lerp(1, taper[0], (z + hz) / (2 * hz))
            ty = lerp(1, taper[1], (z + hz) / (2 * hz))
            x, y = hx * tx - ins, hy * ty - ins
            for px, py in ((x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b), (-x + b, -y), (x - b, -y), (x, -y + b)):
                q = V((px, py, z))
                verts.append(c + (rot @ q if rot else q))
        for k in range(3):
            for j in range(8):
                a, bb = k * 8 + j, k * 8 + (j + 1) % 8
                faces.append([a, bb, bb + 8, a + 8])
        faces.append(list(range(7, -1, -1)))
        faces.append(list(range(24, 32)))
        self.add(verts, faces, slot, wf, shade)

    # -- cloth sheet with thickness -------------------------------------------
    def sheet(self, fn, nu, nv, slot, wf, thick=0.012, shade=1.0, inner=None):
        """fn(u in -1..1, v in 0..1) -> point."""
        P = [[V(fn(i / (nu - 1) * 2 - 1, j / (nv - 1))) for i in range(nu)] for j in range(nv)]
        front, back = [], []
        for j in range(nv):
            for i in range(nu):
                du = P[j][min(nu - 1, i + 1)] - P[j][max(0, i - 1)]
                dv = P[min(nv - 1, j + 1)][i] - P[max(0, j - 1)][i]
                nrm = du.cross(dv)
                nrm = nrm.normalized() if nrm.length > 1e-9 else V((0, 1, 0))
                front.append(P[j][i] + nrm * thick / 2)
                back.append(P[j][i] - nrm * thick / 2)
        off = nu * nv
        faces, sl, uv = [], [], []
        su = [sum((P[j][i] - P[j][i - 1]).length for j in range(nv)) / nv if i else 0 for i in range(nu)]
        sv = [sum((P[j][i] - P[j - 1][i]).length for i in range(nu)) / nu if j else 0 for j in range(nv)]
        su, sv = [sum(su[:i + 1]) for i in range(nu)], [sum(sv[:j + 1]) for j in range(nv)]
        inner = slot if inner is None else inner
        for j in range(nv - 1):
            for i in range(nu - 1):
                a = j * nu + i
                faces.append([a, a + 1, a + nu + 1, a + nu]); sl.append(slot)
                faces.append([off + a + nu, off + a + nu + 1, off + a + 1, off + a]); sl.append(inner)
                c = [(sv[j], su[i]), (sv[j], su[i + 1]), (sv[j + 1], su[i + 1]), (sv[j + 1], su[i])]
                uv += [c, c[::-1]]
        rim = list(range(nu)) + [j * nu + nu - 1 for j in range(1, nv)] + \
            [(nv - 1) * nu + i for i in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]
        for k in range(len(rim)):
            a, b = rim[k], rim[(k + 1) % len(rim)]
            faces.append([b, a, off + a, off + b]); sl.append(slot)
        self.add(front + back, faces, lambda k: sl[k], wf, shade, uv)

    def torus(self, c, rx, ry, t, slot, wf, seg=14, n=6, tz=None, tilt=0.0, lump=0.0, shade=1.0, rot=None):
        c = V(c)
        tz = tz or t
        rot = rot or Matrix.Rotation(math.radians(tilt), 3, 'X')
        verts, faces = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            k = 1 + lump * math.sin(a * 3 + 1.3) + lump * 0.6 * math.cos(a * 5)
            for j in range(n):
                b = 2 * math.pi * j / n
                rr = t * math.cos(b) * k
                verts.append(c + rot @ V(((rx + rr) * math.cos(a), (ry + rr) * math.sin(a), tz * math.sin(b) * k)))
        for i in range(seg):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                c2, d = ((i + 1) % seg) * n + (j + 1) % n, ((i + 1) % seg) * n + j
                faces.append([a, d, c2, b])
        self.add(verts, faces, slot, wf, shade)

    def cone(self, a, b, r, slot, wf, n=6, bend=(0, 0, 0), steps=1, r2=0.0, shade=1.0):
        a, b, bend = V(a), V(b), V(bend)
        path, rad = [], []
        for i in range(steps + 1):
            t = i / steps
            path.append(a.lerp(b, t) + bend * (math.sin(math.pi * t) if steps > 1 else 0))
            rad.append(max(0.0015, lerp(r, r2, t)))
        self.tube(path, rad, slot, wf, n=n, caps=('flat', 'flat'), shade=shade,
                  ref=(1, 0, 0) if abs((b - a).normalized().x) < 0.8 else (0, 1, 0))

    def poly(self, pts, axis_n, thick, slot, wf, edge=0.0, shade=1.0):
        """Extruded outline; `edge` > 0 makes a bevelled (blade-like) rim."""
        pts = [V(p) for p in pts]
        nrm = V(axis_n).normalized()
        c = sum(pts, V((0, 0, 0))) / len(pts)
        k = len(pts)
        ins = [p + (c - p) * edge for p in pts] if edge else pts
        verts = [p + nrm * thick / 2 for p in ins] + [p - nrm * thick / 2 for p in ins]
        faces = [list(range(k)), list(range(2 * k - 1, k - 1, -1))]
        if edge:
            verts += pts
            for i in range(k):
                j = (i + 1) % k
                faces.append([i, 2 * k + i, 2 * k + j, j])
                faces.append([k + j, 2 * k + j, 2 * k + i, k + i])
        else:
            for i in range(k):
                j = (i + 1) % k
                faces.append([j, i, k + i, k + j])
        self.add(verts, faces, slot, wf, shade)

    # -- finish ---------------------------------------------------------------
    def realize(self, palette, arm=None, ao=0.35, ao_dist=0.35, sharp=42, prefix=''):
        cols = [lin(h) for h in palette]
        mat = material()
        dirs = []
        for i in range(28):
            z = (i + 0.5) / 28
            a = i * 2.39996
            r = math.sqrt(1 - z * z)
            dirs.append(V((r * math.cos(a), r * math.sin(a), z)))
        out = []
        looks = [self.looks.get(i, LOOKS[i]) for i in range(16)]
        for name, g in self.groups.items():
            self.wear(g, looks, .4 if arm is None else 1)
            me = bpy.data.meshes.new(prefix + name)
            me.from_pydata([tuple(p) for p in g.v], [], g.f)
            me.update()
            # Texture coordinates travel with the corners: recalculation may flip a face.
            me.uv_layers.new(name='Slot')     # the exporter keeps this order: UV, UV2
            ul = me.uv_layers.new(name='Look')
            for poly in me.polygons:
                own, nn = g.uv[poly.index], poly.normal
                for c, li in enumerate(poly.loop_indices):
                    if own:
                        ul.data[li].uv = own[c]
                    else:
                        p = me.vertices[me.loops[li].vertex_index].co
                        ax = max(range(3), key=lambda i: abs(nn[i]))
                        ul.data[li].uv = ((p.z, p.y), (p.z, p.x), (p.y, p.x))[ax]
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bend = [0.0] * len(bm.verts)      # how far a corner sticks out
            for v in bm.verts:
                if v.link_edges:
                    bend[v.index] = sum(max(-1, v.normal.dot((v.co - e.other_vert(v).co).normalized())) for e in v.link_edges) / len(v.link_edges)
            bm.to_mesh(me); bm.free(); me.update()
            # Only this group plus Body occludes, so optional outfits stay clean.
            bodies = [g] if name == 'Body' or 'Body' not in self.groups else [self.groups['Body'], g]
            bv, bf = [], []
            for b in bodies:
                o = len(bv); bv += b.v; bf += [[o + i for i in f] for f in b.f]
            tree = BVHTree.FromPolygons([tuple(v) for v in bv], bf)
            shade = []
            for v in me.vertices:
                nn = v.normal
                q = nn.to_track_quat('Z', 'Y')
                hit = 0.0
                for d in dirs:
                    h = tree.ray_cast(v.co + nn * 0.008, q @ d, ao_dist)
                    if h[0] is not None:
                        hit += 1 - 0.5 * h[3] / ao_dist
                occ = hit / len(dirs)
                s = (1 - occ) ** (ao * 2.2)
                s *= 0.86 + 0.14 * smooth(nn.z * 0.5 + 0.6)
                if arm is not None:      # mud on boots, hems and paws
                    s *= lerp(.62, 1, smooth((v.co.z + .05 * noise.noise(v.co * 9)) / .5))
                shade.append(max(0.12, min(1.0, s)) * g.shade[v.index])
            hard = [i for i in range(16) if looks[i] in ('steel', 'haft', 'bone', 'leather')]
            me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
            # Adding a layer reallocates the others: fetch both afterwards.
            uv, ca = me.uv_layers['Slot'], me.color_attributes['Col']
            for poly in me.polygons:
                sl = g.slot[poly.index]
                for li in poly.loop_indices:
                    vi = me.loops[li].vertex_index
                    s = shade[vi]
                    if sl in hard:
                        s *= 1 + (.9 if looks[sl] == 'steel' else .5) * max(0, min(.5, bend[vi] - .12))
                    # The exporter flips V: store 1 - shade.
                    uv.data[li].uv = ((sl + (KINDS.index(looks[sl]) + .5) / 64) / 16.0, 1.0 - min(1.0, s * SHADE))
                    c = cols[sl]
                    ca.data[li].color = (min(1, c[0] * s), min(1, c[1] * s), min(1, c[2] * s), 1)
                poly.use_smooth = True
            me.color_attributes.active_color = ca
            me.set_sharp_from_angle(angle=math.radians(sharp))
            me.materials.append(mat)
            ob = bpy.data.objects.new(prefix + name, me)
            bpy.context.scene.collection.objects.link(ob)
            if arm is not None:
                names = {}
                for i, w in enumerate(g.w):
                    top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
                    tot = sum(x for _, x in top)
                    for b, x in top:
                        names.setdefault(b, []).append((i, x / tot))
                for b, lst in names.items():
                    vg = ob.vertex_groups.new(name=b)
                    for i, x in lst:
                        vg.add([i], x, 'REPLACE')
                ob.parent = arm
                m = ob.modifiers.new('Armature', 'ARMATURE')
                m.object = arm
            out.append(ob)
        return out


    @staticmethod
    def wear(g, looks, amount):
        """Nothing is straight here: dents, creases and lumps by the kind of surface."""
        size = [0.0] * len(g.v)
        for f, sl in zip(g.f, g.slot):
            r = 0 if sl in (DARK, WHITE, GLOW) else ROUGH.get(looks[sl], 0)
            for i in f:
                # Faces are sculpted, eyes and lips lie right on them.
                size[i] = 0 if looks[sl] == 'skin' and g.w[i].get('Head', 0) > .5 else r
        for i, p in enumerate(g.v):
            if size[i]:
                g.v[i] = p + noise.noise_vector(p * 11) * size[i] * amount + noise.noise_vector(p * 31) * size[i] * .4 * amount


def material():
    m = bpy.data.materials.get('Creature')
    if m:
        return m
    m = bpy.data.materials.new('Creature')
    m.use_nodes = True
    nt = m.node_tree
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    b = nt.nodes['Principled BSDF']
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.75
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS


# ---------------------------------------------------------------- rig

class Rig:
    """Bone table: name -> (head, tail, parent, axis the local Z points to)."""

    def __init__(self):
        self.bones = {}
        self.order = []

    def add(self, name, head, tail, parent=None, z=(0, 1, 0)):
        self.bones[name] = (V(head), V(tail), parent, V(z))
        self.order.append(name)

    def build(self, name='Rig'):
        ad = bpy.data.armatures.new(name)
        ob = bpy.data.objects.new(name, ad)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        for n in self.order:
            h, t, p, z = self.bones[n]
            eb = ad.edit_bones.new(n)
            eb.head, eb.tail = h, t
            eb.align_roll(z)
            if p:
                eb.parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        self.ob = ob
        self.rest = {n: ad.bones[n].matrix_local.copy() for n in self.order}
        return ob


def rot3(rx, ry, rz):
    """Rotation about model axes: twist (Z) first, then side (Y), then pitch (X)."""
    return (Matrix.Rotation(math.radians(rx), 3, 'X') @ Matrix.Rotation(math.radians(ry), 3, 'Y')
            @ Matrix.Rotation(math.radians(rz), 3, 'Z'))


def basis(d, n):
    d = V(d).normalized()
    n = V(n); n = n - d * n.dot(d)
    if n.length < 1e-5:
        n = d.orthogonal()
    n.normalize()
    return Matrix((d, n, d.cross(n))).transposed()


def rot_between(d0, n0, d1, n1):
    return basis(d1, n1) @ basis(d0, n0).transposed()


class Solver:
    """Evaluates a pose top-down. World rotations are deltas from the rest pose."""

    def __init__(self, rig):
        self.rig = rig
        self.begin()

    def begin(self):
        self.R = {}
        self.P = {}

    def parent_state(self, name):
        h, t, p, z = self.rig.bones[name]
        if p is None:
            return Matrix.Identity(3), V(h)
        if p not in self.R:
            self.fk(p)
        return self.R[p], self.P[p] + self.R[p] @ (h - self.rig.bones[p][0])

    def fk(self, name, rx=0, ry=0, rz=0, off=None):
        R, P = self.parent_state(name)
        if off is not None:
            P = P + V(off)
        self.P[name] = P
        self.R[name] = R @ rot3(rx, ry, rz)

    def world(self, name, Rw):
        _, P = self.parent_state(name)
        self.P[name] = P
        self.R[name] = Rw

    def tail(self, name):
        h, t, _, _ = self.rig.bones[name]
        return self.P[name] + self.R[name] @ (t - h)

    def ik2(self, a, b, target, pole, hinge0):
        """Two-bone IK. `hinge0` = rest direction x rest bend direction."""
        _, P = self.parent_state(a)
        ha = self.rig.bones[a][0]
        hb, tb = self.rig.bones[b][:2]
        la, lb = (hb - ha).length, (tb - hb).length
        d = V(target) - P
        L = max(1e-4, d.length)
        L2 = max(abs(la - lb) + 0.01, min((la + lb) * 0.9995, L))
        dn = d / L
        L = L2
        pole = V(pole)
        pn = pole - dn * pole.dot(dn)
        if pn.length < 1e-4:
            pn = dn.orthogonal()
        pn.normalize()
        ca = max(-1, min(1, (la * la + L * L - lb * lb) / (2 * la * L)))
        sa = math.sqrt(1 - ca * ca)
        knee = P + dn * (la * ca) + pn * (la * sa)
        n1 = dn.cross(pn)
        self.world(a, rot_between(hb - ha, hinge0, knee - P, n1))
        self.world(b, rot_between(tb - hb, hinge0, (P + dn * L) - knee, n1))

    def finish(self):
        """Local basis (quaternion, location) for every bone."""
        out = {}
        for n in self.rig.order:
            if n not in self.R:
                self.fk(n)
            p = self.rig.bones[n][2]
            L = self.rig.rest[n].to_3x3()
            Rp = self.R[p] if p else Matrix.Identity(3)
            q = (L.transposed() @ Rp.transposed() @ self.R[n] @ L).to_quaternion()
            _, rp = self.parent_state(n)
            out[n] = (q, L.transposed() @ Rp.transposed() @ (self.P[n] - rp))
        return out


def mixp(a, b, t):
    """Interpolates numbers / tuples / dicts of the same shape."""
    if isinstance(a, dict):
        return {k: mixp(a[k], b.get(k, a[k]), t) for k in a}
    if isinstance(a, (tuple, list, Vector)):
        return tuple(mixp(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


EASE = {
    'io': smooth, 'lin': lambda t: t, 'in': lambda t: t * t, 'out': lambda t: 1 - (1 - t) ** 2,
    'in3': lambda t: t ** 3, 'out3': lambda t: 1 - (1 - t) ** 3,
}


def keyed(keys):
    """keys: [(time, pose dict, ease into this key)] -> function(time)."""
    def fn(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for i in range(1, len(keys)):
            t0, a = keys[i - 1][0], keys[i - 1][1]
            t1, b = keys[i][0], keys[i][1]
            if t <= t1:
                e = EASE[keys[i][2] if len(keys[i]) > 2 else 'io']
                return mixp(a, b, e((t - t0) / (t1 - t0)))
        return keys[-1][1]
    return fn


def bake(rig, name, length, solve, loop=False):
    """solve(t) -> {bone: (quat, loc)}. Writes one action on its own NLA track."""
    ob = rig.ob
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    frames = max(2, int(round(length * FPS)))
    data = {n: [] for n in rig.order}
    slot = None
    if hasattr(act, 'fcurves'):
        curves = lambda path, i, n: act.fcurves.new(path, index=i, action_group=n)
    else:       # Blender 5: curves live in a slot of the action
        slot = act.slots.new('OBJECT', ob.name)
        bag = act.layers.new('Layer').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
        curves = lambda path, i, n: bag.fcurves.new(path, index=i, group_name=n)
    for f in range(frames + 1):
        pose = solve(0.0 if loop and f == frames else length * f / frames)
        for n in rig.order:
            data[n].append(pose[n])

    def curve(path, i, n, vals):
        fc = curves(path, i, n)
        fc.keyframe_points.add(len(vals))
        fc.keyframe_points.foreach_set('co', [x for k, v in enumerate(vals) for x in (k, v)])
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    for n in rig.order:
        qs, prev = [], None
        for q, l in data[n]:
            q = q.normalized()
            if prev is not None and prev.dot(q) < 0:
                q = -q
            qs.append(q); prev = q
        path = 'pose.bones["%s"].' % n
        for i in range(4):
            curve(path + 'rotation_quaternion', i, n, [q[i] for q in qs])
        if any(l.length > 1e-5 for _, l in data[n]):
            for i in range(3):
                curve(path + 'location', i, n, [l[i] for _, l in data[n]])
    if ob.animation_data is None:
        ob.animation_data_create()
    tr = ob.animation_data.nla_tracks.new()
    tr.name = name
    st = tr.strips.new(name, 0, act); st.name = name
    if slot is not None:
        st.action_slot = slot
    tr.mute = True
    for pb in ob.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return act


def clear_pose(ob):
    ob.animation_data.action = None
    for pb in ob.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)


def export(path, anims=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.scene.objects:
        if o.type == 'ARMATURE' and o.animation_data:
            clear_pose(o)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', export_yup=True, export_apply=False,
        export_animations=anims, export_animation_mode='ACTIONS', export_force_sampling=True,
        export_optimize_animation_size=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
        export_normals=True, export_tangents=False, export_materials='EXPORT', export_skins=True,
        export_morph=True, export_morph_normal=False, export_def_bones=False, export_image_format='NONE',
        export_frame_range=False, export_anim_slide_to_zero=True, export_cameras=False, export_lights=False)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH')
    print('EXPORTED %s %.0f KB %d tris' % (os.path.basename(path), os.path.getsize(path) / 1024, tris))


# ---------------------------------------------------------------- preview

def preview(path, shots, size=(300, 340), cols=6, hide=(), center=(0, 0, 0.9), dist=3.4):
    """shots: [(action or None, frame, azimuth, elevation)] -> contact sheet PNG.
    Azimuth 0 looks at the front, 90 at the right side."""
    import numpy as np
    sc = bpy.context.scene
    engines = [e.identifier for e in type(sc.render).bl_rna.properties['engine'].enum_items]
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = 8
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.32, 0.36, 0.42, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(-42), math.radians(18), math.radians(25)); sc.collection.objects.link(sun)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 60
    sc.collection.objects.link(cam); sc.camera = cam
    gm = bpy.data.meshes.new('ground'); gm.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [[0, 1, 2, 3]])
    g = bpy.data.objects.new('ground', gm); sc.collection.objects.link(g)
    gmat = bpy.data.materials.new('g'); gmat.use_nodes = True
    gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.09, 0.13, 0.1, 1); gmat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; gm.materials.append(gmat)
    for o in sc.objects:
        o.hide_render = o.name in hide
    arms = [o for o in sc.objects if o.type == 'ARMATURE']
    tiles = []
    for act, fr, az, el in shots:
        for a in arms:
            if a.animation_data:
                clear_pose(a)
                if act and bpy.data.actions.get(act):
                    a.animation_data.action = bpy.data.actions[act]
        sc.frame_set(int(fr))
        a, e = math.radians(az), math.radians(el)
        c = V(center)
        cam.location = c + V((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist
        sun.rotation_euler = (math.radians(48), 0, math.radians(180 - az + 35))
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        tmp = path + '.tile.png'
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp)
        px = np.empty(size[0] * size[1] * 4, dtype=np.float32); im.pixels.foreach_get(px)
        tiles.append(px.reshape(size[1], size[0], 4)); bpy.data.images.remove(im)
        os.remove(tmp)
    rows = math.ceil(len(tiles) / cols)
    sheet = np.ones((rows * size[1], cols * size[0], 4), dtype=np.float32)
    for i, t in enumerate(tiles):
        r, c = rows - 1 - i // cols, i % cols
        sheet[r * size[1]:(r + 1) * size[1], c * size[0]:(c + 1) * size[0]] = t
    im = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0])
    im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    for o in (sun, cam, g):
        bpy.data.objects.remove(o)
    print('PREVIEW', path)
