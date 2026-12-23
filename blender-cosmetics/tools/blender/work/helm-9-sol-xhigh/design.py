# Iron Greathelm (helm/9)
# The front is 351 x 461 px without the retention belt, or 442 px across at
# the belt. The eye slit spans 202 px by 49 px. In profile the crown leans
# away from the lower front and the rear maintans a gentle rounded taper.
#      Station       Y     half width     front Z    rear Z
#      flat crown    .586     .172         +.145      -.166
#      upper stave   .460     .194         +.188      -.211
#      sight slit    .254     .221         +.230      -.247
#      lower stave   .055     .233         +.256      -.253
#      rear belt     .080     .258         +.191      -.279
# The defining features are a true narrow opening, keyed blue-grey staves and
# the independent belt with a low clasp. These are exterior iron, not cloth.
import math

COVERS = 'head'
IRON = '#687986'
IRON_SHADE = '#586976'
EDGE = '#8b9aa4'
GUN = '#404b55'
DARK = '#171f27'

SECTIONS = [
    (.035, .237, .246, -.248), (.065, .232, .246, -.250), (.136, .229, .241, -.249),
    (.226, .223, .233, -.246), (.288, .221, .221, -.244), (.365, .208, .206, -.236),
    (.458, .197, .183, -.221), (.527, .188, .163, -.203), (.569, .181, .149, -.182),
    (.587, .171, .137, -.169),
]


def at(height):
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        if height <= b[0]:
            t = max(0, (height - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return SECTIONS[-1][1:]


def power(value, degree):
    return math.copysign(abs(value) ** degree, value)


def model(K, A, shell, part, w):
    def skin(angle, y, d=0):
        width, fore, back = at(y)
        return ((width + d) * power(math.sin(angle), .87), y,
                (fore + back) / 2 + ((fore - back) / 2 + d) * power(math.cos(angle), .77))

    def inward(p):
        return (-p.x * .094, 0, -(p.z + .013) * .087)

    def row(a, b, count):
        return [a + (b - a) * i / count for i in range(count + 1)]

    # The sight opening keeps its iron returns and a recessed dark baffled
    # liner. The baffle extends below the opening to mask the game neck.
    shell([[skin(a, y, -.019) for a in row(.642, math.tau - .642, 34)]
           for y in (.039, .096, .195, .274, .357, .455, .530, .585)], DARK, inward, mat='rubber')
    shell([[skin(a, y, -.017) for a in row(-.672, .672, 16)] for y in (.039, .121, .206)],
          DARK, inward, mat='rubber')
    shell([[skin(a, y, -.017) for a in row(-.672, .672, 16)] for y in (.283, .378, .481, .574)],
          DARK, inward, mat='rubber')
    shell([[skin(a, y, -.039) for a in row(-.730, .730, 22)]
           for y in (.186, .211, .252, .286, .312)], '#10171e', inward, mat='rubber')
    A.loft([(.009, .087, .089, 0, -.020), (.033, .109, .117, 0, -.020),
            (.083, .128, .139, 0, -.023)], DARK, '', 'rubber', n=24)
    part('Hollow recessed head lining and pivot socket')

    split = [0, .213, .437, .672, .897, 1.169, 1.473, 1.827, 2.218, 2.627, math.pi]
    def slots(a, t):
        edge = min(1, max(0, (a - .580) / .092))
        return (.219 + .015 * edge, .280 - .014 * edge)[t]

    def keyed(theta, y):
        if theta < .09 or theta > 3.02:
            return theta
        lean = .010 if int(theta * 10) % 2 else -.009
        return theta + lean * (1 if .137 <= y <= .343 else 0)

    for side in (-1, 1):
        for index, (a, b) in enumerate(zip(split, split[1:])):
            extents = [(.047, .587, None)]
            if b <= .672:
                extents = [(.042, .220, 0), (.280, .587, 1)]
            if a >= .672:
                cut = .350 + .029 * math.sin(a * 1.3)
                extents = [(.042, cut - .004, None), (cut + .006, .587, None)]
            for bottom, top, opening in extents:
                grid = []
                for height in (0, .021, .13, .27, .42, .60, .78, .91, .98, 1):
                    line = []
                    for u in (0, .055, .215, .50, .785, .945, 1):
                        theta = a + .006 + (b - a - .012) * u
                        lo, hi = bottom, top
                        if opening == 0:
                            hi = slots(theta, 0)
                        elif opening == 1:
                            lo = slots(theta, 1)
                        y = lo + (hi - lo) * height
                        bevel = .005 * (1 - min(1, u * 19, (1 - u) * 19,
                                                  height * 45, (1 - height) * 45))
                        line.append(skin(side * keyed(theta, y), y, .007 - bevel))
                    grid.append(line)
                shell(grid, IRON if index % 3 else IRON_SHADE, inward, mat='helm')
        part(('Left' if side > 0 else 'Right') + ' keyed iron staves and slit returns')

    def roof(x, v, d=0):
        width, fore, back = at(.587)
        curve = max(.001, 1 - abs(x) ** (2 / .87)) ** (.77 / 2)
        return ((width + .004) * x, .588 + .010 * (1 - v * v) * (1 - x * x) + d,
                (fore + back) / 2 + (fore - back) / 2 * curve * v)

    for a, b in zip((-1, -.69, -.33, 0, .33, .69), (-.69, -.33, 0, .33, .69, 1)):
        shell([[roof(x, v, .0012) for x in row(a + .005, b - .005, 5)]
               for v in (-1, -.91, -.64, 0, .64, .91, 1)], IRON_SHADE,
              (0, -.016, 0), mat='helm')
    part('Six fitted roof tiles with inward returns')

    def belt(theta, h, depth=0):
        y = .049 + .048 * h + .008 * (1 - math.cos(theta)) / 2
        return skin(theta, y, .026 + depth)

    for side in (-1, 1):
        shell([[belt(side * a, t, -.009) for a in row(.93, math.pi, 21)] for t in (0, .19, .79, 1)],
              GUN, inward, mat='steel')
        for a, b in ((.948, 1.558), (1.583, 2.23), (2.255, 2.832), (2.855, math.pi - .01)):
            shell([[belt(side * theta, t, d) for theta in row(a, b, 8)] for t, d in
                   ((0, -.002), (.14, .003), (.81, .004), (1, -.002))], IRON_SHADE, inward, mat='helm')
            K.sweep([belt(side * theta, .86, .004) for theta in row(a + .012, b - .012, 8)],
                    .0017, EDGE, '', 'steel', segments=6)
        for theta in (1.04, 2.23):
            shell([[belt(side * a, h, d) for a in row(theta - .056, theta + .056, 4)]
                   for h, d in ((-.17, -.002), (-.05, .007), (.80, .013), (1.09, .005))],
                  IRON, inward, mat='helm', smooth=False)
    latch = A.plane((0, .080, -.286), out=(0, 0, -1))
    A.panel(latch, [(-.045, .022), (.045, .022), (.056, .002), (.039, -.023),
                    (-.038, -.023), (-.055, .002)], GUN, '', 0, .019, .004, 'helm', EDGE)
    part('Heavy rear retention belt and rectangular keepers')
