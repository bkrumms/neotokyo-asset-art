"""Cobalt Riot Suit, cloth/9. The source and hero sheet show only the front
and one oblique side. The two visible shoulder keepers continue into a Y
harness over the rear liner. The belt, sleeves and hands are separate layers.

Hero estimates, normalized to the Citizen fit:
    waist      Y 1.02, half width .211, Z front .160 / rear .160
    midriff    Y 1.23, half width .211, Z front .177 / rear .157
    chest      Y 1.46, half width .283, Z front .206 / rear .178
    collar     Y 1.66, half width .121, Z front .119 / rear .119
The split cobalt chest, long center plastron and double-lashed utility pouch
set the design apart from the fully plated armor.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS = 'torso'
TORSO = 'torso'
INK = '#20252c'
SEAL = '#29313c'
GRAPHITE = '#414955'
STEEL = '#788594'
BLUE = '#355fa5'
BLUE_LITE = '#517cbd'
BLUE_DARK = '#294575'
BLUE_EDGE = '#6e94cc'
TEXTILE = '#46505e'
TEXTILE_EDGE = '#656e78'
BOLT = '#a0a7b1'

ROWS = [(1.001,.206,.155,.157),(1.071,.208,.162,.158),
        (1.172,.207,.168,.154),(1.263,.211,.177,.162),
        (1.352,.246,.193,.170),(1.445,.280,.208,.179),
        (1.526,.281,.189,.171),(1.588,.247,.164,.150),
        (1.635,.172,.133,.129),(1.668,.112,.109,.109)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.026,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def weft(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.008) for i in range(28)] for y,*_ in ROWS],
            [SEAL],TORSO,'cloth',smooth=True)
    for s in (-1,1):
        def torso_side(u,y,d=0):
            return body(s*u,y,d)
        cloth = [(.38,1.579),(.87,1.582),(1.42,1.547),(2.24,1.565),
                 (2.79,1.502),(2.79,1.208),(2.64,1.070),(2.18,1.020),
                 (1.52,1.025),(.89,1.035),(.46,1.090),(.51,1.205),(.46,1.399)]
        plate(K,A,torso_side,cloth,TEXTILE,TEXTILE_EDGE,.008,.027,mat='cloth')
        seam(K,torso_side,[(.60,1.394),(.74,1.320),(.85,1.235),(.78,1.122),(.79,1.080)],
             .012,GRAPHITE,radius=.0022)
        seam(K,torso_side,[(2.61,1.469),(2.38,1.372),(2.31,1.249),(2.39,1.129)],
             .012,TEXTILE_EDGE,radius=.0021)
    A.loft([(1.589,.131,.121,0,-.006),(1.627,.125,.114,0,-.010),
            (1.680,.108,.105,0,-.012),(1.698,.107,.103,0,-.013)],
           BLUE_DARK,TORSO,'cloth',p=.83,n=24)
    K.band((0,1.690,-.012),(0,1,0),.109,.106,.019,SEAL,TORSO,'rubber',
           segments=24,bevel=.003,edge=TEXTILE_EDGE)
    lapel = [(-.128,1.638),(-.065,1.625),(.005,1.621),(.083,1.629),(.117,1.649),
             (.124,1.623),(.079,1.606),(.011,1.593),(-.079,1.599),(-.118,1.610)]
    plate(K,A,front,lapel,BLUE_DARK,BLUE_EDGE,.026,.034,mat='cloth')
    screw(K,front,.083,1.621,.029,.011)
    part('Ballistic fabric and clasped cobalt collar')


def panels(K,A,part):
    for s in (-1,1):
        breast = mirror([(.001,1.442),(.011,1.575),(.075,1.616),(.139,1.637),
                         (.207,1.609),(.256,1.572),(.267,1.517),(.280,1.469),
                         (.280,1.435),(.246,1.393),(.193,1.387),(.145,1.395),
                         (.063,1.429)],s)
        plate(K,A,front,breast,SEAL,BLUE_DARK,.024,.037)
        plate(K,A,front,A.shrink(breast,.96),BLUE,BLUE_EDGE,.043,.037)
        # The upper half has a single continuous molded transition.
        rail = mirror([(.109,1.603),(.126,1.611),(.149,1.581),(.171,1.524),
                       (.193,1.433),(.178,1.430),(.148,1.517)],s)
        plate(K,A,front,rail,BLUE_LITE,BLUE_EDGE,.050,.015)
        brace = mirror([(.159,1.594),(.175,1.638),(.197,1.637),(.230,1.605),
                        (.247,1.568),(.246,1.533),(.219,1.522),(.197,1.550)],s)
        plate(K,A,front,brace,GRAPHITE,TEXTILE_EDGE,.060,.023,mat='rubber')
        screw(K,front,s*.220,1.545,.062,.007)
    lower = [(-.171,1.385),(-.086,1.427),(0,1.446),(.086,1.427),
             (.171,1.385),(.159,1.342),(.117,1.307),(.068,1.336),(-.068,1.336),
             (-.117,1.307),(-.159,1.342)]
    plate(K,A,front,lower,BLUE_DARK,BLUE_EDGE,.027,.032)
    shield = [(-.145,1.324),(-.104,1.356),(-.046,1.380),(.046,1.380),
              (.104,1.356),(.145,1.324),(.130,1.246),(.125,1.148),(.143,1.081),
              (.113,1.038),(-.113,1.038),(-.143,1.081),(-.125,1.148),(-.130,1.246)]
    plate(K,A,front,shield,BLUE_DARK,GRAPHITE,.029,.035)
    plate(K,A,front,A.shrink(shield,.94),BLUE,BLUE_EDGE,.047,.034)
    ridge = [(-.065,1.339),(-.045,1.354),(.045,1.354),(.065,1.339),(.062,1.102),
             (.045,1.072),(-.045,1.072),(-.062,1.102)]
    plate(K,A,front,ridge,BLUE_LITE,BLUE_EDGE,.053,.017)
    for s in (-1,1):
        seam(K,front,mirror([(.065,1.335),(.075,1.290),(.071,1.197),
                             (.068,1.130),(.081,1.099)],s),.054,BLUE_DARK,radius=.0026)
    part('Split chest plate and long molded cobalt plastron')

    # The rear has two shoulder keepers and a narrow textile-backed closure.
    backplate = [(-.089,1.640),(.089,1.640),(.170,1.607),(.206,1.538),
                 (.200,1.453),(.141,1.394),(.074,1.331),(.058,1.147),
                 (-.058,1.147),(-.074,1.331),(-.141,1.394),(-.200,1.453),
                 (-.206,1.538),(-.170,1.607)]
    plate(K,A,back,backplate,BLUE_DARK,BLUE_EDGE,.023,.037,mat='cloth')
    for s in (-1,1):
        strap=mirror([(.171,1.646),(.217,1.614),(.231,1.572),(.188,1.478),
                      (.142,1.412),(.069,1.355),(.057,1.238),(.012,1.244),
                      (.019,1.364),(.105,1.445),(.156,1.533)],s)
        plate(K,A,back,strap,GRAPHITE,TEXTILE_EDGE,.034,.028,mat='rubber')
        edge=mirror([(.186,1.615),(.194,1.575),(.151,1.476),(.102,1.420),(.049,1.377)],s)
        seam(K,back,edge,.038,STEEL,radius=.0022)
    buckle=octagon(0,1.365,.050,.027,.012)
    stamp(K,A,back,buckle,SEAL,STEEL,.045,.027,mat='steel')
    stamp(K,A,back,A.shrink(buckle,.73),BLUE,BLUE_EDGE,.051,.020)
    part('Y-back shoulder keepers and covered liner closure')


def utility(K,A,part):
    for s in (-1,1):
        def belt(u,y,d=0):
            return body(s*u,y,d)
        segment = [(.16,1.108),(1.00,1.115),(1.76,1.110),(2.40,1.100),
                   (3.125,1.094),(3.125,1.020),(2.26,1.033),
                   (1.58,1.041),(.78,1.041),(.14,1.036)]
        plate(K,A,belt,segment,GRAPHITE,TEXTILE_EDGE,.030,.042,mat='rubber')
        for u in (.49,1.08,1.73,2.44):
            holder = octagon(u,1.074,.095,.045,.016)
            stamp(K,A,belt,holder,SEAL,STEEL,.041,.029,mat='steel')
    stamp(K,A,back,octagon(0,1.060,.049,.041,.012),GRAPHITE,STEEL,.040,.031,mat='steel')
    lock = octagon(0,1.074,.113,.048,.017)
    stamp(K,A,front,lock,INK,STEEL,.052,.042,mat='steel')
    stamp(K,A,front,[(-.103,1.108),(-.031,1.111),(-.014,1.092),(.016,1.088),
                     (.017,1.068),(-.004,1.065),(-.025,1.041),(-.095,1.041)],
          STEEL,BOLT,.065,.031,mat='steel')
    stamp(K,A,front,[(.011,1.107),(.088,1.107),(.103,1.090),(.096,1.048),
                     (.041,1.044),(.011,1.058),(.031,1.073),(.031,1.087)],
          GRAPHITE,BOLT,.066,.031,mat='steel')
    for x in (-.112,.113):
        stamp(K,A,front,octagon(x,1.074,.013,.054,.009),STEEL,BOLT,.068,.027,mat='steel')
    part('Wrapped duty belt and two-part buckle')

    def pouch(u,y,d=0):
        return body(-u,y,d)
    poly = [(.685,1.338),(.962,1.377),(1.276,1.380),(1.407,1.348),
            (1.425,1.226),(1.368,1.169),(1.150,1.137),(.851,1.135),
            (.684,1.169),(.643,1.238)]
    plate(K,A,pouch,poly,BLUE_DARK,SEAL,.060,.051)
    plate(K,A,pouch,A.shrink(poly,.89),BLUE,BLUE_EDGE,.076,.038)
    flap = [(.697,1.336),(.957,1.367),(1.256,1.371),(1.367,1.341),
            (1.333,1.269),(1.147,1.250),(.878,1.231),(.700,1.250)]
    plate(K,A,pouch,flap,BLUE_LITE,BLUE_EDGE,.091,.034)
    stamp(K,A,pouch,octagon(.916,1.238,.105,.026,.014),STEEL,BOLT,.094,.023,mat='steel')
    for y in (1.227,1.302):
        anchor = [(.344,y+.012),(.556,y+.015),(.737,y-.001),(.813,y-.019),
                  (.752,y-.037),(.555,y-.015),(.349,y-.013)]
        plate(K,A,pouch,anchor,GRAPHITE,BOLT,.071,.053,mat='steel')
    part('Right-side armor pouch and two hooked keepers')


def uniform(K,A,part,side,j):
    s = j['sx']
    sh,el,hand = j['sh'],j['el'],j['hand']
    arm,elbow = 'arm'+side,'elbow'+side
    up = arm_surface(sh,el,s,.111,.083)
    fore = arm_surface(el,hand,s,.091,.108)
    K.sweep([sh,sh.lerp(el,.46),sh.lerp(el,.78),el],[.109,.096,.085,.083],
            TEXTILE,arm,'cloth',segments=18)
    K.sweep([el.lerp(hand,-.06),el.lerp(hand,.25),el.lerp(hand,.51),el.lerp(hand,.76)],
            [.086,.096,.106,.112],TEXTILE,elbow,'cloth',segments=18)
    for u in (-.30,1.48,2.91):
        seam(K,up,[(u,-.02),(u+.07,.28),(u+.13,.56),(u+.05,.86)],.005,
             GRAPHITE,arm,.0028)
    for t in (.04,.14,.27):
        seam(K,fore,[(u,t+.026*math.sin(u)) for u in (-1.65,-.8,0,.8,1.65,2.45,3.2)],
             .008,GRAPHITE,elbow,.0035)

    crown = [(-.94,.014),(-.76,-.151),(-.37,-.244),(.22,-.267),(1.17,-.253),
             (2.01,-.199),(2.66,-.055),(2.79,.113),(2.64,.354),(2.20,.453),
             (1.68,.571),(1.12,.591),(.69,.479),(.16,.396),(-.47,.336),(-.88,.196)]
    overlap = [(-.70,.321),(-.27,.343),(.40,.402),(1.00,.469),(1.52,.478),
               (2.17,.390),(2.62,.334),(2.63,.514),(2.33,.642),(1.80,.735),
               (1.21,.690),(.62,.592),(.16,.568),(-.58,.504)]
    plate(K,A,up,overlap,BLUE_DARK,BLUE_EDGE,.022,.024,arm,'cloth')
    plate(K,A,up,crown,BLUE,BLUE_EDGE,.035,.034,arm,'cloth')
    seam(K,up,[(-.82,.158),(-.46,.310),(.22,.366),(.60,.432),(1.09,.557),
               (1.66,.529),(2.28,.398),(2.61,.311)],.038,BLUE_DARK,arm,.003)
    part(('Left' if s>0 else 'Right')+' overlapping cobalt ballistic sleeve')

    guard = [(-.95,.27),(-.27,.219),(.24,.218),(.90,.293),(1.49,.253),(2.09,.280),
             (2.48,.403),(2.34,.651),(1.97,.833),(1.36,.866),(.72,.845),
             (.30,.819),(-.15,.781),(-.64,.650)]
    plate(K,A,fore,guard,BLUE_DARK,GRAPHITE,.032,.038,elbow)
    plate(K,A,fore,A.shrink(guard,.91),BLUE,BLUE_EDGE,.047,.030,elbow)
    insert = [(-.37,.350),(.061,.292),(.539,.348),(.826,.472),(.862,.670),
              (.538,.759),(.098,.732),(-.331,.641),(-.429,.492)]
    plate(K,A,fore,insert,GRAPHITE,STEEL,.055,.023,elbow,'steel')
    for u in (.48,1.50,2.01):
        screw(K,fore,u,.748,.052,.007,elbow)
    part(('Left' if s>0 else 'Right')+' cobalt forearm protector')


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def model(K,A,shell,part,w):
    weft(K,A,part)
    panels(K,A,part)
    utility(K,A,part)

    for side,j in A.JOINTS.items():
        shoulder_fit(K, side, j, TEXTILE, 'cloth')
        uniform(K,A,part,side,j)
