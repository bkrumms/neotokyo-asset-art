"""Orchid Blazer, cloth/3. Front and profile estimates in Citizen units:
    belt y 1.024 width .208, Z +.155 -.158
    waist y 1.228 width .208, Z +.166 -.164
    lapels y 1.480 width .273, Z +.192 -.176
    neck y 1.668 width .119, Z +.107 -.122
The rear panel closes with a single straight center seam and black side
gores. Orchid leather, pink pointed lapels with two cool triangles, and
silver buttons carry the source design.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#252631'
SEAL='#30303b'
GRAPHITE='#4e4354'
STEEL='#91919b'
ORCHID='#783a79'
ORCHID_DARK='#613361'
ORCHID_EDGE='#9e61a5'
PINK='#b869ae'
PINK_EDGE='#d18fc5'
TEAL='#84a9bd'
ROWS=[(.997,.205,.153,.156),(1.068,.213,.159,.160),(1.157,.208,.162,.156),
      (1.245,.210,.170,.161),(1.334,.237,.180,.170),(1.425,.271,.194,.179),
      (1.499,.281,.185,.175),(1.561,.256,.163,.160),(1.619,.187,.136,.142),
      (1.668,.115,.110,.123)]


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
    K.rod(surf(x, y, offset - .014), surf(x, y, offset + .002), size, size,
          INK, bone, 'steel', segments=8, bevel=.001)
    K.rod(surf(x, y, offset + .001), surf(x, y, offset + .004), size * .58, size * .50,
          STEEL, bone, 'steel', segments=7, bevel=.001)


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


def torso(K,A,shell,part):
    K.solid([[body(i*math.tau/36,y,-.009) for i in range(36)] for y,*_ in ROWS],
            [INK],TORSO,'cloth',smooth=True)
    A.loft([(1.560,.135,.121,0,-.010),(1.623,.124,.117,0,-.014),
            (1.665,.112,.112,0,-.015),(1.705,.101,.103,0,-.017)],
           INK,TORSO,'cloth',p=.84,n=24)
    def seam_point(t,y,d=0):
        opening=.022+.88*max(0,min(1,(y-1.330)/.300))
        return cloth_body(opening+t*(math.tau-2*opening),y,d)
    shell([[seam_point(i/39,1.010+.649*j/29,.014) for i in range(40)] for j in range(30)],
          ORCHID,lambda p:(-p.x*.035,0,-p.z*.036),TORSO,'leather')
    for s in (-1,1):
        def side(u,y,d=0):
            return cloth_body(u*s,y,d)
        gore=[(.74,1.400),(1.27,1.477),(1.86,1.441),(2.40,1.366),(2.50,1.312),
              (2.39,1.191),(2.18,1.072),(2.06,1.020),(1.53,1.017),(.92,1.050),
              (.93,1.160),(.82,1.285)]
        stamp(K,A,side,gore,SEAL,GRAPHITE,.032,.040,mat='leather',refine=True)
        lapel=mirror([(.111,1.670),(.153,1.676),(.203,1.637),(.260,1.587),
                      (.189,1.597),(.199,1.563),(.242,1.512),(.179,1.458),
                      (.106,1.404),(.022,1.326),(.048,1.424),(.087,1.499),
                      (.102,1.581)],s)
        stamp(K,A,cloth_face,lapel,PINK,PINK_EDGE,.031,.026,mat='leather',refine=True)
        insert=mirror([(.118,1.523),(.176,1.561),(.193,1.516),(.123,1.463)],s)
        stamp(K,A,cloth_face,insert,GRAPHITE,PINK_EDGE,.037,.014,mat='leather',refine=True)
        stamp(K,A,cloth_face,A.shrink(insert,.76),TEAL,'#a2c4d2',.043,.012,
              mat='leather',refine=True)
        seam(K,cloth_face,mirror([(.067,1.334),(.085,1.303),(.084,1.226),
                                  (.068,1.164),(.087,1.104),(.107,1.056)],s),
             .020,ORCHID_DARK,radius=.003)
    seam(K,back,[(0,1.060),(0,1.174),(0,1.316),(0,1.476),(0,1.603)],
         .020,ORCHID_DARK,radius=.0028)
    K.sweep([body(.87+(math.tau-1.74)*i/30,1.656,.022) for i in range(31)],
            [(.011,.017)]*31,PINK,TORSO,'leather',segments=8)
    backing=[(.003,1.333),(.024,1.333),(.030,1.275),(.030,1.193),
             (.026,1.100),(.001,1.099),(.001,1.208),(.002,1.275)]
    stamp(K,A,cloth_face,backing,INK,INK,.016,.047,mat='cloth',refine=True)
    for x,y in ((.013,1.320),(.016,1.237),(.017,1.151)):
        screw(K,cloth_face,x,y,.024,.013)
    part('Orchid blazer with pink lapels over its fitted dark shirt')

    for s in (-1,1):
        def waist(u,y,d=0):
            return cloth_body(s*u,y,d)
        stamp(K,A,waist,[(.012,1.061),(.86,1.059),(1.56,1.061),(2.31,1.057),(3.139,1.056),
                         (3.139,1.009),(2.28,1.006),(1.54,1.006),(.83,1.008),(.02,1.008)],
              ORCHID_DARK,ORCHID_EDGE,.021,.030,mat='leather',refine=True)
    stamp(K,A,cloth_face,octagon(0,1.035,.053,.027,.009),STEEL,'#adaeb3',.030,.025,mat='steel')
    stamp(K,A,cloth_face,octagon(0,1.035,.036,.015,.004),ORCHID_DARK,GRAPHITE,.036,.020,
          mat='leather')
    K.sweep([cloth_face(-.145,1.051,.013),Vector((-.171,.994,.158)),
             Vector((-.160,.947,.157)),Vector((-.133,.955,.167)),
             cloth_face(-.123,1.011,.029)],[(.014,.006)]*5,ORCHID_DARK,
            TORSO,'leather',segments=8)
    part('Waist strap with silver buckle and side loop')


def sleeves(K,A,shell,part,side,j):
    arm,elbow='arm'+side,'elbow'+side
    cloth=fit_sleeve(K,side,j,INK,.79,.007,mat='leather')
    rings=[]
    for k in range(16):
        t=-.368+1.25*k/15
        rings.append([cloth(i*math.tau/30,t+.060*math.cos(i*math.tau/30)*(k/15)**3,
                            .010+.008*math.sin(math.pi*k/15))
                      for i in range(30)])
    K.solid(rings,[ORCHID],arm,'leather',smooth=True)
    inside=[(-.37,.557),(.02,.474),(.59,.570),(1.07,.675),(1.63,.854),
            (1.11,.884),(.40,.906),(-.41,.892),(-.74,.767)]
    stamp(K,A,cloth,inside,SEAL,GRAPHITE,.025,.024,arm,'leather',refine=True)
    seam(K,cloth,[(u,.872+.046*math.cos(u)) for u in (i*math.tau/20 for i in range(21))],
         .014,ORCHID_DARK,arm,.0033)
    seam(K,cloth,[(1.63,1.139),(1.64,1.299),(1.59,1.488),(1.55,1.699)],.004,
         GRAPHITE,elbow,.0028)
    part(('Left' if side=='L' else 'Right')+' tailored orchid sleeve over a dark cuff')


def model(K,A,shell,part,w):
    torso(K,A,shell,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,shell,part,side,j)

