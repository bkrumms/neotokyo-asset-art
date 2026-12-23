"""Reactor Assault Suit, cloth/53. Citizen bind space is +Y up and +Z forward.

Landmarks traced from the small front and the two right profiles, normalized
within the torso from the waist hem to the collar. Shoulder shell is separate.

  Landmark        fractional height   half width   projection   rear extent
  Hip corners              .00            .225         .157          .164
  Lower lamellae           .22            .218         .172          .159
  Upper lamellae           .49            .235         .184          .167
  Reactor window           .68            .278         .224          .193
  Shoulder bridge          .84            .321         .210          .197
  Collar throat           .97            .122         .117          .145

Front to side: the olive breastplate overhangs the rib scales. From the rear,
two cuffed gold yoke bands frame a segmented graphite spine and split olive
scapular plates. The hero and rear images differ on the attachment's length.
The sprite's single shoulder attachment sets its size and the hero gives its
two-tone mount. Signature shapes are the blue chest window, overlapping gold
chevrons, and mismatched shoulder shells on ribbed joints.
"""

import math

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS = 'torso'

TORSO = 'torso'
OLIVE = '#728856'
OLIVE_LIGHT = '#899b6a'
OLIVE_MID = '#62764b'
OLIVE_DARK = '#445436'
OLIVE_EDGE = '#9cae79'
GOLD = '#ae925a'
GOLD_LIGHT = '#c3a773'
GOLD_DARK = '#8b734b'
GOLD_EDGE = '#c9b184'
INK = '#20252b'
SEAL = '#2d3338'
GRAPHITE = '#43494e'
GUNMETAL = '#56616b'
STEEL = '#76868d'
REACTOR = '#91c5d4'
CYAN = '#5ac8ee'

# Each row gives height, half-width, front apex and back apex.
SECTIONS = (
    (.997, .223, .157, .164),
    (1.070, .226, .169, .163),
    (1.145, .215, .172, .159),
    (1.221, .220, .177, .165),
    (1.310, .244, .190, .172),
    (1.384, .278, .214, .193),
    (1.460, .298, .215, .200),
    (1.525, .310, .201, .195),
    (1.579, .300, .174, .176),
    (1.623, .232, .134, .157),
    (1.648, .147, .115, .142),
    (1.669, .108, .104, .118),
)


def section(y):
    for low, high in zip(SECTIONS, SECTIONS[1:]):
        if y <= high[0]:
            t = max(0, (y - low[0]) / (high[0] - low[0]))
            return tuple(a + (b - a) * t for a, b in zip(low[1:], high[1:]))
    return SECTIONS[-1][1:]


def body(angle, y, d=0):
    """Shared surface for the padding and both faces of the torso."""
    width, front, rear = section(y)
    s, c = math.sin(angle), math.cos(angle)
    return Vector((
        (width + d) * math.copysign(abs(s) ** .79, s),
        y,
        ((front if c >= 0 else rear) + d) * math.copysign(abs(c) ** .83, c),
    ))


def breast(x, y, d=0):
    return face(x, y, d, False)


def back(x, y, d=0):
    return face(x, y, d, True)


def face(x, y, d, rear):
    width = section(y)[0]
    angle = math.asin(min(.995, abs(x / width) ** (1 / .79)))
    p = body(math.pi - math.copysign(angle, x) if rear else math.copysign(angle, x), y, d)
    p.x = x + math.copysign(math.sin(angle), x) * d * .33
    return p


def octagon(x, y, w, h, cut):
    return [(x - w + cut, y + h), (x + w - cut, y + h), (x + w, y + h - cut),
            (x + w, y - h + cut), (x + w - cut, y - h), (x - w + cut, y - h),
            (x - w, y - h + cut), (x - w, y + h - cut)]


def mirror(poly, side):
    return [(x * side, y) for x, y in poly]


def stamp(K, A, surface, outline, color, edge, top, thick, bone=TORSO,
          mat='armor', bevel=.10, refine=False):
    """Press a closed sheet with a return and a bevel into a curved surface."""
    cap = A.shrink(outline, 1 - bevel)
    if refine:
        center = sum((Vector(p) for p in cap), Vector((0,0))) / len(cap)
        u, v = center
        scale_x = (surface(u+.012,v,top) - surface(u-.012,v,top)).length / .024
        scale_y = (surface(u,v+.012,top) - surface(u,v-.012,top)).length / .024
        scale = Vector((scale_x, scale_y))
        pitch = .034
        samples = []
        for a, b in zip(cap, cap[1:] + cap[:1]):
            a, b = Vector(a), Vector(b)
            span = (b-a) * scale
            steps = max(1, math.ceil(span.length / pitch))
            samples.extend(a.lerp(b, i/steps) * scale for i in range(steps))
        perimeter = list(range(len(samples)))
        low_x, high_x = min(p.x for p in samples), max(p.x for p in samples)
        low_y, high_y = min(p.y for p in samples), max(p.y for p in samples)
        for j in range(math.ceil((high_y-low_y)/pitch)):
            for i in range(math.ceil((high_x-low_x)/pitch)):
                samples.append(Vector((low_x + (i+.37)*pitch, low_y+(j+.51)*pitch)))
        uv, _, triangles, ids, _, _ = delaunay_2d_cdt(samples, [], [perimeter], 1, 1e-6)
        indexes = {i: k for k, origins in enumerate(ids) for i in origins}
        order = [indexes[i] for i in perimeter]
        cap = [(p.x/scale.x, p.y/scale.y) for p in uv]
        outline = [center + (Vector(p) - center) / (1-bevel) for p in cap]
    else:
        triangles = tessellate_polygon([[Vector((u, v, 0)) for u, v in cap]])
        order = list(range(len(outline)))

    bottom = top - thick
    ledge = top - min(thick * .31, .006)
    verts = [surface(x, y, d) for d in (bottom, ledge) for x, y in outline]
    rim = len(outline)
    verts.extend(surface(x, y, top) for x, y in cap)
    faces = [tuple(reversed(tri)) for tri in triangles]
    colors = [color] * len(triangles)
    for i, j in zip(order, order[1:] + order[:1]):
        faces.extend([(i, j, j + rim, i + rim), (i + rim, j + rim, j + rim * 2, i + rim * 2)])
        colors.extend([color, edge])
    faces.extend(tuple(i + rim * 2 for i in tri) for tri in triangles)
    colors.extend([color] * len(triangles))
    K.R.closed_solid(verts, faces, colors, mat, bone, refine)


def armor(K, A, surf, outline, color, edge, top, thick=.034, bone=TORSO, refine=False):
    stamp(K, A, surf, outline, SEAL, GRAPHITE, top - .007, thick + .007,
          bone, 'rubber', .05, refine)
    stamp(K, A, surf, A.shrink(outline, .955), color, edge, top, thick - .004,
          bone, 'armor', .08, refine)


def seam(K, surf, points, offset, color, bone=TORSO, radius=.004):
    K.sweep([surf(x, y, offset) for x, y in points], radius,
            color, bone, 'rubber', segments=6, end='flat')


def screw(K, surf, x, y, offset, size=.009, bone=TORSO):
    K.rod(surf(x, y, offset - .003), surf(x, y, offset + .002), size, size,
          INK, bone, 'steel', segments=8, bevel=.001)
    K.rod(surf(x, y, offset + .001), surf(x, y, offset + .004), size * .58, size * .50,
          STEEL, bone, 'steel', segments=7, bevel=.001)


def lining(K, A, part):
    K.solid([[body(i * math.tau / 32, row[0], -.006) for i in range(32)]
             for row in SECTIONS], [INK], TORSO, 'rubber', smooth=True)
    A.loft([(1.584, .134, .126, 0, -.015), (1.625, .123, .124, 0, -.016),
            (1.678, .112, .116, 0, -.015), (1.702, .105, .106, 0, -.014),
            (1.692, .087, .092, 0, -.014), (1.634, .09, .095, 0, -.014)],
           SEAL, TORSO, 'rubber', p=.82, n=24)
    for y, radius in [(1.637, .121), (1.662, .117), (1.685, .112)]:
        K.band((0, y, -.013), (0, 1, 0), radius, radius - .004, .012,
               GRAPHITE, TORSO, 'steel', segments=24, bevel=.002, edge=GUNMETAL)
    part('Compression lining and nested neck seal')

    for side in (-1, 1):
        def torso_side(u, y, d=0):
            return body(u * side, y, d)

        # Each side scale wraps from the abdominal margin to the backplate.
        for i, (y, front, rear) in enumerate([
            (1.311, .65, 2.66), (1.235, .72, 2.59),
            (1.158, .75, 2.52), (1.087, .80, 2.46),
        ]):
            poly = [(front+.05, y+.064), (1.27, y+.083), (2.03, y+.073),
                    (rear-.06, y+.048), (rear, y-.012), (1.98, y-.029),
                    (1.55, y-.043), (1.12, y-.026), (front, y+.013)]
            armor(K, A, torso_side, poly, OLIVE_MID if i % 2 else OLIVE,
                  OLIVE_EDGE, .016 - i*.002, .028, refine=True)

        outline = [(.53, 1.143), (.88, 1.137), (1.33, 1.105), (1.90, 1.123),
                   (2.47, 1.139), (2.64, 1.108), (2.60, 1.017), (2.35, .987),
                   (1.94, .982), (1.56, .986), (1.00, .986), (.72, 1.023), (.54, 1.065)]
        armor(K, A, torso_side, outline, '#635d55', '#878173', .030, .043, refine=True)
        for angle in (1.10, 1.75, 2.30):
            seam(K, torso_side, [(angle-.12, 1.092), (angle, 1.064), (angle+.07, 1.007)],
                 .034, SEAL, radius=.0026)
        for offset in (0, .24, .48):
            screw(K, torso_side, 1.13 + offset, 1.026, .032, .006)

    buckle = octagon(0, 1.017, .080, .025, .017)
    armor(K, A, breast, buckle, GRAPHITE, STEEL, .034, .036)
    part('Wraparound rib scales and split hip armor')


def chest(K, A, part):
    outer = [(-.208, 1.600), (-.138, 1.630), (-.083, 1.643), (-.059, 1.624),
             (.063, 1.623), (.099, 1.640), (.193, 1.610), (.267, 1.565),
             (.296, 1.520), (.301, 1.468), (.278, 1.411), (.249, 1.371),
             (.182, 1.359), (.106, 1.368), (.072, 1.392), (-.058, 1.393),
             (-.114, 1.364), (-.191, 1.359), (-.255, 1.380), (-.290, 1.427),
             (-.300, 1.496), (-.279, 1.553)]
    armor(K, A, breast, outer, OLIVE_MID, OLIVE_EDGE, .022, .043, refine=True)
    # The raised plate frames a stepped U across the intake and wraps the shoulder flanges.
    cowl = [(-.265, 1.541), (-.197, 1.589), (-.097, 1.626), (-.061, 1.607),
            (.072, 1.607), (.105, 1.625), (.196, 1.581), (.259, 1.543),
            (.282, 1.497), (.279, 1.441), (.246, 1.400), (.182, 1.390),
            (.157, 1.426), (.103, 1.470), (-.036, 1.469), (-.086, 1.436),
            (-.132, 1.393), (-.214, 1.386), (-.257, 1.416), (-.280, 1.477)]
    stamp(K, A, breast, cowl, OLIVE, OLIVE_EDGE, .045, .030, refine=True)
    stripe = [(-.199, 1.577), (-.104, 1.611), (-.059, 1.591), (.089, 1.587),
              (.197, 1.568), (.230, 1.541), (.219, 1.518), (.110, 1.514),
              (.049, 1.499), (-.054, 1.506), (-.108, 1.485), (-.222, 1.493),
              (-.236, 1.519)]
    stamp(K, A, breast, stripe, OLIVE_LIGHT, OLIVE_EDGE, .052, .011, refine=True)
    emblem = octagon(.210, 1.541, .024, .025, .011)
    armor(K, A, breast, emblem, GRAPHITE, GUNMETAL, .060, .018)
    screw(K, breast, .209, 1.541, .061, .008)

    for i in range(4):
        x = -.220 + .037 * i
        vents = [(x, 1.565), (x+.022, 1.564), (x+.024, 1.553),
                 (x+.006, 1.485), (x-.006, 1.478), (x-.018, 1.489),
                 (x-.014, 1.504)]
        stamp(K, A, breast, vents, OLIVE_DARK, OLIVE_EDGE, .058, .010)
        stamp(K, A, breast, A.shrink(vents, .74), INK, GRAPHITE, .062, .010, mat='rubber')
        seam(K, breast, [(x-.004, 1.496), (x+.004, 1.524), (x+.011, 1.551)],
             .064, GUNMETAL, radius=.0027)
    for side in (-1, 1):
        joint = mirror([(.143, 1.361), (.189, 1.369), (.231, 1.381), (.255, 1.412),
                        (.273, 1.397), (.244, 1.359), (.206, 1.346), (.174, 1.343)], side)
        stamp(K, A, breast, joint, GRAPHITE, GUNMETAL, .031, .025, refine=True)
    part('Olive breastplate with stepped cowl and four slanted vents')

    window = [(-.081, 1.457), (.062, 1.458), (.112, 1.441), (.134, 1.416),
              (.113, 1.388), (-.091, 1.389), (-.123, 1.420)]
    stamp(K, A, breast, window, INK, STEEL, .043, .033, mat='steel', refine=True)
    stamp(K, A, breast, A.shrink(window, .78), '#366881', CYAN, .050, .016,
          mat='steel', refine=True)
    stamp(K, A, breast, A.shrink(window, .67), REACTOR, '#b1d9dd', .053, .014,
          mat='armor', refine=True)
    seam(K, breast, [(-.080, 1.435), (-.056, 1.445), (.065, 1.446), (.096, 1.433)],
         .053, CYAN, radius=.0035)

    ribs = [octagon(.009, 1.373, .112, .019, .015),
            octagon(.009, 1.333, .092, .016, .014)]
    for outline in ribs:
        armor(K, A, breast, outline, OLIVE_MID, OLIVE_EDGE, .047, .030)
        stamp(K, A, breast, A.shrink(outline, .76), INK, GRAPHITE, .052, .010, mat='rubber')
        stamp(K, A, breast, A.shrink(outline, .57), GUNMETAL, STEEL, .054, .009, mat='steel')
    part('Blue reactor inset and recessed transfer grilles')


def abdomen(K, A, part):
    # Chamfered gold plates with hooked steel returns overlap down the belly.
    for i, (y, w) in enumerate(((1.262, .163), (1.198, .161), (1.133, .151), (1.070, .143))):
        edge = [(-w+.035, y+.055), (-.044, y+.062), (-.029, y+.050),
                (.035, y+.050), (.055, y+.061), (w-.038, y+.051), (w, y+.017),
                (w+.002, y-.025), (w-.034, y-.050), (w-.063, y-.049),
                (w-.092, y-.024), (.050, y-.027), (.039, y-.047),
                (-.042, y-.047), (-.053, y-.029), (-w+.084, y-.026),
                (-w+.060, y-.052), (-w+.032, y-.051), (-w, y-.024), (-w-.004, y+.013)]
        offset = .036 - i*.004
        stamp(K, A, breast, edge, SEAL, GUNMETAL, offset, .036, mat='steel', refine=True)
        stamp(K, A, breast, A.shrink(edge, .90), GOLD if i % 2 == 0 else GOLD_DARK,
              GOLD_EDGE, offset + .007, .023, refine=True)
        plate = [(-.061, y+.036), (-.047, y+.049), (.044, y+.048), (.059, y+.036),
                 (.052, y-.021), (.038, y-.035), (-.041, y-.035), (-.053, y-.026)]
        stamp(K, A, breast, plate, GOLD_DARK, SEAL, offset + .012, .016, mat='steel')
        stamp(K, A, breast, A.shrink(plate, .88), GOLD_LIGHT, GOLD_EDGE, offset + .016, .015)
        for side in (-1, 1):
            hook = mirror([(w-.081, y-.017), (w-.049, y-.036),
                           (w-.030, y-.033), (w-.010, y-.012)], side)
            seam(K, breast, hook, offset+.005, GUNMETAL, radius=.0048)

    for side in (-1, 1):
        upper = mirror([(.153, 1.323), (.203, 1.345), (.222, 1.314), (.202, 1.280),
                        (.189, 1.197), (.159, 1.186), (.154, 1.235)], side)
        armor(K, A, breast, upper, OLIVE, OLIVE_EDGE, .039, .036)
        lower = mirror([(.107, .994), (.132, 1.062), (.154, 1.107), (.193, 1.136),
                        (.220, 1.118), (.211, 1.092), (.177, 1.041), (.161, .995)], side)
        armor(K, A, breast, lower, OLIVE_LIGHT, OLIVE_EDGE, .051, .040, refine=True)
    part('Overlapping gold abdominal lamellae with hooked lower edges')


def dorsal(K, A, part):
    spine = [(-.070, 1.649), (.070, 1.649), (.109, 1.597), (.084, 1.466),
             (.132, 1.359), (.104, 1.264), (.078, 1.213), (.065, 1.050), (.048, 1.010),
             (-.048, 1.010), (-.065, 1.050), (-.078, 1.213), (-.104, 1.264),
             (-.132, 1.359), (-.084, 1.466), (-.109, 1.597)]
    armor(K, A, back, spine, GRAPHITE, GUNMETAL, .031, .042, refine=True)
    for i, (y, w, h) in enumerate([(1.604, .062, .027), (1.546, .051, .024),
                                      (1.492, .049, .023), (1.439, .048, .024),
                                      (1.379, .055, .026), (1.317, .051, .026),
                                      (1.255, .041, .026), (1.193, .035, .026),
                                      (1.130, .037, .027), (1.066, .042, .024)]):
        shell = octagon(0, y, w, h, .012)
        stamp(K, A, back, shell, INK, GRAPHITE, .036, .020, mat='rubber')
        stamp(K, A, back, A.shrink(shell, .87), GUNMETAL if i % 3 == 0 else GRAPHITE,
              STEEL, .047, .018, mat='steel')
        if i % 3 == 0:
            stamp(K, A, back, octagon(0, y+.004, w*.47, .007, .004), SEAL, STEEL,
                  .050, .008, mat='steel')
    for side in (-1, 1):
        diagonal = mirror([(.071, 1.454), (.161, 1.452), (.245, 1.395), (.217, 1.332),
                           (.176, 1.270), (.133, 1.226), (.112, 1.161), (.079, 1.161),
                           (.089, 1.257), (.130, 1.333), (.075, 1.405)], side)
        armor(K, A, back, diagonal, GRAPHITE, GUNMETAL, .033, .033, refine=True)
        for j in range(3):
            y, x = 1.350 - j*.043, .190 - j*.025
            line = mirror([(x+.019, y+.014), (x, y), (x-.013, y-.021)], side)
            seam(K, back, line, .036, INK, radius=.0033)
        scapula = mirror([(.080, 1.580), (.143, 1.617), (.204, 1.594), (.246, 1.550),
                          (.259, 1.463), (.233, 1.409), (.177, 1.366), (.141, 1.347),
                          (.103, 1.369), (.101, 1.445), (.070, 1.491)], side)
        armor(K, A, back, scapula, OLIVE_MID, OLIVE_EDGE, .047, .039, refine=True)
        panel = mirror([(.116, 1.563), (.164, 1.589), (.214, 1.558), (.231, 1.484),
                        (.211, 1.434), (.162, 1.397), (.136, 1.415), (.131, 1.485)], side)
        stamp(K, A, back, panel, OLIVE, OLIVE_EDGE, .054, .019, refine=True)
        yoke = mirror([(.155, 1.618), (.198, 1.605), (.241, 1.568), (.264, 1.519),
                       (.259, 1.468), (.240, 1.438), (.228, 1.451), (.234, 1.500),
                       (.213, 1.551), (.173, 1.579), (.148, 1.584)], side)
        stamp(K, A, back, yoke, GOLD_DARK, GOLD_EDGE, .060, .024, refine=True)
        insert = mirror([(.117, 1.512), (.144, 1.522), (.169, 1.504), (.166, 1.448),
                         (.140, 1.435), (.117, 1.456)], side)
        stamp(K, A, back, insert, GRAPHITE, GUNMETAL, .059, .014, mat='steel')
        for y in (1.467, 1.487, 1.507):
            seam(K, back, [(side*.126, y-.004), (side*.158, y+.005)],
                 .062, INK, radius=.0028)
        waist = mirror([(.131, 1.170), (.185, 1.197), (.205, 1.170), (.178, 1.126),
                        (.151, 1.019), (.106, 1.009), (.103, 1.053)], side)
        armor(K, A, back, waist, OLIVE, OLIVE_EDGE, .046, .035, refine=True)
    part('Segmented rear spine, scapular armor and waist tension rails')


def yoke(K, A, part):
    for side in (-1, 1):
        # Cross the bridge from the front pectoral to the trailing scapula.
        def web(u, v, d=0):
            x = side * (u + .022 * math.sin(v * math.pi))
            return Vector((x, 1.611 + .037 * math.sin(v*math.pi) - .29*(u-.157) + d,
                           .134 - v*.304))
        outline = [(.125, .02), (.175, 0), (.243, .062), (.266, .21), (.267, .74),
                   (.237, .98), (.167, 1.03), (.140, .92), (.132, .58)]
        stamp(K, A, web, outline, SEAL, GRAPHITE, .006, .041, mat='rubber', refine=True)
        for i in range(6):
            v = .075 + .153 * i
            poly = [(.140, v), (.195, v-.028), (.249, v+.008), (.254, v+.098),
                    (.233, v+.124), (.172, v+.115), (.143, v+.084)]
            stamp(K, A, web, poly, GOLD_DARK if i in (0, 5) else GOLD, GOLD_EDGE,
                  .016, .025, refine=True)
        keel = A.plane((side*.143, 1.645, -.074), (0, 0, side), (0, 1, 0), (side, 0, 0))
        fin = [(-.092, -.042), (-.082, .011), (-.057, .027), (-.027, .030),
               (.012, .022), (.042, -.011), (.061, -.042), (.028, -.065),
               (-.050, -.060)]
        armor(K, A, keel, fin, OLIVE, OLIVE_EDGE, .021, .032, refine=True)
    part('Gold segmented shoulder yoke and low rear collar fins')


def arm_surface(a, b, side, r0, r1):
    axis = (b - a).normalized()
    front = (Vector((0, 0, 1)) - axis * axis.z).normalized()
    outward = front.cross(axis) * side

    def surf(u, t, d=0):
        radius = r0 + (r1-r0) * t + d
        return a.lerp(b, t) + radius * (front * math.cos(u) + outward * math.sin(u))
    return surf


def shoulder(K, A, part, side, j):
    s = j['sx']
    sh, el = j['sh'], j['el']
    bone = 'arm' + side
    pivot = sh + Vector((s*.031, -.016, -.006))
    axis = Vector((s, -.15, 0)).normalized()

    K.rod(pivot-axis*.068, pivot+axis*.079, .116, .121, SEAL, bone,
          'rubber', segments=18, bevel=.008, edge=GRAPHITE)
    for i in range(3):
        K.band(pivot+axis*(.006 + i*.025), axis, .122, .120, .013, GRAPHITE,
               bone, 'steel', segments=18, bevel=.0028, edge=GUNMETAL)

    arm = arm_surface(sh, el, s, .112, .082)
    K.sweep([sh, sh.lerp(el,.44), sh.lerp(el,.81), el], [.108,.095,.087,.085],
            INK, bone, 'rubber', segments=18)
    # Outlined articulated pauldron sections are drawn in the curved upper-arm coordinates.
    if s < 0:
        poly = [(-1.03, -.01), (-.77, -.196), (-.24, -.290), (.23, -.310), (.84, -.304),
                (1.51, -.280), (2.05, -.242), (2.60, -.080), (2.79, .124),
                (2.57, .258), (2.17, .300), (1.60, .340), (1.19, .364),
                (.60, .307), (.30, .239), (-.37, .254), (-.82, .182)]
        armor(K, A, arm, poly, OLIVE_MID, OLIVE_EDGE, .040, .042, bone, True)
        cap = [(-.81, -.01), (-.59, -.167), (.03, -.248), (.72, -.251), (1.43, -.209),
               (2.13, -.154), (2.51, -.046), (2.51, .142), (2.00, .232),
               (1.43, .269), (1.11, .292), (.67, .227), (.39, .159),
               (-.23, .194), (-.62, .122)]
        stamp(K, A, arm, cap, OLIVE, OLIVE_EDGE, .051, .024, bone, refine=True)
        brow = [(-.44, -.142), (.06, -.218), (.74, -.222), (1.52, -.182),
                (1.96, -.135), (2.29, -.029), (1.93, -.056), (1.50, -.120),
                (.63, -.123), (.06, -.123), (-.48, -.076)]
        stamp(K, A, arm, brow, OLIVE_LIGHT, OLIVE_EDGE, .055, .014, bone, refine=True)
        slot = octagon(.18, .076, .097, .085, .035)
        stamp(K, A, arm, slot, INK, GRAPHITE, .055, .013, bone, 'rubber')
        seam(K, arm, [(.18,.119),(.18,.035)], .059, STEEL, bone, .0026)
        emblem = octagon(1.06, .162, .207, .081, .064)
        armor(K, A, arm, emblem, GRAPHITE, GUNMETAL, .059, .018, bone)
    else:
        # The left shell has a large inset side cap and a visible lower heel.
        poly = [(-.92, -.08), (-.52, -.228), (.02, -.249), (.63, -.245),
                (1.11, -.228), (1.83, -.206), (2.30, -.159), (2.70, -.057),
                (2.82, .119), (2.65, .375), (2.20, .435), (1.52, .454),
                (.89, .449), (.32, .395), (-.37, .371), (-.76, .239)]
        armor(K, A, arm, poly, GOLD_DARK, GOLD_EDGE, .036, .042, bone, True)
        cap = [(-.58, -.065),(-.18, -.176),(.37, -.193),(1.17, -.178),(1.82, -.143),
               (2.42, -.064),(2.57, .067),(2.47, .306),(1.92, .367),
               (1.22, .397),(.67, .362),(.04, .323),(-.39, .211)]
        stamp(K, A, arm, cap, GOLD, GOLD_EDGE, .048, .023, bone, refine=True)
        mark = octagon(1.44, .035, .65, .178, .077)
        stamp(K, A, arm, mark, SEAL, STEEL, .054, .014, bone, 'steel', refine=True)
        stamp(K, A, arm, A.shrink(mark, .74), GOLD_DARK, GOLD_EDGE, .063, .018, bone, refine=True)
        stamp(K, A, arm, A.shrink(mark, .50), GOLD_LIGHT, GOLD_EDGE, .069, .016, bone)
        for u in (.44, 2.45):
            screw(K, arm, u, .199, .052, .007, bone)
    hem = [(-.81,.285),(-.30,.278),(.20,.342),(.81,.386),(1.55,.412),(2.12,.368),
           (2.62,.320),(2.62,.447),(2.18,.484),(1.54,.528),(.64,.487),
           (.10,.449),(-.38,.383),(-.84,.376)]
    stamp(K, A, arm, hem, GOLD_DARK if s < 0 else GRAPHITE, GOLD_EDGE if s < 0 else STEEL,
          .025, .027, bone, refine=True)
    for u in (-.37, .27, .89, 1.51, 2.13):
        seam(K, arm, [(u,.365),(u+.033,.453)], .027, INK, bone, .003)
    sleeve = [(-.51,.43),(.23,.471),(1.04,.525),(1.91,.486),(2.46,.432),
              (2.50,.668),(2.15,.790),(1.57,.827),(.87,.797),(.27,.743),(-.44,.681)]
    armor(K,A,arm,sleeve,GRAPHITE,GUNMETAL,.015,.024,bone,True)
    for u in (.10,.70,1.27,1.85,2.36):
        seam(K,arm,[(u,.548),(u+.025,.667),(u+.09,.728)],.018,INK,bone,.0032)
    part(('Right olive' if s < 0 else 'Left gold') + ' pauldron, pivots and layered hem')

    elbow = 'elbow' + side
    hand = j['hand']
    fore = arm_surface(el, hand, s, .094, .109)
    K.sweep([el.lerp(hand,-.075), el.lerp(hand,.11), el.lerp(hand,.36), el.lerp(hand,.54)],
            [.100,.104,.105,.112], INK, elbow, 'rubber', segments=18)
    for pos in (.03,.12,.22):
        K.band(el.lerp(hand,pos), hand-el, .104, .105, .023, GRAPHITE,
               elbow, 'steel', segments=16, bevel=.003, edge=GUNMETAL)
    upper = [(-1.07,.42),(-.72,.279),(-.24,.224),(.27,.244),(.65,.340),
             (1.04,.378),(1.43,.317),(1.73,.207),(2.13,.191),(2.65,.336),
             (2.74,.641),(2.47,.758),(1.86,.817),(1.23,.851),(.51,.819),
             (-.14,.763),(-.83,.642)]
    armor(K, A, fore, upper, OLIVE_MID if s < 0 else GOLD_DARK, OLIVE_EDGE if s < 0 else GOLD_EDGE,
          .034, .044, elbow, True)
    face = [(-.79,.438),(-.42,.333),(-.04,.314),(.50,.424),(1.09,.489),
            (1.50,.431),(1.87,.281),(2.19,.284),(2.50,.400),(2.49,.621),
            (2.18,.718),(1.64,.771),(1.04,.793),(.47,.729),(-.12,.695),(-.67,.593)]
    stamp(K, A, fore, face, OLIVE if s < 0 else GOLD, OLIVE_EDGE if s < 0 else GOLD_EDGE,
          .047, .023, elbow, refine=True)

    face_guard = [(-.52,.499),(-.04,.458),(.51,.525),(.84,.606),(.68,.729),
                  (.32,.755),(-.17,.716),(-.53,.626)]
    stamp(K, A, fore, face_guard, GRAPHITE if s > 0 else '#587883', STEEL,
          .055, .017, elbow, 'steel', refine=True)
    seam(K, fore, [(.94,.565),(1.37,.538),(1.74,.470),(2.06,.401)], .051,
         SEAL, elbow, .0046)
    for u in (.84, 2.17):
        screw(K, fore, u, .658, .050, .008, elbow)

    if s > 0:
        # Two closed housings suggest the prop shapes on the plate, ending before the hand.
        for u, length in ((1.61, .87), (2.23, .78)):
            a, b = fore(u, .439, .046), fore(u, length, .047)
            K.rod(a, b, .027, .022, GUNMETAL, elbow, 'steel', segments=12, bevel=.004, edge=STEEL)
            K.band(a.lerp(b,.24), b-a, .029, .027, .012, INK, elbow, 'rubber', segments=12)
            K.band(a.lerp(b,.81), b-a, .025, .024, .010, GRAPHITE, elbow, 'steel', segments=12, edge=STEEL)
    part(('Right olive' if s < 0 else 'Left gold') + ' elbow gaiter and forearm guard')


def attachment(K, A, part):
    # The low cosmetic module cantilevers over the shoulder from the rear yoke.
    # Its outer-biased mount leaves the helmet volume and posing joint clear.
    stock = [(.190, 1.540, -.164), (.223, 1.570, -.198), (.305, 1.673, -.221),
             (.382, 1.736, -.201), (.426, 1.740, -.190)]
    K.sweep(stock, [.042, .043, .037, .028, .026], GRAPHITE, TORSO,
            'steel', segments=10, squash=.84)
    K.sweep([(.220, 1.547, -.190), (.261, 1.568, -.217),
             (.323, 1.650, -.241), (.360, 1.704, -.231)],
            [.013, .014, .012, .009], GOLD_DARK, TORSO, 'armor', segments=8)
    mount = A.plane((.384, 1.718, -.193), (0, 0, -1), (0, 1, 0), (1, 0, 0))
    pad = [(-.062,-.032),(-.043,.008),(.024,.019),(.049,.008),(.062,-.021),
           (.051,-.048),(-.047,-.049)]
    armor(K, A, mount, pad, GUNMETAL, STEEL, .039, .080)
    screw(K, mount, .027, -.016, .041, .012)

    # Streamlined rectangular receiver and two short surface pods from the source silhouette.
    origin, tip = Vector((.354, 1.763, -.262)), Vector((.447, 1.869, .154))
    axis = (tip-origin).normalized()
    vertical = (Vector((0,1,0)) - axis*axis.y).normalized()
    lateral = vertical.cross(axis)
    def case(u, height, d=0):
        return origin.lerp(tip,u) + vertical * height + lateral * d
    def sidewall(u, height, d=0):
        return case(u, height, .036+d)
    rings = []
    for u, h, w in [(0,.033,.029),(.08,.047,.045),(.23,.055,.055),(.61,.050,.051),
                     (.76,.039,.044),(.81,.030,.031)]:
        rings.append([case(u,y,x) for x,y in [(-w,-.65*h),(-.67*w,-h),(.67*w,-h),
                      (w,-.65*h),(w,.65*h),(.67*w,h),(-.67*w,h),(-w,.65*h)]])
    K.solid(rings,[INK,GRAPHITE,STEEL,GUNMETAL],TORSO,'steel', smooth=False)
    plate = [(.087,-.029),(.159,.018),(.241,.034),(.655,.034),(.754,.011),
             (.714,-.028),(.466,-.040),(.169,-.039)]
    armor(K, A, sidewall, plate, GUNMETAL, STEEL, .019, .026, refine=True)
    seam(K, sidewall, [(.245,.016),(.627,.016),(.706,.004)], .022, INK, radius=.004)
    for u in (.24,.34,.44,.54,.64):
        stamp(K,A,sidewall,[(u-.024,-.023),(u-.006,-.007),(u+.033,-.007),(u+.015,-.023)],
              GRAPHITE,STEEL,.023,.008,mat='steel')
    for h, x, u, r in ((.005, .005, 1, .028),(-.036,-.027,.91,.019),(.050,.005,.77,.020)):
        a = case(.53, h, x)
        b = case(u, h, x)
        K.rod(a, b, r, r*.71, GUNMETAL, TORSO, 'steel', segments=12, bevel=.004, edge=STEEL)
        K.band(b-axis*.010, axis, r*.79, r*.86, .015, GRAPHITE,
               TORSO, 'steel', segments=12, bevel=.002, edge=STEEL)
        K.rod(b-axis*.006,b+axis*.001,r*.50,r*.43,INK,TORSO,'steel',segments=10,bevel=.001)
    part('Shoulder attachment and rear yoke mount')


def model(K, A, shell, part, w):
    lining(K, A, part)
    chest(K, A, part)
    abdomen(K, A, part)
    dorsal(K, A, part)
    yoke(K, A, part)
    for side, joints in A.JOINTS.items():
        shoulder(K, A, part, side, joints)
    attachment(K, A, part)
