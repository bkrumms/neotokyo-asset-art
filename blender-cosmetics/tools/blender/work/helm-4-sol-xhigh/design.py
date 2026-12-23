# Sea Glass Faceplate (helm/4)
# The sheet presents a three-quarter front (about 450 x 488 px) and the rear
# (353 x 425 px). The front is inferred symmetrically from the source's white
# reflections, the broad squared green glass and the visible right frame.
#      Station           Y    half width   front Z    rear Z
#      armored crown    .582    .059        +.037      -.127
#      rolling brow     .492    .218        +.266      -.240
#      tall optics      .353    .231        +.285      -.269
#      faceplate foot   .237    .239        +.279      -.273
#      cheeks           .157    .217        +.250      -.231
#      chin clip        .039    .081        +.210      -.128
# The rear shell joins a charcoal U-frame with central lower bridge. Anchors
# are the thick mint faceplate, swept petrol jaw rails and small purple latch.
import math

COVERS = 'head'

DARK = '#20262e'
BLACK = '#151a21'
SLATE = '#414850'
SLATE_EDGE = '#666b73'
PETROL = '#2c4651'
PETROL_EDGE = '#4c6670'
PURPLE = '#423c58'
PURPLE_EDGE = '#625a73'
SILVER = '#81878b'
GREEN = '#5d8c87'
GREEN_EDGE = '#9cbfb4'

STATIONS = [
    (.022, .102, .155, -.089), (.052, .136, .211, -.134),
    (.094, .168, .230, -.173), (.145, .196, .233, -.216),
    (.203, .218, .224, -.249), (.257, .231, .219, -.269),
    (.319, .235, .217, -.274), (.379, .229, .224, -.270),
    (.437, .222, .223, -.258), (.490, .197, .193, -.233),
    (.531, .160, .142, -.202), (.559, .118, .082, -.167),
    (.580, .070, .025, -.124), (.589, .008, -.043, -.056),
]


def station(y):
    for a, b in zip(STATIONS, STATIONS[1:]):
        if y <= b[0]:
            ratio = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * ratio for p, q in zip(a[1:], b[1:]))
    return STATIONS[-1][1:]


def pow_sign(x, p):
    return math.copysign(abs(x) ** p, x)


def model(K, A, shell, part, w):
    def plate(f, points, color, thickness=.018, edge=None, material='helm'):
        A.panel(f, points, color, '', 0, thickness, .0034, material, edge)

    def trace(path, radius, color, material='steel'):
        K.sweep(path, radius, color, '', material, segments=6)

    def tile(f, outline, color, edge):
        center = tuple(sum(p[i] for p in outline) / len(outline) for i in range(2))
        n = len(outline)
        rings = [(1, -.022), (1, -.004), (.92, .003), (.58, .003), (.23, .003)]
        vertices = [f(*(p + (q - p) * r for p, q in zip(center, point)), d)
                    for r, d in rings for point in outline]
        vertices.append(f(*center, .003))
        faces, colors = [list(range(n))], [color]
        for i in range(len(rings) - 1):
            a = i * n
            b = (i + 1) * n
            for j in range(n):
                k = (j + 1) % n
                faces.append([a + j, a + k, b + k, b + j])
                colors.append(edge if i == 1 else color)
        a = (len(rings) - 1) * n
        for j in range(n):
            faces.append([a + j, a + (j + 1) % n, len(vertices) - 1])
            colors.append(color)
        K.R.closed_solid(vertices, faces, colors, 'helm', '', smooth=True)

    def radial(angle, y, d=0):
        width, front, back = station(y)
        return ((width + d) * pow_sign(math.sin(angle), .83), y,
                (front + back) / 2 + ((front - back) / 2 + d) * pow_sign(math.cos(angle), .81))

    rings = [[radial(i * math.tau / 36, y, -.004) for i in range(36)] for y, *_ in STATIONS]
    K.solid(rings, [DARK], mat='rubber', smooth=True)
    A.loft([(-.015, .084, .080, 0, -.013), (.021, .102, .106, 0, -.015),
            (.080, .119, .118, 0, -.024)], DARK, '', 'rubber', n=24)
    part('Closed graphite pressure shell')

    for side in (-1, 1):
        for start, end, low, color in ((.68, 1.21, .467, SLATE), (1.227, 1.80, .444, SLATE),
                                       (1.816, 2.37, .476, '#49535c'), (2.39, math.pi, .544, SLATE)):
            arc = [side * (start + (end - start) * i / 8) for i in range(9)]
            shell([[radial(a, low + (.589 - low) * t, .013 - .006 * t) for a in arc]
                   for t in (0, .05, .22, .43, .64, .83, .95, 1)], color,
                  lambda p: (-p.x * .068, -.005, -(p.z + .04) * .067), mat='helm')
    part('Segmented slate cranial roof')

    # A blunt rectangular surface changes planes only at the true edge bevels.
    face_rows = [
        (.230, .158, .263, .215), (.242, .170, .277, .211),
        (.270, .176, .282, .207), (.320, .179, .286, .210),
        (.385, .183, .287, .216), (.442, .188, .281, .227),
        (.482, .186, .268, .224), (.516, .176, .230, .186),
        (.546, .159, .174, .148), (.571, .124, .106, .088),
        (.582, .078, .032, .019), (.578, .043, -.034, -.038),
    ]
    cols = (-1, -.961, -.895, -.73, -.47, 0, .47, .73, .895, .961, 1)

    def face(u, row, d=0):
        y, width, nose, corner = row
        return (u * (width + .46 * d), y + .52 * d * max(0, (y - .47) / .11),
                nose + (corner - nose) * abs(u) ** 3.1 + d)

    shell([[face(u, row, -.011) for u in cols] for row in face_rows],
          BLACK, (0, -.005, -.023), mat='rubber')
    shell([[face(u, row) for u in cols] for row in face_rows[1:-1]],
          GREEN, (0, -.005, -.018), mat='glass', smooth=False)
    for side in (-1, 1):
        shell([[face(side * u, row, .0019) for u in (.76, .790, .826)]
               for row in face_rows[2:-2]], '#88a8a0', (0, 0, -.006), mat='glass', smooth=False)
        trace([face(side * .905, row, .002) for row in face_rows[2:-2]], .0023, GREEN_EDGE, 'glass')
        trace([face(side * .997, row, -.004) for row in face_rows], .008, PETROL)
    shell([[face(u, row, d) for u in cols] for row, d in
           ((face_rows[0], -.005), (face_rows[0], .009), (face_rows[1], .008))],
          '#527772', (0, -.012, -.012), mat='helm', smooth=False)
    trace([face(u, face_rows[1], .008) for u in cols], .0022, GREEN_EDGE)
    part('Blunt rectangular sea-glass faceplate and inset kick bar')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, fore, back = station(y)
            center = (fore + back) / 2
            extent = (fore - back) / 2 + .018
            alpha = min(.997, abs((z - center) / extent))
            return (side * ((width + .012) * (1 - alpha ** (2 / .81)) ** (.83 / 2) + d), y, z)

        tile(flank, [(.194, .284), (.211, .365), (.202, .434), (.159, .483),
                     (.072, .504), (.016, .468), (.035, .405), (.051, .324),
                     (.057, .273), (.104, .218), (.155, .221)], PURPLE, PURPLE_EDGE)
        tile(lambda z, y, d: flank(z, y, .008 + d),
             [(.128, .269), (.147, .328), (.138, .413), (.098, .463), (.053, .485),
              (.029, .458), (.043, .405), (.060, .352), (.068, .280), (.092, .244)],
             PETROL, PETROL_EDGE)

        bottom = [(.056, .031, .197), (.091, .035, .190), (.133, .050, .167),
                  (.162, .069, .133), (.186, .091, .087), (.207, .119, .027),
                  (.215, .156, -.044), (.211, .193, -.103), (.196, .217, -.152)]
        top = [(.058, .108, .215), (.102, .114, .205), (.149, .129, .181),
               (.184, .150, .143), (.207, .178, .099), (.225, .213, .044),
               (.239, .252, -.024), (.234, .290, -.086), (.213, .313, -.137)]

        def rail(t, d=0):
            return [(side * (x + (a - x) * t + d), y + (b - y) * t, z + (c - z) * t)
                    for (x, y, z), (a, b, c) in zip(bottom, top)]

        shell([rail(t, d) for t, d in ((0, -.003), (.08, .003), (.45, .005), (.91, .004), (1, -.001))],
              PETROL, lambda p: (-p.x * .098, .001, -p.z * .090), mat='helm')
        trace(rail(.88, .005), .0023, PETROL_EDGE)

        tile(lambda z, y, d: flank(z, y, .010 + d),
             [(.049, .259), (.087, .314), (.062, .389), (.013, .420), (-.081, .426),
              (-.132, .389), (-.134, .331), (-.089, .296), (-.048, .274)], PETROL, PETROL_EDGE)
        plate(lambda z, y, d: flank(z, y, .019 + d),
              [(.031, .317), (.064, .347), (.051, .385), (.023, .397),
               (-.007, .379), (-.022, .338), (.006, .311)], SILVER, .024, SLATE_EDGE)
        tile(lambda z, y, d: flank(z, y, .007 + d),
             [(-.080, .211), (-.067, .264), (-.102, .303), (-.160, .324),
              (-.209, .303), (-.197, .235), (-.157, .196)], BLACK, SLATE)
        for i in range(5):
            z, y = -.097 - i * .018, .241 + i * .012
            plate(lambda z, y, d: flank(z, y, .016 + d),
                  [(z - .010, y - .020), (z + .004, y - .015),
                   (z - .014, y + .021), (z - .029, y + .015)], SILVER, .012, SLATE_EDGE)
        part(('Left' if side > 0 else 'Right') + ' petrol restraint, hinge and diagonal vents')

    def front(x, y, d=0):
        return (x, y, .247 - .041 * (abs(x) / .131) ** 1.7 - .035 * (.170 - y) + d)

    plate(front, [(-.126, .177), (-.083, .217), (.083, .217), (.126, .177),
                  (.099, .119), (.068, .086), (-.068, .086), (-.099, .119)], SLATE, .035, SLATE_EDGE)
    for y, scale in ((.175, 1), (.143, .87)):
        points = [(-.072, -.009), (-.040, .014), (.040, .014), (.072, -.009),
                  (.061, -.019), (.034, .001), (-.034, .001), (-.061, -.019)]
        plate(lambda x, h, d: front(x, h, .009 + d), [(x * scale, h + y) for x, h in points],
              SILVER, .015, SLATE_EDGE)
    clip = [(-.032, .126), (.032, .126), (.059, .089), (.062, .047), (.044, .028),
            (-.044, .028), (-.062, .047), (-.059, .089)]
    plate(lambda x, y, d: front(x, y, .015 + d), clip, PURPLE, .028, PURPLE_EDGE)
    part('Recessed chevron breath ports and violet chin latch')

    def rear(x, y, d=0):
        width, fore, back = station(y)
        shape = max(.003, 1 - (abs(x) / (width + .011)) ** (2 / .83)) ** (.81 / 2)
        return (x, y, (fore + back) / 2 - (((fore - back) / 2 + .011) * shape) - d)

    for side in (-1, 1):
        def half(x, y, d=0):
            return rear(side * x, y, d)

        tile(half, [(.054, .530), (.097, .525), (.151, .483), (.183, .431),
                    (.178, .339), (.121, .311), (.071, .334)], SLATE, SLATE_EDGE)
        tile(half, [(.070, .323), (.126, .303), (.177, .327), (.187, .252),
                    (.156, .181), (.098, .149), (.065, .183)], SLATE, SLATE_EDGE)
    tile(rear, [(-.052, .533), (.052, .533), (.067, .351), (.052, .319), (-.052, .319),
                (-.067, .351)], SLATE, SLATE_EDGE)
    tile(lambda x, y, d: rear(x, y, .008 + d),
         [(-.051, .338), (.051, .338), (.065, .302), (.054, .211), (.035, .190),
          (-.035, .190), (-.054, .211), (-.065, .302)], PETROL, PETROL_EDGE)
    plate(lambda x, y, d: rear(x, y, .011 + d), A.rect(0, .309, .053, .009), BLACK, .009)
    tile(rear, [(-.146, .145), (-.114, .174), (-.061, .171), (.061, .171),
                (.114, .174), (.146, .145), (.137, .111), (.087, .078),
                (.040, .061), (-.040, .061), (-.087, .078), (-.137, .111)], DARK, SLATE)
    for side in (-1, 1):
        trace([rear(x * side, y, .008) for x, y in ((0, .154), (.056, .155), (.097, .152),
               (.128, .130), (.122, .103), (.078, .078), (.036, .065))], .0038, SLATE)
    part('Rear interlocking armor tiles and lower harness')
