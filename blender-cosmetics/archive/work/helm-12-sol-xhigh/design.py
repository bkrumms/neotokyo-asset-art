# Bitzball Guard Helm (helm/12)
# Front 356 x 447 px and profile 485 x 446 px. The violet lens is 275 px
# across and about 147 px tall. The central red crown stripe is about 122 px.
#       Station       Y    half width   front Z    rear Z
#       upper crest   .588    .073       +.054      -.135
#       crown lip     .385    .227       +.272      -.276
#       violet lens   .296    .215       +.287      -.285
#       green jaw     .168    .238       +.282      -.255
#       steel cage    .062    .152       +.351      -.198
# The sheet's enclosed respirator differs from the source's exposed, silver
# face cage. Keep the cage and violet shield separate, and carry the sheet's
# green cheek rails, purple couplers and mechanical rear into them.
import math

COVERS = 'head'
RED = '#8f3d3b'
RED_EDGE = '#c17667'
BLUE = '#304c73'
TEAL = '#3a6775'
GREEN = '#566b47'
GREEN_EDGE = '#859476'
VIOLET = '#574572'
STEEL = '#7b8588'
EDGE = '#a8ada9'
DARK = '#323c42'
INK = '#171e24'

SECTIONS = [
    (.034, .095, .174, -.121), (.071, .148, .222, -.188),
    (.128, .188, .238, -.232), (.181, .218, .240, -.261),
    (.236, .233, .231, -.277), (.295, .238, .233, -.287),
    (.357, .232, .227, -.279), (.416, .223, .221, -.263),
    (.474, .204, .185, -.233), (.523, .170, .147, -.195),
    (.557, .129, .091, -.158), (.579, .080, .043, -.110),
    (.591, .036, -.007, -.072), (.594, .008, -.031, -.051),
]


def shape(y):
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return SECTIONS[-1][1:]


def model(K, A, shell, part, w):
    def plate(f, outline, tint, dep=.020, edge=None, mat='helm'):
        A.panel(f, outline, tint, '', 0, dep, .0032, mat, edge)

    def trace(path, radius, color, mat='steel', n=6):
        K.sweep(path, radius, color, '', mat, segments=n)

    def get(a, y, d=0):
        w, front, back = shape(y)
        s, c = math.sin(a), math.cos(a)
        return ((w + d) * math.copysign(abs(s) ** .79, s), y,
                (front + back) / 2 + ((front - back) / 2 + d) * math.copysign(abs(c) ** .72, c))

    def inward(p):
        return (-p.x * .087, -.004, -(p.z + .035) * .079)

    rings = [[get(i * math.tau / 36, y, -.006) for i in range(36)] for y, *_ in SECTIONS]
    K.solid(rings, [INK], mat='rubber', smooth=True)
    A.loft([(-.013, .086, .085, 0, -.015), (.027, .107, .109, 0, -.023),
            (.086, .127, .138, 0, -.031)], INK, '', 'rubber', n=24)
    part('Closed sport impact liner and neck pivot')

    def crown(a, t, depth=0):
        y = .373 - .081 * (1 - math.cos(a)) / 2 + .012 * abs(math.sin(a))
        y += (.594 - y) * t
        return get(a, y, .014 + .019 * (1 - t) * max(0, math.cos(a)) + depth)

    for side in (-1, 1):
        for angle_a, angle_b in ((.486, .805), (.829, 1.575), (1.60, 2.32), (2.345, 2.668)):
            columns = [side * (angle_a + (angle_b - angle_a) * i / 5) for i in range(6)]
            shell([[crown(a, t, -.003 if t in (0, 1) else 0) for a in columns]
                   for t in (0, .064, .260, .480, .69, .847, .952, 1)],
                  TEAL if side > 0 else BLUE, inward, mat='helm', smooth=False)
        for a in (.53, .855, 1.49, 1.67, 2.25, 2.57):
            for t in (.13, .59):
                point = K.V(crown(side * a, t, .001))
                axis = K.V((side * math.sin(a), .43, math.cos(a))).normalized()
                K.rod(point - .004 * axis, point + .0017 * axis, .004, .0035, STEEL,
                      mat='steel', segments=8, bevel=.0005)
    part('Panelled navy and teal crown with pin fasteners')

    def stripe(x, y, direction, depth=0):
        w, front, back = shape(y)
        c = max(.002, 1 - (abs(x) / (w + .014)) ** (2 / .79)) ** .36
        ext = .018 + .022 * max(0, (.59 - y) / .21) if direction > 0 else .019
        return (x, y, (front + back) / 2 + direction * ((front - back) / 2 + ext + depth) * c)

    track = [(y, 1) for y in (.365, .389, .422, .462, .497, .532, .563, .582, .594)]
    track += [(y, -1) for y in (.582, .563, .532, .497, .462, .422, .382, .344, .292)]
    shell([[stripe(x * min(.098, shape(y)[0] * .82), y, sign) for x in (-1, -.94, -.65, 0, .65, .94, 1)]
           for y, sign in track], RED, inward, mat='helm')
    for side in (-1, 1):
        trace([stripe(side * min(.093, shape(y)[0] * .76), y, sign, .002) for y, sign in track],
              .0018, RED_EDGE)
    part('Continuous crimson crown stripe')

    half = [((0, .248, .269), (0, .358, .280)), ((.052, .249, .268), (.055, .358, .277)),
            ((.081, .227, .252), (.089, .366, .268)), ((.110, .218, .236), (.117, .378, .254)),
            ((.139, .229, .214), (.156, .375, .228)), ((.167, .244, .187), (.186, .365, .202)),
            ((.189, .263, .148), (.209, .352, .163)), ((.206, .286, .109), (.219, .337, .114))]
    half = [tuple((-x, y, z) for x, y, z in pair) for pair in half[:0:-1]] + half

    def lens(pair, ratio, offset=0):
        a, b = pair
        x, y, z = (p + (q - p) * ratio for p, q in zip(a, b))
        return (x + x * offset * 1.9, y, z + .011 * math.sin(math.pi * ratio) + offset * (1 - 2 * abs(x)))

    seal = ([lens(pair, 0, -.005) for pair in half] + [lens(pair, 1, -.005) for pair in reversed(half)] +
            [lens(half[0], 0, -.005)])
    trace(seal, .0095, DARK, 'rubber')
    shell([[lens(pair, t) for pair in half] for t in (0, .10, .29, .51, .75, .91, 1)],
          '#483567', (0, 0, -.011), mat='glass')
    shell([[lens(pair, t, .0012) for pair in half] for t in (.026, .078, .118)],
          '#674d90', (0, 0, -.004), mat='glass')
    for i in (3, 5, 9, 11):
        trace([lens(half[i], t, .002) for t in (.12, .19, .39, .61, .81, .94)], .0020, '#9b79cb', 'glass')
    part('Separate faceted violet optical shield')

    for side in (-1, 1):
        def side_panel(z, y, d=0):
            width, fore, back = shape(y)
            mid, ext = (fore + back) / 2, (fore - back) / 2 + .016
            p = min(.994, abs((z - mid) / ext))
            return (side * ((width + .012) * (1 - p ** (2 / .72)) ** (.79 / 2) + d), y, z)

        plate(side_panel, [(.212, .207), (.199, .252), (.137, .278), (.055, .267),
                           (-.087, .282), (-.151, .249), (-.157, .192), (-.095, .133),
                           (-.017, .107), (.098, .117), (.173, .155)], GREEN, .030, GREEN_EDGE)
        for z, y in ((.122, .204), (-.083, .240)):
            socket = [(z - .031, y - .048), (z + .024, y - .038), (z + .035, y + .033),
                      (z + .017, y + .052), (z - .023, y + .047)]
            plate(lambda z, y, d: side_panel(z, y, .011 + d),
                  socket, VIOLET, .021, '#8b789e')
            plate(lambda z, y, d: side_panel(z, y, .014 + d), A.shrink(socket, .72),
                  '#44365c', .012, '#70628a')
        trace([side_panel(z, y, .009) for z, y in ((.218, .128), (.153, .126),
               (.099, .140), (.038, .154), (-.031, .156), (-.096, .173), (-.154, .202))],
              .0091, STEEL, 'steel', 8)
        for a, b, ra, rb, c in ((.219, .242, .051, .049, DARK), (.234, .255, .043, .040, STEEL),
                                (.248, .256, .032, .031, TEAL)):
            K.rod((side * a, .358, -.021), (side * b, .358, -.021), ra, rb, c,
                  mat='steel', segments=12, bevel=.0018)
        part(('Left' if side > 0 else 'Right') + ' green cheek plating, violet couplers and side loop')

    frame = [
        ((0, .218, .333), (0, .061, .354)), ((.050, .218, .334), (.049, .062, .350)),
        ((.089, .216, .323), (.092, .066, .329)), ((.128, .211, .309), (.128, .075, .305)),
        ((.163, .209, .281), (.155, .084, .271)), ((.193, .207, .246), (.178, .107, .231)),
        ((.208, .209, .212), (.196, .125, .206)),
    ]
    frame = [tuple((-x, y, z) for x, y, z in pair) for pair in frame[:0:-1]] + frame

    def grille(pair, t):
        return tuple(a + (b - a) * t for a, b in zip(*pair))

    for t, width in ((0, .0072), (.28, .0066), (1, .0084)):
        trace([grille(pair, t) for pair in frame], width, STEEL, 'steel', 8)
    for i in (0, 2, 4, 6, 8, 10, 12):
        trace([grille(frame[i], t) for t in (0, .17, .46, .74, 1)], .0078, DARK, 'steel', 8)
    for side in (-1, 1):
        patch = [
            [(side * .198, .121, .209), (side * .220, .130, .177), (side * .231, .137, .140)],
            [(side * .212, .153, .218), (side * .235, .163, .179), (side * .245, .169, .139)],
            [(side * .215, .208, .212), (side * .236, .212, .177), (side * .246, .221, .142)],
            [(side * .209, .221, .205), (side * .229, .228, .173), (side * .237, .233, .141)],
        ]
        shell(patch, DARK, (-side * .025, -.004, -.007), mat='helm')
        K.rod((side * .198, .210, .179), (side * .208, .209, .212), .012, .010, STEEL,
              mat='steel', segments=10, bevel=.0013)
        K.rod((side * .182, .120, .177), (side * .197, .125, .205), .010, .008, DARK,
              mat='steel', segments=10, bevel=.0013)
    def chin(x,y,d=0):
        w,f,b = shape(y)
        q = min(.996, abs(x)/(w+.012))
        return (x,y,(f+b)/2+((f-b)/2+.014)*(1-q**(2/.79))**.36+d)
    shell([[chin(t*width,y) for t in (-1,-.79,-.49,0,.49,.79,1)]
           for y,width in ((.083,.050),(.098,.060),(.119,.063),(.134,.057),(.147,.042))],
          DARK,(0,0,-.022),mat='helm')
    for y in (.101,.117,.133):
        plate(lambda x, h, d: chin(x, h, .002 + d), A.rect(0, y, .064, .007), INK, .008, DARK)
    part('Open steel face cage and cheek pins')

    def rear(x, h, d=0):
        y = .236 + h
        width, fore, back = shape(y)
        c = max(.003, 1 - (abs(x) / (width + .010)) ** (2 / .79)) ** .36
        return (x, y, (fore + back) / 2 - ((fore - back) / 2 + .009) * c - d)

    plate(rear, [(-.114, .059), (.114, .059), (.118, -.068), (.077, -.127),
                (-.077, -.127), (-.118, -.068)], DARK, .024, STEEL)
    K.rod((0, .170, -.236), (0, .170, -.272), .064, .060, STEEL, mat='steel', segments=20)
    K.rod((0, .170, -.268), (0, .170, -.285), .046, .041, DARK, mat='steel', segments=18)
    for side in (-1, 1):
        trace([(side * .135, .239, -.251), (side * .148, .191, -.244),
               (side * .124, .135, -.242), (side * .089, .106, -.251)], .012, STEEL, 'steel', 8)
    part('Rear gearbox and paired outlet hoses')
