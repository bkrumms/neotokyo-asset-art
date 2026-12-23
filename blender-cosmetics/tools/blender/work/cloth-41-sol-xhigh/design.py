"""Gilded Wing Mail, cloth/41. Game fit estimated from front and profile:
    buckle y 1.028 / half width .218 / front .161 rear .165
    webbing y 1.240 / half width .209 / front .176 rear .164
    chest y 1.458 / half width .287 / front .204 rear .179
    wing collar y 1.662 / half width .127 / front .115 rear .134
The rear is inferred because the two side panels repeat. The wing shoulders
and bronze rib webbing continue into a waist clasp. The source's bright blue
center remains broad between the sweeping gold collar panels.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#242630'
SEAL='#34343f'
GRAPHITE='#504653'
STEEL='#8492a0'
PALE='#a6bedb'
PALE_EDGE='#c7d9e8'
BLUE='#466890'
BLUE_EDGE='#7898bd'
PLUM='#654653'
PLUM_EDGE='#a17a83'
GOLD='#a59760'
GOLD_EDGE='#d4c38a'
BRONZE='#926c51'
BRONZE_EDGE='#b89270'
ROWS=[(.991,.212,.155,.158),(1.080,.216,.164,.163),(1.154,.207,.168,.162),
      (1.246,.207,.175,.168),(1.330,.240,.183,.174),(1.416,.274,.199,.182),
      (1.491,.288,.201,.181),(1.549,.271,.171,.163),(1.613,.201,.137,.150),
      (1.665,.120,.111,.128)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.030,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def recess(K,A,surf,outline,surface_depth,bone):
    """Form a bronze lip and inset a pale floor beneath it."""
    inner=A.shrink(outline,.80)
    sections=[(outline,surface_depth-.018),(outline,surface_depth+.012),
              (inner,surface_depth+.012),(inner,surface_depth+.005)]
    n=len(outline)
    verts=[surf(x,y,depth) for ring,depth in sections for x,y in ring]
    faces=[list(range(n-1,-1,-1))]
    colors=[BRONZE]
    for index, color in enumerate((BRONZE,BRONZE_EDGE,GRAPHITE)):
        a,b=index*n,(index+1)*n
        for i in range(n):
            j=(i+1)%n
            faces.append((a+i,a+j,b+j,b+i))
        colors.extend([color]*n)
    faces.append(list(range(3*n,4*n)))
    colors.append(PALE)
    K.R.closed_solid(verts,faces,colors,'steel',bone,False)


def cuirass(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.006) for i in range(28)] for y,*_ in ROWS],
            [BLUE],TORSO,'cloth',smooth=True)
    shield=[(-.133,1.609),(-.072,1.632),(0,1.600),(.078,1.631),(.136,1.609),
            (.202,1.574),(.243,1.519),(.247,1.442),(.183,1.381),(.141,1.334),
            (.108,1.210),(.101,1.096),(.068,1.051),(0,1.073),(-.069,1.051),
            (-.103,1.094),(-.109,1.216),(-.141,1.337),(-.184,1.380),(-.250,1.442),
            (-.248,1.516),(-.205,1.575)]
    plate(K,A,front,shield,GRAPHITE,STEEL,.024,.043)
    plate(K,A,front,A.shrink(shield,.95),PALE,PALE_EDGE,.041,.031,mat='cloth')
    seam(K,front,[(0,1.594),(0,1.507),(.002,1.424),(0,1.319),(0,1.086)],
         .044,BLUE_EDGE,radius=.0028)
    neckline=[(-.087,1.628),(0,1.596),(.087,1.628),(.080,1.609),
              (0,1.572),(-.080,1.609)]
    plate(K,A,front,neckline,BRONZE,BRONZE_EDGE,.055,.042,mat='gold')
    for direction in (-1,1):
        branch=mirror([(.028,1.588),(.041,1.564),(.050,1.531),(.068,1.512)],direction)
        seam(K,front,branch,.047,BLUE_EDGE,radius=.0022)
        stamp(K,A,front,octagon(direction*.068,1.512,.005,.006,.002),
              BLUE_EDGE,PALE_EDGE,.049,.013,refine=True)
    for s in (-1,1):
        collar=mirror([(.025,1.596),(.076,1.630),(.116,1.698),(.142,1.726),(.160,1.698),
                       (.146,1.652),(.161,1.609),(.212,1.567),(.232,1.509),(.193,1.463),
                       (.156,1.486),(.122,1.542),(.073,1.573)],s)
        plate(K,A,front,collar,BRONZE,BRONZE_EDGE,.044,.040,mat='gold')
        plate(K,A,front,A.shrink(collar,.927),GOLD,GOLD_EDGE,.060,.030,mat='gold')
        seam(K,front,mirror([(.109,1.609),(.142,1.579),(.157,1.546),(.183,1.514)],s),
             .065,BRONZE,radius=.003)
        rail=mirror([(.138,1.413),(.181,1.426),(.203,1.398),(.157,1.355),
                     (.136,1.267),(.126,1.153),(.107,1.098),(.084,1.116),
                     (.098,1.234),(.105,1.336)],s)
        plate(K,A,front,rail,GOLD,GOLD_EDGE,.056,.035,mat='gold')
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for i,y in enumerate((1.166,1.252,1.344)):
            web=[(.66,y+.012),(1.31,y+.056),(1.87,y+.069),(2.49,y+.047),
                 (2.68,y+.021),(2.63,y-.041),(2.00,y-.019),(1.36,y-.027),
                 (.72,y-.053)]
            plate(K,A,flank,web,PLUM,PLUM_EDGE,.022,.027,mat='leather')
            keeper=octagon(.870,y+.005,.085,.037,.016)
            stamp(K,A,flank,keeper,BRONZE,BRONZE_EDGE,.033,.024,mat='gold')
        hip=mirror([(.090,1.100),(.156,1.143),(.223,1.127),(.233,1.081),(.212,1.014),
                    (.175,.989),(.123,1.025),(.104,1.063)],s)
        plate(K,A,front,hip,BRONZE,BRONZE_EDGE,.038,.047,mat='gold')
        plate(K,A,front,A.shrink(hip,.93),GOLD,GOLD_EDGE,.056,.033,mat='gold')
        screw(K,front,s*.156,1.076,.059,.012)
    clasp=[(-.115,1.052),(-.064,1.024),(0,1.049),(.065,1.025),(.115,1.053),
           (.120,1.027),(.069,.997),(0,1.020),(-.069,.997),(-.119,1.027)]
    plate(K,A,front,clasp,BRONZE,BRONZE_EDGE,.063,.035,mat='gold')
    A.loft([(1.585,.128,.117,0,-.011),(1.633,.121,.118,0,-.013),
            (1.675,.111,.110,0,-.015),(1.695,.103,.104,0,-.015)],
           PLUM,TORSO,'cloth',p=.84,n=24)
    part('Pale chest panel with gold wings and plum side stays')


def rear(K,A,part):
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    for s in (-1,1):
        beam=mirror([(.019,1.607),(.083,1.639),(.151,1.612),(.223,1.557),
                     (.232,1.474),(.187,1.417),(.135,1.381),(.098,1.312),
                     (.082,1.219),(.052,1.178),(.030,1.242),(.050,1.369),
                     (.081,1.473),(.032,1.551)],s)
        plate(K,A,back,beam,BRONZE,BRONZE_EDGE,.031,.036,mat='gold')
        plate(K,A,back,A.shrink(beam,.91),GOLD,GOLD_EDGE,.045,.024,mat='gold')
        seam(K,back,mirror([(.072,1.594),(.124,1.561),(.166,1.514),
                            (.145,1.457),(.101,1.409)],s),.050,BRONZE,radius=.003)
    for y,w in ((1.558,.053),(1.483,.058),(1.411,.050),(1.336,.046),
                (1.261,.041),(1.186,.039),(1.111,.034),(1.056,.042)):
        stamp(K,A,back,octagon(0,y,w,.025,.011),PLUM,PLUM_EDGE,.038,.032)
    part('Inferred rear wing stays and spine lacing')


def fit_sleeve(K, side, j, color, stop=.78, roll=.007, mat='cloth'):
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
    K.R.closed_solid(positions,faces,[color]*len(faces),mat,weights,True)
    return surf


def arms(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.114,.084)
    low=arm_surface(el,hand,s,.093,.108)
    shoulder_fit(K,side,j,PALE,'cloth')
    fitted=fit_sleeve(K,side,j,PALE,stop=.66,roll=.0035)
    group=3 if s>0 else 2
    for i in reversed(range(group)):
        t=.03+i*.217
        wing=[(-.90,t+.076),(-.58,t-.144),(-.08,t-.258),(.68,t-.275),
              (1.37,t-.262),(2.04,t-.187),(2.53,t+.004),(2.61,t+.172),
              (2.25,t+.258),(1.62,t+.298),(1.17,t+.337),(.67,t+.301),(.12,t+.245),(-.63,t+.210)]
        body_color=GOLD if s<0 else BRONZE
        edge=GOLD_EDGE if s<0 else BRONZE_EDGE
        plate(K,A,up,wing,SEAL,STEEL,.036-.005*i,.039,arm)
        plate(K,A,up,A.shrink(wing,.925),body_color,edge,.050-.005*i,.027,arm,'gold')
        if s>0:
            inset=octagon(.82,t+.166,.296,.072,.041)
            recess(K,A,up,inset,.050-.005*i,arm)
    part(('Right gold' if s<0 else 'Left bronze')+' shoulder wing')

    cuffs=[(-.89,.379),(-.52,.235),(.018,.187),(.58,.171),(1.21,.061),
           (1.68,.090),(2.24,.244),(2.55,.449),(2.35,.651),(1.97,.790),
           (1.27,.873),(.67,.876),(.05,.801),(-.51,.686)]
    plate(K,A,low,cuffs,GRAPHITE,STEEL,.038,.042,elbow)
    plate(K,A,low,A.shrink(cuffs,.91),GOLD,GOLD_EDGE,.053,.027,elbow,'gold')
    inlay=[(.64,.271),(1.14,.157),(1.52,.174),(1.87,.338),(1.87,.503),
           (1.65,.700),(1.24,.810),(.96,.815),(.66,.684),(.84,.491)]
    plate(K,A,low,inlay,BRONZE,BRONZE_EDGE,.059,.023,elbow,'gold')
    seam(K,low,[(1.25,.229),(1.46,.338),(1.46,.511),(1.29,.668),(1.14,.742)],
         .063,GOLD_EDGE,elbow,.004)
    K.solid([[fitted(i*math.tau/24,t,depth) for i in range(24)]
             for t,depth in ((1.185,.003),(1.210,.008),(1.284,.008),(1.311,.003))],
            [PLUM_EDGE,PLUM,PLUM_EDGE],elbow,'rubber',smooth=True)
    part(('Left' if s>0 else 'Right')+' gold bracer and plum elbow wrap')


def model(K,A,shell,part,w):
    cuirass(K,A,part)
    rear(K,A,part)
    for side,j in A.JOINTS.items():
        arms(K,A,part,side,j)
