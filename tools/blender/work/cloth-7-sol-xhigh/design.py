"""Bubblegum Puffer, cloth/7. Front/profile dimensions on the Citizen:
    belt y 1.022 width .213, Z +.167 / -.158
    lower vest y 1.239 width .220, Z +.171 / -.163
    chest tabs y 1.468 width .280, Z +.198 / -.175
    collar y 1.662 width .121, Z +.112 / -.123
The back is a stitched indigo field with two short side adjustments.
Pink inflated cap sleeves, lavender snaps and a lilac pocket preserve the
icon's identity, with the longer silver knit sleeves from the sheet.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#2e2440'
SEAL='#40334f'
GRAPHITE='#565067'
STEEL='#8b8caa'
SILVER='#b4b8cb'
VIOLET='#5442a0'
VIOLET_EDGE='#7867bf'
PURPLE='#47325f'
PURPLE_EDGE='#756083'
PINK='#a34b86'
PINK_DARK='#793263'
PINK_EDGE='#c371a4'
LILAC='#8e79ad'
GRAY='#a0a5bb'
GRAY_EDGE='#c0c4d0'
ROWS=[(.996,.209,.155,.157),(1.076,.215,.163,.162),(1.159,.211,.167,.160),
      (1.245,.217,.172,.165),(1.334,.241,.185,.174),(1.418,.272,.197,.181),
      (1.494,.283,.193,.178),(1.555,.261,.164,.165),(1.618,.194,.136,.143),
      (1.671,.116,.110,.126)]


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


def vest(K,A,part):
    K.solid([[cloth_body(i*math.tau/36,1.002+.658*j/26) for i in range(36)]
             for j in range(27)],[GRAY],TORSO,'cloth',smooth=True)
    bib=[(-.098,1.633),(.098,1.633),(.144,1.580),(.155,1.491),(.126,1.395),
         (.100,1.337),(.080,1.261),(0,1.209),(-.079,1.262),(-.101,1.337),
         (-.128,1.394),(-.156,1.489),(-.146,1.582)]
    stamp(K,A,cloth_face,bib,PURPLE,PURPLE_EDGE,.018,.023,mat='cloth',refine=True)
    for s in (-1,1):
        def wrap(u,y,d=0):
            return cloth_body(s*u,y,d)
        flap=[(.35,1.634),(.85,1.645),(1.28,1.625),(1.66,1.606),(1.99,1.608),
              (2.51,1.599),(3.139,1.588),(3.139,1.126),(2.69,1.114),
              (2.10,1.117),(1.65,1.126),(1.18,1.114),(.68,1.121),
              (.371,1.136),(.329,1.267),(.328,1.431)]
        stamp(K,A,wrap,flap,SEAL,PURPLE_EDGE,.022,.028,mat='cloth',refine=True)
        stamp(K,A,wrap,A.shrink(flap,.958),VIOLET,VIOLET_EDGE,.034,.027,
              mat='cloth',refine=True)
        seam(K,wrap,[(.42,1.608),(.39,1.486),(.36,1.333),(.37,1.206),
                     (.49,1.144),(.85,1.128),(1.19,1.126)],
             .040,PURPLE,radius=.0038)
        seam(K,wrap,[(1.68,1.575),(1.91,1.556),(2.17,1.541),(2.43,1.529),
                    (2.68,1.522),(2.91,1.520),(3.14,1.519)],
             .045,PURPLE_EDGE,radius=.0022)
        for y in (1.182,1.260):
            for u in (1.07,2.16):
                span=octagon(u,y,.278,.029,.013)
                stamp(K,A,wrap,span,PURPLE,PURPLE_EDGE,.042,.025,mat='leather',refine=True)
                stamp(K,A,wrap,octagon(u+.16,y,.082,.032,.012),STEEL,SILVER,.052,.025,mat='steel')
        chest_line=mirror([(.016,1.417),(.056,1.416),(.116,1.369),(.127,1.332),
                           (.094,1.330),(.057,1.361),(.008,1.392)],s)
        stamp(K,A,cloth_face,chest_line,GRAY,GRAY_EDGE,.024,.018,mat='cloth',refine=True)
    A.loft([(1.580,.127,.118,0,-.011),(1.624,.123,.118,0,-.012),
            (1.673,.108,.110,0,-.016),(1.698,.103,.106,0,-.016)],
           PURPLE,TORSO,'cloth',p=.84,n=24)
    for i,y in enumerate((1.591,1.507,1.423,1.335,1.247)):
        x=-.003+i*.002
        label=octagon(x,y,.026,.027,.008)
        stamp(K,A,cloth_face,label,SEAL,PURPLE_EDGE,.029,.023)
        stamp(K,A,cloth_face,A.shrink(label,.83),SILVER,GRAY_EDGE,.038,.020,mat='steel')
    pocket=[(-.230,1.548),(-.176,1.568),(-.119,1.560),(-.105,1.526),
            (-.112,1.451),(-.148,1.428),(-.207,1.442),(-.233,1.484)]
    stamp(K,A,cloth_face,pocket,PURPLE,STEEL,.047,.037,mat='cloth',refine=True)
    stamp(K,A,cloth_face,A.shrink(pocket,.90),LILAC,SILVER,.058,.030,
          mat='cloth',refine=True)
    seam(K,cloth_face,[(-.224,1.514),(-.184,1.500),(-.151,1.501),(-.117,1.527)],
         .062,PURPLE,radius=.003)
    stamp(K,A,cloth_face,octagon(-.171,1.502,.018,.015,.008),PURPLE,STEEL,
          .067,.018,mat='leather')
    part('Indigo vest with side adjusters and lilac chest pocket')


def waist(K,A,part):
    for s in (-1,1):
        def belt(u,y,d=0):
            return body(s*u,y,d)
        for i,u in enumerate((.47,1.02,1.55,2.10,2.65,3.05)):
            stamp(K,A,belt,octagon(u,1.058+(i%2)*.006,.277,.037,.013),
                  PURPLE,PURPLE_EDGE,.038,.039,mat='leather',refine=True)
        pocket=mirror([(.095,1.093),(.154,1.125),(.213,1.114),(.228,1.084),
                      (.215,1.024),(.178,.991),(.130,.996),(.093,1.028)],s)
        stamp(K,A,cloth_face,pocket,SEAL,STEEL,.051,.044,mat='cloth',refine=True)
        stamp(K,A,cloth_face,A.shrink(pocket,.89),LILAC,SILVER,.067,.031,
              mat='cloth',refine=True)
    stamp(K,A,cloth_face,octagon(0,1.059,.050,.029,.013),STEEL,SILVER,.058,.076,mat='steel')
    stamp(K,A,cloth_face,octagon(0,1.059,.031,.017,.007),PURPLE,PURPLE_EDGE,.064,.028)
    part('Lilac utility pouches and wrap belt')


def sleeve(K,A,part,side,j):
    s=j['sx']
    arm,elbow='arm'+side,'elbow'+side
    fabric=fit_sleeve(K,side,j,GRAY,.77,.0075)
    rows=[]
    for k in range(30):
        t=-.37+1.107*k/29
        puff=math.sin(math.pi*((t+.37)/.285%1))**.75
        rings=[]
        for i in range(32):
            u=i*math.tau/32
            tilt=.024*math.cos(u)*max(0,t+.19)
            jagged=.013*math.sin(u*14)*(k/29)**7
            rings.append(fabric(u,t+tilt+jagged,.014+.023*puff))
        rows.append(rings)
    K.solid(rows,[PINK],arm,'cloth',smooth=True)
    for t in (-.104,.198,.476):
        seam(K,fabric,[(u,t+.014*math.cos(u)) for u in (i*math.tau/27 for i in range(28))],
             .023,PINK_DARK,arm,.0042)
    cuff=[[fabric(i*math.tau/28,t,d+.0008*(i%2)) for i in range(28)]
          for t,d in ((1.624,-.004),(1.659,.008),(1.749,.009),(1.776,.004))]
    K.solid(cuff,[GRAY_EDGE,GRAY,GRAY_EDGE],elbow,'cloth',smooth=True)
    if s>0:
        wrist=[(-1.12,1.286),(-.51,1.209),(.16,1.205),(.79,1.230),(1.39,1.252),
               (2.04,1.218),(2.57,1.293),(2.56,1.559),(1.93,1.687),
               (1.21,1.713),(.58,1.690),(-.21,1.622),(-.91,1.505)]
        stamp(K,A,fabric,wrist,PURPLE,PURPLE_EDGE,.026,.036,elbow,'leather',refine=True)
        for t in (1.315,1.451,1.581):
            band=octagon(.812,t,1.40,.067,.037)
            stamp(K,A,fabric,band,SEAL,PURPLE_EDGE,.039,.026,elbow,'leather',refine=True)
        stamp(K,A,fabric,octagon(.882,1.453,.265,.084,.039),STEEL,SILVER,.051,
              .024,elbow,'steel')
    part(('Left' if s>0 else 'Right')+' pink padded shoulder and silver knit sleeve')


def model(K,A,shell,part,w):
    vest(K,A,part)
    waist(K,A,part)
    for side,j in A.JOINTS.items():
        sleeve(K,A,part,side,j)

