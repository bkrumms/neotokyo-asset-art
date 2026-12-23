"""Forest War Mantle, cloth/29. This hero image exposes the front and part
of one flank. The rear cape lies over a belted charcoal torso inferred from
the visible seam and fasteners. Approximate Citizen sections:
    belt y 1.023, half width .210, Z +.164 / -.160
    abdomen y 1.250, half width .217, Z +.178 / -.163
    two buckles y 1.48, half width .280, Z +.201 / -.182
    collar y 1.671, half width .122, Z +.112 / -.125
The green half mantle, black shell and vertical oxblood cartridge carrier
are the three main cues. The diagonal cloth carries body weight in the
front and rear and sags just short of the waist.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#252932'
SEAL='#31363c'
GRAPHITE='#4a5054'
STEEL='#77828c'
EDGE='#9daab1'
GREEN='#3f584b'
GREEN_SHADOW='#314638'
GREEN_EDGE='#657b6e'
BLUE='#3c5170'
BLUE_EDGE='#6e84a1'
OXBLOOD='#71424e'
RED_EDGE='#a87780'
GOLD='#a68c65'
GOLD_EDGE='#c2ad83'
ROWS=[(.996,.211,.154,.157),(1.081,.217,.165,.163),(1.151,.210,.166,.161),
      (1.247,.213,.177,.166),(1.331,.243,.190,.176),(1.413,.275,.199,.183),
      (1.489,.285,.198,.185),(1.557,.270,.173,.169),(1.620,.194,.141,.153),
      (1.671,.121,.112,.128)]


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


def plate(K,A,surf,poly,color,edge,top,thick=.030,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def underlayer(K,A,part):
    K.solid([[body(i*math.tau/30,y,-.006) for i in range(30)] for y,*_ in ROWS],
            [SEAL],TORSO,'cloth',smooth=True)
    for s in (-1,1):
        pec=mirror([(.010,1.437),(.023,1.572),(.074,1.611),(.155,1.623),
                    (.230,1.585),(.274,1.519),(.286,1.461),(.258,1.404),
                    (.210,1.374),(.141,1.394),(.082,1.422)],s)
        plate(K,A,front,pec,INK,STEEL,.036,.042)
        plate(K,A,front,A.shrink(pec,.94),GRAPHITE,STEEL,.052,.028)
        for i in range(3):
            y=1.372-i*.104
            tile=mirror([(.015,y+.060),(.084,y+.076),(.166-i*.014,y+.061),
                         (.206-i*.015,y+.020),(.171-i*.014,y-.049),(.099,y-.065),
                         (.047,y-.043)],s)
            plate(K,A,front,tile,SEAL,STEEL,.038-i*.003,.034)
            plate(K,A,front,A.shrink(tile,.92),GRAPHITE,STEEL,.051-i*.004,.024)
        def belt(u,y,d=0):
            return body(s*u,y,d)
        for u in (.54,1.09,1.66,2.23,2.77):
            plate(K,A,belt,octagon(u,1.070,.296,.043,.023),BLUE,BLUE_EDGE,.036,.042)
        p=mirror([(.093,1.087),(.163,1.104),(.217,1.072),(.222,1.016),
                  (.194,.992),(.126,1.001),(.098,1.028)],s)
        plate(K,A,front,p,OXBLOOD,RED_EDGE,.043,.045,mat='leather')
    for y,hh,ww in ((1.408,.043,.034),(1.318,.036,.026),(1.235,.036,.024),
                    (1.149,.036,.027),(1.067,.041,.083)):
        stamp(K,A,front,octagon(0,y,ww,hh,.013),GRAPHITE,STEEL,.059,.032,mat='steel')
    A.loft([(1.589,.131,.119,0,-.013),(1.628,.124,.117,0,-.014),
            (1.683,.110,.107,0,-.016),(1.719,.105,.104,0,-.017),
            (1.716,.089,.093,0,-.017),(1.650,.091,.096,0,-.017)],
           GREEN_SHADOW,TORSO,'cloth',p=.84,n=26)
    part('Charcoal shell with segmented abdomen and navy waist belt')

    for s in (-1,1):
        rear=mirror([(.041,1.575),(.136,1.605),(.222,1.572),(.243,1.515),
                     (.233,1.446),(.186,1.380),(.122,1.342),(.071,1.381),(.064,1.464)],s)
        plate(K,A,back,rear,GRAPHITE,STEEL,.036,.038)
        seam(K,back,mirror([(.086,1.537),(.135,1.503),(.175,1.465),(.203,1.471)],s),
             .042,SEAL,radius=.0032)
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    for y in (1.530,1.446,1.365,1.285,1.206,1.129,1.058):
        stamp(K,A,back,octagon(0,y,.046,.031,.012),SEAL,STEEL,.043,.037,mat='steel')
    part('Dorsal shell and closure under the mantle')


def cape(K,A,shell,part):
    stops=[(.973,.82,2.60,.063), (1.056,.76,2.68,.063), (1.139,.70,2.79,.061),
           (1.220,.62,2.91,.067), (1.302,.48,2.96,.075), (1.383,.31,3.03,.088),
           (1.458,.16,3.13,.099), (1.529,.09,3.21,.106), (1.584,.08,3.27,.111),
           (1.629,.13,3.32,.087), (1.665,.18,3.30,.047), (1.702,.23,3.24,.020)]

    def curtain(row,t,d=0):
        y,start,end,r=row
        u=start+(end-start)*t
        drift=.078*math.sin((y-1.22)*5.6)
        fullness=math.sin(math.pi*t)**.70
        folds=.022*math.cos((t+drift)*math.tau*4.8)+.008*math.sin((t-drift)*math.tau*8.3)
        fold_weight=(.25+.75*fullness)*min(1,max(.18,(1.706-y)/.142))
        front_clearance=.056*(1-t)**5*math.exp(-((y-1.46)/.23)**2)
        rear_clearance=.062*t**4*math.exp(-((y-1.45)/.19)**2)
        belt_clearance=.057*math.exp(-((y-1.071)/.088)**2)
        rolled_selvedge=.007*math.exp(-((t-.014)/.018)**2)
        depth=r*(.33+.67*fullness)+folds*fold_weight+front_clearance
        depth+=rear_clearance+belt_clearance+rolled_selvedge+d
        p=body(-u,y,depth)
        p.y-=fullness*(.026+.035*math.cos(t*math.pi)**2)*(1-y/1.75)
        return p

    rows=[]
    for a,b in zip(stops,stops[1:]):
        for step in range(3):
            rows.append(tuple(x+(y-x)*step/3 for x,y in zip(a,b)))
    rows.append(stops[-1])
    shell([[curtain(row,i/37) for i in range(38)] for row in rows],
          GREEN,lambda p: (-p.x*.041,0,-p.z*.041),TORSO,'cloth')
    K.sweep([curtain(row,.009,-.001) for row in rows],.0044,GREEN_SHADOW,TORSO,
            'cloth',segments=8,end='flat')
    K.sweep([curtain(rows[0],i/37,-.001) for i in range(38)],.0044,GREEN_SHADOW,
            TORSO,'cloth',segments=8,end='flat')

    def closure(x,y,d):
        # Bury the webbing returns in the cloth on one end and the chest shell on the other.
        wrapped=max(0,min(1,(-x-.025)/.15))
        collar_fullness=.036*math.exp(-((y-1.567)/.053)**2)
        return front(x,y,d+(.017+collar_fullness)*wrapped)

    for x,y,w in ((-.048,1.568,.145),(-.078,1.493,.081)):
        strap=[(x-w,y+.018),(x+.031,y+.024),(x+w,y+.006),(x+w-.008,y-.026),
               (x+.023,y-.014),(x-w,y-.021)]
        plate(K,A,closure,strap,GRAPHITE,STEEL,.091,.087,mat='leather')
        buckle=octagon(x-w+.021,y,.027,.034,.010)
        stamp(K,A,closure,buckle,STEEL,EDGE,.109,.035,mat='steel',refine=True)
        stamp(K,A,closure,A.shrink(buckle,.69),SEAL,STEEL,.118,.025,
              mat='steel',refine=True)
    part('Half mantle with gathered folds, rolled hem and two chest buckles')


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
    up=arm_surface(sh,el,s,.113,.085)
    low=arm_surface(el,hand,s,.093,.108)
    cloth=GREEN_SHADOW if s<0 else INK
    shoulder_fit(K,side,j,cloth,'cloth')
    fitted=fit_sleeve(K,side,j,cloth,stop=.69,roll=.005,lower=INK)
    if s<0:
        fold=[(-1.14,.044),(-.81,-.139),(-.32,-.245),(.50,-.257),(1.27,-.244),
              (2.09,-.142),(2.56,.038),(2.55,.402),(2.11,.481),(1.49,.557),
              (.82,.530),(.23,.505),(-.64,.340)]
        def pleat(u,t,d):
            depth=.010*math.sin(11*u+8*t)*max(.1,math.cos((t-.09)*2.3))
            return fitted(u,t,d+depth)
        plate(K,A,pleat,fold,GREEN,GREEN_SHADOW,.027,.043,arm,'cloth')
    else:
        carrier=[(-.19,-.258),(.51,-.320),(1.17,-.287),(1.78,-.193),(1.98,.241),
                 (1.79,.649),(1.48,.939),(.94,.951),(.44,.838),(.271,.414),(.11,.077)]
        plate(K,A,up,carrier,OXBLOOD,RED_EDGE,.040,.036,arm,'leather')
        for i,t in enumerate((-.095,.145,.388,.631,.827)):
            pack=octagon(1.08,t,.569,.113,.064)
            stamp(K,A,up,pack,OXBLOOD,GOLD_EDGE,.056-i*.002,.038,arm,'leather',refine=True)
            stamp(K,A,up,A.shrink(pack,.74),GRAPHITE,GOLD_EDGE,.064-i*.002,.025,
                  arm,'steel',refine=True)
            clip=octagon(.760,t,.080,.097,.032)
            stamp(K,A,up,clip,GOLD,GOLD_EDGE,.071-i*.002,.021,arm,'gold')
    part(('Right folded cloth' if s<0 else 'Left oxblood carrier')+' shoulder wrap')

    guard=[(-.88,.320),(-.48,.205),(.11,.174),(.60,.181),(1.23,.137),
           (1.84,.220),(2.40,.361),(2.49,.551),(2.31,.675),(1.97,.798),
           (1.39,.873),(.80,.862),(.24,.840),(-.29,.759),(-.67,.640)]
    plate(K,A,low,guard,SEAL,STEEL,.032,.039,elbow)
    plate(K,A,low,A.shrink(guard,.93),BLUE,BLUE_EDGE,.047,.027,elbow)
    insert=[(.47,.324),(.91,.253),(1.36,.223),(1.83,.304),(1.91,.473),
            (1.72,.679),(1.39,.793),(1.07,.824),(.62,.770),(.58,.592)]
    plate(K,A,low,insert,STEEL,EDGE,.061,.021,elbow,'steel')
    seam(K,low,[(1.07,.308),(1.38,.354),(1.47,.479),(1.34,.671)],
         .065,GRAPHITE,elbow,.0034)
    part(('Left' if s>0 else 'Right')+' articulated navy forearm shell')


def model(K,A,shell,part,w):
    underlayer(K,A,part)
    cape(K,A,shell,part)
    for side,j in A.JOINTS.items():
        arms(K,A,part,side,j)
