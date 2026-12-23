"""Silver Titan Plate, cloth/34. The sheet includes the armature's rear and
profile. The front and side trace give the following fitted sections.
    waist    y 1.017 half width .216, Z +.162 / -.159
    ribs     y 1.260 half width .217, Z +.181 / -.169
    slits    y 1.467 half width .288, Z +.210 / -.187
    collar   y 1.658 half width .128, Z +.117 / -.135
Two silver jaws flank a violet sternum and narrow cyan ports. The rear
closes with a tall violet spine and paired louvered housings, with exposed
left/right connectors ending at Citizen hip guards.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#242930'
SEAL='#353a3c'
GRAPHITE='#595764'
STEEL='#73717d'
SILVER='#a4a1af'
EDGE='#c1bfca'
VIOLET='#786b84'
VIOLET_EDGE='#a190aa'
CYAN='#a6d9e0'
CYAN_DARK='#5a9ba9'
COPPER='#a77b67'
BLUE='#56759c'
ROWS=[(.994,.210,.154,.156),(1.078,.220,.166,.160),(1.164,.212,.170,.163),
      (1.249,.218,.180,.169),(1.332,.248,.190,.179),(1.416,.278,.207,.188),
      (1.489,.288,.202,.190),(1.551,.273,.175,.169),(1.615,.212,.144,.149),
      (1.669,.118,.109,.126)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.031,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def casing(K,A,part):
    K.solid([[body(i*math.tau/30,y,-.005) for i in range(30)] for y,*_ in ROWS],
            [SEAL],TORSO,'rubber',smooth=True)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for i,(y,w) in enumerate(((1.180,.061),(1.280,.081),(1.395,.088))):
            segment=[(.53,y+w),(.95,y+w+.015),(1.66,y+w+.014),(2.33,y+w),(2.64,y+w-.034),
                     (2.64,y-w+.024),(2.15,y-w+.008),(1.49,y-w-.001),
                     (.90,y-w+.019),(.52,y-w+.032)]
            plate(K,A,flank,segment,GRAPHITE if i%2 else STEEL,EDGE,.028+i*.004,.038)
        hip=mirror([(.087,1.117),(.158,1.128),(.220,1.099),(.232,1.052),
                    (.214,1.006),(.164,.990),(.113,1.024),(.078,1.052)],s)
        plate(K,A,front,hip,GRAPHITE,STEEL,.041,.041)
        plate(K,A,front,A.shrink(hip,.92),VIOLET,VIOLET_EDGE,.053,.031)
        side=mirror([(.106,1.426),(.183,1.452),(.250,1.408),(.258,1.367),
                     (.221,1.289),(.179,1.249),(.139,1.272),(.105,1.317)],s)
        plate(K,A,front,side,GRAPHITE,STEEL,.043,.045)
        plate(K,A,front,A.shrink(side,.87),SILVER,EDGE,.057,.029)
    for i,(y,w,h) in enumerate(((1.588,.083,.059),(1.481,.089,.055),(1.376,.080,.050),
                                (1.275,.074,.048),(1.176,.065,.047),(1.087,.059,.039))):
        form=[(-w,y+h*.43),(-w*.72,y+h),(w*.72,y+h),(w,y+h*.43),
              (w*.78,y-h*.71),(w*.54,y-h),(-w*.54,y-h),(-w*.78,y-h*.71)]
        plate(K,A,front,form,SEAL,STEEL,.057-i*.003,.045)
        plate(K,A,front,A.shrink(form,.938),VIOLET,VIOLET_EDGE,.071-i*.003,.033)
        if i<3:
            accent=[(-w*.13,y+h*.79),(w*.18,y+h*.78),(w*.24,y-h*.70),(-w*.09,y-h*.71)]
            stamp(K,A,front,accent,VIOLET_EDGE,EDGE,.077-i*.003,.015,refine=True)
    part('Articulated violet sternum and silver flank armor')

    for s in (-1,1):
        jaw=mirror([(.107,1.682),(.167,1.640),(.237,1.597),(.273,1.544),
                    (.284,1.473),(.249,1.422),(.188,1.400),(.129,1.392),
                    (.095,1.441),(.074,1.498),(.092,1.551),(.104,1.607)],s)
        plate(K,A,front,jaw,SEAL,STEEL,.046,.043)
        plate(K,A,front,A.shrink(jaw,.941),SILVER,EDGE,.061,.035)
        rail=mirror([(.110,1.687),(.147,1.679),(.146,1.632),(.155,1.596),(.128,1.555),
                     (.094,1.529),(.050,1.531),(.071,1.564),(.104,1.599)],s)
        plate(K,A,front,rail,STEEL,EDGE,.067,.037)
        slot=mirror([(.090,1.510),(.166,1.553),(.186,1.544),(.181,1.512),
                     (.117,1.477),(.094,1.482)],s)
        plate(K,A,front,slot,SEAL,STEEL,.071,.020)
        plate(K,A,front,A.shrink(slot,.73),CYAN_DARK,CYAN,.077,.021,mat='glass')
        vent=mirror([(.165,1.411),(.222,1.441),(.240,1.425),(.232,1.376),
                     (.183,1.351),(.163,1.369)],s)
        stamp(K,A,front,vent,SEAL,STEEL,.068,.021,mat='steel',refine=True)
        for y in (1.378,1.396,1.415):
            seam(K,front,mirror([(.174,y),(.225,y+.012)],s),
                 .072,VIOLET_EDGE,radius=.0039)
        screw(K,front,s*.236,1.497,.065,.009)
    A.loft([(1.585,.130,.122,0,-.010),(1.626,.127,.119,0,-.013),
            (1.671,.111,.113,0,-.016),(1.702,.106,.104,0,-.016)],
           SEAL,TORSO,'rubber',p=.82,n=24)
    part('High silver jaws, cyan slits and recessed lower vents')


def dorsal(K,A,part):
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    for s in (-1,1):
        tile=mirror([(.072,1.626),(.142,1.648),(.214,1.609),(.251,1.554),
                     (.253,1.496),(.217,1.432),(.167,1.401),(.128,1.405),
                     (.086,1.444),(.068,1.505)],s)
        plate(K,A,back,tile,GRAPHITE,STEEL,.033,.041)
        plate(K,A,back,A.shrink(tile,.93),SILVER,EDGE,.050,.028)
        box=mirror([(.114,1.432),(.190,1.474),(.234,1.427),(.230,1.360),
                    (.198,1.320),(.154,1.301),(.114,1.313),(.103,1.371)],s)
        plate(K,A,back,box,GRAPHITE,STEEL,.050,.037)
        for i in range(4):
            y=1.355+i*.021
            seam(K,back,mirror([(.127,y),(.192,y+.022),(.214,y+.028)],s),
                 .054,VIOLET_EDGE,radius=.0044)
        for i,c in enumerate((COPPER,BLUE,STEEL)):
            xs=s*(.091+i*.021)
            K.sweep([back(xs,1.307,.036),back(xs+s*.019,1.243,.025),
                     back(xs-s*.009,1.160,.023),back(xs-s*.020,1.113,.025)],
                    .009,c,TORSO,'steel',segments=7)
    spine=[(-.062,1.656),(.062,1.656),(.081,1.598),(.084,1.455),(.069,1.380),
           (.061,1.249),(.051,1.170),(-.051,1.170),(-.061,1.249),
           (-.069,1.380),(-.084,1.455),(-.081,1.598)]
    plate(K,A,back,spine,GRAPHITE,STEEL,.039,.045)
    for i,(y,w,h) in enumerate(((1.606,.048,.034),(1.534,.058,.035),(1.455,.061,.040),
                                (1.373,.054,.037),(1.291,.048,.036),(1.206,.042,.033),
                                (1.125,.041,.032),(1.056,.047,.028))):
        stamp(K,A,back,octagon(0,y,w,h,.012),VIOLET,VIOLET_EDGE,.053,.029,refine=True)
    part('Rear louvered housings, exposed connectors and violet spine')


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


def arms(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.114,.086)
    fore=arm_surface(el,hand,s,.092,.108)
    shoulder_fit(K,side,j,SEAL,'rubber')
    fit_sleeve(K,side,j,SEAL,stop=.68,roll=.0025,mat='rubber')
    crest=[(-.84,.020),(-.48,-.179),(.08,-.279),(.66,-.285),(1.26,-.267),
           (1.82,-.207),(2.37,-.102),(2.64,.120),(2.45,.293),(1.99,.384),
           (1.35,.411),(.80,.385),(.18,.341),(-.43,.242)]
    plate(K,A,up,crest,GRAPHITE,STEEL,.043,.042,arm)
    plate(K,A,up,A.shrink(crest,.926),SILVER,EDGE,.055,.030,arm)
    for i,(t,w) in enumerate(((.441,.83),(.674,.69))):
        row=octagon(1.07,t,w,.150,.092)
        plate(K,A,up,row,GRAPHITE,STEEL,.027-.004*i,.034,arm)
        plate(K,A,up,A.shrink(row,.90),VIOLET if i==0 else SILVER,
              VIOLET_EDGE if i==0 else EDGE,.041-.005*i,.024,arm)
    for u in (.18,.75,1.31,1.88):
        a=up(u,-.197,.041)
        K.rod(a,a+Vector((s*.008,.029,-.006)),.015,.013,VIOLET,arm,'steel',
              segments=8,bevel=.002,edge=VIOLET_EDGE)
    part(('Left' if s>0 else 'Right')+' stepped Titan shoulder shell')

    axis=Vector((s,0,0))
    pin=el+axis*.076
    K.rod(pin-axis*.019,pin+axis*.032,.050,.045,GRAPHITE,elbow,'steel',
          segments=15,bevel=.004,edge=STEEL)
    K.rod(pin+axis*.030,pin+axis*.036,.029,.025,SEAL,elbow,'steel',
          segments=12,bevel=.002,edge=SILVER)
    guard=[(-.86,.327),(-.52,.257),(.05,.192),(.71,.169),(1.32,.122),
           (1.97,.186),(2.44,.362),(2.52,.586),(2.27,.748),(1.89,.830),
           (1.18,.878),(.55,.840),(-.07,.792),(-.53,.681)]
    plate(K,A,fore,guard,GRAPHITE,STEEL,.043,.043,elbow)
    plate(K,A,fore,A.shrink(guard,.931),SILVER,EDGE,.056,.027,elbow)
    insert=[(.49,.391),(.72,.287),(1.23,.252),(1.65,.278),(1.92,.416),
            (1.74,.662),(1.41,.756),(.94,.776),(.63,.702),(.76,.507)]
    plate(K,A,fore,insert,VIOLET,VIOLET_EDGE,.065,.022,elbow)
    for u,t in ((.28,.471),(.49,.733),(1.94,.601)):
        screw(K,fore,u,t,.059,.0075,elbow)
    part(('Left' if s>0 else 'Right')+' fitted Titan forearm shell')


def model(K,A,shell,part,w):
    casing(K,A,part)
    dorsal(K,A,part)
    for side,j in A.JOINTS.items():
        arms(K,A,part,side,j)
