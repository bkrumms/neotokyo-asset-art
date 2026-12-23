"""Fixer Longcoat, cloth/15. Collar and sleeves traced from the front and
profile. Rear tail overlap follows the rear illustration.
    hem y .503, half width .339, Z +.236 / -.268
    waist y 1.115, half width .206, Z +.161 / -.158
    chest y 1.463, half width .278, Z +.197 / -.181
    collar y 1.668, half width .117, Z +.111 / -.126
Wine coat, dark blue collar and cuffs, asymmetric brass buttons and angled
gold chest marks preserve the icon. A front gap and rear vent leave room
for the Citizen legs as the upper half turns.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#2b243b'
SEAL='#472f4b'
GRAPHITE='#504358'
WINE='#9d4471'
WINE_EDGE='#ba6991'
WINE_DARK='#773851'
BLUE='#344b78'
BLUE_EDGE='#647fab'
LILAC='#aaa0c5'
LILAC_EDGE='#c8bde1'
GOLD='#ad8e57'
GOLD_EDGE='#d9b981'
STEEL='#817c8c'
ROWS=[(.492,.352,.246,.273),(.624,.330,.236,.248),(.758,.301,.223,.229),
      (.902,.276,.205,.202),(1.032,.219,.168,.166),(1.129,.207,.162,.160),
      (1.220,.211,.167,.164),(1.319,.241,.183,.175),(1.411,.277,.195,.180),
      (1.490,.286,.193,.179),(1.548,.268,.164,.160),(1.615,.197,.140,.145),
      (1.668,.120,.112,.127)]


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


def coat_surface(s,t,y,d=0):
    start=.36+.42*max(0,1-(y-.50)*1.5)+.34*max(0,(y-1.496)/.162)
    end=math.pi-.056*max(0,1-(y-.50)*2.25)
    angle=s*(start+(end-start)*t)
    folds=.012*math.sin(t*14+y*8)*max(0,(1.17-y)/.67)
    back_allowance=.013*max(0,-math.cos(angle))*math.exp(-((y-1.214)/.128)**2)
    return cloth_body(angle,y,folds+back_allowance+d)


def coat(K,A,part):
    K.solid([[body(i*math.tau/32,y,-.011) for i in range(32)]
             for y,*_ in ROWS if y>=1.032],[LILAC],TORSO,'cloth',smooth=True)
    base=[(-.096,1.624),(.094,1.624),(.137,1.515),(.099,1.309),
          (.075,1.149),(.068,1.069),(-.069,1.069),(-.080,1.153),
          (-.098,1.312),(-.136,1.518)]
    stamp(K,A,cloth_face,base,LILAC,LILAC_EDGE,.009,.025,mat='cloth',refine=True)

    for s in (-1,1):
        n=32
        y_rows=[.501+1.152*i/40 for i in range(41)]
        layer=len(y_rows)*n
        verts=[coat_surface(s,i/(n-1),y,d) for d in (.013,.002) for y in y_rows for i in range(n)]
        faces=[]
        colors=[]
        for r in range(len(y_rows)-1):
            for q in range(n-1):
                i=r*n+q
                quad=[i,i+1,i+n+1,i+n]
                faces.extend([quad,[v+layer for v in reversed(quad)]])
                colors.extend([WINE,WINE_DARK])
        border=list(range(n))+[n*r+n-1 for r in range(1,len(y_rows))]
        border+=list(range(layer-2,layer-n-1,-1))+[n*r for r in range(len(y_rows)-2,0,-1)]
        for a,b in zip(border,border[1:]+border[:1]):
            faces.append([a,b,b+layer,a+layer])
            colors.append(WINE_EDGE)
        weights=[]
        for p in verts:
            w=max(0,min(1,(p.y-1.02)/.35))
            w=w*w*(3-2*w)
            weights.append({TORSO:w,'hips':1-w})
        K.R.closed_solid(verts,faces,colors,'cloth',weights,True)
        # Decorative seams only on upper torso, where their rigid anchor is shared with the body.
        def seat(u,y,d=0):
            return coat_surface(s,u,y,d)
        seam(K,seat,[(.34,1.332),(.398,1.403),(.357,1.516),(.299,1.616)],
             .016,WINE_DARK,radius=.0025)
        seam(K,seat,[(.95,1.434),(.94,1.469),(.924,1.515),(.898,1.569),(.877,1.618)],
             .015,WINE_DARK,radius=.0023)
    part('Shaped magenta longcoat with an articulated open split')


def details(K,A,part):
    for s in (-1,1):
        lapel=mirror([(.101,1.674),(.153,1.674),(.218,1.618),(.247,1.571),
                      (.206,1.550),(.185,1.576),(.190,1.521),(.126,1.465),
                      (.084,1.436),(.078,1.479),(.096,1.547)],s)
        stamp(K,A,cloth_face,lapel,BLUE,BLUE_EDGE,.026,.026,mat='cloth',refine=True)
        collar=mirror([(.015,1.606),(.048,1.640),(.096,1.669),
                       (.104,1.642),(.064,1.566),(.037,1.564)],s)
        stamp(K,A,cloth_face,collar,LILAC,LILAC_EDGE,.037,.025,
              mat='cloth',refine=True)
        for x,y in ((.151,1.581),(.181,1.612)):
            mark=octagon(s*x,y,.014,.019,.007)
            stamp(K,A,cloth_face,mark,GOLD,GOLD_EDGE,.041,.019,mat='gold')
        for i in range(2):
            y=1.413-i*.054
            chevron=mirror([(.129,y+.031),(.189,y+.006),(.243,y-.033),
                            (.251,y-.057),(.204,y-.043),(.143,y-.008)],s)
            stamp(K,A,cloth_face,chevron,GOLD,GOLD_EDGE,.021,.013,
                  mat='cloth',refine=True)
        pocket=mirror([(.122,1.183),(.162,1.183),(.188,1.178),(.193,1.153),
                       (.163,1.151),(.123,1.155)],s)
        stamp(K,A,cloth_face,pocket,BLUE,BLUE_EDGE,.025,.021,
              mat='cloth',refine=True)
    tie=[(-.025,1.588),(.024,1.588),(.037,1.557),(.025,1.533),(.034,1.456),
         (.039,1.327),(.001,1.284),(-.039,1.329),(-.034,1.454),(-.023,1.532)]
    stamp(K,A,cloth_face,tie,BLUE,BLUE_EDGE,.027,.024,mat='cloth',refine=True)
    stamp(K,A,cloth_face,octagon(0,1.575,.030,.019,.011),GOLD,GOLD_EDGE,.040,.022,mat='gold')
    tie_bar=[(-.027,1.470),(.028,1.468),(.029,1.461),(.011,1.457),
             (.008,1.450),(.002,1.451),(.003,1.459),(-.027,1.463)]
    stamp(K,A,cloth_face,tie_bar,GOLD,GOLD_EDGE,.040,.041,mat='gold',refine=True)
    for y in (1.486,1.404,1.317,1.226,1.139):
        screw(K,cloth_face,-.109,y,.021,.0125)
    K.sweep([body(.80+(math.tau-1.60)*i/31,1.658,.015) for i in range(32)],
            .009,BLUE,TORSO,'cloth',segments=8)
    part('Blue lapels, gold chevrons and a violet dress shirt')


def sleeves(K,A,part,side,j):
    s=j['sx']
    arm,elbow='arm'+side,'elbow'+side
    cloth=fit_sleeve(K,side,j,WINE,.79,.008)
    patch=[(-.92,.023),(-.58,-.189),(-.16,-.271),(.44,-.289),(1.04,-.277),
           (1.68,-.198),(2.29,-.059),(2.52,.110),(2.37,.298),(1.88,.374),
           (1.26,.508),(.67,.430),(.12,.368),(-.51,.249)]
    stamp(K,A,cloth,patch,BLUE,BLUE_EDGE,.016,.026,arm,'cloth',refine=True)
    for t in (.479,.667):
        chevron=[(-.45,t-.059),(.14,t-.046),(.69,t+.018),(1.27,t+.103),
                  (1.75,t+.032),(2.29,t-.030),(2.29,t+.042),(1.76,t+.110),
                  (1.26,t+.174),(.69,t+.094),(.14,t+.026),(-.49,t+.009)]
        stamp(K,A,cloth,chevron,GOLD,GOLD_EDGE,.014,.014,arm,'cloth',refine=True)
    K.solid([[cloth(i*math.tau/28,t,d) for i in range(28)] for t,d in
             ((1.617,-.003),(1.636,.015),(1.773,.015),(1.795,.008))],
            [BLUE],elbow,'cloth',smooth=True)
    stamp(K,A,cloth,octagon(1.50,1.714,.11,.045,.031),GOLD,GOLD_EDGE,
          .027,.017,elbow,'gold')
    part(('Left' if s>0 else 'Right')+' chevron sleeve and dark blue cuff')


def model(K,A,shell,part,w):
    coat(K,A,part)
    details(K,A,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

