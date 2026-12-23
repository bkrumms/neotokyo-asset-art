# Reactor Breath Mask (helm/53)
# The sheet's main helmet measures 296 x 373 px from the front and 344 x 348 px
# in profile. The visor spans 201 px in front and folds 113 px back in profile.
# Front and side landmarks mapped to the neck pivot (Y, half width, front Z, rear Z):
#     crown      .575   .075   +.022   -.128
#     brow       .390   .244   +.283   -.282
#     eyes       .321   .253   +.279   -.289
#     cheek      .237   .260   +.262   -.284
#     intake     .141   .235   +.288   -.250
#     jaw        .057   .165   +.237   -.168
# The sheet's flared shoulder collar becomes a neck-sized, angled girdle at the
# pivot. A rear exhaust spine joins the split olive shells above the collar latch.
# Signatures: swept olive brow and diagonal cheek armor, faceted cyan lens with
# a stepped lower edge, and a silver louvered intake with two smaller inlets.
import math

COVERS = 'head'

OLIVE = '#606d43'
CROWN = '#687849'
EDGE = '#859164'
LOWER_OLIVE = '#53613b'
DARK = '#1a2023'
GASKET = '#242c2d'
GRAPHITE = '#353e42'
GUNMETAL = '#4b565a'
SILVER = '#9ca5a6'
SILVER_EDGE = '#c1c7c3'
BLACK = '#101617'

# Y, half width, nose extent, back extent of the pressure shell.
SECTIONS = [
    (.025, .105, .163, -.120), (.054, .134, .214, -.139),
    (.094, .169, .231, -.179), (.145, .208, .236, -.225),
    (.201, .233, .232, -.259), (.253, .249, .229, -.281),
    (.313, .245, .226, -.282), (.380, .236, .234, -.273),
    (.437, .217, .204, -.252), (.487, .188, .158, -.222),
    (.528, .155, .104, -.185), (.555, .113, .046, -.145),
    (.572, .070, -.002, -.113), (.581, .008, -.044, -.059),
]


def interpolate(stations, at):
    for low, high in zip(stations, stations[1:]):
        if at <= high[0]:
            ratio = max(0, (at - low[0]) / (high[0] - low[0]))
            return tuple(a + (b - a) * ratio for a, b in zip(low[1:], high[1:]))
    return stations[-1][1:]


def signed_power(value, exponent):
    return math.copysign(abs(value) ** exponent, value)


def shell_radius(y):
    width, front, back = interpolate(SECTIONS, y)
    return width, (front + back) / 2, (front - back) / 2


def radial(theta, y, offset=0):
    width, middle, depth = shell_radius(y)
    return ((width + offset) * signed_power(math.sin(theta), .84), y,
            middle + (depth + offset) * signed_power(math.cos(theta), .75))


def model(K, A, shell, part, w):
    def plate(mapping, points, color, depth=.016, lip=.003, material='helm', edge=None):
        A.panel(mapping, points, color, '', 0, depth, lip, material, edge)

    def trace(points, width, color, material='steel'):
        K.sweep(points, width, color, '', material, segments=6, end='flat')

    def relief(mapping, outline, color):
        # Interior samples keep the plate on the pressure shell between its corners.
        center = tuple(sum(p[i] for p in outline) / len(outline) for i in range(2))
        count = len(outline)
        rings = [(1, -.019), (1, -.004), (.94, .002), (.63, .002), (.28, .002)]
        vertices = [mapping(*(c + (p - c) * scale for c, p in zip(center, point)), d)
                    for scale, d in rings for point in outline]
        vertices.append(mapping(*center, .002))
        faces, colors = [list(range(count))], [color]
        for row in range(len(rings) - 1):
            a, b = row * count, (row + 1) * count
            for j in range(count):
                k = (j + 1) % count
                faces.append([a + j, a + k, b + k, b + j])
                colors.append(EDGE if row == 1 else color)
        for j in range(count):
            a = (len(rings) - 1) * count
            faces.append([a + j, a + (j + 1) % count, len(vertices) - 1])
            colors.append(color)
        K.R.closed_solid(vertices, faces, colors, 'helm', '', smooth=True)

    def frame(mapping, outer, inner, color, edge, material='steel'):
        # Real aperture. The angled inner return drops to the inlet behind it.
        shoulder = [(x * .84 + a * .16, y * .84 + b * .16)
                    for (x, y), (a, b) in zip(outer, inner)]
        inner_lip = [(x * .16 + a * .84, y * .16 + b * .84)
                     for (x, y), (a, b) in zip(shoulder, inner)]
        rings = [(outer, -.012), (shoulder, 0), (inner_lip, -.001),
                 (inner, -.005), (inner, -.016)]
        vertices = [mapping(x, y, d) for outline, d in rings for x, y in outline]
        count = len(outer)
        faces, colors = [], []
        for i in range(len(rings)):
            a, b = i * count, (i + 1) % len(rings) * count
            for j in range(count):
                k = (j + 1) % count
                faces.append([a + j, a + k, b + k, b + j])
                colors.append(edge if i == 2 else color)
        K.R.closed_solid(vertices, faces, colors, material, '', smooth=False)

    rings = [[radial(i * math.tau / 36, y) for i in range(36)] for y, *_ in SECTIONS]
    K.solid(rings, [GASKET], mat='rubber', smooth=True)
    part('Pressure shell and internal hood')

    brow = [(0, .376), (.30, .377), (.55, .386), (.74, .414),
            (1.02, .447), (1.31, .468), (1.57, .473), (1.86, .465),
            (2.13, .446), (2.48, .416), (2.83, .402), (math.pi, .397)]

    def crown(theta, height, depth=0):
        bottom, = interpolate(brow, abs(theta))
        y = bottom + (.581 - bottom) * height
        nose = max(0, math.cos(theta))
        thickness = (.024 + .030 * nose) * (1 - height) + .003
        return radial(theta, y, thickness + depth)

    def crown_tile(start, stop, lo, hi, color):
        cols = max(3, math.ceil(abs(stop - start) * 9))
        rows = [[crown(start + (stop - start) * j / cols, h) for j in range(cols + 1)]
                for h in [lo, lo + (hi - lo) * .045, lo + (hi - lo) * .26,
                          lo + (hi - lo) * .52, lo + (hi - lo) * .76, hi]]
        shell(rows, color, lambda p: (-p.x * .078, -.007, -(p.z + .05) * .078), mat='helm')

    for side in (-1, 1):
        # Narrow joints continue up the same curved tooling as the brow lip.
        for start, stop, color in [(.003, .552, CROWN), (.569, 1.291, OLIVE),
                                   (1.308, 2.115, OLIVE), (2.132, 2.72, CROWN),
                                   (2.738, math.pi - .010, OLIVE)]:
            crown_tile(side * start, side * stop, 0, 1, color)
        brow_rows = [[crown(side * i * math.pi / 28, h, -.008) for i in range(29)]
                     for h in (-.068, -.020, .025)]
        shell(brow_rows, DARK, lambda p: (-p.x * .055, .004, -(p.z + .05) * .080),
              mat='rubber')
        trace([crown(side * th, .080, .001) for th in (0, .15, .3, .46, .60, .72, .86, .98)],
              .0017, EDGE)
    part('Swept crown plates and brow gasket')

    def roof(x, z, offset=0):
        # Sample the crown at the same projected coordinates to lay the dorsal spine flush.
        lo, hi = .438, .580
        for _ in range(15):
            y = (lo + hi) / 2
            width, middle, depth = shell_radius(y)
            allowance = .003 + .042 * (.581 - y) / .195
            span = (abs(x) / (width + allowance)) ** (2 / .84)
            length = (abs(z - middle) / (depth + allowance)) ** (2 / .75)
            if span + length > 1:
                hi = y
            else:
                lo = y
        return (x, (lo + hi) / 2 + offset, z)

    # Roof plates are longitudinal strips with curved faces and a reinforced return.
    rows = [[roof(x * width, z, .003) for x in (-1, -.74, -.50, 0, .50, .74, 1)]
            for z, width in [(.108, .031), (.083, .047), (.052, .055), (0, .054),
                             (-.048, .052), (-.098, .050), (-.134, .045), (-.155, .034)]]
    shell(rows, GRAPHITE, (0, -.015, 0), mat='steel')
    for near, far, width in [(.079, .067, .042), (.049, .037, .047), (.008, -.003, .047),
                             (-.123, -.138, .039)]:
        shell([[roof(x, z, .0055) for x in (-width, -.031, 0, .031, width)]
               for z in (near, (near + far) / 2, far)], GUNMETAL, (0, -.007, 0), mat='steel')
    for side in (-1, 1):
        trace([roof(side * x, z, .004) for x, z in [(.032, .101), (.047, .079), (.053, .049),
               (.052, .015), (.051, -.043), (.048, -.102), (.034, -.146)]], .0018, GUNMETAL)
    part('Dorsal channel and cross braces')

    # Signed X columns describe all three changes of plane in the visor. Each
    # column stores the lower and upper positions from the same side of the lens.
    half = [
        ((0, .223, .266), (0, .364, .279)),
        ((.048, .223, .265), (.054, .364, .277)),
        ((.084, .206, .253), (.092, .374, .269)),
        ((.115, .217, .238), (.131, .388, .255)),
        ((.151, .254, .225), (.169, .395, .236)),
        ((.185, .283, .198), (.204, .389, .198)),
        ((.215, .302, .160), (.231, .375, .156)),
        ((.230, .322, .119), (.239, .361, .121)),
        ((.232, .337, .105), (.235, .347, .105)),
    ]
    columns = [tuple((-x, y, z) for x, y, z in pair) for pair in half[:0:-1]] + half

    def lens(column, t, step=0, wide=1, tall=1):
        a, b = columns[column]
        x, y, z = (p + (q - p) * t for p, q in zip(a, b))
        z += math.sin(math.pi * t) * .009
        shift = x / .245
        return (x * wide + shift * (.006 + step * .45), .313 + (y - .313) * tall,
                z + step * (.91 - .30 * abs(shift)))

    levels = [0, .085, .26, .32, .59, .83, 1]
    rim = ([lens(col, 0, -.006) for col in range(len(columns))] +
           [lens(len(columns) - 1, t, -.006) for t in (.40, .75)] +
           [lens(col, 1, -.006) for col in reversed(range(len(columns)))] +
           [lens(0, t, -.006) for t in (.75, .40, 0)])
    trace(rim, .007, DARK, 'rubber')
    shell([[lens(col, t, -.019, .985, 1.03) for col in range(len(columns))] for t in levels],
          DARK, (0, 0, -.021), mat='rubber')
    shell([[lens(col, t, .001) for col in range(len(columns))] for t in levels], '#559da6',
          (0, 0, -.010), mat='glass')
    shell([[lens(col, t, .003) for col in range(len(columns))] for t in (.025, .130, .238, .272)],
          '#7fc6c9', (0, 0, -.006), mat='glass')
    trace([lens(col, .270, .004) for col in range(1, len(columns) - 1)], .0016, '#bce9e8', 'glass')
    for i in (3, 6, 10, 13):
        trace([lens(i, t, .0023) for t in (.31, .47, .67, .84, .95)], .0010, '#73b3b9', 'glass')
    part('Stepped wraparound cyan lens and compression seals')

    upper_cheek = [(.098, .355), (.077, .396), (.018, .426), (-.052, .451),
                   (-.114, .435), (-.166, .410), (-.180, .393), (-.145, .384),
                   (-.074, .357), (.004, .331), (.065, .313), (.094, .319)]
    jaw_panels = [
        [(.223, .209), (.191, .247), (.124, .277), (.092, .276), (.075, .226),
         (.081, .174), (.119, .145), (.173, .106), (.203, .127)],
        [(.076, .271), (.038, .307), (-.047, .332), (-.073, .324), (-.097, .258),
         (-.072, .225), (-.023, .189), (.057, .167), (.077, .191)],
        [(-.090, .343), (-.150, .363), (-.215, .382), (-.252, .371), (-.263, .344),
         (-.229, .304), (-.174, .274), (-.119, .243), (-.109, .272)],
    ]
    for side in (-1, 1):
        def flank(z, y, d=0):
            width, middle, extent = shell_radius(y)
            span = min(.999, abs((z - middle) / extent) ** (2 / .75))
            x = width * (1 - span) ** (.84 / 2)
            return (side * (x + .012 + d * .86), y, z + d * (z - middle) / extent * .40)

        def temple(z, y, d=0):
            return flank(z, y, .007 + d)

        plate(flank, [(.155, .403), (.078, .453), (-.018, .488), (-.090, .494),
                      (-.178, .465), (-.227, .429), (-.255, .394), (-.202, .361),
                      (-.110, .411), (.045, .420), (.135, .385)], GUNMETAL, .023, .003)
        relief(temple, upper_cheek, OLIVE)
        for z, y in ((.037, .453), (-.152, .442)):
            inset = [(z + dx, y + dy) for dx, dy in
                     [(-.017, -.005), (-.012, -.010), (.012, -.010), (.017, .005),
                      (.012, .010), (-.010, .010)]]
            plate(temple, inset, GRAPHITE, .012, .002, 'steel', GUNMETAL)
        for points, color in zip(jaw_panels, (CROWN, OLIVE, LOWER_OLIVE)):
            relief(temple, points, color)
        plate(flank, [(.183, .117), (.121, .149), (.061, .163), (.007, .170),
                      (-.044, .196), (-.115, .228), (-.163, .251), (-.184, .223),
                      (-.136, .176), (-.081, .140), (-.025, .110), (.052, .093), (.107, .075)],
              GRAPHITE, .022, .003, edge=GUNMETAL)
        trace([temple(z, y, -.002) for z, y in ((.206, .232), (.148, .278),
               (.079, .302), (.004, .323), (-.074, .348), (-.151, .374), (-.214, .391))],
              .0045, DARK, 'rubber')
        trace([temple(z, y, .001) for z, y in ((.155, .128), (.111, .155), (.062, .155),
               (.001, .170), (-.050, .199), (-.114, .230), (-.197, .267), (-.242, .304))],
              .008, GRAPHITE)
        gill = [(.090, .190), (.107, .204), (.105, .267), (.096, .284),
                (.073, .269), (.071, .207)]
        plate(temple, gill, DARK, .018, .002, 'rubber')
        for i in range(6):
            y = .211 + i * .009
            trace([temple(z, y, .0035) for z in (.077, .087, .098)], .0024, GUNMETAL)
        part(('Left' if side > 0 else 'Right') + ' temple suspension and diagonal cheek plates')

    def mask(x, y, d=0):
        return (x, y, .284 - .090 * (abs(x) / .18) ** 1.65
                - .018 * ((y - .155) / .10) ** 2 + d)

    mask_outline = [(-.166, .218), (-.114, .235), (-.065, .216), (-.031, .233),
                    (.031, .233), (.065, .216), (.114, .235), (.166, .218),
                    (.174, .160), (.135, .095), (.083, .060), (.049, .046),
                    (-.049, .046), (-.083, .060), (-.135, .095), (-.174, .160)]
    plate(mask, mask_outline, GRAPHITE, .041, .007, edge=GUNMETAL)
    plate(lambda x, y, d: mask(x, y, .012 + d), [(-.050, .215), (-.027, .233),
          (.027, .233), (.050, .215), (.037, .190), (-.037, .190)], GUNMETAL, .026, .004)
    for side in (-1, 1):
        def inlet(x, y, d=0):
            return mask(side * x, y, .017 + d)

        outer = [(.049, .175), (.074, .213), (.131, .226), (.156, .207),
                 (.152, .160), (.123, .099), (.086, .098), (.061, .120)]
        inner = [(.066, .166), (.086, .195), (.125, .206), (.136, .194),
                 (.132, .165), (.110, .120), (.094, .119), (.079, .132)]
        plate(lambda x, y, d: inlet(x, y, -.011 + d), A.shrink(outer, .91), BLACK,
              .017, .002, 'rubber')
        frame(inlet, outer, inner, SILVER, SILVER_EDGE)
        for i in range(3):
            plate(lambda x, y, d: inlet(x, y, -.005 + d),
                  [(.091 + i * .007, .132), (.098 + i * .007, .135),
                   (.112 + i * .007, .184 - i * .004), (.107 + i * .007, .188 - i * .004)],
                  GUNMETAL, .009, .001)
    part('Face coupler and open auxiliary inlets')

    def central(x, y, d=0):
        return mask(x, y, .017 + d)

    outer = [(-.066, .155), (-.052, .187), (-.033, .198), (.033, .198),
             (.052, .187), (.066, .155), (.059, .116), (.042, .084),
             (.021, .076), (-.021, .076), (-.042, .084), (-.059, .116)]
    inner = [(-.051, .151), (-.041, .169), (-.028, .178), (.028, .178),
             (.041, .169), (.051, .151), (.045, .117), (.034, .098),
             (.017, .092), (-.017, .092), (-.034, .098), (-.045, .117)]
    plate(lambda x, y, d: central(x, y, -.010 + d), A.shrink(outer, .96), BLACK, .022, .003, 'rubber')
    frame(central, outer, inner, SILVER, SILVER_EDGE)
    for y, width in [(.173, .050), (.154, .052), (.137, .049), (.120, .045), (.104, .038)]:
        points = [(-width, y + .004), (-width * .64, y - .003), (width * .64, y - .003),
                  (width, y + .004), (width * .94, y - .007), (width * .61, y - .011),
                  (-width * .61, y - .011), (-width * .94, y - .007)]
        plate(lambda x, y, d: central(x, y, .005 + d - abs(x) * .10), points,
              SILVER, .012, .0018, 'steel', SILVER_EDGE)
    part('Five-vane silver intake')

    def rear(x, y, offset=0):
        width, middle, extent = shell_radius(y)
        left = max(.002, 1 - (abs(x) / (width + .013)) ** (2 / .84))
        return (x, y, middle - (extent + .010) * left ** (.75 / 2) - offset)

    for side in (-1, 1):
        def rear_half(x, y, d=0):
            return rear(side * x, y, d)

        relief(rear_half, [(.066, .388), (.117, .380), (.150, .359), (.160, .326),
                           (.162, .276), (.162, .234), (.150, .216), (.136, .225),
                           (.135, .270), (.077, .300)], OLIVE)
        plate(rear_half, [(.062, .309), (.105, .316), (.151, .273), (.165, .224),
                          (.145, .190), (.091, .218), (.058, .255)], GRAPHITE, .021, .004)
        def flank_exhaust(x, y, d=0):
            return rear_half(x, y, .009 + d)

        outline = [(.074, .289), (.099, .296), (.128, .273), (.141, .245),
                   (.131, .231), (.106, .234), (.085, .255)]
        plate(flank_exhaust, outline, GUNMETAL, .016, .003)
        plate(lambda x, y, d: flank_exhaust(x, y, .002 + d), A.shrink(outline, .76), BLACK,
              .014, .002, 'rubber')
        for i in range(5):
            y = .243 + i * .008
            trace([flank_exhaust(.107 - .006 * i, y, .005),
                   flank_exhaust(.128 - .005 * i, y, .005)], .00165, SILVER)
    part('Twin rear service panels and extractor ports')

    plate(rear, [(-.054, .394), (.054, .394), (.077, .370), (.063, .265),
                 (.052, .227), (.046, .172), (.030, .146), (-.030, .146),
                 (-.046, .172), (-.052, .227), (-.063, .265), (-.077, .370)],
          GRAPHITE, .027, .004, edge=GUNMETAL)
    def exhaust(x, y, d=0):
        return rear(x, y, .010 + d)

    outer = [(-.055, .365), (-.036, .386), (.036, .386), (.055, .365),
             (.051, .310), (.033, .296), (-.033, .296), (-.051, .310)]
    inner = [(-.039, .357), (-.029, .369), (.029, .369), (.039, .357),
             (.036, .320), (.025, .310), (-.025, .310), (-.036, .320)]
    plate(exhaust, A.shrink(outer, .90), BLACK, .018, .002, 'rubber')
    frame(lambda x, y, d: exhaust(x, y, .006 + d), outer, inner, GUNMETAL, SILVER)
    for i in range(5):
        y = .318 + i * .010
        trace([exhaust(x, y, .004) for x in (-.032, 0, .032)], .0027, SILVER)
    for y, width in [(.282, .041), (.257, .038), (.232, .035), (.197, .033), (.173, .030)]:
        plate(lambda x, h, d: rear(x, h, .007 + d),
              [(-width, y), (width, y), (width * .76, y - .014), (-width * .76, y - .014)],
              GUNMETAL, .013, .002)
    part('Rear exhaust hub and tapered closure spine')

    A.loft([(-.024, .108, .112, 0, -.012), (.014, .123, .127, 0, -.010),
            (.057, .128, .142, 0, -.025), (.110, .133, .150, 0, -.048),
            (.155, .124, .147, 0, -.052)], DARK, '', 'rubber', p=.82, n=24)

    def collar(theta, height, offset=0):
        t = (1 - math.cos(theta)) / 2
        y = -.020 + .037 * t + height * (.044 + .006 * t)
        return ((.161 + offset) * math.sin(theta), y,
                -.014 + (.156 + offset) * math.cos(theta))

    shell([[collar(i * math.tau / 36, h, -.009) for i in range(37)] for h in (.05, .49, .97)],
          GASKET, lambda p: (-p.x * .11, 0, -(p.z + .014) * .11), mat='rubber')
    for side in (-1, 1):
        for start, end in [(.20, 1.10), (1.13, 2.14), (2.17, 2.93)]:
            theta = [side * (start + (end - start) * i / 7) for i in range(8)]
            shell([[collar(a, h, d) for a in theta] for h, d in
                   [(0, -.006), (.14, 0), (.76, 0), (1, -.006)]],
                  OLIVE, lambda p: (-p.x * .16, 0, -(p.z + .014) * .18), mat='helm')
            trace([collar(a, .73, .0008) for a in theta], .0012, EDGE)
    for side in (-1, 1):
        clasp = A.plane((0, .007 if side > 0 else .039, side * .153 - .014),
                       out=(0, 0, side))
        plate(clasp, [(-.030, .010), (-.019, .022), (.019, .022), (.030, .010),
                      (.024, -.018), (-.024, -.018)], GUNMETAL, .020, .003)
        plate(lambda x, y, d: clasp(x, y, .003 + d),
              [(-.017, .008), (.017, .008), (.014, -.002), (-.014, -.002)], BLACK,
              .007, .001, 'rubber')
    part('Compact neck bellows, olive girdle and fasteners')
