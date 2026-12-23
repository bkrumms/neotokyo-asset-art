"""
Every NeoTokyo top, jacket and suit of armour, modelled in Blender and exported to
assets/models/cloth-<art id>.glb.

  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --factory-startup \\
      --python tools/blender/clothes.py -- [--review] [art ids...]

A garment is made from the shapes of the game's own body (js/render/hero.js) at the average build,
a little larger, in colour zones that follow the picture: torso, sleeves, collar, belt, plates.
The skeleton is the game's (bones named like hero.js), so the game's walk and swing animations move
the clothes; the game widens them to fit the wearer's build.
Each garment carries `bare` (the game leaves out its own armour dressing and draws bare skin under it).
The Amethyst Waist Wrap (22) is built by build_rook.py.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitx as K  # noqa: E402
from kitx import V, lighten  # noqa: E402

R = K.R
J1 = R.joints(1.0)


# ── helpers ─────────────────────────────────────────────────────────────────
def front(bvh, x, y, off=0.012, side=1):
    return V((x, y, R.surface_z(bvh, x, y, side) + side * off))


def stitch(bvh, pts, colour, r=0.008, off=0.012, mat='cloth', side=1, bone='torso'):
    """A cord, seam or strap lying on the surface along (x, y) points."""
    path = [front(bvh, x, y, off, side) for x, y in pts]
    R.tube(R.spline(path, 4) if len(path) > 2 else path, r, r, colour, bone, mat, hint=(1, 0, 0))


def pad(bvh, x, y, w, h, colour, depth=0.03, mat='cloth', bone='torso', side=1, bevel=0.006):
    """A flat patch, pocket or panel on the surface."""
    pts = []
    for dx in (-w / 2, w / 2):
        for dy in (-h / 2, h / 2):
            z = R.surface_z(bvh, x + dx, y + dy, side)
            pts += [V((x + dx, y + dy, z - side * 0.01)), V((x + dx, y + dy, z + side * depth))]
    R.hull(pts, colour, bone, mat, bevel=bevel, edge=lighten(colour, 0.2), cuts=0)


def ring(centre, axis, radius, thick, colour, bone, mat='cloth', squash=1.0):
    u, v, w = R.frame(axis)
    pts = [V(centre) + (u * math.cos(i / 24 * math.tau) * radius + v * math.sin(i / 24 * math.tau) * radius * squash) for i in range(24)]
    R.tube(pts, thick, thick, colour, bone, mat, closed=True, hint=axis)


def strip(sx, key):
    j = J1[key]
    return j['sx'], j['sh'], j['el'], j['hand']


def scale_last(sz=1.0, sx=1.0):
    verts, *rest = K.R.PIECES[-1]
    K.R.PIECES[-1] = ([V((v.x * sx, v.y, v.z * sz)) for v in verts], *rest)


def waist_ring(y, off, o, hem, steps=40):
    """An oval round the belly at height y (the abdomen shape of garment(), a little out)."""
    t = max(0.0, min(1.0, (y - hem) / (1.22 - hem)))
    r = 0.155 + o + (0.015) * t
    return [V((math.sin(i / steps * math.tau) * (r + off), y, math.cos(i / steps * math.tau) * (r * 0.82 + off))) for i in range(steps)]


# ── the garment ─────────────────────────────────────────────────────────────
def garment(c, s):
    """c: colours (roles + hex), s: the recipe."""
    def col(x):
        return c.get(x, x) if isinstance(x, str) else x

    main = col(s.get('main', 'main'))
    sleeve_c = col(s.get('sleeve_c', main))
    o = s.get('fat', 0.03)
    so = s.get('sfat', o * 0.55)
    hem = s.get('hem', 1.04)
    prims = [
        R.blob((0, 1.38, 0), (0.272 + o, 0.21 + o * 0.8, 0.178 + o), main, 'torso', 'cloth'),
        R.limb((0, hem + 0.1, 0), (0, 1.22, 0.004), 0.155 + o, 0.17 + o, col(s.get('low_c', main)), 'torso', 'cloth', flat=0.82),
        R.limb((-0.19, 1.52, -0.012), (0.19, 1.52, -0.012), 0.108 + o * 0.8, 0.108 + o * 0.8, main, 'torso', 'cloth', flat=0.95),
        R.limb((0, 1.62, -0.03), (0.2, 1.545, -0.022), 0.072 + o * 0.6, 0.082 + o * 0.6, main, 'torso', 'cloth'),
        R.limb((0, 1.62, -0.03), (-0.2, 1.545, -0.022), 0.072 + o * 0.6, 0.082 + o * 0.6, main, 'torso', 'cloth'),
    ]
    for sx in (-1, 1):
        prims.append(R.blob((sx * 0.11, 1.43, 0.07), (0.12 + o * 0.9, 0.095 + o * 0.9, 0.09 + o * 0.9), col(s.get('chest_c', main)), 'torso', 'cloth'))
    if s.get('under'):  # a shirt or vest front showing between the lapels
        prims.append(R.limb((0, 1.2, 0.17), (0, 1.58, 0.13), 0.034, 0.05, col(s['under']), 'torso', 'cloth'))
    if s.get('hip_c'):
        prims.append(R.blob((0, 1.04, 0), (0.205 + o, 0.08, 0.15 + o), col(s['hip_c']), 'hips', 'cloth'))
    kind = s.get('sleeve', 'long')
    for key in ('L', 'R'):
        sx, sh, el, hand = strip(0, key)
        upper, lower = 'arm' + key, 'elbow' + key
        sc = col(s.get('sleeve_' + key, sleeve_c))
        if kind == 'none':
            continue
        pad_r = 0.112 + so
        prims.append(R.blob(R.add(sh, (sx * 0.012, -0.012, 0)), (pad_r, pad_r, 0.112 + so), sc, upper, 'cloth'))
        reach = {'short': 0.5, 'half': 0.8, 'elbow': 1.0, 'long': 1.0, 'wrist': 1.0}.get(kind, 1.0)
        prims.append(R.limb(sh, R.mix(sh, el, 0.96 * reach if kind in ('short', 'half') else 0.98), 0.1 + so, 0.082 + so, sc, upper, 'cloth'))
        if kind in ('long', 'wrist', 'puff'):
            end = 0.82 if kind != 'wrist' else 1.0
            prims.append(R.limb(el, R.mix(el, hand, end), 0.083 + so, 0.07 + so * 0.8, col(s.get('fore_c', sc)), lower, 'cloth'))
            prims.append(R.blob(el, 0.085 + so, sc, lower, 'cloth'))
    voxel = s.get('voxel', 0.014)
    bvh = R.organic(prims, voxel=voxel, smooth=4, keep=s.get('keep', 0.1))

    # collar
    cl = s.get('collar')
    cc = col(s.get('collar_c', main))
    if cl in ('crew', 'v', 'scarf'):
        ring(V((0, 1.655, -0.012)), (0, 1, 0.12), 0.1, 0.024 if cl != 'scarf' else 0.04, cc, 'torso', squash=0.96)
    elif cl == 'high':
        K.band((0, 1.69, -0.012), (0, 1, 0), 0.1, 0.088, 0.1, cc, 'torso', 'cloth', segments=20, bevel=0.004)
    elif cl == 'hood':
        K.ball((0, 1.72, -0.12), (0.17, 0.12, 0.13), cc, 'torso', 'cloth', keep=lambda p: p.y > -0.2)
        ring(V((0, 1.68, -0.01)), (0, 1, 0.1), 0.112, 0.036, cc, 'torso')
    elif cl == 'polo':
        for sx in (-1, 1):
            R.hull([V((sx * 0.02, 1.7, 0.05)), V((sx * 0.1, 1.7, 0.0)), V((sx * 0.14, 1.6, 0.075)), V((sx * 0.04, 1.58, 0.13)), V((sx * 0.02, 1.64, 0.1))], cc, 'torso', 'cloth', bevel=0.004, cuts=0)
        ring(V((0, 1.66, -0.012)), (0, 1, 0.12), 0.098, 0.02, cc, 'torso')
    elif cl == 'lapel':
        for sx in (-1, 1):
            R.hull([V((sx * 0.03, 1.62, 0.12)), V((sx * 0.09, 1.66, 0.1)), V((sx * 0.17, 1.54, 0.14)), V((sx * 0.07, 1.3, 0.2)), V((sx * 0.03, 1.4, 0.19))], cc, 'torso', 'cloth', bevel=0.004, cuts=0)

    # belts, straps, seams, pockets
    if s.get('belt'):
        for k, (y, off) in enumerate(((s.get('belt_y', 1.07), 0.02),)):
            R.tube(waist_ring(y, off, o, hem), 0.014, 0.026, col(s['belt']), 'hips', 'cloth', closed=True)
        bk = col(s.get('buckle', '#d6aa4a'))
        R.hull([V((x, s.get('belt_y', 1.07) + y, R.surface_z(bvh, 0, s.get('belt_y', 1.07), 1) + 0.03 + z)) for x in (-0.04, 0.04) for y in (-0.03, 0.03) for z in (0, 0.02)], bk, 'hips', 'gold', bevel=0.004, cuts=0)
    if s.get('strap'):
        stitch(bvh, [(0.22, 1.56), (0.12, 1.42), (-0.02, 1.26), (-0.14, 1.1)], col(s['strap']), r=0.02, off=0.018)
        stitch(bvh, [(-0.2, 1.52), (-0.1, 1.4), (0.04, 1.26), (0.16, 1.1)], col(s['strap']), r=0.02, off=0.018) if s.get('cross') else None
    for x, y in s.get('pockets', []):
        pad(bvh, x, y, 0.085, 0.07, col(s.get('pocket_c', 'accent')), depth=0.028)
    if s.get('zip'):
        stitch(bvh, [(0, 1.58), (0, 1.4), (0, 1.22), (0, hem + 0.02)], col(s['zip']), r=0.007, off=0.01, mat='steel')
    if s.get('buttons'):
        for i in range(5):
            y = 1.52 - i * 0.07
            K.ball(front(bvh, 0, y, 0.014), 0.012, col(s['buttons']), 'torso', 'gold', segments=8, rings=6)
    if s.get('tie'):
        K.hullp([front(bvh, 0.0, 1.58, 0.012), front(bvh, 0.03, 1.5, 0.014), front(bvh, 0.0, 1.46, 0.016), front(bvh, -0.03, 1.5, 0.014)], col(s['tie']), 'torso', 'cloth', bevel=0.002)
        K.hullp([front(bvh, 0.0, 1.46, 0.016), front(bvh, 0.034, 1.36, 0.018), front(bvh, 0.0, 1.22, 0.018), front(bvh, -0.034, 1.36, 0.018)], col(s['tie']), 'torso', 'cloth', bevel=0.002)
    if s.get('cuffs'):
        for key in ('L', 'R'):
            _, sh, el, hand = strip(0, key)
            axis = hand - el
            K.band(R.mix(el, hand, .34), axis, .106, .111, .047, col(s['cuffs']), 'elbow' + key, 'cloth')

    # plates and pauldrons
    if s.get('plates'):
        armour(bvh, col(s.get('plate_c', 'second')), col(s.get('plate_edge', 'light')), s['plates'])
    if s.get('paul'):
        for key in ('L', 'R'):
            sx, sh, el, hand = strip(0, key)
            pc = col(s.get('paul_c', 'second'))
            R.cap(R.add(sh, (sx * 0.012, -0.006, 0)), 0.134 * s['paul'], (sx * 0.7, 0.72, 0.0), 68, pc, 'arm' + key, rim=lighten(pc, 0.3), thick=0.02)
            if s.get('paul2'):
                R.cap(R.add(sh, (sx * 0.024, 0.016, 0.008)), 0.146 * s['paul'], (sx * 0.62, 0.78, 0.1), 38, col(s['paul2']), 'arm' + key, rim=lighten(col(s['paul2']), 0.3), thick=0.014)
    if s.get('vambrace'):
        for key in ('L', 'R'):
            sx, sh, el, hand = strip(0, key)
            vc = col(s['vambrace'])
            R.shell(el, hand, 0.103 + so, 0.085 + so, 120, (sx, 0.1, 0.25), vc, 'elbow' + key, rim=lighten(vc, 0.3), t0=0.15, t1=0.8, taper=0.4, thick=0.016)
    if s.get('tails'):
        y1, tc = s['tails']
        # Flare out past the thighs and leave a split in front for walking.
        R.shell(V((0, hem + 0.115, 0)), V((0, y1, -0.028)), 0.197, 0.375, s.get('spread', 150), (0, 0, -1), col(tc), 'hips', rim=lighten(col(tc), 0.2), mat='cloth', thick=0.016, taper=0.12)
        scale_last(0.8, 1.08)
    if s.get('cape'):
        y1, cc2 = s['cape']
        R.shell(V((0, 1.66, 0)), V((0, y1, 0)), 0.2, 0.36, 70, (0, 0, -1), col(cc2), 'torso', rim=lighten(col(cc2), 0.2), mat='cloth', thick=0.012, taper=0.0)
        scale_last(0.9)
    if s.get('extra'):
        s['extra'](bvh, col)
    return bvh


def armour(bvh, colour, edge, kind):
    """Chest, belly and back plates wrapped on the torso."""
    sh = 0.84  # the outlines were drawn for a broader build
    def mirror(outline):
        return [outline, [(-x, y) for x, y in outline]]
    for o in mirror([(0.03 * sh, 1.588), (0.12 * sh, 1.622), (0.25 * sh, 1.607), (0.32 * sh, 1.565), (0.25 * sh, 1.549), (0.12 * sh, 1.552)]):
        R.plate(bvh, o, edge, offset=0.02)
    for o in mirror([(0.014, 1.522), (0.06 * sh, 1.536), (0.19 * sh, 1.532), (0.285 * sh, 1.502), (0.298 * sh, 1.43), (0.245 * sh, 1.365), (0.15 * sh, 1.33), (0.06 * sh, 1.346), (0.014, 1.39)]):
        R.plate(bvh, o, colour, offset=0.026, rim=0.014)
    R.plate(bvh, [(-0.04 * sh, 1.335), (0, 1.352), (0.04 * sh, 1.335), (0.13 * sh, 1.25), (0.118 * sh, 1.12), (-0.118 * sh, 1.12), (-0.13 * sh, 1.25)], lighten(colour, -0.1), offset=0.022, rim=0.013)
    if kind == 'heavy':
        for i in range(3):
            dy = -i * 0.04
            R.plate(bvh, [(-0.13, 1.22 + dy), (0.13, 1.22 + dy), (0.12, 1.19 + dy), (-0.12, 1.19 + dy)], edge, offset=0.03, rim=0.006, depth=0.02)
    for o in mirror([(0.036, 1.584), (0.19 * sh, 1.59), (0.29 * sh, 1.525), (0.255 * sh, 1.41), (0.12 * sh, 1.355), (0.036, 1.385)]):
        R.plate(bvh, o, lighten(colour, -0.15), offset=0.022, side=-1, rim=0.014)


def horn_pads(col, tip=(0.1, 0.3, 0.0), colour='#d8d0c0'):
    def extra(bvh, c):
        for key in ('L', 'R'):
            sx, sh, el, hand = strip(0, key)
            K.sweep([R.add(sh, (sx * 0.1, 0.1, 0)), R.add(sh, (sx * 0.16, 0.24, 0.0)), R.add(sh, (sx * 0.14, 0.38, 0.02))], [0.04, 0.024, 0.0], c(colour), 'arm' + key, 'helm', segments=8)
    return extra


# ── the recipes ─────────────────────────────────────────────────────────────
# A recipe names colours by role (main, dark, light, accent, second) or hex.
def tee(**kw):
    d = dict(sleeve='short', hem=1.03, collar='crew', fat=0.034)
    d.update(kw)
    return d


def jacket(**kw):
    d = dict(sleeve='long', hem=1.0, collar='high', fat=0.04, zip='dark', belt=None)
    d.update(kw)
    return d


def suit(**kw):
    d = dict(sleeve='long', hem=0.98, collar='lapel', fat=0.036, buttons='#d4b050')
    d.update(kw)
    return d


def armor(**kw):
    d = dict(sleeve='long', hem=1.04, collar='high', fat=0.045, plates='light', plate_c='second', paul=1.0, belt='dark', vambrace='second')
    d.update(kw)
    return d


def x37(bvh, col):  # Mech Frame: blocky shoulder blocks
    for key in ('L', 'R'):
        sx, sh, el, hand = strip(0, key)
        R.hull([V((sx * x, sh.y + y, z)) for x in (0.1, 0.34) for y in (-0.05, 0.2) for z in (-0.14, 0.14)], col('second'), 'arm' + key, 'armor', bevel=0.01, edge=col('light'), cuts=0)


def x36(bvh, col):  # Shinobi: blades off the shoulders
    for key in ('L', 'R'):
        sx, sh, el, hand = strip(0, key)
        K.sweep([R.add(sh, (sx * 0.12, 0.1, -0.05)), R.add(sh, (sx * 0.2, 0.32, -0.12)), R.add(sh, (sx * 0.14, 0.52, -0.18))], [0.028, 0.02, 0.0], col('light'), 'arm' + key, 'steel', segments=4)


RECIPES = {
    '0': tee(main='main', sleeve='short', belt='#5a3a28', hem=1.0, collar='crew', collar_c='#d4d8dc'),
    '1': armor(main='second', sleeve_c='main', plate_c='accent', plate_edge='light', paul=None, collar='high', vambrace=None),
    '2': jacket(main='#4482b6', sleeve_c='#3a73a6', zip='#d8e0e8', collar='high', collar_c='#3a73a6', pockets=[(0.17, 1.38), (-0.17, 1.38)], pocket_c='#3a73a6'),
    '3': suit(main='#5b1a50', sleeve_c='#792665', fore_c='#302e46', under='#1c1c28',
              collar=None, buttons=None, belt='#281e32', buckle='#cc86a9'),
    '4': tee(main='#58569e', sleeve='none', hem=1.15, collar='scarf', collar_c='#3a3880', belt=None),
    '5': tee(main='#c4c1d9', sleeve='half', sleeve_L='#3c5697', sleeve_R='#3c5697', hem=1.04, collar='crew', collar_c='#e8e8f4'),
    '6': tee(main='#546642', sleeve='none', hem=1.0, under='#e9e5e9', pockets=[(0.18, 1.3), (-0.18, 1.3)], pocket_c='#9a3a56', belt='#7a2a40'),
    '7': jacket(main='#5a2fa8', sleeve_c='#d03a98', fat=0.05, sfat=0.065, sleeve='half', collar='high', collar_c='#d6d2ea', zip='#c8c0e8', pockets=[(0.16, 1.4)], pocket_c='#5a8ad8'),
    '8': jacket(main='#72513c', sleeve_c='#927350', under='#47362b', collar=None, zip=None,
                paul=1.09, paul_c='#5b3829', belt='#543321', tails=(0.49, '#85674c'), hem=0.98),
    '9': armor(main='#4c70b8', plate_c='#2f6ce0', plate_edge='#7aa0ee', paul=None, belt='#2a4c80', vambrace=None, plates='heavy'),
    '10': armor(main='#5a4a58', sleeve_c='#5a4a58', plate_c='#4b5a54', plate_edge='#d2dbd7', paul=None, belt='#2c2c34', pockets=[(0.0, 1.16)], pocket_c='#83603e', vambrace=None, plates='light'),
    '11': tee(main='#90285f', sleeve='short', hem=1.0, collar='crew', collar_c='#6e1a48'),
    '12': tee(main='#5a4775', sleeve='short', hem=1.0, collar='crew', collar_c='#302544'),
    '13': tee(main='#bf8753', sleeve='short', hem=1.0, collar='crew', collar_c='#54b0af'),
    '14': suit(main='#3a4e8d', collar=None, buttons=None, cuffs='#d5c9bb', hem=0.96),
    '15': suit(main='#88325f', sleeve_c='#88325f', under='#7a4ea0', collar=None, buttons=None,
               paul=1.02, paul_c='#b73476', paul2='#4345a5', belt='#3d2951', tails=(0.61, '#9f3263'), hem=0.96),
    '16': jacket(main='#445654', sleeve_c='#3a4c4a', collar_c='#344446', pockets=[(0.17, 1.3), (-0.17, 1.3)], pocket_c='#344446', paul=0.8, paul_c='#344446'),
    '17': jacket(main='#3f466a', sleeve_c='#4a527a', collar='hood', collar_c='#2a2f44', zip=None, pockets=[(0.0, 1.14)], pocket_c='#2a2f44', fat=0.045),
    '18': jacket(main='#4a3175', sleeve_c='#4a3175', collar='hood', collar_c='#3a2860', zip=None, pockets=[(0.0, 1.14)], pocket_c='#3a2860', fat=0.045),
    '19': jacket(main='#004058', sleeve_c='#0a566a', low_c='#c8aa58', collar='crew', collar_c='#5ac8b8', hem=0.96, zip='#b8a050', fat=0.044),
    '20': tee(main='#988cac', sleeve='none', hem=1.04, collar='crew', collar_c='#96558d', sleeve_L='#c47bb0'),
    '21': suit(main='#a17f7f', sleeve_c='#a17f7f', under='#185268', collar='lapel', collar_c='#185268', belt='#3a8a8a', belt_y=1.1, tails=(0.5, '#185268'), hem=0.96, buttons=None),
    '23': armor(main='#495552', plate_c='#5a6a68', plate_edge='#bcc5cd', paul=1.1, belt='#2b4033', plates='heavy', vambrace='#495552'),
    '24': armor(main='#4850a8', sleeve_c='#4850a8', plate_c='#b44b83', plate_edge='#cb83bc', paul=1.1, paul_c='#4850a8', vambrace='#4850a8', belt='#2a2f70'),
    '25': tee(main='#c93d2e', sleeve='short', collar='polo', collar_c='#771510', hem=1.0),
    '26': tee(main='#2a6cc1', sleeve='short', collar='polo', collar_c='#3a7cd1', hem=0.98, buttons=None),
    '27': jacket(main='#8cc1e0', sleeve='none', collar='hood', collar_c='#b974d5', zip='#383a69', pockets=[(0.15, 1.18), (-0.15, 1.18)], pocket_c='#b974d5'),
    '28': suit(main='#894c58', collar=None, cuffs='#efeee7', hem=0.96, buttons=None),
    '29': armor(main='#264031', plate_c='#2c3a44', plate_edge='#6288b4', paul=1.0, paul_c='#54112f', cape=(0.5, '#264031'), vambrace='#364448', belt='#54112f'),
    '30': armor(main='#8498cc', sleeve_c='#2a3a9a', plate_c='#2a3a9a', plate_edge='#dbdbf0', paul=None, belt='#2a3a9a', vambrace=None, plates='light'),
    '31': armor(main='#b1b6d5', sleeve_c='#aab0cc', plate_c='#e2e5ee', plate_edge='#806895', paul=1.0, paul_c='#e2e5ee', belt='#243848', vambrace='#aab0cc', plates='heavy'),
    '32-0': armor(main='#6a5a80', sleeve_L='#6a5a80', sleeve_R='#e9c1b3', fore_c='#7a6a90', plate_c='#585c97', plate_edge='#a47a6a', paul=None, belt='#2a3a30', vambrace=None),
    '33': jacket(main='#8da16a', sleeve_c='#263861', fore_c='#9fb465', collar='high', collar_c='#263861',
                 low_c='#8da16a', zip='#cbd48d', belt='#273253', buckle='#ccdc85', hem=0.98),
    '34': armor(main='#8c8290', plate_c='#bbaebb', plate_edge='#e3dee2', paul=1.3, paul2='#a0969e', belt='#4e3138', vambrace='#8c8290', plates='heavy', fat=0.06),
    '35': armor(main='#2f4a8a', plate_c='#9b2d3b', plate_edge='#d3a887', paul=1.15, paul_c='#9b2d3b', belt='#4e1026', vambrace='#9b2d3b', plates='heavy', extra=horn_pads(None)),
    '36': armor(main='#1f678a', plate_c='#1f678a', plate_edge='#7ac8d8', paul=0.9, paul_c='#17468d', belt='#2d1d46', vambrace='#17468d', extra=x36),
    '37': armor(main='#aa95b5', plate_c='#282d9f', plate_edge='#e7e2ea', paul=0.0, belt='#8c7ab0', vambrace='#aa95b5', plates='heavy', fat=0.06, extra=x37),
    '39': armor(main='#54639b', sleeve_c='#a14c36', plate_c='#93b5e9', plate_edge='#ccdbf4', paul=1.0, paul_c='#54639b', belt='#2a3a5a', vambrace='#a14c36'),
    '40': jacket(main='#ae2944', sleeve_c='#a02440', collar='high', collar_c='#d03a58', pockets=[(0.17, 1.3), (-0.17, 1.3)], pocket_c='#8e1c34', zip='#eeecf2', hem=0.98),
    '41': armor(main='#b2c3e9', sleeve_c='#6a5a60', plate_c='#b2c3e9', plate_edge='#d8c870', paul=1.2, paul_c='#c8b868', belt='#aca669', vambrace='#c8b868', plates='light'),
    '42': suit(main='#20466f', sleeve_c='#20466f', under='#e3eaf7', collar='lapel', collar_c='#d6a27d', belt='#d6a27d', belt_y=1.12, tails=(0.5, '#20466f'), hem=0.96, buttons=None),
    '50': armor(main='#47515a', sleeve_c='#3a424a', plate_c='#5a646e', plate_edge='#6e818d', paul=1.2, paul_c='#3a424a', cape=(0.45, '#2c2a34'), belt='#6e818d', plates='heavy', vambrace='#5a646e'),
    '51': tee(main='#569756', sleeve='long', sleeve_c='#4a8a4a', collar='v', collar_c='#a5994a', hem=0.98, strap='#4a3a2a', belt='#4a3a2a', tails=(0.7, '#4a8a4a'), spread=130),
    '52': armor(main='#566e30', sleeve_c='#4a6228', plate_c='#566e30', plate_edge='#87ad4b', paul=1.3, paul_c='#566e30', belt='#323746', vambrace='#4a6228', plates='heavy', fat=0.055),
    '53': armor(main='#89b161', sleeve_c='#6a8a48', plate_c='#89b161', plate_edge='#ccdd98', paul=1.2, paul_c='#ad9858', belt='#5b451f', vambrace='#ad9858', plates='heavy', fat=0.055),
    '55': armor(main='#9b9961', sleeve_c='#a3784a', plate_c='#9b9961', plate_edge='#d4d398', paul=1.35, paul_c='#c4583a', paul2='#d4a020', belt='#743b24', vambrace='#a3784a', plates='heavy', fat=0.05),
    '56': tee(main='#a7443a', sleeve='long', sleeve_c='#a7443a', collar='crew', collar_c='#a7443a', hem=1.02, belt='#4a3220', buckle='#d6aa4a', under='#2b3f6c'),
}


def tailored(bvh, lapel, shirt, trim):
    """Wide stepped lapels on the two Fixers, with a separate inset shirt."""
    R.plate(bvh, [(-.095,1.603),(.095,1.603),(.069,1.332),(0,1.237),(-.069,1.332)],
            shirt, offset=.019, rim=.006, mat='cloth')
    for sx in (-1,1):
        R.plate(bvh, [(sx*x,y) for x,y in [
            (.097,1.65),(.227,1.564),(.148,1.535),(.201,1.487),
            (.011,1.21),(.072,1.468)]], lapel,offset=.032,rim=.012,mat='cloth')
        K.ball(front(bvh, sx*.131,1.567,.046),.014,trim,'torso','gold',segments=8,rings=6)
    for y in (1.215,1.136,1.057):
        K.ball(front(bvh,0,y,.028),.016,trim,'torso','gold',segments=10,rings=6)


def fixer(bvh, col):
    tailored(bvh,'#3849bb','#b286cc','#ffd66b')
    R.plate(bvh, [(-.026,1.589),(.026,1.589),(.017,1.539),(.032,1.354),
                  (0,1.314),(-.032,1.354),(-.017,1.539)], '#e5ac54', offset=.041, rim=.006)
    for sx in (-1,1):
        for y in (1.285,1.351):
            stitch(bvh,[(sx*.12,y),(sx*.164,y-.017),(sx*.197,y-.043)],'#f4ab53',.014,.023)


def blazer(bvh, col):
    tailored(bvh,'#ed81c8','#212031','#d3c6dc')
    for sx in (-1,1):
        R.plate(bvh,[(sx*x,y) for x,y in [(.15,1.435),(.128,1.474),(.099,1.413)]],
                '#787fc3',offset=.044,rim=.004)


def duster(bvh, col):
    for sx in (-1,1):
        R.plate(bvh, [(sx*x,y) for x,y in [(.1,1.657),(.256,1.56),(.15,1.49),
                (.1,1.116),(.051,1.115),(.067,1.535)]], '#bea67a',offset=.021,mat='cloth')
    path = [(.229,1.606),(.19,1.536),(.09,1.415),(-.03,1.287),(-.158,1.103)]
    stitch(bvh,path,'#402424',.044,.045)
    stitch(bvh,path,'#9a5b30',.032,.068)
    K.bar(front(bvh,.087,1.407,.104),(.059,.04,.016),'#f4c466','torso','gold',rot=(0,0,-.67))
    K.bar(front(bvh,.087,1.407,.118),(.036,.022,.009),'#5c3829','torso','leather',rot=(0,0,-.67))


def track(bvh, col):
    for sx in (-1,1):
        R.plate(bvh,[(sx*x,y) for x,y in [
            (.156,1.617),(.235,1.57),(.255,1.42),(.185,1.234),(.08,1.19),
            (.13,1.308),(.09,1.335),(.142,1.386),(.106,1.423),(.157,1.47),(.129,1.522)]],
            '#314687',offset=.022,rim=.008,mat='cloth')
        stitch(bvh,[(sx*.04,1.144),(sx*.095,1.207),(sx*.16,1.235)],'#d0df93',.012,.022)
    K.bar(front(bvh,0,1.531,.034),(.022,.039,.01),'#d0df93','torso','steel')


def overalls(bvh, col):  # 56: bib and straps over the red shirt
    pad(bvh, 0, 1.2, 0.24, 0.22, '#2b3f6c', depth=0.03, bevel=0.01)
    for sx in (-1, 1):
        stitch(bvh, [(sx * 0.1, 1.31), (sx * 0.12, 1.45), (sx * 0.1, 1.58)], '#2b3f6c', r=0.024, off=0.016)
        K.ball(front(bvh, sx * 0.1, 1.3, 0.03), 0.014, '#d6aa4a', 'torso', 'gold', segments=8, rings=6)


RECIPES['56']['extra'] = overalls
RECIPES['3']['extra'] = blazer
RECIPES['8']['extra'] = duster
RECIPES['15']['extra'] = fixer
RECIPES['33']['extra'] = track


INK = '#202035'
PEARL = '#e2eff2'
GOLD = '#ecb75d'
MINT = '#5ef1dd'
SIDES = (-1, 1)


def seam(bvh, points, col, radius=.009, offset=.02, side=1):
    # Sample each segment individually so folded trim follows the chest, even at sharp corners.
    path = []
    for a,b in zip(points,points[1:]):
        n = math.ceil(math.dist(a,b)/.04)
        for j in range(n):
            x,y = (u+(v-u)*j/n for u,v in zip(a,b))
            path.append(front(bvh,x,y,offset,side))
    path.append(front(bvh,*points[-1],offset,side))
    R.tube(path,radius,radius,col,'torso','cloth',hint=(0,0,1))


def button(bvh,x,y,c,r=.014,off=.03,mat='steel'):
    K.rod(front(bvh,x,y,off-.013),front(bvh,x,y,off+.004),r,r*.89,c,'torso',mat,segments=10,bevel=.002)


def patch(bvh,x,y,width,height,colour,edge,off=.027):
    pad(bvh,x,y,width,height,colour,depth=off)
    seam(bvh,[(x-width*.49,y+height*.27),(x,y+height*.11),(x+width*.49,y+height*.27)],edge,.008,off+.005)
    button(bvh,x,y+height*.11,GOLD,.01,off+.016)


def flowers(bvh,x,y,r,c,off):
    p = front(bvh,x,y,off)
    for j in range(5):
        a = math.tau*j/5
        K.ball(p+V((math.sin(a)*r,math.cos(a)*r,0)),(.58*r,.89*r,.41*r),
               c,'torso','cloth',segments=7,rings=4,rot=(0,0,-a))
    K.ball(p+V((0,0,r*.37)),.57*r,GOLD,'torso','gold',segments=8,rings=4)


def crew(i,bvh,main):
    pale = lighten(main,.32)
    if i in (4,11,12,13,17,18,25):
        # Raised, tapering folds at the waist.
        for j in range(3):
            y=1.12+j*.053
            path = [front(bvh,x,y+dy,.008) for x,dy in
                    [(-.159,.038),(-.09,.002),(.023,-.01),(.09,.004),(.172,.053)]]
            K.sweep(path,[.003,.012,.015,.009,0],lighten(main,.12),'torso','cloth',segments=6)
    if i==0:
        for s in SIDES:
            R.plate(bvh,[(s*x,y) for x,y in [(.159,1.61),(.235,1.582),(.249,1.34),(.165,1.119),(.136,1.117),(.173,1.37)]],
                    '#7d402d',offset=.022,mat='leather')
        belt = [(.193,1.592),(.127,1.479),(-.015,1.342),(-.167,1.146)]
        seam(bvh,belt,'#40262a',.054,.045)
        seam(bvh,belt,'#905032',.038,.072)
        for x,y in [(.116,1.465),(.07,1.417),(-.118,1.211)]:
            K.bar(front(bvh,x,y,.119),(.057,.014,.009),'#ced6d5','torso','steel',rot=(0,0,-.705))
        for j in range(3):
            K.bar(front(bvh,-.065+j*.037,1.263+j*.043,.106),(.069,.026,.028),'#754631',
                  'torso','leather',edge='#d38e54',rot=(0,0,-.72))
    elif i in (4,5,20,27):
        if i==4:
            for j in range(3):
                seam(bvh,[(-.143,1.597),(-.092,1.512-j*.036),(.026,1.467-j*.044),(.117,1.53-j*.026),(.167,1.6)],
                     ['#302566','#493997','#342e7a'][j],.028,.029)
        elif i==5:
            for s in SIDES:
                R.plate(bvh,[(s*x,y) for x,y in [(.222,1.54),(.271,1.469),(.168,1.118),(.025,1.091),(.14,1.277)]],
                        '#355a9e',offset=.02,mat='cloth')
                seam(bvh,[(s*.239,1.49),(s*.167,1.32),(s*.028,1.102)],'#8297d9',.017,.03)
        else:
            for j in range(6):
                y=1.12+.072*j
                for s in SIDES:
                    x=.134+.013*j
                    col=['#89d9ed','#f1c2f5','#9d9fe7','#c4f0dd'][int(j+s)%4]
                    R.plate(bvh,[(s*.02,y+.027),(s*x,y+.112),(s*x,y+.063),(s*.02,y-.019)],
                            col,offset=.023,rim=.004,depth=.018,mat='glass')
            for s in SIDES:
                seam(bvh,[(s*.221,1.581),(s*.248,1.446),(s*.152,1.124)],INK,.014,.026)
            if i==27:
                seam(bvh,[(0,1.598),(0,1.105)],'#484074',.015,.041)
                for s in SIDES:
                    seam(bvh,[(s*.153,1.622),(s*.08,1.527),(s*.016,1.486)],'#c995fa',.025,.038)
    elif i==6:
        R.plate(bvh,[(-.166,1.609),(.16,1.609),(.068,1.247),(0,1.092),(-.079,1.209)],'#efe0d8',offset=.016,mat='cloth')
        for s in SIDES:
            seam(bvh,[(s*.144,1.597),(s*.064,1.233),(s*.032,1.113)],'#87a557',.016,.03)
            patch(bvh,s*.179,1.379,.104,.144,'#ab4572','#ffacbc',.047)
            seam(bvh,[(s*.179,1.452),(s*.179,1.348)],INK,.013,.059)
    elif i==11:
        for j in range(4):
            x,y=-.18+.022*j,1.53-.046*j
            seam(bvh,[(x,y),(x+.079,y-.014),(x+.129,y+.015)],'#561934',.01,.017)
        R.plate(bvh,[(-.19,1.14),(.189,1.151),(.157,.99),(.103,1.049),(.058,1.015),
                     (.045,1.092),(-.022,.974),(-.094,1.054),(-.164,.998)],main,offset=.024,mat='cloth')
    elif i==12:
        # PUNK, laid out in continuous strokes on an angled baseline.
        letters = [
            [[(0,0),(0,1),(.79,1),(1,.74),(.78,.51),(0,.51)]],
            [[(0,1),(0,.17),(.26,0),(.74,0),(1,.17),(1,1)]],
            [[(0,0),(0,1),(1,0),(1,1)]],
            [[(0,0),(0,1)],[(1,1),(0,.46),(1,0)]]]
        for j,strokes in enumerate(letters):
            for stroke in strokes:
                pts = [(-.19+j*.1+.063*x+.018*y,1.307+j*.025+.115*y) for x,y in stroke]
                seam(bvh,pts,'#442445',.021,.02)
                seam(bvh,pts,'#ff70b4',.013,.037)
        seam(bvh,[(-.17,1.255),(.014,1.309),(.191,1.341)],'#fa79bd',.011,.026)
    elif i in (17,18):
        # Split drop hood with a raised edge, metal eyelets and knotted cords.
        K.ball((0,1.525,-.187),(.213,.192,.132),lighten(main,-.16),'torso','cloth')
        for s in SIDES:
            seam(bvh,[(s*.18,1.584),(s*.126,1.543),(0,1.491)],lighten(main,-.25),.028,.02)
            button(bvh,s*.089,1.531,GOLD,.019,.057)
            seam(bvh,[(s*.089,1.532),(s*.086,1.437),(s*.095,1.34+.03*s)],
                 GOLD if i==18 else PEARL,.01,.056)
            button(bvh,s*.095,1.34+.03*s,INK,.012,.059)
            seam(bvh,[(s*.071,1.207),(s*.13,1.126)],pale,.011,.02)
        if i==18:
            for j in range(3):
                seam(bvh,[(-.129+j*.042,1.247),(-.04+j*.035,1.352),(.009+j*.035,1.31),(.083+j*.042,1.423)],'#b598e8',.012,.032)
        else:
            for s in SIDES:
                seam(bvh,[(s*.18,1.59),(s*.157,1.379),(s*.124,1.115)],'#1c213a',.027,.042)
    elif i in (25,26):
        seam(bvh,[(0,1.602),(0,1.348 if i==25 else 1.076)],lighten(main,-.24),.019,.018)
        for j in range(3 if i==25 else 6):
            button(bvh,0,1.515-.073*j,GOLD,.011,.043)
        if i==25:
            pad(bvh,.137,1.463,.122,.049,PEARL)
            for j in range(5):
                K.bar(front(bvh,.091+.021*j,1.459,.035),(.005,.011,.005),INK,'torso','cloth',bevel=0)
        else:
            for x,y in [(-.129,1.299),(.175,1.43),(.084,1.167),(-.18,1.478),(.196,1.329)]:
                flowers(bvh,x,y,.024,'#a4e9ff',.022)
            for j in range(13):
                t = math.pi*j/12
                flowers(bvh,.138*math.cos(t),1.592-.226*math.sin(t),.02,
                        ['#e7354e','#ff9738','#f8d048'][j%3],.06)
    elif i==56:
        R.plate(bvh,[(-.154,1.413),(.154,1.413),(.174,1.092),(-.174,1.092)],'#335594',offset=.043,mat='cloth')
        patch(bvh,0,1.264,.18,.124,'#2b437c','#7d98c5',.066)
        for s in SIDES:
            seam(bvh,[(s*.137,1.41),(s*.13,1.609)],'#2e457d',.031,.031)
            button(bvh,s*.132,1.397,GOLD,.023,.067)


def outerwear(i,bvh,main,trim):
    if i in (14,28):
        tailored(bvh,'#23376e' if i==14 else '#6d333c', '#9ebbe7' if i==14 else '#fff4d4',GOLD)
        R.plate(bvh,[(-.035,1.579),(.035,1.579),(.019,1.519),(.035,1.35),
                     (0,1.314),(-.035,1.35),(-.019,1.519)],'#693682',offset=.05,rim=.004,mat='cloth')
        for j in range(4):
            y=1.36+j*.041
            seam(bvh,[(-.019,y),(.019,y+.023)],'#c59cea',.005,.057)
        for s in SIDES:
            seam(bvh,[(s*.15,1.588),(s*.091,1.519),(s*.139,1.482),(s*.021,1.241)],GOLD,.007,.044)
            if i==28:
                for k in range(3):
                    x=s*(.077+k*.042)
                    seam(bvh,[(x,1.132),(x*1.32,1.261),(x*1.41,1.397)],'#e3ab89',.004,.018)
            else:
                seam(bvh,[(s*.264,1.466),(s*.18,1.45),(s*.073,1.409)],GOLD,.011,.032)
    elif i in (21,42):
        # Lapped neckbands, rolled sash and a jewel in its setting.
        c = '#195267' if i==21 else '#4577b0'
        for s in SIDES:
            path=[(s*.139,1.616),(s*.072,1.502),(-s*.059,1.317),(-s*.12,1.199)]
            seam(bvh,path,c,.051,.033+.014*s)
            seam(bvh,[(x+s*.028,y) for x,y in path],trim,.013,.079+.015*s)
            for k in range(3):
                x=s*(.127+k*.04)
                seam(bvh,[(x,1.213),(x*1.08,1.359),(x*1.31,1.517)],lighten(main,.17),.009,.018)
        for k in range(3):
            R.tube(waist_ring(1.113+.037*k,.037,.04,1),.026,.024,
                   [c,trim,c][k],'torso','cloth',closed=True)
        button(bvh,0,1.194,GOLD,.066,.115)
        button(bvh,0,1.194,'#9ddfb5',.05,.124,'glass')
    elif i in (2,7,16,19,40):
        for s in SIDES:
            if i in (2,16):
                patch(bvh,s*.139,1.423,.146,.115,lighten(main,-.12),trim)
                seam(bvh,[(s*.082,1.24),(s*.177,1.306)],trim,.008,.028)
            elif i==7:
                seam(bvh,[(s*.172,1.59),(s*.135,1.46),(s*.164,1.236),(s*.143,1.099)],'#8951ef',.027,.022)
            elif i==19:
                seam(bvh,[(s*.21,1.553),(s*.123,1.429),(s*.039,1.371),(s*.039,1.101)],GOLD,.026,.017)
                for j in range(3):
                    y=1.138+j*.073
                    seam(bvh,[(s*.061,y),(s*.18,y+.041)],'#eab955',.029,.023)
            else:
                seam(bvh,[(s*.153,1.6),(s*.095,1.542),(.04,1.485)],'#ff8a98',.025,.025)
                seam(bvh,[(s*.191,1.552),(s*.19,1.348),(s*.151,1.118)],'#75213a',.013,.019)
        if i in (7,40):
            for j in range(4):
                p=front(bvh,0,1.189+j*.092,.042)
                K.bar(p,(.061,.025,.012),PEARL,'torso','steel',edge='#9db8bf')
                K.bar(p+V((.017,0,.013)),(.012,.024,.005),INK,'torso','steel')
        else:
            K.bar(front(bvh,0,1.5,.028),(.017,.033,.009),GOLD,'torso','gold')
    elif i==51:
        for s in SIDES:
            seam(bvh,[(s*.127,1.611),(s*.05,1.491),(0,1.46)],GOLD,.017,.029)
        for side in SIDES:
            seam(bvh,[(.206,1.58),(.078,1.411),(-.159,1.116)],'#68432c',.043,.041,side)
        K.bar(front(bvh,.072,1.404,.09),(.06,.03,.014),GOLD,'torso','gold',rot=(0,0,-.69))
    elif i in (3,8,15,33):
        for s in SIDES:
            seam(bvh,[(s*.192,1.544),(s*.222,1.422),(s*.14,1.136)],lighten(main,.32),.009,.026)
            if i==15:
                for x,y in ((.15,1.48),(.17,1.46),(.19,1.44)):
                    button(bvh,s*x,y,GOLD,.012,.045)
            if i==8:
                patch(bvh,s*.114,1.197,.133,.121,'#855735','#bd9960',.032)



def battle(i,bvh,s,roles):
    c = roles.get(s['plate_c'],s['plate_c'])
    edge = roles.get(s['plate_edge'],s['plate_edge'])
    metal = lighten(c,-.39)
    # Distinct armour extends onto the legs. Keep knees and greaves independent
    # of the moving thighs, and clear of the boots already on the citizen.
    for key,j in J1.items():
        sign,hip,knee,ankle = j['sx'],j['hip'],j['knee'],j['ankle']
        if i not in (10,1,30):
            R.shell(hip,knee,.15,.142,55,(sign*.38,0,1),c,'leg'+key,rim=edge,
                    t0=.24,t1=.72,taper=.31,thick=.016)
            R.cap(knee+V((0,0,.058)),.122,(0,.1,1),58,metal,'knee'+key,rim=edge,thick=.015)
            if s['plates']=='heavy' or i in (35,36,41,55):
                R.shell(knee,ankle,.178,.15,52,(sign*.26,0,1),c,'knee'+key,rim=edge,
                        t0=.26,t1=.83,taper=.33,thick=.017)
        if i in (24,34,35,37,41,52,53,55):
            # Layered pauldrons with a metal pin at the load-bearing joint.
            p = R.mix(j['sh'],j['el'],.21)
            arm = 'arm'+key
            R.shell(j['sh'],j['el'],.16,.139,80,(sign*.83,0,.6),s.get('paul_c',c),arm,
                    rim=edge,t0=.06,t1=.57,taper=.41)
            K.rod(p+V((0,0,.123)),p+V((0,0,.154)),.032,.027,metal,arm,'steel',edge=edge)
            K.rod(p+V((0,0,.153)),p+V((0,0,.158)),.017,.017,edge,arm,'steel')
        if i in (24,32,36,37,39,53):
            for k in range(3):
                a = R.mix(j['sh'],j['el'],.38+.167*k)
                K.band(a,j['el']-j['sh'],.123,.116,.04,metal if k==1 else edge,'arm'+key,'steel',edge=c)
        if i in (24,36,39,52,53):
            r = .051 if i==36 else .064
            K.rod((sign*.166,1.221,-.208),(sign*.166,1.615,-.208),r,r,c,'torso','steel',edge=edge)
            K.band((sign*.166,1.537,-.208),(0,1,0),r+.006,r+.006,.044,edge,'torso','steel')
        if i not in (50,29):
            seam(bvh,[(sign*.193,1.552),(sign*.151,1.416),(sign*.059,1.362)],edge,.012,.044,-1)
    if i==10:
        # The ammunition webbing sits above the original vest.
        for j in range(-2,3):
            x=j*.078
            p=front(bvh,x,1.295,.072)
            K.bar(p,(.036,.09,.029),'#96653a','torso','leather',edge='#dfb073',bevel=.009)
            K.bar(p+V((0,.053,.022)),(.038,.031,.017),'#d4a163','torso','leather')
            K.ball(p+V((0,.046,.044)),.011,INK,'torso','steel',segments=8,rings=5)
        for sign in SIDES:
            seam(bvh,[(sign*.174,1.604),(sign*.18,1.448),(sign*.15,1.374)],'#91aca7',.028,.049)
    elif i in (1,9,23,30,31,34,41):
        # Custom chest silhouettes across the entire breastplate.
        outlines = {
            1: [(0,1.556),(.14,1.579),(.263,1.5),(.165,1.483),(.059,1.37),(0,1.413)],
            9: [(.018,1.567),(.192,1.595),(.268,1.514),(.213,1.376),(.092,1.368),(.018,1.419)],
            23:[(0,1.565),(.22,1.539),(.244,1.446),(.132,1.418),(0,1.426)],
            30:[(0,1.57),(.245,1.537),(.241,1.432),(.134,1.365),(.087,1.182),(0,1.132)],
            31:[(0,1.58),(.2,1.586),(.278,1.502),(.179,1.351),(.132,1.182),(0,1.182)],
            34:[(.012,1.551),(.139,1.605),(.236,1.534),(.211,1.413),(.048,1.293),(.012,1.34)],
            41:[(0,1.596),(.192,1.58),(.233,1.478),(.154,1.345),(.082,1.111),(0,1.15)]}
        for sign in SIDES:
            shape = [(sign*x,y) for x,y in outlines[i]]
            R.plate(bvh,shape,lighten(c,.17 if i!=30 else .55),offset=.057,rim=.012,depth=.049)
            seam(bvh,shape[1:4],edge,.012,.072)
            if i in (23,34,41):
                for k in range(3):
                    y=1.21+k*.065
                    seam(bvh,[(sign*.127,y),(sign*.19,y+.058)],GOLD if i==41 else metal,.021,.052)
            if i==9:
                patch(bvh,sign*.167,1.258,.086,.122,c,edge,.064)
        if i==31:
            for width,colour,off in [(.092,INK,.086),(.059,MINT,.099)]:
                R.plate(bvh,[(-width,1.48),(width,1.48),(0,1.48-width*1.36)],colour,
                        offset=off,rim=.006,depth=.02,mat='steel' if colour==INK else 'glow_blue')
        if i==1:
            button(bvh,0,1.497,PEARL,.047,.091)
        if i==30:
            button(bvh,0,1.496,'#563eca',.037,.093)
    elif i in (24,32,37):
        for sign in SIDES:
            panel_c = '#b22b71' if i==24 and sign<0 else '#dba449' if i==37 else '#48589b'
            for k in range(3):
                y=1.426+k*.048
                seam(bvh,[(sign*.058,y),(sign*.19,y+.009)],panel_c,.024,.062)
                seam(bvh,[(sign*.075,y+.012),(sign*.175,y+.021)],edge,.006,.089)
        if i==24:
            seam(bvh,[(.187,1.592),(.121,1.447),(-.063,1.26),(-.132,1.097)],'#252555',.04,.101)
            for sign in SIDES:
                for k in range(2):
                    a=(sign*.178,1.551,-.189-.094*k)
                    K.rod(a,(a[0],1.799,a[2]),.055,.048,INK,'torso','steel',edge=c)
                    K.band((a[0],1.774,a[2]),(0,1,0),.055,.055,.038,'#ba4883','torso','steel')
        elif i==32:
            for j in range(4):
                seam(bvh,[(-.137+j*.043,1.407),(-.117+j*.035,1.299),(.138,1.19+j*.025)],
                     [INK,'#ac713f','#358288','#6fd6d5'][j],.014,.067)
            button(bvh,.17,1.277,MINT,.029,.09,'glow')
        else:
            R.plate(bvh,[(-.067,1.612),(.034,1.612),(.119,1.434),(.044,1.17),(-.081,1.167),(-.015,1.432)],c,offset=.102,depth=.073)
    elif i in (29,36):
        for sign in SIDES:
            path=[(sign*.197,1.59),(sign*.043,1.481),(-sign*.154,1.331)]
            seam(bvh,path,'#235348' if i==29 else '#3ba3be',.052,.061+.027*sign)
            seam(bvh,path,lighten(c,.32),.01,.116+.027*sign)
        for j in range(3):
            seam(bvh,[(-.115,1.277-.04*j),(0,1.203-.04*j),(.115,1.277-.04*j)],metal,.015,.05)
        if i==29:
            for j in range(3):
                R.shell(J1['L']['sh'],J1['L']['el'],.185-.012*j,.181-.012*j,86,(.56,.33,1),
                        '#982f49','armL',rim=GOLD,t0=.035+.183*j,t1=.29+.183*j)
    elif i==35:
        for sign in SIDES:
            for j in range(3):
                seam(bvh,[(sign*.076,1.482-.061*j),(sign*.223,1.553-.067*j)],'#d55736',.027,.051)
        p=front(bvh,0,1.423,.071)
        for w,h,z,col in [(.113,.159,0,INK),(.088,.135,.018,'#d24620'),(.054,.112,.031,'#ffb633'),(.018,.085,.043,INK)]:
            K.extrude([p+V((x,y,z)) for x,y in [(0,h),(w,0),(0,-h),(-w,0)]],.013,col,'torso','glass',axis='z')
    elif i in (39,50):
        p=front(bvh,0,1.376,.073)
        K.bar(p,(.139,.128,.039),INK,'torso','steel',edge=edge,bevel=.014)
        for j,col in enumerate(('#ea5135','#669ec6',MINT)):
            K.bar(p+V((-.078+j*.075,.024,.041)),(.025,.063,.008),col,'torso','glass')
        for j in range(5):
            K.bar(p+V((-.083+j*.042,-.071,.044)),(.012,.013,.006),PEARL,'torso','steel')
        if i==39:
            for sign in SIDES:
                K.sweep([(sign*.101,1.38,.251),(sign*.198,1.363,.267),(sign*.275,1.19,.25),
                         (sign*.225,1.12,.177),(sign*.143,1.135,.139)],.027,'#38518d','torso','rubber')
        else:
            for j in range(-3,4):
                seam(bvh,[(j*.055,1.591),(j*.064,1.507)],edge,.016,.056)
    elif i in (52,53,55):
        for sign in SIDES:
            shape=[(sign*x,y) for x,y in [(.011,1.599),(.186,1.571),(.26,1.485),(.212,1.376),(.082,1.357),(.013,1.41)]]
            R.plate(bvh,shape,'#cb4c34' if i==55 else c,offset=.058,rim=.016,depth=.048)
            seam(bvh,shape[2:],edge,.012,.074)
            for j in range(3):
                y=1.179+j*.06
                seam(bvh,[(sign*.02,y),(sign*.136,y+.038)],'#c49044' if i!=52 else c,.025,.054)
        if i==53:
            for j in range(3):
                y=1.36+.064*j
                seam(bvh,[(-.098,y),(0,y+.009),(.098,y)],INK,.029,.084)
                seam(bvh,[(-.085,y),(0,y+.009),(.085,y)],'#74b7ac',.015,.105)
        if i==52:
            for sign in SIDES:
                K.bar((sign*.164,1.606,-.067),(.056,.115,.088),c,'torso','armor',edge=edge,rot=(0,0,sign*.2))
        if i==55:
            button(bvh,0,1.554,metal,.059,.099)
            button(bvh,0,1.554,MINT,.034,.107,'glow')



def tailor(i,bvh,s,roles):
    main = roles.get(s['main'],s['main'])
    trim = {
        0:'#f3b558', 2:PEARL, 5:'#6485bf', 7:'#f18fc9', 11:'#510f36', 13:'#62d9da',
        14:GOLD,16:'#6d9486',17:'#a6add9',18:'#8966be',19:GOLD,21:'#318d98',
        25:'#faba57',26:'#69abf1',28:'#f4c781',33:'#cce66c',40:'#fd7392',42:'#ebaa62',51:GOLD,
    }.get(i,lighten(main,.34))
    # The hem and bands sit on the same bones as their respective sleeves.
    if not s.get('belt'):
        R.tube(waist_ring(max(1.055,s['hem']+.013),.019,s['fat'],s['hem']),
               .014,.017,lighten(main,-.27),'torso','cloth',closed=True)
    for key,j in J1.items():
        sh,el=j['sh'],j['el']
        if s['sleeve']!='none':
            t=.52 if s['sleeve']=='short' else .78
            r=.094+s.get('sfat',s['fat']*.55)
            K.band(R.mix(sh,el,t),el-sh,r+.005,r,.042,trim,'arm'+key,'cloth',bevel=.004)
            if i in (2,7,13,16,19,25,26,33,40):
                ring(R.mix(sh,el,t-.138),el-sh,r,.007,trim,'arm'+key)
        if i in (7,19,40):
            for a in (.1,.34,.59):
                K.ball(R.mix(sh,el,a),(.157,.093,.148),s['sleeve_c'],'arm'+key,'cloth',rot=(0,0,j['sx']*.33))
    if not s.get('plates'):
        for sign in SIDES:
            seam(bvh,[(sign*.218,1.56),(sign*.13,1.507),(0,1.504)],lighten(main,.21),.009,.018,-1)
            seam(bvh,[(sign*.181,1.483),(sign*.178,1.365),(sign*.137,1.148)],lighten(main,-.22),.008,.015,-1)
        crew(i,bvh,main)
        outerwear(i,bvh,main,trim)
    else:
        battle(i,bvh,s,roles)


def build(art_id, clear=True):
    if clear:
        K.clear_scene_objects()
    R.PIECES.clear()
    a = K.Art('cloth/' + art_id)
    c = a.roles()
    spec = RECIPES[art_id]
    bvh = garment(c, spec)
    tailor(int(art_id.split('-')[0]), bvh, spec, c)
    parts = R.take()
    rig = R.armature('ClothRig', 1.0)
    rig['bare'] = True
    rig['covers'] = 'torso'
    mesh = K.make_object('cloth ' + art_id, parts, rig)
    return rig, mesh


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ids = [a for a in argv if not a.startswith('--')] or list(RECIPES)
    K.reset()
    R.GAME_LIFT = 1.3
    os.makedirs(K.MODELS, exist_ok=True)
    for art_id in ids:
        rig, mesh = build(art_id)
        K.export_object('cloth-' + art_id, [rig, mesh])


if __name__ == '__main__':
    main()
