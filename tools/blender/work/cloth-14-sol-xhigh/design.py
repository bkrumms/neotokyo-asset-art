"""Midnight Dress Blues, cloth/14. The rear and duplicated profiles show
a fitted single-vent jacket over the violet vest. Game estimates:
    hem y .901, half width .236, Z +.170 / -.165
    waist y 1.142, half width .200, Z +.158 / -.153
    lapel line y 1.466, half width .269, Z +.188 / -.176
    shirt collar y 1.664, half width .115, Z +.108 / -.122
Blue jacket, gold lapel trim, and a plum waistcoat over a pale shirt remain
separate canvases. The hems leave the Citizen legs and hands in use.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#222c44'
SEAL='#293654'
GRAPHITE='#424560'
BLUE='#3b5283'
BLUE_EDGE='#657dab'
BLUE_DARK='#303e60'
PLUM='#70506d'
PLUM_EDGE='#926e91'
PALE='#9eadd1'
PALE_EDGE='#c0cee9'
GOLD='#aa8957'
GOLD_EDGE='#d2b789'
STEEL='#788399'
ROWS=[(.902,.278,.192,.189),(.983,.244,.174,.175),(1.072,.210,.160,.158),
      (1.160,.203,.160,.154),(1.245,.209,.168,.159),(1.335,.235,.178,.169),
      (1.423,.269,.187,.185),(1.495,.272,.185,.174),(1.552,.252,.161,.160),
      (1.616,.190,.134,.142),(1.670,.115,.108,.124)]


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


def tailoring(K,A,shell,part):
    K.solid([[body(i*math.tau/32,y,-.011) for i in range(32)] for y,*_ in ROWS if y>=.983],
            [PALE],TORSO,'cloth',smooth=True)
    def coat(t,y,d=0):
        gap=.34+.26*max(0,(y-1.405)/.245)+.04*math.cos((y-1.16)*8)
        p=cloth_body(gap+t*(math.tau-2*gap),y,d)
        p.y+=.042*(math.exp(-t*14)+math.exp(-(1-t)*14))*max(0,1-(y-.90)*5)
        return p
    shell([[coat(i/41,.906+.755*j/30,.010) for i in range(42)] for j in range(31)],
          BLUE, lambda p:(-p.x*.035,0,-p.z*.040),TORSO,'cloth')
    for end in (0,1):
        K.sweep([coat(end,.909+.744*i/29,.013) for i in range(30)],.0055,
                BLUE_DARK,TORSO,'cloth',segments=8)
    for s in (-1,1):
        outer=mirror([(.108,1.664),(.156,1.650),(.207,1.597),(.176,1.557),
                      (.192,1.521),(.151,1.475),(.092,1.360),(.074,1.306),
                      (.044,1.345),(.060,1.475),(.079,1.578)],s)
        stamp(K,A,cloth_face,outer,BLUE_DARK,BLUE_EDGE,.024,.029,mat='cloth',refine=True)
        tab=mirror([(.093,1.589),(.114,1.602),(.123,1.563),(.111,1.503),
                    (.076,1.463),(.081,1.532)],s)
        stamp(K,A,cloth_face,tab,GOLD,GOLD_EDGE,.033,.015,mat='gold',refine=True)
        pocket=mirror([(.120,1.196),(.186,1.187),(.214,1.167),(.211,1.144),
                       (.167,1.155),(.119,1.164)],s)
        stamp(K,A,cloth_face,pocket,BLUE_DARK,BLUE_EDGE,.020,.017,mat='cloth',refine=True)
        seam(K,cloth_face,mirror([(.152,1.458),(.199,1.457),(.232,1.442),
                                  (.260,1.427)],s),.023,GOLD,radius=.0054)
        epaulet=mirror([(.157,1.622),(.177,1.638),(.199,1.623),(.222,1.590),
                        (.205,1.579),(.185,1.590)],s)
        stamp(K,A,cloth_face,epaulet,GOLD,GOLD_EDGE,.021,.022,mat='gold',refine=True)
    seam(K,coat,[(.5,.924+.666*i/24) for i in range(25)],
         .012,BLUE_DARK,radius=.0027)
    K.sweep([body(.76+(math.tau-1.52)*i/28,1.665,.014) for i in range(29)],
            .007,GOLD,TORSO,'cloth',segments=8)
    part('Tailored blue jacket with bullion trim and rear seam')


def vest(K,A,part):
    vest=[(-.134,1.553),(-.092,1.539),(-.047,1.484),(0,1.427),(.049,1.483),
          (.094,1.541),(.133,1.555),(.129,1.409),(.105,1.307),(.095,1.168),
          (.095,1.076),(.059,1.040),(0,1.084),(-.062,1.041),(-.098,1.075),
          (-.099,1.171),(-.110,1.308),(-.133,1.419)]
    stamp(K,A,cloth_face,vest,PLUM,PLUM_EDGE,.018,.029,mat='cloth',refine=True)
    seam(K,cloth_face,[(0,1.428),(0,1.392),(-.002,1.307),(0,1.216),(0,1.119)],
         .024,INK,radius=.0026)
    for y in (1.367,1.287,1.202,1.121):
        dot=[(0,y+.022),(.015,y+.012),(.015,y-.011),(0,y-.026),
             (-.015,y-.010),(-.015,y+.013)]
        stamp(K,A,cloth_face,dot,GOLD,GOLD_EDGE,.033,.020,mat='gold')
    tie=[(-.022,1.596),(.022,1.596),(.032,1.559),(.025,1.532),
         (.034,1.445),(0,1.413),(-.029,1.448),(-.022,1.531),(-.030,1.559)]
    stamp(K,A,cloth_face,tie,BLUE_DARK,BLUE_EDGE,.034,.026,mat='cloth',refine=True)
    for s in (-1,1):
        collar=mirror([(.02,1.604),(.057,1.635),(.114,1.672),(.118,1.638),
                       (.077,1.566),(.047,1.575)],s)
        stamp(K,A,cloth_face,collar,PALE,PALE_EDGE,.041,.026,mat='cloth',refine=True)
    screw(K,cloth_face,-.122,1.244,.026,.012)
    screw(K,cloth_face,-.132,1.155,.026,.012)
    part('Plum waistcoat with faceted buttons and a folded shirt collar')


def sleeve(K,A,part,side,j):
    elbow='elbow'+side
    cloth=fit_sleeve(K,side,j,BLUE,.78,.006)
    seam(K,cloth,[(1.68,-.267),(1.71,-.013),(1.74,.277),(1.71,.477),
                  (1.67,.684),(1.70,.818)],.004,BLUE_DARK,'arm'+side,.0023)
    K.solid([[cloth(i*math.tau/26,t,d) for i in range(26)] for t,d in
             ((1.621,-.004),(1.634,.012),(1.752,.013),(1.776,.007))],
            [GOLD],elbow,'cloth',smooth=True)
    K.solid([[cloth(i*math.tau/26,t,d) for i in range(26)] for t,d in
             ((1.767,-.006),(1.797,.005),(1.825,.003))],
            [PALE],elbow,'cloth',smooth=True)
    for t in (1.594,1.522,1.450):
        screw(K,cloth,1.98,t,.012,.008,elbow)
    part(('Left' if side=='L' else 'Right')+' buttoned midnight sleeve')


def model(K,A,shell,part,w):
    tailoring(K,A,shell,part)
    vest(K,A,part)
    for side,j in A.JOINTS.items():
        sleeve(K,A,part,side,j)

