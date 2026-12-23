# Cyclops Raptor Helm (helm/20)
# Front 233 x 303 px, side 309 x 301 px. The central lens is roughly 71 px
# across in front. The source protrudes about 20 px beyond the brow plane.
#      Station       Y    half width   front Z    rear Z
#      crown        .584    .059        +.080      -.112
#      cyclops      .440    .216        +.361      -.238
#      visor        .302    .233        +.273      -.267
#      pointed jaw  .093    .129        +.238      -.203
#      chin tip     .035    .051        +.226      -.126
# A proud teal lens anchors the brow; wine-violet brow fins surround a second
# recessed optic and the segmented indigo side shell closes on a rear spine.
import math

COVERS = 'head'
INDIGO = '#424163'
INDIGO_EDGE = '#686785'
WINE = '#54374f'
WINE_EDGE = '#87627d'
GUN = '#39434e'
STEEL = '#6e7881'
BLACK = '#191f28'

SHAPE = [
    (.022, .080, .157, -.091), (.056, .114, .202, -.120),
    (.103, .154, .218, -.167), (.153, .181, .224, -.210),
    (.210, .203, .232, -.240), (.261, .218, .235, -.262),
    (.317, .221, .235, -.275), (.374, .217, .231, -.276),
    (.430, .203, .216, -.262), (.482, .183, .178, -.231),
    (.523, .149, .123, -.191), (.555, .112, .078, -.147),
    (.578, .068, .030, -.101), (.588, .030, -.007, -.062),
    (.591, .007, -.029, -.048),
]


def at(y):
    for a, b in zip(SHAPE, SHAPE[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return SHAPE[-1][1:]


def model(K, A, shell, part, w):
    K.R.MATERIALS['raptor_lens'] = (.20, .13, '#32dfc0', .66)

    def plate(f, outline, color, depth=.025, edge=None, material='helm'):
        A.panel(f, outline, color, '', 0, depth, .004, material, edge)

    def trace(points, radius, color, mat='steel'):
        K.sweep(points, radius, color, '', mat, segments=6)

    def radial(a, y, d=0):
        width, fore, back = at(y)
        s, c = math.sin(a), math.cos(a)
        return ((width + d) * math.copysign(abs(s) ** .86, s), y,
                (fore + back) / 2 + ((fore - back) / 2 + d) * math.copysign(abs(c) ** .78, c))

    def inside(p):
        return (-p.x * .075, -.006, -(p.z + .033) * .084)

    K.solid([[radial(i * math.tau / 36, y, -.005) for i in range(36)] for y, *_ in SHAPE],
            [BLACK], mat='rubber', smooth=True)
    A.loft([(-.014, .086, .084, 0, -.013), (.027, .101, .110, 0, -.022),
            (.090, .125, .131, 0, -.026)], BLACK, '', 'rubber', n=22)
    part('Closed rigid pressure shell')

    def crown(a, r, d=0):
        lower = .346 + .080 * math.sin(a) ** 2 + .045 * (1 - math.cos(a))
        y = lower + (.591 - lower) * r
        flare = .014 + .023 * max(0, math.cos(a)) * (1 - r)
        return radial(a, y, flare + d)

    for side in (-1, 1):
        for a, b, color in ((0, .497, INDIGO), (.51, .89, INDIGO), (.906, 1.41, '#4e4b70'),
                            (1.430, 2.31, INDIGO), (2.329, math.pi, INDIGO)):
            run = [side * (a + (b - a) * i / 8) for i in range(9)]
            shell([[crown(a, r, -.003 if r in (0, 1) else 0) for a in run]
                   for r in (0, .073, .30, .54, .73, .88, .97, 1)], color, inside, mat='helm')
        trace([crown(side * a, .055, .001) for a in (0, .17, .32, .50, .66, .83, .99, 1.14)],
              .0021, INDIGO_EDGE)
    part('Swept plates and lowered indigo brow')

    def face(x, y, d=0):
        width, fore, back = at(y)
        edge = min(.996, abs(x) / (width + .019))
        return (x, y, (fore + back) / 2 + ((fore - back) / 2 + .027) * (1 - edge ** (2 / .86)) ** .39 + d)

    lens = [(-.043, .116), (-.088, .189), (-.154, .269), (-.176, .319),
            (-.167, .352), (-.120, .361), (-.073, .322), (0, .319), (.073, .322),
            (.120, .361), (.167, .352), (.176, .319), (.154, .269), (.088, .189), (.043, .116)]
    plate(face, lens, BLACK, .027, GUN, 'rubber')
    plate(lambda x, y, d: face(x, y, .013 + d), A.shrink(lens, .886), '#326c69',
          .016, '#73b3ad', 'glass')
    for side in (-1, 1):
        trace([face(side * x, y, .015) for x, y in ((.026, .123), (.047, .187), (.079, .257),
               (.132, .307), (.151, .336))], .0030, '#4da895', 'raptor_lens')
    cap = [(-.063, .112), (-.039, .131), (.039, .131), (.063, .112),
           (.038, .062), (.023, .035), (-.023, .035), (-.038, .062)]
    plate(lambda x, y, d: face(x, y, .009 + d), cap, WINE, .026, WINE_EDGE)
    plate(lambda x, y, d: face(x, y, .015 + d), A.shrink(cap, .69), GUN, .020, STEEL)
    part('Angular teal visor and pointed chin plate')

    def barrel(base, axis, radius, size):
        start, normal = K.V(base), K.V(axis).normalized()
        for a, b, outer, inner, color in ((-.018, .013, 1.12, 1.09, BLACK),
                                         (0, .034, 1.04, 1.01, GUN), (.026, .053, 1, .91, STEEL),
                                         (.043, .059, .84, .81, BLACK)):
            K.rod(start + normal * (a * size), start + normal * (b * size), radius * outer,
                  radius * inner, color, mat='steel', segments=20, bevel=.0020)
        center = start + normal * (.061 * size)
        K.torus(center, normal, radius * .76, .0029, '#4c978f', mat='steel')
        # Convex disk aligned to the barrel rather than painted on the bezel.
        K.rod(center - normal * .004, center + normal * (.008 * size), radius * .72,
              radius * .62, '#488f83', mat='raptor_lens', segments=22, bevel=.002)
        K.rod(center + normal * (.007 * size), center + normal * (.013 * size), radius * .50,
              radius * .34, '#83dcc2', mat='raptor_lens', segments=16, bevel=.0018)

    saddle = A.plane((0, .427, .254), up=(0, .94, -.342), out=(0, .342, .94))
    plate(saddle, [(-.086, .022), (-.056, .067), (.056, .067), (.086, .022),
                   (.069, -.042), (.038, -.058), (-.038, -.058), (-.069, -.042)],
          INDIGO, .045, INDIGO_EDGE)
    barrel((0, .429, .252), (0, .10, 1), .065, 1.47)
    part('Proud central cyclops scanner and machined collar')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, fore, back = at(y)
            mid, extent = (fore + back) / 2, (fore - back) / 2 + .013
            v = min(.996, abs((z - mid) / extent))
            return (side * ((width + .013) * (1 - v ** (2 / .78)) ** (.86 / 2) + d), y, z)

        brow = [(.168, .367), (.172, .423), (.129, .464), (.045, .507), (-.055, .524),
                (-.161, .502), (-.191, .469), (-.123, .423), (-.040, .378), (.059, .345), (.129, .342)]
        plate(flank, brow, WINE, .025, WINE_EDGE)
        aperture = [(.137, .388), (.092, .429), (.017, .444), (-.049, .425),
                    (-.018, .395), (.052, .369), (.107, .363)]
        plate(lambda x, y, d: flank(x, y, .011 + d), aperture, BLACK, .020, GUN, 'rubber')
        point = flank(.082, .398, .016)
        barrel(point, (side, .04, .13), .022, .17)
        trace([flank(z, y, .011) for z, y in ((.138, .435), (.096, .466),
               (.034, .491), (-.030, .499))], .0021, '#5ab2a0', 'raptor_lens')
        barrel((side * .211, .315, -.066), (side, .03, -.07), .060, .69)

        # Cheek rails converge below the two side light housings.
        outline = [(.186, .244), (.162, .313), (.113, .319), (.074, .278),
                   (.039, .210), (.075, .154), (.125, .147), (.167, .192)]
        plate(lambda z, y, d: flank(z, y, .008 + d), outline, INDIGO, .027, INDIGO_EDGE)
        plate(flank, [(-.153, .319), (-.188, .391), (-.237, .402), (-.260, .362),
                      (-.259, .291), (-.224, .224), (-.174, .189), (-.133, .220)],
              INDIGO, .025, INDIGO_EDGE)
        low = [(.050, .042, .216), (.086, .058, .209), (.126, .084, .188),
               (.162, .109, .143), (.189, .131, .090), (.207, .151, .025),
               (.211, .174, -.048), (.194, .194, -.112)]
        high = [(.048, .102, .253), (.090, .114, .232), (.137, .140, .204),
                (.171, .166, .155), (.202, .192, .095), (.220, .204, .027),
                (.224, .224, -.043), (.208, .243, -.109)]
        shell([[(side * (x + (a - x) * t + .003 * math.sin(math.pi * t)),
                 y + (b - y) * t, z + (c - z) * t)
                for (x, y, z), (a, b, c) in zip(low, high)] for t in (0, .11, .49, .89, 1)],
              INDIGO, inside, mat='helm')
        for i in range(4):
            z, y = .027 + .021 * i, .156 + .021 * i
            plate(lambda z, y, d: flank(z, y, .004 + d), A.rect(z, y, .018, .008),
                  GUN, .011, STEEL)
        part(('Left' if side > 0 else 'Right') + ' raptor brow fin, cheek armor and side optics')

    def rear(x, y, d=0):
        width, front, back = at(y)
        v = min(.996, abs(x) / (width + .011))
        return (x, y, (front + back) / 2 - ((front - back) / 2 + .011) * (1 - v ** (2 / .86)) ** .39 - d)

    plate(rear, [(-.095, .445), (.095, .445), (.132, .374), (.111, .266), (.074, .215),
                 (.053, .143), (-.053, .143), (-.074, .215), (-.111, .266), (-.132, .374)],
          GUN, .031, STEEL)
    for y, width in ((.283, .072), (.252, .061), (.218, .047), (.177, .031)):
        plate(lambda x, h, d: rear(x, h, .007 + d), A.rect(0, y, width * 2, .022),
              BLACK, .018, GUN)
    barrel((0, .394, -.265), (0, 0, -1), .039, .48)
    part('Rear service spine, nape shields and locator lens')
