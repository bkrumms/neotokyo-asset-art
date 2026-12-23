# Glacier Shield Helm (helm/22)
# Hero outline about 775 x 862 px. The outlined front visible in the faint
# technical view is roughly 199 x 293 px, the shield about two-thirds of it.
#      Station          Y    half width   front Z    rear Z
#      green track     .599    .058        +.046      -.166
#      sloped brow     .438    .227        +.257      -.272
#      ice shield      .280    .231        +.300      -.292
#      shield foot     .127    .084        +.274      -.234
#      metal chin      .034    .051        +.219      -.123
# The only opaque sheet view is three-quarter front. Use the faint side and
# rear diagrams to infer paired aft wings and a stepped, clipped rear shell.
# Distinct elements are the ice shield, double plum swept fins and green track.
import math

COVERS = 'head'

INDIGO = '#4f4a6c'
PURPLE = '#49405c'
PURPLE_EDGE = '#736984'
GREEN = '#627f54'
GREEN_EDGE = '#94ac7b'
STEEL = '#69747d'
GUN = '#39424d'
INK = '#192332'
ICE = '#6097a8'

SECTIONS = [
    (.026, .083, .156, -.098), (.058, .115, .202, -.135), (.102, .153, .218, -.171),
    (.153, .180, .225, -.219), (.208, .206, .238, -.260), (.263, .225, .237, -.280),
    (.317, .237, .233, -.283), (.372, .235, .229, -.281), (.426, .213, .211, -.269),
    (.476, .187, .179, -.251), (.518, .158, .136, -.225), (.553, .125, .082, -.195),
    (.577, .085, .029, -.151), (.589, .043, -.022, -.091), (.594, .008, -.042, -.060),
]


def shape(y):
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return SECTIONS[-1][1:]


def model(K, A, shell, part, w):
    def plate(f, outline, tint, dep=.025, edge=None, mat='helm'):
        A.panel(f, outline, tint, '', 0, dep, .004, mat, edge)

    def trace(p, radius, tint, mat='steel'):
        K.sweep(p, radius, tint, '', mat, segments=6)

    def radial(a, y, d=0):
        width, front, back = shape(y)
        s, c = math.sin(a), math.cos(a)
        return ((width + d) * math.copysign(abs(s) ** .81, s), y,
                (front + back) / 2 + ((front - back) / 2 + d) * math.copysign(abs(c) ** .80, c))

    def inward(p):
        return (-p.x * .084, -.006, -(p.z + .043) * .081)

    rings = [[radial(math.tau * i / 36, y, -.005) for i in range(36)] for y, *_ in SECTIONS]
    K.solid(rings, [INK], mat='rubber', smooth=True)
    A.loft([(-.012, .083, .085, 0, -.015), (.031, .105, .111, 0, -.019),
            (.087, .121, .135, 0, -.025)], INK, '', 'rubber', n=24)
    part('Closed inner helmet and head socket')

    def crown(theta, t, d=0):
        y = .377 + .053 * math.sin(theta) ** 2 - .011 * (1 - math.cos(theta))
        y += (.594 - y) * t
        bow = .018 + .027 * max(0, math.cos(theta)) * (1 - t)
        return radial(theta, y, bow + d)

    for side in (-1, 1):
        for a, b, tint in ((0, .67, INDIGO), (.69, 1.33, INDIGO), (1.35, 2.18, PURPLE),
                            (2.20, math.pi, PURPLE)):
            cols = [side * (a + (b - a) * i / 10) for i in range(11)]
            shell([[crown(a, t, -.003 if t in (0, 1) else 0) for a in cols]
                   for t in (0, .061, .23, .42, .62, .78, .91, .98, 1)],
                  tint, inward, mat='helm')
        trace([crown(side * a, .071, .001) for a in (0, .23, .46, .69, .87, 1.02)],
              .00195, PURPLE_EDGE)
    part('Indigo crown with stepped inset seams')

    def track(x, y, sign, d=0):
        width, front, back = shape(y)
        v = min(.99, abs(x) / (width + .012))
        cur = (1 - v ** (2 / .81)) ** .40
        reach = (front - back) / 2 + .012 + max(0, .58 - y) * (.25 if sign > 0 else .10)
        return (x, y + .004, (front + back) / 2 + sign * reach * cur + sign * d)

    sections = [(y, 1) for y in (.393, .422, .451, .480, .510, .538, .561, .580, .594)]
    sections += [(y, -1) for y in (.580, .561, .538, .510, .480, .449, .421)]
    rows = []
    for y, sign in sections:
        w = min(.049, shape(y)[0] * .81)
        rows.append([track(x * w, y, sign, .009) for x in (-1, -.87, -.56, 0, .56, .87, 1)])
    shell(rows, GREEN, lambda p: (-p.x * .10, -.022, -(p.z + .045) * .14), mat='helm')
    for y, sign in (sections[3], sections[7], sections[12]):
        w = min(.046, shape(y)[0] * .79)
        trace([track(x * w, y, sign, .0095) for x in (-1, -.72, 0, .72, 1)], .0012, GREEN_EDGE)
    twice = A.plane(track(0, .393, 1, .010), up=(0, .83, -.49), out=(0, .49, .83))
    plate(twice, A.rect(0, 0, .063, .016), INK, .010, GUN)
    part('Segmented metallic green dorsal track and open latch')

    half = [((0, .116, .263), (0, .379, .288)), ((.047, .119, .267), (.058, .382, .277)),
            ((.073, .141, .250), (.102, .395, .260)), ((.110, .179, .229), (.141, .414, .236)),
            ((.144, .211, .205), (.167, .423, .211)), ((.171, .236, .173), (.191, .396, .185)),
            ((.194, .259, .137), (.205, .373, .153)), ((.204, .282, .105), (.205, .353, .104))]
    pairs = [tuple((-x, y, z) for x, y, z in pair) for pair in half[:0:-1]] + half

    def lens(pair, t, d=0):
        a, b = pair
        x, y, z = (p + (q - p) * t for p, q in zip(a, b))
        return (x + d * 1.7 * x, y, z + .015 * max(0, 1 - abs(2 * t - .86)) + d * (1 - 2.8 * abs(x)))

    gasket = ([lens(pair, 0, -.006) for pair in pairs] + [lens(pair, 1, -.006) for pair in reversed(pairs)] +
              [lens(pairs[0], 0, -.006)])
    trace(gasket, .0095, INK, 'rubber')
    shell([[lens(pair, t) for pair in pairs] for t in (0, .06, .17, .36, .59, .82, .946, 1)],
          ICE, (0, 0, -.013), mat='glass', smooth=False)
    for side in (-1, 1):
        src = 4 if side < 0 else 10
        wing = [pairs[src - 1], pairs[src], pairs[src + 1]]
        shell([[lens(p, t, .0018) for p in wing] for t in (.06, .23, .52, .79, .96)],
              '#84b5c3', (0, 0, -.005), mat='glass', smooth=False)
    trace([lens(p, .028, .0020) for p in pairs[1:-1]], .0023, '#b0d9db', 'glass')
    part('Broad faceted glacier shield and differentiated reflections')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, fore, back = shape(y)
            mid, ext = (fore + back) / 2, (fore - back) / 2 + .020
            c = min(.995, abs((z - mid) / ext))
            return (side * ((width + .014) * (1 - c ** (2 / .8)) ** (.81 / 2) + d), y, z)

        plate(flank, [(.129, .317), (.111, .390), (.055, .408), (-.045, .400),
                      (-.149, .379), (-.249, .365), (-.301, .317), (-.271, .278),
                      (-.152, .261), (-.045, .253), (.057, .264)], PURPLE, .036, PURPLE_EDGE)
        plate(lambda z, y, d: flank(z, y, .012 + d),
              [(.108, .296), (.068, .327), (-.063, .314), (-.209, .295),
               (-.256, .273), (-.209, .231), (-.106, .214), (.016, .226), (.087, .243)],
              INDIGO, .028, PURPLE_EDGE)
        plate(lambda z, y, d: flank(z, y, .016 + d),
              [(-.166, .408), (-.197, .460), (-.224, .487), (-.251, .455),
               (-.275, .419), (-.275, .391), (-.231, .377)], PURPLE, .035, PURPLE_EDGE)
        plate(lambda z, y, d: flank(z, y, .018 + d),
              [(.177, .373), (.166, .416), (.113, .452), (.092, .421), (.114, .391), (.152, .363)],
              GREEN, .024, GREEN_EDGE)
        shell([[flank(z, y, .017) for z in (.108, .119, .133, .150, .162)]
               for y in (.209, .223, .254, .286, .321, .339)],
              GUN, (-side * .024, -.004, 0), mat='helm')
        for i in range(4):
            plate(lambda z, y, d: flank(z, y, .019 + d), A.rect(.134, .320 - i * .033, .026, .016),
                  INK, .016, GUN)

        low = [(.048, .036, .219), (.084, .042, .212), (.125, .062, .188),
               (.157, .087, .153), (.185, .104, .099), (.207, .125, .039),
               (.221, .142, -.032), (.222, .160, -.106), (.207, .192, -.172)]
        high = [(.048, .125, .263), (.092, .134, .241), (.131, .166, .220),
                (.169, .191, .176), (.198, .209, .121), (.224, .239, .066),
                (.243, .253, -.011), (.243, .267, -.083), (.222, .285, -.153)]

        def rail(t, d=0):
            return [(side * (x + (a - x) * t + d), y + (b - y) * t, z + (c - z) * t)
                    for (x, y, z), (a, b, c) in zip(low, high)]
        shell([rail(t, d) for t, d in ((0, -.001), (.10, .005), (.48, .005), (.89, .004), (1, -.001))],
              INDIGO, inward, mat='helm')
        trace(rail(.89, .005), .002, PURPLE_EDGE)
        part(('Left' if side > 0 else 'Right') + ' swept side fins and lower shield rails')

    chin = A.plane((0, .078, .251), up=(0, .975, .22), out=(0, -.22, .975))
    plate(chin, [(-.061, .053), (.061, .053), (.054, -.036), (.033, -.050),
                 (-.033, -.050), (-.054, -.036)], GUN, .029, STEEL)
    for y in (.029, .005, -.019):
        plate(lambda x, h, d: chin(x, h, .006 + d), A.rect(0, y, .091, .012), INK, .010, GUN)
    part('Three slotted silver chin vents')

    def aft(x,h,d=0):
        y=.264+h
        width,fore,back=shape(y)
        q=min(.996,abs(x)/(width+.012))
        return (x,y,(fore+back)/2-((fore-back)/2+.016)*(1-q**(2/.81))**.40-d)
    shell([[aft(x * width,y) for x in (-1,-.81,-.45,0,.45,.81,1)]
           for y,width in ((-.099,.068),(-.067,.101),(-.045,.121),(.011,.139),(.047,.134),(.077,.119))],
          GUN,(0,0,.023),mat='helm')
    for y, width in ((.033, .149), (.006, .132), (-.023, .113), (-.047, .085)):
        shell([[aft(x * width / 2, y + h, .002) for x in (-1,-.80,-.47,0,.47,.80,1)]
               for h in (-.006,0,.006)], INK, (0,0,.011), mat='rubber')
    part('Inferred rear closure and lower grille')
