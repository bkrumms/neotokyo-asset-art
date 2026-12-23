"""Circuit Breastplate, cloth/1. Approximated sections from the single hero:
    belt       y 1.024  half width .207   Z +.161 / -.158
    inset      y 1.261  half width .206   Z +.183 / -.169
    hex clasp  y 1.518  half width .273   Z +.194 / -.175
    tall collar y 1.675 half width .112   Z +.114 / -.125
The sheet has no rear view. The back closes the front webbing with two
adjustable straps over the ballistic liner. Dark teal outer armor, a polished
metal hex clasp, and stacked dark blue plates inside an arched waist frame
are the distinctive parts.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#20242b'
SEAL='#2d333b'
GRAPHITE='#484e57'
STEEL='#7b8b94'
SILVER='#b3c2c9'
PEARL='#c7d3db'
TEAL='#305e6b'
TEAL_LIGHT='#3c7182'
TEAL_EDGE='#719eae'
NAVY='#30446b'
NAVY_LIGHT='#425986'
NAVY_EDGE='#65799d'

ROWS=[(1.002,.206,.151,.154),(1.074,.211,.161,.162),(1.159,.208,.165,.161),
      (1.250,.205,.175,.168),(1.333,.230,.186,.175),(1.418,.277,.200,.182),
      (1.491,.288,.198,.182),(1.554,.266,.171,.167),(1.620,.190,.139,.148),
      (1.672,.113,.110,.119)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.026,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def liner(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.007) for i in range(28)] for y,*_ in ROWS],
            [NAVY],TORSO,'cloth',smooth=True)
    A.loft([(1.589,.128,.119,0,-.009),(1.627,.125,.117,0,-.011),
            (1.673,.109,.108,0,-.014),(1.713,.106,.108,0,-.017),
            (1.710,.087,.088,0,-.017),(1.646,.091,.095,0,-.015)],
           NAVY,TORSO,'cloth',p=.82,n=26)
    for s in (-1,1):
        outline=mirror([(.040,1.580),(.052,1.663),(.092,1.695),(.106,1.715),(.129,1.697),
                        (.139,1.663),(.150,1.618),(.123,1.572),(.070,1.549)],s)
        plate(K,A,front,outline,TEAL,TEAL_EDGE,.024,.033)
        seam(K,front,mirror([(.060,1.572),(.075,1.631),(.096,1.665),(.109,1.695)],s),
             .028,GRAPHITE,radius=.003)
        screw(K,front,s*.112,1.614,.026,.007)
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for i,(y,t) in enumerate(((1.162,.058),(1.320,.061),(1.422,.068))):
            strap=[(.69,y+t*.50),(1.38,y+t*.50+.033),(2.08,y+t*.50+.049),
                   (2.59,y+t*.50+.017),(2.66,y-t*.50+.018),(2.10,y-t*.50+.043),
                   (1.39,y-t*.50+.028),(.71,y-t*.50)]
            plate(K,A,flank,strap,GRAPHITE,SEAL,.029,.039,mat='rubber')
            buckle=octagon(.94,y+.020,.165,.030,.017)
            stamp(K,A,flank,buckle,STEEL,SILVER,.044,.024,mat='steel',refine=True)
            stamp(K,A,flank,A.shrink(buckle,.70),SEAL,STEEL,.049,.020,mat='steel')
            seam(K,flank,[(1.17,y+.031),(1.58,y+.051),(1.94,y+.064)],
                 .032,SEAL,radius=.0024)
        seam(K,flank,[(.48,1.074),(.62,1.162),(.63,1.244),(.56,1.350)],
             .010,NAVY_EDGE,radius=.0024)
    part('Ballistic navy lining, raised collar and side adjustment straps')


def breast(K,A,part):
    for s in (-1,1):
        upper=mirror([(.012,1.506),(.092,1.612),(.153,1.640),(.213,1.609),(.268,1.574),
                      (.287,1.514),(.281,1.457),(.243,1.418),(.183,1.426),(.092,1.466)],s)
        plate(K,A,front,upper,SEAL,STEEL,.031,.038)
        plate(K,A,front,A.shrink(upper,.947),TEAL,TEAL_EDGE,.045,.030)
        lower=mirror([(.016,1.485),(.068,1.477),(.151,1.460),(.211,1.435),(.263,1.401),
                      (.236,1.347),(.184,1.317),(.132,1.345),(.088,1.365),(.044,1.411)],s)
        plate(K,A,front,lower,SEAL,STEEL,.035,.041)
        plate(K,A,front,A.shrink(lower,.94),TEAL_LIGHT,TEAL_EDGE,.051,.027)
        yoke=mirror([(.062,1.525),(.127,1.514),(.194,1.498),(.251,1.472),(.282,1.423),
                     (.258,1.403),(.225,1.435),(.188,1.447),(.122,1.461),(.061,1.472)],s)
        plate(K,A,front,yoke,GRAPHITE,STEEL,.059,.036,mat='rubber')
        seam(K,front,mirror([(.078,1.508),(.130,1.500),(.192,1.483),(.230,1.466)],s),
             .062,SEAL,radius=.0025)
        lock=mirror([(.144,1.654),(.176,1.655),(.204,1.622),(.217,1.582),
                     (.181,1.561),(.159,1.581),(.136,1.626)],s)
        plate(K,A,front,lock,SEAL,STEEL,.056,.033,mat='rubber')
        for t in range(3):
            y=1.587 + t*.019
            seam(K,front,[(s*.160,y+.011),(s*.202,y-.005)],.061,GRAPHITE,radius=.004)
    medallion=[(-.061,1.554),(.048,1.556),(.090,1.511),(.067,1.463),
               (.035,1.439),(-.058,1.443),(-.091,1.490)]
    plate(K,A,front,medallion,SEAL,STEEL,.070,.044,mat='steel')
    plate(K,A,front,A.shrink(medallion,.85),SILVER,PEARL,.082,.030,mat='steel')
    streak=[(-.060,1.501),(-.025,1.541),(.013,1.541),(-.050,1.477)]
    plate(K,A,front,streak,PEARL,PEARL,.087,.012,mat='steel')
    seam(K,front,[(.005,1.457),(.065,1.519)],.085,STEEL,radius=.0027)
    part('Arched teal chest, split overstraps and silver hex clasp')

    arch=[(-.138,1.069),(-.148,1.173),(-.139,1.269),(-.112,1.331),(-.066,1.400),
          (.063,1.400),(.114,1.331),(.140,1.269),(.149,1.173),(.139,1.071),
          (.086,1.035),(-.087,1.035)]
    plate(K,A,front,arch,GRAPHITE,STEEL,.044,.047)
    plate(K,A,front,A.shrink(arch,.89),NAVY,NAVY_EDGE,.050,.031)
    rows=[(1.347,.067,.028),(1.288,.090,.031),(1.222,.107,.031),(1.156,.116,.033),
          (1.093,.112,.027)]
    for i,(y,w,h) in enumerate(rows):
        tile=[(-w,y+h*.6),(-w+.019,y+h),(w-.019,y+h),(w,y+h*.6),
              (w-.012,y-h*.50),(w-.032,y-h),(-w+.032,y-h),(-w+.012,y-h*.50)]
        stamp(K,A,front,tile,NAVY_LIGHT if i%2==0 else '#344b75',NAVY_EDGE,
              .058+(4-i)*.001,.022,refine=True)
        seam(K,front,[(.031,y+h*.64),(.036,y-h*.64)],.062,NAVY,radius=.002)
    for s in (-1,1):
        brace=mirror([(.082,1.405),(.148,1.386),(.204,1.346),(.177,1.284),
                      (.151,1.233),(.137,1.275),(.114,1.333),(.062,1.384)],s)
        plate(K,A,front,brace,TEAL,TEAL_EDGE,.054,.034)
        screw(K,front,s*.167,1.345,.055,.007)
        def belt(u,y,d=0):
            return body(u*s,y,d)
        band=[(.15,1.094),(.84,1.114),(1.65,1.110),(2.29,1.088),(3.18,1.092),
              (3.16,1.012),(2.26,1.022),(1.65,1.041),(.81,1.039),(.16,1.023)]
        plate(K,A,belt,band,SEAL,STEEL,.039,.045,mat='rubber')
        for u in (.45,.92,1.42,2.12):
            stamp(K,A,belt,octagon(u,1.068,.082,.044,.018),GRAPHITE,STEEL,.045,.026,mat='steel')
    lock=octagon(0,1.054,.087,.044,.022)
    stamp(K,A,front,lock,GRAPHITE,SILVER,.065,.035,mat='steel')
    stamp(K,A,front,A.shrink(lock,.68),SEAL,STEEL,.072,.025,mat='steel')
    part('Arched abdominal cavity and anchored lower belt')


def rear(K,A,part):
    yoke = [(-.091,1.652),(.091,1.652),(.170,1.623),(.224,1.571),(.256,1.508),
            (.236,1.444),(.192,1.417),(.105,1.387),(.063,1.355),(-.062,1.355),
            (-.105,1.387),(-.192,1.417),(-.236,1.444),(-.256,1.508),
            (-.224,1.571),(-.170,1.623)]
    plate(K,A,back,yoke,TEAL,TEAL_EDGE,.027,.039)
    for s in (-1,1):
        strap = mirror([(.155,1.639),(.207,1.610),(.208,1.526),(.161,1.428),
                        (.118,1.341),(.099,1.238),(.111,1.077),(.069,1.062),
                        (.054,1.225),(.069,1.344),(.119,1.453),(.158,1.549)],s)
        plate(K,A,back,strap,GRAPHITE,STEEL,.041,.032,mat='rubber')
        seam(K,back,mirror([(.182,1.602),(.179,1.540),(.124,1.432),(.084,1.341)],s),
             .045,SEAL,radius=.0027)
        lock=octagon(s*.092,1.349,.021,.041,.011)
        stamp(K,A,back,lock,SEAL,SILVER,.053,.027,mat='steel')
    dorsal_mount = [(-.055,1.610),(.055,1.610),(.064,1.583),(.061,1.491),
                     (.056,1.384),(.046,1.307),(.033,1.216),(.032,1.090),
                     (.023,1.061),(-.023,1.061),(-.032,1.090),(-.033,1.216),
                     (-.046,1.307),(-.056,1.384),(-.061,1.491),(-.064,1.583)]
    stamp(K,A,back,dorsal_mount,GRAPHITE,NAVY_EDGE,.024,.065,mat='armor',refine=True)
    for y,w in ((1.583,.069),(1.510,.062),(1.438,.059),(1.366,.057),(1.291,.045),
                (1.224,.039),(1.156,.031),(1.090,.032)):
        tile=octagon(0,y,w,.026,.010)
        stamp(K,A,back,tile,NAVY_LIGHT,NAVY_EDGE,.032,.026)
    part('Inferred back yoke and tensioned shoulder straps')


def sleeves(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.111,.086)
    low=arm_surface(el,hand,s,.091,.108)
    K.sweep([sh,sh.lerp(el,.46),el],[.111,.100,.087],NAVY,arm,'cloth',segments=18)
    K.sweep([el.lerp(hand,-.075),el.lerp(hand,.38),el.lerp(hand,.74)],
            [.093,.104,.113],NAVY,elbow,'cloth',segments=18)
    seam(K,up,[(.79,.485),(.88,.580),(.95,.692),(1.01,.820)],
         .009,NAVY_EDGE,arm,.0029)
    seam(K,low,[(.71,.143),(.75,.191),(.79,.240),(.81,.292)],
         .010,NAVY_EDGE,elbow,.0027)
    cap=[(-.94,.065),(-.62,-.202),(-.11,-.290),(.53,-.320),(1.18,-.304),
         (1.83,-.244),(2.48,-.147),(2.64,.066),(2.55,.229),(2.04,.355),
         (1.48,.401),(1.02,.426),(.49,.370),(-.16,.351),(-.65,.242)]
    plate(K,A,up,cap,SEAL,STEEL,.030,.039,arm)
    plate(K,A,up,A.shrink(cap,.94),TEAL,TEAL_EDGE,.044,.031,arm)
    seam(K,up,[(.26,-.226),(.43,-.089),(.54,.090),(.74,.232),(.96,.353)],
         .048,GRAPHITE,arm,.0036)
    K.band(sh.lerp(el,.49),el-sh,.116,.112,.034,GRAPHITE,arm,'rubber',segments=16,
           bevel=.004,edge=STEEL)
    stamp(K,A,up,octagon(1.02,.498,.195,.065,.040),STEEL,SILVER,
          .026,.028,arm,'steel')
    part(('Left' if s>0 else 'Right')+' teal pauldron and navy sleeve')

    shield=[(-.58,.466),(-.19,.311),(.43,.219),(1.02,.180),(1.56,.268),
            (2.03,.397),(2.07,.606),(1.74,.798),(1.24,.864),(.67,.825),
            (.224,.759),(-.225,.649)]
    plate(K,A,low,shield,GRAPHITE,STEEL,.031,.037,elbow)
    plate(K,A,low,A.shrink(shield,.93),TEAL_LIGHT,TEAL_EDGE,.044,.028,elbow)
    seam(K,low,[(.54,.327),(.87,.330),(1.16,.426),(1.25,.572),(1.42,.738)],
         .047,TEAL,radius=.0038,bone=elbow)
    part(('Left' if s>0 else 'Right')+' narrow forearm guard')


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def model(K,A,shell,part,w):
    liner(K,A,part)
    breast(K,A,part)
    rear(K,A,part)

    for side,j in A.JOINTS.items():
        shoulder_fit(K, side, j, NAVY, 'cloth')
        sleeves(K,A,part,side,j)
