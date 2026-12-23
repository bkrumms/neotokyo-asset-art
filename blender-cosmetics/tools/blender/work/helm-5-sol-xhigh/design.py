# Crimson Faceplate (helm/5)
# Main front 331 x 430 px, profile 292 x 336 px, rear 257 x 315 px. The red
# shield is about four-fifths of the height, with the blue chin seat below it.
#       Station         Y    half width   front Z    rear Z
#       rolled crown   .580     .075       +.068      -.126
#       brow           .492     .173       +.238      -.228
#       tall red face  .355     .186       +.262      -.244
#       shield foot    .147     .120       +.260      -.220
#       blue chin      .038     .069       +.212      -.105
# The red dorsal wings enclose a graphite service port and a seated nape latch.
# The lower drawings disagree about the separate ear hardware. Use the silver
# inner hinge and slanted louvers visible in the main front, side and rear.
import math

COVERS = 'head'
CRIMSON = '#ac3550'
PINK_EDGE = '#cb5a6b'
RED_SIDE = '#8d2942'
BLUE = '#34364d'
BLUE_EDGE = '#545970'
SLATE = '#3e414c'
STEEL = '#85828c'
BLACK = '#1a1c25'

SECTIONS = [
    (.022, .092, .179, -.092), (.059, .137, .208, -.119), (.102, .168, .224, -.166),
    (.157, .191, .238, -.213), (.216, .205, .242, -.234), (.272, .212, .234, -.244),
    (.328, .215, .235, -.248), (.382, .212, .232, -.245), (.438, .199, .216, -.235),
    (.487, .179, .178, -.215), (.528, .148, .134, -.183), (.558, .113, .087, -.144),
    (.578, .067, .037, -.099), (.587, .029, -.010, -.063), (.590, .005, -.031, -.044),
]


def sample(y):
    for low, high in zip(SECTIONS, SECTIONS[1:]):
        if y <= high[0]:
            t = max(0, (y - low[0]) / (high[0] - low[0]))
            return tuple(p + (q - p) * t for p, q in zip(low[1:], high[1:]))
    return SECTIONS[-1][1:]


def model(K, A, shell, part, w):
    def plate(f, shape, color, depth=.022, edge=None, material='helm'):
        A.panel(f, shape, color, '', 0, depth, .0038, material, edge)

    def trace(path, radius, color, material='steel'):
        K.sweep(path, radius, color, '', material, segments=6)

    def radial(angle, y, offset=0):
        width, front, back = sample(y)
        x, z = math.sin(angle), math.cos(angle)
        return ((width + offset) * math.copysign(abs(x) ** .87, x), y,
                (front + back) / 2 + ((front - back) / 2 + offset) * math.copysign(abs(z) ** .82, z))

    A.loft([(-.011, .087, .086, 0, -.010), (.022, .108, .108, 0, -.014),
            (.082, .121, .137, 0, -.022)], BLACK, '', 'rubber', n=24)
    rings = [[radial(i * math.tau / 36, y, -.006) for i in range(36)] for y, *_ in SECTIONS]
    K.solid(rings, [BLUE], mat='helm', smooth=True)
    part('Sealed shell and rigid neck mount')

    # Split and bevel the three broad faces on the same curved projection.
    stations = [(.140, .093, .246, .021), (.149, .109, .257, .025), (.169, .132, .263, .041),
                (.204, .153, .264, .057), (.250, .166, .265, .057),
                (.312, .173, .265, .060), (.374, .174, .264, .062),
                (.440, .171, .256, .058), (.488, .168, .231, .053),
                (.525, .155, .190, .047), (.555, .136, .140, .040),
                (.576, .104, .079, .034), (.585, .073, .020, .024),
                (.588, .038, -.029, .016), (.589, .008, -.047, .003)]

    def face(row, u, depth=0):
        y, width, fore, fold = row
        setback = fold * abs(u) ** 2
        return (u * (width + .30 * depth), y + .004 * abs(u) ** 2, fore - setback + depth)

    across = [-1 + i / 10 for i in range(21)]
    shell([[face(row, u, -.014) for u in across] for row in stations], BLACK,
          lambda p: (-p.x * .096, -.005, -.027), mat='rubber')
    for a, b, tint in [(-1, -.688, RED_SIDE), (-.653, .653, CRIMSON), (.688, 1, RED_SIDE)]:
        width = b - a
        columns = [a + width * t for t in (0, .047, .13, .31, .5, .69, .87, .953, 1)]
        shell([[face(row, u, -.003 if i in (0, len(columns) - 1) else .003) for i, u in enumerate(columns)]
               for row in stations], tint, lambda p: (-p.x * .091, -.007, -.020), mat='helm')
    for side in (-1, 1):
        trace([face(row, side * .616, .002) for row in stations[1:-2]], .0021, PINK_EDGE)
        trace([face(row, side * .965, -.005) for row in stations[2:-2]], .0036, RED_SIDE)
    part('Three opaque crimson panels and narrow folded joints')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, fore, back = sample(y)
            center = (fore + back) / 2
            extent = (fore - back) / 2 + .016
            span = min(.996, abs((z - center) / extent))
            return (side * ((width + .013) * (1 - span ** (2 / .82)) ** (.87 / 2) + d), y, z)

        # Narrow red side shoulder at the same levels as the main straight visor.
        trimmed_a = [(.220, .192), (.225, .236), (.215, .295), (.211, .356),
                     (.203, .415), (.181, .467), (.141, .513), (.088, .548),
                     (.031, .566), (-.031, .566), (-.089, .557), (-.139, .531),
                     (-.193, .491), (-.225, .451), (-.238, .399), (-.239, .341)]
        trimmed_b = [(.181, .167), (.173, .211), (.174, .269), (.173, .332),
                     (.153, .385), (.141, .438), (.100, .479), (.056, .517),
                     (.014, .535), (-.025, .536), (-.075, .527), (-.122, .504),
                     (-.171, .463), (-.199, .430), (-.214, .389), (-.214, .351)]
        shell([[flank(z + (a - z) * h, y + (b - y) * h, d)
                for (z, y), (a, b) in zip(trimmed_a, trimmed_b)]
               for h, d in ((0, .007), (.14, .012), (.60, .013), (.92, .008), (1, .004))],
              RED_SIDE, (-side * .018, -.005, 0), mat='helm')
        plate(flank, [(.114, .392), (.079, .453), (.020, .483), (-.055, .487),
                      (-.119, .462), (-.152, .422), (-.144, .385), (-.062, .377),
                      (.027, .384)], BLUE, .027, BLUE_EDGE)
        plate(flank, [(-.177, .347), (-.194, .360), (-.220, .337), (-.224, .289),
                      (-.208, .266), (-.181, .293)], SLATE, .020, BLUE_EDGE)

        low = [(.047, .030, .198), (.089, .036, .187), (.129, .052, .169),
               (.164, .074, .137), (.185, .098, .091), (.199, .122, .024),
               (.211, .147, -.041), (.204, .170, -.098), (.183, .189, -.145)]
        high = [(.050, .139, .255), (.101, .144, .247), (.143, .162, .222),
                (.173, .192, .184), (.199, .228, .127), (.218, .260, .057),
                (.227, .291, -.012), (.218, .317, -.073), (.199, .322, -.122)]

        def jaw(t, offset=0):
            return [(side * (x + (a - x) * t + offset), y + (b - y) * t, z + (c - z) * t)
                    for (x, y, z), (a, b, c) in zip(low, high)]
        shell([jaw(t, d) for t, d in ((0, -.002), (.08, .004), (.42, .006), (.88, .004), (1, 0))],
              BLUE, lambda p: (-p.x * .099, -.005, -p.z * .081), mat='helm')
        trace(jaw(.88, .005), .0021, BLUE_EDGE)
        plate(lambda z, y, d: flank(z, y, .013 + d),
              [(.067, .315), (.082, .362), (.039, .402), (-.070, .403),
               (-.119, .377), (-.119, .321), (-.073, .291), (-.003, .271)],
              BLUE, .027, BLUE_EDGE)
        plate(lambda z, y, d: flank(z, y, .020 + d),
              [(.058, .332), (.042, .372), (.009, .388), (-.012, .365),
               (-.012, .328), (.015, .308)], STEEL, .022, '#ada9ac')
        plate(flank, [(-.073, .207), (-.065, .262), (-.096, .300), (-.142, .331),
                      (-.191, .309), (-.195, .250), (-.154, .211)], BLACK, .020, SLATE)
        for i in range(4):
            z, y = -.100 - i * .024, .231 + i * .016
            plate(lambda z, y, d: flank(z, y, .010 + d),
                  [(z - .008, y - .014), (z + .008, y - .007), (z - .012, y + .023),
                   (z - .028, y + .015)], STEEL, .010, SLATE)
        part(('Left' if side > 0 else 'Right') + ' blue jaw rail, hinge and slanted vents')

    def chin(x, y, d=0):
        return (x, y, .221 - .032 * (abs(x) / .089) ** 1.6 + .20 * (y - .07) + d)

    plate(chin, [(-.096, .121), (-.057, .143), (.057, .143), (.096, .121),
                 (.079, .060), (.048, .031), (-.048, .031), (-.079, .060)], BLUE, .035, BLUE_EDGE)
    part('Angular blue chin closure')

    def rear(x, y, offset=0):
        width, fore, back = sample(y)
        shape = max(.002, 1 - (abs(x) / (width + .008)) ** (2 / .87)) ** (.82 / 2)
        return (x, y, (fore + back) / 2 - ((fore - back) / 2 + .014) * shape - offset)

    for a, b, tint in [(-1, -.589, RED_SIDE), (-.551, .551, CRIMSON), (.589, 1, RED_SIDE)]:
        xs = [a + (b - a) * t for t in (0, .08, .26, .50, .74, .92, 1)]
        rows = []
        for y, width in ((.246, .122), (.270, .136), (.314, .139), (.370, .139),
                         (.438, .134), (.498, .116), (.539, .096), (.571, .063), (.586, .035)):
            rows.append([rear(x * width, y, .004 + .005 * (1 - abs(x))) for x in xs])
        shell(rows, tint, (0, -.008, .018), mat='helm')
    latch = [(-.111, .241), (-.081, .282), (.081, .282), (.111, .241),
             (.101, .170), (.058, .113), (-.058, .113), (-.101, .170)]
    plate(rear, latch, BLUE, .029, BLUE_EDGE)
    plate(lambda x, y, d: rear(x, y, .008 + d), A.shrink(latch, .65), SLATE, .020, BLUE_EDGE)
    plate(lambda x, y, d: rear(x, y, .010 + d), A.rect(0, .175, .046, .013), BLACK, .012)
    for side in (-1, 1):
        trace([rear(side * x, y, .007) for x, y in ((0, .129), (.062, .126), (.102, .117),
               (.141, .128), (.161, .164), (.165, .195))], .0071, BLACK)
    part('Crimson nape plates and reinforced rear latch')
