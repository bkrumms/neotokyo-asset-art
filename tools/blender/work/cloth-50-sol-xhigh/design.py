"""Obsidian Life Suit, cloth/50, on the Citizen torso rig.

Reference ratios from the front and left profile:
    belt       y 1.04, half width .213, front .175, back .175
    display    y 1.36, half width .240, front .205, back .196
    mantle     y 1.54, half width .295, front .181, back .184
    collar     y 1.66, half width .120, front .118, back .145
The rear closure is a full-width pleated plum cape pinned near the shoulder
seams. The inset service display, silver laminar gorget and belted plum textile
are the three signature shapes. The cape ends behind the knees for Citizen fit.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS = 'torso'
TORSO = 'torso'
INK = '#212029'
SEAL = '#2d2e38'
GRAPHITE = '#4b535e'
STEEL = '#7a8791'
SILVER = '#8e9ba2'
BRIGHT = '#aebbc1'
PLUM = '#47374e'
PLUM_DARK = '#34283b'
PLUM_SHADOW = '#2d2234'
PLUM_EDGE = '#685472'
BLUE = '#5f9fc7'
ORANGE = '#cf6947'
MINT = '#79b599'

ROWS = [
    (1.002,.207,.154,.159),(1.066,.211,.165,.168),(1.151,.208,.158,.158),
    (1.243,.224,.172,.173),(1.339,.251,.188,.185),(1.426,.284,.200,.192),
    (1.504,.296,.186,.183),(1.574,.265,.155,.168),
    (1.624,.202,.132,.145),(1.663,.113,.106,.111),
]


def body(u, y, d=0):
    for a, b in zip(ROWS, ROWS[1:]):
        if y <= b[0]:
            t = max(0, (y-a[0])/(b[0]-a[0]))
            break
    else:
        t = 1
    w, f, r = [a[i]+(b[i]-a[i])*t for i in (1,2,3)]
    s, c = math.sin(u), math.cos(u)
    return Vector(((w+d)*math.copysign(abs(s)**.84,s), y,
                   ((f if c >= 0 else r)+d)*math.copysign(abs(c)**.84,c)))


def face(x, y, d, reverse):
    width = body(math.pi/2,y).x
    a = math.copysign(math.asin(min(.997, abs(x/width)**(1/.84))),x)
    p = body(math.pi-a if reverse else a,y,d)
    p.x = x + .33*math.sin(a)*d
    return p


def front(x, y, d=0):
    return face(x,y,d,False)


def back(x, y, d=0):
    return face(x,y,d,True)


def octagon(x, y, w, h, cut):
    return [(x - w + cut, y + h), (x + w - cut, y + h), (x + w, y + h - cut),
            (x + w, y - h + cut), (x + w - cut, y - h), (x - w + cut, y - h),
            (x - w, y - h + cut), (x - w, y + h - cut)]


def mirror(poly, side):
    return [(x * side, y) for x, y in poly]


def stamp(K, A, surface, outline, color, edge, top, thick, bone=TORSO,
          mat='armor', bevel=.10, refine=False):
    """Press a closed sheet with a return and a bevel into a curved surface."""
    cap = A.shrink(outline, 1 - bevel)
    if refine:
        center = sum((Vector(p) for p in cap), Vector((0,0))) / len(cap)
        u, v = center
        scale_x = (surface(u+.012,v,top) - surface(u-.012,v,top)).length / .024
        scale_y = (surface(u,v+.012,top) - surface(u,v-.012,top)).length / .024
        scale = Vector((scale_x, scale_y))
        pitch = .052
        samples = []
        for a, b in zip(cap, cap[1:] + cap[:1]):
            a, b = Vector(a), Vector(b)
            span = (b-a) * scale
            steps = max(1, math.ceil(span.length / pitch))
            samples.extend(a.lerp(b, i/steps) * scale for i in range(steps))
        perimeter = list(range(len(samples)))
        low_x, high_x = min(p.x for p in samples), max(p.x for p in samples)
        low_y, high_y = min(p.y for p in samples), max(p.y for p in samples)
        for j in range(math.ceil((high_y-low_y)/pitch)):
            for i in range(math.ceil((high_x-low_x)/pitch)):
                samples.append(Vector((low_x + (i+.37)*pitch, low_y+(j+.51)*pitch)))
        uv, _, triangles, ids, _, _ = delaunay_2d_cdt(samples, [], [perimeter], 1, 1e-6)
        indexes = {i: k for k, origins in enumerate(ids) for i in origins}
        order = [indexes[i] for i in perimeter]
        cap = [(p.x/scale.x, p.y/scale.y) for p in uv]
        outline = [center + (Vector(p) - center) / (1-bevel) for p in cap]
    else:
        triangles = tessellate_polygon([[Vector((u, v, 0)) for u, v in cap]])
        order = list(range(len(outline)))

    bottom = top - thick
    ledge = top - min(thick * .31, .006)
    verts = [surface(x, y, d) for d in (bottom, ledge) for x, y in outline]
    rim = len(outline)
    verts.extend(surface(x, y, top) for x, y in cap)
    faces = [tuple(reversed(tri)) for tri in triangles]
    colors = [color] * len(triangles)
    for i, j in zip(order, order[1:] + order[:1]):
        faces.extend([(i, j, j + rim, i + rim), (i + rim, j + rim, j + rim * 2, i + rim * 2)])
        colors.extend([color, edge])
    faces.extend(tuple(i + rim * 2 for i in tri) for tri in triangles)
    colors.extend([color] * len(triangles))
    K.R.closed_solid(verts, faces, colors, mat, bone, refine)


def seam(K, surf, points, offset, color, bone=TORSO, radius=.004):
    K.sweep([surf(x, y, offset) for x, y in points], radius,
            color, bone, 'rubber', segments=6, end='flat')


def screw(K, surf, x, y, offset, size=.009, bone=TORSO):
    K.rod(surf(x, y, offset - .003), surf(x, y, offset + .002), size, size,
          INK, bone, 'steel', segments=8, bevel=.001)
    K.rod(surf(x, y, offset + .001), surf(x, y, offset + .004), size * .58, size * .50,
          STEEL, bone, 'steel', segments=7, bevel=.001)


def arm_surface(a, b, side, r0, r1):
    axis = (b - a).normalized()
    front = (Vector((0, 0, 1)) - axis * axis.z).normalized()
    outward = front.cross(axis) * side

    def surf(u, t, d=0):
        radius = r0 + (r1-r0) * t + d
        return a.lerp(b, t) + radius * (front * math.cos(u) + outward * math.sin(u))
    return surf


def textile(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.006) for i in range(28)] for y,*_ in ROWS],
            [PLUM_DARK],TORSO,'cloth',smooth=True)
    # Fitted quilting widens under the arms and tapers across the belt.
    for i in range(9):
        y = 1.105 + i*.045
        for s in (-1,1):
            outline = mirror([(.015,y+.024),(.088,y+.030),(.152,y+.028),
                              (.218+max(i-2,0)*.008,y+.013),
                              (.210+max(i-2,0)*.008,y-.017),(.151,y-.018),
                              (.072,y-.015),(.015,y-.023)],s)
            stamp(K,A,front,outline,PLUM,'#55415f',
                  .009,.022,mat='cloth',bevel=.15,refine=True)
    for s in (-1,1):
        rail = mirror([(.114,1.605),(.167,1.591),(.191,1.530),(.181,1.428),
                       (.164,1.341),(.167,1.254),(.150,1.163),(.154,1.073),
                       (.110,1.071),(.102,1.157),(.113,1.264),(.109,1.341),
                       (.132,1.462),(.129,1.531)],s)
        stamp(K,A,front,rail,PLUM,PLUM_EDGE,.032,.031,mat='cloth',refine=True)
        for dx in (0,.015):
            line = mirror([(.124+dx,1.106),(.119+dx,1.190),(.134+dx,1.291),
                           (.133+dx,1.391),(.151+dx,1.488),(.148+dx,1.554)],s)
            seam(K,front,line,.035,PLUM_SHADOW,radius=.0025)

    A.loft([(1.579,.129,.119,0,-.009),(1.623,.122,.116,0,-.009),
            (1.677,.110,.109,0,-.012),(1.711,.105,.103,0,-.015)],
           PLUM,TORSO,'cloth',p=.85,n=24)
    for y,r in ((1.622,.123),(1.695,.109)):
        K.band((0,y,-.010),(0,1,0),r,r-.002,.013,PLUM_SHADOW,TORSO,
               'cloth',segments=20,bevel=.002,edge=PLUM_EDGE)
    part('Quilted plum underlayer and high stand collar')


def mantle(K,A,part):
    bridge = [(-.080,1.624),(.080,1.624),(.067,1.517),(.035,1.480),
              (-.035,1.480),(-.067,1.517)]
    stamp(K,A,front,bridge,PLUM_DARK,SEAL,.025,.029,mat='cloth',refine=True)
    for s in (-1,1):
        yoke = mirror([(.031,1.633),(.109,1.660),(.187,1.630),(.262,1.591),
                       (.290,1.543),(.296,1.498),(.267,1.456),(.219,1.477),
                       (.143,1.454),(.078,1.438),(.019,1.458)],s)
        stamp(K,A,front,yoke,SEAL,STEEL,.025,.037,refine=True)
        for i,(x,yr,tr,br) in enumerate(((.048,1.480,1.619,.034),(.112,1.495,1.642,.027),
                                            (.176,1.512,1.604,.028),(.229,1.518,1.574,.024))):
            outline = mirror([(x-br,yr-.017),(x-br,yr+.006),(x-br+.005,tr-.010),
                              (x+.020,tr-.007),(x+br,tr-.032),(x+br+.007,yr+.006),
                              (x+br-.004,yr-.013)],s)
            stamp(K,A,front,outline,SILVER if i%2==0 else STEEL,BRIGHT,.044,
                  .028,mat='steel',refine=True)
            seam(K,front,[(s*(x+.009),yr+.008),(s*(x+.003),tr-.026)],
                 .047,GRAPHITE,radius=.0024)
        throat = mirror([(.005,1.599),(.061,1.606),(.115,1.647),(.128,1.643),
                          (.121,1.624),(.072,1.586),(.015,1.578)],s)
        stamp(K,A,front,throat,GRAPHITE,SILVER,.052,.024,mat='steel',refine=True)
    part('Panelled silver mantle and neckline trim')


def console(K,A,part):
    mount = [(-.112,1.416),(.088,1.422),(.112,1.396),(.108,1.268),(.069,1.239),
             (-.101,1.243),(-.128,1.273),(-.126,1.386)]
    stamp(K,A,front,mount,SEAL,SILVER,.050,.044,mat='steel',refine=True)
    stamp(K,A,front,A.shrink(mount,.83),GRAPHITE,STEEL,.059,.030,mat='steel',refine=True)
    bezel = [(-.092,1.397),(.070,1.403),(.093,1.383),(.083,1.280),(.055,1.258),
             (-.082,1.262),(-.103,1.284),(-.103,1.378)]
    stamp(K,A,front,bezel,INK,SILVER,.064,.022,mat='steel',refine=True)

    # Asymmetric service display with a cyan status strip, three slider tracks and a selector.
    for x,y,w,h,c in [(-.035,1.370,.046,.013,BLUE),(.053,1.370,.020,.014,ORANGE),
                      (-.060,1.323,.012,.024,ORANGE),(-.024,1.321,.010,.020,BLUE),
                      (.008,1.322,.010,.022,STEEL)]:
        slot = octagon(x,y,w,h,min(w,h)*.41)
        stamp(K,A,front,slot,GRAPHITE,STEEL,.071,.012,mat='steel')
        stamp(K,A,front,A.shrink(slot,.77),c,SILVER,.075,.009,mat='steel')
    dial = octagon(.056,1.316,.022,.023,.009)
    stamp(K,A,front,dial,GRAPHITE,STEEL,.074,.014,mat='steel')
    stamp(K,A,front,A.shrink(dial,.55),MINT,STEEL,.077,.011,mat='steel')
    for x in (-.061,-.032,-.003,.026,.054):
        stamp(K,A,front,octagon(x,1.281,.009,.004,.002),STEEL,GRAPHITE,.069,.007,mat='steel')
    for x,y in ((-.091,1.388),(.079,1.390),(-.083,1.272),(.066,1.268)):
        screw(K,front,x,y,.070,.006)
    part('Inset life-support display and controls')

    for s in (-1,1):
        def belt(u,y,d=0):
            return body(s*u,y,d)
        for i in range(5):
            u = .60 + i*.49
            segment = octagon(u,1.075,.264,.037,.013)
            stamp(K,A,belt,segment,GRAPHITE,STEEL,.029,.046,mat='steel',refine=True)
            seam(K,belt,[(u-.190,1.089),(u+.199,1.089)],.031,SILVER,radius=.0026)
    buckle = [(-.072,1.113),(.039,1.113),(.077,1.091),(.077,1.061),(.049,1.039),
              (-.071,1.039),(-.083,1.057),(-.083,1.097)]
    stamp(K,A,front,buckle,SEAL,STEEL,.049,.046,mat='steel')
    stamp(K,A,front,A.shrink(buckle,.82),SILVER,BRIGHT,.057,.026,mat='steel')
    for i in range(3):
        x = -.052 + .020*i
        seam(K,front,[(x,1.058),(x+.009,1.092)],.060,GRAPHITE,radius=.004)
    pouch = [(-.218,1.126),(-.109,1.121),(-.096,1.101),(-.105,1.041),
             (-.133,1.022),(-.217,1.032),(-.230,1.056),(-.230,1.106)]
    stamp(K,A,front,pouch,GRAPHITE,SILVER,.057,.056,mat='steel',refine=True)
    stamp(K,A,front,octagon(-.161,1.075,.043,.021,.009),SEAL,STEEL,.063,.018,mat='steel')
    stamp(K,A,front,octagon(-.161,1.075,.031,.012,.004),MINT,STEEL,.068,.013,mat='steel')
    part('Segmented steel belt and power module')


def cloak(K,part):
    # The upper mantle rotates with the torso. Lower folds ease toward the hip
    # orientation, keeping the hem behind the stepping Citizen legs.
    stations = [
        (1.675,.127,-.117,.050,.007),(1.643,.205,-.152,.076,.012),
        (1.588,.284,-.180,.096,.016),(1.508,.330,-.237,.065,.020),
        (1.408,.331,-.281,.048,.023),(1.285,.319,-.326,.028,.025),
        (1.137,.327,-.367,.014,.028),(1.005,.347,-.397,.008,.034),
        (.862,.383,-.418,.006,.035),(.718,.405,-.440,.003,.036),
        (.565,.431,-.463,.000,.035),(.469,.452,-.480,-.023,.033),
    ]
    def line(row,s,d=0):
        y,w,z,drop,amp = row
        fold = math.cos((s+.04)*math.pi*5.8)
        fine = .28*math.sin(s*math.pi*10.4)
        edge = abs(s)**3.3
        return Vector((w*s,y-drop*abs(s)**1.4+amp*.16*fold,
                       z+(.12+(.03 if y>1.4 else 0))*edge+amp*(fold+fine)-d))

    cols = 41
    rows = len(stations)
    layer = cols*rows
    verts = [line(row, 2*i/(cols-1)-1,d) for d in (0,.010) for row in stations
             for i in range(cols)]
    faces, colors = [], []
    for r in range(rows-1):
        for i in range(cols-1):
            n = r*cols+i
            f = [n,n+1,n+cols+1,n+cols]
            faces.extend([f,[k+layer for k in reversed(f)]])
            # Outer and inner plum layers are visible along the rolled hem.
            colors.extend([PLUM if i in (8,9,21,22,35,36) else PLUM_DARK,PLUM_SHADOW])
    rim = list(range(cols)) + [r*cols+cols-1 for r in range(1,rows)]
    rim += list(range(layer-2,layer-cols-1,-1)) + [r*cols for r in range(rows-2,0,-1)]
    for i,j in zip(rim,rim[1:]+rim[:1]):
        faces.append([i,j,j+layer,i+layer])
        colors.append(PLUM_EDGE)
    weights = []
    for p in verts:
        t = max(0,min(1,(p.y-1.065)/.398))
        t = t*t*(3-2*t)
        weights.append({TORSO:t,'hips':1-t})
    K.R.closed_solid(verts,faces,colors,'cloth',weights,smooth=True)
    for s in (-1,1):
        pins = [(s*.135,1.631,-.111),(s*.212,1.608,-.108),
                (s*.274,1.531,-.094),(s*.309,1.474,-.114)]
        K.sweep(pins,[.017,.015,.014,.010],PLUM,TORSO,
                'cloth',segments=8,squash=.78)
        K.rod((s*.206,1.593,-.110),(s*.207,1.612,-.110),.024,.022,GRAPHITE,TORSO,
              'steel',segments=9,bevel=.002,edge=SILVER)
    part('Double-layer plum cape with fitted shoulder pins')


def sleeves(K,A,part,side,j):
    s= j['sx']
    sh,el,hand = j['sh'],j['el'],j['hand']
    arm,elbow = 'arm'+side,'elbow'+side
    up = arm_surface(sh,el,s,.113,.088)
    low = arm_surface(el,hand,s,.094,.114)
    # Build ribs along the sleeve tube, with alternating compression at the elbow.
    rings = [
        [up(u,t,d) for u in [i*math.tau/18 for i in range(18)]]
        for n in range(8) for t,d in ((n*.144-.025,.005),(n*.144+.024,.009),(n*.144+.048,.002))
    ]
    K.solid(rings,[PLUM],arm,'cloth',smooth=True)
    K.sweep([el.lerp(hand,-.09),el.lerp(hand,.20),el.lerp(hand,.58)],
            [.093,.104,.111],PLUM_DARK,elbow,'cloth',segments=16)
    for t in (.035,.12,.215):
        K.band(el.lerp(hand,t),hand-el,.102,.105,.016,PLUM,elbow,'cloth',
               segments=16,bevel=.002,edge=PLUM_EDGE)

    cap = [(-.68,-.228),(-.21,-.309),(.41,-.347),(1.17,-.327),(1.89,-.247),
           (2.45,-.127),(2.73,.092),(2.61,.262),(1.88,.391),(1.11,.451),
           (.42,.406),(-.27,.333),(-.58,.178)]
    stamp(K,A,up,cap,SEAL,STEEL,.029,.038,arm,'steel',refine=True)
    stamp(K,A,up,A.shrink(cap,.92),SILVER,BRIGHT,.045,.028,arm,'steel',refine=True)
    for u in (-.20,.44,1.10,1.76,2.42):
        seam(K,up,[(u-.04,-.235),(u+.08,.036),(u+.02,.233),(u-.05,.319)],
             .048,GRAPHITE,arm,.0034)
    badge = octagon(.74,.246,.21,.067,.037)
    stamp(K,A,up,badge,GRAPHITE,STEEL,.053,.016,arm,'steel')
    part(('Left' if s>0 else 'Right')+' silver shoulder cap and quilted sleeve')

    prow = [(-1.26,.309),(-.81,.264),(-.22,.195),(.44,.185),(1.09,.216),(1.83,.254),
            (2.46,.326),(2.53,.550),(2.29,.735),(1.82,.857),(1.07,.891),
            (.47,.887),(-.09,.817),(-.69,.733),(-1.04,.564)]
    stamp(K,A,low,prow,SEAL,GRAPHITE,.029,.043,elbow,'steel',refine=True)
    stamp(K,A,low,A.shrink(prow,.93),STEEL,BRIGHT,.043,.025,elbow,'steel',refine=True)
    for u in (-.56,.12,.79,1.51,2.13):
        seam(K,low,[(u-.14,.327),(u,.477),(u+.11,.660),(u+.13,.798)],
             .047,GRAPHITE,elbow,.0032)
    for u in (-.52,.55,1.63):
        screw(K,low,u,.757,.046,.007,elbow)
    part(('Left' if s>0 else 'Right')+' fluted forearm shell')


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def model(K,A,shell,part,w):
    textile(K,A,part)
    mantle(K,A,part)
    console(K,A,part)
    cloak(K,part)

    for side,j in A.JOINTS.items():
        shoulder_fit(K, side, j, PLUM, 'cloth')
        sleeves(K,A,part,side,j)
