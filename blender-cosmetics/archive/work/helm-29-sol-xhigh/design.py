# Red Recon Scope (helm/29)
# The main profile is about 475 x 558 px, including the twin fins. The front
# and rear show a head width of roughly 217 px against 281 px crown height.
#      Station          Y    half width   front Z    rear Z
#      twin fin top    .689    .230        -.208      -.315
#      upper shell     .565    .092        +.093      -.155
#      red bill        .390    .215        +.317      -.261
#      monocular       .311    .228        +.342      -.270
#      chin            .042    .072        +.228      -.132
# Preserve the icon's single raised green scope and red bill. The generated
# continuous green wrap and blue bill differ from that identity. The twin
# blue-grey fins anchor to circular rear temple plates and a closed rear shell.
import math

COVERS = 'head'

SLATE = '#45566b'
EDGE = '#74828b'
RED = '#8c4238'
RED_EDGE = '#af6f5c'
GUN = '#3c4650'
STEEL = '#8794a2'
BLACK = '#1c232a'

S = [
    (.026, .091, .174, -.093), (.068, .132, .215, -.147),
    (.114, .169, .224, -.183), (.173, .193, .232, -.221),
    (.228, .217, .231, -.252), (.283, .232, .230, -.271),
    (.337, .234, .225, -.274), (.392, .229, .219, -.267),
    (.448, .206, .198, -.246), (.496, .179, .157, -.211),
    (.533, .147, .112, -.176), (.561, .111, .068, -.135),
    (.583, .062, .026, -.093), (.595, .008, -.030, -.050),
]


def section(y):
    for a, b in zip(S, S[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return S[-1][1:]


def model(K, A, shell, part, w):
    K.R.MATERIALS['recon_lens'] = (.20, .12, '#61de66', .72)

    def plate(f, points, tint, dep=.022, edge=None, mat='helm'):
        A.panel(f, points, tint, '', 0, dep, .0041, mat, edge)

    def trace(points, radius, tint, mat='steel'):
        K.sweep(points, radius, tint, '', mat, segments=6)

    def radial(a, y, d=0):
        w, fore, back = section(y)
        s, c = math.sin(a), math.cos(a)
        return ((w + d) * math.copysign(abs(s) ** .81, s), y,
                (fore + back) / 2 + ((fore - back) / 2 + d) * math.copysign(abs(c) ** .80, c))

    def inward(p):
        return (-p.x * .084, -.007, -(p.z + .035) * .076)

    K.solid([[radial(math.tau * i / 36, y, -.005) for i in range(36)] for y, *_ in S],
            [BLACK], mat='rubber', smooth=True)
    A.loft([(-.014, .087, .084, 0, -.016), (.029, .105, .111, 0, -.019),
            (.086, .124, .135, 0, -.026)], BLACK, '', 'rubber', n=24)
    part('Inner scout helmet and head socket')

    def crown(a, h, d=0):
        base = .404 + .022 * abs(math.sin(a)) - .113 * (1 - math.cos(a)) / 2
        return radial(a, base + (.595 - base) * h, .016 + d)

    for side in (-1, 1):
        for a, b in ((0, .498), (.514, 1.08), (1.10, 1.73), (1.745, 2.39), (2.411, math.pi)):
            cols = [side * (a + (b - a) * i / 8) for i in range(9)]
            shell([[crown(a, h, -.003 if h in (0, 1) else 0) for a in cols]
                   for h in (0, .072, .29, .54, .74, .89, .979, 1)],
                  SLATE, inward, mat='helm')
    part('Blue-grey crown plating and seated lower edges')

    def bill(a, t, d=0):
        s, c = math.sin(a), math.cos(a)
        return ((.214 + .011 * t) * s, .420 - .052 * t + .030 * abs(s) + d,
                -.005 + (.256 + .081 * t) * c ** .71)

    arc = [i * 1.30 / 24 for i in range(-24, 25)]
    shell([[bill(a, t) for a in arc] for t in (0, .048, .19, .44, .70, .92, 1)], RED,
          (0, -.029, -.018), mat='helm')
    trace([bill(a, .94, .001) for a in arc], .0022, RED_EDGE)
    trace([bill(a, .98, -.014) for a in arc], .0052, GUN)
    part('Projecting crimson visor bill with graphite underside')

    def face(x, y, d=0):
        w, fore, back = section(y)
        span = min(.997, abs(x) / (w + .015))
        return (x, y, (fore + back) / 2 + ((fore - back) / 2 + .034) *
                (1 - span ** (2 / .81)) ** .40 + d)

    plate(face, [(-.159, .275), (-.180, .340), (-.141, .371), (.141, .371), (.180, .340),
                 (.159, .275), (.099, .224), (-.099, .224)], SLATE, .031, EDGE)
    center = (.031, .310, .267)
    axis = K.V((.068, .016, .997)).normalized()
    mount = K.V(center)
    for a, b, ra, rb, tint, mat in ((-.016, .009, .072, .071, BLACK, 'helm'),
                                     (0, .027, .066, .063, GUN, 'steel'),
                                     (.020, .043, .058, .054, STEEL, 'steel'),
                                     (.038, .051, .050, .048, BLACK, 'steel'),
                                     (.047, .061, .045, .039, '#61cb70', 'recon_lens'),
                                     (.058, .066, .035, .026, '#8fe688', 'recon_lens')):
        K.rod(mount + axis * a, mount + axis * b, ra, rb, tint, mat=mat, segments=18, bevel=.0018)
    K.torus(mount + axis * .049, axis, .046, .0027, '#75b97b', mat='steel')
    part('Single green recon scope and stepped metal barrel')

    strips = (-1, -.80, -.43, 0, .43, .80, 1)
    shell([[face(u * width, y, d) for u in strips] for y, width, d in
           ((.054, .062, -.003), (.104, .094, 0), (.152, .101, 0),
            (.190, .108, 0), (.214, .072, -.004))],
          SLATE, (0, 0, -.042), mat='helm')
    plate(lambda x, y, d: face(x, y, .012 + d), [(-.056, .107), (.056, .107), (.071, .074),
                 (.047, .034), (-.047, .034), (-.071, .074)], RED, .026, RED_EDGE)
    for y, width in ((.183, .045), (.150, .040), (.125, .036)):
        shell([[face(u * width, h, .006) for u in strips] for h in (y - .005, y, y + .005)],
              BLACK, (0, 0, -.010), mat='steel')
    part('Angular blue chin armor and red latch')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, front, back = section(y)
            mid, ext = (front + back) / 2, (front - back) / 2 + .019
            ratio = min(.996, abs(z - mid) / ext)
            return (side * ((width + .014) * (1 - ratio ** (2 / .80)) ** (.81 / 2) + d), y, z)

        plate(flank, [(.198, .193), (.169, .248), (.112, .273), (.055, .237),
                      (.003, .159), (.055, .107), (.124, .098), (.171, .127)], SLATE, .032, EDGE)
        plate(lambda z, y, d: flank(z, y, .008 + d),
              [(.083, .206), (.023, .265), (-.078, .283), (-.149, .240),
               (-.146, .172), (-.067, .129), (.016, .135)], RED, .029, RED_EDGE)
        for a, b, radius, tint in ((.222, .246, .102, GUN), (.242, .265, .090, STEEL),
                                    (.261, .279, .076, RED), (.276, .285, .053, RED)):
            K.rod((side * a, .333, -.060), (side * b, .333, -.060), radius, radius * .97,
                  tint, mat='steel', segments=16, bevel=.0025)
        trace([(side * .280, .296, -.009), (side * .284, .367, -.108)], .003, GUN)
        part(('Left' if side > 0 else 'Right') + ' circular red hinge and angular cheek tiles')

        # Swept solid fins rather than floating antenna rods. The lower ear
        # taper plugs into the collar and carries both blade chamfers.
        fin = [(-.087, .360), (-.102, .457), (-.122, .524), (-.166, .568),
               (-.216, .658), (-.299, .696), (-.319, .679), (-.252, .627),
               (-.197, .543), (-.169, .455), (-.132, .365)]
        def fin_map(z, y, d=0):
            return (side * (.241 - .062 * max(0, y - .365) + d), y, z)
        plate(fin_map, fin, STEEL, .035, EDGE)
        inset = [(-.116, .399), (-.127, .476), (-.171, .553), (-.236, .647),
                 (-.281, .674), (-.276, .663), (-.230, .614), (-.187, .543), (-.151, .462)]
        plate(lambda z, y, d: fin_map(z, y, .003 + d), inset, SLATE, .016, EDGE)
        part(('Left' if side > 0 else 'Right') + ' tapered swept fin and hinge bracket')

    def nape(x, y, d=0):
        w, fore, back = section(y)
        q = min(.997, abs(x) / (w + .012))
        return (x, y, (fore + back) / 2 - ((fore - back) / 2 + .014) *
                (1 - q ** (2 / .81)) ** .40 - d)

    shell([[nape(u * width, y, d) for u in strips] for y, width, d in
           ((.116, .048, -.003), (.148, .084, 0), (.177, .104, 0),
            (.212, .123, 0), (.239, .132, 0), (.272, .128, 0), (.301, .121, -.003))],
          GUN, (0, 0, .025), mat='helm')
    for y, width in ((.249, .066), (.222, .057), (.192, .048), (.161, .036)):
        shell([[nape(u * width, h, .005) for u in strips] for h in (y - .006, y, y + .006)],
              BLACK, (0, 0, .010), mat='steel')
    part('Rear nape service cover and ribs')
