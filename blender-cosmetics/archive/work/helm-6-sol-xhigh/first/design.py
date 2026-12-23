# Flight Goggles (helm/6)
# Front shell 367 x 473 px; profile from brow to rear 468 x 464 px. The blue
# crown at forehead height is about 83% of the widest front station. The
# top strap is 91 px across in front, and the profile brow overhangs 28 px.
#          Station        Y    half width    front Z    rear Z
#          leather arch  .572    .061        +.031      -.098
#          blue brow     .342    .241        +.272      -.241
#          temples       .280    .258        +.275      -.250
#          goggle foot   .213    .225        +.251      -.232
#          lower strap   .069    .055        +.189      -.057
# The source has a shallow lens and an open nose/mouth gap above the leather
# chin strap. Use that coverage instead of the generated sheet's sealed face.
# The sheet has no direct rear angle. Overlapping graphite occipital plates
# carry the visible rear side seam around to a restrained central keeper.
import math

COVERS = 'hair'

BLUE = '#506c7d'
BLUE_TOP = '#5d7888'
BLUE_SIDE = '#405d70'
BLUE_EDGE = '#829ca7'
GRAPHITE = '#323a41'
HARDWARE = '#67747a'
INK = '#181d22'
LEATHER = '#844c3d'
LEATHER_SHADE = '#59362d'
THREAD = '#ba8a72'

SHAPE = [
    (.168, .186, .179, -.197), (.207, .212, .221, -.222),
    (.250, .234, .224, -.241), (.299, .246, .219, -.250),
    (.346, .245, .221, -.245), (.393, .235, .211, -.239),
    (.439, .217, .185, -.225), (.481, .191, .146, -.189),
    (.518, .156, .103, -.151), (.548, .114, .059, -.113),
    (.566, .073, .020, -.073), (.575, .034, -.012, -.042),
    (.577, .007, -.026, -.032),
]


def interp(stations, coordinate):
    for a, b in zip(stations, stations[1:]):
        if coordinate <= b[0]:
            t = max(0, (coordinate - a[0]) / (b[0] - a[0]))
            return tuple(x + (y - x) * t for x, y in zip(a[1:], b[1:]))
    return stations[-1][1:]


def power(x, exponent):
    return math.copysign(abs(x) ** exponent, x)


def model(K, A, shell, part, w):
    def plate(f, points, color, depth=.018, bevel=.003, material='helm', edge=None):
        A.panel(f, points, color, '', 0, depth, bevel, material, edge)

    def trace(points, width, color, material='steel', segments=6):
        K.sweep(points, width, color, '', material, segments=segments)

    def stitched(points):
        for a, b in zip(points, points[1:]):
            length = (K.V(a) - K.V(b)).length
            count = max(1, round(length / .009))
            for i in range(count):
                trace([K.mix(a, b, (i + .14) / count), K.mix(a, b, (i + .72) / count)],
                      .00078, THREAD, 'leather', 5)

    def inward(p):
        return (-p.x * .058, -.006, -(p.z + .030) * .070)

    def radial(theta, y, d=0):
        width, front, back = interp(SHAPE, y)
        mid = (front + back) / 2
        return ((width + d) * power(math.sin(theta), .87), y,
                mid + ((front - back) / 2 + d) * power(math.cos(theta), .78))

    brow_edge = [(0, .349), (.30, .351), (.58, .352), (.84, .331),
                 (1.04, .304), (1.34, .292), (1.62, .278), (1.99, .240),
                 (2.36, .206), (2.73, .198), (math.pi, .195)]

    def crown(theta, h, d=0):
        bottom, = interp(brow_edge, abs(theta))
        return radial(theta, bottom + (.577 - bottom) * h, d * (1 - .75 * h))

    orbit = [math.pi * i / 24 for i in range(-24, 25)]
    shell([[crown(a, h, -.006) for a in orbit] for h in
           (0, .14, .32, .48, .64, .79, .892, .949, .98, 1)], INK, inward, mat='rubber')
    part('Open-face cranial liner')

    for side in (-1, 1):
        for start, end, color in [(0, .48, BLUE_TOP), (.496, 1.067, BLUE),
                                  (1.084, 1.717, BLUE_SIDE), (1.732, 2.35, BLUE),
                                  (2.368, math.pi, BLUE_SIDE)]:
            angles = [side * (start + (end - start) * i / 9) for i in range(10)]
            for lo, hi in ((.174, .553), (.566, 1)):
                shell([[crown(theta, lo + (hi - lo) * t, .013 - .003 * abs(2 * t - 1))
                        for theta in angles] for t in (0, .067, .29, .50, .73, .93, 1)],
                      color, inward, mat='helm')
        angle_run = [side * i * 1.48 / 22 for i in range(23)]
        shell([[crown(a, h, d + .022 * max(0, math.cos(a))) for a in angle_run]
               for h, d in ((0, .010), (.028, .016), (.109, .016), (.168, .008))],
              BLUE, inward, mat='helm')
        trace([crown(a, .030, .016 + .022 * max(0, math.cos(a))) for a in angle_run],
              .0017, BLUE_EDGE)
        for angle in (.29, .54, .80, 1.28, 1.72, 2.16, 2.69):
            for h in (.197, .535):
                p = K.V(crown(side * angle, h, .015))
                normal = K.V((math.sin(side * angle), .26 + .31 * h, math.cos(angle))).normalized()
                K.rod(p - normal * .003, p + normal * .001, .0031, .0029,
                      HARDWARE, mat='steel', segments=8, bevel=.0005)
    part('Segmented steel crown and overhanging brow')

    def dorsal(u, y, direction, extra=0):
        width, front, back = interp(SHAPE, y)
        x = u * min(.061, width * .88)
        mid = (front + back) / 2
        depth = (front - back) / 2
        curve = max(0, 1 - (abs(x) / (width + .004)) ** (2 / .87)) ** (.78 / 2)
        pad = .012 + .007 * math.sin(math.pi * (u + 1) / 2)
        return (x, y + .003, mid + direction * (depth + pad + extra) * curve)

    dorsal_rows = [(y, 1) for y in (.426, .452, .479, .502, .525, .545, .561, .570, .577)]
    dorsal_rows += [(y, -1) for y in (.570, .561, .545, .525, .502, .479, .444,
                                     .407, .365, .321, .280, .235)]
    shell([[dorsal(u, y, direction) for u in (-1, -.91, -.67, 0, .67, .91, 1)]
           for y, direction in dorsal_rows], LEATHER, inward, mat='leather')
    for sign in (-1, 1):
        trace([dorsal(sign * .91, y, direction, .0010) for y, direction in dorsal_rows],
              .0014, LEATHER_SHADE, 'leather')
        stitched([dorsal(sign * .81, y, direction, .002) for y, direction in dorsal_rows])
    keeper = A.plane(dorsal(0, .441, 1, .001), up=(0, .88, -.47), out=(0, .47, .88))
    plate(keeper, A.rect(0, 0, .039, .013), GRAPHITE, .010, .002, 'steel', HARDWARE)
    plate(lambda x, y, d: keeper(x, y, .001 + d), A.rect(0, 0, .026, .004),
          LEATHER_SHADE, .005, .001, 'leather')
    part('Padded chestnut crown strap and stitch line')

    half = [
        ((0, .218, .255), (0, .341, .268)), ((.040, .213, .255), (.043, .342, .267)),
        ((.085, .209, .248), (.091, .343, .260)), ((.126, .214, .234), (.131, .343, .250)),
        ((.148, .231, .213), (.163, .340, .228)), ((.177, .241, .185), (.190, .333, .201)),
        ((.198, .248, .149), (.216, .318, .162)), ((.220, .259, .107), (.232, .305, .109)),
        ((.229, .271, .077), (.238, .296, .071)),
    ]
    optical = [tuple((-x, y, z) for x, y, z in pair) for pair in half[:0:-1]] + half

    def lens(i, t, d=0):
        a, b = optical[i]
        x, y, z = (p + (q - p) * t for p, q in zip(a, b))
        return (x + x * d * 2.1, y, z + math.sin(math.pi * t) * .012 + d * (1 - 2 * abs(x)))

    last = len(optical) - 1
    border = ([lens(i, 0, -.007) for i in range(last + 1)] +
              [lens(last, .50, -.007)] +
              [lens(i, 1, -.007) for i in range(last, -1, -1)] + [lens(0, .50, -.007), lens(0, 0, -.007)])
    trace(border, .009, INK, 'rubber')
    shell([[lens(i, t) for i in range(last + 1)] for t in (0, .09, .22, .43, .65, .83, 1)],
          '#382e66', (0, 0, -.011), mat='glass')
    shell([[lens(i, t, .0012) for i in range(last + 1)] for t in (.026, .072, .132)],
          '#4e4285', (0, 0, -.005), mat='glass')
    trace([lens(i, .062, -.003) for i in range(last + 1)], .0052, BLUE_SIDE)
    trace([lens(i, .114, .002) for i in range(1, last)], .0016, '#8c80bd', 'glass')
    for i in (3, 5, 11, 13):
        trace([lens(i, t, .0017) for t in (.22, .40, .64, .80, .94)],
              .0014, '#7b70ab', 'glass')
    part('Shallow violet flight lenses and blue lower rim')

    for side in (-1, 1):
        def side_seat(z, y, d=0):
            width, front, back = interp(SHAPE, y)
            middle = (front + back) / 2
            extent = (front - back) / 2 + .012
            u = min(.997, abs(z - middle) / extent)
            x = (width + .011) * (1 - u ** (2 / .78)) ** (.87 / 2)
            return (side * (x + d), y, z)

        hinge = [(.090, .307), (.052, .327), (-.016, .328), (-.056, .299), (-.065, .246),
                 (-.029, .208), (.029, .211), (.080, .240)]
        plate(side_seat, hinge, BLUE_SIDE, .026, .004, edge=BLUE_EDGE)
        plate(lambda z, y, d: side_seat(z, y, .010 + d), A.shrink(hinge, .78),
              GRAPHITE, .018, .003, edge=HARDWARE)
        plate(side_seat, [(-.053, .243), (-.089, .256), (-.178, .247), (-.236, .227),
                          (-.223, .190), (-.165, .163), (-.085, .174)],
              GRAPHITE, .024, .005, edge=HARDWARE)
        for z, y in ((.023, .310), (-.017, .299), (-.094, .203), (-.131, .192)):
            p = K.V(side_seat(z, y, .011))
            K.rod(p - K.V((side * .003, 0, 0)), p + K.V((side * .0015, 0, 0)),
                  .0036, .0032, HARDWARE, mat='steel', segments=8, bevel=.0006)
        part(('Left' if side > 0 else 'Right') + ' ear suspension and rear lower plating')

    # Seat the jaw strap against the ears and chin while retaining the mouth aperture.
    bottom = [(0, .058, .159), (.040, .059, .162), (.079, .065, .153),
              (.120, .077, .133), (.158, .093, .106), (.191, .124, .079),
              (.218, .162, .052), (.234, .201, .026), (.248, .246, .018), (.246, .267, -.004)]
    top = [(0, .103, .213), (.038, .104, .211), (.078, .110, .193),
           (.119, .120, .170), (.160, .142, .150), (.204, .166, .125),
           (.234, .199, .097), (.252, .242, .074), (.260, .279, .058), (.255, .298, .020)]

    def leather_row(side, t, raised=0):
        return [(side * (a[0] + (b[0] - a[0]) * t + raised * (.35 + 2 * a[0])),
                 a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t + raised)
                for a, b in zip(bottom, top)]

    def continuous(t, d):
        return leather_row(-1, t, d)[:0:-1] + leather_row(1, t, d)

    shell([continuous(t, d) for t, d in ((0, 0), (.09, .002), (.38, .005),
                                       (.69, .005), (.93, .002), (1, 0))],
          LEATHER, lambda p: (-p.x * .069, .003, -.014), mat='leather')
    stitched(continuous(.14, .004))
    stitched(continuous(.87, .004))
    trace(continuous(.05, .001), .0016, LEATHER_SHADE, 'leather')
    clasp = [(.080, .080, .176), (.123, .087, .151), (.129, .129, .184),
             (.090, .122, .208), (.080, .080, .176)]
    trace(clasp, .0051, HARDWARE)
    trace([(.097, .082, .167), (.105, .125, .197)], .0030, GRAPHITE)
    trace([(.139, .093, .139), (.148, .137, .169)], .0050, LEATHER_SHADE, 'leather')
    part('Stitched chin harness, keeper and open metal buckle')

    aft = A.plane((0, .214, -.221), out=(0, 0, -1))
    plate(aft, [(-.074, .009), (-.040, .024), (.040, .024), (.074, .009),
                (.055, -.026), (.021, -.034), (-.021, -.034), (-.055, -.026)],
          GRAPHITE, .024, .004, edge=HARDWARE)
    for y in (-.024, -.011, .002):
        plate(lambda x, h, d: aft(x, h, .005 + d), A.rect(0, y, .059, .004), INK, .009, .001)
    part('Rear nape keeper and three cooling slots')
