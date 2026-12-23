"""Solar Hunter Visor. The sprite establishes red enamel, lime glass and steel.

In the sheet the front is 223 by 262 px and the profile is 228 by 245 px.
The shield spans 149 by 101 px, with the top at 34% and heel at 72% of the
front height. The lower cheek tubes end alongside the narrow stepped jaw.
The back closes with a red nape band over black slatted neck protection.

Matched sections below use the neck pivot. Heights are game Y, profiles
give half-width, forward projection and rear extent in game units.
"""

import math
from bisect import bisect_right

COVERS = 'head'
SECTIONS = (
    (-.044, .041, .247, .170),
    (-.024, .064, .257, .092),
    (.024, .108, .266, -.040),
    (.080, .149, .275, -.145),
    (.130, .180, .278, -.199),
    (.195, .215, .280, -.230),
    (.256, .237, .275, -.255),
    (.315, .246, .269, -.267),
    (.375, .240, .263, -.263),
    (.430, .219, .226, -.250),
    (.480, .185, .179, -.223),
    (.522, .146, .130, -.186),
    (.553, .103, .077, -.143),
    (.572, .064, .034, -.100),
    (.581, .025, -.012, -.060),
    (.583, .005, -.031, -.041),
)

RED = '#ae3a35'
PAINT = '#ba443e'
LIGHT_RED = '#c2534a'
DARK_RED = '#89312f'
INK = '#161b20'
LINER = '#252b30'
EDGE = '#424a4c'
STEEL = '#87959d'
LIGHT_STEEL = '#a0aeb5'
GUN = '#414a50'
ENAMEL = 'Solar red enamel'
OPTIC = 'Solar lime shield'
ALLOY = 'Solar brushed alloy'


def linear(stations, value):
    i = max(0, min(len(stations) - 2, bisect_right(stations, (value, math.inf)) - 1))
    x0, y0 = stations[i]
    x1, y1 = stations[i + 1]
    t = min(1, max(0, (value - x0) / (x1 - x0)))
    return y0 + (y1 - y0) * t


def sections_at(y):
    i = max(0, min(len(SECTIONS) - 2, bisect_right(SECTIONS, (y, math.inf)) - 1))
    y0, *start = SECTIONS[i]
    y1, *end = SECTIONS[i + 1]
    step = y1 - y0
    t = min(1, max(0, (y - y0) / step))
    t2, t3 = t*t, t*t*t
    before = SECTIONS[max(0, i - 1)]
    after = SECTIONS[min(len(SECTIONS) - 1, i + 2)]
    return tuple(
        (2*t3 - 3*t2 + 1)*a + (t3 - 2*t2 + t)*step*(b - p)/(y1 - before[0])
        + (-2*t3 + 3*t2)*b + (t3 - t2)*step*(q - a)/(after[0] - y0)
        for a, b, p, q in zip(start, end, before[1:], after[1:])
    )


def longitudinal_exponent(y):
    return linear(((.12, 1.50), (.27, 2.14), (.38, 2.00), (.50, 1.08)), y)


def radial(angle, y, depth=0):
    width, fore, aft = sections_at(y)
    middle = (fore + aft) * .5
    s, c = math.sin(angle), math.cos(angle)
    p = longitudinal_exponent(y) if c >= 0 else .93
    return (
        math.copysign(width*abs(s)**.92, s) + s*depth,
        y + max(0, (y - .30)/.28)*depth,
        middle + (fore - middle)*math.copysign(abs(c)**p, c) + c*depth,
    )


def face(x, y, depth=0, rear=False):
    width, _, _ = sections_at(y)
    angle = math.asin(min(.999, (abs(x) / width)**(1/.92)))
    angle = math.copysign(angle, x)
    z = radial(math.pi - angle if rear else angle, y)[2]
    return (x, y, z - depth if rear else z + depth)


def flank(side, z, y, depth=0):
    width, fore, aft = sections_at(y)
    middle = (fore + aft) * .5
    power = longitudinal_exponent(y) if z >= middle else .93
    cos_angle = min(1, abs(z - middle) / (fore - middle))**(1/power)
    x = width * (1 - cos_angle*cos_angle)**.46
    return (side*(x + depth), y, z)


def roof(x, z, depth=0):
    low, high = .345, .583
    for _ in range(18):
        y = (low + high)*.5
        width, _, _ = sections_at(y)
        if abs(x) <= width and face(x, y, rear=True)[2] <= z <= face(x, y)[2]:
            low = y
        else:
            high = y
    return (x, low + depth, z)


def angular_patch(shell, limit, base, top, color, material, depth, rows=16, cols=48):
    grid = []
    for i in range(rows + 1):
        t = i/rows
        row = []
        for j in range(cols + 1):
            a = limit[0] + (limit[1] - limit[0])*j/cols
            y = base(a)*(1 - t) + top(a)*t
            row.append(radial(a, y, depth))
        grid.append(row)
    shell(grid, color, inward(.018), mat=material)


def inward(amount):
    def offset(point):
        x, y, z = point
        nx, ny, nz = x/.24, (y - .28)/.31, (z + .018)/.27
        length = math.sqrt(nx*nx + ny*ny + nz*nz)
        return (-amount*nx/length, -amount*ny/length, -amount*nz/length)
    return offset


def curved_plate(K, mapper, outline, center, levels, material):
    """Closed plate with a curved field and separately shaded machined edges."""
    verts = []
    count = len(outline)
    faces, colors = [], []
    u0, v0 = center
    for n, (scale, depth, color) in enumerate(levels):
        verts.extend(mapper(u0 + (u - u0)*scale, v0 + (v - v0)*scale, depth)
                     for u, v in outline)
        if n:
            for i in range(count):
                j = (i + 1) % count
                faces.append(((n - 1)*count + i, (n - 1)*count + j, n*count + j, n*count + i))
                colors.append(color)
    faces.append(tuple(reversed(range(count))))
    colors.append(levels[0][2])
    end = len(verts) - count
    hub = len(verts)
    verts.append(mapper(u0, v0, levels[-1][1]))
    for i in range(count):
        faces.append((end + i, end + (i + 1) % count, hub))
        colors.append(levels[-1][2])
    K.R.closed_solid([K.V(p) for p in verts], faces, colors, material, '', True)


def perimeter(grid):
    return grid[0] + [row[-1] for row in grid[1:]] + grid[-1][-2::-1] + [
        row[0] for row in grid[-2:0:-1]
    ]


def eye_grid(spread, depth, rows=24, cols=40):
    brow = ((0, .359), (.23, .359), (.30, .365), (.42, .365), (.50, .351),
            (.59, .354), (.68, .361), (.91, .374), (1, .373))
    width = ((0, .173), (.075, .179), (.24, .176), (.40, .161),
             (.58, .133), (.76, .094), (.93, .055), (1, .043))
    grid = []
    for j in range(rows + 1):
        v = j/rows
        row = []
        for i in range(cols + 1):
            u = 2*i/cols - 1
            x = u*linear(width, v)*spread
            bottom = .132 + .003*abs(u)**6
            y = (1 - v)*linear(brow, abs(u)) + v*bottom
            y = .250 + (y - .250)*spread
            d = depth + .008*math.sin(math.pi*v)*math.cos(.65*u)
            row.append(face(x, y, d))
        grid.append(row)
    return grid


def crown_edge(angle):
    deg = abs(math.degrees(angle))
    return linear(((0, .380), (13, .380), (16, .386), (23, .385), (27, .376),
                   (31, .381), (45, .399), (53, .394), (68, .374), (78, .339),
                   (92, .311), (114, .291), (141, .286), (180, .288)), deg)


def fit_crown(K, shell, part):
    angular_patch(shell, (-math.pi, math.pi),
                  lambda a: linear(((0, -.040), (40, .018), (68, .096),
                                    (92, .140), (126, .154), (180, .147)), abs(math.degrees(a))),
                  lambda a: .578, LINER, 'rubber', -.026, 10, 36)
    part('Wrapped shell liner and neck return')

    angular_patch(shell, (-math.pi, math.pi), crown_edge, lambda a: .583,
                  RED, ENAMEL, 0, 22, 64)
    K.ball((0, .581, -.036), (.019, .0035, .018), RED, mat=ENAMEL, segments=16, rings=8)

    # A continuous raised strip runs over the high point of the crown.
    def rail_width(z):
        return linear(((-.253, .051), (-.205, .062), (-.092, .070), (.035, .067),
                       (.145, .059), (.245, .048), (.255, .046)), z)

    grid = []
    rear_rows = 9
    for j in range(rear_rows):
        t = j/rear_rows
        row = []
        for i in range(11):
            u = 2*i/10 - 1
            x = u*(.050 + t*.001)
            roof_y = roof(x,-.253)[1]
            y = .320*(1 - t) + roof_y*t
            surface = face(x, y, .005*(1 - t), rear=True)
            row.append((x, y + t*(.006 - .003*abs(u)**8), surface[2]))
        grid.append(row)
    for j in range(34):
        z = -.253 + .502*j/33
        grid.append([roof(rail_width(z)*(2*i/10 - 1), z,
                          .006 - .003*abs(2*i/10 - 1)**8) for i in range(11)])
    shell(grid, PAINT, (0, -.011, 0), mat=ENAMEL)
    for side in (-1, 1):
        channel = [face(row[0 if side < 0 else -1][0] + side*.003,
                        row[0 if side < 0 else -1][1], .001, rear=True) for row in grid[:rear_rows]]
        channel.extend(roof(side*(rail_width(z) + .003), z, .0005)
                       for z in [-.253 + .502*j/46 for j in range(47)])
        K.sweep(channel, [.0008] + [.0018]*(len(channel) - 2) + [.0008],
                '#512724', mat='rubber', segments=6)
        insert = []
        for y,lo,hi in ((.398,.061,.111),(.406,.059,.121),(.422,.061,.120),
                        (.440,.069,.113),(.451,.075,.101),(.458,.088,.093)):
            insert.append([face(side*(lo + (hi - lo)*i/10),y,.006)
                           for i in range(11)])
        shell(insert, '#ae403b', (0,0,-.012), mat=ENAMEL)
        rim = perimeter(insert)
        K.sweep(rim + rim[:1], .0012, '#65302e', mat=ENAMEL, segments=6)
    part('Crown armor and folded brow plate')


def fit_shield(K, shell, part):
    gasket = eye_grid(1.105, .018, 10, 26)
    shell(gasket, INK, (0, 0, -.029), mat='rubber')
    track = perimeter(eye_grid(1.044, .024, 21, 32))
    K.sweep(track + track[:1], .0060, EDGE, mat='steel', segments=8)
    track = perimeter(eye_grid(1.007, .025, 21, 32))
    K.sweep(track + track[:1], .0036, '#32421f', mat='rubber', segments=8)
    shell(eye_grid(.987, .029, 34, 40), '#9dcc40', (0, 0, -.018), mat=OPTIC)
    shield = part('Shaped gasket and continuous lime shield')
    mesh = shield.data
    tint = mesh.color_attributes['Col'].data
    index = mesh.materials.find(OPTIC)
    for poly in mesh.polygons:
        if poly.material_index != index:
            continue
        for loop in poly.loop_indices:
            x, _, y = mesh.vertices[mesh.loops[loop].vertex_index].co
            # Thin deposition bands and a brighter center give the curved shield depth.
            tone = .86 + .13*math.exp(-35*x*x) + .032*math.sin(154*math.pi*y)
            r, g, b, a = tint[loop].color
            tint[loop].color = (r*tone, g*tone, b*tone, a)


def wing(K, A, shell, part):
    inside = (
        (.200,.392),(.192,.362),(.187,.315),(.172,.278),(.145,.245),(.112,.209),
        (.079,.172),(.053,.133),(.042,.092),(.034,.042),(.027,-.012),(.020,-.034))
    outside = (
        (.222,.407),(.232,.370),(.231,.315),(.218,.273),(.196,.232),(.158,.185),
        (.119,.143),(.088,.094),(.069,.044),(.058,.001),(.045,-.032),(.026,-.043))
    across = ((0,.015),(.10,.028),(.32,.034),(.72,.031),(.92,.018),(1,.006))
    for side in (-1, 1):
        rows = []
        for i,((xi, yi), (xo, yo)) in enumerate(zip(inside, outside)):
            rows.append([face(side*(xi + (xo - xi)*t), yi + (yo - yi)*t,
                              depth*linear(((0,1),(9,1),(11,.60)),i))
                         for t, depth in across])
        shell(rows, PAINT, inward(.029), mat=ENAMEL)
        for index in (3,6):
            xi,yi = inside[index]
            xo,yo = outside[index]
            seam = [face(side*(xi + (xo - xi)*t),yi + (yo - yi)*t,
                         linear(across,t) + .0005) for t in (.08,.10,.32,.72,.92,.96)]
            K.sweep(seam,[.0009,.00135,.0016,.0016,.00135,.0009],
                    '#65302a',mat=ENAMEL,segments=6)
    chin = [(-.054,.132),(.054,.132),(.046,.061),(.035,-.018),(.023,-.044),
            (-.023,-.044),(-.035,-.018),(-.046,.061)]
    A.panel(face, chin, RED, '', top=.016, thick=.049, b=.005, mat=ENAMEL)
    toe = [(-.036,-.014),(-.030,-.028),(-.019,-.035),(.019,-.035),(.030,-.028),
           (.036,-.014),(.037,-.030),(.025,-.040),(.014,-.044),(-.014,-.044),
           (-.025,-.040),(-.037,-.030)]
    A.panel(face, toe, PAINT, '', top=.026, thick=.021, b=.003, mat=ENAMEL, edge=RED)
    recessed = [(-.046,.128),(.046,.128),(.040,.056),(.028,-.021),
                (.019,-.026),(-.019,-.026),(-.028,-.021),(-.040,.056)]
    A.panel(face, recessed, INK, '', top=.023, thick=.021, b=.003, mat='rubber')
    for low, high, width in (
        (.095,.129,.042),(.065,.089,.038),(.037,.060,.034),(.010,.033,.030),(-.019,.006,.025)
    ):
        outline = [(-width + .007,low), (0,low - .0015), (width - .007,low),
                   (width - .002,low + .004), (width,high - .004),
                   (width - .003,high), (0,high + .002),
                   (-width + .003,high), (-width,high - .004), (-width + .002,low + .004)]
        curved_plate(K, face, outline, (0,(low + high)*.5),
                     ((1, .013, GUN), (1, .028, GUN), (.87, .037, LIGHT_STEEL),
                      (.72, .038, STEEL), (.37, .038, STEEL)), ALLOY)
    part('Cheek rails and five-tier jaw grille')


def sides(K, shell, part):
    pod = ((.087,.339),(.060,.369),(.012,.379),(-.043,.369),(-.097,.344),
           (-.141,.310),(-.146,.267),(-.129,.245),(-.080,.224),(-.029,.224),
           (.002,.249),(.050,.260),(.086,.278))
    cap = ((.067,.332),(.048,.350),(.014,.359),(-.038,.351),(-.087,.327),
           (-.118,.299),(-.122,.268),(-.106,.252),(-.068,.238),(-.035,.241),
           (-.014,.264),(.035,.271),(.069,.287))
    coupler = ((.071,.287),(.097,.257),(.128,.210),(.115,.178),(.082,.164),
               (.041,.182),(-.001,.229),(.007,.257),(.035,.283))
    for side in (-1, 1):
        mapping = lambda z, y, d: flank(side, z, y, d)
        curved_plate(K, mapping, pod, (-.025,.303),
                     ((1,-.016,INK),(1,.007,INK),(.94,.018,EDGE),(.76,.019,INK)),
                     'rubber')
        curved_plate(K, mapping, pod, (-.022,.303),
                     ((.94,.007,DARK_RED),(.94,.014,DARK_RED),(.86,.023,LIGHT_RED),
                      (.71,.028,RED),(.34,.030,RED)), ENAMEL)
        curved_plate(K, mapping, cap, (-.021,.309),
                     ((1,.016,DARK_RED),(1,.023,DARK_RED),(.92,.035,LIGHT_RED),
                      (.77,.037,PAINT),(.44,.038,PAINT)), ENAMEL)
        curved_plate(K, mapping, coupler, (.059,.225),
                     ((1,-.007,INK),(1,.016,INK),(.90,.029,DARK_RED),
                      (.83,.040,LIGHT_RED),(.64,.045,RED),(.35,.043,RED)), ENAMEL)
        vent = ((-.125,.305),(-.114,.302),(-.111,.280),(-.117,.268),(-.129,.272))
        curved_plate(K, mapping, vent, (-.119,.287),
                     ((1,.012,GUN),(1,.029,EDGE),(.79,.031,INK),(.48,.030,INK)),
                     'steel')
        # A fitted stepped seam follows the ear panel onto the coupling.
        arc = ((.042,.337,.031),(.030,.321,.037),(.030,.310,.039),
               (.011,.297,.040),(.002,.284,.038),(-.014,.279,.036))
        K.sweep([mapping(z,y,d) for z,y,d in arc],
                [.0008,.0015,.0015,.0015,.0015,.0008], '#572724',
                mat=ENAMEL, segments=6)
    part('Red temple pods and intake covers')

    path = ((.237,.218,.068),(.226,.183,.092),(.211,.148,.114),(.187,.119,.142),
            (.156,.092,.170),(.120,.074,.199),(.087,.068,.219),(.052,.062,.238))
    for side in (-1, 1):
        points = [K.V((side*x,y,z)) for x,y,z in path]
        K.sweep(points, [(.025,.023),(.027,.025),(.027,.029),(.030,.029),
                         (.028,.028),(.025,.025),(.024,.022),(.020,.018)],
                INK, mat='rubber', segments=12)
        for i, (a,b) in enumerate(zip(points[1:-1], points[2:])):
            radii = (.031, .034, .035, .034, .030, .027)
            r = radii[i]
            K.sweep([a.lerp(b,t) for t in (.034,.14,.48,.85,.962)],
                    [(.96*r,.96*r),(r,r),(r*1.02,r),(r,r),(.96*r,.96*r)],
                    STEEL if i < 5 else GUN, mat=ALLOY, segments=12, smooth=False)
        # Substantial molded connections at both ends of each articulated hose.
        K.sweep([points[0], points[0].lerp(points[1],.64), points[1]],
                [.035,.035,.031], GUN, mat=ALLOY, segments=10, smooth=False)
        saddle = [points[-2].lerp(points[-1],.78), points[-1], K.V((side*.032,.063,.255))]
        K.sweep(saddle, [.029,.030,.021], LINER, mat='rubber', segments=10)
    part('Articulated steel cheek ducts')


def rear_guard(K, A, shell, part):
    def back(x, y, d):
        return face(x, y, d, rear=True)

    outline = [(-.195,.251),(-.188,.215),(-.154,.171),(-.120,.140),(-.069,.119),
               (0,.108),(.069,.119),(.120,.140),(.154,.171),(.188,.215),(.195,.251),
               (.163,.268),(0,.280),(-.163,.268)]
    curved_plate(K, back, outline, (0,.192),
                 ((1,-.010,INK),(1,.010,INK),(.92,.017,EDGE),
                  (.80,.020,LINER),(.42,.019,LINER)), 'rubber')
    for i, y in enumerate((.239, .206, .173, .143)):
        wide = .157 - .017*i
        station = [(-wide,y+.010),(-wide*.88,y-.016),(0,y-.017),
                   (wide*.88,y-.016),(wide,y+.010),(wide*.75,y+.015),
                   (0,y+.019),(-wide*.75,y+.015)]
        curved_plate(K, back, station, (0,y),
                     ((1,.010,INK),(1,.023,INK),(.92,.031,GUN),
                      (.69,.031,'#50595d'),(.32,.030,GUN)), ALLOY)
        vent_y = y - .010
        K.sweep([back(wide*t,vent_y - .001*(1 - abs(t)),.030)
                 for t in (-.76,-.60,-.30,0,.30,.60,.76)],
                .0038, INK, mat='rubber', segments=7)

    angles = [math.radians(106 + i*148/56) for i in range(57)]
    for y, height in ((.263,.025),(.295,.028)):
        rows = [[radial(a,y + dv + .012*abs(math.sin(a)),depth) for a in angles]
                for dv, depth in ((0,-.002),(.004,.005),(height-.004,.007),(height,.001))]
        shell(rows, RED if y > .270 else DARK_RED, inward(.023), mat=ENAMEL)
    part('Rear nape plates and stepped exhaust')


def model(K, A, shell, part, w):
    K.R.MATERIALS[ENAMEL] = (.30, .48, None, 0)
    K.R.MATERIALS[OPTIC] = (.106, .27, '#9ccf38', .055)
    K.R.MATERIALS[ALLOY] = (.30, .49, None, 0)
    shader = K.R.material(OPTIC).node_tree.nodes['Principled BSDF']
    shader.inputs['Coat Weight'].default_value = .32
    shader.inputs['Coat Roughness'].default_value = .11

    fit_crown(K, shell, part)
    fit_shield(K, shell, part)
    wing(K, A, shell, part)
    sides(K, shell, part)
    rear_guard(K, A, shell, part)
