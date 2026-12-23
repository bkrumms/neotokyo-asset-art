# Candy Stripe Dome (helm/15)
# Front 345 x 518 px and profile 390 x 525 px including the pointed prongs.
# In the main views the lens width is 257 px and the ear plate is 115 px tall.
#      Station        Y    half width   front Z    rear Z
#      stripe apex   .582    .056        +.047      -.106
#      upper visor   .422    .219        +.265      -.237
#      visor foot    .215    .183        +.273      -.238
#      ear plate     .226    .249        +.203      -.232
#      jaw points    .012    .132        +.239      -.085
# Use the source's mint, cyan and lilac stripes over smoked amber glass.
# The sheet's wood texture and closed face are artifacts. Rear stripes join
# at a fitted hardware crescent, while the lower face remains visible.
import math

COVERS = 'hair'

MINT = '#86bd9e'
CYAN = '#559ea9'
LILAC = '#9877ab'
PURPLE = '#64416a'
DARK = '#333541'
STEEL = '#727680'
BLACK = '#191e26'

SECTIONS = [
    (.187, .193, .178, -.188), (.231, .220, .209, -.215),
    (.281, .233, .214, -.239), (.337, .237, .220, -.243),
    (.390, .230, .215, -.235), (.441, .218, .192, -.214),
    (.486, .189, .156, -.183), (.525, .153, .114, -.146),
    (.554, .115, .070, -.110), (.573, .074, .030, -.075),
    (.584, .034, -.009, -.049), (.588, .006, -.022, -.030),
]


def section(y):
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return SECTIONS[-1][1:]


def model(K, A, shell, part, w):
    def plate(f, points, tint, thickness=.021, bevel=.003, edge=None, mat='helm'):
        A.panel(f, points, tint, '', 0, thickness, bevel, mat, edge)

    def trace(points, radius, tint, mat='steel'):
        K.sweep(points, radius, tint, '', mat, segments=6)

    def inner(p):
        return (-p.x * .072, -.005, -(p.z + .027) * .071)

    def panel(theta, h, d=0):
        s, c = math.sin(theta), math.cos(theta)
        y = .360 + .016 * max(0, c) - .108 * (1 - c) / 2
        y += (.588 - y) * h
        width, fore, back = section(y)
        return ((width + d) * math.copysign(abs(s) ** .86, s), y,
                (fore + back) / 2 + ((fore - back) / 2 + d) * math.copysign(abs(c) ** .80, c))

    orbit = [math.pi * i / 26 for i in range(-26, 27)]
    shell([[panel(a, h, -.007) for a in orbit] for h in (0, .15, .33, .53, .72, .83, .94, .979, 1)],
          BLACK, inner, mat='rubber')
    for side in (-1, 1):
        for a, b, color in [(0, .245, MINT), (.258, .565, CYAN), (.578, 1.022, LILAC),
                            (1.036, 1.457, CYAN), (1.472, 1.894, LILAC),
                            (1.913, 2.341, CYAN), (2.359, 2.812, LILAC), (2.830, math.pi, MINT)]:
            row = [side * (a + (b - a) * i / 6) for i in range(7)]
            for low, high in ((.0, .41), (.429, .997)):
                shell([[panel(s, low + (high - low) * h, .012 - .003 * abs(2 * h - 1)) for s in row]
                       for h in (0, .058, .253, .50, .75, .94, 1)], color, inner, mat='helm')
        trace([panel(side * a, .03, .010) for a in (0, .18, .31, .49, .65, .84, 1.02, 1.20)],
              .0016, '#abb6b2')
    part('Mint, cyan and lilac crown bands on impact liner')

    pairs = [
        ((0, .222, .277), (0, .388, .254)), ((.055, .221, .274), (.057, .402, .246)),
        ((.103, .219, .258), (.108, .412, .226)), ((.141, .222, .236), (.147, .395, .213)),
        ((.164, .229, .208), (.172, .368, .194)), ((.185, .245, .174), (.195, .343, .167)),
        ((.204, .261, .136), (.213, .325, .134)), ((.213, .279, .104), (.217, .308, .103)),
    ]
    pairs = [tuple((-x, y, z) for x, y, z in p) for p in pairs[:0:-1]] + pairs

    def lens(pair, t, offset=0):
        a, b = pair
        x, y, z = (v + (w - v) * t for v, w in zip(a, b))
        return (x + x * offset * 1.8, y, z + .013 * math.sin(math.pi * t) + offset * (1 - 2.4 * abs(x)))

    edge = ([lens(p, 0, -.006) for p in pairs] + [lens(p, 1, -.006) for p in reversed(pairs)] +
            [lens(pairs[0], 0, -.006)])
    trace(edge, .0092, BLACK, 'rubber')
    shell([[lens(p, t) for p in pairs] for t in (0, .095, .26, .47, .72, .91, 1)],
          '#ad783f', (0, 0, -.012), mat='glass', smooth=False)
    shell([[lens(p, t, .0017) for p in pairs] for t in (.023, .070, .104)],
          '#d6a36b', (0, 0, -.006), mat='glass')
    trace([lens(p, .11, .002) for p in pairs[1:-1]], .0014, '#e7c69b', 'glass')
    for i in (4, 6, 8, 10):
        trace([lens(pairs[i], h, .0018) for h in (.13, .30, .53, .76, .95)], .0014,
              '#e4b981', 'glass')
    part('Faceted amber eye shield and padded brow')

    for side in (-1, 1):
        def ear(z, y, d=0):
            return (side * (.272 - .58 * (z - .004) ** 2 - .30 * (y - .256) ** 2 + d), y, z)

        outline = [(.111, .266), (.073, .347), (.013, .369), (-.069, .349),
                   (-.117, .295), (-.110, .232), (-.071, .187), (-.009, .164),
                   (.059, .198), (.105, .220)]
        plate(ear, outline, PURPLE, .052, edge=LILAC)
        plate(lambda z, y, d: ear(z, y, .010 + d), A.shrink(outline, .81),
              DARK, .028, edge=STEEL)
        plate(lambda z, y, d: ear(z, y, .014 + d),
              [(-.069, .257), (-.044, .316), (.035, .328), (.071, .269), (.040, .219),
               (-.029, .204), (-.055, .216)], '#515762', .020, edge=STEEL)
        # Two thick bevelled prongs sweep down and forward on each jaw mount.
        primary = [(side * .247, .225, .035), (side * .230, .193, .111),
                   (side * .185, .158, .181), (side * .149, .071, .225),
                   (side * .134, .011, .237), (side * .105, .096, .225),
                   (side * .131, .155, .193), (side * .185, .207, .117)]
        secondary = [(side * .247, .211, .084), (side * .255, .183, .148),
                     (side * .228, .130, .197), (side * .171, .048, .247),
                     (side * .191, .110, .217), (side * .218, .168, .133)]
        for points, tint in ((primary, PURPLE), (secondary, DARK)):
            center = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
            K.solid([[(x - side * .015, y, z - .015) for x, y, z in points], points,
                     [tuple(c + (p - c) * .84 for p, c in zip(v, center)) for v in points]],
                    [tint] * len(points), mat='helm')
            trace(points[2:5], .0017, LILAC if tint == PURPLE else STEEL)
        K.rod((side * .214, .176, .146), (side * .234, .173, .153), .013, .012,
              DARK, mat='helm', segments=10, bevel=.0015)
        part(('Left' if side > 0 else 'Right') + ' ear housing and paired swept cheek prongs')

    def rear(a, t):
        y = .247 - .047 * t - .010 * abs(math.sin(a))
        width, fore, back = section(y)
        return ((width + .014) * math.sin(a), y,
                (fore + back) / 2 + ((fore - back) / 2 + .018) * math.cos(a))

    angles = [1.52 + i * (math.tau - 3.04) / 28 for i in range(29)]
    shell([[rear(a, t) for a in angles] for t in (0, .12, .38, .75, 1)],
          DARK, inner, mat='helm')
    trace([rear(a, .23) for a in angles], .0020, STEEL)
    part('Curved rear pad and low nape rail')
