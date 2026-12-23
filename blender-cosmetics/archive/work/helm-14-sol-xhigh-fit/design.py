# Bitzball Comms Cap (helm/14)
# The front spans roughly 324 px, with 174 px of crown above its curved brow.
# The lens spans 282 px and drops 142 px to its scalloped edge. The side view
# puts the mic tip 21 px ahead of the visor and the hinge over the ear.
#         Landmark     Y    half width    front Z    rear Z
#         crown       .557    .050         +.040      -.072
#         cap peak    .351    .248         +.315      -.244
#         eye shield  .279    .223         +.273      -.249
#         ear plate   .228    .264         +.126      -.237
#         boom tip    .151    .047         +.267      +.217
# Follow the source's baseball peak, BITZBALL embroidery and exposed lower
# face. Reuse the sheet's segmented hinges, chin webbing and ribbed mic boom.
import math
import bpy

COVERS = 'hair'

GREEN = '#4d674e'
SAGE = '#607756'
GREEN_DARK = '#354b3b'
PIPING = '#78876a'
GRAPHITE = '#343943'
HARDWARE = '#566169'
BLACK = '#1a1d24'
PURPLE = '#503955'
VIOLET_EDGE = '#795679'

PROFILE = [
    (.194, .196, .178, -.197), (.245, .219, .207, -.220),
    (.293, .232, .213, -.240), (.350, .238, .221, -.234),
    (.394, .227, .205, -.225), (.438, .207, .182, -.202),
    (.477, .181, .149, -.170), (.512, .144, .110, -.138),
    (.539, .106, .070, -.102), (.554, .058, .022, -.057),
    (.561, .007, -.015, -.026),
]


def interp(rows, at):
    for a, b in zip(rows, rows[1:]):
        if at <= b[0]:
            t = max(0, (at - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return rows[-1][1:]


def wordmark(K, place):
    font = bpy.data.curves.new('Cap embroidery', 'FONT')
    font.body = 'BITZBALL'
    font.resolution_u = 3
    font.extrude = .005
    font.space_character = 1.12
    obj = bpy.data.objects.new('Embroidery source', font)
    bpy.context.scene.collection.objects.link(obj)
    result = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = result.to_mesh()
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    vertices = [place(((v.co.x - min(xs)) / (max(xs) - min(xs)) - .5) * .260,
                      .403 + ((v.co.y - min(ys)) / (max(ys) - min(ys)) - .5) * .044,
                      -.004 + v.co.z * 1.18) for v in mesh.vertices]
    faces = [tuple(face.vertices) for face in mesh.polygons]
    result.to_mesh_clear()
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(font)
    K.R.piece(vertices, faces, '#dfdec9', 'cloth', '', smooth=False)


def model(K, A, shell, part, w):
    def plate(f, polygon, color, depth=.018, edge=None, material='helm'):
        A.panel(f, polygon, color, '', 0, depth, .0026, material, edge)

    def trace(points, radius, color, material='steel', n=6):
        K.sweep(points, radius, color, '', material, segments=n)

    def run(a, b, count):
        return [a + (b - a) * i / count for i in range(count + 1)]

    def inside(p):
        return (-p.x * .057, -.005, -(p.z + .018) * .081)

    hem = [(0, .353), (.39, .351), (.73, .338), (.98, .317), (1.32, .295),
           (1.65, .264), (1.90, .237), (2.38, .217), (math.pi, .223)]

    def crown(theta, t, offset=0):
        y, = interp(hem, abs(theta))
        y += (.561 - y) * t
        width, front, back = interp(PROFILE, y)
        x, z = math.sin(theta), math.cos(theta)
        return ((width + offset) * math.copysign(abs(x) ** .89, x), y,
                (front + back) / 2 + ((front - back) / 2 + offset) * math.copysign(abs(z) ** .86, z))

    steps = (0, .052, .131, .24, .38, .55, .72, .855, .947, .984, 1)
    shell([[crown(a, t, -.004) for a in run(-math.pi, math.pi, 52)] for t in steps],
          GREEN_DARK, inside, mat='leather')
    for side in (-1, 1):
        for a, b, shade in [(0, .570, SAGE), (.582, 1.22, GREEN), (1.235, 2.09, GREEN),
                            (2.106, math.pi, SAGE)]:
            shell([[crown(side * theta, t, .008 * (1 - t)) for theta in run(a, b, 9)] for t in steps],
                  shade, inside, mat='leather')
        for a in (.575, 1.227, 2.098):
            trace([crown(side * a, t, .005) for t in steps], .0015, GREEN_DARK, 'leather')
        trace([crown(side * a, .02, .009) for a in run(0, math.pi, 34)], .0025, PIPING, 'leather')
    part('Low sage cap with sewn panel seams')

    def lettering(x, y, d=0):
        y -= .012 * (abs(x) / .132) ** 2
        width, front, back = interp(PROFILE, y)
        angle = math.asin(min(.997, (abs(x) / (width + .006)) ** (1 / .89)))
        lower, = interp(hem, angle)
        fraction = (y - lower) / (.561 - lower)
        rise = .008 * (1 - fraction)
        scale = max(.001, 1 - (abs(x) / (width + rise)) ** (2 / .89)) ** (.86 / 2)
        return (x, y, (front + back) / 2 + ((front - back) / 2 + rise) * scale + d)

    wordmark(K, lettering)
    part('Seated BITZBALL embroidery')

    def bill(theta, t, yoff=0):
        s, c = math.sin(theta), max(0, math.cos(theta))
        return ((.238 + .026 * t) * s, .347 + .009 * c - .014 * t - .013 * abs(s) + yoff,
                -.008 + (.242 + .090 * t) * c ** .78 - .013 * abs(s))

    bill_angles = run(-1.46, 1.46, 36)
    shell([[bill(a, t) for a in bill_angles] for t in (0, .14, .42, .70, .94, 1)],
          GREEN_DARK, (0, -.014, -.002), mat='leather')
    trace([bill(a, .99, -.006) for a in bill_angles], .005, BLACK, 'leather')
    trace([bill(a, .88, .0007) for a in bill_angles], .0015, PIPING, 'leather')
    part('Baseball peak with stitched binding')

    half = [
        ((0, .230, .258), (0, .335, .269)), ((.045, .227, .257), (.048, .337, .267)),
        ((.072, .216, .243), (.080, .337, .260)), ((.111, .204, .230), (.119, .337, .247)),
        ((.141, .212, .210), (.153, .336, .228)), ((.168, .226, .185), (.180, .330, .205)),
        ((.191, .244, .148), (.210, .317, .164)), ((.213, .261, .106), (.229, .303, .114)),
        ((.218, .274, .084), (.228, .294, .082)),
    ]
    cells = [tuple((-x, y, z) for x, y, z in pair) for pair in half[:0:-1]] + half

    def lens(i, t, offset=0):
        a, b = cells[i]
        x, y, z = (p + (q - p) * t for p, q in zip(a, b))
        return (x + offset * x * 1.6, y,
                z + math.sin(math.pi * t) * .011 + offset * (1 - abs(x) * 2))

    count = len(cells)
    shell([[lens(i, t, -.007) for i in range(count)] for t in (.78, .93, 1.035)],
          BLACK, (0, 0, -.024), mat='rubber')
    shell([[lens(i, t) for i in range(count)] for t in (0, .07, .21, .45, .73, 1)],
          '#357e89', (0, 0, -.010), mat='glass')
    shell([[lens(i, t, .0012) for i in range(count)] for t in (.018, .060, .122)],
          '#57a4ad', (0, 0, -.004), mat='glass')
    trace([lens(i, .039, .001) for i in range(count)], .0021, '#8ad3d1', 'glass')
    for i in (4, 6, 10, 12):
        trace([lens(i, t, .001) for t in (.18, .28, .53, .78, .92)], .0011, '#63aab1', 'glass')
    part('Curved cyan eye shield and flexible brow seal')

    for side in (-1, 1):
        def ear(z, y, d=0):
            return (side * (.254 - .80 * (z + .012) ** 2 - .55 * (y - .266) ** 2 + d), y, z)

        suspension = [(.125, .275), (.113, .324), (.051, .349), (-.031, .349),
                      (-.109, .327), (-.145, .272), (-.119, .227), (-.060, .234),
                      (-.017, .286), (.039, .293), (.078, .266)]
        plate(ear, suspension, GRAPHITE, .035, HARDWARE)
        pad = [(.099, .259), (.064, .305), (.006, .318), (-.061, .270),
               (-.064, .204), (-.033, .183), (.046, .188), (.094, .213)]
        plate(lambda z, y, d: ear(z, y, .009 + d), pad, GREEN_DARK, .025, HARDWARE)
        plate(lambda z, y, d: ear(z, y, .015 + d), A.shrink(pad, .785), GREEN, .020, PIPING)
        plate(lambda z, y, d: ear(z, y, .018 + d),
              [(-.039, .211), (.071, .215), (.068, .194), (-.033, .186)],
              GRAPHITE, .015, HARDWARE)
        for i in range(6):
            z = .073 - i * .030
            y = .318 - .0027 * (i - 2) ** 2
            plate(lambda z, y, d: ear(z, y, .004 + d), A.rect(z, y, .008, .019),
                  BLACK, .014, GRAPHITE)
        for z, y in ((.104, .307), (-.122, .273), (.060, .216)):
            p = K.V(ear(z, y, .021 if z == .060 else .008))
            axis = K.V((side, 0, 0))
            K.rod(p - .008 * axis, p + .002 * axis, .006, .0055, HARDWARE,
                  mat='steel', segments=10, bevel=.0007)
        part(('Left' if side > 0 else 'Right') + ' vented headphone housing')

    chin = [(-.247, .226, .022), (-.225, .177, .062), (-.187, .129, .103),
            (-.130, .087, .138), (-.064, .070, .167), (0, .069, .181),
            (.064, .070, .167), (.130, .087, .138), (.187, .129, .103),
            (.225, .177, .062), (.247, .226, .022)]
    shell([[(x, y + h, z + .40 * h) for x, y, z in chin] for h in (-.009, -.004, .010, .016)],
          BLACK, lambda p: (-p.x * .048, 0, -.008), mat='leather')
    trace([(x, y + .011, z + .007) for x, y, z in chin], .00135, HARDWARE, 'leather')
    part('Low chin webbing')

    stem = [(.264, .223, .067), (.254, .206, .091), (.228, .179, .130),
            (.191, .158, .169), (.147, .143, .199), (.101, .138, .223), (.063, .142, .235)]
    trace(stem, .010, PURPLE, 'rubber', 10)
    for a, b in zip(stem, stem[1:]):
        direction = (K.V(b) - K.V(a)).normalized()
        for t in (.19, .46, .73):
            p = K.mix(a, b, t)
            K.rod(p - direction * .0013, p + direction * .0013, .0109, .0109,
                  VIOLET_EDGE, mat='rubber', segments=9, bevel=.0006)
    K.rod(stem[0], (.254, .206, .091), .017, .013, GRAPHITE, mat='helm', segments=12)
    ends = [(.077, .139, .230), (.053, .143, .241), (.031, .149, .249), (.022, .151, .253)]
    K.sweep(ends, [.013, .021, .020, .014], PURPLE, '', 'helm', segments=12)
    K.rod(ends[-1], (.021, .151, .254), .013, .013, BLACK, mat='rubber', segments=12, bevel=.0007)
    for y in (.146, .151, .156):
        trace([(.034, y, .264), (.053, y - .003, .256)], .0012, VIOLET_EDGE)
    part('Flexible violet boom and slotted microphone')

    aft = A.plane((0, .228, -.220), out=(0, 0, -1))
    plate(aft, [(-.082, .014), (.082, .014), (.065, -.030), (-.064, -.030)],
          GRAPHITE, .025, HARDWARE)
    plate(lambda x, y, d: aft(x, y, .005 + d), A.rect(0, -.006, .072, .018), BLACK,
          .013, HARDWARE)
    part('Rear cap adjustment clasp')

