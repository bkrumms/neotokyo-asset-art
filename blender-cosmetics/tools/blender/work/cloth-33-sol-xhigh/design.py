"""Lime Track Jacket, cloth/33. Front/profile fit landmarks:
    hem y 1.010 width .214, Z +.159 / -.157
    waist y 1.235 width .210, Z +.171 / -.163
    shoulder y 1.475 width .276, Z +.198 / -.177
    collar y 1.670 width .117, Z +.111 / -.122
The sheet expands the outfit into a body suit. This top follows the icon
and retains the Citizen legs. Lime body, zigzag navy insets, thin pink
traces and a straight zipper are the signature geometry.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#202939'
SEAL='#2f3c51'
NAVY='#344667'
NAVY_EDGE='#62769a'
LIME='#8ba36d'
LIME_EDGE='#adb980'
LIME_DARK='#647856'
PINK='#e956ac'
PINK_LIGHT='#f39dcf'
STEEL='#8393a9'
ROWS=[(.998,.212,.154,.156),(1.075,.215,.164,.161),(1.156,.208,.167,.157),
      (1.244,.213,.174,.163),(1.331,.239,.185,.172),(1.419,.272,.192,.180),
      (1.496,.282,.192,.178),(1.558,.261,.163,.161),(1.617,.193,.136,.143),
      (1.669,.116,.108,.124)]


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
        # Retain the authored folds while stopping above the stock bracer.
        along_forearm=min(.303,.290*(t-1)/max(stop,.30))
        c=sh.lerp(el,t) if t<=1 else el.lerp(hand,along_forearm)
        return c+(radius+d+amount*folds)*(forward*math.cos(u)+outward*math.sin(u))
    n=24
    times=[-.37+(1+stop+.37)*i/40 for i in range(41)]
    positions=[surf(i*math.tau/n,t) for t in times for i in range(n)]
    faces=[list(range(n-1,-1,-1))]
    colors=[NAVY]
    for k in range(len(times)-1):
        for i in range(n):
            base=k*n
            j=(i+1)%n
            faces.append((base+i,base+j,base+n+j,base+n+i))
            colors.append(NAVY if times[k+1]<.29+.07*math.cos(i*math.tau/n) else color)
    faces.append(list(range(len(positions)-n,len(positions))))
    colors.append(color)
    weights=[]
    for t in times:
        w=max(0,min(1,(t-.82)/.35))
        w=w*w*(3-2*w)
        weights.extend([{'arm'+side:1-w,'elbow'+side:w}]*n)
    K.R.closed_solid(positions,faces,colors,mat,weights,True)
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


def lit_line(K,surf,points,offset,bone=TORSO):
    seam(K,surf,points,offset,SEAL,bone,.0080)
    K.sweep([surf(u,v,offset+.004) for u,v in points],.004,PINK,bone,
            'glow_pink',segments=8)


def jacket(K,A,part):
    K.solid([[cloth_body(i*math.tau/42,1.003+.665*j/31) for i in range(42)] for j in range(32)],
            [LIME],TORSO,'cloth',smooth=True)
    for s in (-1,1):
        inlay=mirror([(.148,1.658),(.198,1.633),(.242,1.601),(.273,1.546),
                      (.287,1.469),(.262,1.383),(.225,1.313),(.177,1.289),
                      (.122,1.318),(.117,1.352),(.152,1.374),(.143,1.413),
                      (.113,1.418),(.114,1.453),(.151,1.475),(.139,1.520),
                      (.107,1.526),(.106,1.559),(.138,1.575)],s)
        stamp(K,A,cloth_face,inlay,SEAL,NAVY_EDGE,.017,.025,mat='cloth',refine=True)
        stamp(K,A,cloth_face,A.shrink(inlay,.955),NAVY,NAVY_EDGE,.025,.022,
              mat='leather',refine=True)
        for points in (
            [(.150,1.514),(.152,1.491),(.157,1.470)],
            [(.155,1.406),(.160,1.386),(.171,1.357)],
            [(.228,1.483),(.231,1.450),(.244,1.421),(.236,1.388)],
        ):
            lit_line(K,cloth_face,mirror(points,s),.027)
        hip=mirror([(.113,1.214),(.164,1.251),(.210,1.237),(.218,1.172),
                    (.231,1.074),(.220,1.009),(.146,1.005),(.118,1.061),
                    (.124,1.138),(.099,1.170)],s)
        stamp(K,A,cloth_face,hip,NAVY,NAVY_EDGE,.021,.029,mat='leather',refine=True)
        lit_line(K,cloth_face,mirror([(.137,1.168),(.154,1.138),(.157,1.104),(.169,1.079)],s),
                 .028)
        rear=mirror([(.104,1.650),(.178,1.626),(.238,1.570),(.260,1.497),
                     (.245,1.425),(.201,1.363),(.164,1.321),(.100,1.344),
                     (.082,1.402),(.073,1.476),(.084,1.558)],s)
        stamp(K,A,back,rear,NAVY,NAVY_EDGE,.024,.028,mat='leather',refine=True)
        seam(K,back,mirror([(.098,1.596),(.135,1.526),(.170,1.477),(.167,1.398)],s),
             .030,SEAL,radius=.003)
    A.loft([(1.586,.128,.121,0,-.013),(1.629,.123,.119,0,-.015),
            (1.672,.111,.108,0,-.015),(1.706,.103,.103,0,-.017),
            (1.702,.092,.089,0,-.017),(1.646,.095,.094,0,-.017)],
           LIME_DARK,TORSO,'cloth',p=.84,n=24)
    zipper=[(0,1.020),(.005,1.147),(0,1.273),(-.003,1.398),(-.009,1.527),(-.009,1.660)]
    seam(K,cloth_face,zipper,.011,NAVY,radius=.0087)
    seam(K,cloth_face,zipper,.018,STEEL,radius=.0028)
    stamp(K,A,cloth_face,octagon(-.009,1.589,.014,.028,.010),STEEL,NAVY_EDGE,
          .022,.022,mat='steel')
    part('Lime track shell with zigzag navy panels and pink strips')


def sleeves(K,A,part,side,j):
    s=j['sx']
    arm,elbow='arm'+side,'elbow'+side
    knit=fit_sleeve(K,side,j,LIME,.79,.0055)
    cap=[(-.97,.034),(-.58,-.180),(-.06,-.281),(.61,-.297),(1.25,-.270),
         (1.91,-.207),(2.36,-.070),(2.58,.145),(2.47,.343),(2.16,.444),
         (1.66,.531),(1.06,.569),(.43,.484),(-.16,.403),(-.67,.263)]
    stamp(K,A,knit,cap,NAVY,NAVY_EDGE,.015,.024,arm,'leather',refine=True)
    seam(K,knit,[(.60,.414),(.62,.538),(.63,.664),(.68,.769)],
         .012,LIME_DARK,arm,.0034)
    cuff=[(-1.05,1.391),(-.61,1.285),(-.12,1.254),(.47,1.280),(1.10,1.169),
          (1.74,1.278),(2.37,1.400),(2.34,1.620),(1.88,1.767),
          (1.28,1.803),(.62,1.793),(.07,1.767),(-.58,1.666)]
    stamp(K,A,knit,cuff,NAVY,NAVY_EDGE,.027,.034,elbow,'leather',refine=True)
    lit_line(K,knit,[(.32,1.431),(.46,1.501),(.436,1.612),(.48,1.718)],.031,elbow)
    lit_line(K,knit,[(1.54,1.354),(1.58,1.466),(1.51,1.564),(1.40,1.687)],.031,elbow)
    part(('Left' if s>0 else 'Right')+' navy cuff over a fitted lime sleeve')


def model(K,A,shell,part,w):
    jacket(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

