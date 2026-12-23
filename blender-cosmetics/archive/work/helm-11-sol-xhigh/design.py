# Bitzball Cage Helm (helm/11)
# Main concept profile measures 289 x 275 px. The grille projects 38 px
# beyond the visor and the raised purple rail occupies about 45 px vertically.
#      Landmark          Y    half width   front Z    rear Z
#      wine crown       .586    .061        +.059      -.122
#      lowered brow     .349    .248        +.264      -.252
#      green optic      .300    .213        +.275      -.268
#      grille top       .239    .231        +.331      -.265
#      purple jaw      .138    .237        +.294      -.236
#      grille foot      .036    .154        +.312      -.173
# The original image separates a translucent green optic from a charcoal
# metal grille. The sheet's red crown, brass ears and purple jaws wrap into
# fitted rear pads. Those rear pads remain compact at the neck pivot.
import math

COVERS = 'head'

WINE = '#713746'
WINE_DARK = '#5b2c3c'
WINE_EDGE = '#9d5f6d'
BRASS = '#8b7850'
BRASS_EDGE = '#b3a172'
VIOLET = '#504167'
VIOLET_EDGE = '#756689'
STEEL = '#737e81'
EDGE = '#9ba6a4'
GRAPHITE = '#3d454b'
BLACK = '#171e24'

PROFILE = [
    (.036, .108, .159, -.112), (.076, .150, .180, -.173),
    (.123, .179, .191, -.213), (.182, .206, .195, -.245),
    (.239, .220, .204, -.265), (.299, .231, .218, -.268),
    (.357, .231, .221, -.263), (.417, .221, .217, -.251),
    (.470, .194, .178, -.223), (.514, .163, .125, -.179),
    (.549, .126, .074, -.135), (.573, .082, .038, -.101),
    (.588, .034, -.007, -.061), (.591, .008, -.033, -.046),
]


def profile(y):
    for a, b in zip(PROFILE, PROFILE[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return PROFILE[-1][1:]


def model(K, A, shell, part, w):
    K.R.MATERIALS['cage_optic'] = (.22, .05, None, 0)
    glass = K.R.material('cage_optic')
    shader = glass.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Transmission Weight'].default_value = .45
    shader.inputs['IOR'].default_value = 1.34

    def plate(f, points, tint, depth=.020, edge=None, material='helm'):
        A.panel(f, points, tint, '', 0, depth, .0035, material, edge)

    def trace(p, radius, tint, material='steel', n=6):
        K.sweep(p, radius, tint, '', material, segments=n)

    def side_p(a, y, d=0):
        width, fore, back = profile(y)
        s, c = math.sin(a), math.cos(a)
        return ((width + d) * math.copysign(abs(s) ** .85, s), y,
                (fore + back) / 2 + ((fore - back) / 2 + d) * math.copysign(abs(c) ** .84, c))

    def return_in(p):
        return (-p.x * .065, -.004, -(p.z + .031) * .083)

    rings = [[side_p(math.tau * i / 36, y, -.011) for i in range(36)] for y, *_ in PROFILE]
    K.solid(rings, [BLACK], mat='rubber', smooth=True)
    A.loft([(-.010, .085, .083, 0, -.015), (.034, .109, .117, 0, -.023),
            (.103, .123, .138, 0, -.029)], BLACK, '', 'rubber', n=22)
    part('Inner impact padding and enclosed rear liner')

    def crown(theta, h, offset=0):
        a = abs(theta)
        bottom = .348 + .059 * math.sin(a) ** 2 - .022 * (1 - math.cos(a))
        y = bottom + (.591 - bottom) * h
        nose = .032 * max(0, math.cos(a)) * (1 - h)
        return side_p(theta, y, .010 + nose + offset)

    for side in (-1, 1):
        for a, b, color in [(0, .641, WINE), (.659, 1.073, WINE), (1.094, 1.69, WINE_DARK),
                            (1.709, 2.357, WINE), (2.378, math.pi, WINE_DARK)]:
            columns = [side * (a + (b - a) * i / 10) for i in range(11)]
            shell([[crown(theta, h, -.003 if h in (0, 1) else 0) for theta in columns]
                   for h in (0, .048, .203, .426, .647, .828, .942, .985, 1)],
                  color, return_in, mat='helm')
        trace([crown(side * a, .032, .0008) for a in (0, .15, .30, .48, .64, .83, 1.04, 1.23, 1.44)],
              .002, WINE_EDGE)
    part('Rolled wine-red impact crown and brow')

    def spine(x, y, fore, d=0):
        width, nose, back = profile(y)
        shape = max(.002, 1 - (abs(x) / (width + .012)) ** (2 / .85)) ** .42
        overhang = .009 + (.025 if fore > 0 else .007) * max(0, (.590 - y) / .23)
        return (x, y, (nose + back) / 2 + fore * ((nose - back) / 2 + overhang + d) * shape)

    rows = [(y, 1) for y in (.371, .399, .435, .473, .505, .533, .552, .570, .583, .591)]
    rows += [(y, -1) for y in (.583, .570, .552, .533, .505, .473, .435, .399, .348)]
    shell([[spine(x * min(w * .82, .033), y, facing, .007) for x in (-1, -.79, 0, .79, 1)]
           for y, facing in rows for w, *_ in [profile(y)]], STEEL, return_in, mat='helm')
    for side in (-1, 1):
        trace([spine(side * min(profile(y)[0] * .83, .032), y, facing, .008) for y, facing in rows],
              .0019, GRAPHITE)
    part('Metal crown track and rear spine return')

    dims = [((0, .216, .260), (0, .340, .276)), ((.052, .218, .260), (.056, .343, .274)),
            ((.090, .219, .247), (.096, .343, .263)), ((.126, .224, .230), (.135, .342, .244)),
            ((.156, .238, .205), (.164, .337, .220)), ((.181, .250, .174), (.193, .327, .189)),
            ((.201, .261, .139), (.211, .312, .146)), ((.213, .277, .100), (.219, .300, .099))]
    dims = [tuple((-x, y, z) for x, y, z in pair) for pair in dims[:0:-1]] + dims

    def optical(pair, t, d=0):
        lo, hi = pair
        x, y, z = (a + (b - a) * t for a, b in zip(lo, hi))
        return (x + d * x, y, z + d * (1 - abs(x) * 2.8) + .009 * math.sin(math.pi * t))

    gasket = ([optical(pair, 0, -.008) for pair in dims] +
              [optical(pair, 1, -.008) for pair in reversed(dims)] + [optical(dims[0], 0, -.008)])
    trace(gasket, .009, BLACK, 'rubber')
    shell([[optical(pair, t, -.022) for pair in dims] for t in (.06, .31, .61, .91)],
          '#305349', (0, 0, -.010), mat='helm')
    shell([[optical(pair, t) for pair in dims] for t in (0, .12, .30, .52, .75, 1)],
          '#73a77f', (0, 0, -.006), mat='cage_optic')
    trace([optical(pair, .10, .0019) for pair in dims[1:-1]], .0020, '#9cc49a', 'glass')
    for i in (3, 5, 9, 11):
        trace([optical(dims[i], t, .0017) for t in (.25, .38, .60, .83, .96)], .0014,
              '#91ba92', 'glass')
    part('Separate translucent green optical shield')

    for side in (-1, 1):
        def side_map(z, y, d=0):
            width, fore, back = profile(y)
            mid, reach = (fore + back) / 2, (fore - back) / 2 + .017
            span = min(.995, abs((z - mid) / reach))
            return (side * ((width + .015) * (1 - span ** (2 / .84)) ** (.85 / 2) + d), y, z)

        plate(side_map, [(.035, .239), (.073, .292), (.040, .352), (-.023, .382),
                         (-.097, .366), (-.136, .318), (-.123, .245), (-.068, .221)],
              BRASS, .034, BRASS_EDGE)
        plate(lambda z, y, d: side_map(z, y, .011 + d),
              [(.166, .203), (.190, .246), (.160, .278), (.098, .292), (.052, .316),
               (.025, .278), (.043, .228), (.096, .177), (.150, .164)], STEEL, .026, EDGE)
        plate(lambda z, y, d: side_map(z, y, .011 + d),
              [(-.105, .265), (-.092, .316), (-.130, .364), (-.194, .365),
               (-.231, .338), (-.246, .286), (-.217, .241), (-.148, .228)],
              GRAPHITE, .028, STEEL)
        low = [(.080, .052, .223), (.115, .053, .208), (.151, .066, .175),
               (.186, .086, .134), (.210, .108, .074), (.225, .129, .013),
               (.222, .153, -.053), (.208, .177, -.106), (.188, .191, -.150)]
        high = [(.083, .134, .248), (.123, .136, .229), (.161, .155, .195),
                (.199, .176, .148), (.228, .193, .085), (.239, .213, .017),
                (.235, .247, -.053), (.219, .271, -.109), (.194, .277, -.160)]

        def rail(t, depth=0):
            return [(side * (x + (a - x) * t + depth), y + (b - y) * t, z + (c - z) * t)
                    for (x, y, z), (a, b, c) in zip(low, high)]

        shell([rail(t, d) for t, d in ((0, -.002), (.13, .003), (.54, .005), (.87, .004), (1, -.002))],
              VIOLET, return_in, mat='helm')
        trace(rail(.88, .005), .0021, VIOLET_EDGE)
        part(('Left' if side > 0 else 'Right') + ' brass ear, grey cheek and violet jaw rail')

    rows = [
        ((0, .236, .327), (0, .051, .340)), ((.050, .236, .321), (.045, .050, .336)),
        ((.095, .244, .313), (.086, .054, .323)), ((.137, .253, .292), (.130, .065, .301)),
        ((.182, .259, .261), (.168, .076, .270)), ((.219, .254, .218), (.197, .089, .221)),
        ((.234, .239, .172), (.211, .112, .177)),
    ]
    lattice = [tuple((-x, y, z) for x, y, z in pair) for pair in rows[:0:-1]] + rows

    def cage_point(pair, t):
        a, b = pair
        return tuple(x + (y - x) * t for x, y in zip(a, b))

    for t, radius in ((0, .0077), (.24, .008), (1, .0092)):
        trace([cage_point(pair, t) for pair in lattice], radius, GRAPHITE, 'steel', 8)
    for i in (0, 3, 5, 7, 9, 12):
        path = [cage_point(lattice[i], t) for t in (0, .14, .40, .70, 1)]
        trace(path, .0079, GRAPHITE, 'steel', 8)
    for side in (-1, 1):
        outer = (side * .235, .241, .172)
        K.rod((side * .214, .238, .168), outer, .015, .012, STEEL, mat='steel', segments=10)
        K.rod((side * .184, .111, .147), (side * .210, .112, .176), .014, .0095,
              GRAPHITE, mat='steel', segments=10, bevel=.0012)
    chin = A.plane((0, .107, .223), up=(0, .94, .34), out=(0, -.34, .94))
    plate(chin, [(-.073, .003), (-.049, .029), (.049, .029), (.073, .003),
                 (.050, -.023), (-.050, -.023)], GRAPHITE, .026, STEEL)
    part('Heavy charcoal grille with open lattice and pinned ears')

    def rear(x, h, d=0):
        y = .220 + h
        width, fore, back = profile(y)
        curve = max(.002, 1 - (abs(x) / (width + .009)) ** (2 / .85)) ** .42
        return (x, y, (fore + back) / 2 - ((fore - back) / 2 + .012) * curve - d)

    for row, width in ((.084, .096), (.044, .112), (.004, .110), (-.036, .087)):
        plate(rear,
              [(-width, row + .017), (width, row + .017), (width * .94, row - .014),
               (-width * .94, row - .014)], GRAPHITE, .023, '#596365', 'rubber')
    part('Rear fitted impact pads')
