"""Solar Hunter Suit, cloth/55, fitted at the Citizen shoulder and waist.

Front sheet widths/projections and profile depths, expressed in game space:
    hem          Y 1.00   half width .220   Z +.159 / -.158
    lower belly  Y 1.16   half width .198   Z +.170 / -.154
    rib tiles    Y 1.33   half width .245   Z +.193 / -.174
    red breast   Y 1.47   half width .295   Z +.213 / -.185
    collar      Y 1.65   half width .133   Z +.125 / -.126
The sheet repeats its profile, so the rear closes the side tiles around a
graphite spine, with a red upper yoke continuing the breastplate.
The bronze domes and black studs, red split cuirass and lime slash carry the
sprite's silhouette. The sheet's asymmetrical sleeve finishes become guards.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS = 'torso'
TORSO = 'torso'
INK = '#182128'
SEAL = '#222c33'
GRAPHITE = '#3a4751'
STEEL = '#6e808a'
BRONZE = '#a77850'
BRONZE_DARK = '#775037'
BRONZE_LIGHT = '#bc905d'
BRONZE_EDGE = '#d3a775'
RED = '#ae4942'
RED_DARK = '#77322e'
RED_EDGE = '#d77966'
KHAKI = '#8b884f'
KHAKI_DARK = '#696a42'
KHAKI_EDGE = '#ada86d'
LIME = '#b9d34f'
OLIVE_DARK = '#5b6a38'

ROWS = [
    (.996,.212,.153,.154), (1.065,.219,.165,.156), (1.145,.196,.171,.154),
    (1.225,.194,.174,.153), (1.313,.230,.186,.169), (1.388,.272,.202,.182),
    (1.469,.290,.207,.182), (1.548,.282,.179,.169), (1.617,.212,.146,.145),
    (1.652,.127,.121,.121), (1.670,.104,.100,.105),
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
    K.rod(surf(x, y, offset - .063), surf(x, y, offset + .002), size, size,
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


def cap(K,A,surf,outline,color,edge,top,thick=.026,bone=TORSO):
    return stamp(K,A,surf,outline,color,edge,top,thick,bone,refine=True)


def compression(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.008) for i in range(28)] for y,*_ in ROWS],
            [INK],TORSO,'rubber',smooth=True)
    A.loft([(1.583,.119,.111,0,-.006),(1.632,.124,.114,0,-.008),
            (1.674,.111,.104,0,-.009),(1.692,.104,.100,0,-.010)],
           SEAL,TORSO,n=24)
    for y,r in ((1.633,.124),(1.664,.116)):
        K.band((0,y,-.009),(0,1,0),r,r-.003,.013,GRAPHITE,TORSO,'steel',
               bevel=.002,edge=STEEL)
    part('Compression torso and stepped neck seal')

    for s in (-1,1):
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for i,(y,a,b) in enumerate(((1.359,.35,2.70),(1.295,.49,2.64),
                                     (1.232,.66,2.66),(1.175,.79,2.63))):
            tile = [(a,y+.035),(.95,y+.054),(1.43,y+.048),(2.01,y+.053),
                    (b-.12,y+.039),(b,y+.010),(b-.10,y-.035),(2.00,y-.017),
                    (1.45,y-.019),(1.03,y-.016),(a+.07,y-.044)]
            cap(K,A,flank,tile,KHAKI if i%2 == 0 else KHAKI_DARK,KHAKI_EDGE,
                .018-.002*i,.032)
        hip = [(.48,1.100),(.75,1.137),(1.23,1.160),(1.77,1.157),(2.28,1.140),
               (2.70,1.117),(2.64,1.058),(2.24,1.008),(1.76,.991),
               (1.29,.997),(.82,1.028),(.47,1.063)]
        cap(K,A,flank,hip,KHAKI_DARK,KHAKI_EDGE,.021,.039)
        lower = [(.61,1.075),(1.12,1.094),(1.55,1.090),(1.90,1.103),
                 (2.39,1.088),(2.51,1.056),(2.18,1.026),(1.74,1.012),
                 (1.31,1.015),(.88,1.038)]
        cap(K,A,flank,lower,KHAKI,KHAKI_EDGE,.026,.016)
    for i,(y,w) in enumerate(((1.363,.147),(1.310,.134),(1.257,.115))):
        tile = [(-w,y+.031),(-w*.56,y+.057),(0,y+.047),(w*.56,y+.057),(w,y+.031),
                (w*.66,y-.008),(w*.36,y-.033),(-w*.36,y-.033),(-w*.66,y-.008)]
        cap(K,A,front,tile,KHAKI if i != 1 else '#9d9960',KHAKI_EDGE,.042-.004*i,.024)
    center = [(-.100,1.253),(-.061,1.229),(.061,1.229),(.100,1.253),(.114,1.216),
              (.077,1.164),(.068,1.091),(.035,1.066),(-.035,1.066),(-.068,1.091),
              (-.077,1.164),(-.114,1.225)]
    cap(K,A,front,center,KHAKI,KHAKI_EDGE,.038,.034)
    stamp(K,A,front,[(-.064,1.084),(.064,1.084),(.078,1.063),(.061,1.017),(.040,1.001),
                     (-.040,1.001),(-.061,1.017),(-.078,1.063)],
          KHAKI_DARK,KHAKI_EDGE,.030,.028)
    part('Chevron abdominal and wraparound rib plates')


def cuirass(K,A,part):
    bridge = [(-.043,1.535),(.043,1.535),(.049,1.448),(.030,1.417),
              (-.030,1.417),(-.049,1.448)]
    stamp(K,A,front,bridge,RED_DARK,SEAL,.031,.026)
    for s in (-1,1):
        pec = mirror([(.001,1.417),(.004,1.528),(.066,1.553),(.102,1.596),
                      (.113,1.653),(.170,1.625),(.241,1.589),(.276,1.539),
                      (.287,1.478),(.263,1.425),(.204,1.371),(.139,1.368),
                      (.078,1.399)],s)
        cap(K,A,front,pec,RED_DARK,SEAL,.030,.043)
        cap(K,A,front,A.shrink(pec,.97),RED,RED_EDGE,.046,.025)
        cut = mirror([(.013,1.515),(.058,1.523),(.120,1.564),(.143,1.606)],s)
        seam(K,front,cut,.048,RED_DARK,radius=.0026)
        seam(K,front,mirror([(.100,1.391),(.150,1.385),(.193,1.392),(.237,1.430)],s),
             .047,RED_DARK,radius=.003)
        screw(K,front,s*.216,1.474,.046,.007)
    slash = [(-.220,1.515),(-.194,1.501),(-.203,1.464),(-.174,1.437),
             (-.108,1.449),(-.075,1.434),(-.087,1.417),(-.183,1.402),
             (-.225,1.421),(-.242,1.450)]
    stamp(K,A,front,slash,INK,RED_DARK,.055,.015,refine=True)
    stamp(K,A,front,A.shrink(slash,.82),LIME,'#d3e984',.059,.014,refine=True)

    throat = [(-.125,1.654),(-.089,1.626),(-.060,1.602),(0,1.594),(.063,1.604),
              (.100,1.629),(.126,1.656),(.145,1.634),(.112,1.588),(.075,1.568),
              (.038,1.551),(.024,1.525),(-.024,1.525),(-.039,1.551),(-.080,1.568),
              (-.116,1.593),(-.144,1.628)]
    cap(K,A,front,throat,SEAL,STEEL,.047,.045)
    tab = [(-.032,1.570),(.032,1.570),(.026,1.541),(0,1.529),(-.023,1.541)]
    stamp(K,A,front,tab,GRAPHITE,STEEL,.058,.022,mat='steel')
    tab = [(-.042,1.616),(.042,1.616),(.022,1.601),(0,1.594),(-.026,1.601)]
    stamp(K,A,front,tab,LIME,'#d3e984',.058,.018)
    part('Split red cuirass, lime slash and recessed neck yoke')

    plate = [(-.080,1.627),(-.139,1.628),(-.232,1.578),(-.271,1.520),
             (-.265,1.458),(-.225,1.416),(-.116,1.383),(-.069,1.404),
             (0,1.388),(.069,1.404),(.116,1.383),(.225,1.416),(.265,1.458),
             (.271,1.520),(.232,1.578),(.139,1.628),(.080,1.627),
             (.047,1.601),(-.047,1.601)]
    cap(K,A,back,plate,RED_DARK,RED_EDGE,.030,.041)
    for s in (-1,1):
        lamina = mirror([(.047,1.583),(.128,1.612),(.203,1.577),(.245,1.522),
                         (.235,1.466),(.181,1.432),(.118,1.414),(.061,1.443)],s)
        cap(K,A,back,lamina,RED,RED_EDGE,.043,.022)
        for k in range(3):
            y = 1.515 + k*.026
            seam(K,back,[(s*.077,y-.012),(s*.122,y),(s*.158,y+.005)],
                 .047,RED_DARK,radius=.004)
        for y,x in ((1.472,.213),(1.564,.175)):
            screw(K,back,s*x,y,.046,.008)
        lower = mirror([(.065,1.383),(.119,1.397),(.182,1.380),(.207,1.338),
                        (.183,1.289),(.153,1.246),(.136,1.170),(.097,1.123),
                        (.060,1.127),(.067,1.249),(.103,1.308)],s)
        cap(K,A,back,lower,KHAKI,KHAKI_EDGE,.025,.036)
    dorsal_mount = [(-.038,1.615),(.038,1.615),(.057,1.580),(.055,1.425),
                     (.045,1.369),(.037,1.309),(.037,1.064),(.023,1.034),
                     (-.023,1.034),(-.037,1.064),(-.037,1.309),(-.045,1.369),
                     (-.055,1.425),(-.057,1.580)]
    stamp(K,A,back,dorsal_mount,GRAPHITE,STEEL,.032,.076,mat='armor',refine=True)
    for i,y in enumerate((1.583,1.524,1.465,1.401,1.335,1.266,1.197,1.129,1.064)):
        form = octagon(0,y,.055 if i<4 else .036,.028,.012)
        stamp(K,A,back,form,SEAL,STEEL,.043,.033,mat='steel')
        stamp(K,A,back,A.shrink(form,.63),GRAPHITE,STEEL,.048,.015,mat='steel')
    part('Rear cuirass closure and flexible spine')


def shoulder(K,A,part,side,j):
    s = j['sx']
    sh,el = j['sh'],j['el']
    arm = 'arm'+side
    elbow = 'elbow'+side
    K.sweep([sh,sh.lerp(el,.52),el],[.109,.098,.082],INK,arm,'rubber',segments=16)
    for t in (.34,.43,.52):
        K.band(sh.lerp(el,t),el-sh,.107,.105,.017,GRAPHITE,arm,'steel',segments=14,
               bevel=.002,edge=STEEL)
    shoulder = sh + Vector((s*.068,.012,-.012))
    def dome(u,v,d=0):
        elevation = -.65 + 2.14*v
        c = math.cos(elevation)
        return shoulder + Vector(((.157+d)*math.sin(u)*c, (.155+d)*math.sin(elevation)
                                  + .035*max(0,math.sin(s*u))*(1-v),
                                  (.159+d)*math.cos(u)*c))
    angles = [i*math.tau/30 for i in range(30)]
    K.solid([[dome(u,v,d) for u in angles] for v,d in
             ((.01,-.016),(0,0),(.068,.009),(.35,.009),(.58,.007),(.79,.004),(1,0))],
            [BRONZE],arm,'steel',smooth=True)
    # The main continuous dome has a raised inset and a low scalloped hem.
    def outer(u,v,d=0):
        return dome(s*u,v,d)
    plate = [(-1.58,.19),(-1.40,.40),(-1.13,.56),(-.72,.65),(-.14,.69),(.48,.65),
             (.98,.60),(1.55,.56),(2.09,.53),(2.65,.47),(3.14,.40),(3.59,.30),
             (3.63,.15),(3.22,.083),(2.66,.060),(2.12,.060),(1.63,.119),
             (1.24,.147),(.86,.074),(.42,.063),(-.07,.107),(-.48,.153),
             (-1.08,.144),(-1.46,.125)]
    cap(K,A,outer,plate,BRONZE_LIGHT,BRONZE_EDGE,.021,.022,arm)
    # Trace the long arc independently of the shape of its facing plate.
    seam(K,outer,[(-1.27,.33),(-.98,.49),(-.63,.55),(-.19,.59),(.30,.57),
                  (.72,.54),(1.18,.48),(1.56,.44),(1.93,.42),(2.22,.39),
                  (2.66,.34),(3.13,.26),(3.37,.19)],.026,SEAL,arm,.0031)
    for u in (-.55,.81,2.50):
        seam(K,outer,[(u,.61),(u+.045,.74),(u+.095,.839)],.011,SEAL,arm,.0031)
    stripe = [(-.50,.162),(-.13,.162),(.18,.104),(.57,.068),(.91,.101),(1.16,.159),
              (1.40,.187),(1.48,.139),(1.21,.123),(.96,.054),(.57,.021),
              (.17,.060),(-.15,.114),(-.49,.111)]
    stamp(K,A,outer,stripe,SEAL,BRONZE_EDGE,.028,.015,arm,refine=True)
    stamp(K,A,outer,A.shrink(stripe,.79),LIME,'#d2e67f',.032,.014,arm,refine=True)
    for u,v in ((-.93,.225),(.66,.39),(1.55,.252),(2.72,.220)):
        screw(K,outer,u,v,.027,.007,arm)
    for u,v,length,rad in ((.37,.77,.046,.028),(1.29,.75,.045,.028),
                           (2.22,.67,.040,.026),(1.84,.43,.038,.024)):
        root = outer(u,v,.008)
        axis = (root-shoulder).normalized()
        K.rod(root-axis*.037,root+axis*.009,rad*1.13,rad,SEAL,arm,'steel',
              segments=9,bevel=.002,edge=STEEL)
        K.sweep([root+axis*.005,root+axis*.025,root+axis*length],
                [rad,rad*.57,0],GRAPHITE,arm,'steel',segments=8)
    part(('Left' if s>0 else 'Right')+' bronze shoulder dome, studs and lime edgeband')

    up = arm_surface(sh,el,s,.111,.085)
    upper = [(-1.26,.46),(-.50,.46),(.18,.51),(.94,.53),(1.60,.48),(2.25,.45),
             (2.55,.57),(2.36,.81),(1.91,.90),(1.25,.86),(.67,.88),
             (.13,.915),(-.54,.87),(-1.13,.75)]
    cap(K,A,up,upper,BRONZE_DARK,BRONZE_EDGE,.023,.037,arm)
    cap(K,A,up,A.shrink(upper,.83),BRONZE,BRONZE_EDGE,.031,.022,arm)
    for u in (-.32,1.93):
        seam(K,up,[(u,.57),(u+.19,.70),(u+.07,.82)],.035,BRONZE_DARK,arm,.0033)
    hand = j['hand']
    fore = arm_surface(el,hand,s,.093,.112)
    K.sweep([el.lerp(hand,-.04),el.lerp(hand,.30),el.lerp(hand,.57)],
            [.092,.101,.109],SEAL,elbow,'rubber',segments=18)
    axis = Vector((s,0,0))
    a = el + axis*.086
    K.rod(a-axis*.010,a+axis*.022,.042,.035,GRAPHITE,elbow,'steel',segments=16,
          bevel=.004,edge=STEEL)
    K.rod(a+axis*.020,a+axis*.025,.024,.021,SEAL,elbow,'steel',segments=12,edge=STEEL)
    for t in (.03,.12,.18):
        K.band(el.lerp(hand,t),hand-el,.092,.094,.016,GRAPHITE,elbow,'steel',
               segments=16,bevel=.002,edge=STEEL)
    guard = [(-1.26,.28),(-.67,.263),(-.21,.223),(.21,.215),(.62,.278),
             (1.16,.21),(1.58,.144),(2.07,.211),(2.59,.287),(2.78,.507),
             (2.41,.667),(1.90,.830),(1.17,.887),(.45,.856),(-.32,.808),(-.86,.665)]
    cap(K,A,fore,guard,BRONZE_DARK if s>0 else SEAL,GRAPHITE,.028,.038,elbow)
    cap(K,A,fore,A.shrink(guard,.93),BRONZE if s>0 else GRAPHITE,
        BRONZE_EDGE if s>0 else STEEL,.043,.027,elbow)
    rail = [(.64,.323),(1.11,.267),(1.58,.233),(1.91,.312),(1.86,.505),
            (1.79,.771),(1.53,.842),(1.11,.831),(.836,.752),(.95,.532),(.62,.472)]
    stamp(K,A,fore,rail,BRONZE_LIGHT if s>0 else '#506777',
          BRONZE_EDGE if s>0 else STEEL,.055,.021,elbow,refine=True)
    slot = [(1.11,.365),(1.29,.335),(1.48,.377),(1.47,.510),(1.36,.547),
            (1.36,.724),(1.21,.751),(1.11,.720),(1.12,.557),(1.19,.504)]
    stamp(K,A,fore,slot,INK,GRAPHITE,.060,.012,elbow,refine=True)
    stamp(K,A,fore,A.shrink(slot,.64),LIME,'#d3e984',.064,.011,elbow,refine=True)
    if s < 0:
        # Sprite-dark finish and open hand on the weapon side.
        for t in (.54,.61,.69):
            seam(K,fore,[(-.68,t),(-.35,t-.015),(0,t),(.46,t+.026)],.047,INK,elbow,.004)
        seam(K,fore,[(.29,.34),(.26,.442),(.22,.627),(.37,.746)],.048,STEEL,elbow,.004)
    else:
        cuff = [(-.52,.305),(-.23,.249),(.21,.252),(.64,.303),(.70,.367),
                (.34,.354),(.04,.352),(-.38,.376)]
        stamp(K,A,fore,cuff,RED,RED_EDGE,.053,.017,elbow,refine=True)
    for u,t in ((.15,.675),(2.07,.521),(2.14,.751)):
        screw(K,fore,u,t,.048,.007,elbow)
    part(('Left bronze' if s>0 else 'Right graphite')+' arm liner and bracer')


def model(K,A,shell,part,w):
    compression(K,A,part)
    cuirass(K,A,part)
    for side,joints in A.JOINTS.items():
        shoulder(K,A,part,side,joints)

