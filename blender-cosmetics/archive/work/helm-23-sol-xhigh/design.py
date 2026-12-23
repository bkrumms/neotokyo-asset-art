# Silver Hoplite Helm (helm/23)
# Front 288 x 420 px and profile 367 x 405 px. The cyan slit spans 207 px
# and the lower silver guard 207 px. Reference views show seam and rear tile
# layout. The source extends the center crest and square gem above the brow.
#      Station          Y    half width   front Z    rear Z
#      raised crest    .638    .059        +.131      -.142
#      silver brow     .430    .201        +.276      -.255
#      cyan slit       .329    .230        +.291      -.269
#      silver grille   .176    .186        +.270      -.249
#      chin brace      .040    .075        +.226      -.151
# Rear and side iron-red plates curve into a lined underside. The cyan gem,
# tiered silver vent and wet red crest distinguish this Hoplite.
import math

COVERS = 'head'

RED = '#8d3e3d'
DARK_RED = '#703032'
RED_EDGE = '#a96058'
SILVER = '#8998a2'
STEEL = '#677682'
EDGE = '#b2b9ba'
GUN = '#414b54'
BLACK = '#181f26'

S = [
    (.026, .084, .169, -.110), (.059, .115, .210, -.146), (.102, .148, .224, -.190),
    (.155, .180, .237, -.232), (.211, .205, .232, -.252), (.272, .218, .226, -.270),
    (.326, .229, .226, -.270), (.381, .219, .223, -.266), (.438, .202, .206, -.246),
    (.484, .177, .169, -.217), (.523, .143, .128, -.181), (.553, .110, .074, -.143),
    (.575, .064, .025, -.101), (.586, .031, -.014, -.065), (.589, .008, -.036, -.049),
]


def shape(y):
    for a, b in zip(S, S[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return S[-1][1:]


def model(K, A, shell, part, w):
    K.R.MATERIALS['hoplite_lens'] = (.19, .15, '#24cde4', .89)

    def plate(f, outline, color, depth=.023, edge=None, mat='helm'):
        A.panel(f, outline, color, '', 0, depth, .0038, mat, edge)

    def trace(path, radius, color, mat='steel'):
        K.sweep(path, radius, color, '', mat, segments=6)

    def radial(theta, y, d=0):
        width, front, back = shape(y)
        s, c = math.sin(theta), math.cos(theta)
        return ((width + d) * math.copysign(abs(s) ** .82, s), y,
                (front + back) / 2 + ((front - back) / 2 + d) * math.copysign(abs(c) ** .80, c))

    def inward(p):
        return (-p.x * .085, -.006, -(p.z + .033) * .084)

    K.solid([[radial(math.tau * i / 36, y, -.004) for i in range(36)] for y, *_ in S],
            [BLACK], mat='rubber', smooth=True)
    A.loft([(-.014, .085, .087, 0, -.016), (.028, .102, .111, 0, -.021),
            (.097, .127, .138, 0, -.029)], BLACK, '', 'rubber', n=23)
    part('Inner head closure and collar socket')

    def shell_p(a, r, d=0):
        start = .355 + .078 * abs(math.sin(a)) - .156 * (1 - math.cos(a)) / 2
        y = start + (.589 - start) * r
        return radial(a, y, .014 + d + .022 * max(0, math.cos(a)) * (1 - r))

    for side in (-1, 1):
        for a, b in ((0, .634), (.650, 1.349), (1.366, 2.05), (2.066, 2.609), (2.627, math.pi)):
            cols = [side * (a + (b - a) * k / 9) for k in range(10)]
            for lo, hi, tint in ((0, .38, DARK_RED), (.400, .997, RED)):
                shell([[shell_p(ang, lo + (hi - lo) * h, -.004 if h in (0, 1) else 0) for ang in cols]
                       for h in (0, .061, .27, .49, .72, .92, 1)], tint, inward, mat='helm')
    part('Curved iron-red armor tiles and inset crown joints')

    # A raised keel stands proud of the crown and meets the jewelled brow cap.
    ribs = [(.450, .215, .047), (.481, .226, .064), (.529, .180, .065),
            (.573, .133, .060), (.612, .073, .052), (.637, .009, .043),
            (.635, -.049, .040), (.604, -.117, .043), (.568, -.183, .050),
            (.520, -.219, .050), (.462, -.252, .053), (.399, -.282, .055)]

    def crest_row(amount, lower):
        return [[(x * width, y - .006 * abs(x) + lower, z - .008 * abs(x))
                 for x in amount] for y, z, width in ribs]

    crest_cols = (-1, -.84, -.55, 0, .55, .84, 1)
    shell(crest_row(crest_cols, 0), RED, lambda p: (-p.x * .08, -.044, -p.z * .10), mat='helm')
    for side in (-1, 1):
        trace([(side * width * .85, y - .005, z - .007) for y, z, width in ribs[1:-1]],
              .0021, RED_EDGE)
    jewel = A.plane((0, .492, .232), up=(0, .85, -.53), out=(0, .53, .85))
    diamond = [(-.038, -.023), (-.034, .026), (.034, .026), (.038, -.023), (.025, -.038), (-.025, -.038)]
    plate(jewel, diamond, DARK_RED, .023, RED_EDGE)
    plate(lambda x, y, d: jewel(x, y, .003 + d), A.rect(0, 0, .042, .043), GUN, .014, STEEL)
    plate(lambda x, y, d: jewel(x, y, .008 + d), A.rect(0, 0, .029, .030), '#73dfe5', .011,
          '#91f1ee', 'hoplite_lens')
    part('Proud red crest and inset square cyan jewel')

    def face(x, y, d=0):
        width, fore, back = shape(y)
        c = min(.997, abs(x) / (width + .019))
        return (x, y, (fore + back) / 2 + ((fore - back) / 2 + .033) * (1 - c ** (2 / .82)) ** .40 + d)

    def brow(a, t, d=0):
        low = .348 + .052 * abs(math.sin(a)) ** 1.55
        high = .418 + .090 * max(0, math.cos(a))
        return radial(a, low + (high - low) * t, .026 + .019 * max(0, math.cos(a)) + d)

    for side in (-1, 1):
        for a, b in ((.003, .495), (.512, 1.109)):
            col = [side * (a + (b - a) * i / 8) for i in range(9)]
            shell([[brow(angle, r, .002 if r not in (0, 1) else -.004) for angle in col]
                   for r in (0, .073, .32, .58, .79, .94, 1)], SILVER, inward, mat='steel')
    half = [(0, .307, .344), (.044, .306, .344), (.073, .309, .344), (.096, .319, .352),
            (.127, .325, .359), (.152, .339, .371), (.174, .345, .375), (.191, .357, .375)]
    cells = [(-x, a, b) for x, a, b in half[:0:-1]] + half

    def optic(row, t, d=0):
        x, lower, upper = row
        return face(x, lower + (upper - lower) * t, d)

    shell([[optic(r, h, .001) for r in cells] for h in (-.17, .17, .74, 1.16)],
          BLACK, (0, 0, -.017), mat='rubber')
    shell([[optic(r, h, .007) for r in cells] for h in (.08, .20, .71, .94)],
          '#387a8a', (0, 0, -.010), mat='glass')
    trace([optic(r, .42, .010) for r in cells[1:-1]], .0045, '#7de0e9', 'hoplite_lens')
    part('Silver brow and angular cyan eye slit')

    shell([[face(u * width, y, .008) for u in (-1,-.82,-.46,0,.46,.82,1)]
           for y,width in ((.064,.054),(.084,.079),(.115,.099),(.150,.112),(.187,.124),
                           (.221,.134),(.255,.143),(.286,.150),(.305,.124))],
          BLACK,(0,0,-.029),mat='rubber')
    for y, width in ((.292, .137), (.256, .126), (.220, .114), (.184, .103),
                     (.148, .093), (.114, .084), (.084, .066)):
        outline = [(-width, .012), (-width * .65, .005), (-width * .34, 0),
                   (width * .34, 0), (width * .65, .005), (width, .012),
                   (width * .95, -.006), (width * .62, -.013), (width * .32, -.016),
                   (-width * .32, -.016), (-width * .62, -.013), (-width * .95, -.006)]
        plate(lambda x, h, d: face(x, h, .012 + d), [(x, h + y) for x, h in outline],
              SILVER, .018, STEEL)
    plate(lambda x, y, d: face(x, y, .015 + d),
          [(-.072, .079), (-.054, .095), (.054, .095), (.072, .079), (.050, .039), (-.050, .039)],
          STEEL, .028, EDGE)
    part('Seven raised silver breathing slats and chin brace')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, fore, back = shape(y)
            mid, extent = (fore + back) / 2, (fore - back) / 2 + .018
            v = min(.997, abs((z - mid) / extent))
            return (side * ((width + .014) * (1 - v ** (2 / .80)) ** (.82 / 2) + d), y, z)

        plate(flank, [(.167, .278), (.149, .339), (.100, .385), (.037, .395),
                      (-.017, .362), (-.023, .313), (.019, .271), (.087, .252)], SILVER, .031, EDGE)
        plate(flank, [(.153, .122), (.182, .176), (.151, .239), (.111, .258),
                      (.063, .233), (.029, .173), (.058, .121), (.107, .103)], GUN, .027, STEEL)
        for i in range(4):
            plate(lambda z, y, d: flank(z, y, .007 + d), A.rect(.115 - .009 * i, .219 - .027 * i, .059, .012),
                  STEEL, .012, GUN)
        plate(flank, [(.034, .148), (.006, .211), (-.043, .253), (-.123, .254),
                      (-.172, .224), (-.175, .158), (-.118, .114), (-.050, .095)], RED, .028, RED_EDGE)
        center = (side * .238, .329, -.077)
        for start, end, radius, tint in ((.204, .242, .079, DARK_RED), (.235, .250, .060, STEEL),
                                          (.249, .257, .041, GUN), (.256, .265, .029, '#72ced4')):
            K.rod((side * start, center[1], center[2]), (side * end, center[1], center[2]), radius,
                  radius * .92, tint, mat='hoplite_lens' if start > .255 else 'steel', segments=16)
        part(('Left' if side > 0 else 'Right') + ' silver temple armor, red guards and ear sensor')

    def aft(x, h, d=0):
        y = .231 + h
        width, fore, back = shape(y)
        q = min(.996, abs(x) / (width + .011))
        return (x, y, (fore + back) / 2 - ((fore - back) / 2 + .017) * (1 - q ** (2 / .82)) ** .40 - d)
    shell([[aft(x * width, y) for x in (-1,-.80,-.44,0,.44,.80,1)]
           for y,width in ((-.094,.059),(-.055,.113),(-.009,.127),(.015,.130),(.044,.095))],
          RED, (0,0,.024), mat='helm')
    for y, width in ((-.034, .080), (-.059, .066), (-.080, .053)):
        plate(lambda x, h, d: aft(x, h, .002 + d), A.rect(0, y, width, .009),
              BLACK, .010, GUN)
    part('Rear grille and low red nape brace')
