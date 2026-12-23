# Triple Lens Helm (helm/26)
# Sheet front 421 x 505 px, rear 342 x 323 px. The nominal shield measures
# 310 x 166 px. The source divides that area into three lavender elements.
#       Station       Y     half width   front Z    rear Z
#       crown        .579      .067       +.046      -.126
#       upper lens   .382      .218       +.269      -.256
#       middle lens  .317      .230       +.284      -.269
#       lower lens   .247      .213       +.282      -.256
#       chin         .034      .061       +.223      -.130
# Preserve the actual triple lens stack, the dark sable side panels and the
# two short, raked rear connectors evident in the source.
import math

COVERS = 'head'

GUN = '#3b484e'
SAGE = '#4b5b58'
EDGE = '#687775'
BLUE = '#355568'
STEEL = '#707e88'
BLACK = '#182027'

P = [
    (.025, .081, .160, -.098), (.060, .120, .202, -.142),
    (.107, .161, .220, -.178), (.163, .188, .228, -.216),
    (.214, .212, .230, -.244), (.268, .227, .224, -.259),
    (.320, .228, .219, -.265), (.377, .222, .218, -.259),
    (.431, .211, .200, -.246), (.479, .184, .171, -.221),
    (.522, .152, .129, -.188), (.553, .115, .081, -.151),
    (.575, .070, .035, -.104), (.586, .035, -.009, -.060),
    (.590, .008, -.026, -.038),
]


def shape(y):
    for a, b in zip(P, P[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return P[-1][1:]


def model(K, A, shell, part, w):
    def plate(f, outline, tint, depth=.025, edge=None, mat='helm'):
        A.panel(f, outline, tint, '', 0, depth, .0036, mat, edge)

    def trace(points, radius, tint, material='steel'):
        K.sweep(points, radius, tint, '', material, segments=6)

    def radial(a, y, offset=0):
        width, front, back = shape(y)
        s, c = math.sin(a), math.cos(a)
        return ((width + offset) * math.copysign(abs(s) ** .83, s), y,
                (front + back) / 2 + ((front - back) / 2 + offset) * math.copysign(abs(c) ** .82, c))

    def inner(p):
        return (-p.x * .085, -.006, -(p.z + .029) * .081)

    K.solid([[radial(math.tau * i / 36, y, -.006) for i in range(36)] for y, *_ in P],
            [BLACK], mat='rubber', smooth=True)
    A.loft([(-.013, .082, .087, 0, -.014), (.029, .104, .110, 0, -.020),
            (.092, .122, .132, 0, -.028)], BLACK, '', 'rubber', n=23)
    part('Pressure hood and compact head mount')

    def roof(a, r, d=0):
        y = .400 + .018 * abs(math.sin(a)) - .122 * (1 - math.cos(a)) / 2
        return radial(a, y + (.590 - y) * r, .016 + .024 * max(0, math.cos(a)) * (1 - r) + d)

    for side in (-1, 1):
        for a, b, tint in ((0, .34, GUN), (.359, .676, SAGE), (.694, 1.117, SAGE),
                           (1.139, 1.786, GUN), (1.808, 2.431, SAGE), (2.452, math.pi, GUN)):
            arc = [side * (a + (b - a) * i / 8) for i in range(9)]
            for lo, hi in ((0, .423), (.440, 1)):
                shell([[roof(a, lo + (hi - lo) * t, -.002 if t in (0, 1) else 0) for a in arc]
                       for t in (0, .054, .27, .54, .74, .91, 1)], tint, inner, mat='helm')
        trace([roof(side * a, .075, .001) for a in (0, .17, .34, .49, .64, .81, .95)], .0019, EDGE)
    part('Segmented dark-sage brow and crown panels')

    # Each optical cell has independent top and bottom boundaries, physical
    # thickness and a black gasket. Its leading edge projects over the next.
    for index, (y, height, width, front, tint) in enumerate([
        (.362, .049, .194, .269, '#776b9d'), (.298, .059, .202, .284, '#8e7caf'),
        (.228, .065, .191, .284, '#79659e')]):
        def lens(u, t, d=0):
            u_abs = abs(u)
            return (width * u, y + height * t + .021 * u_abs ** 2 + d * .05,
                    front - .083 * u_abs ** 2.9 + .012 * math.sin(math.pi * t) + d)

        us = [-1 + .10 * i for i in range(21)]
        shell([[lens(u, t, -.008) for u in us] for t in (-.11, .06, .77, 1.08)],
              BLACK, (0, 0, -.020), mat='rubber')
        shell([[lens(u, t, .005 if t in (.13, .86) else 0) for u in us]
               for t in (0, .13, .42, .68, .86, 1)], tint, (0, 0, -.013), mat='glass')
        trace([lens(u, .82, .005) for u in us[1:-1]], .0024, '#bcacd1', 'glass')
        if index < 2:
            for side in (-1, 1):
                shell([[lens(side * u, t, .006) for u in (.56, .595, .668, .69)]
                       for t in (.20, .42, .68, .83)], '#ab9bc8', (0, 0, -.006), mat='glass')
        part(('Top', 'Middle', 'Lower')[index] + ' lavender optical cell')

    def face(x, y, d=0):
        width, front, back = shape(y)
        ratio = min(.994, abs(x) / (width + .017))
        return (x, y, (front + back) / 2 + ((front - back) / 2 + .025)
                * (1 - ratio ** (2 / .83)) ** .41 + d)

    shell([[face(x * width, y, .006) for x in (-1,-.78,-.44,0,.44,.78,1)]
           for y,width in ((.046,.047),(.086,.072),(.114,.079),(.143,.086),
                           (.170,.089),(.195,.081),(.218,.073))],
          GUN,(0,0,-.022),mat='helm')
    for y in (.143, .119, .095):
        plate(lambda x, h, d: face(x, h, .008 + d), A.rect(0, y, .068, .010), BLACK, .013, EDGE)
    part('Central corrugated chin receiver')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, front, back = shape(y)
            mid, ext = (front + back) / 2, (front - back) / 2 + .016
            t = min(.994, abs(z - mid) / ext)
            return (side * ((width + .015) * (1 - t ** (2 / .82)) ** (.83 / 2) + d), y, z)

        plate(flank, [(.143, .135), (.166, .213), (.129, .272), (.056, .285),
                      (-.041, .261), (-.073, .191), (-.021, .125), (.077, .102)], SAGE, .028, EDGE)
        plate(lambda z, y, d: flank(z, y, .009 + d), [(.096, .152), (.113, .224), (.049, .258),
                      (-.007, .228), (-.018, .164), (.039, .126)], GUN, .019, EDGE)
        plate(flank, [(.086, .306), (.061, .395), (.009, .422), (-.108, .407),
                      (-.164, .353), (-.166, .245), (-.105, .208), (.024, .237)], GUN, .033, STEEL)
        plate(lambda z, y, d: flank(z, y, .019 + d),
              [(-.011, .385), (-.097, .377), (-.116, .352), (-.078, .321),
               (-.023, .326), (.006, .352)], BLUE, .022, STEEL)
        plate(flank, [(-.103, .191), (-.139, .254), (-.227, .255), (-.251, .207),
                      (-.204, .153), (-.149, .150)], BLUE, .026, EDGE)
        part(('Left' if side > 0 else 'Right') + ' cheek armor and blue temple receiver')

    def aft(x,h,d=0):
        y=.249+h
        width,fore,back=shape(y)
        q=min(.996,abs(x)/(width+.012))
        return (x,y,(fore+back)/2-((fore-back)/2+.017)*(1-q**(2/.83))**.41-d)
    shell([[aft(x * width,y) for x in (-1,-.80,-.43,0,.43,.80,1)]
           for y,width in ((-.105,.056),(-.064,.103),(-.023,.121),(.014,.133),(.048,.126),(.072,.110))],
          GUN,(0,0,.023),mat='helm')
    shell([[aft(x * width,y,.006) for x in (-1,-.82,-.45,0,.45,.82,1)]
           for y,width in ((-.074,.040),(-.047,.055),(-.024,.059),(-.006,.052))],
          BLACK,(0,0,.014),mat='helm')
    for y in (-.062, -.041, -.020):
        plate(lambda x, h, d: aft(x, h, .008 + d), A.rect(0, y, .084, .009), BLUE, .009, STEEL)
    for y, z, radius in ((.425, -.227, .037), (.343, -.270, .031)):
        first = (.072, y, z)
        last = (.081, y + .035, z - .067)
        K.rod(first, last, radius, radius * .78, GUN, mat='helm', segments=14)
        direction = (K.V(last) - K.V(first)).normalized()
        K.rod(K.V(last) - direction * .018, last, radius * .87, radius * .76, STEEL,
              mat='steel', segments=14, bevel=.002)
    part('Rear service grid and two short rear connectors')
