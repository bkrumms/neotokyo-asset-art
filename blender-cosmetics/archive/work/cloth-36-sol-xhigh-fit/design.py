"""Tide Shinobi Armor, cloth/36. The source shows a torso item and the sheet
shows a full character. These armor sections are fitted to the Citizen torso.

  Waist y 1.02, width .214, front .161, rear .163
  Abdominal V y 1.24, width .219, front .184, rear .173
  Teal chest y 1.49, width .287, front .214, rear .195
  Collar y 1.66, width .124, front .119, rear .137
The rear drawing shows two teal shoulder blade plates and a diagonal strap.
The blue/silver shoulder asymmetry, purple body, and bright teal breastplate
remain visible with Citizen hands and a separate equipped weapon.
"""

# Deep elastomer returns seat the dorsal armor against the torso.
import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#1d2330'
SEAL='#28313e'
GRAPHITE='#425363'
STEEL='#829099'
SILVER='#a9b3b7'
TEAL='#32748b'
TEAL_LIGHT='#478e9f'
TEAL_EDGE='#79b6c4'
BLUE='#3561a1'
BLUE_DARK='#284778'
BLUE_EDGE='#6698ca'
PLUM='#403252'
PLUM_EDGE='#68597a'
GOLD='#a99565'
ROWS=[(.997,.209,.156,.161),(1.081,.210,.162,.166),(1.153,.205,.168,.166),
      (1.245,.214,.179,.170),(1.341,.246,.193,.179),(1.422,.279,.204,.189),
      (1.497,.289,.196,.185),(1.562,.269,.175,.177),(1.624,.191,.139,.153),
      (1.664,.117,.107,.128)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.027,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def torso(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.006) for i in range(28)] for y,*_ in ROWS],
            [PLUM],TORSO,'cloth',smooth=True)
    join=[(-.063,1.566),(.063,1.566),(.064,1.483),(.047,1.438),(-.047,1.438),(-.061,1.480)]
    plate(K,A,front,join,TEAL_LIGHT,STEEL,.033,.041)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(u*s,y,d)
        for i in range(5):
            y=1.119+i*.065
            stripe=[(.42,y+.031),(.66,y+.056),(1.29,y+.041),(1.81,y+.026),
                    (2.38,y+.049),(2.71,y+.038),(2.76,y-.004),(2.31,y-.013),
                    (1.75,y-.025),(1.2,y-.018),(.71,y+.003),(.47,y-.023)]
            plate(K,A,flank,stripe,PLUM if i%2==0 else '#382945',PLUM_EDGE,.013,
                  .024,mat='cloth')
        beam=mirror([(.207,1.412),(.239,1.375),(.221,1.296),(.160,1.226),
                     (.103,1.156),(.107,1.047),(.067,1.025),(.053,1.124),
                     (.064,1.192),(.130,1.267),(.163,1.345),(.173,1.401)],s)
        plate(K,A,front,beam,BLUE_DARK,GRAPHITE,.033,.032)
        plate(K,A,front,A.shrink(beam,.90),BLUE,BLUE_EDGE,.045,.026)
        pec=mirror([(.006,1.448),(.022,1.566),(.073,1.619),(.125,1.630),(.189,1.598),
                    (.237,1.562),(.271,1.518),(.286,1.460),(.263,1.411),(.221,1.386),
                    (.153,1.389),(.080,1.420)],s)
        plate(K,A,front,pec,SEAL,STEEL,.035,.043)
        plate(K,A,front,A.shrink(pec,.95),TEAL,TEAL_EDGE,.049,.031)
        bevel=mirror([(.020,1.460),(.063,1.441),(.149,1.418),(.216,1.418),
                      (.258,1.438),(.246,1.411),(.219,1.393),(.153,1.397),(.083,1.427)],s)
        plate(K,A,front,bevel,'#28586a',TEAL_EDGE,.056,.019)
        clasp=mirror([(.137,1.609),(.169,1.615),(.200,1.597),(.197,1.568),
                      (.170,1.561),(.140,1.577)],s)
        stamp(K,A,front,clasp,BLUE,BLUE_EDGE,.052,.024)
        twist=mirror([(.016,1.542),(.045,1.553),(.071,1.586),(.109,1.638),(.131,1.629),
                      (.111,1.583),(.075,1.550),(.041,1.535)],s)
        plate(K,A,front,twist,TEAL_LIGHT,TEAL_EDGE,.056,.021)
        boss=octagon(s*.038,1.546,.022,.023,.010)
        stamp(K,A,front,boss,BLUE_DARK,BLUE_EDGE,.061,.020,mat='steel')
        screw(K,front,s*.039,1.546,.062,.012)
    for i,(y,w) in enumerate(((1.407,.135),(1.354,.125),(1.301,.107),(1.251,.084))):
        for s in (-1,1):
            lam=mirror([(.006,y+.037),(.048,y+.051),(w-.015,y+.049),(w,y+.029),
                        (w-.018,y-.002),(.056,y-.025),(.019,y-.043),(.005,y-.025)],s)
            plate(K,A,front,lam,TEAL if i%2==0 else '#2d697e',TEAL_EDGE,.039-.002*i,.027)
    dart=[(-.019,1.457),(.019,1.457),(.041,1.396),(.028,1.351),(0,1.330),
          (-.028,1.351),(-.041,1.396)]
    plate(K,A,front,dart,BLUE,BLUE_EDGE,.054,.031)
    buckle=octagon(0,1.053,.069,.041,.018)
    stamp(K,A,front,buckle,BLUE_DARK,STEEL,.034,.035,mat='steel')
    stamp(K,A,front,A.shrink(buckle,.82),TEAL,TEAL_EDGE,.046,.024)
    A.loft([(1.586,.130,.117,0,-.011),(1.624,.124,.119,0,-.013),
            (1.667,.108,.108,0,-.013),(1.694,.100,.102,0,-.015)],
           SEAL,TORSO,'cloth',p=.85,n=24)
    part('Teal breastplate, pointed abdominal scales and sapphire stays')


def rear(K,A,part):
    for s in (-1,1):
        lobe=mirror([(.031,1.605),(.113,1.637),(.201,1.609),(.242,1.564),
                     (.256,1.509),(.231,1.452),(.165,1.402),(.114,1.366),
                     (.077,1.375),(.055,1.441)],s)
        plate(K,A,back,A.shrink(lobe,0.983),SEAL,SEAL,0.026,0.11,mat='rubber')
        plate(K,A,back,lobe,SEAL,STEEL,.030,.038)
        plate(K,A,back,A.shrink(lobe,.92),TEAL,TEAL_EDGE,.046,.028)
        trim=mirror([(.082,1.531),(.111,1.513),(.139,1.492),(.163,1.477),(.190,1.486)],s)
        seam(K,back,trim,.050,BLUE_DARK,radius=.0035)
        bearer=mirror([(.112,1.377),(.184,1.418),(.213,1.384),(.174,1.316),
                       (.142,1.261),(.127,1.193),(.128,1.102),(.101,1.068),
                       (.069,1.084),(.077,1.191),(.090,1.280)],s)
        plate(K,A,back,A.shrink(bearer,0.985),SEAL,SEAL,0.026,0.097,mat='rubber')
        plate(K,A,back,bearer,BLUE_DARK,BLUE_EDGE,.041,.039)
    spine=[(-0.027, 1.036), (0.027, 1.036), (0.031, 1.565), (-0.031, 1.565)]
    plate(K,A,back,spine,SEAL,SEAL,.025,.079,mat='rubber')
    for y in (1.547,1.485,1.414,1.346,1.269,1.192,1.118,1.055):
        stamp(K,A,back,octagon(0,y,.035,.024,.010),GRAPHITE,STEEL,.048,.036,mat='steel')
    strap=[(.208,1.625),(.257,1.587),(.186,1.537),(.097,1.465),(.030,1.389),
           (-.061,1.305),(-.116,1.186),(-.144,1.104),(-.194,1.117),(-.160,1.202),
           (-.106,1.328),(-.013,1.418),(.052,1.496),(.153,1.571)]
    plate(K,A,back,A.shrink(strap,0.972),SEAL,SEAL,0.043,0.097,mat='rubber')
    plate(K,A,back,strap,SEAL,GRAPHITE,.060,.033,mat='rubber')
    seam(K,back,[(.205,1.609),(.147,1.552),(.072,1.499),(-.010,1.406),
                 (-.091,1.317),(-.136,1.214),(-.172,1.131)],.063,GOLD,radius=.0038)
    clasp=octagon(.119,1.526,.049,.026,.012)
    stamp(K,A,back,clasp,GRAPHITE,STEEL,.067,.031,mat='steel')
    # The cosmetic sheath runs in a straight line from its lower mount to the grip socket.
    root=Vector((.233,1.596,-.231))
    heel=Vector((-.145,1.117,-.241))
    direction=(root-heel).normalized()
    K.sweep([heel,heel.lerp(root,.09),heel.lerp(root,.68),root],
            [(.023,.015),(.035,.021),(.036,.023),(.035,.023)],
            BLUE_DARK,TORSO,'steel',segments=12,hint=(0,0,1))
    across=direction.cross(Vector((0,0,1))).normalized()
    K.sweep([heel.lerp(root,t)+across*.029+Vector((0,0,-.014))
             for t in (.08,.20,.52,.81,.95)],.0043,GOLD,TORSO,'steel',segments=8)
    for t in (.19,.70):
        clasp=heel.lerp(root,t)
        foot=back(clasp.x,clasp.y,.036)
        K.rod(foot,clasp,.038,.031,SEAL,TORSO,'steel',segments=10,bevel=.003,edge=STEEL)
        K.band(clasp,direction,.039,.037,.023,GRAPHITE,TORSO,
               'steel',segments=12,bevel=.0025,edge=STEEL)
    tip=root+direction*.195+Vector((0,0,-.022))
    K.sweep([root-direction*.012,root.lerp(tip,.38),root.lerp(tip,.86),tip],
            [.023,.019,.016,.018],BLUE_DARK,TORSO,'steel',segments=12)
    K.rod(root-direction*.018,root+direction*.013,.039,.032,PLUM,TORSO,
          'steel',segments=12,bevel=.003,edge=BLUE_EDGE)
    for t in (.45,.59,.73,.87):
        K.band(root.lerp(tip,t),direction,.018,.017,.017,SEAL,TORSO,'rubber',
               segments=10,bevel=.001,edge=GOLD)
    part('Rear teal closure and diagonal accessory stay')


def arms(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.112,.085)
    fore=arm_surface(el,hand,s,.092,.109)
    K.sweep([sh,sh.lerp(el,.5),el],[.113,.097,.085],PLUM,arm,'cloth',segments=17)
    K.sweep([el.lerp(hand,-.05),el.lerp(hand,.27),el.lerp(hand,.65)],
            [.094,.101,.110],PLUM,elbow,'cloth',segments=17)
    for t in (.036,.138,.233):
        rings=[[fore(i*math.tau/22,t+dt,d) for i in range(22)] for dt,d in
               ((-.029,.008),(-.020,.013),(.013,.012),(.023,.008))]
        K.solid(rings,[SEAL],elbow,'rubber',smooth=True)
    count=4 if s<0 else 3
    for i in reversed(range(count)):
        t=.012+i*(.216 if s<0 else .223)
        lo= -.242-.012*i
        shape=[(-.93+lo,t+.015),(-.60,t-.137),(-.03,t-.231+i*.039),
               (.65,t-.244+i*.037),(1.35,t-.212+i*.036),(2.02,t-.160),
               (2.54,t-.011),(2.59,t+.137),(2.22,t+.226),(1.68,t+.251),
               (1.18,t+.312),(.68,t+.254),(.08,t+.209),(-.64,t+.183)]
        color=SILVER if s<0 else BLUE
        edge='#c5d0d3' if s<0 else BLUE_EDGE
        plate(K,A,up,shape,SEAL,STEEL,.035-.006*i,.036,arm)
        plate(K,A,up,A.shrink(shape,.925),color,edge,.050-.006*i,.033,arm)
    if s>0:
        for u in (.70,1.16,1.62):
            K.rod(up(u,-.146,.029),up(u,-.186,.047),.017,.006,TEAL_LIGHT,arm,
                  'steel',segments=8,bevel=.002,edge=TEAL_EDGE)
    part(('Right silver' if s<0 else 'Left sapphire')+' lamellar shoulder')

    vam=[(-.97,.305),(-.59,.242),(-.07,.211),(.46,.292),(.97,.246),(1.44,.124),
         (1.96,.243),(2.39,.352),(2.44,.514),(2.31,.687),(1.88,.797),
         (1.26,.863),(.68,.841),(.15,.806),(-.37,.714),(-.72,.543)]
    plate(K,A,fore,vam,BLUE_DARK,BLUE_EDGE,.038,.044,elbow)
    crest=[(.61,.289),(1.14,.178),(1.57,.168),(1.87,.269),(1.99,.444),
           (1.71,.664),(1.42,.817),(1.13,.826),(.848,.684),(1.00,.488)]
    plate(K,A,fore,crest,TEAL,TEAL_EDGE,.055,.027,elbow)
    seam(K,fore,[(1.37,.235),(1.52,.344),(1.54,.491),(1.37,.648),
                 (1.19,.760)],.059,TEAL_LIGHT,elbow,.0041)
    for i in range(3):
        t=.326+i*.152
        petal=[(1.84,t+.099),(2.05,t+.006),(2.37,t-.066),(2.39,t-.003),
               (2.21,t+.105),(1.94,t+.140)]
        plate(K,A,fore,petal,SILVER,STEEL,.039,.031,elbow,mat='steel')
    part(('Right' if s<0 else 'Left')+' tidal forearm guard')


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
        shoulder_fit(K, side, j, PLUM, 'cloth')
        arms(K,A,part,side,j)
