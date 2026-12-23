"""Pine Field Jacket, cloth/16. The front and repeated profile support:
    hem y .986 width .215, Z +.162 -.158
    pockets y 1.181 width .211, Z +.167 -.163
    collar panels y 1.453 width .281, Z +.196 -.180
    neck seal y 1.672 width .119, Z +.111 -.127
The tailored center zip, pine-black textile and winged armor with tiny
mint indicators carry the icon. The unseen back uses an unmarked yoke
with a zip cover continuing the visible side seams.
"""
import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#232c31'
SEAL='#354245'
GRAPHITE='#444e51'
STEEL='#788486'
PINE='#46585b'
PINE_DARK='#38494c'
PINE_EDGE='#64787b'
MINT='#6cbaad'
MINT_EDGE='#a0d5c6'
ROWS=[(.996,.214,.155,.157),(1.074,.216,.162,.162),(1.153,.212,.165,.160),
      (1.245,.215,.172,.164),(1.336,.246,.184,.173),(1.418,.276,.195,.178),
      (1.493,.286,.192,.177),(1.557,.266,.167,.160),(1.618,.193,.137,.141),
      (1.670,.118,.111,.127)]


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
        amount=roll*(math.exp(-((t-.89)/.23)**2)+.34*math.exp(-((t-1.53)/.18)**2))
        # Retain the authored folds while stopping above the stock bracer.
        along_forearm=min(.303,.290*(t-1)/max(stop,.30))
        c=sh.lerp(el,t) if t<=1 else el.lerp(hand,along_forearm)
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


def cloth_body(angle,y,d=0):
    at_waist = math.exp(-((y-1.145)/.139)**2)
    at_side = .32+.68*abs(math.sin(angle))
    folds = .008*math.sin(y*52 + 2*math.sin(3*angle)) + .005*math.cos(y*79+angle*4)
    return body(angle,y,d+at_waist*at_side*folds)


def cloth_face(x,y,d=0):
    width=body(math.pi/2,y).x
    a=math.copysign(math.asin(min(.995,abs(x/width)**(1/.84))),x)
    return cloth_body(a,y,d)


def coat(K,A,part):
    K.solid([[cloth_body(i*math.tau/42, .995+.668*j/30) for i in range(42)]
             for j in range(31)], [PINE_DARK],TORSO,'leather',smooth=True)
    for s in (-1,1):
        chest=mirror([(.015,1.427),(.017,1.561),(.068,1.603),(.146,1.624),
                      (.209,1.602),(.267,1.552),(.284,1.498),(.274,1.430),
                      (.233,1.386),(.171,1.375),(.108,1.399),(.050,1.411)],s)
        stamp(K,A,cloth_face,chest,SEAL,STEEL,.023,.032,mat='leather',refine=True)
        stamp(K,A,cloth_face,A.shrink(chest,.944),PINE,PINE_EDGE,.037,.025,
              mat='leather',refine=True)
        outline=mirror([(.057,1.430),(.111,1.425),(.171,1.401),(.228,1.419),
                        (.255,1.460),(.261,1.502)],s)
        seam(K,cloth_face,outline,.041,PINE_EDGE,radius=.0032)
        pane=mirror([(.049,1.404),(.117,1.397),(.193,1.372),(.232,1.321),
                     (.225,1.269),(.170,1.293),(.096,1.316),(.040,1.298)],s)
        stamp(K,A,cloth_face,pane,PINE_DARK,PINE_EDGE,.024,.029,mat='leather',refine=True)
        throat=mirror([(.022,1.569),(.053,1.622),(.087,1.679),(.116,1.700),
                       (.136,1.674),(.132,1.633),(.095,1.583),(.050,1.554)],s)
        stamp(K,A,cloth_face,throat,SEAL,STEEL,.033,.033,mat='leather',refine=True)
        light=octagon(s*.104,1.640,.019,.027,.009)
        stamp(K,A,cloth_face,light,INK,STEEL,.043,.022,mat='steel')
        stamp(K,A,cloth_face,A.shrink(light,.62),MINT,MINT_EDGE,.052,.018,mat='glass')
        lobe=mirror([(.041,1.607),(.105,1.633),(.180,1.600),(.239,1.546),
                     (.250,1.476),(.219,1.435),(.151,1.430),(.103,1.459),(.045,1.526)],s)
        stamp(K,A,back,lobe,GRAPHITE,PINE_EDGE,.025,.034,mat='leather',refine=True)
        seam(K,back,mirror([(.086,1.593),(.127,1.558),(.161,1.491),(.203,1.476)],s),
             .030,PINE_DARK,radius=.0031)
    A.loft([(1.579,.134,.121,0,-.012),(1.624,.124,.117,0,-.014),
            (1.674,.111,.107,0,-.017),(1.705,.103,.101,0,-.017)],
           INK,TORSO,'leather',p=.82,n=24)
    seam(K,cloth_face,[(0,1.012),(0,1.153),(.001,1.294),(0,1.416),(0,1.550),(0,1.627)],
         .026,INK,radius=.012)
    seam(K,cloth_face,[(0,1.019),(0,1.154),(.001,1.294),(0,1.416),(0,1.550),(0,1.627)],
         .036,STEEL,radius=.0053)
    stamp(K,A,cloth_face,octagon(0,1.557,.018,.025,.008),GRAPHITE,STEEL,.041,.020,
          mat='steel')
    hem=[[cloth_body(i*math.tau/34,y,d) for i in range(34)] for y,d in
         ((.990,-.003),(1.002,.010),(1.059,.013),(1.072,.003))]
    K.solid(hem,[SEAL],TORSO,'leather',smooth=True)
    pack=[(-.213,1.275),(-.152,1.293),(-.102,1.273),(-.100,1.218),
          (-.108,1.160),(-.161,1.142),(-.211,1.156),(-.227,1.210)]
    stamp(K,A,cloth_face,pack,INK,PINE_EDGE,.050,.050,mat='leather',refine=True)
    stamp(K,A,cloth_face,A.shrink(pack,.90),GRAPHITE,PINE_EDGE,.063,.035,
          mat='leather',refine=True)
    flap=[(-.211,1.265),(-.154,1.279),(-.108,1.269),(-.114,1.223),(-.203,1.214)]
    stamp(K,A,cloth_face,flap,SEAL,PINE_EDGE,.071,.023,mat='leather')
    stamp(K,A,cloth_face,octagon(-.164,1.245,.012,.009,.005),MINT,MINT_EDGE,
          .079,.017,mat='steel')
    part('Pine textile, split chest panels, straight zipper and utility pouch')


def sleeves(K,A,part,side,j):
    s=j['sx']
    arm,elbow='arm'+side,'elbow'+side
    cloth=fit_sleeve(K,side,j,PINE,.80,.009,mat='leather')
    soft=arm_surface(j['sh'],j['el'],s,.114,.086)
    wing=[(-.94,.058),(-.64,-.167),(-.03,-.274),(.52,-.293),(1.14,-.244),
          (1.81,-.231),(2.38,-.069),(2.67,.165),(2.49,.282),(1.86,.391),
          (1.32,.531),(.70,.425),(.16,.349),(-.42,.296),(-.71,.168)]
    stamp(K,A,soft,wing,SEAL,STEEL,.043,.044,arm,'armor',refine=True)
    stamp(K,A,soft,A.shrink(wing,.929),GRAPHITE,PINE_EDGE,.058,.027,arm,
          'armor',refine=True)
    panel=[(.31,-.169),(1.09,-.185),(1.66,-.112),(2.20,.013),
           (2.13,.160),(1.50,.269),(.91,.354),(.69,.215)]
    stamp(K,A,soft,panel,PINE,PINE_EDGE,.066,.022,arm,'armor',refine=True)
    stamp(K,A,soft,octagon(.89,.185,.208,.035,.026),INK,STEEL,.072,.016,arm,'steel')
    stamp(K,A,soft,octagon(.89,.185,.138,.018,.014),MINT,MINT_EDGE,.078,.012,arm,'glass')
    seam(K,cloth,[(.29,1.116),(.37,1.290),(.43,1.430),(.42,1.570)],
         .005,SEAL,elbow,.003)
    K.solid([[cloth(i*math.tau/26,t,d) for i in range(26)] for t,d in
             ((1.580,-.006),(1.622,.014),(1.771,.014),(1.802,.005))],
            [GRAPHITE],elbow,'leather',smooth=True)
    part(('Left' if s>0 else 'Right')+' stepped shoulder cap and pine sleeve')


def model(K,A,shell,part,w):
    coat(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

