# Rangefinder Helm (helm/24)
# Front 372 x 463 px, profile about 256 x 251 px. The angled shield occupies
# roughly 284 px across and 192 px high, with narrow panel splits over the nose.
#      Station          Y    half width   front Z    rear Z
#      red crown       .595    .059        +.032      -.133
#      outer temples   .412    .258        +.263      -.251
#      lower visor     .235    .221        +.289      -.273
#      cheek armor     .137    .209        +.244      -.231
#      chin block      .039    .061        +.232      -.125
# The green rangefinder pods sit over charcoal cheeks and a split blue-silver
# shield. The red spine joins the front chin in two narrow support rails.
import math

COVERS = 'head'

GRAY = '#4d585d'
GUN = '#39464d'
INK = '#202930'
PURPLE = '#444b52'
EDGE = '#69757a'
FROST = '#86a4b3'
STEEL = '#6d808a'
RED = '#85484e'
RED_EDGE = '#a97070'

S = [
    (.024, .079, .164, -.094), (.062, .120, .209, -.143),
    (.108, .158, .218, -.187), (.159, .185, .223, -.226),
    (.211, .209, .227, -.251), (.272, .227, .227, -.271),
    (.326, .233, .228, -.275), (.381, .228, .226, -.272),
    (.436, .210, .213, -.253), (.484, .182, .179, -.222),
    (.525, .152, .138, -.183), (.557, .114, .079, -.137),
    (.577, .071, .034, -.098), (.591, .032, -.010, -.062), (.594, .007, -.033, -.049),
]


def section(y):
    for a, b in zip(S, S[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return S[-1][1:]


def model(K, A, shell, part, w):
    K.R.MATERIALS['range_glass'] = (.24, .16, '#47b590', .55)

    def plate(f, outline, color, dep=.021, edge=None, mat='helm'):
        A.panel(f, outline, color, '', 0, dep, .004, mat, edge)

    def trace(p, radius, color, mat='steel'):
        K.sweep(p, radius, color, '', mat, segments=6)

    def radial(a, y, d=0):
        w, front, back = section(y)
        s, c = math.sin(a), math.cos(a)
        return ((w + d) * math.copysign(abs(s) ** .78, s), y,
                (front + back) / 2 + ((front - back) / 2 + d) * math.copysign(abs(c) ** .74, c))

    def inward(p):
        return (-p.x * .088, -.006, -(p.z + .028) * .083)

    rings = [[radial(math.tau * i / 36, y, -.004) for i in range(36)] for y, *_ in S]
    K.solid(rings, [INK], mat='rubber', smooth=True)
    A.loft([(-.013, .090, .088, 0, -.014), (.028, .106, .112, 0, -.017),
            (.089, .128, .136, 0, -.025)], INK, '', 'rubber', n=24)
    part('Enclosed shell liner and head mount')

    def crown(a, t, d=0):
        bottom = .369 + .071 * abs(math.sin(a)) - .131 * (1 - math.cos(a)) / 2
        return radial(a, bottom + (.594 - bottom) * t, .017 + .014 * max(0, math.cos(a)) * (1 - t) + d)

    for side in (-1, 1):
        for low, high, tint in ((.33, .93, GRAY), (.947, 1.61, GRAY), (1.633, 2.35, GUN),
                                (2.37, 2.810, GRAY), (2.828, math.pi, GUN)):
            cols = [side * (low + (high - low) * i / 8) for i in range(9)]
            for lo, hi in ((0, .416), (.435, 1)):
                shell([[crown(a, lo + (hi - lo) * t, -.004 if t in (0, 1) else 0) for a in cols]
                       for t in (0, .06, .24, .45, .65, .85, .96, 1)], tint, inward, mat='helm')
    part('Faceted graphite brow plates and rear cranium')

    def track(u, y, side):
        width, fore, back = section(y)
        x = u * min(.061, (width + .014) * .84)
        c = (1 - (abs(x) / (width + .014)) ** (2 / .78)) ** .37
        return (x, y + .004, (fore + back) / 2 + side * ((fore - back) / 2 + .028) * c)

    red_track = [(y, 1) for y in (.425, .452, .479, .509, .538, .560, .579, .594)]
    red_track += [(y, -1) for y in (.579, .560, .538, .509, .475, .430, .383, .338)]
    shell([[track(u, y, sign) for u in (-1, -.87, -.50, 0, .50, .87, 1)]
           for y, sign in red_track], RED, lambda p: (-p.x * .11, -.014, -p.z * .082), mat='helm')
    for side in (-1, 1):
        trace([track(side * .87, y, sign) for y, sign in red_track], .0018, RED_EDGE)
    part('Red dorsal plate and integrated rear return')

    # The face has three separate silver-blue panels that break at their bevels.
    stations = [(.239, -.181, -.053, .051, .182, .279, .212),
                (.257, -.192, -.049, .057, .195, .286, .209),
                (.284, -.199, -.051, .061, .203, .284, .200),
                (.313, -.198, -.058, .064, .207, .277, .192),
                (.346, -.184, -.064, .073, .193, .262, .178),
                (.374, -.161, -.046, .064, .173, .242, .164),
                (.410, -.137, -.044, .065, .148, .215, .166),
                (.441, -.093, -.039, .063, .117, .193, .162)]

    def visor(row, x, d=0):
        y, left, a, b, right, z, edge = row
        return (x, y, z + (edge - z) * (abs(x) / max(abs(left), right)) ** 1.55 + d)

    shell([[visor(r, r[1] + (r[4] - r[1]) * i / 15, -.008) for i in range(16)] for r in stations],
          INK, (0, 0, -.019), mat='rubber')
    for j, tint in ((1, '#7999aa'), (2, FROST), (3, '#748d9e')):
        stack = []
        for y, l, a, b, r, z, edge in stations:
            row = (y, l, a, b, r, z, edge)
            left, right = row[j] + .003, row[j + 1] - .003
            stack.append([visor(row, left + (right - left) * f, .004 if f in (0, 1) else .011)
                          for f in (0, .07, .24, .50, .78, .93, 1)])
        shell(stack, tint, (0, 0, -.014), mat='glass', smooth=False)
        for s in (.30, .61):
            hits = []
            for i, row in enumerate(stations):
                q = s + .29 * (i / (len(stations) - 1) - .50)
                width = row[j + 1] - row[j]
                hits.append([visor(row, row[j] + (q + u) * width, .012) for u in (-.056, .045)])
            shell(hits, '#a2bac1', (0, 0, -.005), mat='glass', smooth=False)
    part('Three angular reflective visor plates')

    def front(x, y, d=0):
        w, fore, back = section(y)
        ratio = min(.996, abs(x) / (w + .015))
        return (x, y, (fore + back) / 2 + ((fore - back) / 2 + .018) * (1 - ratio ** (2 / .78)) ** .37 + d)

    plate(front, [(-.101, .220), (.101, .220), (.104, .134), (.064, .049),
                  (.037, .027), (-.037, .027), (-.064, .049), (-.104, .134)], RED, .028, RED_EDGE)
    plate(lambda x, y, d: front(x, y, .012 + d),
          [(-.064, .215), (-.032, .227), (.032, .227), (.064, .215), (.059, .119),
           (.038, .046), (-.038, .046), (-.059, .119)], GUN, .022, EDGE)
    for y in (.136, .112, .087):
        points = [(-.038, -.006), (-.018, .010), (0, .015), (.018, .010), (.038, -.006),
                  (.031, -.011), (0, .004), (-.031, -.011)]
        plate(lambda x, h, d: front(x, h, .016 + d), [(x, h + y) for x, h in points], STEEL, .011, GUN)
    part('Red jaw brace and charcoal breath guard')

    for side in (-1, 1):
        def flank(z, y, d=0):
            width, fore, back = section(y)
            mid, ext = (fore + back) / 2, (fore - back) / 2 + .015
            p = min(.996, abs(z - mid) / ext)
            return (side * ((width + .015) * (1 - p ** (2 / .74)) ** (.78 / 2) + d), y, z)

        plate(flank, [(.135, .263), (.117, .354), (.063, .383), (-.021, .376),
                      (-.088, .332), (-.105, .219), (-.055, .177), (.034, .189), (.101, .223)],
              GUN, .032, STEEL)
        plate(lambda z, y, d: flank(z, y, .014 + d),
              [(.198, .196), (.170, .239), (.109, .236), (.069, .208), (.061, .155),
               (.106, .099), (.153, .066), (.193, .101)], GRAY, .032, EDGE)
        plate(flank, [(-.074, .235), (-.103, .322), (-.143, .357), (-.200, .346),
                      (-.242, .308), (-.244, .241), (-.190, .186), (-.131, .178)],
              GRAY, .028, EDGE)
        for a, b, radius, tint, mat in ((.207, .242, .062, PURPLE, 'helm'), (.235, .261, .052, GUN, 'steel'),
                                         (.255, .272, .043, STEEL, 'steel'),
                                         (.269, .279, .031, '#64ad8f', 'range_glass')):
            K.rod((side * a, .365, -.034), (side * b, .365, -.034), radius, radius * .91,
                  tint, mat=mat, segments=10, bevel=.002)
        part(('Left' if side > 0 else 'Right') + ' cheek protection and green rangefinder pod')

    def aft(x,h,d=0):
        y=.226+h
        width,fore,back=section(y)
        q=min(.996,abs(x)/(width+.012))
        return (x,y,(fore+back)/2-((fore-back)/2+.015)*(1-q**(2/.78))**.37-d)
    shell([[aft(x * width,y) for x in (-1,-.79,-.43,0,.43,.79,1)]
           for y,width in ((-.100,.052),(-.068,.098),(-.034,.122),(-.015,.133),(.023,.133),(.062,.122))],
          GUN,(0,0,.022),mat='helm')
    for y, width in ((.021, .106), (-.006, .095), (-.033, .081), (-.061, .068)):
        plate(lambda x, h, d: aft(x, h, d + .003), A.rect(0, y, width, .013),
              INK, .010, GRAY)
    part('Rear service matrix and lower nape guard')
