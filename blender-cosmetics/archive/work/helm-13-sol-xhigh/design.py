# Bitzball Sunshield (helm/13)
# Front 296 x 351 px and profile 336 x 350 px. Violet shield measures 242 px
# across and 188 px tall. The source has a flatter tan cap peak than the sheet.
#       Landmark         Y    half width   front Z    rear Z
#       padded crown    .575    .053        +.030      -.075
#       cap peak        .355    .243        +.320      -.242
#       side pods       .288    .253        +.278      -.246
#       lower lens      .136    .154        +.262      -.207
#       teal chin clip  .095    .079        +.243      -.119
# The violet wrap, tan BITZBALL cap and blue cheek hardware define the item.
# A graphite cradle bends around the low rear edge rather than closing the neck.
import math
import bpy

COVERS = 'hair'

TAN = '#9f744c'
TAN_LIT = '#af845a'
TAN_SHADE = '#715137'
STITCH = '#c1a080'
TEAL = '#305968'
TEAL_EDGE = '#627e86'
GRAPHITE = '#303742'
STEEL = '#626a70'
INK = '#171d24'

CROWN = [
    (.192, .187, .184, -.187), (.242, .210, .205, -.213),
    (.294, .229, .219, -.234), (.351, .240, .222, -.243),
    (.402, .232, .210, -.235), (.448, .211, .181, -.213),
    (.489, .184, .146, -.182), (.524, .150, .103, -.141),
    (.550, .111, .060, -.101), (.570, .063, .016, -.060),
    (.580, .008, -.022, -.031),
]


def interpolate(rows, at):
    for a, b in zip(rows, rows[1:]):
        if at <= b[0]:
            t = max(0, (at - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return rows[-1][1:]


def power(x, degree):
    return math.copysign(abs(x) ** degree, x)


def badge_text(K, place, width, height, center):
    font = bpy.data.curves.new('Bitzball embroidery', 'FONT')
    font.body = 'BITZBALL'
    font.resolution_u = 3
    font.extrude = .004
    font.space_character = 1.11
    obj = bpy.data.objects.new('Embroidery source', font)
    bpy.context.scene.collection.objects.link(obj)
    result = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = result.to_mesh()
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    left, right = min(xs), max(xs)
    bottom, top = min(ys), max(ys)
    vertices = [place(((v.co.x - left) / (right - left) - .50) * width,
                      center + ((v.co.y - bottom) / (top - bottom) - .50) * height,
                      .0014 + v.co.z * .10) for v in mesh.vertices]
    faces = [tuple(poly.vertices) for poly in mesh.polygons]
    result.to_mesh_clear()
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(font)
    K.R.piece(vertices, faces, '#e6d4b8', 'cloth', '', smooth=False)


def model(K, A, shell, part, w):
    def plate(f, outline, color, depth=.018, edge=None, material='helm'):
        A.panel(f, outline, color, '', 0, depth, .003, material, edge)

    def trace(path, radius, color, material='steel', segments=6):
        K.sweep(path, radius, color, '', material, segments=segments)

    def radial(a, y, d=0):
        width, front, back = interpolate(CROWN, y)
        return ((width + d) * power(math.sin(a), .86), y,
                (front + back) / 2 + ((front - back) / 2 + d) * power(math.cos(a), .81))

    def inward(p):
        return (-p.x * .069, -.007, -(p.z + .017) * .074)

    hem = [(0, .355), (.40, .353), (.72, .342), (1.00, .319), (1.35, .282),
           (1.62, .249), (1.98, .222), (2.45, .212), (math.pi, .211)]

    def cap(a, t, d=0):
        bottom, = interpolate(hem, abs(a))
        return radial(a, bottom + (.580 - bottom) * t, d * (1 - .77 * t))

    def evenly(a, b, n):
        return [a + (b - a) * i / n for i in range(n + 1)]

    orbit = evenly(-math.pi, math.pi, 48)
    levels = (0, .067, .161, .29, .43, .61, .75, .854, .932, .984, 1)
    shell([[cap(a, t, -.008) for a in orbit] for t in levels], INK, inward, mat='rubber')
    for side in (-1, 1):
        for a, b, tint in [(0, .558, TAN_LIT), (.574, 1.042, TAN), (1.057, 2.526, TAN),
                           (2.541, math.pi, TAN_LIT)]:
            cols = evenly(side * a, side * b, max(4, round((b - a) * 12)))
            shell([[cap(theta, t, .012) for theta in cols] for t in levels], tint,
                  inward, mat='leather')
        for a in (.564, 1.05, 2.534):
            trace([cap(side * a, t, .008) for t in levels], .0017, TAN_SHADE, 'leather')
            for t in (.08, .17, .27, .36, .45, .54, .63, .73, .81, .88, .925):
                trace([cap(side * (a + .026), q, .013) for q in (t, t + .024)], .00077,
                      STITCH, 'leather', 5)
    part('Tan cap crown and reinforced leather seams')

    def fore(x, y, extra=0):
        width, front, back = interpolate(CROWN, y)
        shape = max(0, 1 - (abs(x) / (width + .012)) ** (2 / .86)) ** (.81 / 2)
        return (x, y, (front + back) / 2 + ((front - back) / 2 + .012) * shape + extra)

    def badge(u, t, depth):
        width = .164 - .014 * max(0, abs(2 * t - 1) - .77) / .23
        return fore(u * width, .376 + .086 * t - .014 * u * u, depth)

    cols = evenly(-1, 1, 18)
    shell([[badge(u, t, d) for u in cols] for t, d in
           ((0, .003), (.07, .008), (.44, .009), (.86, .008), (.96, .006), (1, .003))],
          TAN_SHADE, (0, 0, -.013), mat='leather')
    for t in (.073, .91):
        trace([badge(u, t, .010) for u in cols[1:-1]], .0013, STITCH, 'leather')
    badge_text(K, lambda x, y, d: fore(x, y, .009 + d), .257, .039, .418)
    for side in (-1, 1):
        for y in (.391, .425):
            p = K.V(fore(side * .145, y, .013))
            K.rod(p - K.V((0, 0, .008)), p, .0039, .0035, STEEL, mat='steel', segments=8, bevel=.0005)
    part('Curved leather badge with raised BITZBALL lettering')

    # Low baseball peak, rolled across the brow, with a material break underneath.
    def peak(a, t):
        x = (.239 + .026 * t) * math.sin(a)
        z = .014 + (.239 + .072 * t) * max(0, math.cos(a)) ** .79
        y = .359 + .009 * math.cos(a) - .018 * t * (1 - .36 * abs(math.sin(a)))
        return (x, y, z - .021 * abs(math.sin(a)) ** 2)

    peak_run = evenly(-1.39, 1.39, 34)
    shell([[peak(a, t) for a in peak_run] for t in (0, .12, .43, .82, 1)], TAN_SHADE,
          (0, -.012, -.001), mat='leather')
    trace([peak(a, 1) for a in peak_run], .0031, TAN_LIT, 'leather')
    trace([tuple(p + q for p, q in zip(peak(a, .97), (0, -.009, 0))) for a in peak_run],
          .004, TEAL)
    part('Swept stitched cap peak and teal lower lip')

    lens_half = [
        ((0, .123, .254), (0, .344, .284)), ((.047, .125, .255), (.050, .346, .282)),
        ((.078, .128, .244), (.093, .347, .270)), ((.112, .161, .229), (.137, .346, .251)),
        ((.138, .183, .210), (.169, .341, .228)), ((.169, .215, .176), (.197, .332, .196)),
        ((.193, .228, .143), (.216, .318, .155)), ((.211, .248, .106), (.227, .303, .111)),
        ((.218, .261, .082), (.229, .292, .083)),
    ]
    optics = [tuple((-x, y, z) for x, y, z in pair) for pair in lens_half[:0:-1]] + lens_half

    def lens(i, t, d=0):
        low, high = optics[i]
        x, y, z = (a + (b - a) * t for a, b in zip(low, high))
        return (x + d * x * 1.8, y, z + math.sin(math.pi * t) * .014 + d * (1 - abs(x) * 2.9))

    count = len(optics)
    rim = ([lens(i, 0, -.005) for i in range(count)] + [lens(count - 1, .55, -.005)] +
           [lens(i, 1, -.005) for i in reversed(range(count))] + [lens(0, .55, -.005), lens(0, 0, -.005)])
    trace(rim, .009, INK, 'rubber')
    shell([[lens(i, t) for i in range(count)] for t in (0, .08, .21, .38, .58, .80, 1)],
          '#433368', (0, 0, -.012), mat='glass')
    shell([[lens(i, t, .0015) for i in range(count)] for t in (.020, .078, .129)],
          '#655289', (0, 0, -.005), mat='glass')
    trace([lens(i, .105, .0022) for i in range(1, count - 1)], .0017, '#9885bd', 'glass')
    for i in (4, 6, 10, 12):
        trace([lens(i, t, .0017) for t in (.20, .30, .47, .67, .86, .96)],
              .0014, '#8271a8', 'glass')
    part('Deep violet curved sunshield and compression seal')

    def chin(x, y, d=0):
        return (x, y, .256 - .050 * (abs(x) / .105) ** 1.84 - .19 * (.121 - y) + d)

    plate(chin, [(-.087, .124), (-.059, .136), (.059, .136), (.087, .124),
                 (.077, .097), (.051, .078), (-.051, .078), (-.077, .097)],
          TEAL, .032, TEAL_EDGE)
    part('Faceted blue chin clip')

    for side in (-1, 1):
        lower = [(.068, .094, .227), (.101, .117, .218), (.131, .146, .198),
                 (.159, .174, .174), (.185, .201, .137), (.207, .218, .083),
                 (.219, .222, .020), (.221, .216, -.051), (.206, .202, -.107),
                 (.182, .192, -.161), (.139, .186, -.200), (.074, .182, -.223), (0, .182, -.230)]
        upper = [(.068, .132, .240), (.101, .152, .232), (.131, .173, .214),
                 (.159, .203, .185), (.190, .231, .151), (.215, .248, .093),
                 (.232, .264, .023), (.233, .258, -.053), (.216, .230, -.114),
                 (.193, .224, -.170), (.146, .217, -.211), (.079, .216, -.238), (0, .215, -.244)]

        def rail(t, d=0):
            return [(side * (a[0] + (b[0] - a[0]) * t + d),
                     a[1] + (b[1] - a[1]) * t,
                     a[2] + (b[2] - a[2]) * t) for a, b in zip(lower, upper)]

        shell([rail(r, d) for r, d in ((0, -.002), (.12, .0025), (.85, .003), (1, 0))],
              GRAPHITE, lambda p: (-p.x * .10, .002, -p.z * .075), mat='helm')
        trace(rail(.85, .0035), .0017, STEEL)

        def ear(z, y, d=0):
            return (side * (.263 - .56 * (z - .010) ** 2 - .33 * (y - .291) ** 2 + d), y, z)

        outline = [(.109, .309), (.074, .375), (.017, .404), (-.050, .399),
                   (-.110, .361), (-.132, .299), (-.113, .240), (-.049, .204),
                   (.034, .221), (.084, .257)]
        plate(ear, outline, STEEL, .044, TEAL_EDGE)
        plate(lambda z, y, d: ear(z, y, .008 + d), A.shrink(outline, .825), TEAL, .021, TEAL_EDGE)
        plate(lambda z, y, d: ear(z, y, .012 + d),
              [(.024, .309), (-.074, .340), (-.095, .275), (-.067, .238), (.010, .249)],
              GRAPHITE, .017, STEEL)
        part(('Left' if side > 0 else 'Right') + ' ear plate and curved cradle rail')
    aft = A.plane((0, .196, -.246), out=(0, 0, -1))
    plate(aft, [(-.045, .010), (.045, .010), (.039, -.010), (.021, -.016),
                (-.021, -.016), (-.039, -.010)], GRAPHITE, .016, STEEL)
    part('Low rear cradle latch')
