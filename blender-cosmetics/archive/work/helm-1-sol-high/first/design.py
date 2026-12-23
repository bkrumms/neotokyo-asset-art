# Rose Motocross Helm, helm/1
# Front 344 × 386 px, profile 443 × 382 px. Scale 1.62 mm/px.
# Neck pivot (0, 0, 0). Shared front/profile landmarks in game meters:
#                         Y    half-width   forward Z   rear Z
# Crown shoulder        .51       .184         .17       -.28
# Peak and brow         .38       .249         .37       -.34
# Strap / lens center   .30       .254         .30       -.35
# Jaw shoulder          .22       .272         .31       -.35
# Lower cheek           .10       .245         .34       -.30
# Chin tip             -.04       .059         .31        open
# The strap closes off-center at the rear; a segmented dark nape rim returns
# underneath the green armor. Olive composite, rose mirrored polycarbonate,
# brown leather, rubber and graphite alloy. Distinguishing landmarks are the
# peaked triple brow, the nose-notched wrap lens, and the silver chin louvres.
import math

COVERS = 'head'

OLIVE = '#4a5b48'
OLIVE_CENTER = '#52634f'
OLIVE_EDGE = '#64755f'
OLIVE_DARK = '#3c4d3f'
RUBBER = '#202625'
RECESS = '#121819'
ALLOY = '#343d3f'
ALLOY_EDGE = '#677172'
LEATHER = '#67402e'
LEATHER_EDGE = '#8d6147'
THREAD = '#a87e60'


def lerp(a, b, u):
    return a + (b - a) * u


def span(a, b, count):
    return [lerp(a, b, i / count) for i in range(count + 1)]


def interpolate(knots, t):
    """Linear interpolation of deliberate bends and flat stretches."""
    for left, right in zip(knots, knots[1:]):
        if t <= right[0]:
            fraction = max(0, (t - left[0]) / (right[0] - left[0]))
            return tuple(lerp(a, b, fraction) for a, b in zip(left[1:], right[1:]))
    return knots[-1][1:]


def spline(knots, t):
    """Interpolate smooth measured sections with monotone Hermite tangents."""
    for i, (left, right) in enumerate(zip(knots, knots[1:])):
        if t <= right[0]:
            break
    width = right[0] - left[0]
    u = max(0, min(1, (t - left[0]) / width))
    prev = knots[max(0, i - 1)]
    after = knots[min(len(knots) - 1, i + 2)]
    values = []
    for j in range(1, len(left)):
        delta = right[j] - left[j]
        start = 0.0
        end = 0.0
        if i == 0:
            start = delta
        elif (left[j] - prev[j]) * delta > 0:
            start = (right[j] - prev[j]) * width / (right[0] - prev[0])
        if i == len(knots) - 2:
            end = delta
        elif (after[j] - right[j]) * delta > 0:
            end = (after[j] - left[j]) * width / (after[0] - left[0])
        values.append(lerp(left[j], right[j], u * u * (3 - 2 * u))
                      + u * (1 - u) * ((1 - u) * start - u * end))
    return tuple(values)


def rectangle(x0, x1, y0, y1, cut_x, cut_y):
    return [(x0 + cut_x, y0), (x1 - cut_x, y0), (x1, y0 + cut_y),
            (x1, y1 - cut_y), (x1 - cut_x, y1), (x0 + cut_x, y1),
            (x0, y1 - cut_y), (x0, y0 + cut_y)]


def model(K, A, shell, part, w):
    V = K.V
    bone = ''

    def ribbon(f, us, vs, color, mat, thick):
        rows = [[f(u, v, 0) for u in us] for v in vs]
        inner = [[f(u, v, -thick) for u in us] for v in vs]
        mesh_grid(rows, inner, color, mat)

    def mesh_grid(rows, inner, color, mat, vertex_color=None):
        m, n = len(rows), len(rows[0])
        count = m * n
        verts = [point for layer in (rows, inner) for row in layer for point in row]
        faces = []
        for j in range(m - 1):
            for i in range(n - 1):
                a = j * n + i
                faces.append([a, a + 1, a + 1 + n, a + n])
        surface = len(faces)
        faces += [[count + k for k in reversed(face)] for face in faces[:]]
        perimeter = (list(range(n)) + [j * n + n - 1 for j in range(1, m)]
                     + list(range(count - 2, count - n - 1, -1))
                     + [j * n for j in range(m - 2, 0, -1)])
        for a, b in zip(perimeter, perimeter[1:] + perimeter[:1]):
            faces.append([b, a, count + a, count + b])
        if isinstance(color, str):
            colors = [color] * len(faces)
        else:
            colors = [color(j, i) for j in range(m - 1) for i in range(n - 1)]
            colors += [colors[0]] * (len(faces) - surface)
        K.R.closed_solid(verts, faces, colors, mat, 'none')
        if vertex_color:
            v, f, _, mats, weights, smooth = K.R.PIECES[-1]
            colors = ('vertex', [vertex_color(p) for p in v])
            K.R.PIECES[-1] = (v, f, colors, mats, weights, smooth)

    def plate(f, outline, color, mat='armor', depth=.005, bevel=.002, top=0,
              edge=None, inset=.92):
        """Closed chamfered panel following a local curved surface."""
        cx = sum(x for x, _ in outline) / len(outline)
        cy = sum(y for _, y in outline) / len(outline)
        verts = [f(lerp(cx, x, shrink), lerp(cy, y, shrink), d)
                 for d, shrink in ((top-depth, 1), (top-bevel, 1), (top, inset))
                 for x, y in outline]
        n = len(outline)
        faces = [list(range(n - 1, -1, -1)), list(range(2*n, 3*n))]
        faces += [[j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i]
                  for j in range(2) for i in range(n)]
        colors = [color] * (n + 2) + [edge or color] * n
        K.R.closed_solid(verts, faces, colors, mat, 'none', False)

    def tube(points, radius, color, mat='rubber', sides=6):
        K.sweep(points, radius, color, bone, mat=mat, segments=sides)

    def outline_tube(f, outline, d, radius, color, mat='rubber', sides=6):
        loop = outline + outline[:1]
        # Start and end slightly apart so the capped sweep has a seam with thickness.
        loop[-1] = tuple(lerp(x, y, .018) for x, y in zip(loop[-1], loop[-2]))
        tube([f(x, y, d) for x, y in loop], radius, color, mat, sides)

    # Sagittal crown sections carry separate green skins over a shared molded liner.
    crown_sections = [
        (0, .362, .254, .208, .347, .123),
        (.10, .430, .246, .236, .343, .093),
        (.24, .505, .169, .251, .335, .034),
        (.40, .566, .052, .254, .334, -.049),
        (.55, .585, -.073, .250, .335, -.119),
        (.70, .561, -.197, .237, .338, -.191),
        (.83, .499, -.284, .211, .345, -.245),
        (.94, .410, -.333, .182, .348, -.276),
        (1, .342, -.344, .191, .341, -.272),
    ]

    def crown(u, v, d=0):
        center_y, center_z, width, side_y, side_z = spline(crown_sections, v)
        arc = u * math.pi / 2
        lift = max(0, math.cos(arc)) ** .61
        return (math.sin(arc) * (width + d),
                lerp(side_y, center_y, lift) + lift * d,
                lerp(side_z, center_z, lift ** 1.53) + (0.45 - .86*v) * d)

    crown_rows = span(0, 1, 20)
    ribbon(crown, span(-.195, .195, 6), crown_rows, OLIVE_CENTER, 'armor', .019)
    for side in (-1, 1):
        ribbon(lambda u, v, d: crown(side*u, v, d), span(.217, 1, 12), crown_rows,
               OLIVE, 'armor', .019)
        ribbon(lambda u, v, d: crown(side*u, v, d-.005), [.182, .232],
               crown_rows, OLIVE_DARK, 'armor', .009)
    part('Three crown shells over a rolled inner liner')

    # Projecting peak and its tough navy rubber underside. The offset parallel
    # skins leave the two longitudinal molding breaks visible from above and below.
    def peak(u, v, d=0):
        across = abs(u)
        z_lip = .371 - .239 * across**3
        y_lip = .391 - .035 * across**3
        z_root = .175 - .072 * across**2
        y_root = .477 - .122 * across**2
        return (.254*u*(1 - .16*v), lerp(y_lip, y_root, v) + d,
                lerp(z_lip, z_root, v) + .009*math.sin(math.pi*v) * (1-across))

    ribbon(lambda u, v, d: peak(.989*u, .013+.987*v, d-.012), span(-1, 1, 20),
           span(0, 1, 5), '#192728', 'rubber', .010)
    for lo, hi, color in ((-1, -.300, OLIVE), (-.280, .280, OLIVE_CENTER),
                          (.300, 1, OLIVE)):
        def skin(u, v, d):
            edge = .004 * (1 - min((u-lo)/.055, (hi-u)/.055, v/.20, 1))
            return peak(u, v, d-edge)

        us = [lo, lo+.028] + span(lo+.056, hi-.056, 7) + [hi-.028, hi]
        ribbon(skin, us, [0, .085, .20, .4, .66, 1], color, 'armor', .010)
    part('Three-piece mud peak and dark underside')

    for side in (-1, 1):
        def crown_side(u, v, d):
            return crown(side*u, v, d)

        crown_vent = [(.47, .202), (.559, .216), (.593, .353), (.514, .349)]
        plate(crown_side, crown_vent, OLIVE_DARK, top=.005, edge=OLIVE_EDGE, inset=.88)
        plate(crown_side, [(.485,.218), (.545,.232), (.571,.337), (.524,.332)],
              RECESS, 'rubber', top=.007, depth=.002, bevel=.001)
        for u in (.511, .532, .553):
            tube([crown_side(u, .245+(u-.51)*.34, .0085),
                  crown_side(u+.020, .319+(u-.51)*.32, .0085)], .0017, ALLOY, 'steel', 5)
    for lo, hi in ((.204, .237), (.909, .937)):
        plate(crown, rectangle(-.125, .125, lo, hi, .018, .004),
              OLIVE_DARK, top=.0035, bevel=.0015, edge=OLIVE_EDGE)
        plate(crown, rectangle(-.101, .101, lo+.005, hi-.004, .013, .003),
              RECESS, 'rubber', top=.0042, depth=.003, bevel=.001)
    part('Crown intake and exhaust slots')

    # Glass is one cylindrical shield. Its lower scallops are shared with the seal.
    lens_sections = [
        (0, 0, .302, .352, .224), (.195, .044, .299, .351, .224),
        (.248, .056, .296, .351, .218), (.392, .087, .291, .350, .188),
        (.474, .105, .284, .349, .188), (.690, .153, .259, .347, .201),
        (.844, .184, .217, .344, .222), (1, .207, .152, .339, .254),
    ]

    def lens(t, v, d=0, gasket=False):
        x, z, upper, lower = interpolate(lens_sections, abs(t))
        sign = math.copysign(1, t)
        if gasket:
            x += .009*abs(t)
            upper += .010
            lower -= .018
        x *= .965 + .035*v
        return (sign*(x + d*abs(t)), lerp(lower, upper, v),
                z + .010*math.sin(math.pi*v) + .013*(1-v) + d*(1-.60*abs(t)**2))

    lens_half = [p[0] for p in lens_sections]
    lens_half += [(a[0]+b[0])/2 for a,b in zip(lens_sections, lens_sections[1:])]
    lens_cols = sorted(set([-t for t in lens_half] + lens_half))
    ribbon(lambda t, v, d: lens(t, v, d-.010, True), lens_cols, span(0, 1, 4),
           RUBBER, 'rubber', .025)
    frame = '#323033'
    lower_seal = [lens(t, 0, -.009, True) for t in lens_cols]
    tube(lower_seal, .004, frame, 'rubber', 6)
    part('Wrap goggle seal with nose notch')

    lens_rows = span(0, 1, 7)
    points = [[lens(t, v, 0) for t in lens_cols] for v in lens_rows]
    inward = [[lens(t, v, -.009) for t in lens_cols] for v in lens_rows]
    rose_lower = K.R.lin('#b368a9')
    rose_upper = K.R.lin('#813580')

    def rose_color(p):
        t = min(1, abs(p.x) / .209)
        _, _, upper, lower = interpolate(lens_sections, t)
        height = max(0, min(1, (p.y-lower)/(upper-lower)))
        return rose_lower.lerp(rose_upper, height**.64)

    mesh_grid(points, inward, '#9a4c95', 'glass', vertex_color=rose_color)
    for v, radius, color in ((.023, .0018, '#c37ab5'), (.976, .0015, '#a768a0')):
        tube([lens(t, v, .0012) for t in lens_cols], radius, color, 'glass', 5)
    for side in (-1, 1):
        trace = [(.542,.840), (.686,.840), (.773,.625), (.715,.488),
                 (.708,.231), (.618,.140), (.481,.108), (.390,.114), (.275,.175)]
        tube([lens(side*t, v, .0013) for t, v in trace], .0010, '#bb74b1', 'glass', 5)
    part('Mirrored rose shield and molded edging')

    # The jaw is one cantilever shell whose side profile extends forward below
    # the goggles. The same coordinates seat the cheek armor and rear returns.
    jaw_sections = [
        (0, 0, .318, .220, 0, .317, -.043),
        (.20, .050, .316, .220, .047, .313, -.041),
        (.41, .101, .305, .181, .084, .297, -.029),
        (.67, .158, .272, .190, .131, .260, -.003),
        (.87, .192, .236, .210, .170, .211, .027),
        (1.08, .225, .178, .251, .200, .143, .061),
        (1.32, .252, .114, .262, .231, .066, .087),
        (1.57, .267, .031, .267, .243, -.029, .101),
        (1.90, .265, -.074, .266, .239, -.111, .110),
        (2.23, .245, -.178, .263, .204, -.197, .103),
        (2.57, .199, -.280, .258, .165, -.265, .076),
        (2.84, .113, -.327, .254, .100, -.310, .044),
        (math.pi, 0, -.345, .253, 0, -.318, .040),
    ]

    def jaw(t, v, d=0):
        a = abs(t)
        xt, zt, yt, xb, zb, yb = interpolate(jaw_sections, a)
        bulge = math.sin(math.pi*v) * (.94 + .06*math.cos(t))
        x = lerp(xb, xt, v) + .024*bulge*math.sin(a)
        z = lerp(zb, zt, v) + .024*bulge*math.cos(a)
        return (math.copysign(x, t) + d*math.sin(t), lerp(yb, yt, v),
                z + d*math.cos(t))

    jaw_ts = sorted(set(span(0, math.pi, 19) + [p[0] for p in jaw_sections]))
    jaw_vs = [0, .054, .132, .32, .53, .76, .925, 1]
    for side in (-1, 1):
        def jaw_surface(t, v, d):
            lip = .008*(1-min(1, v/.132, (1-v)/.075))
            return jaw(side*t, v, d-lip)

        ribbon(jaw_surface, jaw_ts, jaw_vs, OLIVE, 'armor', .023)
        tube([jaw(side*t, .063, -.004) for t in jaw_ts], .005, OLIVE_DARK, 'armor', 5)
    part('Contoured chin bar and continuous green jaw shell')

    def undercut(t, v, d=0):
        x, y, z = jaw(t, .033 + .27*v, d-.012)
        return (x, y - .020*(1-v), z)

    for side in (-1, 1):
        ribbon(lambda t, v, d: undercut(side*t, v, d), span(.24, math.pi, 29),
               [0, .16, .52, 1], RUBBER, 'rubber', .018)
        tube([undercut(side*t, .12, -.017) for t in span(.52, math.pi, 25)],
             .009, '#202a28', 'rubber', 6)
    part('Turned-in jaw edges and padded neck opening')

    # Chin air path. Slats overhang the recess, leaving physical dark gaps.
    def chin(x, y, d=0):
        t = 4.05*x
        _, _, top, _, _, bottom = interpolate(jaw_sections, abs(t))
        _, _, z = jaw(t, (y-bottom)/(top-bottom), d)
        return (x, y, z)

    chin_mask = [(0,-.043), (-.058,-.038), (-.088,-.012), (-.094,.061),
                 (-.123,.104), (-.122,.153), (-.079,.147), (-.044,.200),
                 (.044,.200), (.079,.147), (.122,.153), (.123,.104),
                 (.094,.061), (.088,-.012), (.058,-.038)]
    plate(chin, chin_mask, '#394342', 'steel', depth=.022, top=.012,
          bevel=.004, edge='#647070', inset=.93)
    inlet = [(-.043,-.034), (.043,-.034), (.071,-.001), (.071,.109),
             (.041,.157), (-.041,.157), (-.071,.109), (-.071,-.001)]
    plate(chin, inlet, '#687474', 'steel', depth=.018, top=.021,
          bevel=.003, edge='#84918d', inset=.92)
    outline = [(-.036,-.027), (.036,-.027), (.057,.005), (.057,.103),
               (.033,.141), (-.033,.141), (-.057,.103), (-.057,.005)]
    plate(chin, outline, RECESS, 'rubber', depth=.005, top=.024, bevel=.001)
    for y, width in ((-.017, .043), (.008, .053), (.033, .054),
                     (.058, .055), (.083, .054), (.107, .047)):
        slat = [(-width+.004,y-.005), (width-.004,y-.005), (width,y+.002),
                (width-.007,y+.009), (-width+.007,y+.009), (-width,y+.002)]
        plate(chin, slat, '#555f60', 'steel', depth=.007, top=.031,
              bevel=.003, edge='#85908d', inset=.86)
    plate(chin, [(-.036,.159), (.036,.159), (.047,.191), (-.047,.191)],
          '#727e7c', 'steel', depth=.005, top=.018, bevel=.002, edge='#909c97')
    for side in (-1, 1):
        plate(chin, [(side*x,y) for x,y in ((.057,.168),(.062,.174),(.076,.155),
                                            (.072,.149))],
              RECESS, 'rubber', top=.019, depth=.006, bevel=.002)
    part('Graphite chin guard and six raised intake louvres')

    # Molded cheek relief, front duct, vertical channel and side armor.
    for side in (-1, 1):
        def cheek(t, v, d):
            return jaw(side*t, v, d)

        cheek_relief = [(.47,.092), (1.059,.142), (1.122,.269), (1.102,.814),
                        (.966,.77), (.708,.614), (.56,.507)]
        plate(cheek, cheek_relief, OLIVE_DARK, top=.006, depth=.010, edge=OLIVE_EDGE,
              inset=.95)
        plate(cheek, [(.548,.108), (1.047,.174), (1.085,.285), (1.075,.731),
                      (.952,.691), (.738,.544), (.621,.448)], OLIVE, top=.009,
              depth=.010, edge='#5a6d55', inset=.97)
        duct = [(.694,.196), (.973,.252), (.999,.438), (.749,.391)]
        plate(cheek, duct, ALLOY, 'steel', top=.016, depth=.009, edge=OLIVE_DARK)
        plate(cheek, [(.722,.220), (.953,.269), (.974,.414), (.768,.373)],
              RECESS, 'rubber', top=.018, bevel=.001, depth=.004)
        for t in span(.755, .938, 5):
            tube([cheek(t, .227+.13*(t-.735), .020),
                  cheek(t+.028, .372+.15*(t-.735), .020)], .0026, ALLOY_EDGE, 'steel', 5)
        tube([cheek(t, .313+.15*(t-.75), .022) for t in (.754,.842,.938)],
             .0026, ALLOY, 'steel', 5)
        channel = rectangle(1.088, 1.239, .142, .95, .027, .054)
        plate(cheek, channel, OLIVE_DARK, top=.012, depth=.016, bevel=.003, edge=OLIVE_EDGE)
        plate(cheek, rectangle(1.105, 1.208, .202, .895, .019, .034), RECESS,
              'rubber', top=.014, depth=.008)
        for v in span(.246, .845, 6):
            tube([cheek(1.121,v,.019), cheek(1.196,v,.019)], .0031, '#555d59', 'steel', 5)
        part('Left cheek intake and vertical duct' if side > 0 else
             'Right cheek intake and vertical duct')

        pad_sections = [(1.204,.216,.798), (1.245,.161,.897), (1.345,.092,.958),
                        (1.451,.080,.975), (1.660,.094,.976), (1.884,.125,.961),
                        (2.145,.175,.956), (2.288,.294,.890), (2.364,.386,.785)]

        def bumper(t, v, d):
            low, high = interpolate(pad_sections, t)
            relief = min(v/.13, (1-v)/.12, (t-1.204)/.110, (2.364-t)/.105, 1)
            return cheek(t, lerp(low, high, v), d+.006+.010*relief)

        for lo, hi in ((1.204,1.972), (1.994,2.364)):
            def pad(t, v, d):
                chamfer = .004 * (1 - min((t-lo)/.044, (hi-t)/.044, 1))
                return bumper(t, v, d - chamfer)

            stations = sorted(set([lo, lo+.026, hi-.026, hi]
                                  + [p[0] for p in pad_sections if lo < p[0] < hi]
                                  + span(lo, hi, 5)))
            ribbon(pad, stations, [0,.085,.18,.49,.82,.92,1], OLIVE, 'armor', .017)
        part('Left segmented side impact pad' if side > 0 else 'Right segmented side impact pad')

    def nape(t, v, d=0):
        return jaw(math.pi+t, v, d) if t < 0 else jaw(-math.pi+t, v, d)

    rear_armor = [(-.695,.103), (-.590,.007), (-.300,-.039), (.300,-.039),
                  (.590,.007), (.695,.103), (.505,.343), (.280,.343),
                  (.178,.511), (-.178,.511), (-.280,.343), (-.505,.343)]
    plate(nape, rear_armor, RUBBER, 'rubber', depth=.023, top=.012, bevel=.005)
    plate(nape, rectangle(-.225,.225,.002,.444,.054,.058), ALLOY, 'steel',
          depth=.013, top=.018, bevel=.003, edge='#545f5b')
    plate(nape, rectangle(-.160,.160,.079,.365,.026,.045), '#3e4946', 'rubber',
          depth=.009, top=.023, bevel=.002, edge='#53605a')
    for sign in (-1, 1):
        plate(nape, [(sign*x,y) for x,y in ((.246,.066),(.492,.083),(.523,.150),
                     (.431,.294),(.284,.314))], '#38423f', 'steel',
              top=.019, depth=.012, bevel=.003, edge='#49564f')
        plate(nape, rectangle(sign*.437-.035,sign*.437+.035,.385,.686,.007,.037),
              '#26302e', 'rubber', top=.006, depth=.007)
    plate(nape, rectangle(-.154,.154,.555,.761,.022,.031), OLIVE_DARK,
          top=.007, bevel=.002, edge=OLIVE_EDGE)
    plate(nape, rectangle(-.124,.124,.590,.721,.016,.014), '#63735d',
          top=.009, bevel=.002, edge='#6b7b65')
    part('Segmented rear armor hatch and nape bumper')

    # One thick continuous side/rear band fits the same saddle as the hinge
    # shields. The forward end slots into the nose-notched goggles.
    belt_sections = [
        (.83,.199,.194,.298), (1.13,.233,.111,.295),
        (1.41,.249,.032,.298), (1.66,.252,-.035,.300),
        (1.94,.247,-.125,.302), (2.18,.226,-.203,.300),
        (2.43,.196,-.271,.300), (2.71,.142,-.321,.300),
        (2.95,.067,-.344,.300), (math.pi,0,-.351,.300),
        (3.42,-.094,-.337,.300), (3.68,-.160,-.308,.300),
        (3.91,-.202,-.262,.300), (4.11,-.223,-.211,.300),
        (4.34,-.246,-.126,.302), (4.62,-.252,-.035,.300),
        (4.87,-.249,.032,.298), (5.15,-.233,.111,.295),
        (math.tau-.83,-.199,.194,.298),
    ]

    def strap(t, v, d=0):
        x, z, y = spline(belt_sections, t)
        outer = d + .0025*math.sin(math.pi*v)
        return (x+outer*math.sin(t), y + (v-.5)*.070, z+outer*math.cos(t))

    belt_cols = span(.83, math.tau-.83, 49)
    ribbon(lambda t, v, d: strap(t, v, d-.010), belt_cols, [0,.10,.9,1],
           RUBBER, 'rubber', .018)

    for mirror in (False, True):
        def hinge(t, v, d):
            angle = math.tau-t if mirror else t
            x, _, z = strap(angle, .5, d-.010)
            return (x, .246 + v*.191, z)

        hinge_sections = [(.964,.38), (1.038,.65), (1.221,.88), (1.404,.927),
                          (1.597,.847), (1.782,.681), (1.984,.429)]

        def hinge_skin(t, v, d):
            top, = spline(hinge_sections, t)
            bevel = min(v/.17, (1-v)/.18, (t-.964)/.10, (1.984-t)/.13, 1)
            height = lerp(.432, max(.451, top), v)
            clearance = max(0, min(1, (height-.454)/.092))
            return hinge(t, height, d-.002+clearance*(.014+.012*bevel))

        ribbon(hinge_skin, span(.964,1.984,15), [0,.15,.40,.68,.87,1],
               '#30393b', 'steel', .018)
        tube([hinge_skin(t,.88,.0016) for t in span(1.058,1.854,12)],
             .0017, '#64716c', 'steel', 5)
        tube([hinge_skin(t,.67,.0016) for t in span(1.171,1.777,10)],
             .0011, '#252c30', 'rubber', 5)
    part('Side hinge plates and goggle mounting saddle')

    ribbon(strap, belt_cols, [0,.065,.5,.935,1], LEATHER, 'leather', .013)
    for v in (.015,.985):
        tube([strap(t,v,.001) for t in belt_cols], .0024, '#4e3024', 'leather', 5)
    # Individual short stitch faces share one geometry group with the belt.
    stitch_verts, stitch_faces = [], []
    for t in span(.92, math.tau-.92, 108):
        for v in (.119,.881):
            base = len(stitch_verts)
            stitch_verts += [strap(t+dt,v+dv,.0023) for dt,dv in
                             ((-.012,-.014),(.012,-.004),(.012,.015),(-.012,.006))]
            stitch_faces.append([base,base+1,base+2,base+3])
    K.R.piece(stitch_verts, stitch_faces, THREAD, 'leather', 'none', False)
    part('Stitched brown goggle strap')

    # Open alloy loops, a locking tongue and a leather keeper wrap the belt.
    for center in (1.428, math.tau-1.428):
        def buckle(t, v, d):
            return strap(center+t, v, d)

        for lo, hi in ((-.172,-.020),(.020,.172)):
            loop = rectangle(lo,hi,-.045,1.045,.032,.085)
            outline_tube(buckle, loop, .013, .008, '#333b3d', 'steel', 8)
            outline_tube(buckle, loop, .018, .0045, '#899391', 'steel', 6)
        tongue = [(-.066,.128),(.066,.128),(.084,.25),(.061,.342),
                  (.061,.726),(.092,.818),(.058,.922),(-.058,.922),
                  (-.088,.828),(-.061,.729),(-.061,.342),(-.084,.249)]
        plate(buckle, tongue, ALLOY, 'steel', top=.024, depth=.017, bevel=.004,
              edge='#768181')
    for angle in (2.596, 2.807):
        def keeper(t, v, d):
            return strap(angle+t, v, d)

        plate(keeper, rectangle(-.058,.058,-.065,1.065,.012,.079),
              '#51382c', 'leather', top=.008, depth=.015, bevel=.003,
              edge='#79533e')
        for t in (-.038,.038):
            tube([keeper(t,v,.010) for v in (.04,.94)], .0011, THREAD, 'leather', 5)
    part('Interlocking side buckles and offset rear strap closure')
