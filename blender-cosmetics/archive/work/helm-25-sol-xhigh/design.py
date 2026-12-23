# Uplink Antenna Helm (helm/25)
# Front 376 x 433 px including antenna cube and side radio. The side views
# show a 323 px helmet depth and the sheet's 80 x 68 px cube. The source gold
# antenna is about half the height of the helmet itself, from radio to top.
#     Station         Y    half width   front Z    rear Z
#     signal cube    .665    .090       +.132      -.031
#     crown          .569    .063       +.077      -.165
#     blue shield    .342    .215       +.291      -.261
#     radio bracket  .262    .315       +.224      -.270
#     jaw             .110    .190       +.244      -.215
#     gold tip        .728    .302       -.204      -.224
# The asymmetrical data module, tall gold antenna and square signal unit are
# separate. Armor panels wrap into a blue and grey rear closure below the mast.
import math

COVERS = 'head'

GRAY = '#45545a'
GUN = '#354247'
DARK = '#202c31'
TEAL = '#385b66'
BLUE = '#577e9a'
STEEL = '#71858e'
GOLD = '#a08e62'
GOLD_LIT = '#c2ae78'

S = [
    (.023, .087, .160, -.097), (.059, .126, .204, -.137),
    (.110, .159, .215, -.180), (.164, .187, .221, -.224),
    (.227, .220, .224, -.252), (.284, .229, .229, -.269),
    (.338, .231, .226, -.273), (.393, .225, .220, -.268),
    (.447, .207, .202, -.247), (.493, .176, .163, -.213),
    (.531, .143, .113, -.173), (.560, .101, .065, -.118),
    (.580, .052, .017, -.075), (.586, .008, -.023, -.037),
]


def section(y):
    for a, b in zip(S, S[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return S[-1][1:]


def model(K, A, shell, part, w):
    def plate(f, points, color, thickness=.023, edge=None, material='helm'):
        A.panel(f, points, color, '', 0, thickness, .0042, material, edge)

    def trace(path, radius, color, material='steel'):
        K.sweep(path, radius, color, '', material, segments=6)

    def radial(a, y, offset=0):
        width, fore, back = section(y)
        s, c = math.sin(a), math.cos(a)
        return ((width + offset) * math.copysign(abs(s) ** .81, s), y,
                (fore + back) / 2 + ((fore - back) / 2 + offset) * math.copysign(abs(c) ** .75, c))

    K.solid([[radial(math.tau * i / 36, y, -.007) for i in range(36)] for y, *_ in S],
            [DARK], mat='rubber', smooth=True)
    A.loft([(-.013, .088, .088, 0, -.014), (.030, .108, .108, 0, -.018),
            (.090, .126, .130, 0, -.025)], DARK, '', 'rubber', n=24)
    part('Pressure shell and head socket')

    def roof(theta, t, d=0):
        lower = .368 + .035 * math.sin(theta) ** 2 - .137 * (1 - math.cos(theta)) / 2
        return radial(theta, lower + (.586 - lower) * t, .017 + .010 * (1 - t) + d)

    for side in (-1, 1):
        for a, b, tint in ((0, .58, GRAY), (.596, 1.31, GRAY), (1.329, 2.043, GUN),
                           (2.061, 2.75, GRAY), (2.769, math.pi, GUN)):
            arc = [side * (a + (b - a) * i / 9) for i in range(10)]
            for lo, hi in ((0, .463), (.479, 1)):
                shell([[roof(a, lo + (hi - lo) * t, -.003 if t in (0, 1) else 0) for a in arc]
                       for t in (0, .07, .28, .55, .76, .92, 1)], tint,
                      lambda p: (-p.x * .082, -.006, -(p.z + .027) * .108), mat='helm')
        for lo, hi in ((.806, 1.29), (1.34, 1.95), (2.02, 2.68)):
            arc = [side * (lo + (hi - lo) * i / 10) for i in range(11)]
            shell([[roof(a, t, .0019) for a in arc] for t in (.266, .350, .438)],
                  BLUE, (-side * .004, -.003, 0), mat='helm')
    part('Grey segmented crown with fitted blue side flashes')

    panel_grid = [(.242, .154, .278, .204), (.259, .169, .289, .196),
                  (.292, .187, .287, .190), (.334, .195, .277, .183),
                  (.373, .184, .260, .177), (.407, .169, .236, .169),
                  (.438, .137, .206, .159), (.458, .095, .184, .154)]

    def lens(row, u, d=0):
        y, width, front, edge = row
        return (u * width, y, front + (edge - front) * abs(u) ** 2.4 + d)

    across = [i / 10 for i in range(-10, 11)]
    shell([[lens(r, u, -.008) for u in across] for r in panel_grid], DARK, (0, 0, -.024), mat='rubber')
    shell([[lens(r, u, .002) for u in across] for r in panel_grid[1:-1]],
          '#7394a7', (0, 0, -.014), mat='glass', smooth=False)
    for base in (-.54, -.08, .38):
        shell([[lens(r, base + v + (i - 2.5) * .068, .0036) for v in (-.056, .067)]
               for i, r in enumerate(panel_grid[1:-1])], '#9fb7bb', (0, 0, -.005), mat='glass', smooth=False)
    for side in (-1, 1):
        trace([lens(r, side * .945, .003) for r in panel_grid[1:-1]], .0021, STEEL)
    part('Swept blue face shield with diagonal optical bands')

    def fore(x, y, d=0):
        width, f, b = section(y)
        span = min(.996, abs(x) / (width + .016))
        return (x, y, (f + b) / 2 + ((f - b) / 2 + .021) * (1 - span ** (2 / .81)) ** .375 + d)

    plate(fore, [(-.093, .219), (.093, .219), (.114, .147), (.080, .063), (.043, .027),
                 (-.043, .027), (-.080, .063), (-.114, .147)], GOLD, .032, GOLD_LIT)
    shell([[fore(x * width, y, .013) for x in (-1,-.81,-.44,0,.44,.81,1)]
           for y,width in ((.040,.032),(.062,.042),(.080,.050),(.114,.063),
                           (.155,.070),(.187,.064),(.218,.057))],
          GUN,(0,0,-.025),mat='helm')
    for y in (.133, .109, .085):
        plate(lambda x, h, d: fore(x, h, .015 + d),
              [(-.035, y - .004), (-.021, y + .007), (0, y + .013), (.021, y + .007),
               (.035, y - .004), (.028, y - .011), (0, y + .004), (-.028, y - .011)], GRAY, .009, STEEL)
    part('Bronze jaw braces and slate breath coupler')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, f, b = section(y)
            mid, ext = (f + b) / 2, (f - b) / 2 + .020
            ratio = min(.997, abs(z - mid) / ext)
            return (side * ((width + .014) * (1 - ratio ** (2 / .75)) ** (.81 / 2) + d), y, z)

        plate(flank, [(.189, .170), (.174, .235), (.106, .263), (.020, .245),
                      (-.028, .216), (-.014, .166), (.048, .097), (.102, .064), (.164, .088)],
              BLUE, .030, STEEL)
        plate(lambda z, y, d: flank(z, y, .011 + d),
              [(.165, .177), (.151, .217), (.090, .231), (.037, .205),
               (.034, .153), (.087, .100), (.127, .080), (.157, .105)], GRAY, .025, STEEL)
        plate(flank, [(-.033, .305), (-.091, .369), (-.212, .372), (-.255, .320),
                      (-.253, .235), (-.186, .184), (-.072, .205)], GUN, .031, STEEL)
        part(('Left' if side > 0 else 'Right') + ' angular helmet cheek and occipital tile')

    radio = A.plane((.282, .263, -.052), across=(0, 0, 1), out=(1, 0, 0))
    radio_bezel = [(-.086, -.098), (-.099, .045), (-.071, .111), (.053, .112),
                   (.083, .069), (.081, -.090), (.045, -.112), (-.045, -.112)]
    plate(radio, radio_bezel, GOLD, .062, GOLD_LIT)
    plate(lambda z, y, d: radio(z, y, .032 + d), A.shrink(radio_bezel, .82), GUN, .035, STEEL)
    for y, radius in ((.032, .016), (-.012, .013)):
        K.rod((.302, .263 + y, -.044), (.324, .263 + y, -.044), radius * 1.4, radius,
              DARK, mat='steel', segments=10, bevel=.0017)
        K.rod((.323, .263 + y, -.044), (.329, .263 + y, -.044), radius * .80, radius * .73,
              '#6d8999', mat='glass', segments=10, bevel=.0010)
    part('Asymmetrical radio pack and pair of sensor ports')

    antenna = [(.291, .353, -.104), (.291, .420, -.129), (.309, .544, -.166),
               (.320, .659, -.201), (.318, .733, -.228)]
    K.rod(antenna[0], antenna[1], .023, .014, GUN, mat='steel', segments=10)
    K.sweep(antenna[1:], [.012, .016, .012, .004], GOLD, '', 'steel', segments=7)
    trace([(.300, .432, -.126), (.320, .545, -.161), (.330, .658, -.198), (.321, .729, -.227)],
          .0025, GOLD_LIT)
    part('Tall gold antenna and seated side bracket')

    K.bar((.018, .566, .096), (.052, .021, .050), GUN, mat='steel', bevel=.009, edge=STEEL)
    K.bar((.018, .602, .106), (.041, .039, .043), STEEL, mat='steel', bevel=.006)
    K.bar((.018, .653, .107), (.065, .057, .050), TEAL, mat='helm', bevel=.008, edge=STEEL)
    cube = A.plane((.018, .655, .158))
    plate(cube, A.rect(.026, .006, .034, .062), DARK, .010, STEEL)
    plate(lambda x, y, d: cube(x, y, .003 + d), A.rect(.026, .006, .025, .049),
          '#945450', .008, '#b58171', 'glass')
    for y in (-.025, 0, .026):
        plate(cube, A.rect(-.022, y, .023, .020), DARK, .009, GUN)
        plate(lambda x, h, d: cube(x, h, .004 + d), A.rect(-.022, y, .014, .012),
              '#87a273', .006, '#a9c289', 'glass')
    part('Raised uplink status cube and colored status cells')

    def aft(x, y, d=0):
        width, fore, back = section(y)
        span = min(.996, abs(x) / (width + .018))
        curve = (1 - span ** (2 / .81)) ** .375
        return (x, y, (fore + back) / 2 - ((fore - back) / 2 + .020) * curve - d)

    plate(aft, A.rect(0, .215, .124, .109), GUN, .026, STEEL)
    plate(lambda x, y, d: aft(x, y, .009 + d), A.rect(0, .225, .081, .055),
          TEAL, .013, BLUE)
    part('Blue rear service cartridge')
