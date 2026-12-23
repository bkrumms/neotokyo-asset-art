"""Split Reactor Rig, cloth/24. Front/profile estimates at Citizen scale:
    belt     y 1.034, half width .212, Z +.163 / -.161
    lower V  y 1.231, half width .211, Z +.175 / -.163
    clips    y 1.443, half width .281, Z +.202 / -.183
    collar   y 1.668, half width .121, Z +.117 / -.132
The cropped rear view shows two purple yoke plates flanking a central narrow
indigo channel. The magenta open vest, cross-wrapped blue shirt, and three
blue right-chest latches remain the main silhouette cues.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#242635'
SEAL='#32304a'
GRAPHITE='#49475f'
STEEL='#7e7c97'
SILVER='#aaaabf'
SILVER_EDGE='#d6d4df'
BLUE='#35548e'
BLUE_DARK='#293c70'
BLUE_EDGE='#6985bb'
PURPLE='#625489'
PURPLE_EDGE='#a091be'
PLUM='#87516f'
PLUM_DARK='#613f65'
PLUM_EDGE='#af7794'
ROWS=[(.998,.211,.155,.156),(1.079,.215,.162,.161),(1.152,.209,.166,.159),
      (1.242,.212,.173,.166),(1.335,.245,.191,.175),(1.416,.276,.198,.182),
      (1.494,.286,.200,.183),(1.557,.268,.171,.166),(1.617,.202,.139,.147),
      (1.668,.121,.112,.128)]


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
    sh = joints['sh']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)


def plate(K,A,surf,poly,color,edge,top,thick=.031,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def textile(K,A,part):
    K.solid([[body(i*math.tau/30,y,-.006) for i in range(30)] for y,*_ in ROWS],
            [BLUE_DARK],TORSO,'cloth',smooth=True)
    wrap=[(-.212,1.552),(-.121,1.596),(-.059,1.568),(.009,1.494),(.083,1.384),
          (.155,1.196),(.165,1.081),(.112,1.016),(-.133,1.016),(-.160,1.112),
          (-.147,1.286),(-.180,1.389)]
    plate(K,A,front,wrap,BLUE,BLUE_EDGE,.026,.038,mat='cloth')
    fold=[(.159,1.567),(.210,1.537),(.191,1.443),(.125,1.350),(.061,1.254),
          (-.014,1.150),(-.065,1.035),(-.152,1.042),(-.138,1.132),
          (-.049,1.291),(.046,1.439),(.099,1.542)]
    plate(K,A,front,fold,BLUE,BLUE_EDGE,.037,.036,mat='cloth')
    seam(K,front,[(.154,1.549),(.119,1.471),(.072,1.391),(.019,1.309),
                  (-.046,1.220),(-.102,1.119),(-.126,1.063)],
         .042,BLUE_DARK,radius=.008)
    seam(K,front,[(-.147,1.527),(-.093,1.499),(-.032,1.424),(.035,1.344)],
         .033,BLUE_EDGE,radius=.004)
    for i in range(4):
        y=1.090+i*.047
        seam(K,front,[(-.017,y+.004),(.036,y+.014),(.081,y+.023),(.119,y+.052)],
             .041,BLUE_DARK,radius=.0034)
    insert=[(-.043,1.605),(.064,1.605),(.080,1.563),(.057,1.427),(.028,1.379),
            (-.014,1.431),(-.043,1.546)]
    plate(K,A,front,insert,SEAL,BLUE_EDGE,.037,.040)
    plate(K,A,front,A.shrink(insert,.89),PURPLE,PURPLE_EDGE,.053,.028)
    seam(K,front,[(-.019,1.554),(.051,1.492)],.055,PURPLE_EDGE,radius=.0045)
    A.loft([(1.580,.133,.124,0,-.012),(1.622,.123,.116,0,-.014),
            (1.673,.109,.109,0,-.015),(1.696,.102,.102,0,-.016)],
           BLUE_DARK,TORSO,'cloth',p=.81,n=24)
    part('Cross-wrapped cobalt textile and center throat plate')


def vest(K,A,part):
    for s in (-1,1):
        def side(u,y,d=0):
            return body(s*u,y,d)
        waist=[(.52,1.109),(.93,1.091),(1.57,1.096),(2.20,1.110),
               (2.67,1.132),(2.80,1.187),(2.69,1.408),(2.08,1.493),
               (1.56,1.474),(1.11,1.436),(.64,1.383),(.52,1.251)]
        plate(K,A,side,waist,PLUM_DARK,PLUM_EDGE,.025,.031,mat='leather')
        hem=mirror([(.095,1.693),(.141,1.708),(.180,1.682),(.187,1.625),
                    (.211,1.607),(.263,1.558),(.286,1.500),(.273,1.414),
                    (.216,1.370),(.193,1.296),(.161,1.236),(.155,1.168),
                    (.165,1.118),(.151,1.045),(.102,1.066),(.103,1.144),
                    (.096,1.259),(.113,1.357),(.111,1.512),(.092,1.562)],s)
        plate(K,A,front,hem,SEAL,STEEL,.042,.048,mat='leather')
        plate(K,A,front,A.shrink(hem,.958),PLUM if s<0 else PLUM_DARK,
              PLUM_EDGE,.056,.031,mat='leather')
        hem_piping=[(.131,1.071),(.128,1.117),(.122,1.153),(.118,1.202),
                    (.118,1.242),(.124,1.285),(.132,1.333),(.134,1.381),
                    (.134,1.428),(.133,1.470),(.129,1.507),(.125,1.537),(.126,1.576)]
        seam(K,front,mirror(hem_piping,s),.066,PLUM_EDGE,radius=.0031)
        clasp=mirror([(.122,1.676),(.152,1.690),(.172,1.675),(.173,1.641),
                      (.158,1.617),(.127,1.627)],s)
        plate(K,A,front,clasp,BLUE,BLUE_EDGE,.077,.049)
        pad=mirror([(.173,1.586),(.232,1.602),(.253,1.590),(.259,1.547),
                    (.216,1.515),(.182,1.531)],s)
        plate(K,A,front,pad,BLUE_DARK,BLUE_EDGE,.063,.034)
        for x,y in ((.198,1.540),(.233,1.557)):
            screw(K,front,s*x,y,.067,.009)
    for i in range(3):
        y=1.467-i*.063
        bar=[(-.269,y),(-.230,y+.027),(-.163,y+.019),(-.125,y+.008),(-.097,y+.021),
             (-.079,y+.013),(-.080,y-.014),(-.112,y-.022),(-.154,y-.014),
             (-.224,y-.024)]
        plate(K,A,front,bar,PURPLE,PURPLE_EDGE,.070,.026)
        base=octagon(-.159,y,.027,.032,.008)
        stamp(K,A,front,base,BLUE_DARK,STEEL,.083,.032,refine=True)
        stamp(K,A,front,A.shrink(base,.74),BLUE,BLUE_EDGE,.091,.024,refine=True)
    part('Split plum vest and three inset blue latches')


def belt_and_rear(K,A,part):
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    for s in (-1,1):
        def waist(u,y,d=0):
            return body(s*u,y,d)
        for i in range(5):
            u=.58+i*.535
            tile=octagon(u,1.066,.258,.044,.022)
            plate(K,A,waist,tile,GRAPHITE if i%2 else BLUE_DARK,STEEL,.043,.040)
        yoke=mirror([(.054,1.612),(.123,1.639),(.206,1.606),(.254,1.555),
                     (.254,1.487),(.211,1.430),(.161,1.399),(.124,1.336),
                     (.096,1.319),(.064,1.360),(.079,1.444),(.050,1.504)],s)
        plate(K,A,back,yoke,PLUM_DARK,PLUM_EDGE,.034,.041,mat='leather')
        crown=mirror([(.075,1.590),(.127,1.621),(.190,1.598),(.222,1.547),
                      (.227,1.497),(.178,1.467),(.146,1.480),(.124,1.534)],s)
        plate(K,A,back,crown,PURPLE,PURPLE_EDGE,.048,.030)
        seam(K,back,mirror([(.112,1.432),(.148,1.378),(.139,1.297),(.129,1.181),
                           (.151,1.093)],s),.041,PLUM_EDGE,radius=.0037)
    for i,y in enumerate((1.584,1.517,1.449,1.381,1.316,1.247,1.179,1.109)):
        stamp(K,A,back,octagon(0,y,.059 if i<4 else .041,.027,.013),
              BLUE,BLUE_EDGE,.043,.033,refine=True)
    buckle=octagon(0,1.065,.107,.053,.016)
    plate(K,A,front,buckle,GRAPHITE,STEEL,.058,.043,mat='steel')
    plate(K,A,front,A.shrink(buckle,.881),SILVER,SILVER_EDGE,.071,.034,mat='steel')
    seam(K,front,[(-.037,1.103),(-.025,1.068),(.043,1.051),(.066,1.027)],
         .074,GRAPHITE,radius=.0048)
    part('Wide alloy belt and cropped dorsal yoke closure')


def fit_sleeve(K, side, j, color, stop=.78, roll=.007, mat='cloth', lower=None):
    """A continuous sleeve across the shoulder, elbow and existing glove cuff."""
    s = j['sx']
    sh, el, hand = j['sh'], j['el'], j['hand']
    axis = (hand-sh).normalized()
    forward = (Vector((0,0,1)) - axis*axis.z).normalized()
    outward = forward.cross(axis)*s
    sizes = [(-.37,.032),(-.28,.084),(-.13,.114),(.0,.121),(.20,.117),
             (.46,.108),(.72,.096),(.91,.093),(1.06,.097),(1.27,.100),
             (1.45,.113),(1.61,.120),(1.79,.124)]
    def surf(u,t,d=0):
        for a,b in zip(sizes,sizes[1:]):
            if t<=b[0]:
                k=(t-a[0])/(b[0]-a[0])
                break
        else:
            k=1
        radius=a[1]+(b[1]-a[1])*k
        folds = math.sin(34*t+2.2*math.sin(u)+.7*math.sin(3*u))
        amount=roll*(math.exp(-((t-.89)/.23)**2)+.78*math.exp(-((t-1.53)/.18)**2))
        c=sh.lerp(el,t) if t<=1 else el.lerp(hand,t-1)
        return c+(radius+d+amount*folds)*(forward*math.cos(u)+outward*math.sin(u))
    n=24
    times=[-.37+(1+stop+.37)*i/30 for i in range(31)]
    positions=[surf(i*math.tau/n,t) for t in times for i in range(n)]
    faces=[list(range(n-1,-1,-1))]
    for k in range(len(times)-1):
        for i in range(n):
            base=k*n
            j=(i+1)%n
            faces.append((base+i,base+j,base+n+j,base+n+i))
    faces.append(list(range(len(positions)-n,len(positions))))
    weights=[]
    for t in times:
        w=max(0,min(1,(t-.82)/.35))
        w=w*w*(3-2*w)
        weights.extend([{'arm'+side:1-w,'elbow'+side:w}]*n)
    colors = [color]
    for t in times[:-1]:
        colors.extend([lower if lower is not None and t>=1 else color]*n)
    colors.append(lower or color)
    K.R.closed_solid(positions,faces,colors,mat,weights,True)
    return surf


def sleeves(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    top=arm_surface(sh,el,s,.112,.086)
    low=arm_surface(el,hand,s,.093,.110)
    shoulder_fit(K,side,j,BLUE_DARK,'cloth')
    fit_sleeve(K,side,j,BLUE_DARK,stop=.63,roll=.004)
    cap=[(-.96,.024),(-.60,-.201),(.003,-.301),(.71,-.321),(1.28,-.301),
         (1.89,-.238),(2.37,-.127),(2.66,.072),(2.48,.289),(2.05,.369),
         (1.50,.395),(.91,.374),(.35,.391),(-.30,.283),(-.71,.204)]
    plate(K,A,top,cap,SEAL,STEEL,.043,.044,arm)
    plate(K,A,top,A.shrink(cap,.938),PURPLE,PURPLE_EDGE,.056,.032,arm)
    seam(K,top,[(.41,-.221),(.67,-.133),(.73,.055),(.83,.233),(.95,.323)],
         .061,SEAL,arm,.0043)
    if s < 0:
        piece=octagon(1.00,.512,.99,.244,.120)
        plate(K,A,top,piece,BLUE,BLUE_EDGE,.036,.037,arm)
        plate(K,A,top,A.shrink(piece,.892),PURPLE,PURPLE_EDGE,.049,.029,arm)
    else:
        K.band(sh.lerp(el,.686),el-sh,.108,.108,.042,BLUE,
               arm,'steel',segments=16,bevel=.004,edge=BLUE_EDGE)
    part(('Right lilac' if s<0 else 'Left blue')+' layered shoulder')

    if s<0:
        guard=[(-.88,.303),(-.51,.262),(.011,.184),(.54,.168),(1.17,.123),
               (1.79,.185),(2.36,.375),(2.45,.549),(2.25,.692),(1.82,.824),
               (1.20,.863),(.62,.861),(.093,.804),(-.48,.687)]
        plate(K,A,low,guard,BLUE_DARK,BLUE_EDGE,.039,.041,elbow)
        plate(K,A,low,A.shrink(guard,.91),PURPLE,PURPLE_EDGE,.053,.028,elbow)
        seam(K,low,[(.74,.311),(.97,.397),(1.06,.515),(1.13,.676),(1.21,.791)],
             .056,BLUE_EDGE,elbow,.004)
    else:
        for i in range(4):
            t=.232+i*.148
            poly=octagon(.91,t,1.09,.096,.031)
            plate(K,A,low,poly,BLUE_DARK,BLUE_EDGE,.036-.002*i,.032,elbow)
            plate(K,A,low,A.shrink(poly,.82),PURPLE,PURPLE_EDGE,.045-.002*i,.024,elbow)
            stamp(K,A,low,octagon(.91,t,.241,.068,.026),BLUE,BLUE_EDGE,
                  .054-.002*i,.020,elbow)
    K.band(el.lerp(hand,.115),hand-el,.105,.105,.030,SEAL,elbow,
           'rubber',segments=16,bevel=.003,edge=STEEL)
    part(('Right broad' if s<0 else 'Left segmented')+' bracer')


def model(K,A,shell,part,w):
    textile(K,A,part)
    vest(K,A,part)
    belt_and_rear(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)
