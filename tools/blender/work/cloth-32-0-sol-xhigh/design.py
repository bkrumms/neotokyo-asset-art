"""Cyborg Half-Frame, cloth/32-0. Front and oblique side give the following
game-space section estimates. The rear closure is inferred from the cable
origins visible above and below the shell.

    hip docks y 1.016, half width .215, Z +.172 / -.159
    lower frame y 1.225, half width .219, Z +.178 / -.163
    green monitor y 1.425, half width .280, Z +.205 / -.183
    open yoke y 1.610, half width .171, Z +.140 / -.141
The mechanical left arm, uneven purple shell, green monitor and corrugated
blue routes remain distinct. The right Citizen arm is intentionally bare.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#20242d'
SEAL='#303641'
GRAPHITE='#4b4d61'
STEEL='#788191'
SILVER='#adb5c2'
PLUM='#705268'
PLUM_EDGE='#a67c95'
VIOLET='#4e537e'
VIOLET_EDGE='#797eb0'
BLUE='#36577e'
BLUE_EDGE='#6686b1'
JADE='#43786b'
MINT='#8bd6ad'
GOLD='#a48e64'
GOLD_EDGE='#c8b38d'

ROWS=[(.994,.211,.157,.157),(1.078,.218,.167,.159),(1.154,.208,.169,.163),
      (1.250,.216,.176,.169),(1.334,.247,.188,.175),(1.421,.274,.205,.186),
      (1.493,.284,.198,.182),(1.550,.273,.173,.168),(1.602,.213,.144,.146),
      (1.625,.137,.111,.126)]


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
        pitch = .048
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
    rim = len(order)
    verts = [surface(*outline[i], d) for d in (bottom, ledge) for i in order]
    verts.extend(surface(x, y, top) for x, y in cap)
    faces = [list(range(rim-1, -1, -1))]
    colors = [color]
    for i in range(rim):
        j = (i+1) % rim
        faces.extend([(i, j, j + rim, i + rim),
                      (i + rim, j + rim, order[j] + rim * 2, order[i] + rim * 2)])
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


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def plate(K,A,surf,poly,color,edge,top,thick=.029,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def corrugation(K,points,r,c,bone=TORSO):
    path=[Vector(p) for p in points]
    K.sweep(path,r,c,bone,'rubber',segments=12)
    for p,q in zip(path,path[1:]):
        count=max(1,math.ceil((q-p).length/.037))
        for i in range(count):
            K.band(p.lerp(q,(i+.44)/count),q-p,r+.002,r+.0005,.012,c,bone,'rubber',
                   segments=11,bevel=.001,edge=BLUE_EDGE)


def torso(K,A,part):
    K.solid([[body(i*math.tau/30,y,-.006) for i in range(30)] for y,*_ in ROWS],
            [SEAL],TORSO,'rubber',smooth=True)
    face_plate=[(-.270,1.488),(-.248,1.570),(-.179,1.623),(-.103,1.617),(-.074,1.584),
                (-.060,1.556),(.009,1.552),(.076,1.591),(.170,1.609),(.241,1.579),
                (.279,1.515),(.289,1.442),(.270,1.331),(.229,1.275),(.180,1.285),
                (.136,1.344),(.094,1.407),(.015,1.417),(-.062,1.407),
                (-.101,1.336),(-.162,1.315),(-.228,1.329),(-.273,1.400)]
    plate(K,A,front,face_plate,SEAL,STEEL,.036,.042)
    plate(K,A,front,A.shrink(face_plate,.949),VIOLET,VIOLET_EDGE,.051,.031)
    port_l=[(-.230,1.544),(-.202,1.588),(-.150,1.599),(-.074,1.571),(-.035,1.538),
            (-.013,1.487),(-.039,1.458),(-.118,1.481),(-.221,1.473)]
    port_r=[(.102,1.529),(.157,1.557),(.211,1.543),(.248,1.506),(.244,1.435),
            (.209,1.400),(.124,1.397),(.092,1.432)]
    for port in (port_l,port_r):
        plate(K,A,front,port,GRAPHITE,VIOLET_EDGE,.067,.039)
        plate(K,A,front,A.shrink(port,.907),PLUM,PLUM_EDGE,.080,.032)
    for x,y in ((-.207,1.558),(-.204,1.499),(-.059,1.534),(.205,1.475),(.122,1.428)):
        screw(K,front,x,y,.086,.008)
    for y,w in ((1.283,.087),(1.220,.083),(1.153,.072),(1.083,.063)):
        cast=octagon(.011,y,w,.042,.016)
        plate(K,A,front,cast,GRAPHITE,STEEL,.046,.040,mat='steel')
        plate(K,A,front,A.shrink(cast,.80),SEAL,STEEL,.054,.025,mat='steel')
    for s in (-1,1):
        panel=mirror([(.086,1.161),(.145,1.183),(.192,1.157),(.220,1.112),
                      (.234,1.047),(.211,1.006),(.159,.992),(.112,1.027),(.082,1.078)],s)
        plate(K,A,front,panel,PLUM,PLUM_EDGE,.041,.044)
        plate(K,A,front,A.shrink(panel,.88),VIOLET,VIOLET_EDGE,.055,.030)
        stamp(K,A,front,octagon(s*.161,1.093,.037,.038,.014),GOLD,GOLD_EDGE,.066,.030,mat='gold')
        for x,y in ((.203,1.370),(.173,1.338),(.133,1.302)):
            if s<0 or x>.19:
                stamp(K,A,front,octagon(s*x,y,.023,.037,.011),GOLD,GOLD_EDGE,
                      .065,.030,mat='gold')
    part('Asymmetric purple front plate, metal spine and hip connectors')


def wiring(K,A,part):
    monitor=[(-.056,1.461),(-.029,1.478),(.061,1.475),(.097,1.442),(.108,1.388),
             (.080,1.356),(.034,1.345),(-.027,1.353),(-.069,1.391)]
    plate(K,A,front,monitor,SEAL,STEEL,.069,.044,mat='steel')
    plate(K,A,front,A.shrink(monitor,.78),JADE,'#759f90',.076,.024,mat='glass')
    for i,y in enumerate((1.379,1.397,1.415,1.434)):
        for j in range(4-i%2):
            x=-.029+j*.028+(i%2)*.009
            stamp(K,A,front,octagon(x,y,.009,.0036,.0022),MINT,MINT,.081,.007)
    neck=[(-.152,1.546,.176),(-.148,1.603,.140),(-.143,1.646,.079),(-.129,1.660,-.026),
          (-.106,1.641,-.114),(-.051,1.610,-.163),(.038,1.613,-.180),
          (.105,1.646,-.130),(.142,1.657,-.051),(.162,1.627,.056),
          (.175,1.571,.127),(.171,1.505,.194)]
    corrugation(K,neck,.036,BLUE)
    corrugation(K,[(.088,1.262,.187),(.155,1.234,.182),(.190,1.179,.158),
                   (.181,1.132,.161),(.127,1.101,.166)],.028,BLUE)
    for i in range(3):
        x=-.099-.034*i
        corrugation(K,[(x,1.293,.172),(x-.006,1.236,.183),(x+.010,1.154,.188),
                       (x+.023,1.100,.184)],.014,BLUE)
    part('Green status display and routed pressure tubing')


def backcase(K,A,part):
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    shell=[(-.129,1.594),(.142,1.619),(.222,1.565),(.244,1.499),(.225,1.408),
           (.186,1.372),(.136,1.333),(.109,1.239),(.072,1.196),(-.074,1.198),
           (-.115,1.259),(-.145,1.356),(-.222,1.430),(-.238,1.512),(-.202,1.562)]
    plate(K,A,back,shell,VIOLET,VIOLET_EDGE,.043,.042)
    for s in (-1,1):
        port=mirror([(.075,1.569),(.150,1.578),(.194,1.541),(.197,1.479),
                     (.169,1.416),(.091,1.391),(.066,1.443)],s)
        plate(K,A,back,port,PLUM,PLUM_EDGE,.056,.030)
        for y in (1.445,1.478,1.512):
            seam(K,back,mirror([(.091,y),(.124,y+.008),(.164,y+.017)],s),
                 .060,GRAPHITE,radius=.003)
        corrugation(K,[back(s*.082,1.355,.035),back(s*.108,1.258,.040),
                       back(s*.130,1.177,.039),back(s*.151,1.103,.032)],.014,BLUE)
        K.rod(back(s*.151,1.103,-.009),back(s*.151,1.103,.034),.023,.019,
              GRAPHITE,TORSO,'steel',segments=10,bevel=.003,edge=STEEL)
    for y in (1.557,1.488,1.420,1.353,1.284,1.213,1.144,1.073):
        stamp(K,A,back,octagon(0,y,.041,.025,.012),GRAPHITE,STEEL,.055,.034,mat='steel')
    part('Inferred dorsal cable junction and segmented latch rail')


def prosthesis(K,A,part,j):
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='armL','elbowL'
    up=arm_surface(sh,el,1,.111,.087)
    low=arm_surface(el,hand,1,.093,.107)
    shoulder_fit(K,'L',j,SEAL,'rubber')
    K.ball(sh+Vector((.031,.009,-.006)),(.119,.132,.124),STEEL,arm,'steel',
           segments=18,rings=12)
    K.sweep([sh,sh.lerp(el,.40),el],[.111,.103,.089],GRAPHITE,arm,'steel',segments=18)
    K.sweep([el.lerp(hand,-.06),el.lerp(hand,.38),el.lerp(hand,.75)],
            [.095,.105,.112],SEAL,elbow,'rubber',segments=18)
    crest=octagon(.96,.101,.607,.255,.086)
    plate(K,A,up,crest,SEAL,STEEL,.030,.038,arm,'steel')
    plate(K,A,up,A.shrink(crest,.97),SILVER,VIOLET_EDGE,.048,.026,arm,'steel')
    for i,t in enumerate((.415,.638,.817)):
        form=octagon(.76+i*.06,t,.71,.123,.072)
        plate(K,A,up,form,STEEL,SILVER,.034,.033,arm,'steel')
        if i%2==0:
            stamp(K,A,up,A.shrink(form,.68),GRAPHITE,STEEL,.055,.031,arm,'steel',refine=True)
    corrugation(K,[up(1.91,t,d) for t,d in ((.09,.035),(.32,.039),(.59,.038),(.866,.033))],
                .017,JADE,arm)
    for t in (.09,.866):
        K.rod(up(1.91,t,-.015),up(1.91,t,.035),.025,.021,GRAPHITE,arm,
              'steel',segments=10,bevel=.003,edge=STEEL)
    part('Left prosthetic shoulder bearing, plating and green conduit')
    guard=[(-.71,.290),(-.45,.222),(.06,.173),(.67,.202),(1.29,.172),(1.83,.207),
           (2.26,.298),(2.42,.476),(2.31,.626),(1.95,.783),(1.41,.853),
           (.811,.875),(.21,.833),(-.34,.738)]
    plate(K,A,low,guard,PLUM,PLUM_EDGE,.037,.037,elbow)
    track=octagon(.84,.538,.61,.278,.099)
    plate(K,A,low,track,SILVER,STEEL,.053,.031,elbow,'steel')
    for t in (.342,.551,.713):
        stamp(K,A,low,octagon(.91,t,.415,.062,.048),GRAPHITE,STEEL,
              .070,.031,elbow,'steel',refine=True)
    corrugation(K,[low(u,t,d) for u,t,d in ((1.69,.22,.037),(1.98,.39,.066),(1.93,.58,.066),
                  (1.66,.70,.043),(1.5,.82,.043))],.016,BLUE,elbow)
    part('Cable-wrapped left forearm and fitted metal piston guard')


def model(K,A,shell,part,w):
    torso(K,A,part)
    wiring(K,A,part)
    backcase(K,A,part)
    prosthesis(K,A,part,A.JOINTS['L'])
