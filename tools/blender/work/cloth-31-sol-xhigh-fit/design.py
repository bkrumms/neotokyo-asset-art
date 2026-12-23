"""Pearl Core Plate, cloth/31. Front perspective and the visible edge give
these estimated game-space sections. The sheet has no independent back,
so the rear closure joins the visible blue flanks with two pale dorsal panels.

  waist couplers    Y 1.04   half width .211    Z +.165 / -.162
  silver lower cup  Y 1.24   half width .223    Z +.178 / -.160
  triangle socket   Y 1.45   half width .282    Z +.207 / -.184
  wide blue collar  Y 1.64   half width .126    Z +.124 / -.139
The pale central casting, inverted cyan triangle and asymmetric violet
articulation preserve the sprite at Citizen scale.
"""

# Deep elastomer returns seat the dorsal armor against the torso.
import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#1c232e'
SEAL='#2a333f'
GRAPHITE='#414959'
STEEL='#6f7d8d'
SILVER='#a5aab9'
PEARL='#bec3d1'
LIP='#d8dce5'
BLUE='#355982'
BLUE_DARK='#263d5b'
BLUE_EDGE='#6989ad'
VIOLET='#6a617f'
VIOLET_EDGE='#9488a8'
CYAN='#8bd9f8'
CYAN_DARK='#4285a9'

ROWS=[(.997,.205,.157,.156),(1.073,.214,.162,.162),(1.149,.211,.166,.159),
      (1.241,.217,.176,.166),(1.327,.250,.188,.173),(1.403,.273,.198,.183),
      (1.482,.286,.201,.183),(1.552,.272,.173,.165),(1.617,.207,.144,.143),
      (1.666,.117,.112,.126)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.032,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def casing(K,A,part):
    K.solid([[body(i*math.tau/30,y,-.005) for i in range(30)] for y,*_ in ROWS],
            [INK],TORSO,'rubber',smooth=True)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for i,(y0,y1,u0,u1) in enumerate(((1.375,1.542,.56,2.94),(1.258,1.408,.71,2.82),
                                            (1.146,1.292,.79,2.73),(1.058,1.187,.87,2.63))):
            tile=[(u0,y1-.019),(u0+.40,y1),(1.71,y1-.016),(u1-.22,y1),(u1,y1-.044),
                  (u1-.11,y0+.018),(1.93,y0+.009),(1.42,y0),(u0+.12,y0+.014)]
            plate(K,A,flank,tile,BLUE if i%2==0 else BLUE_DARK,BLUE_EDGE,.021+.003*(3-i),.041)
        hip = [(.37,1.069),(.73,1.106),(1.27,1.108),(1.70,1.101),(2.31,1.107),
               (2.81,1.082),(2.80,1.022),(2.30,1.009),(1.83,1.008),(1.28,1.012),
               (.84,.994),(.45,1.015)]
        plate(K,A,flank,hip,BLUE_DARK,BLUE_EDGE,.027,.041)
        for u in (.85,1.37,2.37):
            stamp(K,A,flank,octagon(u,1.059,.177,.031,.019),SILVER,LIP,.041,.035,
                  mat='steel',refine=True)
            screw(K,flank,u-.076,1.061,.044,.008)
        rim=mirror([(.156,1.439),(.215,1.443),(.255,1.389),(.258,1.338),
                    (.222,1.291),(.189,1.252),(.156,1.277),(.148,1.334)],s)
        plate(K,A,front,rim,GRAPHITE,STEEL,.044,.032)

    A.loft([(1.583,.128,.124,0,-.010),(1.628,.123,.121,0,-.012),
            (1.666,.109,.116,0,-.014),(1.699,.103,.101,0,-.015)],
           SEAL,TORSO,'rubber',p=.83,n=24)
    for s in (-1,1):
        rim=mirror([(.002,1.600),(.068,1.605),(.100,1.635),(.127,1.697),(.141,1.691),
                    (.147,1.656),(.130,1.608),(.085,1.573),(.016,1.562)],s)
        plate(K,A,front,rim,BLUE,BLUE_EDGE,.065,.047)
        seam(K,front,mirror([(.017,1.580),(.073,1.588),(.110,1.615),(.131,1.670)],s),
             .070,BLUE_DARK,radius=.0033)
    part('Ceramic blue rib plates and raised collar')

    # Pale upper shell splits around a single sealed triangular core socket.
    breast=[(-.210,1.601),(-.123,1.626),(-.074,1.596),(.073,1.596),(.127,1.626),
            (.205,1.608),(.263,1.540),(.287,1.463),(.269,1.405),(.225,1.362),
            (.130,1.350),(.074,1.367),(0,1.345),(-.077,1.369),(-.138,1.350),
            (-.223,1.364),(-.269,1.412),(-.280,1.478),(-.262,1.539)]
    plate(K,A,front,breast,GRAPHITE,STEEL,.037,.042)
    plate(K,A,front,A.shrink(breast,.953),PEARL,LIP,.052,.036)
    cup=[(-.171,1.361),(-.101,1.380),(-.047,1.396),(.043,1.397),(.099,1.378),
         (.177,1.360),(.209,1.308),(.173,1.252),(.125,1.208),(.114,1.114),
         (.090,1.098),(-.092,1.098),(-.115,1.114),(-.132,1.207),(-.178,1.253),
         (-.210,1.309)]
    plate(K,A,front,cup,GRAPHITE,STEEL,.039,.042)
    plate(K,A,front,A.shrink(cup,.941),SILVER,LIP,.053,.032)
    for s in (-1,1):
        finger = mirror([(.119,1.243),(.151,1.264),(.181,1.250),(.172,1.175),
                         (.165,1.127),(.120,1.100),(.104,1.113)],s)
        plate(K,A,front,finger,PEARL,LIP,.056,.026)
        seam(K,front,mirror([(.081,1.369),(.118,1.360),(.180,1.354),(.230,1.365)],s),
             .057,GRAPHITE,radius=.0026)
        for x,y in ((.229,1.521),(.196,1.575),(.201,1.382),(.069,1.119),(.152,1.225)):
            screw(K,front,s*x,y,.056,.007)
    slot=[(-.102,1.478),(-.080,1.510),(.079,1.510),(.105,1.477),
          (.064,1.415),(.026,1.363),(-.025,1.363),(-.066,1.416)]
    plate(K,A,front,slot,SEAL,LIP,.064,.035)
    plate(K,A,front,A.shrink(slot,.84),VIOLET,VIOLET_EDGE,.073,.031,mat='steel')
    plate(K,A,front,A.shrink(slot,.70),BLUE_DARK,BLUE_EDGE,.081,.024,mat='steel')
    glass=[(-.060,1.478),(-.049,1.489),(.052,1.489),(.064,1.477),(0,1.395)]
    plate(K,A,front,glass,CYAN_DARK,STEEL,.082,.021,mat='steel')
    plate(K,A,front,A.shrink(glass,.86),CYAN,'#c1eeff',.088,.019,mat='glass')
    seam(K,front,[(-.045,1.477),(0,1.468),(.047,1.477)],.091,'#c1eeff',radius=.002)
    seam(K,front,[(0,1.470),(0,1.414)],.091,'#c1eeff',radius=.0022)
    part('Split pearl cuirass and recessed triangular core')


def backplate(K,A,part):
    cradle=[(-.128,1.616),(.128,1.616),(.207,1.577),(.242,1.506),
            (.236,1.439),(.182,1.360),(.146,1.312),(.112,1.236),
            (.081,1.217),(-.081,1.217),(-.112,1.236),(-.146,1.312),
            (-.182,1.360),(-.236,1.439),(-.242,1.506),(-.207,1.577)]
    plate(K,A,back,A.shrink(cradle,0.973),SEAL,SEAL,0.016,0.099,mat='rubber')
    plate(K,A,back,cradle,BLUE_DARK,STEEL,.029,.039)
    for s in (-1,1):
        lobe=mirror([(.051,1.580),(.103,1.605),(.164,1.591),(.205,1.547),
                     (.226,1.488),(.216,1.445),(.167,1.382),(.114,1.364),
                     (.073,1.398),(.052,1.448)],s)
        plate(K,A,back,A.shrink(lobe,0.981),SEAL,SEAL,0.032,0.098,mat='rubber')
        plate(K,A,back,lobe,SILVER,LIP,.048,.033)
        for t in range(4):
            y=1.418+t*.029
            seam(K,back,mirror([(.104,y),(.147,y+.007),(.184,y+.025)],s),
                 .051,GRAPHITE,radius=.0032)
        screw(K,back,s*.177,1.539,.051,.008)
        screw(K,back,s*.133,1.403,.052,.008)
        rail=mirror([(.119,1.365),(.166,1.367),(.181,1.320),(.159,1.251),
                     (.158,1.147),(.150,1.087),(.102,1.076),(.093,1.139),
                     (.099,1.227)],s)
        plate(K,A,back,A.shrink(rail,0.985),SEAL,SEAL,0.028,0.086,mat='rubber')
        plate(K,A,back,rail,BLUE,BLUE_EDGE,.046,.032)
    spine=[(-0.043, 1.057), (0.043, 1.057), (0.059, 1.382), (0.058, 1.607), (-0.058, 1.607), (-0.059, 1.382)]
    plate(K,A,back,spine,SEAL,SEAL,.025,.079,mat='rubber')
    for i,y in enumerate((1.583,1.517,1.447,1.379,1.319,1.259,1.198,1.136,1.075)):
        plate(K,A,back,octagon(0,y,.061 if i<4 else .047,.028,.011),
              GRAPHITE,STEEL,.051,.032,mat='steel')
    buckle=octagon(0,1.043,.093,.033,.015)
    plate(K,A,front,buckle,SILVER,LIP,.046,.040,mat='steel')
    for x in (-.076,.076):
        screw(K,front,x,1.044,.049,.009)
    part('Inferred pale dorsal closure and belt latches')


def arms(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.113,.086)
    fore=arm_surface(el,hand,s,.092,.108)
    K.sweep([sh,sh.lerp(el,.44),el],[.108,.098,.084],INK,arm,'rubber',segments=18)
    K.sweep([el.lerp(hand,-.06),el.lerp(hand,.39),el.lerp(hand,.76)],
            [.090,.104,.113],INK,elbow,'rubber',segments=18)
    if s < 0:
        cap=[(-.92,.036),(-.67,-.234),(-.05,-.346),(.56,-.353),(1.21,-.304),
             (1.94,-.266),(2.48,-.119),(2.66,.105),(2.57,.284),(2.12,.361),
             (1.64,.340),(1.19,.264),(.74,.218),(.38,.264),(-.19,.402),
             (-.60,.309),(-.85,.183)]
    else:
        cap=[(-.93,.066),(-.58,-.192),(.07,-.247),(.58,-.245),(1.15,-.212),
             (1.81,-.174),(2.36,-.074),(2.64,.116),(2.53,.299),(2.13,.377),
             (1.61,.389),(1.12,.406),(.62,.349),(.14,.371),(-.43,.367)]
    plate(K,A,up,cap,SEAL,STEEL,.039,.041,arm)
    plate(K,A,up,A.shrink(cap,.93),BLUE,BLUE_EDGE,.052,.030,arm)
    seam(K,up,[(-.55,.119),(-.48,-.087),(-.10,-.165),(.64,-.199),
               (1.28,-.175),(1.93,-.096),(2.38,.041)],.057,BLUE_DARK,arm,.0031)
    for u,t in ((-.38,.222),(.36,.233),(1.89,.233),(2.22,.133)):
        screw(K,up,u,t,.056,.0075,arm)
    part(('Left short' if s>0 else 'Right overhanging')+' blue pauldron')

    if s>0:
        for i in range(4):
            t=.304+i*.158
            scale=[(-.87,t-.042),(-.48,t-.105),(.14,t-.128),(.74,t-.105),
                   (1.20,t-.094),(1.75,t-.111),(2.29,t-.040),(2.41,t+.069),
                   (2.12,t+.107),(1.68,t+.097),(1.23,t+.140),(.80,t+.125),
                   (.39,t+.084),(-.14,t+.106),(-.74,t+.070)]
            plate(K,A,up,scale,GRAPHITE,STEEL,.026-.002*i,.038,arm)
            plate(K,A,up,A.shrink(scale,.93),VIOLET,VIOLET_EDGE,.040-.002*i,.024,arm)
        for i in range(3):
            t=.364+i*.184
            scale=[(-.61,t-.083),(-.16,t-.120),(.45,t-.112),(.80,t-.141),
                   (1.35,t-.133),(1.92,t-.104),(2.29,t-.022),(2.30,t+.081),
                   (1.88,t+.123),(1.42,t+.112),(.90,t+.157),(.47,t+.096),
                   (-.04,t+.120),(-.62,t+.054)]
            plate(K,A,fore,scale,SEAL,STEEL,.037-.003*i,.038,elbow)
            plate(K,A,fore,A.shrink(scale,.92),VIOLET,VIOLET_EDGE,.050-.003*i,.026,elbow)
    else:
        for i in range(3):
            t=.17+i*.207
            seam(K,up,[(-.90,t),(-.15,t-.036),(.56,t-.041),(1.40,t),(2.25,t+.025)],
                 .006,GRAPHITE,arm,.0041)
        shield=[(-.66,.370),(-.26,.258),(.41,.264),(1.02,.334),(1.35,.429),
                (1.21,.701),(.74,.818),(.20,.797),(-.32,.703),(-.67,.573)]
        plate(K,A,fore,shield,BLUE_DARK,BLUE_EDGE,.033,.033,elbow)
        seam(K,fore,[(-.29,.417),(.21,.374),(.64,.421),(.77,.639),(.46,.718)],
             .038,GRAPHITE,elbow,.0038)
    for t in (.04,.154):
        K.band(el.lerp(hand,t),hand-el,.101,.101,.024,GRAPHITE,elbow,'steel',
               segments=16,bevel=.002,edge=STEEL)
    joint=el+Vector((s*.088,0,-.003))
    axis=Vector((s,0,0))
    K.rod(joint-axis*.013,joint+axis*.019,.045,.039,SEAL,elbow,'steel',
          segments=14,bevel=.003,edge=SILVER)
    K.rod(joint+axis*.017,joint+axis*.028,.028,.025,GRAPHITE,elbow,'steel',
          segments=12,bevel=.002,edge=STEEL)
    part(('Left violet laminar' if s>0 else 'Right flexible')+' sleeve and elbow pivot')


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def model(K,A,shell,part,w):
    casing(K,A,part)
    backplate(K,A,part)

    for side,j in A.JOINTS.items():
        shoulder_fit(K, side, j, INK, 'rubber')
        arms(K,A,part,side,j)
