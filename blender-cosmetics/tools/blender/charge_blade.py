"""
The Charge Blade (weapon 15-0), modelled after the Monster Hunter weapon: a big haft-and-frame
weapon that changes between an axe and a sword.

  axe:    a broad fan-shaped axe head stands out in front of the frame, the sword tucked away inside it
  sword:  the head folds up beside the frame and the long blade slides out of the top

The model is stored in its axe shape. Two parts carry a `morph` note that tells the game how to move
them into the sword shape: the head turns about its hinge (rx) and the blade slides up the frame (dy).

  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --factory-startup \\
      --python tools/blender/charge_blade.py -- [--review]
"""
import json
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitx as K  # noqa: E402
from kitx import V  # noqa: E402

HUB = V((0.075, 0.74, 0.0))   # the head's hinge
TAIL = V((0.0, 0.50, 0.0))    # the blade's tail when tucked in
SLIDE = 0.36                   # how far the blade comes out
FOLD = -math.pi / 2            # the head folds down over the frame


def palette():
    a = K.Art('weapon/15-0')
    return {
        'head': '#8c88ac', 'head_dark': '#4c4a66', 'frame': '#5d8d98',
        'blade': '#9aaebe', 'phial': '#f2c64a', 'grip': '#3d3a47', 'metal': '#9aa6b8',
    }


def lift(c, k):
    return K.lighten(c, k)


def static_parts(c):
    """Haft, grip, pommel, the frame that holds the blade, the hinge and the phials."""
    # haft and grip
    K.rod((0, -0.30, 0), (0, 0.32, 0), 0.031, 0.031, c['grip'], mat='leather', segments=16, bevel=0.002)
    for i, y in enumerate([-0.14 + 0.05 * k for k in range(7)]):
        K.band((0, y, 0), (0, 1, 0), 0.036, 0.036, 0.016, '#6a6578' if i % 2 else '#2b2933', mat='leather', segments=16, bevel=0.001)
    # pommel: a heavy bulb and spike, and a strap loop
    K.ball((0, -0.335, 0), (0.05, 0.05, 0.05), c['metal'], mat='steel', segments=16, rings=10)
    K.rod((0, -0.37, 0), (0, -0.46, 0), 0.026, 0.004, lift(c['metal'], 0.1), mat='steel', segments=12)
    K.torus((0, -0.30, 0.055), (1, 0, 0), 0.04, 0.007, '#c9a24b', mat='gold', count=16)
    # guard collars where the frame meets the haft
    K.band((0, 0.30, 0), (0, 1, 0), 0.062, 0.062, 0.035, c['metal'], mat='steel', segments=18, bevel=0.004)
    K.band((0, 0.25, 0), (0, 1, 0), 0.044, 0.05, 0.03, lift(c['metal'], -0.2), mat='steel', segments=18, bevel=0.003)
    # the frame: a tall housing the blade slides into
    K.bar((0, 0.64, 0), (0.05, 0.34, 0.076), c['frame'], mat='steel', bevel=0.012, edge=lift(c['frame'], 0.3))
    for y in (0.31, 0.97):
        K.bar((0, y, 0), (0.06, 0.022, 0.092), lift(c['metal'], -0.15), mat='steel', bevel=0.008)
    # criss-cross braces on both sides of the frame, as in the picture
    for sx in (-1, 1):
        for sign in (-1, 1):
            K.hullp([(sx * 0.054, 0.64 + sign * 0.28, -0.07), (sx * 0.054, 0.64 + sign * 0.28, -0.045), (sx * 0.054, 0.64 - sign * 0.28, 0.07), (sx * 0.054, 0.64 - sign * 0.28, 0.045),
                     (sx * 0.044, 0.64 + sign * 0.28, -0.07), (sx * 0.044, 0.64 - sign * 0.28, 0.07)], lift(c['frame'], 0.35), mat='steel', bevel=0.002)
    # the hinge, with a bolt on each end
    K.rod((-0.07, 0.74, 0), (0.115, 0.74, 0), 0.058, 0.058, c['metal'], mat='steel', segments=20, bevel=0.004)
    for x in (-0.072, 0.118):
        K.rod((x, 0.74, 0), (x + (-0.012 if x < 0 else 0.012), 0.74, 0), 0.03, 0.03, '#c9a24b', mat='gold', segments=14, bevel=0.002)
    # two energy phials down the front of the frame
    for sx in (-1, 1):
        K.rod((sx * 0.032, 0.38, -0.086), (sx * 0.032, 0.86, -0.086), 0.02, 0.02, c['phial'], mat='glow_yellow', segments=12, bevel=0)
        for y in (0.375, 0.865):
            K.band((sx * 0.032, y, -0.086), (0, 1, 0), 0.026, 0.026, 0.014, '#6a5a2c', mat='steel', segments=12, bevel=0.001)
    # a short pick behind the top of the frame
    K.extrude([(0.0, 0.92, 0.05), (0.0, 1.06, 0.18), (0.0, 0.94, 0.17), (0.0, 0.78, 0.07), (0.0, 0.78, 0.04)], 0.016, c['metal'], mat='steel')
    for y in (0.42, 0.92):
        for sx in (-1, 1):
            K.ball((sx * 0.052, y, 0.052), 0.011, '#c0c8d6', mat='steel', segments=8, rings=6)


def head_parts(c):
    """The axe head: narrow at the hinge, broad at the cutting edge."""
    outer = [(0.30, -0.46), (0.26, -0.52), (0.17, -0.57), (0.06, -0.585), (-0.06, -0.585), (-0.17, -0.57), (-0.26, -0.52), (-0.30, -0.46)]
    inner = [(-0.10, -0.18), (-0.06, -0.03), (0.06, -0.03), (0.10, -0.18)]
    pts = outer + inner
    plate = [(HUB.x, HUB.y + dy, z) for dy, z in pts]
    K.extrude(plate, 0.0155, c['head'], mat='steel', bevel=0.5, rim=lift(c['head'], 0.45))
    # a darker inner panel, a bright cutting edge and rivets
    panel = [(HUB.x, HUB.y + dy * 0.62, -0.1 + (z + 0.1) * 0.62) for dy, z in outer] + [(HUB.x, HUB.y + dy * 0.7, z) for dy, z in inner[1:3]]
    K.extrude(panel, 0.0195, lift(c['head'], -0.3), mat='steel', bevel=0.4)
    edge = [(HUB.x, HUB.y + dy, z) for dy, z in outer]
    K.extrude(edge + [(HUB.x, HUB.y + dy * 0.93, z + 0.045) for dy, z in outer[::-1]], 0.0175, lift(c['head'], 0.55), mat='steel', bevel=0.3)
    for dy in (-0.2, -0.07, 0.07, 0.2):
        for sx in (-1, 1):
            K.ball((HUB.x + sx * 0.0215, HUB.y + dy, -0.47), 0.012, '#d8dde8', mat='steel', segments=8, rings=6)
    for sx in (-1, 1):
        K.ball((HUB.x + sx * 0.0175, HUB.y, -0.12), 0.026, '#c9a24b', mat='gold', segments=10, rings=8)


def blade_parts(c):
    """The sword blade, drawn from its tail (inside the frame) up to its tip, at the tucked-in position."""
    y0 = TAIL.y
    stations = [((0, y0, 0), 0.062, 0.062), ((0, y0 + 0.46, 0), 0.066, 0.064), ((0, y0 + 0.52, 0), 0.088, 0.066),
                ((0, y0 + 0.70, 0), 0.098, 0.066), ((0, y0 + 0.82, 0), 0.094, 0.064)]
    K.blade(stations, 0.017, c['blade'], tip=(0, y0 + 0.96, -0.05), profile='single', edge=lift(c['blade'], 0.55), mat='steel')
    # a groove of brighter metal down the middle, and a few teeth on the spine
    K.blade([((0.0, y0 + 0.54, 0.012), 0.02, 0.02), ((0.0, y0 + 0.80, 0.012), 0.016, 0.016)], 0.0195, lift(c['blade'], 0.2), tip=(0, y0 + 0.88, 0.008), profile='double', mat='steel')
    for k in range(4):
        y = y0 + 0.56 + k * 0.1
        K.hullp([(0, y, 0.062), (0, y + 0.05, 0.062), (0, y + 0.012, 0.094)], lift(c['blade'], -0.2), mat='steel', bevel=0)


def build():
    K.clear_scene_objects()
    K.R.PIECES.clear()
    c = palette()
    static_parts(c)
    static = K.R.take()
    head_parts(c)
    head = K.R.take()
    blade_parts(c)
    blade = K.R.take()
    objs = {
        'static': K.make_object('charge blade frame', static),
        'head': K.make_object('charge blade head', head, origin=HUB),
        'blade': K.make_object('charge blade sword', blade, origin=TAIL),
    }
    # how the game turns the axe into the sword: rotate about x, slide up y
    objs['head']['morph'] = json.dumps({'rx': FOLD})
    objs['blade']['morph'] = json.dumps({'dy': SLIDE})
    objs['head'].name, objs['blade'].name, objs['static'].name = 'morph_head', 'morph_blade', 'frame'
    return objs


def pose(objs, sword):
    objs['head'].rotation_euler = (FOLD if sword else 0, 0, 0)
    objs['blade'].location = K.B(TAIL + V((0, SLIDE if sword else 0, 0)))


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    K.reset()
    os.makedirs(K.MODELS, exist_ok=True)
    objs = build()
    pose(objs, False)
    K.export_object('weapon-15-0', list(objs.values()))
    if '--review' in argv:
        os.makedirs(K.REVIEW, exist_ok=True)
        K.R.studio()
        for i, sword in enumerate((False, True)):
            pose(objs, sword)
            K.render_views(list(objs.values()), os.path.join(K.REVIEW, 'w15-0_%d.png' % (i * 2) if False else K.REVIEW + '/_tmp_%d.png'), [(0, 0), (38, 14)],
                           size=(380, 640), look=(0, 0.6, 0), ortho=2.5, cam_dist=8)
            os.replace(os.path.join(K.REVIEW, '_tmp_0.png'), os.path.join(K.REVIEW, 'w15-0_%d.png' % (i * 2)))
            os.replace(os.path.join(K.REVIEW, '_tmp_1.png'), os.path.join(K.REVIEW, 'w15-0_%d.png' % (i * 2 + 1)))


if __name__ == '__main__':
    main()
