# Bronze Slit Helm (helm/3)
# Front 254 x 324 px from pad crown to restraint buckle. Profile 297 x 323 px.
# The hard lavender brow assembly spans 196 px across the front and wraps 132 px
# back to its joints in profile. The center of the rear crown remains bronze.
#     Landmark          Y      half width   front Z   rear Z
#     padded crown     .589       .060       +.050     -.086
#     brow             .407       .212       +.282     -.218
#     visor center     .327       .228       +.298     -.237
#     lower visor      .241       .216       +.262     -.230
#     jaw sweep        .146       .178       +.224     -.175
#     chin buckle      .033       .055       +.220     -.090
# The rear hardware curves underneath into a black U-channel and seated buckle.
# The center hero view extends the armor down over the shoulders. Keep that
# lower construction compact at the head socket, as in the four orthographic views.
import math

COVERS = 'head'

BRONZE = '#8a7257'
BRONZE_LIT = '#a18667'
CORD = '#584635'
THREAD = '#b0987b'
NAVY = '#2d3140'
NAVY_SHADE = '#222732'
NAVY_EDGE = '#4e5463'
GRAPHITE = '#36383f'
STEEL = '#606266'
STEEL_EDGE = '#858585'
RUBBER = '#202123'
BLACK = '#131518'
VIOLET = '#5d527c'
VIOLET_EDGE = '#8e81a7'

SECTIONS = [
    (.026, .073, .174, -.075), (.058, .111, .206, -.117),
    (.098, .142, .218, -.155), (.147, .178, .222, -.199),
    (.201, .198, .215, -.217), (.258, .208, .209, -.225),
    (.314, .211, .207, -.229), (.369, .210, .199, -.228),
    (.417, .202, .185, -.217), (.463, .191, .164, -.196),
    (.504, .174, .136, -.170), (.539, .149, .105, -.143),
    (.567, .116, .072, -.110), (.584, .081, .042, -.081),
    (.594, .042, .009, -.048), (.597, .006, -.017, -.023),
]


def section(y):
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return SECTIONS[-1][1:]


def signed_power(x, p):
    return math.copysign(abs(x) ** p, x)


def model(K, A, shell, part, w):
    def plate(f, points, color, depth=.020, lip=.003, material='helm', edge=None):
        A.panel(f, points, color, '', 0, depth, lip, material, edge)

    def trace(points, radius, color, material='steel'):
        K.sweep(points, radius, color, '', material, segments=6)

    def curved_plate(f, outline, color, edge, material='helm'):
        center = tuple(sum(point[i] for point in outline) / len(outline) for i in range(2))
        n = len(outline)
        rings = [(1, -.023), (1, -.004), (.91, .002), (.63, .003), (.28, .003)]
        vertices = [f(*(c + (x - c) * scale for c, x in zip(center, p)), d)
                    for scale, d in rings for p in outline]
        vertices.append(f(*center, .003))
        faces, colors = [list(range(n))], [color]
        for i in range(len(rings) - 1):
            first, last = i * n, (i + 1) * n
            for j in range(n):
                k = (j + 1) % n
                faces.append([first + j, first + k, last + k, last + j])
                colors.append(edge if i == 1 else color)
        last = (len(rings) - 1) * n
        for j in range(n):
            faces.append([last + j, last + (j + 1) % n, len(vertices) - 1])
            colors.append(color)
        K.R.closed_solid(vertices, faces, colors, material, '', smooth=True)

    def side_point(u, y, offset=0, direction=1):
        width, front, back = section(y)
        center = (front + back) / 2
        depth = (front - back) / 2
        curve = max(0, 1 - abs(u) ** (2 / .81)) ** (.81 / 2)
        return (u * (width + .55 * offset), y, center + direction * (depth + offset) * curve)

    base = [[side_point(signed_power(math.sin(t * math.tau / 36), .81), y, -.005,
                        1 if math.cos(t * math.tau / 36) > 0 else -1)
             for t in range(36)] for y, *_ in SECTIONS]
    K.solid(base, [RUBBER], mat='rubber', smooth=True)
    A.loft([(-.013, .085, .086, 0, -.012), (.028, .101, .108, 0, -.012),
            (.087, .116, .132, 0, -.019)], RUBBER, '', 'rubber', n=24)
    part('Pressure liner and neck socket')

    quilt_rows = [(y, 1) for y in (.395, .413, .437, .460, .484, .503, .521, .539,
                                  .554, .567, .578, .585, .591, .597)]
    quilt_rows += [(y, -1) for y, _ in quilt_rows[-2::-1]]
    quilt_rows += [(y, -1) for y in (.374, .349, .319, .290, .258, .234)]

    def quilt(u, y, direction, offset):
        # Small compression wrinkles gather at the seams and settle into the center.
        gather = math.sin(y * 215 + direction) * math.sin(y * 74) * .0027
        if direction < 0:
            y += max(0, (.40 - y) / .166) * .073 * abs(u) ** 2.8
        return side_point(u, y, offset + gather, direction)

    bands = [(-.455, .455, BRONZE_LIT), (-.765, -.47, BRONZE), (.47, .765, BRONZE),
             (-1, -.785, BRONZE), (.785, 1, BRONZE)]
    for start, end, color in bands:
        rows = []
        for y, direction in quilt_rows:
            rows.append([quilt(start + (end - start) * t, y, direction, 0.006 + rise)
                         for t, rise in ((0, .003), (.08, .010), (.21, .016), (.47, .018),
                                         (.70, .016), (.90, .010), (1, .003))])
        shell(rows, color, lambda p: (-p.x * .08, -.005, -(p.z + .019) * .08), mat='leather')
    for side in (-1, 1):
        trace([side_point(side, y, .016) for y in (.399, .422, .456, .487, .514,
               .538, .558, .575, .586, .594)], .0027, CORD, 'leather')
    for u in (-.775, -.463, .463, .775):
        trace([quilt(u, y, direction, .010) for y, direction in quilt_rows], .002, CORD, 'leather')
        stitched = [quilt(u * 1.026, y, direction, .015) for y, direction in quilt_rows]
        for a, b in zip(stitched[::2], stitched[1::2]):
            trace([K.mix(a, b, .24), K.mix(a, b, .55)], .00085, THREAD, 'leather')
    part('Five padded bronze crown gores and sewn seams')

    def front(x, y, d=0):
        width, *_ = section(y)
        return side_point(x / width, y, .010 + d)

    for outline, color in [([(-.060, .263), (.059, .263), (.082, .139), (.059, .095),
                             (0, .087), (-.061, .094), (-.083, .146)], BRONZE_LIT),
                           ([(.063, .263), (.144, .255), (.171, .204), (.156, .152),
                             (.094, .112), (.083, .148)], BRONZE),
                           ([(-.063, .263), (-.144, .255), (-.171, .204), (-.156, .152),
                             (-.094, .112), (-.083, .148)], BRONZE)]:
        curved_plate(front, outline, color, THREAD, 'leather')
    for side in (-1, 1):
        trace([front(side * x, y, .002) for x, y in ((.062, .257), (.067, .216),
               (.082, .163), (.086, .134), (.070, .102))], .0018, CORD, 'leather')
    part('Seamed bronze lower-face padding')

    # Half of the visor, from the flattened center to the return at the temple pin.
    visor = [
        ((0, .238, .262), (0, .405, .274)), ((.050, .238, .263), (.050, .405, .274)),
        ((.104, .240, .260), (.104, .405, .270)), ((.137, .243, .251), (.139, .404, .264)),
        ((.157, .258, .239), (.159, .396, .250)), ((.178, .276, .219), (.179, .393, .227)),
        ((.189, .291, .188), (.192, .390, .186)), ((.194, .298, .157), (.196, .386, .157)),
        ((.197, .296, .143), (.198, .382, .142)),
    ]
    visor = [tuple((-x, y, z) for x, y, z in pair) for pair in visor[:0:-1]] + visor

    def optical(i, h, d=0):
        low, high = visor[i]
        x, y, z = (a + (b - a) * h for a, b in zip(low, high))
        bulge = .019 * math.sin(math.pi * h)
        return (x + d * x * 1.4, y, z + bulge + d * (1 - abs(x) * 3.3))

    all_cols = list(range(len(visor)))
    shell([[optical(i, t, -.010) for i in all_cols] for t in (-.013, .24, .49, .80, 1.012)],
          BLACK, (0, 0, -.027), mat='rubber')
    for bottom, top, color in ((.026, .245, '#514667'), (.280, .711, VIOLET),
                               (.747, .999, '#665982')):
        levels = [(bottom, -.001), (bottom + .050, .004),
                  (top - .051, .004), (top, -.001)]
        shell([[optical(i, t, d) for i in all_cols] for t, d in levels], color,
              lambda p: (-p.x * .028, 0, -.016), mat='helm', smooth=False)
        trace([optical(i, top - .048, .0044) for i in all_cols[1:-1]], .0018, VIOLET_EDGE)
    for i in (4, 12):
        trace([optical(i, t, .006) for t in (.32, .40, .58, .68)], .0013, VIOLET_EDGE)
    part('Stacked violet slit shield and fitted brow gasket')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, fore, back = section(y)
            middle = (fore + back) / 2
            extent = (fore - back) / 2 + .021
            alpha = min(.997, abs((z - middle) / extent))
            support = (width + .009) * (1 - alpha ** (2 / .81)) ** (.81 / 2)
            return (side * (support + .011 + d), y, z)

        curved_plate(flank, [(.118, .396), (.112, .438), (.040, .463), (-.091, .469),
                      (-.151, .442), (-.174, .397), (-.119, .367), (.066, .375)],
              STEEL, STEEL_EDGE)
        curved_plate(lambda z, y, d: flank(z, y, .009 + d),
              [(.100, .385), (.065, .422), (-.113, .422), (-.175, .397), (-.170, .342),
               (-.125, .311), (-.057, .298), (.013, .328), (.078, .339)],
              NAVY, NAVY_EDGE)
        plate(lambda z, y, d: flank(z, y, .010 + d),
              [(.115, .394), (.082, .405), (.058, .381), (.066, .346), (.097, .316),
               (.121, .337)], STEEL, .022, .004, edge=STEEL_EDGE)

        # The lower rail turns around the face from the chin latch to the side inlet.
        lower = [(.048, .045, .207), (.086, .052, .199), (.131, .071, .180),
                 (.162, .088, .144), (.185, .106, .091), (.201, .124, .022),
                 (.205, .142, -.039), (.195, .159, -.097), (.181, .175, -.144),
                 (.140, .194, -.189)]
        top = [(.049, .106, .223), (.086, .112, .216), (.131, .133, .194),
               (.168, .164, .148), (.196, .187, .098), (.219, .213, .024),
               (.223, .234, -.038), (.220, .262, -.097), (.195, .276, -.149),
               (.155, .266, -.207)]

        def rail(r, a=lower, b=top):
            return [(side * (p[0] + (q[0] - p[0]) * r + .003 * math.sin(math.pi * r)),
                     p[1] + (q[1] - p[1]) * r, p[2] + (q[2] - p[2]) * r)
                    for p, q in zip(a, b)]

        shell([rail(r) for r in (0, .09, .46, .89, 1)], NAVY,
              lambda p: (-p.x * .10, -.005, -p.z * .07), mat='helm')
        trace(rail(.915), .0018, NAVY_EDGE)
        trace(rail(.085), .0024, NAVY_SHADE)
        curved_plate(lambda z, y, d: flank(z, y, .013 + d),
              [(.083, .342), (.025, .367), (-.025, .315), (-.003, .239), (.036, .181),
               (.079, .183), (.109, .225), (.106, .287)], NAVY, NAVY_EDGE)
        intake = [(-.021, .219), (-.007, .266), (-.039, .294), (-.123, .319),
                  (-.173, .300), (-.158, .251), (-.093, .217)]
        plate(lambda z, y, d: flank(z, y, .010 + d), intake, BLACK, .022, .004, 'rubber')
        for i in range(4):
            z, y = -.039 - i * .029, .248 + i * .015
            points = [(z - .006, y - .017), (z + .011, y - .007),
                      (z + .004, y + .017), (z - .017, y + .026)]
            plate(lambda a, h, d: flank(a, h, .018 + d), points, STEEL, .013, .002, edge=STEEL_EDGE)
        part(('Left' if side > 0 else 'Right') + ' visor pivot, jaw restraint and diagonal vents')

    def chin(x, y, d=0):
        return (x, y, .237 - .020 * abs(x) / .064 + .14 * (y - .073) + d)

    buckle = [(-.025, .135), (.025, .135), (.044, .106), (.060, .064),
              (.052, .034), (.036, .020), (-.036, .020), (-.052, .034),
              (-.060, .064), (-.044, .106)]
    plate(chin, buckle, NAVY_SHADE, .031, .004)
    plate(lambda x, y, d: chin(x, y, .007 + d), A.shrink(buckle, .82),
          STEEL, .020, .004, edge=STEEL_EDGE)
    part('Faceted chin restraint buckle')

    def rear(x, y, d=0):
        width, *_ = section(y)
        return side_point(max(-.995, min(.995, x / width)), y, .016 + d, -1)

    cols = (-1, -.82, -.45, 0, .45, .82, 1)
    shell([[rear(u * width, y, d) for u in cols] for y, width, d in
           ((.052, .046, -.005), (.072, .108, -.002), (.100, .135, 0), (.126, .153, 0),
            (.161, .157, 0), (.194, .158, 0), (.229, .127, 0), (.244, .062, -.004))],
          NAVY_SHADE, (0, 0, .037), mat='helm')
    for side in (-1, 1):
        trace([rear(side * x, y, .007) for x, y in ((0, .213), (.077, .211), (.122, .198),
               (.141, .175), (.139, .136), (.111, .108), (.077, .092), (.044, .088))],
              .007, STEEL)
    for y, width in [(.219, .050), (.182, .044), (.155, .036), (.131, .033), (.105, .031), (.079, .024)]:
        shell([[rear(u * width * scale, h, d) for u in cols] for h, scale, d in
               ((y - .019, .92, .007), (y - .015, .95, .010), (y - .004, 1, .010),
                (y, .94, .007))],
              GRAPHITE if y < .20 else STEEL, (0, 0, .018), mat='steel')
    part('Rear U-rail, backplate and ladder closure')
