"""Citadel Mech Frame, cloth/37. Front, profile and plan approximate game fit:
    waist pucks    y 1.036 width .217, Z +.169 / -.164
    wine ceramic   y 1.249 width .221, Z +.182 / -.173
    vented chest   y 1.483 width .293, Z +.218 / -.192
    squared collar y 1.658 width .126, Z +.117 / -.134
The armature uses a taller pauldron lip over a full shoulder bearing.
The profile and plan show the shell's depth but no full rear. Split service
doors close the back. The angular silver shoulders, gold grilles on the
cobalt chest, and long external blue conduit define the torso shape.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#20222c'
SEAL='#2e313e'
GRAPHITE='#484c5d'
STEEL='#707b92'
SILVER='#a2a8ba'
SILVER_EDGE='#c7c9d2'
BLUE='#344886'
BLUE_DARK='#273667'
BLUE_EDGE='#6577b3'
WINE='#633451'
WINE_EDGE='#945974'
GOLD='#ad8955'
GOLD_EDGE='#d8b580'
ROWS=[(.995,.215,.155,.157),(1.084,.220,.167,.162),(1.154,.215,.171,.163),
      (1.251,.215,.178,.177),(1.333,.242,.191,.178),(1.413,.281,.210,.189),
      (1.495,.292,.212,.191),(1.552,.287,.184,.175),(1.613,.211,.147,.150),
      (1.667,.120,.111,.123)]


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
    K.ball(sh,(.119,.126,.121),color,'arm'+side,mat,segments=18,rings=12)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def plate(K,A,surf,poly,color,edge,top,thick=.028,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def frame(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.007) for i in range(28)] for y,*_ in ROWS],
            [SEAL],TORSO,'rubber',smooth=True)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(u*s,y,d)
        high=[(.28,1.405),(.95,1.431),(1.55,1.442),(2.22,1.426),(2.91,1.397),
              (2.91,1.327),(2.18,1.297),(1.55,1.296),(.89,1.317),(.30,1.328)]
        plate(K,A,flank,high,WINE,WINE_EDGE,.041,.043)
        low=[(.30,1.328),(.89,1.317),(1.51,1.307),(2.19,1.309),(2.91,1.325),
             (2.91,1.135),(2.30,1.117),(1.57,1.101),(.86,1.116),(.29,1.130)]
        plate(K,A,flank,low,WINE,WINE_EDGE,.033,.041)
        for u in (.54,1.23,2.12):
            seam(K,flank,[(u,1.152),(u+.09,1.204),(u+.10,1.284),(u+.13,1.310)],
                 .036,'#482739',radius=.0031)
        hip=mirror([(.082,1.143),(.148,1.159),(.215,1.135),(.235,1.079),(.221,1.006),
                    (.195,.982),(.119,.999),(.077,1.031)],s)
        plate(K,A,front,hip,SEAL,STEEL,.044,.051)
        plate(K,A,front,A.shrink(hip,.92),SILVER,SILVER_EDGE,.061,.039)
        latch=octagon(s*.153,1.090,.049,.038,.012)
        stamp(K,A,front,latch,GOLD,GOLD_EDGE,.086,.034,mat='gold',refine=True)
        screw(K,front,s*.203,1.063,.066,.0075)
    plate(K,A,front,octagon(0,1.067,.056,.071,.014),SILVER,SILVER_EDGE,.062,.040)
    stamp(K,A,front,octagon(0,1.091,.028,.025,.008),WINE,WINE_EDGE,.071,.028)
    A.loft([(1.570,.135,.121,0,-.013),(1.606,.128,.124,0,-.015),
            (1.671,.116,.110,0,-.016),(1.702,.105,.103,0,-.017)],
           INK,TORSO,'rubber',p=.68,n=24)
    guard=[(-.134,1.639),(-.079,1.628),(.079,1.628),(.134,1.639),(.122,1.593),
           (.080,1.541),(-.080,1.541),(-.122,1.593)]
    plate(K,A,front,guard,GOLD,GOLD_EDGE,.078,.048,mat='gold')
    for y,w in ((1.565,.075),(1.591,.089),(1.617,.094)):
        stamp(K,A,front,octagon(0,y,w,.007,.005),GRAPHITE,GOLD_EDGE,
              .093,.027,mat='steel',refine=True)
    part('Ceramic waist frame and tiered gold collar')


def reactor(K,A,part):
    breast=[(-.250,1.590),(-.141,1.627),(-.082,1.617),(-.064,1.566),(.060,1.566),
            (.087,1.612),(.152,1.618),(.256,1.583),(.297,1.533),(.309,1.455),
            (.289,1.394),(.246,1.365),(.114,1.385),(.045,1.405),(-.045,1.405),
            (-.114,1.385),(-.245,1.367),(-.291,1.404),(-.302,1.477),(-.290,1.554)]
    plate(K,A,front,breast,SEAL,STEEL,.042,.054)
    plate(K,A,front,A.shrink(breast,.952),BLUE,BLUE_EDGE,.057,.037)
    for s in (-1,1):
        scoop=mirror([(.090,1.520),(.238,1.551),(.263,1.532),(.268,1.453),
                      (.239,1.423),(.094,1.443)],s)
        plate(K,A,front,scoop,BLUE_DARK,BLUE_EDGE,.065,.039)
        plate(K,A,front,A.shrink(scoop,.91),GOLD,GOLD_EDGE,.077,.030,mat='gold')
        plate(K,A,front,A.shrink(scoop,.73),SEAL,GRAPHITE,.082,.023,mat='steel')
        for i in range(3):
            y=1.458+i*.024
            vent=mirror([(.125,y),(.228,y+.009),(.237,y+.016),(.226,y+.020),
                         (.129,y+.011)],s)
            stamp(K,A,front,vent,GOLD,GOLD_EDGE,.097,.027,mat='gold',refine=True)
        seam(K,front,mirror([(.134,1.583),(.180,1.593),(.239,1.563),(.267,1.532)],s),
             .061,BLUE_DARK,radius=.0031)
    trunk=[(-.097,1.530),(.097,1.530),(.102,1.471),(.074,1.403),(.067,1.245),
           (.050,1.142),(-.050,1.142),(-.071,1.240),(-.075,1.403),(-.105,1.476)]
    plate(K,A,front,trunk,BLUE_DARK,STEEL,.101,.077)
    plate(K,A,front,A.shrink(trunk,.92),BLUE,BLUE_EDGE,.116,.039)
    for y,w,h in ((1.379,.050,.053),(1.251,.042,.054)):
        recess=octagon(0,y,w,h,.011)
        stamp(K,A,front,recess,SEAL,BLUE_EDGE,.121,.024)
        cap=[(-w+.006,y-h+.010),(w-.006,y-h+.010),(w-.012,y-h+.033),
             (-w+.015,y-h+.033)]
        stamp(K,A,front,cap,BLUE_DARK,BLUE_EDGE,.127,.020)
    for x in (-.058,.057):
        screw(K,front,x,1.487,.120,.008)
    part('Cobalt chest, twin louvered vents and recessed central conduit')


def rear(K,A,part):
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    plate_outline=[(-.111,1.634),(.111,1.634),(.196,1.606),(.260,1.551),(.276,1.467),
                   (.248,1.404),(.194,1.367),(.101,1.369),(.057,1.350),
                   (-.056,1.350),(-.102,1.369),(-.193,1.369),(-.246,1.404),
                   (-.275,1.465),(-.258,1.553),(-.195,1.608)]
    plate(K,A,back,plate_outline,BLUE_DARK,BLUE_EDGE,.042,.046)
    for s in (-1,1):
        door=mirror([(.079,1.607),(.182,1.594),(.218,1.553),(.220,1.466),
                     (.179,1.407),(.081,1.421),(.051,1.458),(.053,1.571)],s)
        plate(K,A,back,door,SILVER,SILVER_EDGE,.065,.042,mat='steel')
        plate(K,A,back,A.shrink(door,.72),GRAPHITE,STEEL,.074,.031,mat='steel')
        seam(K,back,mirror([(.087,1.549),(.151,1.553),(.191,1.520)],s),
             .080,INK,radius=.004)
        for y in (1.458,1.492):
            seam(K,back,[(s*.095,y),(s*.167,y+.003)],.080,GOLD,radius=.0041)
        screw(K,back,s*.168,1.575,.070,.008)
    for i,y in enumerate((1.560,1.479,1.398,1.311,1.232,1.154,1.081)):
        stamp(K,A,back,octagon(0,y,.044,.034,.014),GRAPHITE,STEEL,.047,.034,mat='steel')
    part('Inferred paired dorsal service doors and central rail')


def arms(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.115,.088)
    low=arm_surface(el,hand,s,.092,.111)
    shoulder_fit(K,side,j,SEAL,'rubber')
    K.sweep([sh,sh.lerp(el,.46),el],[.109,.099,.086],SEAL,arm,'rubber',segments=16)
    K.sweep([el.lerp(hand,-.064),el.lerp(hand,.36),el.lerp(hand,.70)],
            [.093,.105,.113],SEAL,elbow,'rubber',segments=16)

    shoulder_rows=[(1.417,.389,.100,-.020,.083),(1.466,.405,.127,-.016,.119),
                   (1.531,.434,.143,-.021,.139),(1.630,.419,.151,-.016,.136),
                   (1.668,.413,.144,-.014,.123),(1.684,.420,.129,-.014,.113)]
    rings=[]
    for y,x,wx,z,wz in shoulder_rows:
        rings.append([(s*(x+wx*a),y,z+wz*b) for a,b in
                      [(-.69,-1),(.66,-1),(1,-.70),(1,.66),(.66,1),(-.69,1),(-1,.68),(-1,-.70)]])
    K.solid(rings,[GRAPHITE,SILVER,STEEL],arm,'steel')

    def shoulder_front(x,y,d):
        for a,b in zip(shoulder_rows,shoulder_rows[1:]):
            if y <= b[0]:
                fraction=(y-a[0])/(b[0]-a[0])
                near,far=a[3]+a[4],b[3]+b[4]
                return Vector((s*x,y,near+(far-near)*fraction+d))
        return Vector((s*x,y,shoulder_rows[-1][3]+shoulder_rows[-1][4]+d))

    inset=[(.352,1.592),(.475,1.596),(.507,1.576),(.500,1.526),
           (.474,1.487),(.412,1.472),(.365,1.485),(.340,1.523)]
    plate(K,A,shoulder_front,inset,STEEL,GRAPHITE,.012,.033,arm,'steel')
    plate(K,A,shoulder_front,A.shrink(inset,.875),SILVER,SILVER_EDGE,.016,.022,arm,'steel')
    flank=A.plane((s*.548,1.527,-.017),(0,0,s),(0,1,0),(s,0,0))
    wing=[(-.093,.067),(.090,.075),(.113,.049),(.092,-.034),(.026,-.086),
          (-.062,-.077),(-.108,-.020)]
    stamp(K,A,flank,wing,GRAPHITE,STEEL,.002,.049,arm,'steel')
    stamp(K,A,flank,A.shrink(wing,.911),SILVER,SILVER_EDGE,.013,.027,arm,'steel')
    seam(K,flank,[(-.078,.035),(-.027,.034),(.006,.055),(.064,.057)],
         .016,GRAPHITE,arm,.004)
    screw(K,flank,.025,-.055,.015,.010,arm)
    upper=[(-.79,.376),(-.39,.322),(.18,.351),(.80,.365),(1.44,.313),
           (2.16,.345),(2.44,.523),(2.255,.774),(1.68,.874),(1.00,.914),
           (.34,.870),(-.20,.803),(-.62,.694)]
    plate(K,A,up,upper,STEEL,SILVER_EDGE,.034,.042,arm)
    plate(K,A,up,A.shrink(upper,.91),SILVER,SILVER_EDGE,.042,.025,arm)
    part(('Left' if s>0 else 'Right')+' angular shoulder box and steel upper arm')

    axis=Vector((s,0,0))
    pin=el+axis*.079
    K.rod(pin-axis*.015,pin+axis*.038,.047,.044,GRAPHITE,elbow,'steel',
          segments=14,bevel=.004,edge=STEEL)
    K.rod(pin+axis*.035,pin+axis*.043,.031,.029,SEAL,elbow,'steel',
          segments=12,bevel=.002,edge=SILVER)
    shell=[(-.92,.279),(-.65,.220),(-.06,.168),(.61,.169),(1.28,.159),(1.99,.220),
           (2.50,.325),(2.63,.569),(2.30,.719),(1.78,.855),(1.20,.898),
           (.56,.885),(-.092,.829),(-.65,.687)]
    plate(K,A,low,shell,GRAPHITE,STEEL,.037,.044,elbow)
    plate(K,A,low,A.shrink(shell,.926),SILVER,SILVER_EDGE,.050,.030,elbow)
    ridge=[(.29,.269),(.90,.232),(1.47,.223),(1.94,.312),(1.93,.565),
           (1.63,.753),(1.12,.835),(.60,.815),(.40,.730)]
    plate(K,A,low,ridge,SILVER,STEEL,.064,.023,elbow)
    for u in (.65,1.61):
        seam(K,low,[(u,.314),(u+.07,.486),(u+.10,.669),(u+.06,.784)],
             .067,GRAPHITE,elbow,.0035)
    part(('Left' if s>0 else 'Right')+' broad forearm case and side pivot')


def model(K,A,shell,part,w):
    frame(K,A,part)
    reactor(K,A,part)
    rear(K,A,part)
    for side,j in A.JOINTS.items():
        arms(K,A,part,side,j)
