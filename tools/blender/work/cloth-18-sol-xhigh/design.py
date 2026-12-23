"""Violet Glitch Hoodie, cloth/18. The sheet includes rear and side.
    waistband y 1.014 / half width .218 / front .166, rear .164
    pocket y 1.233 / half width .215 / front .183, rear .163
    navy yoke y 1.479 / half width .277 / front .201, rear .182
    hood cuff y 1.674 / half width .132 / front .114, rear .139
The folded hood closes at the back with a single top seam. Purple body,
navy shoulder yoke, sandstone drawcords and a new broken-line emblem
preserve the original color placement and front silhouette.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#261f34'
SEAL='#35304b'
GRAPHITE='#515064'
VIOLET='#5d467c'
VIOLET_DARK='#49385f'
VIOLET_EDGE='#7d6198'
NAVY='#313f66'
NAVY_EDGE='#53678a'
BONE='#c5a895'
SILVER='#a99d99'
PRINT='#78a0be'
PRINT_SHADE='#6188ab'
ROWS=[(.997,.211,.155,.157),(1.065,.218,.166,.166),(1.155,.214,.171,.164),
      (1.244,.221,.180,.170),(1.331,.248,.193,.176),(1.424,.272,.200,.182),
      (1.499,.282,.191,.182),(1.558,.263,.164,.164),(1.617,.196,.136,.145),
      (1.669,.119,.112,.129)]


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


def sweatshirt(K,A,part):
    K.solid([[cloth_body(i*math.tau/42,1.003+.657*j/31) for i in range(42)]
             for j in range(32)],[VIOLET],TORSO,'cloth',smooth=True)
    for s in (-1,1):
        def side(u,y,d=0):
            return cloth_body(u*s,y,d)
        patch=[(.028,1.625),(.493,1.640),(.92,1.617),(1.36,1.601),(1.79,1.598),
               (2.20,1.608),(2.71,1.618),(3.134,1.617),(3.134,1.495),
               (2.73,1.486),(2.26,1.481),(1.89,1.490),(1.47,1.499),
               (1.04,1.465),(.57,1.442),(.04,1.452)]
        stamp(K,A,side,patch,NAVY,NAVY_EDGE,.009,.022,mat='cloth',refine=True)
        seam(K,side,[(.06,1.454),(.54,1.442),(1.04,1.466),(1.51,1.502),
                     (1.98,1.488),(2.46,1.482),(3.13,1.495)],
             .014,SEAL,radius=.0025)
    bands=[[cloth_body(i*math.tau/56,y,d+.002*(i%2)) for i in range(56)]
           for y,d in ((1.004,.000),(1.018,.008),(1.068,.010),(1.083,.004))]
    K.solid(bands,[VIOLET_DARK],TORSO,'cloth',smooth=True)
    purse=[(-.089,1.252),(.089,1.251),(.122,1.211),(.161,1.163),(.152,1.106),
           (.084,1.096),(-.084,1.096),(-.153,1.107),(-.162,1.161),(-.121,1.211)]
    stamp(K,A,cloth_face,purse,VIOLET_DARK,SEAL,.018,.034,mat='cloth',refine=True)
    stamp(K,A,cloth_face,A.shrink(purse,.938),VIOLET,VIOLET_EDGE,.025,.021,
          mat='cloth',refine=True)
    for s in (-1,1):
        seam(K,cloth_face,mirror([(.087,1.244),(.105,1.220),(.116,1.191),
                                  (.142,1.158),(.142,1.125)],s),
             .030,VIOLET_DARK,radius=.0036)
    seam(K,cloth_face,[(-.095,1.123),(-.048,1.116),(.035,1.116),(.097,1.125)],
         .028,VIOLET_EDGE,radius=.0023)
    part('Purple sweat fabric, navy yoke and kangaroo pocket')

    pieces=[
        [(-.138,1.440),(-.103,1.457),(-.102,1.437),(-.122,1.427),(-.133,1.335),(-.145,1.311),(-.148,1.366)],
        [(-.118,1.319),(-.077,1.337),(.071,1.421),(.117,1.435),(.127,1.418),
         (.076,1.395),(-.053,1.318),(-.114,1.295)],
        [(-.079,1.398),(-.025,1.406),(.031,1.438),(.043,1.421),(-.017,1.385),(-.086,1.372)],
        [(-.070,1.295),(-.031,1.307),(-.026,1.290),(-.068,1.273)],
        [(-.011,1.300),(.030,1.324),(.042,1.314),(.012,1.284),(-.015,1.276)],
        [(.045,1.342),(.096,1.370),(.116,1.362),(.082,1.325),(.050,1.317)],
        [(.104,1.385),(.124,1.405),(.142,1.383),(.142,1.334),(.125,1.296),
         (.107,1.283),(.103,1.298),(.117,1.325),(.120,1.365)],
        [(.064,1.307),(.084,1.312),(.082,1.276),(.060,1.269)],
    ]
    for i,poly in enumerate(pieces):
        stamp(K,A,cloth_face,poly,PRINT if i%3 else PRINT_SHADE,PRINT,
              .0046,.009,mat='cloth',bevel=.03,refine=True)
    part('Original broken-line chest emblem')


def hood(K,A,shell,part):
    stops=[(1.552,.118,.125,.149,-.016,-.019),
           (1.584,.153,.127,.174,-.031,-.021),
           (1.615,.173,.113,.191,-.044,-.009),
           (1.630,.172,.099,.197,-.057,.019),
           (1.644,.160,.084,.193,-.063,.036),
           (1.654,.144,.077,.175,-.059,.031)]
    def cuff(row,t,d=0):
        y,w,f,r,z,rise=row
        a=.81+(math.tau-1.62)*t
        c=math.cos(a)
        fold=.005*math.cos(a*5)*(max(0,-c)**.5)
        return Vector(((w+d)*math.sin(a),y+rise*max(0,-c)-.025*max(0,c),
                       z+(f if c>0 else r)*c+(d+fold)*c))
    shell([[cuff(row,i/30) for i in range(31)] for row in stops],
          VIOLET,lambda p:(-p.x*.052,-.007,-p.z*.025),TORSO,'cloth')
    K.sweep([cuff(stops[-1],i/30,.002) for i in range(31)],.013,
            VIOLET_DARK,TORSO,'cloth',segments=8)
    K.sweep([cuff(row,.5,.003) for row in stops],.004,
            VIOLET_EDGE,TORSO,'cloth',segments=7)
    for s in (-1,1):
        end=0 if s>0 else 1
        K.sweep([cuff(row,end,.002) for row in stops],.010,VIOLET_EDGE,
                TORSO,'cloth',segments=8)
        x=s*.072
        y0=1.576
        stamp(K,A,cloth_face,octagon(x,y0,.017,.017,.009),SEAL,SILVER,
              .031,.021,mat='steel')
        y1=1.365-.017*(s<0)
        route=[cloth_face(x,y0,.029),cloth_face(x+s*.012,1.533,.045),
               cloth_face(x+s*.006,1.462,.037),cloth_face(x+s*.015,y1+.052,.025),
               cloth_face(x+s*.012,y1,.022)]
        K.sweep(route,.0074,BONE,TORSO,'cloth',segments=8)
        tip=route[-1]
        K.rod(tip+Vector((0,.010,0)),tip+Vector((.001,-.012,.0002)),.008,.007,
              SILVER,TORSO,'steel',segments=8,bevel=.002)
    part('Folded rear hood, eyelets and two drawstrings')


def sleeves(K,A,part,side,j):
    arm,elbow='arm'+side,'elbow'+side
    cloth=fit_sleeve(K,side,j,VIOLET,.80,.009)
    seam(K,cloth,[(1.46,-.273),(1.62,-.032),(1.64,.217),
                  (1.58,.463),(1.72,.733),(1.64,.833)],
         .005,VIOLET_DARK,arm,.0027)
    rib=[[cloth(i*math.tau/32,t,d+.0018*(i%2)) for i in range(32)]
         for t,d in ((1.582,-.004),(1.611,.011),(1.762,.010),(1.796,.006))]
    K.solid(rib,[VIOLET_DARK],elbow,'cloth',smooth=True)
    part(('Left' if side=='L' else 'Right')+' continuous folded sleeve and rib cuff')


def model(K,A,shell,part,w):
    sweatshirt(K,A,part)
    hood(K,A,shell,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

