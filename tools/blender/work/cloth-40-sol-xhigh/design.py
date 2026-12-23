"""Scarlet Buckle Jacket, cloth/40. Front/profile sections, in game units:
    waist y 1.012 width .220, front .165 rear .162
    buckle line y 1.281 width .227, front .182 rear .173
    yoke y 1.48 width .284, front .197 rear .179
    collar y 1.670 width .116, front .112 rear .127
The complete rear shows a continuous gathered red back. The source's
silver offset latches, quilted shoulders and double turned collar remain
separate fitted assemblies over the Citizen arms.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#342930'
SEAL='#573540'
SCARLET='#a74256'
RED_DARK='#803748'
RED_EDGE='#c16775'
PANEL='#913448'
PINK='#bd6778'
SILVER='#afb4bc'
STEEL='#848994'
ROWS=[(.994,.211,.156,.156),(1.068,.224,.166,.163),(1.147,.220,.171,.164),
      (1.239,.222,.178,.169),(1.333,.248,.191,.181),(1.422,.279,.202,.183),
      (1.497,.286,.196,.178),(1.554,.263,.169,.164),(1.615,.198,.139,.144),
      (1.666,.117,.112,.127)]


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
    K.rod(surf(x, y, offset - .003), surf(x, y, offset + .002), size, size,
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
        amount=roll*(math.exp(-((t-.89)/.23)**2)+.78*math.exp(-((t-1.53)/.18)**2))
        # Retain the authored folds while stopping above the stock bracer.
        along_forearm=min(.303,.290*(t-1)/max(stop,.30))
        c=sh.lerp(el,t) if t<=1 else el.lerp(hand,along_forearm)
        return c+(radius+d+amount*folds)*(forward*math.cos(u)+outward*math.sin(u))
    n=24
    times=[-.37+(1+stop+.37)*i/43 for i in range(44)]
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


def bodywork(K,A,part):
    K.solid([[cloth_body(i*math.tau/42,1.001+.661*j/34) for i in range(42)]
             for j in range(35)], [SCARLET],TORSO,'leather',smooth=True)
    A.loft([(1.557,.132,.121,0,-.012),(1.617,.127,.116,0,-.014),
            (1.666,.112,.108,0,-.017),(1.704,.103,.103,0,-.017)],
           RED_DARK,TORSO,'leather',p=.85,n=26)
    under=[(-.098,1.613),(-.032,1.631),(.031,1.629),(.098,1.615),
           (.063,1.542),(.018,1.425),(-.047,1.468),(-.075,1.545)]
    stamp(K,A,cloth_face,under,RED_DARK,RED_EDGE,.012,.033,mat='leather',refine=True)
    upper=[(-.035,1.040),(-.041,1.162),(-.066,1.284),(-.056,1.389),(-.030,1.467),
           (.047,1.534),(.115,1.610),(.171,1.633),(.221,1.574),(.247,1.488),
           (.242,1.398),(.187,1.249),(.187,1.092),(.158,1.041)]
    stamp(K,A,cloth_face,upper,SCARLET,RED_EDGE,.021,.031,mat='leather',refine=True)
    for s in (-1,1):
        lapel=mirror([(.104,1.671),(.146,1.698),(.189,1.673),(.229,1.622),
                      (.184,1.605),(.203,1.565),(.151,1.517),(.075,1.466),
                      (.021,1.390),(.054,1.484),(.081,1.530),(.092,1.589)],s)
        stamp(K,A,cloth_face,lapel,RED_DARK,RED_EDGE,.030,.036,mat='leather',refine=True)
        stamp(K,A,cloth_face,A.shrink(lapel,.90),PINK,RED_EDGE,.044,.030,
              mat='leather',refine=True)
        screw(K,cloth_face,s*.161,1.655,.049,.012)
        if s>0:
            screw(K,cloth_face,s*.178,1.624,.050,.010)
        pocket=mirror([(.114,1.217),(.158,1.235),(.201,1.222),(.219,1.173),
                       (.186,1.151),(.126,1.161)],s)
        stamp(K,A,cloth_face,pocket,RED_DARK,RED_EDGE,.028,.024,
              mat='leather',refine=True)
        stamp(K,A,cloth_face,A.shrink(pocket,.86),SCARLET,RED_EDGE,.034,.019,
              mat='leather',refine=True)
        seam(K,back,mirror([(.188,1.613),(.216,1.537),(.222,1.419),(.193,1.271),
                            (.201,1.156),(.212,1.072)],s),.008,RED_DARK,radius=.0031)
    seam(K,cloth_face,[(-.008,1.055),(-.032,1.166),(-.049,1.268),
                       (-.055,1.388),(-.030,1.448),(.016,1.502)],.025,
         RED_DARK,radius=.004)
    for i,y in enumerate((1.390,1.296,1.195)):
        x=-.055+.007*i
        catch=octagon(x,y,.046,.024,.010)
        stamp(K,A,cloth_face,catch,INK,STEEL,.041,.037,mat='steel')
        stamp(K,A,cloth_face,A.shrink(catch,.90),SILVER,'#d2d7db',.052,.025,mat='steel')
        for j in range(3):
            stamp(K,A,cloth_face,octagon(x+.040,y+(j-1)*.012,.012,.004,.002),
                  STEEL,SILVER,.056,.018,mat='steel')
    K.solid([[cloth_body(i*math.tau/36,y,d) for i in range(36)] for y,d in
             ((.999,.002),(1.024,.018),(1.073,.017),(1.097,.008))],
            [RED_DARK],TORSO,'leather',smooth=True)
    part('Scarlet body, crossed lapels, three alloy latches and gathered hem')


def sleeves(K,A,part,side,j):
    s=j['sx']
    arm,elbow='arm'+side,'elbow'+side
    leather=fit_sleeve(K,side,j,SCARLET,.80,.0085,mat='leather')
    pads=[(-1.06,.022),(-.632,-.190),(-.15,-.285),(.51,-.302),(1.18,-.275),
          (1.80,-.181),(2.36,-.053),(2.66,.162),(2.54,.321),(2.02,.394),
          (1.44,.482),(.91,.522),(.29,.444),(-.28,.391),(-.73,.220)]
    stamp(K,A,leather,pads,RED_DARK,RED_EDGE,.015,.026,arm,'leather',refine=True)
    stamp(K,A,leather,A.shrink(pads,.928),PANEL,RED_EDGE,.027,.021,arm,
          'leather',refine=True)
    for u in (-.47,.01,.52,1.04,1.55,2.04):
        seam(K,leather,[(u,-.164),(u+.19,-.033),(u+.24,.122),(u+.21,.274),
                        (u+.08,.346)],.030,RED_DARK,arm,.0032)
    seam(K,leather,[(u,.481+.061*math.cos(u)) for u in (-1.12,-.51,.13,.81,1.47,2.12,2.77)],
         .017,PINK,arm,.0035)
    rings=[[leather(i*math.tau/28,t,d) for i in range(28)] for t,d in
           ((1.598,-.006),(1.634,.014),(1.763,.016),(1.798,.008))]
    K.solid(rings,[RED_DARK],elbow,'leather',smooth=True)
    seam(K,leather,[(1.22,1.616),(1.36,1.707),(1.40,1.777)],.023,RED_EDGE,elbow,.0027)
    part(('Left' if s>0 else 'Right')+' quilted scarlet sleeve and cuff')


def model(K,A,shell,part,w):
    bodywork(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

