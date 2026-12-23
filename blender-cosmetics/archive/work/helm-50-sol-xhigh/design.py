# Obsidian Breather (helm/50)
# Use the front and profile outlines, with the upper view for the sweeping rear.
# Front: 364 px across the shroud, 239 px across the dome, 371 px tall. Profile:
# 425 px between the intake and rear skirt, and a 307 px dome at the lower seam.
#      Landmark         Y      half width    front Z    rear Z
#      dome             .582      .038        +.027      -.065
#      brow             .353      .191        +.248      -.225
#      paired optics    .304      .162        +.258      -.248
#      cheek folds      .212      .191        +.247      -.300
#      shroud wings     .105      .270        +.255      -.344
#      twin filters     .045      .121        +.273      -.140
# The sheet has no direct rear view. The shroud's uninterrupted base from above
# is retained with two cheek joints and a small, central rear closure.
# Signatures: plum swept shroud, separate segmented red optical cells, and a
# dark, ribbed midline intake flanked by two round mesh filter cartridges.
import math

COVERS = 'head'

PLUM = '#34283e'
DARK_PLUM = '#271e31'
PLUM_EDGE = '#5e4c69'
HARDWARE = '#514659'
STEEL = '#6d6471'
GRAPHITE = '#29272f'
LINER = '#19171e'
GASKET = '#15141a'

CAP = [
    (.348, .191, .221, -.213), (.377, .189, .219, -.217),
    (.411, .183, .206, -.211), (.446, .174, .184, -.199),
    (.480, .160, .154, -.176), (.510, .141, .123, -.149),
    (.536, .119, .090, -.121), (.557, .094, .061, -.095),
    (.574, .062, .033, -.072), (.583, .035, .009, -.051),
    (.587, .005, -.016, -.025),
]

# Angle from the center brow, followed by the Y, X and Z of the lower free edge.
# An inset liner returns inward from this edge, leaving space around the jaw.
SHROUD_EDGE = [
    (0, .347, 0, .244), (.23, .350, .055, .246), (.48, .357, .103, .229),
    (.68, .351, .143, .204), (.82, .327, .168, .179), (.96, .288, .189, .158),
    (1.07, .244, .207, .127), (1.17, .190, .226, .089),
    (1.26, .136, .248, .046), (1.35, .101, .264, -.006),
    (1.50, .102, .267, -.067), (1.69, .104, .264, -.117),
    (1.91, .108, .245, -.194), (2.18, .117, .211, -.252),
    (2.49, .123, .154, -.303), (2.80, .119, .085, -.333),
    (math.pi, .114, 0, -.344),
]


def at(stations, index):
    for a, b in zip(stations, stations[1:]):
        if index <= b[0]:
            t = max(0, (index - a[0]) / (b[0] - a[0]))
            return tuple(first + (second - first) * t for first, second in zip(a[1:], b[1:]))
    return stations[-1][1:]


def signed_power(x, p):
    return math.copysign(abs(x) ** p, x)


def model(K, A, shell, part, w):
    K.R.MATERIALS['optical_red'] = (.32, .14, '#f01908', .31)

    def plate(mapping, points, color, depth=.018, lip=.0025, material='helm', edge=None):
        A.panel(mapping, points, color, '', 0, depth, lip, material, edge)

    def trace(points, radius, color, material='steel'):
        K.sweep(points, radius, color, '', material, segments=6)

    def cap_point(x_ratio, y, rear, offset=0):
        width, front, back = at(CAP, y)
        z_center = (front + back) / 2
        z_radius = (front - back) / 2 + offset
        shape = max(0, 1 - abs(x_ratio) ** (2 / .88)) ** (.87 / 2)
        return (x_ratio * (width + offset), y, z_center + rear * z_radius * shape)

    def cap_return(p):
        return (-p.x * .07, -.006, -(p.z + .018) * .075)

    A.loft([(-.009, .079, .086, 0, -.002), (.029, .089, .099, 0, -.008),
            (.061, .104, .119, 0, -.013), (.110, .140, .165, 0, -.021),
            (.186, .174, .198, 0, -.022), (.264, .179, .196, 0, -.026),
            (.331, .182, .198, 0, -.027), (.377, .180, .185, 0, -.027),
            (.403, .166, .168, 0, -.026)], LINER, '', 'rubber', p=.78, n=32)
    base = [[cap_point(signed_power(math.sin(i * math.tau / 32), .88), y,
                       1 if math.cos(i * math.tau / 32) > 0 else -1, -.006)
             for i in range(32)] for y, *_ in CAP]
    K.solid(base, [DARK_PLUM], mat='helm', smooth=True)
    part('Pressure liner and plum crown underlay')

    def shell_ratio(width):
        return min(.64, .039 / width)

    for side in (-1, 1):
        rows = []
        # Step from the front crown rail around the temple to the rear rail.
        orbit = [(t, 1) for t in (0, .12, .28, .44, .64, .82, .94, 1)]
        orbit += [(t, -1) for t in (.94, .82, .64, .44, .28, .12, 0)]
        for y, width, *_ in CAP:
            inner = min(.80, shell_ratio(width) + .0022 / width)
            rows.append([cap_point(side * (inner + (1 - inner) * t), y, facing, .004)
                         for t, facing in orbit])
        shell(rows, PLUM, cap_return, mat='helm')
    center_rows = []
    for y, width, *_ in CAP:
        ratio = shell_ratio(width)
        center_rows.append([cap_point(t * ratio, y, 1, .008 + (1 - abs(t)) * .002)
                            for t in (-1, -.76, 0, .76, 1)])
    for y, width, *_ in CAP[-2::-1]:
        ratio = shell_ratio(width)
        center_rows.append([cap_point(t * ratio, y, -1, .008 + (1 - abs(t)) * .002)
                            for t in (-1, -.76, 0, .76, 1)])
    shell(center_rows, '#403248', cap_return, mat='helm')
    part('Split crown, recessed seams and raised center track')

    def shroud(theta, h, offset=0):
        a = abs(theta)
        direction = -1 if theta < 0 else 1
        foot_y, foot_x, foot_z = at(SHROUD_EDGE, a)
        cap = cap_point(direction * math.sin(a) ** .88, .364 - .009 * a / math.pi,
                        1 if a < math.pi / 2 else -1, .009)
        x = cap[0] + (direction * foot_x - cap[0]) * h
        y = cap[1] + (foot_y - cap[1]) * h
        z = cap[2] + (foot_z - cap[2]) * h
        bulge = math.sin(math.pi * h) * min(1, a) * .009 + offset
        return (x + math.sin(theta) * bulge, y, z + math.cos(theta) * bulge)

    def angles(a, b):
        landmarks = [theta for theta, *_ in SHROUD_EDGE if a < theta < b]
        return sorted(set([a, b, *landmarks, *[a + (b - a) * i / 12 for i in range(1, 12)]]))

    for side in (-1, 1):
        # Rear overlap under the three shroud segments provides a continuous inner return.
        plate_angles = angles(0, math.pi)
        shell([[shroud(side * a, h, -.009) for a in plate_angles] for h in (0, .30, .67, .99)],
              LINER, lambda p: (-p.x * .044, .004, -(p.z + .019) * .043), mat='rubber')
        for start, stop, color in [(0, .934, PLUM), (.949, 1.762, PLUM),
                                   (1.781, 2.459, DARK_PLUM), (2.476, math.pi, DARK_PLUM)]:
            run = angles(start, stop)
            shell([[shroud(side * a, h, d) for a in run] for h, d in
                   ((0, -.002), (.13, 0), (.53, .004), (.91, .001), (1, -.003))],
                  color, lambda p: (-p.x * .044, .003, -(p.z + .019) * .044), mat='helm')
        rim = angles(.76, math.pi)
        shell([[cap_point(side * math.sin(a) ** .88, .364 - .009 * a / math.pi + rise,
                          1 if a < math.pi / 2 else -1, offset) for a in rim]
               for rise, offset in ((-.012, .018), (-.007, .020), (.003, .017), (.010, .009))],
              DARK_PLUM, cap_return, mat='helm')
        trace([shroud(side * a, .96, -.001) for a in angles(.73, math.pi)], .0014, HARDWARE)
        part(('Left' if side > 0 else 'Right') + ' swept shroud and inner edge return')

    # Trapezoidal ventilation plates bridge the dome seam on both sides.
    for side in (-1, 1):
        def vent(u, h, d=0):
            theta = side * (1.18 + u)
            x, y, z = shroud(theta, .02, .007 + d)
            return (x - math.sin(theta) * h * .25, y + h,
                    z - math.cos(theta) * h * .25)

        outline = [(-.147, .001), (-.105, .047), (.125, .047), (.208, .008),
                   (.144, -.010), (-.093, -.011)]
        plate(vent, outline, HARDWARE, .020, .003, edge=PLUM_EDGE)
        for h in (.007, .017, .027):
            plate(lambda x, y, d: vent(x, y, .003 + d),
                  [(-.076, h), (.124, h), (.113, h + .005), (-.083, h + .005)],
                  GRAPHITE, .006, .0008, 'steel')
    part('Dome ventilation ridges')

    def face(x, y, offset=0):
        return (x, y, .253 - .114 * (abs(x) / .194) ** 1.70
                - .035 * max(0, (.187 - y) / .17) + offset)

    bridge = [(-.029, .348), (.029, .348), (.030, .256), (.055, .218),
              (.094, .143), (.110, .110), (.083, .072), (.052, .091),
              (.029, .137), (-.029, .137), (-.052, .091), (-.083, .072),
              (-.110, .110), (-.094, .143), (-.055, .218), (-.030, .256)]
    A.loft([(.029, .071, .071, 0, .172), (.047, .108, .090, 0, .164),
            (.077, .127, .100, 0, .148), (.109, .140, .104, 0, .121),
            (.152, .133, .086, 0, .109), (.179, .116, .066, 0, .123)],
           GRAPHITE, '', 'armor', p=.77, n=26)
    plate(face, bridge, DARK_PLUM, .028, .005, edge=HARDWARE)
    plate(lambda x, y, d: face(x, y, .009 + d), [(-.017, .345), (.017, .345),
          (.019, .256), (.035, .213), (.029, .178), (-.029, .178),
          (-.035, .213), (-.019, .256)], PLUM, .018, .003, edge=PLUM_EDGE)
    part('Sealed nose bridge and split mask yoke')

    for side in (-1, 1):
        def mask(x, y, d=0):
            return face(side * x, y, d)

        surround = [(.021, .345), (.116, .351), (.149, .343), (.170, .320),
                    (.167, .281), (.129, .247), (.066, .248), (.029, .267)]
        plate(lambda x, y, d: mask(x, y, .002 + d), surround, GRAPHITE, .030, .004, edge=HARDWARE)
        bowl = A.shrink(surround, .861)
        plate(lambda x, y, d: mask(x, y, .004 + d), bowl, GASKET, .016, .0018, 'rubber')
        optic = [(.040, .329), (.116, .335), (.139, .331), (.150, .312),
                 (.146, .292), (.119, .271), (.073, .272), (.046, .285)]
        plate(lambda x, y, d: mask(x, y, .011 + d), optic, '#852010', .013, .003, 'glass', '#bc3520')
        middle = [(.052, .318), (.078, .323), (.109, .323), (.125, .308),
                  (.121, .290), (.111, .283), (.080, .285), (.058, .297)]
        inner = [(.046, .318), (.055, .298), (.073, .286), (.059, .284), (.048, .291)]
        outer = [(.116, .323), (.136, .321), (.143, .311), (.138, .294), (.124, .286), (.129, .309)]
        for cell, color in [(middle, '#d53815'), (inner, '#9d1d10'), (outer, '#aa2712')]:
            plate(lambda x, y, d: mask(x, y, .013 + d), cell, color, .011, .0015,
                  'optical_red', '#f65226')
        iris = [(.071, .303), (.083, .317), (.103, .317), (.114, .305),
                (.109, .300), (.076, .300)]
        plate(lambda x, y, d: mask(x, y, .016 + d), iris, '#f05b25', .006, .0012,
              'optical_red', '#ff6b31')
        part(('Left' if side > 0 else 'Right') + ' segmented red optical cell')

        cheek = [(.028, .265), (.071, .246), (.130, .240), (.174, .277),
                 (.183, .246), (.170, .185), (.140, .142), (.104, .146),
                 (.063, .199), (.035, .207)]
        plate(lambda x, y, d: mask(x, y, -.003 + d), cheek, DARK_PLUM, .026, .005, edge=PLUM_EDGE)
        bevel = [(.053, .235), (.085, .225), (.134, .222), (.158, .236),
                 (.152, .184), (.135, .159), (.092, .182)]
        plate(lambda x, y, d: mask(x, y, .003 + d), bevel, PLUM, .019, .003, edge=HARDWARE)

        lower = [(.079, .036, .255), (.112, .052, .242), (.148, .092, .217),
                 (.174, .129, .175), (.191, .164, .110), (.197, .184, .024),
                 (.193, .186, -.038)]
        upper = [(.073, .087, .265), (.109, .105, .253), (.130, .138, .230),
                 (.157, .175, .186), (.180, .207, .120), (.188, .226, .028),
                 (.183, .229, -.043)]

        def jaw_row(a, b, rise):
            return [(side * (p[0] + (q[0] - p[0]) * rise + .009 * math.sin(math.pi * rise)),
                     p[1] + (q[1] - p[1]) * rise, p[2] + (q[2] - p[2]) * rise)
                    for p, q in zip(a, b)]

        shell([jaw_row(lower, upper, r) for r in (0, .14, .49, .84, 1)],
              PLUM, (-side * .024, -.004, -.014), mat='helm')
        trace(jaw_row(lower, upper, .83), .002, HARDWARE)
        trace(jaw_row(lower, upper, .10), .0013, HARDWARE)
        part(('Left' if side > 0 else 'Right') + ' bevelled cheek guard and swept jaw beam')

    def intake(x, y, offset=0):
        return face(x, y, .020 + offset)

    intake_outline = [(-.053, .052), (-.045, .102), (-.022, .146), (.022, .146),
                      (.045, .102), (.053, .052), (.028, .034), (-.028, .034)]
    plate(intake, intake_outline, GASKET, .025, .003, 'rubber')
    for y, width in [(.128, .016), (.116, .021), (.104, .023), (.092, .024),
                     (.080, .024), (.068, .023), (.056, .022), (.045, .019)]:
        plate(lambda x, y, d: intake(x, y, .006 + d),
              [(-width, y + .003), (width, y + .003), (width * .92, y - .004),
               (-width * .92, y - .004)], HARDWARE, .009, .0009, 'steel', STEEL)
    for side in (-1, 1):
        trace([intake(side * x, y, .008) for x, y in ((.018, .135), (.031, .106),
               (.035, .076), (.033, .043))], .004, STEEL)

        def port(x, y, d=0):
            return (side * (.087 + x), .053 + y, .272 - x * .43 + d)

        def ellipse(rx, ry, d):
            return [port(rx * math.cos(t * math.tau / 14), ry * math.sin(t * math.tau / 14), d)
                    for t in range(14)]

        rings = [ellipse(.035, .039, -.018), ellipse(.034, .037, .001),
                 ellipse(.026, .029, .008), ellipse(.022, .024, .004)]
        K.solid(rings, [GRAPHITE], mat='steel', smooth=True)
        disk = [(math.cos(t * math.tau / 14) * .022, math.sin(t * math.tau / 14) * .024)
                for t in range(14)]
        plate(lambda x, y, d: port(x, y, .005 + d), disk, GASKET, .010, .001, 'rubber')
        for x in (-.011, 0, .011):
            height = .020 * math.sqrt(1 - (x / .022) ** 2)
            trace([port(x, -height, .007), port(x, height, .007)], .00125, STEEL)
        for y in (-.013, -.006, .001, .008, .015):
            width = .020 * math.sqrt(1 - (y / .024) ** 2)
            trace([port(-width, y, .007), port(width, y, .007)], .00155, HARDWARE)
    part('Twin mesh filters and central eight-vane intake')

    def rear(x, y, d=0):
        lo, hi = 2.50, math.pi
        for _ in range(14):
            theta = (lo + hi) / 2
            top = shroud(theta, 0)[1]
            foot = shroud(theta, 1)[1]
            h = (top - y) / (top - foot)
            a, _, z = shroud(theta, h, .004)
            if a > abs(x):
                lo = theta
            else:
                hi = theta
        return (x, y, z - d - .004)

    plate(rear, [(-.048, .190), (-.033, .206), (.033, .206), (.048, .190),
                 (.037, .136), (.023, .124), (-.023, .124), (-.037, .136)],
          HARDWARE, .023, .003, edge=PLUM_EDGE)
    for y in (.153, .166, .179):
        plate(lambda x, y, d: rear(x, y, .004 + d),
              [(-.022, y), (.022, y), (.019, y - .004), (-.019, y - .004)],
              GASKET, .008, .001, 'rubber')
    part('Inset rear shroud closure')
