# Orbit Pilot Helm (helm/37)
# The front sheet view is 232 x 297 px, profile 283 x 289 px, rear 248 x
# 287 px. Side service lamps are 25 x 62 px and the rear has three strips.
#       Station       Y    half width   front Z    rear Z
#       ribbed crown .595    .072        +.047      -.120
#       eye sockets  .355    .224        +.270      -.251
#       side vents   .171    .219        +.249      -.246
#       silver chin  .041    .080        +.228      -.139
# Keep the source's near-black optics, blue petrol face rails and tall pale
# service panels. The sheets define the rear vent, ribs and side padding.
import math

COVERS = 'head'

VIOLET = '#594d76'
VIOLET_EDGE = '#827097'
DEEP = '#493f64'
BLUE = '#2f5968'
BLUE_EDGE = '#60828d'
STEEL = '#858c94'
EDGE = '#b0b1b4'
GUN = '#39454e'
BLACK = '#1a2028'

S = [
    (.023, .092, .157, -.114), (.058, .131, .198, -.154),
    (.104, .166, .222, -.188), (.157, .193, .230, -.216),
    (.213, .213, .224, -.244), (.269, .225, .221, -.252),
    (.323, .228, .222, -.258), (.379, .221, .212, -.254),
    (.436, .204, .194, -.238), (.482, .180, .163, -.216),
    (.524, .150, .120, -.181), (.556, .114, .072, -.139),
    (.578, .067, .025, -.101), (.587, .031, -.008, -.062), (.590, .007, -.034, -.046),
]


def section(y):
    for a, b in zip(S, S[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return S[-1][1:]


def model(K, A, shell, part, w):
    K.R.MATERIALS['pilot_lamp'] = (.28, .05, '#c6c1ef', .70)

    def plate(f, points, tint, dep=.022, edge=None, mat='helm'):
        A.panel(f, points, tint, '', 0, dep, .0038, mat, edge)

    def trace(points, radius, tint, mat='steel'):
        K.sweep(points, radius, tint, '', mat, segments=6)

    def tile(mapping, stations, tint, thickness, mat='helm'):
        shell([[mapping(u * width, y, offset) for u in (-1, -.79, -.43, 0, .43, .79, 1)]
               for y, width, offset in stations], tint, (0, 0, thickness), mat=mat)

    def radial(a, y, d=0):
        w, front, back = section(y)
        s, c = math.sin(a), math.cos(a)
        return ((w + d) * math.copysign(abs(s) ** .82, s), y,
                (front + back) / 2 + ((front - back) / 2 + d) * math.copysign(abs(c) ** .80, c))

    def inward(p):
        return (-p.x * .081, -.006, -(p.z + .027) * .080)

    K.solid([[radial(math.tau * i / 36, y, -.005) for i in range(36)] for y, *_ in S],
            [BLACK], mat='rubber', smooth=True)
    A.loft([(-.014, .084, .083, 0, -.014), (.023, .103, .106, 0, -.021),
            (.085, .124, .131, 0, -.028)], BLACK, '', 'rubber', n=24)
    part('Closed pilot hood and head socket')

    def crown(a, h, d=0):
        y = .389 + .028 * math.sin(a) ** 2 - .190 * (1 - math.cos(a)) / 2
        return radial(a, y + (.590 - y) * h, .015 + .026 * max(0, math.cos(a)) * (1 - h) + d)

    for side in (-1, 1):
        for a, b, tint in ((0, .509, VIOLET), (.522, 1.13, VIOLET), (1.146, 1.74, DEEP),
                            (1.762, 2.431, VIOLET), (2.45, math.pi, DEEP)):
            angles = [side * (a + (b - a) * i / 9) for i in range(10)]
            shell([[crown(a, h, -.0038 if h in (0, 1) else 0) for a in angles]
                   for h in (0, .059, .24, .45, .67, .83, .96, 1)], tint, inward, mat='helm')
    part('Purple armored crown with recessed longitudinal joints')

    def track(x, y, sign, d=0):
        w, fore, back = section(y)
        q = min(.996, abs(x) / (w + .014))
        return (x, y, (fore + back) / 2 + sign * ((fore - back) / 2 + .022)
                * (1 - q ** (2 / .82)) ** .40 + d * sign)

    rows = [(y, 1) for y in (.410, .440, .470, .496, .527, .555, .575, .589)]
    rows += [(y, -1) for y in (.575, .555, .527, .496, .470, .440, .407, .372)]
    shell([[track(x * min(.044, section(y)[0] * .73), y, sign, .009) for x in (-1, -.78, 0, .78, 1)]
           for y, sign in rows], DEEP, inward, mat='helm')
    for y, sign in rows[1:-1:2]:
        width = min(.038, section(y)[0] * .65)
        shell([[track(x, h, sign, .013) for x in (-width, -width * .81, 0, width * .81, width)]
               for h in (y - .006, y, y + .009)], VIOLET, (0, -.007, -.007 * sign), mat='helm')
    part('Ribbed center track and nape continuation')

    def face(x, y, d=0):
        width, f, b = section(y)
        v = min(.996, abs(x) / (width + .019))
        return (x, y, (f + b) / 2 + ((f - b) / 2 + .027) * (1 - v ** (2 / .82)) ** .40 + d)

    mask = [(-.203, .341), (-.176, .385), (-.128, .367), (-.056, .327),
            (.056, .327), (.128, .367), (.176, .385), (.203, .341),
            (.192, .260), (.160, .227), (.125, .213), (.099, .174),
            (.057, .122), (-.057, .122), (-.099, .174), (-.125, .213),
            (-.160, .227), (-.192, .260)]
    plate(face, mask, BLUE, .036, BLUE_EDGE)
    for side in (-1, 1):
        def eye(x, y, d=0):
            return face(side * x, y, .012 + d)

        outline = [(.061, .305), (.127, .345), (.169, .341), (.179, .320), (.162, .284),
                   (.114, .266), (.074, .273)]
        plate(eye, outline, GUN, .022, BLUE_EDGE)
        plate(lambda x, y, d: eye(x, y, .004 + d), A.shrink(outline, .77), '#181c23',
              .015, '#303c43', 'glass')
    tile(face, ((.041, .041, .006), (.072, .064, .010), (.104, .068, .010),
                (.136, .071, .010), (.153, .046, .006)), STEEL, -.040, 'steel')
    tile(face, ((.054, .037, .012), (.076, .049, .014), (.103, .052, .014),
                (.128, .055, .014), (.139, .038, .012)), BLACK, -.012)
    for y in (.060, .076, .092, .108, .123):
        tile(face, [(h, .037, .018) for h in (y - .003, y, y + .003)], STEEL, -.010, 'steel')
    part('Petrol face mask, dark paired optics and silver chin intake')

    def lamp(mapping, x, y, width, height):
        outline = [(x - width, y - height + .009), (x - width, y + height - .009),
                   (x - width * .70, y + height), (x + width * .70, y + height),
                   (x + width, y + height - .009), (x + width, y - height + .009),
                   (x + width * .70, y - height), (x - width * .70, y - height)]
        plate(mapping, outline, GUN, .020, VIOLET_EDGE)
        plate(lambda x, y, d: mapping(x, y, .006 + d), A.shrink(outline, .83),
              '#c7c2e4', .012, '#eeecf6', 'pilot_lamp')

    for side in (-1, 1):
        def flank(z, y, d=0):
            w, fore, back = section(y)
            mid, ext = (fore + back) / 2, (fore - back) / 2 + .014
            q = min(.997, abs((z - mid) / ext))
            return (side * ((w + .017) * (1 - q ** (2 / .80)) ** (.82 / 2) + d), y, z)

        plate(flank, [(.139, .242), (.119, .358), (.058, .426), (-.042, .449),
                      (-.164, .422), (-.225, .358), (-.227, .222), (-.178, .153),
                      (-.064, .130), (.067, .155), (.115, .190)], VIOLET, .034, VIOLET_EDGE)
        trace([flank(z, y, .010) for z, y in ((.124, .248), (.104, .354), (.050, .414),
               (-.042, .437), (-.150, .412), (-.208, .352), (-.215, .250), (-.185, .188))], .0070, STEEL)
        for z, y in ((.036, .311), (-.055, .306)):
            lamp(lambda x, h, d: flank(x, h, .009 + d), z, y, .025, .055)
        shell([[flank(-.047 + u * width, y, d) for u in (-1, -.80, -.44, 0, .44, .80, 1)]
               for y, width, d in ((.118, .032, .006), (.138, .057, .011),
                                   (.155, .069, .011), (.174, .056, .011), (.200, .035, .006))],
              STEEL, (-side * .024, 0, 0), mat='steel')
        for i in range(4):
            y = .133 + i * .014
            shell([[flank(-.047 + u * .033, h, .017) for u in (-1, -.76, -.41, 0, .41, .76, 1)]
                   for h in (y - .004, y, y + .004)],
                  BLUE, (-side * .012, 0, 0), mat='steel')
        part(('Left' if side > 0 else 'Right') + ' paired white service panels and blue air register')

    def rear(x, y, d=0):
        width, f, b = section(y)
        q = min(.996, abs(x) / (width + .011))
        return (x, y, (f + b) / 2 - ((f - b) / 2 + .015) * (1 - q ** (2 / .82)) ** .40 - d)

    for x, y, width, height in ((-.115, .303, .025, .056), (0, .311, .033, .076),
                                (.115, .303, .025, .056)):
        lamp(rear, x, y, width, height)
    tile(rear, ((.093, .040, -.003), (.114, .065, 0), (.148, .072, 0),
                (.182, .079, 0), (.203, .053, -.003)), STEEL, .028, 'steel')
    for y in (.121, .138, .155, .172):
        tile(rear, [(h, .044, .005) for h in (y - .004, y, y + .004)], BLACK, .010, 'steel')
    part('Three rear service lamps and exhaust grille')
