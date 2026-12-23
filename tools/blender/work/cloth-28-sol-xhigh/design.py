"""Pinstripe Suit, cloth/28. Front/profile fitting estimates:
    hem .913, half width .238, Z +.170 / -.162
    waist 1.143, half width .207, Z +.160 / -.154
    lapels 1.472, half width .270, Z +.191 / -.177
    shirt collar 1.670, half width .116, Z +.108 / -.121
The rear closes with a central rose seam and a narrow gold collar edge.
Gold piping, a lavender diamond-pattern tie and brass buttons retain the
original rose suit's recognizable construction.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
SEAL='#593b50'
ROSE='#9e6272'
ROSE_DARK='#784958'
ROSE_EDGE='#b87d8c'
STRIPE='#a96c7a'
WHITE='#c6c2b6'
WHITE_EDGE='#e2ddd4'
TIE='#544278'
TIE_EDGE='#8269a1'
TIE_LIGHT='#916eb5'
GOLD='#b79a62'
GOLD_EDGE='#d9bf88'
ROWS=[(.909,.277,.190,.188),(.982,.247,.174,.174),(1.070,.209,.162,.158),
      (1.157,.204,.161,.157),(1.247,.212,.170,.162),(1.335,.236,.183,.171),
      (1.417,.270,.191,.178),(1.495,.278,.186,.176),(1.552,.260,.165,.162),
      (1.617,.194,.133,.142),(1.671,.117,.110,.123)]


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


def screw(K, surf, x, y, offset, size=.009, bone=TORSO):
    K.rod(surf(x, y, offset - .028), surf(x, y, offset + .002), size, size,
          GOLD, bone, 'gold', segments=12, bevel=.002)
    K.rod(surf(x, y, offset + .001), surf(x, y, offset + .004), size * .58, size * .50,
          GOLD_EDGE, bone, 'gold', segments=10, bevel=.001)


def fit_sleeve(K, side, j, color, stop=.78, roll=.007, mat='cloth'):
    """A continuous sleeve across the shoulder, elbow and existing glove cuff."""
    s = j['sx']
    sh, el, hand = j['sh'], j['el'], j['hand']
    axis = (hand-sh).normalized()
    forward = (Vector((0,0,1)) - axis*axis.z).normalized()
    outward = forward.cross(axis)*s
    sizes = [(-.37,.032),(-.28,.084),(-.13,.114),(.0,.121),(.20,.117),
             (.46,.108),(.72,.096),(.91,.093),(1.06,.097),(1.27,.102),
             (1.45,.108),(1.61,.109),(1.79,.110)]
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
    folds = .004*math.sin(y*52 + 2*math.sin(3*angle)) + .003*math.cos(y*79+angle*4)
    return body(angle,y,d+at_waist*at_side*folds)


def cloth_face(x,y,d=0):
    width=body(math.pi/2,y).x
    a=math.copysign(math.asin(min(.995,abs(x/width)**(1/.84))),x)
    return cloth_body(a,y,d)


def coat(K,A,shell,part):
    K.solid([[body(i*math.tau/32,y,-.011) for i in range(32)] for y,*_ in ROWS if y>=.982],
            [WHITE],TORSO,'cloth',smooth=True)
    def hem(t,y,d=0):
        gap=.32+.44*max(0,min(1,(y-1.476)/.18))+.063*math.cos((y-.92)*9)
        round_corner=.047*abs(2*t-1)**14*max(0,(1.029-y)/.119)**2
        return cloth_body(gap+(math.tau-2*gap)*t,y+round_corner,d)
    shell([[hem(i/44,.910+.751*j/32,.012) for i in range(45)] for j in range(33)],
          ROSE,lambda p:(-p.x*.034,0,-p.z*.039),TORSO,'cloth')
    for u in (.14,.22,.30,.39,.48,.60,.68,.77,.86):
        seam(K,hem,[(u,.937+.018*i) for i in range(34)],.0129,STRIPE,radius=.002)
    seam(K,hem,[(.5,.932+.020*i) for i in range(34)],.0132,ROSE_DARK,radius=.003)
    for s in (-1,1):
        lapel=mirror([(.102,1.671),(.153,1.655),(.211,1.608),(.190,1.577),(.230,1.545),
                      (.185,1.487),(.139,1.410),(.104,1.329),(.070,1.230),
                      (.046,1.261),(.066,1.391),(.094,1.515),(.098,1.585)],s)
        stamp(K,A,cloth_face,lapel,ROSE_DARK,ROSE_EDGE,.030,.031,mat='cloth',refine=True)
        route=mirror([(.105,1.667),(.145,1.646),(.201,1.606),(.180,1.581),(.222,1.545),
                      (.179,1.489),(.137,1.411),(.101,1.322),(.073,1.243)],s)
        end=0 if s>0 else 1
        piping=[cloth_face(x,y,.033) for x,y in route]
        piping.extend(hem(end,1.227-(1.227-.914)*i/22,.014) for i in range(23))
        K.sweep(piping,.0055,GOLD,TORSO,'cloth',segments=8,end='flat')
        pocket=mirror([(.129,1.198),(.175,1.195),(.201,1.181),(.201,1.147),
                       (.176,1.150),(.129,1.160)],s)
        stamp(K,A,cloth_face,pocket,ROSE,ROSE_EDGE,.022,.022,mat='cloth',refine=True)
        seam(K,cloth_face,mirror([(.133,1.195),(.175,1.190),(.197,1.178)],s),
             .026,GOLD,radius=.0023)
    stamp(K,A,cloth_face,octagon(.182,1.451,.049,.012,.007),ROSE_DARK,ROSE_EDGE,
          .026,.016,mat='cloth',refine=True)
    for y in (1.249,1.161):
        screw(K,cloth_face,-.088,y,.024,.014)
    K.sweep([body(.80+(math.tau-1.60)*i/30,1.662,.016) for i in range(31)],
            .007,GOLD,TORSO,'cloth',segments=8)
    part('Pinstriped rose jacket with gold-edged notched lapels')


def neck(K,A,part):
    A.loft([(1.567,.126,.119,0,-.011),(1.626,.120,.114,0,-.015),
            (1.672,.107,.107,0,-.015),(1.694,.104,.103,0,-.017)],
           WHITE,TORSO,'cloth',p=.84,n=24)
    tie=[(-.027,1.605),(.026,1.605),(.037,1.565),(.026,1.535),(.032,1.431),
         (.048,1.266),(0,1.222),(-.047,1.266),(-.031,1.437),(-.024,1.538),
         (-.038,1.566)]
    stamp(K,A,cloth_face,tie,TIE,TIE_EDGE,.036,.027,mat='cloth',refine=True)
    for i in range(9):
        y=1.278+i*.028
        w=.019 if i<5 else .014
        for j,x in enumerate((-w*.75,w*.75)):
            shape=[(x,y+.015),(x+w*.71,y),(x,y-.015),(x-w*.71,y)]
            stamp(K,A,cloth_face,shape,TIE_LIGHT if (i+j)%2 else TIE_EDGE,TIE_EDGE,
                  .042,.012,mat='cloth')
    for s in (-1,1):
        collar=mirror([(.011,1.604),(.049,1.648),(.111,1.681),(.119,1.643),
                       (.073,1.568),(.037,1.569)],s)
        stamp(K,A,cloth_face,collar,WHITE,WHITE_EDGE,.046,.026,mat='cloth',refine=True)
    screw(K,cloth_face,0,1.567,.044,.011)
    belt=[(-.082,1.103),(.081,1.103),(.098,1.070),(.100,1.033),(-.100,1.033),(-.099,1.072)]
    stamp(K,A,cloth_face,belt,TIE,TIE_EDGE,.024,.044,mat='leather',refine=True)
    stamp(K,A,cloth_face,octagon(0,1.068,.050,.030,.010),GOLD,GOLD_EDGE,.038,.028,mat='gold')
    stamp(K,A,cloth_face,octagon(0,1.068,.033,.017,.008),TIE,SEAL,.044,.020,mat='leather')
    part('Folded white collar, patterned tie and a purple belt')


def sleeves(K,A,part,side,j):
    cloth=fit_sleeve(K,side,j,ROSE,.781,.0044)
    arm,elbow='arm'+side,'elbow'+side
    seam(K,cloth,[(1.65,-.285),(1.69,-.072),(1.68,.153),
                  (1.67,.370),(1.71,.643),(1.71,.790)],.005,ROSE_DARK,arm,.0023)
    K.solid([[cloth(i*math.tau/26,t,d) for i in range(26)] for t,d in
             ((1.713,-.003),(1.738,.010),(1.795,.012),(1.818,.004))],
            [WHITE],elbow,'cloth',smooth=True)
    for t in (1.586,1.655,1.723):
        stamp(K,A,cloth,octagon(1.80,t,.068,.028,.020),GOLD,GOLD_EDGE,
              .012,.025,elbow,'gold')
    part(('Left' if side=='L' else 'Right')+' rose sleeve and brass cuff buttons')


def model(K,A,shell,part,w):
    coat(K,A,shell,part)
    neck(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

