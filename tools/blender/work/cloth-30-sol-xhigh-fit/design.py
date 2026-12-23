"""Sapphire Exosuit, cloth/30. Front and repeated profile yield these Citizen
sections, in game units. The plan view shows a rimmed collar and dorsal beam
but omits a complete back. The lower rear continues the visible flank rails.

  Hip edge Y 1.01 / half width .214 / Z +.163 -.156
  Side packs Y 1.14 / half width .211 / Z +.166 -.163
  Tall quilt Y 1.34 / half width .232 / Z +.189 -.180
  Shoulder beams Y 1.54 / half width .283 / Z +.182 -.173
  Open collar Y 1.69 / half width .117 / Z +.112 -.135
Signature construction is a pale quilt held by sapphire beams, indigo sleeves
with brass hinges, and olive double-channel packs at the lower sides.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#1a2230'
SEAL='#262d43'
GRAPHITE='#485164'
STEEL='#81909f'
SILVER='#adbeca'
BLUE='#365d87'
BLUE_DARK='#284361'
BLUE_EDGE='#5c83aa'
INDIGO='#433975'
INDIGO_EDGE='#6a6199'
QUILT='#8b9fbc'
QUILT_CH='#7287a6'
OLIVE='#6f794a'
GOLD='#aa8f55'
GOLD_EDGE='#dcc48b'

ROWS=[(.996,.207,.156,.154),(1.073,.213,.161,.160),(1.157,.205,.165,.162),
      (1.252,.209,.173,.167),(1.334,.238,.183,.174),(1.417,.280,.199,.185),
      (1.489,.287,.195,.182),(1.553,.269,.172,.168),(1.621,.191,.136,.151),
      (1.672,.117,.109,.126)]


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
    K.rod(surf(x, y, offset - .068), surf(x, y, offset + .002), size, size,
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


def plate(K,A,surface,poly,color,edge,top,thick=.028,bone=TORSO,mat='armor'):
    stamp(K,A,surface,poly,color,edge,top,thick,bone,mat,refine=True)


def quilt(K,surface,outline):
    # Lay the quilt lines inside the clipped face of the central padding.
    for direction in (-1,1):
        for index in range(-9,10):
            x0=index*.034
            crossed=[]
            for (x,y),(a,b) in zip(outline,outline[1:]+outline[:1]):
                p=x-direction*(y-1.236)-x0
                q=a-direction*(b-1.236)-x0
                if (p<0)!=(q<0):
                    t=p/(p-q)
                    crossed.append((x+(a-x)*t,y+(b-y)*t))
            crossed.sort(key=lambda p:p[1])
            for a,b in zip(crossed[::2],crossed[1::2]):
                length=math.dist(a,b)
                if length < .025:
                    continue
                n=max(2,math.ceil(length/.033))
                route=[tuple(p+(q-p)*i/n for p,q in zip(a,b)) for i in range(1,n)]
                if len(route)>1:
                    seam(K,surface,route,.041,QUILT_CH,radius=.0013)


def torso(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.008) for i in range(28)] for y,*_ in ROWS],
            [SEAL],TORSO,'cloth',smooth=True)
    center=[(-.034,1.010),(-.093,1.041),(-.113,1.128),(-.131,1.200),
            (-.165,1.268),(-.204,1.334),(-.146,1.459),(-.075,1.497),
            (.075,1.497),(.146,1.459),(.205,1.334),(.160,1.252),(.134,1.210),
            (.112,1.126),(.095,1.040),(.034,1.010)]
    plate(K,A,front,center,BLUE_DARK,STEEL,.022,.038)
    pad=A.shrink(center,.94)
    plate(K,A,front,pad,QUILT,SILVER,.035,.030,mat='cloth')
    quilt(K,front,A.shrink(pad,.91))
    pipe=[(-.142,1.435),(-.093,1.389),(-.085,1.339),(-.090,1.201),
          (-.075,1.165),(-.044,1.139),(.044,1.139),(.075,1.165),
          (.090,1.201),(.085,1.339),(.093,1.389),(.142,1.435)]
    fitted_pipe=[]
    for a,b in zip(pipe,pipe[1:]):
        count=max(1,math.ceil(math.dist(a,b)/.024))
        fitted_pipe.extend(tuple(x+(y-x)*i/count for x,y in zip(a,b)) for i in range(count))
    fitted_pipe.append(pipe[-1])
    seam(K,front,fitted_pipe,.037,SEAL,radius=.0067)
    seam(K,front,fitted_pipe,.042,SILVER,radius=.0030)
    bridge=[(-.280,1.515),(-.252,1.567),(-.185,1.607),(-.112,1.620),(-.068,1.590),
            (0,1.572),(.070,1.590),(.112,1.620),(.188,1.607),(.252,1.567),(.280,1.515),
            (.266,1.477),(.206,1.463),(.120,1.470),(.058,1.494),(0,1.505),
            (-.057,1.494),(-.118,1.470),(-.204,1.463),(-.266,1.477)]
    plate(K,A,front,bridge,SEAL,STEEL,.039,.043)
    plate(K,A,front,A.shrink(bridge,.957),BLUE,BLUE_EDGE,.059,.036)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(s*u,y,d)
        side=[(.51,1.480),(.87,1.521),(1.59,1.534),(2.28,1.530),
              (2.62,1.448),(2.38,1.362),(2.12,1.329),(1.79,1.356),
              (1.31,1.356),(.92,1.303),(.64,1.294)]
        plate(K,A,flank,side,BLUE_DARK,BLUE_EDGE,.030,.040)
        arch = mirror([(.010,1.512),(.073,1.535),(.151,1.505),(.224,1.468),
                       (.257,1.423),(.263,1.363),(.218,1.320),(.189,1.384),
                       (.156,1.431),(.105,1.458),(.055,1.477)],s)
        plate(K,A,front,arch,BLUE_DARK,BLUE_EDGE,.043,.026)

        guard = mirror([(.139,1.275),(.184,1.301),(.210,1.263),(.207,1.210),
                        (.214,1.139),(.216,1.076),(.189,1.039),(.119,1.026),
                        (.107,1.075),(.117,1.121),(.110,1.168),(.130,1.216)],s)
        plate(K,A,front,guard,INDIGO,INDIGO_EDGE,.038,.042)
        # Side packs are low, broad and integrated into the hip panel.
        pod = octagon(.81,1.159,.33,.050,.034)
        stamp(K,A,flank,pod,SEAL,SILVER,.047,.049,mat='steel',refine=True)
        stamp(K,A,flank,A.shrink(pod,.85),GRAPHITE,STEEL,.058,.032,mat='steel',refine=True)
        stamp(K,A,flank,octagon(.583,1.159,.083,.038,.025),INDIGO,INDIGO_EDGE,
              .075,.030,refine=True)
        for y in (1.143,1.175):
            K.sweep([flank(u,y,.069) for u in (.637,.756,.89,1.02)],.012,
                    OLIVE,TORSO,'steel',segments=9)
        for u in (.76,.95):
            screw(K,flank,u,1.184,.065,.0065)
    tab=[(-.053,1.489),(.053,1.489),(.049,1.436),(0,1.400),(-.048,1.436)]
    plate(K,A,front,tab,INDIGO,INDIGO_EDGE,.043,.033)
    part('Quilted center panel, sapphire chest beams and side packs')


def rear(K,A,part):
    for s in (-1,1):
        plate_outline=mirror([(.044,1.599),(.117,1.643),(.194,1.617),(.241,1.564),
                             (.250,1.490),(.229,1.420),(.187,1.390),(.178,1.314),
                             (.136,1.233),(.090,1.240),(.072,1.308),(.085,1.392),
                             (.055,1.446)],s)
        plate(K,A,back,plate_outline,BLUE_DARK,BLUE_EDGE,.036,.040)
        tile=mirror([(.067,1.571),(.116,1.610),(.176,1.591),(.211,1.551),
                     (.221,1.491),(.194,1.438),(.128,1.427),(.092,1.466)],s)
        plate(K,A,back,tile,BLUE,STEEL,.046,.025)
        for y in (1.461,1.485,1.508):
            seam(K,back,mirror([(.114,y-.008),(.145,y),(.176,y+.005)],s),
                 .049,SEAL,radius=.003)
        rail=mirror([(.114,1.266),(.181,1.303),(.206,1.272),(.191,1.221),
                     (.194,1.163),(.214,1.095),(.176,1.044),(.119,1.048),
                     (.127,1.140),(.108,1.199)],s)
        plate(K,A,back,rail,INDIGO,INDIGO_EDGE,.036,.041)
    dorsal_mount = [(-.031,1.612),(.031,1.612),(.051,1.577),(.049,1.385),
                     (.043,1.317),(.038,1.235),(.039,1.069),(.027,1.042),
                     (-.027,1.042),(-.039,1.069),(-.038,1.235),(-.043,1.317),
                     (-.049,1.385),(-.051,1.577)]
    stamp(K,A,back,dorsal_mount,SEAL,GRAPHITE,.026,.071,mat='armor',refine=True)
    for i,y in enumerate((1.581,1.507,1.437,1.368,1.304,1.243,1.184,1.125,1.072)):
        oct=octagon(0,y,.047 if i<4 else .038,.027,.013)
        stamp(K,A,back,oct,GRAPHITE,STEEL,.036,.033,mat='steel')
        if i>3:
            stamp(K,A,back,A.shrink(oct,.65),SEAL,STEEL,.044,.022,mat='steel')
    A.loft([(1.580,.137,.120,0,-.012),(1.632,.127,.118,0,-.012),
            (1.676,.109,.109,0,-.015),(1.707,.108,.108,0,-.016),
            (1.706,.089,.090,0,-.016),(1.653,.092,.092,0,-.015)],
           BLUE_DARK,TORSO,'armor',p=.81,n=24)
    collar=[(-.123,1.677),(-.085,1.655),(-.044,1.623),(.043,1.623),(.085,1.656),
            (.123,1.677),(.131,1.645),(.108,1.605),(.053,1.581),(-.053,1.581),
            (-.108,1.605),(-.131,1.645)]
    plate(K,A,front,collar,BLUE_DARK,BLUE_EDGE,.060,.039)
    part('Dorsal beam, segmented rear closure and open sapphire collar')


def sleeve(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.111,.086)
    fore=arm_surface(el,hand,s,.092,.109)
    K.sweep([sh,sh.lerp(el,.45),el],[.110,.105,.087],INDIGO,arm,'cloth',segments=18)
    K.sweep([el.lerp(hand,-.07),el.lerp(hand,.35),el.lerp(hand,.67)],
            [.092,.102,.113],SEAL,elbow,'rubber',segments=18)
    pauldron=[(-.92,.05),(-.59,-.190),(-.054,-.312),(.61,-.334),(1.32,-.313),
              (1.96,-.209),(2.44,-.092),(2.69,.110),(2.58,.321),(2.19,.417),
              (1.58,.484),(1.11,.543),(.59,.471),(.09,.425),(-.46,.319)]
    plate(K,A,up,pauldron,SEAL,STEEL,.032,.042,arm)
    plate(K,A,up,A.shrink(pauldron,.925),BLUE,BLUE_EDGE,.046,.030,arm)
    disc = [(1.0+.42*math.sin(i*math.tau/14),.113+.208*math.cos(i*math.tau/14))
            for i in range(14)]
    plate(K,A,up,disc,INDIGO,INDIGO_EDGE,.056,.019,arm)
    plate(K,A,up,A.shrink(disc,.69),'#514680',INDIGO_EDGE,.063,.017,arm)
    seam(K,up,[(1.44,.215),(1.59,.351),(1.73,.413)],.050,BLUE_DARK,arm,.0035)
    upper = [(-.70,.394),(-.16,.431),(.45,.492),(.94,.495),(1.54,.451),
             (2.11,.386),(2.53,.477),(2.42,.752),(1.87,.851),(1.17,.891),
             (.68,.839),(.03,.808),(-.49,.713)]
    plate(K,A,up,upper,INDIGO,INDIGO_EDGE,.019,.031,arm)
    for t in (.609,.752):
        plate(K,A,up,octagon(1.20,t,.26,.064,.044),INDIGO_EDGE,STEEL,
              .026,.047,arm)
    part(('Left' if s>0 else 'Right')+' bevelled sapphire pauldron and indigo sleeve')

    c=el+Vector((s*.073,.0,-.008))
    axis=Vector((s,0,0))
    K.rod(c-axis*.012,c+axis*.017,.055,.050,GOLD,elbow,'gold',
          segments=14,bevel=.004,edge=GOLD_EDGE)
    for t in (.035,.130,.225):
        rings=[[fore(i*math.tau/22,t+dt,d) for i in range(22)] for dt,d in
               ((-.031,.008),(-.019,.016),(.012,.016),(.026,.008))]
        K.solid(rings,[GOLD],elbow,'gold',smooth=True)
    guard=[(-.95,.315),(-.60,.213),(-.08,.173),(.41,.213),(.95,.146),
           (1.55,.119),(2.08,.222),(2.39,.341),(2.49,.547),(2.21,.690),
           (1.866,.799),(1.18,.890),(.52,.870),(-.11,.795),(-.61,.671)]
    plate(K,A,fore,guard,INDIGO,INDIGO_EDGE,.040,.039,elbow)
    outer=[(.55,.281),(1.11,.207),(1.60,.222),(2.07,.313),(2.13,.477),
           (1.85,.689),(1.44,.787),(.98,.838),(.60,.782),(.79,.550),(.65,.381)]
    plate(K,A,fore,outer,BLUE,BLUE_EDGE,.052,.024,elbow)
    trace=[(.88,.341),(1.40,.279),(1.654,.339),(1.68,.483),(1.52,.607),
           (1.30,.753),(1.11,.787),(.90,.738)]
    seam(K,fore,trace,.057,SEAL,elbow,.012)
    K.sweep([fore(u,t,.064) for u,t in trace],.0072,GOLD_EDGE,elbow,'gold',segments=8)
    for u,t in ((.58,.495),(1.91,.378),(1.28,.679)):
        screw(K,fore,u,t,.054,.0065,elbow)
    part(('Left' if s>0 else 'Right')+' brass elbow and sapphire bracer')


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def model(K,A,shell,part,w):
    torso(K,A,part)
    rear(K,A,part)

    for side,j in A.JOINTS.items():
        shoulder_fit(K, side, j, INDIGO, 'cloth')
        sleeve(K,A,part,side,j)
