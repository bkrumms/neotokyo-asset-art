# Deep Scan Optics (helm/10)
# Front 366 x 414 px including the disk housings. Main profile 447 x 395 px.
# The outer disk diameter is about 174 px and the luminous seam spans 221 px.
#      Station         Y    half width   front Z    rear Z
#      crown          .575    .063        +.037      -.144
#      plated brow    .406    .224        +.259      -.264
#      disk pivot     .301    .288        +.274      -.277
#      lower jaw      .114    .150        +.236      -.223
#      chin buckle    .052    .064        +.235      -.143
# Three ribbed cable arcs run into the layered ear housings. The original
# also has a narrow scanning antenna over the left pod, omitted by the sheet.
# The bright scan line sits in a real tinted aperture within the slate gasket.
import math

COVERS = 'head'
TEAL = '#3b7182'
TEAL_EDGE = '#628f9e'
TEAL_SHADE = '#2f5867'
STEEL = '#6f7883'
EDGE = '#a6aeb0'
GUN = '#3b444f'
INK = '#19202a'
BLACK = '#111821'

P = [
    (.030, .085, .182, -.092), (.058, .117, .226, -.140), (.101, .158, .231, -.181),
    (.148, .188, .238, -.216), (.202, .213, .230, -.250), (.256, .234, .221, -.273),
    (.311, .240, .224, -.275), (.367, .229, .231, -.270), (.429, .215, .218, -.248),
    (.478, .195, .181, -.222), (.520, .162, .126, -.186), (.553, .122, .072, -.147),
    (.575, .071, .022, -.101), (.586, .031, -.017, -.066), (.590, .007, -.041, -.051),
]


def profile(y):
    for a, b in zip(P, P[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return P[-1][1:]


def wave(x, exponent):
    return math.copysign(abs(x) ** exponent, x)


def model(K, A, shell, part, w):
    K.R.MATERIALS['scan_lens'] = (.18, .15, '#32b8ff', .73)

    def plate(f, points, color, depth=.020, bevel=.003, edge=None, material='helm'):
        A.panel(f, points, color, '', 0, depth, bevel, material, edge)

    def trace(points, width, color, material='steel', segments=6):
        K.sweep(points, width, color, '', material, segments=segments)

    def radial(a, y, offset=0):
        width, front, back = profile(y)
        return ((width + offset) * wave(math.sin(a), .85), y,
                (front + back) / 2 + ((front - back) / 2 + offset) * wave(math.cos(a), .80))

    rings = [[radial(math.tau * i / 36, y, -.005) for i in range(36)] for y, *_ in P]
    K.solid(rings, [INK], mat='rubber', smooth=True)
    A.loft([(-.010, .093, .086, 0, -.014), (.033, .109, .116, 0, -.013),
            (.095, .123, .132, 0, -.025)], INK, '', 'rubber', n=24)
    part('Closed dark pressure liner and compact socket')

    def lid(a, h, d=0):
        base = .358 + .047 * abs(math.sin(a))
        y = base + (.59 - base) * h
        overhang = .012 + max(0, math.cos(a)) * .031 * (1 - h)
        return radial(a, y, overhang + d)

    def angles(a, b, n):
        return [a + (b - a) * (i / n) for i in range(n + 1)]

    def inward(p):
        return (-p.x * .085, -.005, -(p.z + .036) * .080)

    for side in (-1, 1):
        for a, b, height, shade in ((.004, .49, 0, TEAL), (.504, .94, .035, TEAL),
                                     (.955, 1.36, .40, TEAL_SHADE), (1.375, 2.12, .61, TEAL),
                                     (2.14, 2.62, .40, TEAL_SHADE), (2.64, math.pi, .13, TEAL_SHADE)):
            shell([[lid(side * theta, height + (1 - height) * t, -.004 if t in (0, 1) else 0)
                    for theta in angles(a, b, 7)] for t in (0, .049, .26, .47, .70, .90, 1)],
                  shade, inward, mat='helm')
        trace([lid(side * a, .055, .001) for a in angles(0, .91, 10)], .0020, TEAL_EDGE)
    part('Wedge brow armor with open crown cable channels')

    def mask(x, y, d=0):
        width, front, back = profile(y)
        y_bulge = .020 + .012 * math.exp(-((y - .295) / .101) ** 2)
        span = min(.995, abs(x) / (width + .018))
        z = (front + back) / 2 + ((front - back) / 2 + y_bulge) * (1 - span ** 2.5) ** .41
        return (x, y, z + d)

    half = [(0, .307, .348), (.050, .308, .349), (.082, .308, .351), (.117, .320, .360),
            (.145, .335, .373), (.168, .352, .389), (.184, .370, .394), (.196, .381, .391)]
    outline = [(-x, a, b) for x, a, b in half[:0:-1]] + half

    def lens(station, t, d=0):
        x, lower, upper = station
        return mask(x, lower + (upper - lower) * t, d)

    shell([[lens(s, t, -.001) for s in outline] for t in (-.21, .14, .72, 1.17)], BLACK,
          (0, 0, -.024), mat='rubber')
    shell([[lens(s, t, .007) for s in outline] for t in (.14, .27, .68, .90)], '#23518b',
          (0, 0, -.012), mat='glass')
    trace([lens(s, .51, .010) for s in outline[1:-1]], .0050, '#62d8ff', 'scan_lens')
    trace([lens(s, .68, .009) for s in outline[2:-2]], .0016, '#b5efff', 'scan_lens')
    part('Recessed wraparound blue scanning lens')

    def curved_tile(mapping, stations, color, material='helm', relief=0):
        # Sample the insides and edges on the same seat. A planar cap between
        # widely spaced curved corners would leave the vents unsupported.
        shell([[mapping(width * u, y, relief - (.002 if abs(u) == 1 else 0))
                for u in (-1, -.92, -.56, -.30, 0, .30, .56, .92, 1)]
               for y, width in stations], color, (0, 0, -.022 if mapping == mask else .022),
              mat=material)

    curved_tile(mask, [(.091, .037), (.103, .046), (.121, .058), (.165, .073),
                       (.211, .086), (.251, .098), (.281, .104), (.305, .089),
                       (.311, .079)], TEAL, relief=.006)
    for i in range(4):
        y = .250 - .019 * i
        width = .030 - .006 * i
        curved_tile(mask, [(y - .0038, width * .92), (y, width), (y + .0038, width)],
                    BLACK, 'rubber', .0078)
    plate(lambda x, y, d: mask(x, y, .016 + d),
          [(-.066, .091), (-.046, .108), (.046, .108), (.066, .091), (.047, .045), (-.047, .045)],
          GUN, .027, edge=STEEL)
    part('Vented angular face armor and lower coupler')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, front, back = profile(y)
            middle, depth = (front + back) / 2, (front - back) / 2 + .016
            span = min(.998, abs((z - middle) / depth))
            return (side * ((width + .009) * (1 - span ** (2 / .80)) ** (.85 / 2) + d), y, z)

        # The arc radius and the ribbed cross section are sampled together so
        # each conduit stays seated on the side shell between the crown tiles.
        for arc, offset in ((.140, .010), (.169, .014), (.196, .015)):
            path, radii = [], []
            for i in range(43):
                theta = .63 + 2.00 * i / 42
                y = .302 + arc * math.sin(theta)
                z = -.032 + arc * math.cos(theta)
                path.append(flank(z, y, offset))
                radii.append(.0066 if i % 3 else .0081)
            K.sweep(path, radii, STEEL, '', 'steel', segments=8)
            for endpoint in (path[0], path[-1]):
                p = K.V(endpoint)
                K.rod(p - K.V((side * .022, 0, 0)), p + K.V((side * .003, 0, 0)),
                      .010, .009, GUN, mat='steel', segments=9, bevel=.001)
            if arc == .169:
                for i in (13, 28):
                    p = K.V(path[i])
                    K.rod(p - K.V((side * .049, 0, 0)), p - K.V((side * .003, 0, 0)),
                          .010, .007, GUN, mat='steel', segments=10, bevel=.0015)

        for a, b, ra, rb, color in [(.209, .246, .129, .122, BLACK),
                                     (.237, .263, .119, .116, GUN),
                                     (.255, .278, .111, .102, STEEL),
                                     (.271, .285, .091, .087, INK),
                                     (.279, .290, .077, .071, GUN)]:
            K.rod((side * a, .299, -.034), (side * b, .299, -.034), ra, rb,
                  color, mat='steel', segments=24, bevel=.0023)
        K.torus((side * .284, .299, -.034), (side, 0, 0), .0868, .0024, STEEL, mat='steel')

        plate(flank, [(.168, .236), (.156, .299), (.136, .324), (.105, .288),
                      (.077, .211), (.055, .178), (.101, .127), (.157, .142)],
              GUN, .024, edge=STEEL)
        inlet = [(.154, .239), (.141, .288), (.130, .296), (.108, .258),
                 (.095, .218), (.105, .199), (.129, .218)]
        plate(lambda z, y, d: flank(z, y, .009 + d), inlet, BLACK, .018, .0025, GUN, 'rubber')
        for i in range(4):
            y = .224 + .015 * i
            z = .118 + .009 * i
            plate(lambda z, y, d: flank(z, y, .010 + d), A.rect(z, y, .020, .005),
                  STEEL, .012, .001, GUN, 'steel')
        plate(lambda z, y, d: flank(z, y, .011 + d),
              [(.102, .209), (.077, .214), (.053, .182), (.055, .139), (.104, .111),
               (.162, .122), (.154, .152)], TEAL, .021, edge=TEAL_EDGE)
        lower = [(.056, .062, .213), (.100, .068, .210), (.141, .090, .188),
                 (.177, .111, .149), (.200, .132, .097), (.220, .155, .040),
                 (.225, .181, -.020), (.219, .200, -.081), (.206, .220, -.125)]
        upper = [(.060, .103, .237), (.105, .106, .228), (.149, .132, .205),
                 (.190, .157, .168), (.218, .189, .106), (.239, .212, .045),
                 (.239, .222, -.018), (.232, .234, -.075), (.219, .254, -.119)]
        shell([[(side * (x + (a - x) * t + .003 * math.sin(math.pi * t)),
                 y + (b - y) * t, z + (c - z) * t)
                for (x, y, z), (a, b, c) in zip(lower, upper)] for t in (0, .10, .48, .89, 1)],
              TEAL_SHADE, inward, mat='helm')
        plate(flank, [(-.198, .396), (-.230, .403), (-.263, .362), (-.267, .306),
                      (-.238, .260), (-.181, .221), (-.146, .240), (-.155, .289),
                      (-.174, .320)], TEAL_SHADE, .027, edge=TEAL_EDGE)
        part(('Left' if side > 0 else 'Right') + ' coaxial disk, ribbed conduits and cheek tiles')

    base = (.245, .379, -.113)
    pivot = (.260, .426, -.136)
    tip = (.281, .612, -.210)
    K.rod(base, pivot, .016, .009, GUN, mat='steel', segments=12)
    path = [pivot, (.274, .472, -.148), (.278, .534, -.175), tip]
    K.sweep(path, [.0085, .010, .008, .0022], GUN, '', 'helm', segments=8)
    trace([(.270, .459, -.147), (.276, .508, -.169), (.280, .570, -.195), tip],
          .0018, TEAL_EDGE)
    part('Left telescopic scanner antenna and seated hinge')

    def aft(x, y, d=0):
        width, fore, back = profile(y)
        shape = max(.004, 1 - (abs(x) / (width + .012)) ** (2 / .85)) ** .4
        return (x, y, (fore + back) / 2 - ((fore - back) / 2 + .013) * shape - d)

    curved_tile(aft, [(.155, .044), (.178, .070), (.194, .092), (.236, .116),
                      (.277, .141), (.324, .142), (.376, .141), (.415, .116),
                      (.436, .096)], GUN, relief=.002)
    curved_tile(aft, [(.273, .063), (.283, .066), (.327, .071), (.378, .076),
                      (.413, .067), (.420, .063)], TEAL_SHADE, relief=.010)
    trace([aft(x, y, .011) for x, y in ((-.039, .398), (-.033, .365), (.033, .365),
                                        (.039, .398))], .0032, '#58a3d7', 'scan_lens')
    for y in (.248, .225, .202):
        curved_tile(aft, [(y - .005, .039), (y, .043), (y + .006, .043)], BLACK, 'rubber', .004)
    part('Rear scan bus and layered nape guard')
