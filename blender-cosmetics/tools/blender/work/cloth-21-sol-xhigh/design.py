"""Teal Sash Kimono, cloth/21. Front and profile landmark estimates:
    cropped outer hem y .667, half width .293, Z +.203 / -.227
    obi y 1.080, half width .219, Z +.170 / -.162
    crossing folds y 1.453, half width .267, Z +.193 / -.175
    tucked collar y 1.663, half width .115, Z +.111 / -.124
The rear closes with an unbroken rose back over its gathered teal obi.
Dusty rose bell sleeves, crossed dark teal fabric and the silver cord
medallion follow the sprite. The separate trousers remain Citizen legs.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
ROSE='#9e777a'
ROSE_EDGE='#bc9899'
ROSE_DARK='#74555b'
TEAL='#315d6d'
TEAL_EDGE='#789aa0'
TEAL_DARK='#284956'
SASH='#82545a'
SASH_EDGE='#b18180'
SILVER='#b1b7b7'
STEEL='#7c8a8e'
ROWS=[(.647,.322,.228,.241),(.752,.304,.220,.224),(.864,.278,.200,.200),
      (.977,.247,.183,.181),(1.079,.217,.169,.160),(1.161,.209,.164,.160),
      (1.241,.213,.173,.162),(1.334,.238,.184,.173),(1.422,.272,.193,.181),
      (1.496,.281,.190,.176),(1.555,.264,.163,.160),(1.618,.192,.137,.143),
      (1.667,.118,.111,.126)]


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


def torso(K,A,part):
    K.solid([[body(i*math.tau/32,y,-.006) for i in range(32)] for y,*_ in ROWS if y>=.977],
            [TEAL_DARK],TORSO,'cloth',smooth=True)
    chest=[(-.118,1.655),(-.184,1.586),(-.180,1.434),(-.153,1.234),(-.132,1.151),
           (.132,1.151),(.161,1.237),(.181,1.427),(.189,1.583),(.118,1.655),
           (.064,1.602),(0,1.527),(-.061,1.599)]
    stamp(K,A,cloth_face,chest,TEAL,TEAL_DARK,.021,.045,mat='cloth',refine=True)
    underwrap=[(-.120,1.662),(-.100,1.676),(-.051,1.605),(-.004,1.551),(.075,1.490),
               (.105,1.428),(.074,1.416),(.013,1.467),(-.067,1.552),(-.119,1.630)]
    overwrap=[(.100,1.676),(.126,1.653),(.096,1.584),(.048,1.520),(-.014,1.458),
              (-.082,1.380),(-.144,1.297),(-.160,1.327),(-.111,1.426),(-.037,1.510),
              (.039,1.585)]
    stamp(K,A,cloth_face,underwrap,TEAL_DARK,TEAL_EDGE,.035,.052,mat='cloth',refine=True)
    stamp(K,A,cloth_face,overwrap,TEAL_DARK,TEAL_EDGE,.043,.052,mat='cloth',refine=True)
    for i in range(3):
        y=1.185+i*.052
        seam(K,cloth_face,[(-.110,y+.004),(-.055,y+.013),(.016,y+.026),(.099,y+.055)],
             .020,TEAL_DARK,radius=.003)
    K.sweep([body(.73+(math.tau-1.46)*i/29,1.664,.016) for i in range(30)],
            .011,TEAL_EDGE,TORSO,'cloth',segments=8)
    K.solid([[body(i*math.tau/68,y,d) for i in range(68)]
             for y,d in ((1.002,.008),(1.014,.042),(1.034,.049),(1.049,.045),
                         (1.071,.052),(1.085,.046),(1.102,.048),(1.111,.044),(1.124,.009))],
            [TEAL],TORSO,'cloth',smooth=True)
    strap=[(-.126,1.122),(.125,1.122),(.132,1.168),(.119,1.178),(-.123,1.178),(-.135,1.164)]
    stamp(K,A,cloth_face,strap,SASH,SASH_EDGE,.036,.044,mat='cloth',refine=True)
    for i in range(17):
        x=-.108+i*.0135
        seam(K,cloth_face,[(x,1.139),(x+.001,1.169)],.036,SASH_EDGE,radius=.0024)
    knot=[(-.067,1.114),(.053,1.114),(.081,1.089),(.065,1.040),
          (.018,1.028),(-.065,1.048),(-.087,1.071)]
    stamp(K,A,cloth_face,knot,TEAL_DARK,TEAL_EDGE,.070,.041,mat='cloth',refine=True)
    stamp(K,A,cloth_face,A.shrink(knot,.78),TEAL,TEAL_EDGE,.078,.031,
          mat='cloth',refine=True)
    for s in (-1,1):
        cord=[cloth_face(x*s,y,d) for x,y,d in
              ((0,1.215,.053),(.058,1.245,.042),(.106,1.273,.033),(.167,1.298,.010))]
        K.sweep(cord,.0057,SILVER,TORSO,'steel',segments=8,end='flat')
    medal=[(.047*math.cos(i*math.tau/22),1.225+.047*math.sin(i*math.tau/22))
           for i in range(22)]
    stamp(K,A,cloth_face,medal,STEEL,SILVER,.058,.050,mat='steel',refine=True)
    stamp(K,A,cloth_face,A.shrink(medal,.80),SILVER,'#d9dede',.067,.022,mat='steel')
    for x in (-.010,.013):
        seam(K,cloth_face,[(x,1.199),(x*1.2,1.153),(x*.9,1.124)],.042,
             SILVER,radius=.0048)
    part('Crossed teal tunic, gathered obi and silver cord medallion')


def lower_front_clearance(angle,y):
    weight=max(0,min(1,(.940-y)/.252))
    return .061*max(0,math.cos(angle))**2.6*weight*weight*(3-2*weight)


def rose_layer(K,shell,part):
    def cloth(u,t,d=0):
        gap=.47+.24*(1-t)+.16*t**3
        a=gap+(math.tau-2*gap)*u
        y=.654+.998*t
        tooth=(.037*math.sin(u*math.tau*13)**7+.024*math.sin(u*math.tau*7))*(1-t)**11
        y+=tooth
        fold=(.009+.009*(1-t))*math.cos(22*a+2.3*y)
        p=body(a,y,d+.020+fold)
        p.z+=lower_front_clearance(a,y)
        return p
    rows=[[cloth(i/61,j/39) for i in range(62)] for j in range(40)]
    shell(rows,ROSE,lambda p:(-p.x*.033,-.002,-p.z*.035),TORSO,'cloth')
    for t in (0,1):
        K.sweep([cloth(t,i/31,.003) for i in range(32)],.006,
                ROSE_EDGE,TORSO,'cloth',segments=8)
    K.sweep([cloth(i/61,.002,-.004) for i in range(62)],.004,
            ROSE_DARK,TORSO,'cloth',segments=6)
    K.sweep([cloth(.5,i/27,.004) for i in range(28)],.0031,
            ROSE_DARK,TORSO,'cloth',segments=7)
    part('Dusty rose mantle with tapered ragged hem')


def pleated_skirt(K,part):
    around=112
    heights=(.587,.606,.644,.700,.774,.858,.944,1.011,1.055,1.083)
    rings=[]
    for y in heights:
        layer=[]
        for i in range(around):
            a=i*math.tau/around
            phase=(i%7)/7
            tooth=phase if phase<.72 else (1-phase)*2.57
            depth=-.017+.027*tooth*max(0,min(1,(1.083-y)/.34))
            kick=.021*abs(math.sin(a))*(1-min(1,(y-.587)/.13))
            p=body(a,y+kick,depth)
            p.z+=lower_front_clearance(a,p.y)
            layer.append(p)
        rings.append(layer)
    K.solid(rings,[TEAL_DARK],TORSO,'cloth',smooth=True)
    part('Teal knife pleats beneath the rose mantle')


def sleeves(K,A,part,side,j):
    s=j['sx']
    cloth=fit_sleeve(K,side,j,TEAL_DARK,.75,.007)
    arm,elbow='arm'+side,'elbow'+side
    n=40
    times=[-.35+1.85*i/29 for i in range(30)]
    def outer(a,t,d=0):
        flare=.014+.073*max(0,t/1.5)**2
        toe=.058*max(0,(t-1.1)/.4)*math.sin(a)
        fringe=.033*max(0,(t-1.30)/.20)*math.sin(a*8)
        return cloth(a,t+toe+fringe,flare+.008*math.sin(a*5+t*13)+d)

    verts=[]
    weights=[]
    for t in times:
        blend=max(0,min(1,(t-.87)/.30))
        for i in range(n):
            a=i*math.tau/n
            verts.append(outer(a,t))
            weights.append({arm:1-blend,elbow:blend})
    faces=[list(range(n-1,-1,-1))]
    colors=[ROSE]
    for k in range(len(times)-1):
        for i in range(n):
            base=k*n
            nxt=(i+1)%n
            faces.append([base+i,base+nxt,base+n+nxt,base+n+i])
            colors.append(ROSE if k<27 else ROSE_DARK)
    faces.append(list(range(len(verts)-n,len(verts))))
    colors.append(ROSE_DARK)
    K.R.closed_solid(verts,faces,colors,'cloth',weights,True)
    seam(K,outer,[(1.62+.044*math.cos(t*6),t) for t in
                 (-.260,-.180,-.100,-.020,.060,.140,.220,.300,.380,.460,.540,.620)],
         .002,ROSE_EDGE,arm,.0035)
    part(('Left' if s>0 else 'Right')+' bell sleeve with irregular lining edge')


def model(K,A,shell,part,w):
    pleated_skirt(K,part)
    torso(K,A,part)
    rose_layer(K,shell,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

