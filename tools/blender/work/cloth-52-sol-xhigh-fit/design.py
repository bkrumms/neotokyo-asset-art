"""Olive Ranger Plate, cloth/52, torso-fit revision on the Citizen rig.
Front and profile sections estimated from the standalone armor components:
    belt y 1.016, width .218, Z +.169 / -.164
    lumbar underframe y 1.231, width .213, Z +.177 / -.171
    diagonal plate y 1.466, width .288, Z +.209 / -.186
    collar y 1.663, width .118, Z +.112 / -.133
The rear closes around a marked skid plate and paired dark louvers running
over the shoulders. Olive diagonal stripes, fitted vented shoulder harness,
and the angular abdominal leaf plates preserve the source silhouette.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#252a31'
SEAL='#333942'
GRAPHITE='#4c535b'
STEEL='#75808b'
OLIVE='#647247'
OLIVE_DARK='#49593a'
OLIVE_EDGE='#8f9c6e'
OLIVE_LIGHT='#83945c'
STRIPE='#a2ae72'
BADGE='#343f35'
ROWS=[(.992,.214,.155,.159),(1.076,.221,.164,.161),(1.155,.212,.166,.164),
      (1.242,.214,.178,.174),(1.330,.245,.188,.178),(1.424,.279,.202,.183),
      (1.492,.289,.204,.187),(1.558,.272,.176,.170),(1.620,.198,.138,.152),
      (1.667,.118,.109,.129)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.032,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def diagonal(K,A,surf,outline,shift,top,bone=TORSO):
    for a,b in ((shift,shift+.014),(shift+.027,shift+.068)):
        trim=A.shrink(outline,.93)
        for edge,sign in ((a,1),(b,-1)):
            cut=[]
            for p,q in zip(trim,trim[1:]+trim[:1]):
                left=sign*(p[0]-.49*p[1]-edge)
                right=sign*(q[0]-.49*q[1]-edge)
                if (left<0)!=(right<0):
                    t=left/(left-right)
                    cut.append(tuple(x+(y-x)*t for x,y in zip(p,q)))
                if right>=0:
                    cut.append(q)
            trim=cut
        if len(trim)>2:
            stamp(K,A,surf,trim,STRIPE,STRIPE,top,.014,bone,'armor',.03,True)


def shell_and_belt(K,A,part):
    K.solid([[body(i*math.tau/30,y,-.006) for i in range(30)] for y,*_ in ROWS],
            [INK],TORSO,'rubber',smooth=True)
    A.loft([(1.565,.136,.126,0,-.014),(1.623,.124,.116,0,-.016),
            (1.670,.112,.110,0,-.017),(1.706,.103,.104,0,-.017)],
           GRAPHITE,TORSO,'rubber',p=.80,n=24)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for y,u in ((1.197,.89),(1.274,.74),(1.343,.62)):
            rib=[(u,y+.063),(1.42,y+.071),(2.00,y+.062),(2.52,y+.041),
                 (2.65,y-.015),(2.26,y-.059),(1.51,y-.051),(u+.10,y-.029)]
            plate(K,A,flank,rib,GRAPHITE,STEEL,.025,.038,mat='rubber')
        base=mirror([(.078,1.321),(.162,1.373),(.211,1.326),(.180,1.243),
                     (.164,1.133),(.134,1.081),(.085,1.098),(.111,1.201)],s)
        plate(K,A,front,base,SEAL,STEEL,.040,.038)
        tab=mirror([(.112,1.229),(.150,1.266),(.181,1.249),(.179,1.184),
                    (.151,1.129),(.117,1.099),(.099,1.113)],s)
        stamp(K,A,front,tab,GRAPHITE,STEEL,.047,.025,mat='steel',refine=True)
        for i,u in enumerate((.64,1.13,1.64,2.17,2.67)):
            poly=octagon(u,1.066+(i%2)*.013,.262,.041,.019)
            plate(K,A,flank,poly,OLIVE if i%2==0 else OLIVE_DARK,OLIVE_EDGE,.044,.046)
        side=mirror([(.100,1.125),(.158,1.136),(.223,1.113),(.234,1.068),
                     (.220,1.023),(.181,1.003),(.134,1.028),(.099,1.065)],s)
        plate(K,A,front,side,OLIVE,OLIVE_EDGE,.058,.035)
    clasp=[(-.057,1.112),(.057,1.112),(.091,1.072),(.074,1.026),(.038,1.001),
           (-.038,1.001),(-.074,1.027),(-.091,1.072)]
    beltpad=[(-.114,1.115),(.114,1.115),(.127,1.079),(.119,1.025),(.066,.999),
             (-.065,.999),(-.119,1.025),(-.127,1.080)]
    plate(K,A,front,beltpad,SEAL,GRAPHITE,.035,.071,mat='rubber')
    plate(K,A,front,clasp,OLIVE_DARK,OLIVE_EDGE,.067,.047)
    plate(K,A,front,A.shrink(clasp,.78),OLIVE_LIGHT,OLIVE_EDGE,.075,.030)
    part('Graphite torso frame and olive waist clasp')


def breast(K,A,part):
    keystone=[(-.085,1.565),(-.046,1.579),(.046,1.579),(.085,1.565),
              (.061,1.496),(.039,1.453),(0,1.421),(-.039,1.453),(-.061,1.497)]
    plate(K,A,front,keystone,GRAPHITE,STEEL,.042,.043)
    plate(K,A,front,A.shrink(keystone,.79),OLIVE_DARK,OLIVE_EDGE,.049,.034)
    for s in (-1,1):
        # Broad, lightly curved armor with the diagonal production markings inset here.
        panel=mirror([(.006,1.438),(.029,1.552),(.082,1.608),(.154,1.629),
                      (.220,1.614),(.273,1.568),(.295,1.501),(.290,1.439),
                      (.251,1.392),(.186,1.378),(.116,1.389),(.060,1.402)],s)
        plate(K,A,front,panel,SEAL,STEEL,.038,.048)
        face=A.shrink(panel,.943)
        plate(K,A,front,face,OLIVE,OLIVE_EDGE,.054,.033)
        diagonal(K,A,front,face,-.577 if s>0 else -.947,.063)
        lower=mirror([(.021,1.447),(.076,1.451),(.131,1.423),(.216,1.411),
                      (.264,1.426),(.262,1.396),(.217,1.374),(.169,1.371),
                      (.104,1.400),(.060,1.412)],s)
        plate(K,A,front,lower,OLIVE_DARK,OLIVE_EDGE,.068,.024)
        rail=mirror([(.083,1.625),(.121,1.647),(.153,1.635),(.140,1.587),
                     (.113,1.530),(.075,1.488),(.049,1.495),(.056,1.532)],s)
        plate(K,A,front,rail,GRAPHITE,STEEL,.062,.033)
    for i,(y,w) in enumerate(((1.393,.189),(1.341,.158),(1.291,.124))):
        lam=[(-w,y+.040),(-w*.63,y+.050),(-.047,y+.032),(.049,y+.032),
             (w*.63,y+.051),(w,y+.040),(w-.012,y-.012),(w-.045,y-.039),
             (.043,y-.037),(0,y-.055),(-.043,y-.037),(-w+.047,y-.039),(-w+.012,y-.012)]
        plate(K,A,front,lam,OLIVE_DARK,OLIVE_EDGE,.043-i*.006,.036)
        plate(K,A,front,A.shrink(lam,.91),OLIVE if i%2==0 else OLIVE_LIGHT,
              OLIVE_EDGE,.057-i*.006,.029)
        for s in (-1,1):
            hinge=octagon(s*(w-.050),y+.013,.022,.026,.008)
            stamp(K,A,front,hinge,GRAPHITE,STEEL,.059-i*.006,.021,mat='steel')
    center=[(-.027,1.433),(.027,1.433),(.044,1.381),(.033,1.345),
            (-.032,1.345),(-.044,1.381)]
    plate(K,A,front,center,OLIVE_LIGHT,OLIVE_EDGE,.068,.029)
    part('Diagonal olive breastplate and overlapping abdominal leaves')


def harness(K,A,part):
    backing=[(-.054,1.585),(.054,1.585),(.058,1.496),(.059,1.417),(.057,1.313),
             (.052,1.214),(.054,1.130),(.056,1.047),(-.056,1.047),(-.054,1.130),
             (-.052,1.214),(-.057,1.313),(-.059,1.417),(-.058,1.496)]
    plate(K,A,back,backing,SEAL,GRAPHITE,.030,.066,mat='rubber')
    for s in (-1,1):
        def top(x,t,d=0):
            return Vector((s*(x + .024*math.sin(t*math.pi)),1.624+.051*math.sin(t*math.pi)
                           -.16*(x-.173)+d,.138-.314*t))
        yoke=[(.132,.025),(.178,-.016),(.248,.014),(.281,.178),(.290,.445),
              (.271,.769),(.238,1.04),(.168,1.063),(.140,.902),(.139,.553)]
        plate(K,A,top,yoke,SEAL,STEEL,.015,.050)
        plate(K,A,top,A.shrink(yoke,.913),OLIVE,OLIVE_EDGE,.029,.034)
        for t,x in ((.233,.207),(.764,.210)):
            grille=octagon(x,t,.042,.123,.024)
            plate(K,A,top,grille,OLIVE_DARK,OLIVE_EDGE,.039,.027)
            stamp(K,A,top,A.shrink(grille,.77),INK,GRAPHITE,.045,.019,mat='steel',refine=True)
            for i in range(3):
                y=t+(i-1)*.051
                seam(K,top,[(x-.026,y),(x+.026,y)],.049,STEEL,radius=.0027)
        body_plate=mirror([(.065,1.626),(.140,1.645),(.215,1.615),(.252,1.556),
                           (.272,1.486),(.247,1.420),(.232,1.362),(.187,1.337),
                           (.141,1.363),(.106,1.414),(.094,1.481),(.078,1.555)],s)
        plate(K,A,back,body_plate,OLIVE,OLIVE_EDGE,.047,.043)
        seam(K,back,mirror([(.132,1.590),(.174,1.560),(.199,1.510),
                            (.203,1.451),(.188,1.400)],s),.052,OLIVE_DARK,radius=.004)
        vent=mirror([(.121,1.567),(.180,1.553),(.197,1.501),(.181,1.443),
                     (.132,1.464),(.115,1.518)],s)
        plate(K,A,back,vent,SEAL,STEEL,.055,.028,mat='steel')
        for i in range(4):
            y=1.473+i*.021
            seam(K,back,mirror([(.131,y+.009),(.182,y-.003)],s),
                 .059,GRAPHITE,radius=.0042)
    marked=[(-.065,1.618),(.065,1.618),(.089,1.565),(.080,1.467),
            (.053,1.418),(-.052,1.418),(-.080,1.469),(-.088,1.563)]
    plate(K,A,back,marked,OLIVE_DARK,OLIVE_EDGE,.045,.043)
    plate(K,A,back,A.shrink(marked,.87),OLIVE_LIGHT,OLIVE_EDGE,.055,.031)
    for s in (-1,1):
        emblem=mirror([(.003,1.496),(.021,1.527),(.039,1.534),(.036,1.512),
                       (.019,1.496),(.004,1.472)],s)
        stamp(K,A,back,emblem,BADGE,BADGE,.061,.013)
    stamp(K,A,back,octagon(0,1.537,.012,.014,.008),BADGE,BADGE,.062,.016)
    for y in (1.404,1.341,1.277,1.212,1.143,1.079):
        stamp(K,A,back,octagon(0,y,.046,.026,.011),GRAPHITE,STEEL,.043,.035,mat='steel')
    part('Over-shoulder vent harness and marked dorsal plate')


def sleeves(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.115,.087)
    low=arm_surface(el,hand,s,.093,.109)
    shoulder_fit(K,side,j,INK,'rubber')
    K.sweep([sh,sh.lerp(el,.49),el],[.110,.099,.086],INK,arm,'rubber',segments=18)
    K.sweep([el.lerp(hand,-.06),el.lerp(hand,.31),el.lerp(hand,.61)],
            [.094,.103,.111],INK,elbow,'rubber',segments=18)
    crest=[(-.80,.050),(-.56,-.169),(-.06,-.273),(.64,-.305),(1.31,-.284),
           (1.98,-.214),(2.46,-.065),(2.59,.153),(2.41,.344),(1.86,.416),
           (1.26,.462),(.67,.420),(.12,.369),(-.48,.288)]
    plate(K,A,up,crest,SEAL,STEEL,.036,.044,arm)
    plate(K,A,up,A.shrink(crest,.94),OLIVE,OLIVE_EDGE,.052,.028,arm)
    stop=octagon(.98,.082,.60,.206,.089)
    stamp(K,A,up,stop,OLIVE_DARK,OLIVE_EDGE,.060,.021,arm,'armor',refine=True)
    stamp(K,A,up,A.shrink(stop,.71),OLIVE_LIGHT,OLIVE_EDGE,.068,.020,arm,
          'armor',refine=True)
    for i in range(2):
        t=.452+i*.185
        outline=octagon(1.0,t,.91,.135,.090)
        plate(K,A,up,outline,OLIVE,OLIVE_EDGE,.032-i*.004,.038,arm)
    part(('Left' if s>0 else 'Right')+' nested olive pauldron')

    for t in (.01,.14,.245):
        K.solid([[low(i*math.tau/18,t+dt,d) for i in range(18)]
                 for dt,d in ((-.03,.003),(-.022,.011),(.024,.011),(.032,.005))],
                [GRAPHITE],elbow,'rubber',smooth=True)
    armguard=[(-.79,.297),(-.51,.236),(.08,.191),(.61,.207),(1.25,.151),
              (1.91,.192),(2.33,.336),(2.48,.533),(2.31,.683),(1.78,.782),
              (1.15,.848),(.66,.839),(.029,.807),(-.50,.682)]
    plate(K,A,low,armguard,SEAL,STEEL,.036,.043,elbow)
    plate(K,A,low,A.shrink(armguard,.932),OLIVE,OLIVE_EDGE,.050,.028,elbow)
    slot=[(.43,.367),(.85,.290),(1.28,.296),(1.64,.421),(1.56,.618),
          (1.23,.723),(.89,.744),(.57,.620),(.67,.493)]
    plate(K,A,low,slot,OLIVE_LIGHT,OLIVE_EDGE,.059,.022,elbow)
    grille=octagon(1.11,.517,.177,.120,.034)
    stamp(K,A,low,grille,INK,GRAPHITE,.065,.022,elbow,'steel')
    for t in (.466,.515,.565):
        seam(K,low,[(1.026,t),(1.204,t+.01)],.069,STEEL,elbow,.003)
    part(('Left' if s>0 else 'Right')+' fitted Ranger bracer and open wrist')


def model(K,A,shell,part,w):
    shell_and_belt(K,A,part)
    breast(K,A,part)
    harness(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

