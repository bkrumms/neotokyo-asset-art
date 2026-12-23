"""Orbital Flight Suit, cloth/39. The sheet gives front, profile and rear.
  Belt y 1.030, half width .213, front .164, rear .160
  Lower bib y 1.225, half width .215, front .176, rear .166
  High yoke y 1.460, half width .285, front .202, rear .182
  Pressure collar y 1.660, half width .124, front .117, rear .132
The rear closes with two narrow blue dorsal shells around a graphite spine.
The burnt orange pressure garment, pale titanium yoke and side hose define
the item. The fitted suit stops at the hips and leaves Citizen gloves in use.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#202630'
SEAL='#303946'
GRAPHITE='#4b566b'
STEEL='#788aa3'
TITANIUM='#869fbe'
SILVER='#b0bfd3'
ORANGE='#a5573d'
ORANGE_EDGE='#bb7356'
ORANGE_DARK='#713c35'
BLUE='#355986'
BLUE_EDGE='#6c90ba'
MINT='#99d5c6'

ROWS=[(.990,.209,.155,.157),(1.066,.220,.170,.161),(1.164,.214,.171,.160),
      (1.250,.217,.177,.164),(1.335,.245,.187,.173),(1.427,.275,.200,.181),
      (1.496,.286,.194,.183),(1.556,.272,.169,.165),(1.615,.196,.137,.144),
      (1.672,.117,.111,.127)]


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


def panel(K,A,surf,poly,color,edge,top,thick=.031,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def chest(K,A,part):
    K.solid([[body(i*math.tau/30,y,-.006) for i in range(30)] for y,*_ in ROWS],
            [ORANGE],TORSO,'cloth',smooth=True)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for u in (.56,1.34,2.41):
            seam(K,flank,[(u-.12,1.018),(u+.08,1.106),(u+.15,1.211),
                          (u+.11,1.308),(u-.09,1.423)],.004,ORANGE_DARK,radius=.0032)
        cradle=mirror([(.120,1.441),(.184,1.457),(.235,1.423),(.251,1.376),(.253,1.302),
                       (.228,1.233),(.177,1.211),(.147,1.241),(.154,1.308),(.119,1.370)],s)
        panel(K,A,front,cradle,GRAPHITE,STEEL,.037,.041)
    yoke=[(-.252,1.556),(-.186,1.605),(-.114,1.636),(-.070,1.604),(0,1.595),
          (.070,1.604),(.114,1.636),(.186,1.605),(.252,1.556),(.279,1.470),
          (.259,1.405),(.211,1.384),(.169,1.375),(.159,1.336),(.108,1.350),
          (.103,1.386),(-.104,1.386),(-.108,1.350),(-.160,1.336),
          (-.170,1.376),(-.210,1.385),(-.260,1.410),(-.280,1.471)]
    panel(K,A,front,yoke,SEAL,STEEL,.037,.045)
    panel(K,A,front,A.shrink(yoke,.94),TITANIUM,SILVER,.053,.033)
    for s in (-1,1):
        shoulder=mirror([(.145,1.645),(.179,1.636),(.213,1.598),(.219,1.571),
                         (.170,1.513),(.137,1.512),(.124,1.547),(.137,1.588)],s)
        panel(K,A,front,shoulder,GRAPHITE,STEEL,.058,.031)
        indicator=mirror([(.167,1.484),(.217,1.469),(.228,1.448),(.178,1.460)],s)
        stamp(K,A,front,indicator,SEAL,STEEL,.059,.018)
        stamp(K,A,front,A.shrink(indicator,.74),MINT,SILVER,.066,.013)
        screw(K,front,s*.131,1.492,.058,.012)
    absorb=[(-.139,1.388),(-.117,1.422),(.117,1.422),(.139,1.388),(.128,1.318),
            (.091,1.291),(-.091,1.291),(-.128,1.318)]
    mid=[(-.116,1.318),(.116,1.318),(.110,1.249),(.074,1.224),(-.074,1.224),(-.110,1.249)]
    low=[(-.101,1.251),(.101,1.251),(.095,1.169),(.072,1.102),(.044,1.087),
         (-.044,1.087),(-.072,1.103),(-.095,1.169)]
    for i,outline in enumerate((absorb,mid,low)):
        panel(K,A,front,outline,SEAL,STEEL,.051-i*.006,.041)
        panel(K,A,front,A.shrink(outline,.92),GRAPHITE,STEEL,.065-i*.007,.030)
    A.loft([(1.590,.133,.127,0,-.012),(1.645,.125,.117,0,-.015),
            (1.686,.113,.113,0,-.017),(1.718,.106,.109,0,-.017),
            (1.715,.090,.090,0,-.016),(1.640,.094,.098,0,-.015)],
           SEAL,TORSO,'rubber',p=.85,n=26)
    throat=[(-.119,1.657),(-.076,1.633),(-.046,1.609),(.047,1.609),
            (.077,1.632),(.119,1.657),(.133,1.628),(.107,1.592),
            (.057,1.562),(-.057,1.562),(-.106,1.594),(-.132,1.628)]
    panel(K,A,front,throat,SEAL,GRAPHITE,.063,.047,mat='rubber')
    for s in (-1,1):
        route=[front(s*.178,1.517,.051),front(s*.173,1.556,.065),
               front(s*.157,1.603,.052),Vector((s*.150,1.648,.047)),
               Vector((s*.156,1.646,-.042)),back(s*.152,1.601,.049)]
        K.sweep(route,[.013,.015,.015,.013,.013,.014],GRAPHITE,
                TORSO,'rubber',segments=9)
    part('Pale titanium flight yoke and three sternum impact plates')


def systems(K,A,part):
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    for s in (-1,1):
        d=mirror([(.062,1.619),(.160,1.631),(.218,1.580),(.252,1.515),(.250,1.443),
                  (.204,1.363),(.152,1.334),(.112,1.361),(.084,1.446),(.062,1.516)],s)
        panel(K,A,back,d,GRAPHITE,STEEL,.038,.038)
        panel(K,A,back,A.shrink(d,.84),TITANIUM,SILVER,.051,.032)
        seam(K,back,mirror([(.152,1.578),(.173,1.510),(.161,1.440),(.122,1.395)],s),
             .055,STEEL,radius=.0032)
        shell=mirror([(.108,1.361),(.172,1.385),(.221,1.348),(.215,1.276),(.161,1.247),
                      (.119,1.251),(.088,1.292)],s)
        panel(K,A,back,shell,GRAPHITE,STEEL,.035,.036)
    for i,y in enumerate((1.581,1.493,1.405,1.317,1.239,1.164,1.091)):
        panel(K,A,back,octagon(0,y,.056 if i<4 else .048,.035,.014),
              SEAL,STEEL,.047,.037)
    part('Paired dorsal shells and pressure frame closure')

    for s in (-1,1):
        def belt(u,y,d=0):
            return body(s*u,y,d)
        wrap=[(.14,1.098),(.91,1.116),(1.66,1.120),(2.32,1.101),(3.13,1.084),
              (3.13,1.015),(2.29,1.033),(1.62,1.045),(.87,1.041),(.13,1.026)]
        panel(K,A,belt,wrap,GRAPHITE,STEEL,.035,.041,mat='rubber')
        pack=mirror([(.112,1.139),(.175,1.164),(.232,1.130),(.242,1.084),
                     (.221,1.019),(.171,.992),(.117,1.022)],s)
        panel(K,A,front,pack,TITANIUM,SILVER,.051,.049)
        box=octagon(s*.154,1.076,.054,.043,.012)
        panel(K,A,front,box,ORANGE_DARK if s<0 else BLUE,BLUE_EDGE,.071,.037)
        if s<0:
            stamp(K,A,front,octagon(-.156,1.085,.033,.013,.006),MINT,SILVER,.078,.019)
        else:
            stamp(K,A,front,octagon(.159,1.074,.013,.035,.006),GRAPHITE,STEEL,.077,.021)
    panel(K,A,front,octagon(0,1.067,.061,.030,.011),STEEL,SILVER,.054,.043,mat='steel')
    panel(K,A,front,octagon(0,1.067,.040,.020,.008),SEAL,STEEL,.061,.032,mat='steel')
    route=[Vector(p) for p in [(-.210,1.285,.126),(-.257,1.224,.145),(-.287,1.158,.137),
                              (-.291,1.092,.113),(-.257,1.062,.092),(-.216,1.077,.084)]]
    K.sweep(route,[.034,.031,.030,.030,.029,.028],BLUE,TORSO,'rubber',segments=12)
    for a,b in zip(route,route[1:]):
        for t in (.24,.67):
            K.band(a.lerp(b,t),b-a,.031,.030,.009,BLUE_EDGE,TORSO,
                   'rubber',segments=12,bevel=.002,edge=BLUE)
    part('Corrugated side feed, paired flight packs and belt bridge')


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
    K.R.closed_solid(positions,faces,[color]*len(faces),mat,weights,True)
    return surf



def sleeves(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    top=arm_surface(sh,el,s,.112,.088)
    fabric=fit_sleeve(K,side,j,ORANGE,stop=.475,roll=.009)
    def low(u,t,d=0):
        return fabric(u,1+t,d)
    pauldron=[(-.94,.06),(-.58,-.174),(-.01,-.255),(.61,-.265),(1.22,-.224),
              (1.93,-.161),(2.47,.009),(2.54,.268),(2.26,.418),(1.79,.488),
              (1.25,.596),(.73,.571),(.34,.444),(-.19,.365),(-.70,.248)]
    panel(K,A,top,pauldron,SEAL,STEEL,.027,.039,arm)
    panel(K,A,top,A.shrink(pauldron,.93),TITANIUM,SILVER,.044,.028,arm)
    stamp(K,A,top,octagon(.48,.201,.245,.089,.050),GRAPHITE,STEEL,.052,.022,arm)
    for t in (.034,.133,.231,.329):
        rings=[[low(i*math.tau/22,t+dt,d) for i in range(22)] for dt,d in
               ((-.040,.009),(-.030,.017),(.027,.017),(.036,.008))]
        K.solid(rings,[GRAPHITE],elbow,'rubber',smooth=True)
    joint=octagon(1.35,.222,.54,.168,.097)
    panel(K,A,low,joint,SEAL,STEEL,.029,.036,elbow)
    panel(K,A,low,A.shrink(joint,.80),GRAPHITE,STEEL,.042,.026,elbow)
    rings=[[low(i*math.tau/24,t,d) for i in range(24)] for t,d in
           ((.405,.003),(.419,.012),(.463,.012),(.473,.004))]
    K.solid(rings,[SEAL],elbow,'rubber',smooth=True)
    part(('Left' if s>0 else 'Right')+' orange pressure sleeve and small titanium plates')


def model(K,A,shell,part,w):
    chest(K,A,part)
    systems(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)
