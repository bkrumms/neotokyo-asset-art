"""
Every NeoTokyo weapon, modelled in Blender and exported to assets/models/weapon-<art id>.glb.

  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" --background --factory-startup \\
      --python tools/blender/weapons.py -- [--review] [art ids...]

Each weapon is drawn in the pixels of its own picture (kitx.Weapon) and painted with the colours
found there. Grip at the origin, the weapon pointing up +y, the flat of the picture facing +x,
exactly like the picture cut-outs the game used before. The Rolled Up Newspaper (2-0) is built by
build_rook.py and the Charge Blade (15-0) by charge_blade.py.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitx as K  # noqa: E402
from kitx import Weapon  # noqa: E402

LENGTH = {'knife': 0.66, 'saber': 1.12, 'blade': 1.36, 'cleaver': 1.2, 'greatsword': 1.62, 'colossus': 1.5,
          'pistol': 0.66, 'rifle': 1.18, 'cannon': 1.34, 'arc': 1.1}
CLASS = {'0': 'knife', '3': 'knife', '5-0': 'saber', '17': 'saber', '9-0': 'blade', '16-0': 'blade', '21': 'cleaver',
         '23-0': 'greatsword', '19-0': 'greatsword', '25-0': 'colossus', '20-0': 'colossus',
         '6': 'pistol', '1': 'pistol', '4': 'pistol', '11': 'pistol', '7': 'rifle', '14': 'rifle', '13': 'rifle', '10': 'rifle',
         '12': 'cannon', '18': 'cannon', '22': 'arc', '24': 'arc'}
SPECIAL = {'3': 0.4, '17': 0.8}
NO_TEXTURE = {'9-0', '17', '16-0', '19-0'}  # modelled and painted without the picture
DARK, GOLD, STEEL = '#2b2f3a', '#d6aa4a', '#aab4c4'


def make(art_id):
    return Weapon('weapon/' + art_id, SPECIAL.get(art_id) or LENGTH[CLASS[art_id]])


def grip_handle(w, pts, depth=14, colour=None):
    """The hand-shaped handle drawn at the lower left of the gun pictures."""
    # reach into the gun body so the handle is part of it
    pts = [(u + 9, v) if u >= 34 else (u, v) for u, v in pts]
    w.plate(pts, depth, colour or w.col(*Weapon._box(pts)), mat='rubber', bevel=0.4)


# ── melee ───────────────────────────────────────────────────────────────────
def w0(w):  # Pocket Knife
    w.blade([(14.5, 52, 7, 5), (15.5, 40, 8, 4.5), (17, 26, 7, 3.5), (19, 12, 5, 2.5)], 1.8, tip=(22, 1), edge_side=1)
    w.rect(7, 50, 22, 55, 11, DARK, mat='steel')
    w.plate([(9, 55), (21, 55), (22, 90), (14, 94), (8, 88)], 11, w.col(8, 55, 22, 90), mat='rubber')
    for v in (62, 70, 78):
        w.rect(8, v, 22, v + 2, 12.5, DARK, mat='rubber', bevel=0.002)


def w1(w):  # Pea Shooter
    w.pipe(44.5, 2, 36, 2.6, '#d5dde6', taper=0.7)
    w.pipe(42.5, 36, 72, 19, '#cfd8e4', taper=1.0)
    K.ball(w.at(42.5, 34), (w.d(9.5), w.d(10), w.d(9.5)), '#e3e9f1', mat='steel')
    w.pipe(44, 70, 118, 11, '#bcc6d4', taper=0.9)
    for v in (72, 80, 88, 96):
        w.rect(50, v, 56, v + 4, 9, '#d2506a', mat='rubber')
    w.pipe(44.5, 112, 124, 14, '#8a93a6')
    grip_handle(w, [(30, 92), (38, 98), (40, 106), (14, 118), (2, 114), (3, 100), (18, 96)], 13, '#2d4c58')


def w3(w):  # Brass Knuckles
    g = '#c9a553'
    w.rect(0, 12, 47, 26, 30, g, mat='gold', bevel=0.012)
    w.rect(0, 44, 47, 58, 30, g, mat='gold', bevel=0.012)
    w.rect(0, 12, 9, 58, 30, g, mat='gold', bevel=0.012)
    w.rect(38, 12, 47, 58, 30, g, mat='gold', bevel=0.012)
    for i in range(4):
        K.ball(w.at(8 + i * 10.5, 8), (w.d(5.2), w.d(5), w.d(14)), '#e0bf6a', mat='gold', segments=10, rings=8)
    w.rect(10, 40, 36, 46, 30, '#8a6a30', mat='gold', bevel=0.004)


def w4(w):  # Taser
    w.rect(38, 28, 64, 108, 24, '#31484d', mat='steel', bevel=0.007)
    w.rect(36, 16, 66, 32, 27, '#d3b04e', mat='gold', bevel=0.008)
    for v in (42, 58, 74, 90):
        w.rect(52, v, 66, v + 8, 25.5, '#c9a33c', mat='gold', bevel=0.003)
    w.pipe(62, 38, 38.1, 8, '#9a78b8', x=13)
    for i, (u, v) in enumerate(((44, 12), (50, 5), (56, 12), (62, 4))):
        w.cross(u, 16, u + (3 if i % 2 else -3), v, 2.4, '#6ff4ff', mat='glow', x=0)
    w.rect(56, 100, 66, 130, 22, '#c9a33c', mat='gold', bevel=0.004)
    grip_handle(w, [(36, 102), (46, 106), (42, 120), (16, 124), (6, 126), (2, 118), (10, 108), (24, 104)], 14, '#243239')


def w5(w):  # Street Sword
    w.blade([(19, 150, 9, 9), (20, 90, 9, 8), (23, 40, 8, 6), (26, 14, 6, 4)], 2.4, tip=(29, 1), edge_side=1, profile='single')
    w.rect(8, 142, 28, 186, 14, '#8a3f34', mat='leather', bevel=0.006)
    for v in (150, 160, 170):
        w.rect(16, v, 24, v + 6, 15, '#79a34e', mat='glow_green', bevel=0.002)
    w.rect(5, 186, 33, 202, 18, '#3e4656', mat='steel', bevel=0.007)
    w.pipe(19, 200, 248, 10, '#34404e', mat='rubber')
    for v in (210, 220, 230, 240):
        w.rect(13, v, 25, v + 2.5, 11, '#202836', mat='rubber', bevel=0.002)
    w.pipe(19, 247, 252, 14, '#4a5568')


def w9(w):  # Cyber Katana
    path = [(21, 238), (20, 205), (21, 150), (24, 100), (31, 60), (40, 30), (58, 2)]
    st = [(u, v, 5.0, 3.0) for u, v in path[:-1]]
    w.blade(st, 1.5, '#d7eaf0', tip=path[-1], edge_side=-1, profile='single', edge='#f4ffff')
    w.pipe(21, 236, 252, 36, '#c9a24b', mat='gold', taper=0.9, segments=24)
    w.pipe(18.5, 250, 292, 12, '#1d3f4c', mat='rubber')
    for v in (260, 270, 280):
        w.rect(14, v, 23, v + 4, 13, '#c98a38', mat='gold', bevel=0.002)


def w16(w):  # Light Saber (green)
    w.pipe(19.5, 14, 198, 11, '#5dff5d', mat='glow_green', taper=0.9, segments=14, bevel=0)
    w.pipe(19.5, 20, 196, 5.5, '#e8ffe8', mat='glow_green', bevel=0)
    K.ball(w.at(19.5, 14), w.d(5.5), '#9bff9b', mat='glow_green', segments=12, rings=8)
    w.pipe(19.5, 196, 214, 15, '#8d9bb0', mat='steel')
    w.pipe(19.5, 212, 252, 12, '#5a7a9a', mat='steel')
    for v in (222, 232, 242):
        w.pipe(19.5, v, v + 4, 15, '#3f4d63', mat='steel', bevel=0.001)


def w19(w):  # Red Light Saber
    w.pipe(21, 12, 196, 11, '#ff5566', mat='glow_red', taper=0.9, segments=14, bevel=0)
    w.pipe(21, 18, 194, 5.5, '#ffe6ea', mat='glow_red', bevel=0)
    K.ball(w.at(21, 12), w.d(5.5), '#ff8c98', mat='glow_red', segments=12, rings=8)
    w.pipe(21, 196, 256, 13, '#c9a050', mat='gold')
    for side in (-1, 1):
        w.plate([(21 + side * 5, 204), (21 + side * 9, 180), (21 + side * 12, 186), (21 + side * 11, 210), (21 + side * 7, 216)], 5, '#d2aa5c', mat='gold')
    w.pipe(21, 226, 250, 15, '#a07a3a', mat='gold', bevel=0.001)


def w20(w):  # Sword of Masters
    w.blade([(50, 160, 7, 7), (50, 100, 7, 7), (50, 40, 6.5, 6.5), (49, 12, 5, 5)], 2.6, '#c7e6df', tip=(48, 0), profile='double', edge='#effffb')
    w.rect(40, 126, 62, 170, 11, '#a7d3cc', mat='steel', bevel=0.007)
    w.plate([(50, 166), (30, 168), (8, 172), (2, 182), (12, 192), (30, 186), (50, 192)], 16, '#2f4d9a', mat='steel')
    w.plate([(50, 166), (70, 168), (92, 172), (98, 182), (88, 192), (70, 186), (50, 192)], 16, '#2f4d9a', mat='steel')
    w.rect(44, 172, 56, 190, 17, '#d49a3a', mat='gold', bevel=0.005)
    w.pipe(50, 190, 236, 12, '#2a3f86', mat='rubber')
    w.pipe(50, 232, 246, 14, '#2f4d9a', mat='steel')


def w21(w):  # Energy Sword: a sheet of light cut to its picture, and a hilt
    w.rect(16, 120, 36, 158, 11, '#1e3f55', mat='steel', bevel=0.006)
    w.rect(18, 126, 30, 154, 13, '#273a46', mat='rubber', bevel=0.003)


def w23(w):  # Buster Sword
    w.plate([(8, 206), (8, 68), (62, 2), (70, 42), (72, 206)], 13, '#6e8795', mat='steel', bevel=0.3, rim='#a4bac4')
    w.plate([(14, 200), (14, 90), (62, 14), (64, 200)], 14.5, '#5d7684', mat='steel', bevel=0.2)
    w.rect(26, 150, 62, 200, 15.5, '#37454f', mat='steel', bevel=0.006)
    for v in (168, 184):
        K.ball(w.at(44, v, 8), (w.d(6), w.d(6), w.d(4)), '#d23a4e', mat='glow_red', segments=10, rings=8)
    w.rect(0, 200, 81, 228, 20, '#c9a24b', mat='gold', bevel=0.01)
    w.rect(4, 204, 28, 224, 21, '#a67a30', mat='gold', bevel=0.004)
    w.rect(52, 204, 76, 224, 21, '#a67a30', mat='gold', bevel=0.004)
    w.pipe(45, 226, 276, 11, '#7a3a3e', mat='leather')


def w25(w):  # Blades of Chaos
    w.plate([(60, 0), (66, 20), (58, 45), (62, 70), (50, 92), (22, 96), (10, 72), (20, 52), (8, 36), (26, 28), (32, 18), (42, 6)], 11, '#9eb0be', mat='steel', bevel=0.3, rim='#d4e0ea')
    w.plate([(56, 10), (60, 24), (50, 48), (52, 70), (44, 86), (28, 88), (20, 70), (30, 50), (24, 38), (38, 32)], 12.5, '#6f8494', mat='steel', bevel=0.3)
    w.plate([(49, 104), (30, 96), (6, 100), (1, 110), (18, 106), (48, 116)], 14, '#c98f3e', mat='gold')
    w.plate([(49, 104), (66, 98), (68, 108), (56, 108), (49, 116)], 14, '#c98f3e', mat='gold')
    w.pipe(49, 108, 146, 12, '#5a3a2c', mat='leather')
    for v in (118, 128, 138):
        w.pipe(49, v, v + 3, 14, '#2c1c16', mat='leather', bevel=0.001)


def w17(w):  # Golden Sock
    px = [(52, 22), (36, 28), (20, 46), (13, 78), (18, 106), (34, 120)]
    path = [w.at(u, v) for u, v in px]
    K.sweep(path, [w.d(15), w.d(14), w.d(12.5), w.d(13), w.d(12), w.d(8)], '#d9bd78', mat='paper', segments=12, hint=(1, 0, 0), squash=0.9)
    K.torus(path[0].lerp(path[1], 0.2), path[1] - path[0], w.d(15.5), w.d(2.5), '#e8cd8a', mat='paper', count=20)


# ── guns ────────────────────────────────────────────────────────────────────
def w6(w):  # Pistol
    w.rect(40, 12, 66, 98, 28, '#425f66', mat='steel', bevel=0.008)
    w.rect(42, 8, 56, 26, 22, '#4b6c74', mat='steel', bevel=0.006)
    w.rect(41, 18, 52, 38, 29, '#5fa06a', mat='glow_green', bevel=0.003, x=0)
    w.rect(60, 36, 65, 70, 29.5, '#e1b94a', mat='glow_yellow', bevel=0.002)
    w.rect(44, 60, 64, 76, 30, '#2e464c', mat='steel', bevel=0.005)
    w.rect(40, 88, 68, 104, 24, '#2b3e44', mat='steel', bevel=0.006)
    grip_handle(w, [(40, 92), (44, 100), (36, 108), (14, 116), (4, 114), (5, 100), (24, 94)], 14, '#2e444b')


def w7(w):  # Rifle
    w.rect(38, 0, 64, 214, 24, '#33505a', mat='steel', bevel=0.007)
    w.rect(52, 0, 66, 90, 18, '#1f3138', mat='steel', bevel=0.004)
    for v in (12, 22, 32, 42):
        w.rect(60, v, 68, v + 4, 20, '#2a3c44', mat='steel', bevel=0.002)
    w.plate([(5, 64), (38, 58), (38, 104), (14, 112), (4, 100)], 22, '#b9b7b0', mat='steel', bevel=0.4)
    w.plate([(6, 132), (24, 128), (38, 170), (40, 204), (30, 208), (12, 172)], 20, '#c4c4bf', mat='steel', bevel=0.4)
    w.rect(60, 74, 68, 98, 22, '#d9b34a', mat='glow_yellow', bevel=0.002)
    w.rect(58, 116, 68, 150, 22, '#c4543f', mat='glow_red', bevel=0.002)
    w.rect(28, 198, 64, 230, 24, '#83847f', mat='steel', bevel=0.008)


def w10(w):  # Long Rifle
    w.rect(42, 0, 68, 126, 20, '#4d4c7c', mat='steel', bevel=0.006)
    w.rect(48, 0, 54, 126, 24, '#2a2a4a', mat='steel', bevel=0.002)
    w.rect(26, 56, 48, 102, 22, '#8a3c3c', mat='rubber', bevel=0.008)
    w.plate([(40, 122), (58, 122), (70, 150), (70, 200), (60, 224), (70, 240), (68, 262), (44, 264), (30, 236), (30, 200), (40, 182), (36, 150)], 26, '#5b8c92', mat='steel', bevel=0.3)
    w.rect(60, 148, 68, 172, 28, '#69e6ee', mat='glow_blue', bevel=0.002)
    w.rect(14, 202, 40, 232, 20, '#3d4a58', mat='steel', bevel=0.007)
    grip_handle(w, [(36, 124), (40, 132), (32, 152), (8, 156), (4, 142), (10, 132), (24, 128)], 14, '#33323f')


def w11(w):  # 50 Cal Magnum
    w.pipe(54, 0, 66, 15, '#6c7287', segments=14)
    w.rect(40, 54, 62, 138, 24, '#4b536a', mat='steel', bevel=0.008)
    w.pipe(57, 78, 112, 17, '#8c5058', mat='steel', segments=14, bevel=0.004)
    w.rect(36, 40, 50, 100, 14, '#8a93ad', mat='steel', bevel=0.004)
    grip_handle(w, [(42, 130), (44, 140), (34, 152), (10, 156), (4, 144), (8, 132), (26, 130)], 15, '#303449')


def w12(w):  # Missile Launcher
    w.pipe(54, 46, 260, 36, '#3e6b74', segments=20, bevel=0.005)
    K.ball(w.at(54, 24), (w.d(18), w.d(22), w.d(18)), '#eef1f6', mat='steel', segments=20, rings=12)
    K.ball(w.at(54, 8), (w.d(10), w.d(8), w.d(10)), '#8a4a40', mat='rubber', segments=14, rings=8)
    w.pipe(54, 40, 52, 38, '#c9cfd8', segments=20)
    w.pipe(54, 152, 168, 40, '#d8dde5', segments=20)
    w.pipe(54, 172, 212, 38, '#4f6a46', segments=20, bevel=0.004)
    w.rect(46, 178, 52, 204, 38, '#76e87c', mat='glow_green', bevel=0.002)
    w.pipe(54, 250, 276, 34, '#7b7e86', taper=1.15, segments=20)
    w.rect(60, 94, 98, 108, 8, '#4b8a80', mat='steel', bevel=0.003)
    w.rect(58, 84, 70, 140, 14, '#d9dee6', mat='steel', bevel=0.004)
    grip_handle(w, [(40, 112), (42, 124), (34, 134), (8, 138), (4, 126), (12, 116), (28, 112)], 14, '#2f4f5d')


def w13(w):  # Super Shotgun
    w.pipe(52, 0, 104, 38, '#a5aaaf', segments=20)
    w.pipe(52, 12, 80, 10, '#3d444a', x=0, segments=10)
    w.rect(36, 96, 72, 190, 34, '#3c6c78', mat='steel', bevel=0.01)
    w.rect(66, 100, 74, 166, 28, '#9c4c52', mat='rubber', bevel=0.005)
    w.pipe(52, 186, 300, 24, '#d6862f', mat='rubber', segments=14)
    for v in range(190, 300, 9):
        w.pipe(52, v, v + 3, 28, '#8a4a1c', mat='rubber', segments=14, bevel=0.001)
    grip_handle(w, [(40, 126), (44, 136), (34, 148), (12, 152), (5, 142), (10, 130), (26, 128)], 15, '#5a3a40')


def w14(w):  # Plasma Rifle
    w.rect(40, 0, 70, 152, 28, '#8c82a8', mat='steel', bevel=0.008)
    w.rect(40, 0, 58, 76, 32, '#b04a68', mat='steel', bevel=0.008)
    w.rect(58, 18, 70, 64, 34, '#3a3a8c', mat='steel', bevel=0.005)
    w.rect(62, 34, 68, 60, 36, '#f0d84a', mat='glow_yellow', bevel=0.002)
    w.rect(44, 92, 62, 128, 30, '#a8425c', mat='steel', bevel=0.006)
    w.rect(60, 108, 70, 148, 30, '#6a5a9a', mat='steel', bevel=0.005)
    for v in (4, 12, 20):
        w.rect(34, v, 40, v + 5, 14, '#c9506a', mat='rubber', bevel=0.002)
    grip_handle(w, [(40, 130), (44, 140), (34, 152), (10, 154), (4, 142), (10, 132), (26, 130)], 15, '#35364c')


def w18(w):  # Minigun
    for i, u in enumerate((54, 63, 72, 81, 90)):
        w.pipe(u, 42, 98, 9, '#d79a3c', mat='rubber', segments=10, bevel=0.002)
        for v in (50, 64, 78, 90):
            w.pipe(u, v, v + 2.5, 10.5, '#7a4a20', mat='rubber', segments=10, bevel=0.001)
    w.pipe(72, 30, 100, 3, '#c9cbd2')
    for u0, v0, u1, v1 in ((18, 24, 34, 6), (24, 12, 50, 36), (60, 4, 66, 32), (92, 8, 100, 38)):
        w.cross(u0, v0, u1, v1, 3, '#444a58')
    w.pipe(72, 98, 114, 54, '#8c8a86', segments=24)
    w.pipe(72, 114, 150, 44, '#30323d', segments=22)
    w.pipe(72, 128, 150, 52, '#4a4d5c', segments=22)
    w.cross(72, 132, 106, 132, 14, '#2e303a', x=0)
    w.cross(96, 132, 104, 132, 18, '#4a4d5c', x=0)
    grip_handle(w, [(36, 128), (40, 140), (30, 152), (10, 154), (4, 142), (12, 130), (26, 128)], 15, '#2e2c33')


def w22(w):  # Gravity Gun
    w.plate([(8, 0), (70, 0), (72, 40), (60, 100), (66, 170), (60, 215), (36, 232), (34, 200), (18, 180), (20, 150), (8, 120), (4, 70)], 28, '#e3e7ec', mat='steel', bevel=0.25)
    w.rect(48, 4, 56, 50, 30, '#6ec87a', mat='glow_green', bevel=0.002)
    w.rect(16, 14, 46, 36, 30, '#b8bec8', mat='steel', bevel=0.004)
    w.rect(14, 100, 40, 126, 30, '#9aa2ae', mat='steel', bevel=0.005)
    w.rect(48, 96, 54, 136, 30, '#7ec48a', mat='glow_green', bevel=0.002)
    w.rect(36, 206, 72, 238, 26, '#68707c', mat='steel', bevel=0.008)
    grip_handle(w, [(34, 128), (40, 140), (30, 156), (14, 158), (8, 146), (14, 132), (24, 128)], 15, '#aab0bc')


def w24(w):  # Hand Blaster
    a, b = w.at(22, 8), w.at(48, 238)
    K.rod(a, b, w.d(23), w.d(21), '#2f6f76', mat='steel', segments=24, bevel=0.004)
    for t in (0.16, 0.45, 0.78):
        p = a.lerp(b, t)
        K.band(p, b - a, w.d(25), w.d(25), w.d(6), '#244a52', mat='steel', segments=24, bevel=0.001)
    w.rect(48, 70, 60, 150, 25, '#e0b448', mat='glow_yellow', bevel=0.003, x=0)
    w.rect(46, 160, 52, 176, 25, '#e0b448', mat='glow_yellow', bevel=0.002)
    w.pipe(52, 222, 228, 28, '#183f46', segments=20, x=0)
    grip_handle(w, [(26, 112), (30, 126), (22, 132), (10, 128), (12, 114)], 12, '#1f5057')


BUILDERS = {'0': w0, '1': w1, '3': w3, '4': w4, '5-0': w5, '6': w6, '7': w7, '9-0': w9, '10': w10, '11': w11, '12': w12,
            '13': w13, '14': w14, '16-0': w16, '17': w17, '18': w18, '19-0': w19, '20-0': w20, '21': w21, '22': w22,
            '23-0': w23, '24': w24, '25-0': w25}


def build(art_id):
    K.clear_scene_objects()
    K.R.PIECES.clear()
    w = make(art_id)
    BUILDERS[art_id](w)
    parts = K.R.take()
    obj = K.make_object('weapon ' + art_id, parts, art=None if art_id in NO_TEXTURE else w)
    objs = [obj]
    if art_id == '21':
        objs.append(K.cutout(w, 'energy blade'))
    return w, objs


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    review = '--review' in argv
    ids = [a for a in argv if not a.startswith('--')] or list(BUILDERS)
    K.reset()
    os.makedirs(K.MODELS, exist_ok=True)
    os.makedirs(K.REVIEW, exist_ok=True)
    if review:
        K.R.studio()
    for art_id in ids:
        w, obj = build(art_id)
        K.export_object('weapon-' + art_id, obj)
        if review:
            length = w.art.h * w.s
            centre = (0, length * 0.42 - (w.art.gy * w.s - length / 2) * 0 - 0.0, 0)
            mid = w.at(w.art.w / 2, w.art.h / 2)
            K.render_views(obj, os.path.join(K.REVIEW, 'w%s_%%d.png' % art_id), [(0, 0), (38, 14)], size=(360, 640),
                           look=(0, mid.y, mid.z), ortho=length * 1.1, cam_dist=8)


if __name__ == '__main__':
    main()
