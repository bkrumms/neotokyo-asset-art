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

OLIVE = '#435743'
OLIVE_CENTER = '#4c5e49'
OLIVE_EDGE = '#60715a'
OLIVE_DARK = '#37483a'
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

    def ribbon(f, us, vs, color, mat, thick, smooth=True):
        rows = [[f(u, v, 0) for u in us] for v in vs]
        inner = [[f(u, v, -thick) for u in us] for v in vs]
        mesh_grid(rows, inner, color, mat, smooth=smooth)

    def mesh_grid(rows, inner, color, mat, vertex_color=None, smooth=True):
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
        K.R.closed_solid(verts, faces, colors, mat, 'none', smooth)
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

    def frame(f, profiles, colors, mat='steel'):
        """Closed strip with an open center and a beveled throat around it."""
        n = len(profiles[0][1])
        verts = [f(x, y, d) for d, outline in profiles for x, y in outline]
        faces = []
        for j in range(len(profiles)):
            a, b = j*n, ((j+1) % len(profiles))*n
            faces.extend([[a+i, a+(i+1)%n, b+(i+1)%n, b+i] for i in range(n)])
        K.R.closed_solid(verts, faces, [c for c in colors for _ in range(n)],
                         mat, 'none', False)

    def inset(outline, across, up=None):
        if up is None:
            up = across
        cx = sum(x for x, _ in outline) / len(outline)
        cy = sum(y for _, y in outline) / len(outline)
        return [(lerp(cx, x, across), lerp(cy, y, up)) for x, y in outline]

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
        (.83, .499, -.284, .215, .340, -.233),
        (.94, .410, -.333, .190, .340, -.274),
        (1, .338, -.343, .152, .337, -.311),
    ]

    def crown(u, v, d=0):
        center_y, center_z, width, side_y, side_z = spline(crown_sections, v)
        arc = u * math.pi / 2
        lift = max(0, math.cos(arc)) ** .61
        x = math.sin(arc) * width
        y = lerp(side_y, center_y, lift)
        z = lerp(side_z, center_z, lift ** 1.53)
        rear = max(0, min(1, (v-.81)/.17))
        rear_z = -.345 + 1.50*x*x + 2.06*(y-.338)**2
        z = lerp(z, rear_z, rear*rear*(3-2*rear))
        return (x+math.sin(arc)*d, y+lift*d, z+(.45-.86*v)*d)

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

    ribbon(lambda u, v, d: peak(.989*u, .012+.988*v, d-.013), span(-1, 1, 20),
           span(0, 1, 5), '#192728', 'rubber', .013)
    for lo, hi, color in ((-1, -.300, OLIVE), (-.280, .280, OLIVE_CENTER),
                          (.300, 1, OLIVE)):
        def skin(u, v, d):
            edge = .004 * (1 - min((u-lo)/.055, (hi-u)/.055, v/.20, 1))
            return peak(u, v, d-edge)

        us = [lo, lo+.028] + span(lo+.056, hi-.056, 7) + [hi-.028, hi]
        ribbon(skin, us, [0, .085, .20, .4, .66, 1], color, 'armor', .013)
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
            upper += .009
            lower -= .023
        x *= .965 + .035*v
        return (sign*(x + d*abs(t)), lerp(lower, upper, v),
                z + .010*math.sin(math.pi*v) + .013*(1-v) + d*(1-.60*abs(t)**2))

    lens_half = [p[0] for p in lens_sections]
    lens_half += [(a[0]+b[0])/2 for a,b in zip(lens_sections, lens_sections[1:])]
    lens_cols = sorted(set([-t for t in lens_half] + lens_half))
    ribbon(lambda t, v, d: lens(t, v, d-.009, True), lens_cols, span(0, 1, 4),
           RUBBER, 'rubber', .025)
    part('Wrap goggle seal with nose notch')

    lens_rows = span(0, 1, 7)
    points = [[lens(t, v, 0) for t in lens_cols] for v in lens_rows]
    inward = [[lens(t, v, -.009) for t in lens_cols] for v in lens_rows]
    rose_lower = K.R.lin('#95558c')
    rose_upper = K.R.lin('#492546')
    reflected_rose = K.R.lin('#b784b2')

    def rose_color(p):
        t = min(1, abs(p.x) / .209)
        _, _, upper, lower = interpolate(lens_sections, t)
        height = max(0, min(1, (p.y-lower)/(upper-lower)))
        body = rose_lower.lerp(rose_upper, .30*height+.58*height**3+.10*t**2)
        center_falloff = .23*math.exp(-((p.x-.018)/.050)**2)
        side_falloff = .17*math.exp(-((t-.75)/.123)**2)
        return body.lerp(reflected_rose, (center_falloff+side_falloff)*(.85+.15*height))

    mesh_grid(points, inward, '#9a4c95', 'glass', vertex_color=rose_color)
    for v, radius, color in ((.023, .0015, '#aa69a0'), (.976, .0013, '#a7679d')):
        tube([lens(t, v, .0012) for t in lens_cols], radius, color, 'glass', 5)
    for side in (-1, 1):
        etching = [(.295,.834), (.623,.834), (.755,.646), (.717,.513),
                   (.709,.259), (.625,.157), (.468,.115), (.393,.124), (.267,.173)]
        for (t0,v0), (t1,v1) in zip(etching, etching[1:]):
            dt, dv = t1-t0, v1-v0
            size = math.hypot(dt,dv)
            n = (.0036*dv/size, -.0036*dt/size)
            rows = [[lens(side*(lerp(t0,t1,i)+s*n[0]), lerp(v0,v1,i)+s*n[1], .0011)
                     for s in (-1,1)] for i in (0,.25,.5,.75,1)]
            verts = [p for row in rows for p in row]
            quads = [[2*i,2*i+1,2*i+3,2*i+2] for i in range(4)]
            if side < 0:
                quads = [face[::-1] for face in quads]
            K.R.piece(verts, quads, '#af72a8', 'glass', 'none', True)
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

    def lower_seal(t, v, d):
        x, y, z = lens(t, 0)
        sign = math.copysign(1,t)
        low = 0
        high = 1.2
        bottom = y-.018
        for _ in range(10):
            center = (low+high)*.5
            _, _, top_y, _, _, bottom_y = interpolate(jaw_sections, center)
            level = min(1,max(0,(bottom-bottom_y)/(top_y-bottom_y)))
            x_jaw, _, z_jaw = jaw(center,level)
            if x_jaw < abs(x):
                low = center
            else:
                high = center
        anchor = max(z+.002, z_jaw+.003)
        return (x+sign*(.004*(1-v)+abs(t)*d)*abs(t),
                lerp(bottom,y+.001,v), lerp(anchor,z-.002,v)+d*(1-.60*t*t))

    def seal_finish(row, col):
        return ('#282e2e','#35383a','#212628')[row]

    ribbon(lower_seal, lens_cols, [0,.17,.39,1], seal_finish, 'rubber', .013)
    part('Stepped nose gasket seated on the chin shell')

    def undercut(t, v, d=0):
        x, y, z = jaw(t, .033 + .27*v, d-.012)
        return (x, y - (.008+.012*min(1,abs(t)/1.0))*(1-v), z)

    for side in (-1, 1):
        ribbon(lambda t, v, d: undercut(side*t, v, d), span(0, math.pi, 27),
               [0, .16, .52, 1], RUBBER, 'rubber', .018)
        tube([undercut(side*t, .12, -.017) for t in span(.52, math.pi, 25)],
             .009, '#202a28', 'rubber', 6)
        for center in (.53,.76,1.03,2.32,2.60,2.85):
            def liner(t, v, d):
                return undercut(side*t,v,d-.017)

            plate(liner, rectangle(center-.103,center+.103,.065,.58,.031,.088),
                  '#2b3432', 'rubber', depth=.009, top=.006, bevel=.002,
                  edge='#37403c')
    part('Turned-in jaw edges and padded neck opening')

    # The intake carrier is a distinct shell in front of the curved chin bar.
    # Its slat shoulders sit behind the beveled throat and key into its sidewalls.
    chin_sections = [(-.043,.319), (-.022,.323), (.012,.333), (.052,.341),
                     (.095,.344), (.133,.341), (.161,.335), (.200,.323)]

    def chin(x, y, d=0):
        z, = interpolate(chin_sections, y)
        return (x, y, z - 1.18*x*x + d)

    chin_mask = [(0,-.043), (-.058,-.038), (-.088,-.012), (-.094,.061),
                 (-.123,.104), (-.122,.153), (-.079,.147), (-.044,.200),
                 (.044,.200), (.079,.147), (.122,.153), (.123,.104),
                 (.094,.061), (.088,-.012), (.058,-.038)]
    plate(chin, chin_mask, '#343d3e', 'steel', depth=.028, top=.010,
          bevel=.003, edge='#57625f', inset=.95)
    inlet = [(-.047,-.038), (.047,-.038), (.071,-.005), (.071,.111),
             (.041,.159), (-.041,.159), (-.071,.111), (-.071,-.005)]
    throat = inset(inlet, .80, .88)
    frame(chin, [(-.012,inlet), (.014,inlet), (.020,inset(inlet,.94,.97)),
                 (.019,throat), (.007,inset(throat,.93,.97))],
          ['#262d30', '#576362', '#414b4d', '#252c2d', '#202527'])
    plate(chin, inset(throat,1.09,1.07), '#15191b', 'steel', top=.010,
          depth=.014, bevel=.001, inset=.99)
    for y, width in ((-.016,.047), (.009,.055), (.035,.056), (.061,.056),
                     (.087,.056), (.113,.051)):
        profile = ((-.009,.007), (-.009,.015), (-.003,.018),
                   (.007,.017), (.010,.013), (.010,.006))
        ends = [[chin(side*(width-.26*abs(d-.012)), y+dy, d)
                 for dy,d in profile] for side in (-1,1)]
        K.solid(ends, ['#272e30','#505b5c','#434c4e',
                       '#79827f','#3a4446','#1c2425'], bone, mat='steel', smooth=False)
    plate(chin, [(-.036,.161), (.036,.161), (.047,.191), (-.047,.191)],
          '#596666', 'steel', depth=.008, top=.018, bevel=.002, edge='#788581')
    for side in (-1, 1):
        plate(chin, [(side*x,y) for x,y in ((.057,.168),(.062,.174),(.076,.155),
                                            (.072,.149))],
              RECESS, 'rubber', top=.019, depth=.006, bevel=.002)
    part('Graphite chin guard with inset intake louvres')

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
        def duct(u, v, d):
            return cheek(.687+.302*u+.049*v, .176+.062*u+.235*v, d)

        duct_outer = rectangle(0,1,0,1,.086,.104)
        duct_mouth = inset(duct_outer,.85,.77)
        frame(duct, [(0,duct_outer),(.017,duct_outer),(.020,inset(duct_outer,.96,.93)),
                     (.018,duct_mouth),(.011,inset(duct_mouth,.99))],
              [OLIVE_DARK,OLIVE_EDGE,'#303b35','#252b29','#202626'])
        plate(duct, inset(duct_mouth,1.04), RECESS, 'rubber', top=.013,
              depth=.012, bevel=.001, inset=.98)
        for u in span(.168, .832, 5):
            plate(duct, rectangle(u-.020,u+.020,.155,.845,.005,.044), '#424a47',
                  'steel', top=.016, depth=.006, bevel=.0018, edge='#727d73', inset=.93)
        for v in (.370,.640):
            plate(duct, rectangle(.105,.895,v-.029,v+.029,.031,.008), '#393f3e',
                  'steel', top=.017, depth=.006, bevel=.0015, edge='#58645d', inset=.94)

        channel = rectangle(1.067,1.234,.126,.950,.032,.057)
        channel_mouth = inset(channel,.69,.88)
        frame(cheek, [(-.007,channel),(.016,channel),(.022,inset(channel,.94,.96)),
                      (.019,channel_mouth),(.007,inset(channel_mouth,.88,.96))],
              [OLIVE_DARK,'#587057','#35463a','#212827','#202626'], 'armor')
        plate(cheek, inset(channel_mouth,1.05), RECESS, 'rubber', top=.009,
              depth=.008, bevel=.001, inset=.99)
        for v in span(.239,.843,6):
            bar = rectangle(1.090,1.211,v-.032,v+.032,.012,.013)
            plate(cheek, bar, '#3c4643', 'steel', top=.016, depth=.009,
                  bevel=.0025, edge='#65716a', inset=.94)
        part('Left cheek intake and vertical duct' if side > 0 else
             'Right cheek intake and vertical duct')

        pad_sections = [(1.205,.212,.875), (1.251,.151,.950), (1.369,.072,.974),
                        (1.565,.067,.978), (1.758,.083,.980), (1.895,.111,.974),
                        (2.047,.148,.971), (2.198,.194,.937), (2.312,.306,.885),
                        (2.362,.372,.812)]

        def bumper(t, v, d, chamfer=1, level=0):
            low, high = interpolate(pad_sections, t)
            y = cheek(t, lerp(low,high,v), 0)[1]
            x, _, z = cheek(t, .55, d+.014+level)
            outside = cheek(t, lerp(low,high,v), d+.002+level)
            bevel = min(v/.21, (1-v)/.16, chamfer, 1)
            return (lerp(outside[0],x,bevel), y, lerp(outside[2],z,bevel))

        def underpad(t, v, d):
            return bumper(t,v,d-.009)

        ribbon(underpad, [p[0] for p in pad_sections], [0,.21,.84,1],
               '#29382f', 'armor', .013, smooth=False)
        for stations, level, pigment in (
            ([1.205,1.258,1.369,1.565,1.758,1.866,1.910], .003, OLIVE),
            ([1.937,1.978,2.047,2.198,2.286,2.330,2.362], -.0005, '#405240'),
        ):
            lo, hi = stations[0], stations[-1]

            def pad(t, v, d):
                chamfer = min((t-lo)/.052,(hi-t)/.052,1)
                return bumper(t,v,d,chamfer,level)

            def pad_finish(row, col):
                if row == 0:
                    return '#394a3c'
                if row == 2:
                    return '#53634d'
                return pigment

            ribbon(pad, stations, [0,.21,.84,1], pad_finish, 'armor', .021, smooth=False)
        part('Left segmented side impact pad' if side > 0 else 'Right segmented side impact pad')

    def nape(t, v, d=0):
        return jaw(math.pi+t, v, d) if t < 0 else jaw(-math.pi+t, v, d)

    rear_armor = [(-.693,.108), (-.582,.032), (-.307,-.008), (.307,-.008),
                  (.582,.032), (.693,.108), (.516,.273), (.253,.298),
                  (.181,.474), (-.181,.474), (-.253,.298), (-.516,.273)]
    plate(nape, rear_armor, '#242d2b', 'rubber', depth=.026, top=.009,
          bevel=.003, edge='#333d38', inset=.96)
    hatch = [(-.166,.020), (.166,.020), (.236,.113), (.211,.323),
             (.156,.429), (-.156,.429), (-.211,.323), (-.236,.113)]
    frame(nape, [(0,hatch),(.011,hatch),(.016,inset(hatch,.94,.95)),
                 (.014,inset(hatch,.79,.83)),(.009,inset(hatch,.74,.78))],
          ['#252d2f','#4b5552','#383f40','#313939','#262e2c'])
    plate(nape, inset(hatch,.79,.83), '#353c3d', 'steel', depth=.013, top=.011,
          bevel=.002, edge='#4a5551', inset=.96)
    plate(nape, rectangle(-.113,.113,.129,.323,.024,.027),
          '#373f3e', 'rubber', depth=.006, top=.012, bevel=.0018, edge='#49534d')
    for sign in (-1, 1):
        plate(nape, [(sign*x,y) for x,y in ((.246,.053),(.471,.075),(.492,.140),
                     (.439,.259),(.269,.276))], '#313b38', 'steel',
              top=.011, depth=.015, bevel=.003, edge='#49534d')
        plate(nape, [(sign*x,y) for x,y in ((.508,.079),(.626,.130),(.615,.210),
                     (.490,.244),(.466,.213))], '#2b3733', 'rubber',
              top=.009, depth=.014, bevel=.0025, edge='#3e4841')
        slot = rectangle(sign*.437-.035,sign*.437+.035,.395,.666,.009,.041)
        plate(nape, slot, '#303c34', 'rubber', top=.007, depth=.009,
              edge='#485348')
        plate(nape, inset(slot,.65,.81), '#212b26', 'rubber', top=.008, depth=.003,
              bevel=.001)
    hatch_seat = rectangle(-.154,.154,.550,.760,.022,.031)
    frame(nape, [(-.005,hatch_seat),(.005,hatch_seat),(.008,inset(hatch_seat,.96,.94)),
                 (.007,inset(hatch_seat,.76,.78)),(.003,inset(hatch_seat,.72,.73))],
          [OLIVE_DARK,'#51624b','#394b3c','#37453a','#344336'], 'armor')
    plate(nape, inset(hatch_seat,.78,.81), '#495848',
          top=.006, bevel=.0015, edge='#5b6856')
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
    ribbon(lambda t,v,d: strap(t,.89+.29*v,d-.011), span(1.46,math.tau-1.46,34),
           [0,.28,1], '#314035', 'armor', .013)

    for mirror in (False, True):
        def hinge(t, v, d):
            angle = math.tau-t if mirror else t
            x, _, z = strap(angle, .5, d-.010)
            return (x, .246 + v*.191, z)

        hinge_sections = [(1.002,.403), (1.118,.606), (1.256,.741), (1.402,.803),
                          (1.570,.760), (1.748,.598), (1.894,.432)]

        def hinge_skin(t, v, d):
            top, = spline(hinge_sections, t)
            bevel = min(v/.17, (1-v)/.18, (t-1.002)/.10, (1.894-t)/.13, 1)
            height = lerp(.432, max(.451, top), v)
            clearance = max(0, min(1, (height-.454)/.092))
            return hinge(t, height, d-.003+clearance*(.009+.010*bevel))

        ribbon(hinge_skin, span(1.002,1.894,15), [0,.15,.40,.68,.87,1],
               '#333c3d', 'steel', .017)
        tube([hinge_skin(t,.89,.0011) for t in span(1.111,1.809,12)],
             .0013, '#636c67', 'steel', 5)
        tube([hinge_skin(t,.66,.0011) for t in span(1.225,1.682,9)],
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
