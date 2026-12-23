"""
Build Rook (the armour vendor) and Rook's gear in Blender, following the NeoTokyo citizen art.

  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --factory-startup \\
      --python tools/blender/build_rook.py -- --render

Writes one model per layer of the citizen art, so that anyone who wears or holds an item gets
the same model: townsfolk and the player alike.
  assets/models/body-1.glb       Rook's own body (no head: the helm covers it)
  assets/models/cloth-22.glb     sash, belt and trousers: wearable on any build
  assets/models/helm-20.glb      Raptor Helm: closed, fits over any head
  assets/models/weapon-2-0.glb   Rolled Up Newspaper: held like any weapon
  tools/blender/rook.blend       all of them assembled on Rook, to look at or edit
  tools/blender/renders/*.png    only with --render

All positions below are in the game's coordinates (x = the character's left, y = up,
z = forward). The skeleton uses the same bone names and rest positions as js/render/hero.js,
with every bone pointing straight up, so the bone axes line up with the world once exported
and the game's existing walk / swing / fall code can drive these models.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MODELS = os.path.join(ROOT, 'assets', 'models')
BLEND = os.path.join(HERE, 'rook.blend')
RENDERS = os.path.join(HERE, 'renders')

BULK = 1.2
GAME_LIFT = 1.0  # raise to brighten every colour if the model reads too dark in game
HIP_Y, NECK_Y = 1.0, 1.7

# colours sampled from the citizen layers (body 1, head 3, cloth 22, helm 20)
BLUE, BLUE_LIGHT, BLUE_DEEP = '#3e84af', '#7cb1cc', '#3c589b'
NAVY, INK, TEAL = '#1f4266', '#14243c', '#1c5f6f'
HELM, HELM_MID, HELM_LIGHT, HELM_DARK, SLATE = '#474778', '#53538a', '#7070bd', '#22223a', '#566d76'
MAROON, MAROON_DARK, GREEN, CYAN = '#7a4661', '#3b222f', '#4e894e', '#62f0e4'
SASH, SASH_LIGHT, GEM, GEM_LIGHT = '#96a8c9', '#e0e5ef', '#876abb', '#ddd1ec'
BROWN, BROWN_DARK, BOOT = '#4c443f', '#292221', '#2b2838'

# name: (roughness, metallic, emissive colour, emissive strength)
MATERIALS = {
    'skin': (0.64, 0.08, None, 0),
    'armor': (0.54, 0.16, None, 0),
    'helm': (0.44, 0.22, None, 0),
    'cloth': (0.88, 0.0, None, 0),
    'gem': (0.16, 0.2, '#5a3f98', 0.35),
    'glow': (0.4, 0.0, CYAN, 1.5),
}


# ── small vector helpers (game coordinates) ─────────────────────────────────
def V(p):
    return Vector(p)


def B(p):
    """Game (x, y up, z forward) to Blender (x, -z forward, y up)."""
    return Vector((p[0], -p[2], p[1]))


def G(v):
    return Vector((v[0], v[2], -v[1]))


def mix(a, b, t):
    return V(a).lerp(V(b), t)


def add(a, d):
    return V(a) + V(d)


def lin(hex_colour):
    def channel(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    n = int(hex_colour[1:], 16)
    return Vector(channel(((n >> s) & 255) / 255) for s in (16, 8, 0))


def joints(bulk=BULK):
    out = {}
    for key, sx in (('L', 1), ('R', -1)):
        out[key] = {
            'sx': sx,
            'sh': V((sx * 0.31 * bulk, 1.55, -0.01)),
            'el': V((sx * (0.31 * bulk + 0.11), 1.25, -0.012)),
            'hand': V((sx * (0.31 * bulk + 0.19), 0.93, 0.02)),
            'hip': V((sx * 0.135 * bulk, 0.97, 0)),
            'knee': V((sx * (0.135 * bulk + 0.022), 0.54, 0.012)),
            'ankle': V((sx * (0.135 * bulk + 0.032), 0.14, 0)),
        }
    return out


J = joints()
PIECES = []


def take():
    """Hand over everything built since the last call: the pieces of one model."""
    made = PIECES[:]
    PIECES.clear()
    return made


def tree(pieces):
    """One search tree over several pieces, for wrapping details round them."""
    verts, faces = [], []
    for v, f, *_ in pieces:
        base = len(verts)
        verts += [V(p) for p in v]
        faces += [[base + i for i in face] for face in f]
    return BVHTree.FromPolygons(verts, faces)


def piece(verts, faces, colours, mats, weights, smooth=True):
    """
    verts: game-space points; faces: index lists.
    colours: one hex, a list per face, or ('vertex', [linear colour per vertex]).
    mats: one name or a list per face. weights: a bone name or a list of dicts per vertex.
    """
    if isinstance(colours, str):
        colours = [colours] * len(faces)
    if isinstance(mats, str):
        mats = [mats] * len(faces)
    if isinstance(weights, str):
        weights = [{weights: 1.0}] * len(verts)
    PIECES.append((verts, faces, colours, mats, weights, smooth))


def from_bmesh(bm):
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    verts = [v.co.copy() for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    tags = [f.material_index for f in bm.faces]
    return verts, faces, tags


# ── soft body: primitives merged by voxel remesh ────────────────────────────
def blob(c, r, colour, bone, mat='skin'):
    r = (r, r, r) if isinstance(r, (int, float)) else r
    return {'type': 'blob', 'c': V(c), 'r': V(r), 'colour': colour, 'bone': bone, 'mat': mat}


def limb(a, b, ra, rb, colour, bone, mat='skin', flat=1.0):
    return {'type': 'limb', 'a': V(a), 'b': V(b), 'ra': ra, 'rb': rb, 'colour': colour, 'bone': bone, 'mat': mat, 'flat': flat}


def sphere_points(c, r, flat=1.0, subdivisions=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    rx, ry, rz = (r, r, r) if isinstance(r, (int, float)) else r
    for v in bm.verts:
        v.co = Vector((c[0] + v.co.x * rx, c[1] + v.co.y * ry, c[2] + v.co.z * rz * flat))
    out = from_bmesh(bm)
    bm.free()
    return out


def prim_mesh(p):
    if p['type'] == 'blob':
        verts, faces, _ = sphere_points(p['c'], tuple(p['r']))
        return verts, faces
    bm = bmesh.new()
    for centre, radius in ((p['a'], p['ra']), (p['b'], p['rb'])):
        for v in sphere_points(centre, radius, p['flat'], 2)[0]:
            bm.verts.new(v)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    loose = [g for g in res.get('geom_interior', []) if isinstance(g, bmesh.types.BMVert) and g.is_valid]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    verts, faces, _ = from_bmesh(bm)
    bm.free()
    return verts, faces


def distance(p, q):
    if p['type'] == 'blob':
        d, r = q - p['c'], p['r']
        k0 = Vector((d.x / r.x, d.y / r.y, d.z / r.z)).length
        k1 = Vector((d.x / r.x ** 2, d.y / r.y ** 2, d.z / r.z ** 2)).length
        return k0 * (k0 - 1) / k1 if k1 > 1e-9 else -min(r)
    f = p['flat']
    a, b = V((p['a'].x, p['a'].y, p['a'].z / f)), V((p['b'].x, p['b'].y, p['b'].z / f))
    x = V((q.x, q.y, q.z / f))
    ab = b - a
    t = max(0.0, min(1.0, (x - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return ((x - a - ab * t).length - (p['ra'] + (p['rb'] - p['ra']) * t)) * min(1.0, f)


def organic(prims, voxel=0.014, smooth=4, keep=0.2):
    """Union the primitives, remesh into one surface, then colour and weight each vertex."""
    verts, faces = [], []
    for p in prims:
        v, f = prim_mesh(p)
        base = len(verts)
        verts += [B(x) for x in v]
        faces += [[base + i for i in face] for face in f]
    me = bpy.data.meshes.new('tmp')
    me.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new('tmp', me)
    bpy.context.scene.collection.objects.link(obj)
    remesh = obj.modifiers.new('remesh', 'REMESH')
    remesh.mode, remesh.voxel_size = 'VOXEL', voxel
    soften = obj.modifiers.new('smooth', 'SMOOTH')
    soften.factor, soften.iterations = 0.55, smooth
    decimate = obj.modifiers.new('decimate', 'DECIMATE')
    decimate.ratio = keep
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    result = evaluated.to_mesh()
    result.validate()  # remesh + decimate can leave a doubled face
    out_v = [G(v.co) for v in result.vertices]
    out_f = [list(p.vertices) for p in result.polygons]
    evaluated.to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(me)

    colours, weights = [], []
    for q in out_v:
        dist = [distance(p, q) for p in prims]
        near = min(dist)
        colour, total, bones = Vector((0, 0, 0)), 0.0, {}
        for p, d in zip(prims, dist):
            w = math.exp(-(d - near) / 0.005)
            colour += lin(p['colour']) * w
            total += w
            s = math.exp(-(d - near) / 0.04)
            if s > 0.02:
                bones[p['bone']] = max(bones.get(p['bone'], 0), s)
        colours.append(colour / total)
        top = sorted(bones.items(), key=lambda kv: -kv[1])[:4]
        norm = sum(w for _, w in top)
        weights.append({name: w / norm for name, w in top})
    mats = []
    for f in out_f:
        centre = sum((out_v[i] for i in f), Vector()) / len(f)
        mats.append(min(prims, key=lambda p: distance(p, centre))['mat'])
    piece(out_v, out_f, ('vertex', colours), mats, weights)
    return BVHTree.FromPolygons(out_v, out_f)


# ── hard surfaces ───────────────────────────────────────────────────────────
def hull(points, colour, bone, mat='helm', bevel=0.007, edge=None, cuts=1):
    """A faceted solid wrapped around the points, with a highlighted bevel on its edges."""
    bm = bmesh.new()
    for p in points:
        bm.verts.new(V(p))
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    loose = list({g for g in res.get('geom_interior', []) if isinstance(g, bmesh.types.BMVert) and g.is_valid})
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3), verts=bm.verts[:], edges=bm.edges[:])
    for f in bm.faces:
        f.material_index = 0
    if bevel:
        made = bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=bevel, offset_type='OFFSET',
                               segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
        for f in made['faces']:
            f.material_index = 1
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    verts, faces, tags = from_bmesh(bm)
    bm.free()
    light = edge or lighten(colour, 0.28)
    piece(verts, faces, [light if t else colour for t in tags], mat, bone, smooth=False)


def lighten(hex_colour, k):
    """Toward white for k > 0, toward black for k < 0."""
    n = int(hex_colour[1:], 16)
    return '#%02x%02x%02x' % tuple(round(c + (255 - c) * k) if k >= 0 else round(c * (1 + k))
                                   for c in (((n >> s) & 255) for s in (16, 8, 0)))


def frame(axis, hint=(0, 1, 0)):
    w = V(axis).normalized()
    h = V(hint)
    if abs(w.dot(h.normalized())) > 0.95:
        h = V((1, 0, 0))
    u = (h - w * h.dot(w)).normalized()
    return u, w.cross(u), w


def cylinder(centre, axis, r0, r1, length, colour, bone, mat='helm', segments=16, bevel=0.004, edge=None):
    u, v, w = frame(axis)
    points = []
    for end, r in ((-0.5, r0), (0.5, r1)):
        for i in range(segments):
            a = i / segments * math.tau
            points.append(V(centre) + w * (end * length) + (u * math.cos(a) + v * math.sin(a)) * r)
    hull(points, colour, bone, mat, bevel=bevel, edge=edge, cuts=0)


def tube(path, ru, rv, colour, bone, mat='cloth', closed=False, segments=6, hint=(0, 1, 0)):
    """Sweep an ellipse along a path; rv is measured along `hint`."""
    path = [V(p) for p in path]
    n = len(path)
    verts, faces = [], []
    for i, p in enumerate(path):
        before = path[(i - 1) % n] if closed or i else p
        after = path[(i + 1) % n] if closed or i < n - 1 else p
        t = (after - before).normalized()
        h = V(hint)
        if abs(t.dot(h)) > 0.95:
            h = V((1, 0, 0))
        v = (h - t * h.dot(t)).normalized()
        u = t.cross(v)
        for k in range(segments):
            a = k / segments * math.tau
            verts.append(p + u * (math.cos(a) * ru) + v * (math.sin(a) * rv))
    for i in range(n if closed else n - 1):
        for k in range(segments):
            a, b = i * segments + k, i * segments + (k + 1) % segments
            c, d = ((i + 1) % n) * segments + (k + 1) % segments, ((i + 1) % n) * segments + k
            faces.append([a, b, c, d])
    if not closed:
        faces.append([k for k in range(segments)][::-1])
        faces.append([(n - 1) * segments + k for k in range(segments)])
    closed_solid(verts, faces, [colour] * len(faces), mat, bone)


def closed_solid(verts, faces, colours, mat, bone, smooth=True):
    """Make a closed shape's normals point outward before adding it."""
    bm = bmesh.new()
    made = [bm.verts.new(V(p)) for p in verts]
    palette = []
    for f, c in zip(faces, colours):
        face = bm.faces.new([made[i] for i in f])
        if c not in palette:
            palette.append(c)
        face.material_index = palette.index(c)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    v, f, tags = from_bmesh(bm)
    bm.free()
    piece(v, f, [palette[t] for t in tags], mat, bone, smooth)


def shell(a, b, ra, rb, spread, facing, colour, bone, rim=None, thick=0.016, mat='armor', t0=0.0, t1=1.0, taper=0.25):
    """A curved armour plate wrapped partly around a limb."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    u = (V(facing) - d * V(facing).dot(d)).normalized()
    v = d.cross(u)
    rows, cols = 8, 12
    verts, faces, colours = [], [], []
    for layer in (1, 0):
        for i in range(rows + 1):
            k = i / rows
            t = t0 + (t1 - t0) * k
            r = ra + (rb - ra) * t + layer * thick
            half = math.radians(spread) * (1 - taper * k)
            for j in range(cols + 1):
                ang = -half + 2 * half * j / cols
                verts.append(a.lerp(b, t) + (u * math.cos(ang) + v * math.sin(ang)) * r)
    stride, layer_size = cols + 1, (rows + 1) * (cols + 1)
    light = rim or lighten(colour, 0.35)
    for off in (0, layer_size):
        for i in range(rows):
            for j in range(cols):
                n = off + i * stride + j
                faces.append([n, n + 1, n + stride + 1, n + stride])
                edge = i in (0, rows - 1) or j in (0, cols - 1)
                colours.append(light if edge and off == 0 else colour)
    border = [j for j in range(cols + 1)] + [i * stride + cols for i in range(1, rows + 1)]
    border += [rows * stride + j for j in range(cols - 1, -1, -1)] + [i * stride for i in range(rows - 1, 0, -1)]
    for i, n in enumerate(border):
        m = border[(i + 1) % len(border)]
        faces.append([n, m, m + layer_size, n + layer_size])
        colours.append(light)
    closed_solid(verts, faces, colours, mat, bone)


def cap(centre, radius, axis, polar, colour, bone, rim=None, thick=0.018, mat='armor', squash=(1, 1, 1)):
    """A domed plate: part of a sphere opening away from `axis`."""
    u, v, w = frame(axis)
    rows, cols = 5, 20
    verts, faces, colours = [], [], []
    for layer in (1, 0):
        r = radius + layer * thick
        for i in range(rows + 1):
            p = math.radians(polar) * i / rows
            for j in range(cols):
                a = j / cols * math.tau
                d = (u * math.cos(a) + v * math.sin(a)) * math.sin(p) + w * math.cos(p)
                verts.append(V(centre) + Vector((d.x * squash[0], d.y * squash[1], d.z * squash[2])) * r)
    layer_size = (rows + 1) * cols
    light = rim or lighten(colour, 0.35)
    for off in (0, layer_size):
        for i in range(rows):
            for j in range(cols):
                n, m = off + i * cols + j, off + i * cols + (j + 1) % cols
                faces.append([n, m + cols, n + cols] if i == 0 else [n, m, m + cols, n + cols])
                colours.append(light if i == rows - 1 and off == 0 else colour)
    for j in range(cols):
        n, m = rows * cols + j, rows * cols + (j + 1) % cols
        faces.append([n, m, m + layer_size, n + layer_size])
        colours.append(light)
    # the first row of each layer collapses to a pole
    for j in range(cols):
        for p in (0, layer_size):
            verts[p + j] = verts[p]
    faces, colours = weld_degenerate(verts, faces, colours)
    closed_solid(verts, faces, colours, mat, bone)


def weld_degenerate(verts, faces, colours):
    """Point repeated positions at one index and drop faces that collapse."""
    first, remap = {}, []
    for i, p in enumerate(verts):
        key = (round(p[0], 6), round(p[1], 6), round(p[2], 6))
        remap.append(first.setdefault(key, i))
    out_f, out_c, seen = [], [], set()
    for f, c in zip(faces, colours):
        g = []
        for i in f:
            if remap[i] not in g:
                g.append(remap[i])
        key = frozenset(g)
        if len(g) >= 3 and key not in seen:
            seen.add(key)
            out_f.append(g)
            out_c.append(c)
    return out_f, out_c


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def inside(p, poly):
    hit = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            hit = not hit
    return hit


def surface_z(bvh, x, y, side):
    hit = bvh.ray_cast(Vector((x, y, side * 0.9)), Vector((0, 0, -side)))[0]
    if hit is None:
        hit = bvh.find_nearest(Vector((x, y, 0.0)))[0]
    return hit.z


def plate(bvh, outline, colour, bone='torso', offset=0.016, depth=0.035, side=1, rim=0.011, mat='armor'):
    """
    Armour drawn as a 2D outline (as seen from the front or back) and wrapped onto the body.
    The rim is lit on upper edges and shaded on lower ones, like the pixel art.
    """
    poly = [Vector(p) for p in outline]
    if area(poly) < 0:
        poly.reverse()
    dense = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        steps = max(1, math.ceil((b - a).length / 0.016))
        dense += [a.lerp(b, i / steps) for i in range(steps)]
    n = len(dense)
    inset = []
    for i, p in enumerate(dense):
        e1, e2 = (p - dense[i - 1]).normalized(), (dense[(i + 1) % n] - p).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        bis = (n1 + n2).normalized()
        inset.append(p + bis * (rim / max(0.45, bis.dot(n1))))
    points = dense + inset
    xs, ys = [p.x for p in poly], [p.y for p in poly]
    step = 0.022
    y = min(ys) + step / 2
    while y < max(ys):
        x = min(xs) + step / 2
        while x < max(xs):
            q = Vector((x, y))
            if inside(q, inset) and min((q - p).length for p in inset) > 0.009:
                points.append(q)
            x += step
        y += step
    edges = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % n) for i in range(n)]
    out = delaunay_2d_cdt(points, edges, [list(range(n))], 1, 1e-6)
    flat, tris = out[0], [list(t) for t in out[2]]
    for t in tris:
        if area([flat[i] for i in t]) < 0:
            t.reverse()
    zs = [surface_z(bvh, p.x, p.y, side) * side for p in flat]
    near = [set() for _ in flat]
    for t in tris:
        for i in t:
            near[i].update(t)
    soft = zs[:]
    for _ in range(4):
        soft = [sum(soft[j] for j in near[i]) / len(near[i]) if near[i] else soft[i] for i in range(len(soft))]
    zs = [(max(a, b) + offset) * side for a, b in zip(zs, soft)]
    count = len(flat)
    verts = [Vector((p.x, p.y, z)) for p, z in zip(flat, zs)]
    verts += [Vector((p.x, p.y, z - side * depth)) for p, z in zip(flat, zs)]
    light, shade = lighten(colour, 0.42), lighten(colour, -0.38)

    def rim_colour(centre):
        best = None
        for a, b in zip(dense, dense[1:] + dense[:1]):
            ab = b - a
            t = max(0.0, min(1.0, (centre - a).dot(ab) / max(ab.length_squared, 1e-12)))
            d = (centre - a - ab * t).length
            if best is None or d < best[0]:
                best = (d, -ab.normalized().x)  # y of the outward normal
        return light if best[1] > -0.15 else shade

    faces, colours, directed = [], [], set()
    for t in tris:
        centre = (flat[t[0]] + flat[t[1]] + flat[t[2]]) / 3
        faces.append(t if side > 0 else t[::-1])
        colours.append(colour if inside(centre, inset) else rim_colour(centre))
        for i in range(3):
            directed.add((t[i], t[(i + 1) % 3]))
    for a, b in directed:
        if (b, a) not in directed:
            wall = [a, a + count, b + count, b]
            faces.append(wall if side > 0 else wall[::-1])
            colours.append(shade)
    piece(verts, faces, colours, mat, bone)


def both(outline):
    return [outline, [(-x, y) for x, y in outline]]


def around(bvh, y, off, steps=40, wobble=0.0, phase=0.0):
    """A closed path hugging the body at height y."""
    path = []
    for i in range(steps):
        a = i / steps * math.tau
        d = Vector((math.sin(a), 0, math.cos(a)))
        yy = y + wobble * math.sin(a * 2 + phase)
        hit = bvh.ray_cast(Vector((0, yy, 0)) + d * 0.8, -d)[0]
        r = Vector((hit.x, hit.z)).length if hit else 0.19
        path.append((a, r, yy))
    radii = [r for _, r, _ in path]
    for _ in range(3):
        radii = [max(radii[i], (radii[i - 1] + radii[i] + radii[(i + 1) % steps]) / 3) for i in range(steps)]
    return [Vector((math.sin(a) * (r + off), yy, math.cos(a) * (r + off))) for (a, _, yy), r in zip(path, radii)]


# ── the character ───────────────────────────────────────────────────────────
def body():
    """Citizen body 1: the synthetic torso, arms, legs and boots. The helm stands in for a head."""
    b = BULK
    torso = [
        blob((0, 1.0, 0), (0.162 * b, 0.112, 0.122), NAVY, 'hips'),
        limb((0, 1.06, 0), (0, 1.24, 0.004), 0.156 * b, 0.172 * b, NAVY, 'torso', flat=0.78),
        blob((0, 1.385, 0), (0.266 * b, 0.205, 0.168), NAVY, 'torso'),
        limb((-0.19 * b, 1.52, -0.012), (0.19 * b, 1.52, -0.012), 0.103, 0.103, BLUE_DEEP, 'torso', flat=0.95),
        limb((0, 1.63, -0.03), (0.2 * b, 1.545, -0.022), 0.072, 0.08, BLUE_DEEP, 'torso'),
        limb((0, 1.63, -0.03), (-0.2 * b, 1.545, -0.022), 0.072, 0.08, BLUE_DEEP, 'torso'),
        limb((0, 1.6, -0.012), (0, 1.72, -0.006), 0.092, 0.074, NAVY, 'torso'),
        limb((0, 1.72, -0.006), (0, 1.85, 0), 0.074, 0.072, NAVY, 'head'),
    ]
    for sx in (-1, 1):
        torso.append(blob((sx * 0.11 * b, 1.43, 0.07), (0.118 * b, 0.092, 0.08), NAVY, 'torso'))
    torso_bvh = organic(torso, voxel=0.013, smooth=5, keep=0.16)

    for key, upper, lower in (('L', 'armL', 'elbowL'), ('R', 'armR', 'elbowR')):
        j = J[key]
        sx, sh, el, hand = j['sx'], j['sh'], j['el'], j['hand']
        half = mix(el, hand, 0.45)
        organic([
            blob(add(sh, (sx * 0.012, -0.012, 0)), (0.128, 0.126, 0.12), BLUE_DEEP, upper),
            limb(sh, mix(sh, el, 0.9), 0.112, 0.08, BLUE_DEEP, upper),
            blob(add(mix(sh, el, 0.52), (0, 0, 0.026)), (0.088, 0.12, 0.084), BLUE, upper),
            blob(add(mix(sh, el, 0.42), (sx * 0.01, 0, -0.034)), (0.082, 0.12, 0.076), BLUE_DEEP, upper),
        ], voxel=0.011, smooth=3, keep=0.12)
        organic([
            limb(mix(el, hand, 0.1), half, 0.086, 0.092, BLUE, lower),
            limb(half, hand, 0.092, 0.058, BLUE, lower),
        ], voxel=0.011, smooth=3, keep=0.12)
        joint, faces, _ = sphere_points(el, 0.077)
        piece(joint, faces, INK, 'skin', upper)
        palm = [
            blob(add(hand, (0, -0.05, 0.012)), (0.066, 0.088, 0.08), BLUE, lower),
            limb(add(hand, (0, -0.03, 0.012)), add(hand, (0, 0.03, 0.005)), 0.054, 0.056, BLUE, lower),
            limb(add(hand, (0, -0.098, 0.012)), add(hand, (-sx * 0.022, -0.152, 0.048)), 0.052, 0.036, BLUE_DEEP, lower),
            limb(add(hand, (-sx * 0.038, -0.02, 0.056)), add(hand, (-sx * 0.064, -0.094, 0.09)), 0.031, 0.023, BLUE, lower),
        ]
        if sx < 0:  # the right palm; grip() wraps the fingers round what Rook carries
            palm = [blob(add(hand, (0, -0.03, 0.012)), (0.058, 0.056, 0.058), BLUE, lower), palm[1]]
        organic(palm, voxel=0.007, smooth=2, keep=0.1)

    for key, upper, lower in (('L', 'legL', 'kneeL'), ('R', 'legR', 'kneeR')):
        j = J[key]
        hip, knee, ankle = j['hip'], j['knee'], j['ankle']
        organic([
            limb(hip, knee, 0.088 * b, 0.068 * b, NAVY, upper),
            blob(add(knee, (0, 0, 0.008)), 0.07 * b, BLUE_DEEP, lower),
            limb(knee, mix(knee, ankle, 0.6), 0.068 * b, 0.062, NAVY, lower),
            limb(mix(knee, ankle, 0.48), ankle, 0.1 * b, 0.088, BOOT, lower, 'armor'),
            blob(add(ankle, (0, -0.012, -0.012)), 0.09, BOOT, lower, 'armor'),
            limb((ankle.x, 0.095, 0.012), (ankle.x * 1.06, 0.078, 0.152), 0.09, 0.076, BOOT, lower, 'armor'),
        ], voxel=0.013, smooth=4, keep=0.13)
    return torso_bvh


def chest(bvh):
    # front
    for o in both([(0.032, 1.588), (0.12, 1.622), (0.25, 1.607), (0.325, 1.565), (0.25, 1.549), (0.12, 1.552), (0.04, 1.54)]):
        plate(bvh, o, BLUE_LIGHT, offset=0.024)
    for o in both([(0.014, 1.522), (0.06, 1.536), (0.19, 1.532), (0.285, 1.502), (0.298, 1.43), (0.245, 1.365), (0.15, 1.33), (0.06, 1.346), (0.014, 1.39)]):
        plate(bvh, o, BLUE, offset=0.028, rim=0.014)
    for o in both([(0.088, 1.318), (0.16, 1.312), (0.238, 1.344), (0.215, 1.292), (0.19, 1.294), (0.172, 1.262), (0.15, 1.286), (0.1, 1.262)]):
        plate(bvh, o, BLUE_LIGHT, offset=0.012, rim=0.006)
    plate(bvh, [(-0.045, 1.335), (0, 1.352), (0.045, 1.335), (0.132, 1.25), (0.118, 1.168), (-0.118, 1.168), (-0.132, 1.25)], BLUE, offset=0.024, rim=0.013)
    plate(bvh, [(-0.013, 1.51), (0.013, 1.51), (0.022, 1.38), (0, 1.328), (-0.022, 1.38)], BLUE_LIGHT, offset=0.018, rim=0.006)
    for i in range(3):
        dy = -i * 0.036
        for o in both([(0.146, 1.246 + dy), (0.198, 1.266 + dy), (0.198, 1.244 + dy), (0.146, 1.224 + dy)]):
            plate(bvh, o, BLUE_DEEP, offset=0.012, rim=0.005, depth=0.025)
    # back
    for o in both([(0.036, 1.584), (0.19, 1.59), (0.29, 1.525), (0.255, 1.41), (0.12, 1.355), (0.036, 1.385)]):
        plate(bvh, o, BLUE_DEEP, offset=0.024, side=-1, rim=0.014)
    for o in both([(0.045, 1.318), (0.17, 1.33), (0.13, 1.18), (0.045, 1.18)]):
        plate(bvh, o, BLUE, offset=0.018, side=-1)
    for i, y in enumerate((1.545, 1.47, 1.395, 1.32, 1.245, 1.185)):
        w = 0.03 - i * 0.002
        plate(bvh, [(-w * 0.75, y + 0.03), (w * 0.75, y + 0.03), (w, y - 0.006), (0, y - 0.03), (-w, y - 0.006)], BLUE_LIGHT, offset=0.034, side=-1, rim=0.006)
    # maroon collar behind the shoulders
    for sx in (-1, 1):
        hull([(sx * x, y, z) for x, y, z in ((0.055, 1.655, -0.075), (0.255, 1.60, -0.03), (0.275, 1.545, -0.075), (0.2, 1.54, -0.155),
                                              (0.055, 1.56, -0.165), (0.065, 1.69, -0.12), (0.15, 1.635, -0.135))], MAROON_DARK, 'torso', 'armor', edge=MAROON)
    # neck cables and the pale throat bristles
    for sx in (-1, 1):
        tube([(sx * 0.062, 1.815, 0.025), (sx * 0.07, 1.74, 0.052), (sx * 0.045, 1.66, 0.075), (sx * 0.03, 1.59, 0.11)], 0.012, 0.012, TEAL, 'torso', 'skin', hint=(1, 0, 0))
    hull([(-0.036, 1.735, 0.062), (0.036, 1.735, 0.062), (-0.028, 1.725, 0.045), (0.028, 1.725, 0.045), (0, 1.605, 0.118), (0, 1.665, 0.108)],
         BLUE_LIGHT, 'torso', 'skin', bevel=0.003, edge=SASH_LIGHT, cuts=0)


def trousers():
    """Citizen cloth 22 covers hips and legs, down to the boot tops."""
    b = BULK
    organic([blob((0, 1.0, 0), (0.19 * b, 0.135, 0.152), BROWN, 'hips', 'cloth')], voxel=0.013, smooth=3, keep=0.14)
    for key, upper, lower in (('L', 'legL', 'kneeL'), ('R', 'legR', 'kneeR')):
        j = J[key]
        hip, knee, ankle = j['hip'], j['knee'], j['ankle']
        organic([
            limb(add(hip, (0, 0.015, 0)), knee, 0.108 * b, 0.089 * b, BROWN, upper, 'cloth'),
            blob(add(knee, (0, 0, 0.008)), 0.09 * b, BROWN, lower, 'cloth'),
            limb(knee, mix(knee, ankle, 0.5), 0.09 * b, 0.092, BROWN, lower, 'cloth'),
            blob(add(mix(knee, ankle, 0.25), (0, 0, -0.016)), (0.092 * b, 0.12, 0.096 * b), BROWN, lower, 'cloth'),
        ], voxel=0.013, smooth=4, keep=0.13)


def pockets():
    for key in ('L', 'R'):
        j = J[key]
        shell(j['hip'], j['knee'], 0.129, 0.109, 36, (j['sx'] * 0.8, 0, 0.6), BROWN_DARK, 'leg' + key, rim=BROWN, mat='cloth', t0=0.3, t1=0.66, thick=0.014)


def waist(bvh):
    """The sash, belt, gem buckle and pouches."""
    for i, (y, off, colour) in enumerate(((1.16, 0.02, SASH), (1.122, 0.027, SASH_LIGHT), (1.086, 0.022, SASH))):
        tube(around(bvh, y, off, wobble=0.007, phase=i * 1.7), 0.016, 0.024, colour, 'torso', 'cloth', closed=True)
    belt = around(bvh, 1.032, 0.02)
    tube(belt, 0.014, 0.029, BROWN, 'hips', 'cloth', closed=True)
    for i in (3, 7, 13, 20, 27, 33, 37):
        p = belt[i]
        out = Vector((p.x, 0, p.z)).normalized()
        tube([p + out * 0.015 + Vector((0, 0.044, 0)), p + out * 0.017 - Vector((0, 0.044, 0))], 0.012, 0.007, BROWN_DARK, 'hips', hint=out)
    for i in (5, 35):
        p = belt[i]
        out = Vector((p.x, 0, p.z)).normalized()
        cylinder(p + out * 0.012, out, 0.021, 0.021, 0.014, BLUE_DEEP, 'hips', 'armor')
    # the faceted purple buckle
    front = belt[0].z
    for sx in (-1,1):
        block((sx*.098,1.032,front+.012),(.013,.039,.015),'#ddad55','hips','armor')
        for y in (1.005,1.059):
            cylinder((sx*.098,y,front+.029),(0,0,1),.008,.008,.005,SLATE,'hips','armor',segments=10,bevel=0)
    outline = ((-0.092, 0.026), (-0.058, 0.062), (0.058, 0.062), (0.092, 0.026), (0.092, -0.026), (0.058, -0.062), (-0.058, -0.062), (-0.092, -0.026))
    hull([(x, 1.032 + y, front + 0.008) for x, y in outline] + [(x * 0.72, 1.032 + y * 0.7, front + 0.052) for x, y in outline], GEM, 'hips', 'gem', bevel=0.004, edge=GEM_LIGHT)
    for dx, w in ((-0.022, 0.011), (0.012, 0.006)):
        hull([(dx - w, 1.006, front + 0.054), (dx + w, 1.006, front + 0.054), (dx + 0.036 + w, 1.058, front + 0.054), (dx + 0.036 - w, 1.058, front + 0.054),
              (dx + 0.018, 1.032, front + 0.048)], GEM_LIGHT, 'hips', 'gem', bevel=0, cuts=0)
    # hip pouches
    for sx in (-1, 1):
        hull([(sx * x, y, z) for x in (0.185, 0.272) for y in (0.9, 1.0) for z in (-0.06, 0.07)] + [(sx * 0.287, 0.95, 0.0)], BROWN_DARK, 'hips', 'cloth', bevel=0.014, edge=BROWN)


def limbs():
    for key in ('L', 'R'):
        j = J[key]
        sx, sh, el, hand = j['sx'], j['sh'], j['el'], j['hand']
        upper, lower = 'arm' + key, 'elbow' + key
        # shoulder, upper arm and forearm plates
        cap(add(sh, (sx * 0.012, -0.006, 0)), 0.134, (sx * 0.7, 0.72, 0.0), 68, BLUE_DEEP, upper, rim=BLUE_LIGHT)
        cap(add(sh, (sx * 0.022, 0.01, 0.008)), 0.146, (sx * 0.62, 0.78, 0.1), 38, BLUE, upper, rim=BLUE_LIGHT, thick=0.012)
        shell(sh, el, 0.113, 0.09, 52, (sx * 0.55, 0, 1), BLUE, upper, rim=BLUE_LIGHT, t0=0.36, t1=0.8, taper=0.35)
        shell(el, hand, 0.099, 0.081, 112, (sx, 0.1, 0.25), BLUE, lower, rim=BLUE_LIGHT, t0=0.17, t1=0.8, taper=0.45)
        axis = (hand - el).normalized()
        side = (V((sx, 0.1, 0.45)) - axis * V((sx, 0.1, 0.45)).dot(axis)).normalized()
        tube([mix(el, hand, t) + side * (0.121 - t * 0.022) for t in (0.22, 0.38, 0.54, 0.7)], 0.008, 0.008, BLUE_LIGHT, lower, 'armor', hint=(1, 0, 0))
        u, v, w = frame(axis, (0, 0, 1))
        for t, r, thick, colour in ((0.84, 0.072, 0.016, BLUE_DEEP), (0.1, 0.092, 0.013, HELM_DARK if sx > 0 else TEAL)):
            ring = [mix(el, hand, t) + (u * math.cos(i / 20 * math.tau) + v * math.sin(i / 20 * math.tau)) * r for i in range(20)]
            tube(ring, thick, thick, colour, lower, 'armor', closed=True, hint=axis)
        if sx > 0:  # the black elbow joint on the left arm
            for dy, dz in ((0.025, 0.0), (-0.025, -0.01)):
                cylinder(add(el, (0.094, dy, dz + 0.02)), (1, 0.15, 0.3), 0.038, 0.03, 0.034, HELM_DARK, lower, edge=SLATE)
        if sx > 0:  # knuckle plate
            cap(add(hand, (sx * 0.012, -0.045, 0.014)), 0.062, (sx, 0.05, 0.1), 46, BLUE_DEEP, lower, rim=BLUE_LIGHT, thick=0.008)

        knee, ankle = j['knee'], j['ankle']
        lower_leg = 'knee' + key
        leg_axis = (ankle - knee).normalized()
        u, v, w = frame(leg_axis, (0, 0, 1))
        ring = [mix(knee, ankle, 0.52) + (u * math.cos(i / 20 * math.tau) + v * math.sin(i / 20 * math.tau)) * 0.116 for i in range(20)]
        tube(ring, 0.017, 0.017, BLUE_DEEP, lower_leg, 'armor', closed=True, hint=leg_axis)
        shell(mix(knee, ankle, 0.58), add(ankle, (0, -0.02, 0)), 0.115, 0.098, 44, (0, 0, 1), BLUE, lower_leg, rim=BLUE_LIGHT, thick=0.012)
        cap((ankle.x * 1.055, 0.062, 0.118), 0.094, (0, 0.75, 0.66), 56, SLATE, lower_leg, thick=0.008, squash=(0.96, 0.82, 1.18))
        x = ankle.x * 1.035
        hull([(x + dx, y, z) for dx, y, z in ((-0.1, 0.0, -0.1), (0.1, 0.0, -0.1), (-0.095, 0.045, -0.1), (0.095, 0.045, -0.1),
                                              (-0.098, 0.0, 0.19), (0.098, 0.0, 0.19), (-0.07, 0.0, 0.25), (0.07, 0.0, 0.25), (-0.085, 0.045, 0.2), (0.085, 0.045, 0.2))],
             BROWN_DARK, lower_leg, 'cloth', bevel=0.01, edge=SLATE)


def head_point(p):
    return Vector((p[0], 1.972 + p[1], p[2] - 0.008))


# One side of the helmet shell, relative to the middle of the head; the other side is mirrored.
HELM_POINTS = {
    'c0': (0, 0.25, -0.285), 'c1': (0, 0.328, -0.08), 'c2': (0, 0.24, 0.165), 'c3': (0, 0.012, 0.29),
    'c4': (0, -0.155, 0.28), 'c5': (0, -0.195, 0.272), 'c6': (0, -0.29, 0.222), 'c7': (0, -0.19, 0.12),
    'c8': (0, -0.12, -0.02), 'c9': (0, -0.075, -0.2), 'c10': (0, 0.085, -0.295),
    's1': (0.245, 0.29, -0.2), 's2': (0.105, 0.228, 0.14), 's3': (0.098, 0.028, 0.258), 's4': (0.2, 0.025, 0.095),
    's5': (0.228, 0.095, -0.1), 's6': (0.125, 0.27, -0.28), 's7': (0.16, 0.012, 0.19), 's8': (0.13, 0.025, 0.235),
    's9': (0.078, -0.152, 0.246), 's10': (0.098, -0.155, 0.218), 's11': (0.064, -0.2, 0.226), 's12': (0.168, -0.098, 0.07),
    's13': (0.188, -0.008, -0.04), 's14': (0.16, 0.1, -0.255), 's15': (0.115, -0.06, -0.175), 's16': (0.098, -0.12, 0.0),
    'm1': (0.098, -0.07, 0.262), 'm2': (0.128, -0.075, 0.237), 'm3': (0.156, -0.08, 0.19), 'f': (0.062, -0.15, 0.258),
}
HELM_PANELS = (
    ('crown_back', ('c0', 's6', 's1', 'c1')), ('crown_front', ('c1', 's1', 's2', 'c2')),
    ('brow', ('c2', 's2', 's3', 'c3')), ('nose', ('c3', 's3', 'm1', 'f', 'c4')),
    ('blade', ('s3', 's8', 'm2', 's9', 'f', 'm1')), ('vent', ('s8', 's7', 'm3', 's10', 's9', 'm2')),
    ('cheek', ('s3', 's4', 's12', 's10', 'm3', 's7', 's8')), ('side', ('s2', 's1', 's5', 's4', 's3')),
    ('temple', ('s1', 's6', 's14', 's5')), ('back', ('c0', 'c10', 's14', 's6')), ('nape', ('c10', 'c9', 's15', 's14')),
    ('band', ('c4', 'f', 's9', 's10', 's11', 'c5')), ('chin', ('c5', 's11', 'c6')),
    ('under', ('s12', 's16', 'c7', 'c6', 's11', 's10')), ('jaw', ('s4', 's5', 's13', 's12')),
    ('ear', ('s5', 's14', 's15', 's13')),
    ('neck', ('s12', 's13', 's15', 's16')), ('neck', ('s15', 'c9', 'c8', 's16')), ('neck', ('s16', 'c8', 'c7')),
)
HELM_COLOURS = {
    'crown_back': '#33335a', 'crown_front': '#7c7cc6', 'brow': '#5a5a98', 'nose': '#6464a4', 'blade': '#678590',
    'vent': '#111c24', 'cheek': '#54548e', 'side': '#703c56', 'temple': '#38385e', 'back': '#4e4e84', 'nape': '#38385e',
    'band': '#b46c98', 'chin': '#678590', 'under': '#38385e', 'jaw': '#60609e', 'ear': '#38385e', 'neck': '#141e2a',
}


def helm_shell():
    """One closed shell: a coarse cage, subdivided with creased panel edges, then grooved."""
    names = list(dict.fromkeys(name for name, _ in HELM_PANELS))
    bm = bmesh.new()
    made = {}

    def vert(name, sx):
        x, y, z = HELM_POINTS[name]
        key = (name, 1 if x == 0 else sx)
        if key not in made:
            made[key] = bm.verts.new(head_point((x * sx, y, z)))
        return made[key]

    for panel, corners in HELM_PANELS:
        for sx in (1, -1):
            loop = [vert(n, sx) for n in corners]
            if sx < 0:
                loop.reverse()
            bm.faces.new(loop).material_index = names.index(panel)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    crease = bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        e[crease] = 0.82 if len({f.material_index for f in e.link_faces}) > 1 else 0.0
    me = bpy.data.meshes.new('helm')
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new('helm', me)
    bpy.context.scene.collection.objects.link(obj)
    subdivide = obj.modifiers.new('subdivide', 'SUBSURF')
    subdivide.levels = subdivide.render_levels = 2
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    bm = bmesh.new()
    bm.from_mesh(evaluated.to_mesh())
    evaluated.to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(me)

    count = len(names)
    bm.normal_update()
    for i in range(count):
        region = [f for f in bm.faces if f.material_index == i]
        assert region, 'lost helmet panel ' + names[i]
        for f in bmesh.ops.inset_region(bm, faces=region, thickness=0.0045, depth=0.0046, use_even_offset=True, use_boundary=True)['faces']:
            f.material_index = count + i
        bm.normal_update()
    colours = []
    for f in bm.faces:
        name = names[f.material_index % count]
        colour = HELM_COLOURS[name]
        if f.material_index >= count:  # the bevel round a panel: lit above, dark below
            if name == 'side':
                colour = '#b5689c' if f.normal.y < 0.2 else MAROON_DARK
            else:
                colour = lighten(colour, 0.28 if f.normal.y > 0.2 else -0.5)
        colours.append(colour)
    verts, faces, _ = from_bmesh(bm)
    bm.free()
    piece(verts, faces, colours, 'helm', 'head')
    return BVHTree.FromPolygons(verts, faces)


def spline(points, per=6):
    """A smooth curve through the points."""
    points = [V(p) for p in points]
    out = []
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        for k in range(per):
            t = k / per
            out.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t ** 2 + (b * 3 - a - c * 3 + d) * t ** 3) * 0.5)
    return out + [points[-1]]


def block(centre, half, colour, bone='head', mat='helm', bevel=0.006):
    c = V(centre)
    hull([c + Vector((x * half[0], y * half[1], z * half[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)],
         colour, bone, mat, bevel=bevel, cuts=0)


def helm():
    """The closed insect helmet: one round lens in the middle of the face, and no eyes showing."""
    shape = helm_shell()

    def on_surface(points, lift):
        out = []
        for p in points:
            hit, normal, _, _ = shape.find_nearest(p)
            out.append(hit + normal * lift)
        return out

    def at(name, sx):
        x, y, z = HELM_POINTS[name]
        return head_point((x * sx, y, z))

    for sx in (-1, 1):
        # painted teal trim along the top of each red side panel
        middle = sum((at(n, sx) for n in ('s1', 's2', 's3', 's4', 's5')), Vector()) / 5
        corner = at('s2', sx)
        route = [corner.lerp(at('s3', sx), 0.5), corner, corner.lerp(at('s1', sx), 0.55)]
        route = [p + (middle - p).normalized() * 0.024 for p in route]
        tube(on_surface(spline(route, 8), 0.003), 0.0062, 0.0062, '#48b4b8', 'head', 'armor', hint=(1, 0, 0))
        # ribs across the side vents
        inner = spline([at(n, sx) for n in ('s8', 'm2', 's9')], 12)
        outer = spline([at(n, sx) for n in ('s7', 'm3', 's10')], 12)
        for k in (3, 7, 11, 15, 19):
            tube(on_surface([inner[k].lerp(outer[k], t / 4) for t in range(5)], 0.002), 0.0043, 0.0043, '#34545f', 'head', 'helm')

    # the lens: a single round barrel standing out of the middle of the face
    base = shape.ray_cast(head_point((0, 0.108, 0.7)), Vector((0, 0, -1)))[0]
    axis = Vector((0, 0, 1))
    for along, radius, length, colour in ((-0.012, 0.09, 0.062, '#26343e'), (0.048, 0.069, 0.07, '#2d505e'),
                                          (0.098, 0.084, 0.036, '#3d6a78'), (0.117, 0.06, 0.006, '#0c161c')):
        cylinder(base + axis * along, axis, radius, radius, length, colour, 'head', segments=28, bevel=0.0045 if length > 0.01 else 0)
    ring = [base + axis * 0.121 + Vector((math.cos(i / 28 * math.tau), math.sin(i / 28 * math.tau), 0)) * 0.047 for i in range(28)]
    tube(ring, 0.0042, 0.0042, '#2f737c', 'head', 'armor', closed=True, hint=(0, 0, 1))
    for i in range(8):
        a = i * math.tau / 8
        p = base + Vector((.071*math.cos(a),.071*math.sin(a),.118))
        cylinder(p,axis,.006,.006,.009,SLATE,'head','armor',segments=8,bevel=0)
    hull([base + Vector((math.cos(i / 24 * math.tau) * 0.029, math.sin(i / 24 * math.tau) * 0.037, z)) for i in range(24) for z in (0.119, 0.124)],
         CYAN, 'head', 'glow', bevel=0, cuts=0)
    for sx in (-1, 1):
        block(base + Vector((sx * 0.097, 0.043, 0.006)), (0.018, 0.019, 0.032), SLATE)
        block(base + Vector((sx * 0.099, -0.025, -0.002)), (0.017, 0.016, 0.03), SLATE)
    block(base + Vector((0, -0.099, 0.008)), (0.044, 0.012, 0.024), '#26343e')

    # green cable looping out behind the right side
    route = [head_point(p) for p in ((-0.15, 0.13, -0.18), (-0.255, 0.095, -0.205), (-0.288, 0.0, -0.182), (-0.256, -0.085, -0.142), (-0.18, -0.105, -0.102), (-0.085, -0.082, -0.075))]
    tube(spline(route, 6), 0.024, 0.024, GREEN, 'head', 'cloth', segments=10, hint=(1, 0, 0))
    for a, b in ((route[0], route[1]), (route[-1], route[-2])):
        cylinder(a.lerp(b, 0.45), b - a, 0.031, 0.031, 0.028, HELM_DARK, 'head', segments=14, edge=SLATE)


# ── the rolled-up newspaper ─────────────────────────────────────────────────
# Where Rook's right arm points while carrying it, as in the portrait.
CARRY_UPPER = (-0.62, -0.74, 0.18)
CARRY_FORE = (-0.05, 0.92, 0.38)
LOW, HIGH = -0.17, 0.54  # the roll, measured from the grip
PROFILE = ((LOW, 0.041), (-0.05, 0.035), (0.07, 0.038), (0.19, 0.06), (0.34, 0.082), (0.48, 0.086), (HIGH, 0.07))


def three_angles(q):
    """A rotation as the x, y, z angles Three.js uses."""
    m = q.to_matrix()
    return [math.atan2(-m[1][2], m[2][2]), math.asin(max(-1.0, min(1.0, m[0][2]))), math.atan2(-m[0][1], m[0][0])]


def carry_pose():
    """Everything about the way Rook carries the paper, worked out from the two arm directions."""
    j = J['R']
    upper, fore = j['el'] - j['sh'], j['hand'] - j['el']
    shoulder = upper.normalized().rotation_difference(V(CARRY_UPPER).normalized())
    elbow = fore.normalized().rotation_difference(shoulder.inverted() @ V(CARRY_FORE).normalized())
    turn = shoulder @ elbow
    elbow_at = j['sh'] + shoulder @ (j['el'] - j['sh'])
    socket = j['hand'] + Vector((0, -0.062, 0.016))  # where hero.js hangs a held item
    first, last = Vector((0.6, 0.57, -0.54)).normalized(), Vector((0.8, -0.1, -0.6)).normalized()
    flat_face = (Vector((0, 0, 1)) - first * first.z).normalized()
    # a held item's own axes: x through its flat face, y along its length
    axes = Matrix((flat_face, first, flat_face.cross(first))).transposed()
    held = turn.inverted() @ axes.to_quaternion()
    return {
        'shoulder': shoulder, 'elbow': elbow, 'turn': turn, 'elbow_at': elbow_at, 'socket': socket,
        'wrist': elbow_at + turn @ (j['hand'] - j['el']), 'grip': elbow_at + turn @ (socket - j['el']),
        'axes': axes, 'held': held,
        # the paper in its own axes: starts straight along y and sags toward the end
        'last': axes.transposed() @ last,
    }


class Roll:
    """The shape of the rolled paper in its own axes: grip at the origin, rising along y."""

    def __init__(self, pose):
        self.first, self.last = Vector((0, 1, 0)), pose['last'].normalized()

    def direction(self, s):
        k = max(0.0, min(1.0, s / HIGH))
        return self.first.lerp(self.last, k * k * (3 - 2 * k)).normalized()

    def centre(self, s):
        if s <= 0:
            return self.first * s
        p = Vector()
        for i in range(24):
            p += self.direction(s * (i + 0.5) / 24) * (s / 24)
        return p

    def cross(self, s):
        d = self.direction(s)
        n = (Vector((1, 0, 0)) - d * d.x).normalized()
        return d, d.cross(n).normalized(), n

    def radius(self, s):
        for (a, ra), (b, rb) in zip(PROFILE, PROFILE[1:]):
            if s <= b:
                return ra + (rb - ra) * max(0.0, (s - a) / (b - a))
        return PROFILE[-1][1]

    def flat(self, s):
        return 1.0 - 0.28 * max(0.0, min(1.0, (s - 0.07) / 0.25))

    def point(self, s, a, grow=0.0):
        _, w, n = self.cross(s)
        r = self.radius(s) * (1 + 0.03 * math.sin(5 * a + s * 11))
        return self.centre(s) + w * (math.cos(a) * (r + grow)) + n * (math.sin(a) * (r * self.flat(s) + grow))


def newspaper():
    pose = carry_pose()
    roll = Roll(pose)
    upward = pose['axes']  # to judge which side of the paper faces the sky while carried

    def print_colour(s, a, row, col):
        _, w, n = roll.cross(s)
        up = (upward @ (w * math.cos(a) + n * math.sin(a))).y
        if 0.34 < up < 0.62:
            return '#d4d4e2'
        if s > 0.1 and row % 3 == 0 and (col * 7 + row) % 11 > 3:
            return '#74748f'
        return '#6c6c88' if up > 0.62 else '#9d9db6' if up > -0.2 else '#c4c4d4'

    rows, cols = 36, 28
    verts, faces, colours = [], [], []
    for i in range(rows + 1):
        s = LOW + (HIGH - LOW) * i / rows
        verts += [roll.point(s, k / cols * math.tau) for k in range(cols)]
    for i in range(rows):
        s = LOW + (HIGH - LOW) * (i + 0.5) / rows
        for k in range(cols):
            n, m = i * cols + k, i * cols + (k + 1) % cols
            faces.append([n, m, m + cols, n + cols])
            colours.append(print_colour(s, (k + 0.5) / cols * math.tau, i, k))
    # both ends show the layers of the roll
    for s, inward in ((HIGH, -1), (LOW, 1)):
        rim = [roll.point(s, k / cols * math.tau) for k in range(cols)]
        d, middle = roll.direction(s), roll.centre(s)
        offset = len(verts)
        steps = ((1.0, 0.0), (0.84, 0.012), (0.68, 0.006), (0.52, 0.016), (0.36, 0.01), (0.2, 0.02), (0.0, 0.022))
        for scale, depth in steps:
            verts += [middle.lerp(p, scale) + d * (depth * inward) for p in rim]
        for ring in range(len(steps) - 1):
            for k in range(cols):
                n, m = offset + ring * cols + k, offset + ring * cols + (k + 1) % cols
                faces.append([n, m, m + cols, n + cols])
                colours.append('#cfcfdc' if ring % 2 == 0 else '#55556f')
    faces, colours = weld_degenerate(verts, faces, colours)
    closed_solid(verts, faces, colours, 'cloth', 'elbowR')

    # the loose sheet coming away underneath
    under = min((k / 60 * math.tau for k in range(60)), key=lambda a: (upward @ (roll.point(0.35, a) - roll.centre(0.35))).y)
    rows, cols = 18, 8
    verts, faces, colours = [], [], []
    for layer in (0.0055, 0.0):
        for i in range(rows + 1):
            t = i / rows
            s = 0.13 + (HIGH - 0.125) * t
            for k in range(cols + 1):
                verts.append(roll.point(min(s, HIGH), under - 0.85 + 1.45 * k / cols, 0.002 + 0.046 * t ** 1.5 + layer))
    size = (rows + 1) * (cols + 1)
    for offset in (0, size):
        for i in range(rows):
            for k in range(cols):
                n = offset + i * (cols + 1) + k
                faces.append([n, n + 1, n + cols + 2, n + cols + 1])
                colours.append('#7c7c98' if i % 3 == 0 and 0 < k < cols - 1 else '#b4b4c8')
    border = list(range(cols + 1)) + [i * (cols + 1) + cols for i in range(1, rows + 1)]
    border += [rows * (cols + 1) + k for k in range(cols - 1, -1, -1)] + [i * (cols + 1) for i in range(rows - 1, 0, -1)]
    for i, n in enumerate(border):
        m = border[(i + 1) % len(border)]
        faces.append([n, m, m + size, n + size])
        colours.append('#d8d8e4')
    closed_solid(verts, faces, colours, 'cloth', 'elbowR')


def grip():
    """Rook's right fingers and thumb, wrapped round the roll (part of the body)."""
    pose = carry_pose()
    roll, j = Roll(pose), J['R']
    back, to_item = pose['turn'].inverted(), pose['axes'].transposed()
    wrist = to_item @ (pose['wrist'] - pose['grip'])

    def to_rest(p):
        return j['el'] + back @ (pose['grip'] + pose['axes'] @ p - pose['elbow_at'])

    for s, begin, sweep, thick in ((-0.052, -0.2, 4.1, 0.0155), (-0.019, -0.2, 4.2, 0.016), (0.014, -0.2, 4.15, 0.0155), (0.047, -0.2, 3.9, 0.0145), (0.062, 0.1, -2.4, 0.018)):
        c = roll.centre(s)
        d, w, n = roll.cross(s)
        toward = wrist - c
        toward = (toward - d * toward.dot(d)).normalized()
        path = []
        for i in range(12):
            e = Quaternion(d, begin + sweep * i / 11) @ toward
            a = math.atan2(e.dot(n), e.dot(w))
            reach = 1 / math.sqrt((math.cos(a) / roll.radius(s)) ** 2 + (math.sin(a) / (roll.radius(s) * roll.flat(s))) ** 2)
            path.append(to_rest(c + e * (reach + 0.013)))
        tube(path, thick, thick, BLUE, 'elbowR', 'skin', segments=8, hint=back @ (pose['axes'] @ d))
        tip, faces, _ = sphere_points(path[-1], thick, subdivisions=2)
        piece(tip, faces, BLUE_DEEP, 'skin', 'elbowR')


# ── assembly ────────────────────────────────────────────────────────────────
def bones(bulk):
    j = joints(bulk)
    return {
        'hips': ((0, HIP_Y, 0), None),
        'torso': ((0, HIP_Y, 0), 'hips'),
        'head': ((0, NECK_Y, 0), 'torso'),
        'armL': (j['L']['sh'], 'torso'),
        'elbowL': (j['L']['el'], 'armL'),
        'armR': (j['R']['sh'], 'torso'),
        'elbowR': (j['R']['el'], 'armR'),
        'legL': (j['L']['hip'], 'hips'),
        'kneeL': (j['L']['knee'], 'legL'),
        'legR': (j['R']['hip'], 'hips'),
        'kneeR': (j['R']['knee'], 'legR'),
    }


def armature(name, bulk):
    data = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    for bone_name, (head, parent) in bones(bulk).items():
        bone = data.edit_bones.new(bone_name)
        bone.head = B(head)
        bone.tail = bone.head + Vector((0, 0, 0.09))  # straight up: keeps glTF axes = world axes
        bone.roll = 0
        if parent:
            bone.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.show_in_front = True
    return obj


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    rough, metal, emit, strength = MATERIALS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    shader = nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    if emit:
        shader.inputs['Emission Color'].default_value = (*lin(emit), 1)
        shader.inputs['Emission Strength'].default_value = strength
    if not name.startswith('glow'):
        colour = nodes.new('ShaderNodeVertexColor')
        colour.layer_name = 'Col'
        m.node_tree.links.new(colour.outputs['Color'], shader.inputs['Base Color'])
    else:
        shader.inputs['Base Color'].default_value = (*(lin(emit) * 0.2), 1)
    return m


def occlusion(mesh, faces):
    """Bake soft contact shadow into each vertex, so creases read at game distance."""
    points = [v.co.copy() for v in mesh.vertices]
    bvh = BVHTree.FromPolygons(points, faces)
    rays = []
    for i in range(28):
        z = 1 - (i + 0.5) / 28
        r, a = math.sqrt(1 - z * z), i * 2.39996
        rays.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    out = []
    for p, v in zip(points, mesh.vertices):
        n = v.normal
        turn = Vector((0, 0, 1)).rotation_difference(n)
        start = p + n * 0.006
        hits = sum(1 for d in rays if bvh.ray_cast(start, turn @ d, 0.16)[0] is not None)
        open_ = 1 - hits / len(rays)
        out.append((0.66 + 0.34 * open_) * (0.95 + 0.14 * n.z))
    return out


def assemble(name, pieces, rig=None):
    """One mesh from many pieces; bound to the skeleton if one is given."""
    verts, faces, colours, mats, weights, smooth = [], [], [], [], [], []
    for v, f, c, m, w, s in pieces:
        base = len(verts)
        verts += [B(p) for p in v]
        faces += [[base + i for i in face] for face in f]
        if isinstance(c, tuple) and c[0] == 'vertex':
            colours += [[c[1][i] for i in face] for face in f]
        else:
            colours += [[lin(x)] * len(face) for x, face in zip(c, f)]
        mats += m
        weights += w
        smooth += [s] * len(f)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    assert len(mesh.polygons) == len(faces)
    names = [m for m in MATERIALS if m in mats]
    for m in names:
        mesh.materials.append(material(m))
    for poly, m, s in zip(mesh.polygons, mats, smooth):
        poly.material_index = names.index(m)
        poly.use_smooth = s
    mesh.set_sharp_from_angle(angle=math.radians(42))
    mesh.update()
    shade = occlusion(mesh, faces)
    layer = mesh.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for poly, corner in zip(mesh.polygons, colours):
        for k, loop in enumerate(poly.loop_indices):
            c = corner[k] * (shade[mesh.loops[loop].vertex_index] * GAME_LIFT)
            layer.data[loop].color = (c.x, c.y, c.z, 1)
    mesh.color_attributes.active_color = layer

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if rig:
        groups = {b.name: obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
        for i, w in enumerate(weights):
            for bone, value in w.items():
                groups[bone].add([i], value, 'REPLACE')
        obj.parent = rig
        obj.modifiers.new('rig', 'ARMATURE').object = rig
    return obj


def moved(pieces, point, bone=None):
    """The same pieces with every vertex passed through `point`, optionally re-bound to one bone."""
    return [([point(V(p)) for p in v], f, c, m, [{bone: 1.0}] * len(v) if bone else w, s) for v, f, c, m, w, s in pieces]


def export(name, objects):
    path = os.path.join(MODELS, name + '.glb')
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_skins=True, export_extras=True)
    tris = sum(len(p.vertices) - 2 for o in objects if o.type == 'MESH' for p in o.data.polygons)
    print('MODEL %s: %d triangles, %d KB' % (name, tris, os.path.getsize(path) // 1024))


def studio():
    """Camera and lights, so the .blend opens ready to render."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new('dusk')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*lin('#3a3552'), 1)
    bg.inputs['Strength'].default_value = 0.9
    for name, colour, power, angle in (('key', '#ffe2c0', 3.4, (50, 0, 35)), ('fill', '#9fb4ff', 1.2, (68, 0, -65)), ('rim', '#ff9ad8', 1.7, (62, 0, 165))):
        light = bpy.data.lights.new(name, 'SUN')
        light.color, light.energy = tuple(lin(colour)), power
        o = bpy.data.objects.new(name, light)
        o.rotation_euler = tuple(math.radians(a) for a in angle)
        scene.collection.objects.link(o)
    camera = bpy.data.cameras.new('camera')
    camera.lens = 85
    cam = bpy.data.objects.new('camera', camera)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.view_settings.view_transform = 'Standard'
    return cam


def aim(cam, yaw, height, target, distance_):
    a = math.radians(yaw)
    cam.location = Vector((math.sin(a) * distance_, -math.cos(a) * distance_, height))
    cam.rotation_euler = (B(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0  # no rook.blend1 backups
    torso = body()
    chest(torso)
    limbs()
    grip()
    body_parts = take()
    trousers()
    pockets()
    waist(tree(body_parts[:1] + PIECES[:1]))  # the sash and belt wrap the torso and hips
    cloth_parts = take()
    helm()
    helm_parts = take()
    newspaper()
    paper_parts = take()
    pose = carry_pose()
    os.makedirs(MODELS, exist_ok=True)

    # Rook's body carries the notes on how Rook stands holding the paper
    rig = armature('RookRig', BULK)
    rig['bulk'] = BULK
    rig['carryArm'], rig['carryElbow'] = three_angles(pose['shoulder']), three_angles(pose['elbow'])
    rig['carryHeld'] = three_angles(pose['held'])
    body_mesh = assemble('Rook body (body 1)', body_parts, rig)
    export('body-1', [rig, body_mesh])

    # clothes are stored at the average build; the game widens them to fit the wearer
    plain = armature('ClothRig', 1.0)
    plain['covers'], plain['bare'] = 'legs', True
    cloth_mesh = assemble('cloth 22', moved(cloth_parts, lambda p: Vector((p.x / BULK, p.y, p.z / BULK))), plain)
    export('cloth-22', [plain, cloth_mesh])

    # the helm hangs from the head bone
    helm_mesh = assemble('helm 20', moved(helm_parts, lambda p: p - Vector((0, NECK_Y, 0))))
    helm_mesh['covers'] = 'head'
    export('helm-20', [helm_mesh])

    paper_mesh = assemble('weapon 2-0', paper_parts)
    export('weapon-2-0', [paper_mesh])

    # swap the export copies for ones assembled on Rook, then pose for the renders and the .blend
    for o in (plain, cloth_mesh, helm_mesh, paper_mesh):
        bpy.data.objects.remove(o)
    assemble('Gem sash and trousers (cloth 22)', cloth_parts, rig)
    assemble('Raptor Helm (helm 20)', moved(helm_parts, lambda p: p, 'head'), rig)
    assemble('Rolled Up Newspaper (weapon 2-0)', moved(paper_parts, lambda p: pose['socket'] + pose['held'] @ p, 'elbowR'), rig)
    for name, q in (('armR', pose['shoulder']), ('elbowR', pose['elbow'])):
        rig.pose.bones[name].rotation_mode = 'QUATERNION'
        rig.pose.bones[name].rotation_quaternion = q

    cam = studio()
    aim(cam, 28, 1.75, (0, 1.22, 0), 7.4)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 900, 1200
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    if '--render' in sys.argv:
        os.makedirs(RENDERS, exist_ok=True)
        for name, yaw, height, target, dist, size in (
                ('front34', 28, 1.75, (0, 1.22, 0), 7.4, (900, 1200)),
                ('front', -8, 1.75, (0, 1.65, 0), 3.9, (900, 900)),
                ('back34', 152, 1.9, (0, 1.22, 0), 7.4, (900, 1200)),
                ('bust', 24, 1.8, (0, 1.65, 0), 3.9, (900, 900)),
                ('portrait', -34, 1.75, (-0.08, 1.65, 0), 4.1, (900, 900)),
                ('side', -90, 1.9, (0, 1.9, 0), 2.7, (900, 900))):
            aim(cam, yaw, height, target, dist)
            scene.render.resolution_x, scene.render.resolution_y = size
            scene.render.filepath = os.path.join(RENDERS, 'rook_%s.png' % name)
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
