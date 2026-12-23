"""
Shared tools for modelling the NeoTokyo items (weapons, helms, clothes) in Blender.
Built on build_rook.py (materials, hull, tube, plates, export). All positions are in the game's
coordinates: x = the character's left, y = up, z = forward.

An `Art` reads one NeoTokyo picture, so a model can be measured in the picture's pixels and
painted with the colours found in it.
"""
import json
import math
import os
import re
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_rook as R  # noqa: E402
from build_rook import V, B, G, lighten, lin, mix  # noqa: E402,F401

ROOT, MODELS = R.ROOT, R.MODELS
ART_DIR = os.path.join(ROOT, 'assets', 'items', 'neotokyo')
REVIEW = os.path.join(HERE, 'review')

# more emissive materials: name -> (roughness, metallic, emissive colour, strength)
R.MATERIALS.update({
    'glow_green': (0.4, 0.0, '#5dff5d', 1.6), 'glow_red': (0.4, 0.0, '#ff3a4a', 1.6),
    'glow_blue': (0.4, 0.0, '#6fd8ff', 1.6), 'glow_pink': (0.4, 0.0, '#ff58c8', 1.5),
    'glow_yellow': (0.4, 0.0, '#ffd23a', 1.4), 'glow_violet': (0.4, 0.0, '#b366ff', 1.5),
    'steel': (0.42, 0.14, None, 0), 'rubber': (0.9, 0.0, None, 0), 'leather': (0.78, 0.0, None, 0),
    'paper': (0.9, 0.0, None, 0), 'hair': (0.7, 0.0, None, 0), 'gold': (0.38, 0.22, None, 0),
    'glass': (0.14, 0.12, None, 0),
})

with open(os.path.join(ROOT, 'js', 'item_art.js')) as f:
    ART = json.loads(re.search(r'var ITEM_ART = (\{.*?\});', f.read(), re.S).group(1))


def srgb_hex(c):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * 255))) for v in c[:3])


class Art:
    """A NeoTokyo picture: pixel (u, v) has u to the right and v downward."""

    def __init__(self, key):
        self.key = key
        info = ART[key]
        self.w, self.h = info['w'], info['h']
        img = bpy.data.images.load(os.path.join(ART_DIR, key + '.png'), check_existing=True)
        self.px = np.array(img.pixels[:], dtype=np.float32).reshape(self.h, self.w, 4)[::-1]  # row 0 = top
        self.gx, self.gy = info.get('gx', 0.5) * self.w, info.get('gy', 0.5) * self.h

    def colour(self, u0, v0, u1, v1, dark=0.16, fallback='#808090'):
        """Average colour of the opaque, non-outline pixels in a rectangle of the picture."""
        u0, u1 = sorted((max(0, int(u0)), min(self.w, int(math.ceil(u1)))))
        v0, v1 = sorted((max(0, int(v0)), min(self.h, int(math.ceil(v1)))))
        if u1 <= u0 or v1 <= v0:
            return fallback
        block = self.px[v0:v1, u0:u1].reshape(-1, 4)
        block = block[block[:, 3] > 0.5]
        if not len(block):
            return fallback
        bright = block[:, :3].max(axis=1)
        keep = block[bright > dark]
        if len(keep) < max(2, len(block) // 12):
            keep = block
        return srgb_hex(np.clip(keep[:, :3].mean(axis=0) * 1.12 + 0.02, 0, 1))

    def roles(self):
        """main / dark / light / accent / second colours of a picture, outlines left out."""
        flat = self.px.reshape(-1, 4)
        flat = flat[flat[:, 3] > 0.5][:, :3]
        q = (flat * 10).round().astype(int)
        keys, inverse, counts = np.unique(q, axis=0, return_inverse=True, return_counts=True)
        inverse = inverse.reshape(-1)
        total = counts.sum()
        cols = []
        for idx, (k, n) in enumerate(zip(keys, counts)):
            c = flat[inverse == idx].mean(axis=0)
            lum = c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11
            if c.max() < 0.24 or n < total * 0.004:
                continue
            mx, mn = c.max(), c.min()
            sat = (mx - mn) / mx if mx else 0
            hue = 0.0
            if mx != mn:
                d = mx - mn
                hue = ((c[1] - c[2]) / d % 6 if mx == c[0] else (c[2] - c[0]) / d + 2 if mx == c[1] else (c[0] - c[1]) / d + 4) * 60
            cols.append((n, c, lum, sat, hue))
        if not cols:
            return {k: '#808090' for k in ('main', 'dark', 'light', 'accent', 'second')}
        cols.sort(key=lambda t: -t[0])
        main = cols[0]
        rest = [c for c in cols[1:] if min(abs(c[4] - main[4]), 360 - abs(c[4] - main[4])) > 40 and c[3] > 0.25] or cols[1:] or [main]
        accent = max(rest, key=lambda c: c[3] * math.sqrt(c[0]))
        second = cols[1] if len(cols) > 1 else main
        return {'main': srgb_hex(main[1]), 'dark': srgb_hex(min(cols, key=lambda c: c[2])[1]), 'light': srgb_hex(max(cols, key=lambda c: c[2])[1]),
                'accent': srgb_hex(accent[1]), 'second': srgb_hex(second[1])}

    def palette(self, n=6):
        """The most common colours, brightest outlines left out."""
        flat = self.px.reshape(-1, 4)
        flat = flat[flat[:, 3] > 0.5][:, :3]
        q = (flat * 7).round().astype(int)
        keys, counts = np.unique(q, axis=0, return_counts=True)
        order = np.argsort(-counts)
        out = []
        for i in order:
            c = keys[i] / 7.0
            if c.max() < 0.2:
                continue
            out.append(srgb_hex(c))
            if len(out) == n:
                break
        return out


# ── shapes ──────────────────────────────────────────────────────────────────
def extrude(outline, half, colour, bone='', mat='steel', bevel=0.35, rim=None, axis='x', centre=0.0):
    """
    A plate: a flat outline (game-space points, all in one plane) given thickness, with a bevel round
    the edge. `axis` is the plate's normal ('x' for plates in the weapon's own plane).
    """
    pts = [V(p) for p in outline]
    if axis == 'x':
        n = Vector((1, 0, 0))
    elif axis == 'z':
        n = Vector((0, 0, 1))
    else:
        n = Vector((0, 1, 0))
    wall = half * (1 - bevel)
    bm = bmesh.new()
    base = [bm.verts.new(p - n * wall + n * centre) for p in pts]
    face = bm.faces.new(base)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    top_verts = [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top_verts, vec=n * (wall * 2))
    faces = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    caps = [f for f in bm.faces if abs(f.normal.dot(n)) > 0.99]
    for f in bm.faces:
        f.material_index = 0
    if bevel > 0 and caps:
        thick = min(0.012, half * 0.9) if bevel else 0
        made = bmesh.ops.inset_region(bm, faces=caps, thickness=thick, depth=half * bevel, use_even_offset=True, use_boundary=True)
        for f in made['faces']:
            f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    verts, faces, tags = R.from_bmesh(bm)
    bm.free()
    light = rim or lighten(colour, 0.3)
    R.piece(verts, faces, [light if t else colour for t in tags], mat, bone or 'none', smooth=False)


def solid(sections, colours, bone='', mat='steel', smooth=False, tip=None, caps=True):
    """
    Join rings of points into a closed solid. sections: a list of rings (lists of points, same length);
    colours: one per ring side (len(ring)), `tip`: an optional extra point the last ring closes onto.
    """
    verts, faces, cols = [], [], []
    m = len(sections[0])
    for ring in sections:
        verts += [V(p) for p in ring]
    for i in range(len(sections) - 1):
        for k in range(m):
            a, b = i * m + k, i * m + (k + 1) % m
            faces.append([a, b, b + m, a + m])
            cols.append(colours[k % len(colours)])
    last = (len(sections) - 1) * m
    if tip is not None:
        verts.append(V(tip))
        t = len(verts) - 1
        for k in range(m):
            faces.append([last + k, last + (k + 1) % m, t])
            cols.append(colours[k % len(colours)])
    elif caps:
        faces.append([last + k for k in range(m)])
        cols.append(colours[0])
    if caps:
        faces.append(list(range(m))[::-1])
        cols.append(colours[0])
    R.closed_solid(verts, faces, cols, mat, bone or 'none', smooth)


def sweep(path, radii, colour, bone='', mat='steel', segments=8, hint=(0, 1, 0), squash=1.0, end='round', smooth=True):
    """A tube along a path with a radius at each point (a number or a pair for an ellipse): horns, hoses, spikes."""
    path = [V(p) for p in path]
    n = len(path)
    if isinstance(radii, (int, float)):
        radii = [radii] * n
    sections = []
    for i, p in enumerate(path):
        before = path[max(i - 1, 0)]
        after = path[min(i + 1, n - 1)]
        t = (after - before).normalized()
        h = V(hint)
        if abs(t.dot(h)) > 0.95:
            h = V((1, 0, 0))
        v = (h - t * h.dot(t)).normalized()
        u = t.cross(v)
        r = radii[i]
        ru, rv = (r, r * squash) if isinstance(r, (int, float)) else r
        sections.append([p + u * (math.cos(k / segments * math.tau) * ru) + v * (math.sin(k / segments * math.tau) * rv) for k in range(segments)])
    tip = None
    if radii[-1] == 0 or (not isinstance(radii[-1], (int, float)) and max(radii[-1]) == 0):
        sections.pop()
        tip = path[-1]
    solid(sections, [colour], bone, mat, smooth=smooth, tip=tip)


def blade(stations, thick, colour, edge=None, bone='', mat='steel', tip=None, profile='single', edge_side=1, fuller=None):
    """
    A blade drawn along a centre line in the weapon's plane (game y/z). Each station is
    (point, front, back): its half width toward the cutting edge and toward the spine.
    `thick` is half the thickness at the spine. The edge is on the front side (-z when pointing up),
    or the other side when edge_side is -1.
    """
    pts = [V(s[0]) for s in stations]
    n = len(pts)
    rings = []
    light = edge or lighten(colour, 0.38)
    for i, s in enumerate(stations):
        p, wf, wb = V(s[0]), s[1], s[2]
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = Vector((0, t.z, -t.y)) * edge_side  # toward the edge
        side.normalize()
        x = Vector((1, 0, 0))
        th = thick if len(s) < 4 else s[3]
        if profile == 'single':
            ring = [p + side * wf, p + side * wf * 0.4 + x * th, p - side * wb + x * th, p - side * wb - x * th, p + side * wf * 0.4 - x * th]
        elif profile == 'double':
            ring = [p + side * wf, p + x * th, p - side * wb, p - x * th]
        else:  # flat bar with squared edges
            ring = [p + side * wf + x * th, p - side * wb + x * th, p - side * wb - x * th, p + side * wf - x * th]
        rings.append(ring)
    if profile == 'single':
        cols = [light, light, colour, colour, light]
    elif profile == 'double':
        cols = [light, colour, light, colour]
    else:
        cols = [colour, colour, colour, colour]
    solid(rings, cols, bone, mat, smooth=False, tip=tip)


def ball(centre, radii, colour, bone='', mat='helm', rot=(0, 0, 0), keep=None, segments=20, rings=12, smooth=True, boxy=1.0, floor=None):
    """An ellipsoid (a dome if cut by `keep`, a function of local unit-sphere points that says what remains)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1.0)
    if floor is not None:  # an exact rim: flatten everything below `floor` (degrees of elevation) onto it
        fy = math.sin(math.radians(floor))
        for v in bm.verts:
            if v.co.y < fy:
                h = math.hypot(v.co.x, v.co.z) or 1.0
                f = math.sqrt(1 - fy * fy) / h
                v.co = Vector((v.co.x * f, fy, v.co.z * f))
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-7], context='FACES')
    if keep:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(sum((v.co for v in f.verts), Vector()) / len(f.verts))], context='FACES')
        bm.verts.ensure_lookup_table()
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    rx, ry, rz = (radii, radii, radii) if isinstance(radii, (int, float)) else radii
    from mathutils import Euler
    mat_rot = Euler(rot).to_matrix()
    for v in bm.verts:
        c = v.co
        if boxy != 1.0:  # pull toward a rounded box: boxy < 1 squares the shape off
            c = Vector((math.copysign(abs(c.x) ** boxy, c.x), math.copysign(abs(c.y) ** boxy, c.y), math.copysign(abs(c.z) ** boxy, c.z)))
        co = Vector((c.x * rx, c.y * ry, c.z * rz))
        v.co = V(centre) + mat_rot @ co
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    verts, faces, _ = R.from_bmesh(bm)
    bm.free()
    if keep:  # an open dome: give it thickness with a second, smaller skin so it reads solid from inside
        pass
    R.piece(verts, faces, colour, mat, bone or 'none', smooth)


def rod(a, b, ra, rb, colour, bone='', mat='steel', segments=12, bevel=0.003, edge=None):
    a, b = V(a), V(b)
    R.cylinder((a + b) / 2, b - a, ra, rb, (b - a).length, colour, bone or 'none', mat, segments=segments, bevel=bevel, edge=edge)


def bar(centre, half, colour, bone='', mat='steel', bevel=0.006, edge=None, rot=None):
    c = V(centre)
    pts = [c + Vector((x * half[0], y * half[1], z * half[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    if rot is not None:
        from mathutils import Euler
        m = Euler(rot).to_matrix()
        pts = [c + m @ (p - c) for p in pts]
    R.hull(pts, colour, bone or 'none', mat, bevel=bevel, edge=edge, cuts=0)


def hullp(points, colour, bone='', mat='steel', bevel=0.004, edge=None):
    R.hull([V(p) for p in points], colour, bone or 'none', mat, bevel=bevel, edge=edge, cuts=0)


def ring_path(centre, axis, radius, count=24):
    u, v, w = R.frame(axis)
    return [V(centre) + (u * math.cos(i / count * math.tau) + v * math.sin(i / count * math.tau)) * radius for i in range(count)]


def torus(centre, axis, radius, thick, colour, bone='', mat='steel', count=24, segments=6):
    pts = ring_path(centre, axis, radius, count)
    R.tube(pts, thick, thick, colour, bone or 'none', mat, closed=True, segments=segments, hint=axis)


def band(centre, axis, r0, r1, length, colour, bone='', mat='steel', segments=18, bevel=0.003, edge=None):
    R.cylinder(centre, axis, r0, r1, length, colour, bone or 'none', mat, segments=segments, bevel=bevel, edge=edge)


# ── a weapon measured in its picture ────────────────────────────────────────
class Weapon:
    """Draws in the picture's pixels. Up the picture is +y; right in the picture is -z; the grip is the origin."""

    def __init__(self, key, length, thick=1.0):
        self.art = Art(key)
        self.s = length / self.art.h
        self.thick = thick

    def at(self, u, v, x=0.0):
        a = self.art
        return V((x * self.s, (a.gy - v) * self.s, -(u - a.gx) * self.s))

    def d(self, px):
        return px * self.s

    def col(self, u0, v0, u1, v1, **kw):
        return self.art.colour(u0, v0, u1, v1, **kw)

    def outline(self, pts):
        return [self.at(u, v) for u, v in pts]

    def _c(self, colour, box, mat='steel'):
        """A colour given by hand, unless it is too dark to read: then the picture's own colour."""
        if colour is None:
            return self.col(*box)
        if mat.startswith('glow'):
            return colour
        n = int(colour[1:], 16)
        lum = (((n >> 16) & 255) * 0.3 + ((n >> 8) & 255) * 0.59 + (n & 255) * 0.11) / 255
        return self.col(*box) if lum < 0.3 else colour

    # picture-space shapes ------------------------------------------------
    def plate(self, pts, depth, colour=None, mat='steel', bevel=0.35, rim=None, x=0.0):
        colour = self._c(colour, self._box(pts), mat)
        extrude(self.outline(pts), self.d(depth) / 2, colour, mat=mat, bevel=bevel, rim=rim, centre=self.d(x))

    def rect(self, u0, v0, u1, v1, depth, colour=None, mat='steel', bevel=0.004, edge=None, x=0.0, tilt=None):
        if mat.startswith('glow'):
            return  # the lights are already in the picture
        colour = self._c(colour, (u0, v0, u1, v1), mat)
        c = self.at((u0 + u1) / 2, (v0 + v1) / 2, x)
        bar(c, (self.d(depth) / 2, self.d(abs(v1 - v0)) / 2, self.d(abs(u1 - u0)) / 2), colour, mat=mat, bevel=bevel, edge=edge, rot=tilt)

    def pipe(self, u, v0, v1, dia, colour=None, mat='steel', x=0.0, taper=1.0, segments=16, bevel=0.003, edge=None):
        colour = self._c(colour, (u - dia / 2, min(v0, v1), u + dia / 2, max(v0, v1)), mat)
        a, b = self.at(u, v0, x), self.at(u, v1, x)
        rod(a, b, self.d(dia) / 2, self.d(dia) / 2 * taper, colour, mat=mat, segments=segments, bevel=bevel, edge=edge)

    def cross(self, u0, v0, u1, v1, dia, colour=None, mat='steel', x=0.0, segments=14, bevel=0.003, edge=None):
        colour = self._c(colour, (min(u0, u1) - 2, min(v0, v1) - 2, max(u0, u1) + 2, max(v0, v1) + 2), mat)
        rod(self.at(u0, v0, x), self.at(u1, v1, x), self.d(dia) / 2, self.d(dia) / 2, colour, mat=mat, segments=segments, bevel=bevel, edge=edge)

    def hull(self, pts, colour=None, mat='steel', bevel=0.004, edge=None):
        """pts: (u, v, x_in_pixels) points."""
        colour = colour or self.col(min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        hullp([self.at(u, v, x) for u, v, x in pts], colour, mat=mat, bevel=bevel, edge=edge)

    def blade(self, stations, thick, colour=None, tip=None, **kw):
        """stations: (u, v, front, back) in pixels."""
        st = [(self.at(u, v), self.d(f), self.d(b)) for u, v, f, b in stations]
        if colour is None:
            us = [s[0] for s in stations]
            vs = [s[1] for s in stations]
            colour = self.col(min(us) - 4, min(vs), max(us) + 4, max(vs))
        blade(st, self.d(thick), colour, tip=self.at(*tip) if tip else None, **kw)

    @staticmethod
    def _box(pts):
        us, vs = [p[0] for p in pts], [p[1] for p in pts]
        return min(us), min(vs), max(us), max(vs)


def pixel_colours(key, boxes):
    a = Art(key)
    return {name: a.colour(*b) for name, b in boxes.items()}


# ── export and review renders ───────────────────────────────────────────────
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    R.PIECES.clear()


def make_object(name, pieces, rig=None, origin=(0, 0, 0), art=None):
    """One mesh object from pieces, its origin at `origin` (game space)."""
    o = V(origin)
    moved = R.moved(pieces, lambda p: p - o)
    obj = R.assemble(name, moved, rig)
    obj.location = B(o)
    if art is not None:
        paint_sides(obj, art, o)
    return obj


CACHE = os.path.join(HERE, 'cache')
_art_materials = {}


def art_material(weapon):
    """The weapon's own picture as a material (colours bled past its outline so edges never go black)."""
    key = weapon.art.key
    if key in _art_materials:
        return _art_materials[key]
    a = weapon.art
    px = a.px.copy()
    solid = px[..., 3] > 0.5
    for _ in range(24):
        if solid.all():
            break
        acc = np.zeros_like(px[..., :3])
        cnt = np.zeros(solid.shape, dtype=np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                sh = np.roll(np.roll(px[..., :3] * solid[..., None], dy, 0), dx, 1)
                ms = np.roll(np.roll(solid, dy, 0), dx, 1)
                acc += sh
                cnt += ms
        grow = (~solid) & (cnt > 0)
        px[grow, :3] = acc[grow] / cnt[grow][:, None]
        solid = solid | grow
    px[..., 3] = 1.0
    os.makedirs(CACHE, exist_ok=True)
    img = bpy.data.images.new('art_' + key.replace('/', '_'), a.w, a.h, alpha=False)
    img.pixels = px[::-1].reshape(-1).tolist()
    img.filepath_raw = os.path.join(CACHE, key.replace('/', '_') + '.png')
    img.file_format = 'PNG'
    img.save()
    m = bpy.data.materials.new('art_' + key.replace('/', '_'))
    m.use_nodes = True
    shader = m.node_tree.nodes['Principled BSDF']
    tex = m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.interpolation = 'Closest'
    m.node_tree.links.new(tex.outputs['Color'], shader.inputs['Base Color'])
    m.node_tree.links.new(tex.outputs['Color'], shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value = 0.42
    shader.inputs['Roughness'].default_value = 0.55
    shader.inputs['Metallic'].default_value = 0.1
    _art_materials[key] = m
    return m


def cutout(weapon, name, x=0.0):
    """A flat sheet cut to the picture's own outline (alpha-clipped), for blades of light."""
    a, s = weapon.art, weapon.s
    mesh = bpy.data.meshes.new(name)
    corners = [(0, a.h), (a.w, a.h), (a.w, 0), (0, 0)]
    mesh.from_pydata([B(weapon.at(u, v, x / s)) for u, v in corners], [], [[0, 1, 2, 3]])
    uv = mesh.uv_layers.new(name='art')
    for loop, (u, v) in zip(mesh.polygons[0].loop_indices, corners):
        uv.data[loop].uv = (u / a.w, 1 - v / a.h)
    img = bpy.data.images.load(os.path.join(ART_DIR, a.key + '.png'), check_existing=True)
    m = bpy.data.materials.new('cut_' + a.key.replace('/', '_'))
    m.use_nodes = True
    m.use_backface_culling = False
    m.blend_method = 'CLIP'
    m.alpha_threshold = 0.5
    shader = m.node_tree.nodes['Principled BSDF']
    tex = m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image, tex.interpolation = img, 'Closest'
    links = m.node_tree.links
    links.new(tex.outputs['Color'], shader.inputs['Base Color'])
    links.new(tex.outputs['Color'], shader.inputs['Emission Color'])
    links.new(tex.outputs['Alpha'], shader.inputs['Alpha'])
    shader.inputs['Emission Strength'].default_value = 1.0
    shader.inputs['Roughness'].default_value = 0.4
    mesh.materials.append(m)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def paint_sides(obj, weapon, origin):
    """Faces that face sideways (+/-x) show the picture, projected along x; the rest keep their painted colours."""
    mesh = obj.data
    mesh.materials.append(art_material(weapon))
    index = len(mesh.materials) - 1
    layer = mesh.uv_layers.new(name='art')
    a, s = weapon.art, weapon.s
    for poly in mesh.polygons:
        if mesh.materials[poly.material_index].name.startswith('glow') or abs(poly.normal.x) < 0.8:
            continue
        poly.material_index = index
        for loop in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co  # blender space, relative to the object
            g = G(co) + origin
            u = a.gx - g.z / s
            v = a.gy - g.y / s
            layer.data[loop].uv = (u / a.w, 1 - v / a.h)


def render_views(objects, path, views, size=(480, 640), look=(0, 0, 0), ortho=None, cam_dist=6.0):
    """Render each view of the objects: (yaw, pitch) degrees; returns nothing, writes numbered pngs."""
    scene = bpy.context.scene
    if 'camera' not in bpy.data.objects:
        cam = R.studio()
    else:
        cam = bpy.data.objects['camera']
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = 85
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.film_transparent = False
    scene.eevee.taa_render_samples = 12
    c = B(look)
    for i, (yaw, pitch) in enumerate(views):
        a, p = math.radians(yaw), math.radians(pitch)
        cam.location = c + Vector((math.cos(p) * math.cos(a), math.cos(p) * math.sin(a), math.sin(p))) * cam_dist
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = path % i
        bpy.ops.render.render(write_still=True)


def clear_scene_objects():
    for o in list(bpy.data.objects):
        if o.name not in ('camera', 'key', 'fill', 'rim'):
            bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)


def export_object(name, objects):
    R.export(name, objects)
