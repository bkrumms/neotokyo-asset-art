"""Blue Moto Jacket, cloth/2. Front and profile give the following fit:
    hem y 1.014, width .214, Z +.156 / -.157
    waist y 1.230, width .218, Z +.170 / -.162
    pockets y 1.472, width .278, Z +.193 / -.175
    collar y 1.666, width .113, Z +.107 / -.120
A continuous shoulder seam closes the jacket across the blue upper back.
The two russet shoulder appliques, copper zipper and black pocket welts
preserve the source placement. The sleeves taper into the Citizen gloves.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#222f41'
SEAL='#344358'
STEEL='#73869b'
BLUE='#366fa6'
BLUE_EDGE='#6896bd'
BLUE_DARK='#2e5073'
RUSSET='#8c565a'
RUSSET_EDGE='#ad7371'
COPPER='#b68568'
BRASS='#d2a58b'
ROWS=[(1.001,.206,.149,.151),(1.071,.216,.157,.157),(1.158,.213,.162,.157),
      (1.249,.222,.170,.165),(1.334,.242,.179,.171),(1.426,.272,.192,.181),
      (1.506,.285,.184,.176),(1.563,.254,.160,.158),(1.622,.181,.129,.133),
      (1.666,.108,.104,.114)]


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


def jacket(K,A,part):
    ys=[1.002+(1.661-1.002)*i/28 for i in range(29)]
    K.solid([[cloth_body(i*math.tau/42,y) for i in range(42)] for y in ys],
            [BLUE],TORSO,'leather',smooth=True)
    for s in (-1,1):
        def torso_side(u,y,d=0):
            return cloth_body(s*u,y,d)
        hem=[(.22,1.077),(.67,1.073),(1.43,1.084),(1.98,1.083),(2.62,1.074),
             (3.14,1.065),(3.14,1.005),(2.55,1.001),(1.80,1.006),
             (1.09,1.009),(.48,1.004),(.22,1.010)]
        stamp(K,A,torso_side,hem,BLUE_DARK,BLUE_EDGE,.008,.024,mat='leather',refine=True)
        seam(K,torso_side,[(.25,1.072),(.80,1.068),(1.44,1.077),(2.07,1.077),(2.66,1.069),(3.11,1.061)],
             .011,SEAL,radius=.0022)
        seam(K,torso_side,[(.18,1.626),(.58,1.607),(1.02,1.589),(1.38,1.550),
                           (1.8,1.568),(2.27,1.572),(2.72,1.561),(3.14,1.555)],
             .004,BLUE_DARK,radius=.0035)
        seam(K,torso_side,[(1.31,1.549),(1.23,1.487),(1.31,1.387),(1.48,1.299),
                           (1.54,1.198),(1.48,1.091)],.006,BLUE_DARK,radius=.0027)
        welt=mirror([(.061,1.463),(.170,1.479),(.207,1.475),(.215,1.449),
                     (.176,1.445),(.064,1.437)],s)
        stamp(K,A,cloth_face,welt,BLUE_DARK,SEAL,.012,.014,mat='leather',refine=True)
        seam(K,cloth_face,mirror([(.069,1.449),(.137,1.457),(.201,1.464)],s),
             .016,INK,radius=.0032)
        pocket=mirror([(.141,1.268),(.155,1.274),(.183,1.153),(.176,1.130),(.160,1.144)],s)
        stamp(K,A,cloth_face,pocket,SEAL,BLUE_DARK,.010,.015,mat='leather',refine=True)
        seam(K,cloth_face,mirror([(.151,1.259),(.162,1.213),(.172,1.166),(.169,1.141)],s),
             .013,COPPER,radius=.0025)
        stamp(K,A,cloth_face,mirror(octagon(.153,1.250,.008,.016,.006),s),
              COPPER,BRASS,.016,.015,mat='steel')
    A.loft([(1.600,.123,.118,0,-.010),(1.642,.120,.116,0,-.011),
            (1.683,.108,.106,0,-.012),(1.708,.106,.103,0,-.014),
            (1.707,.091,.088,0,-.013),(1.639,.094,.093,0,-.012)],
           BLUE_DARK,TORSO,'leather',p=.84,n=26)
    placket=[(0,1.022),(0,1.086),(-.004,1.189),(-.004,1.286),(-.003,1.373),
             (-.005,1.474),(-.016,1.561),(-.017,1.638)]
    teeth=[]
    for (x0,y0),(x1,y1) in zip(placket,placket[1:]):
        steps=math.ceil((y1-y0)/.015)
        teeth.extend((x0+(x1-x0)*i/steps,y0+(y1-y0)*i/steps) for i in range(steps))
    track=teeth+placket[-1:]
    seam(K,cloth_face,track,.009,BLUE_DARK,radius=.008)
    K.sweep([cloth_face(x,y,.015) for x,y in track],.0047,COPPER,TORSO,
            'steel',segments=7,end='flat')
    for i,(x,y) in enumerate(teeth):
        tooth=octagon(x,y,.0048,.0024,.0014)
        stamp(K,A,cloth_face,tooth,BRASS if i%3==0 else COPPER,
              COPPER,.021,.011,mat='steel')
    stamp(K,A,cloth_face,octagon(-.016,1.602,.011,.024,.007),COPPER,BRASS,
          .024,.022,mat='steel')
    K.rod((-.017,1.675,.090),(-.017,1.675,.112),.011,.009,COPPER,
          TORSO,'steel',segments=12,bevel=.002,edge=BRASS)
    part('Fitted blue leather body with copper zipper and inset pockets')


def sleeve(K,A,part,side,j):
    surf=fit_sleeve(K,side,j,BLUE,stop=.79,roll=.008,mat='leather')
    arm,elbow='arm'+side,'elbow'+side
    applique=[(-1.02,.043),(-.72,-.171),(-.24,-.267),(.45,-.295),(1.12,-.274),
              (1.82,-.198),(2.35,-.056),(2.59,.182),(2.42,.356),(2.02,.476),
              (1.61,.545),(.95,.572),(.39,.507),(-.22,.403),(-.76,.242)]
    stamp(K,A,surf,applique,RUSSET,RUSSET_EDGE,.010,.020,arm,'leather',refine=True)
    seam(K,surf,[(-.86,.150),(-.53,.338),(.09,.455),(.69,.534),
                 (1.25,.544),(1.87,.476),(2.36,.345)],
         .014,'#5e3d49',arm,.0023)
    seam(K,surf,[(-.76,.394),(-.65,.540),(-.53,.699),(-.49,.850)],
         .005,BLUE_DARK,arm,.0028)
    seam(K,surf,[(-.49,1.080),(-.40,1.269),(-.29,1.487),(-.31,1.638)],
         .006,BLUE_DARK,elbow,.0027)
    turns=[[surf(i*math.tau/24,t,d) for i in range(24)]
           for t,d in ((1.59,-.005),(1.63,.014),(1.76,.013),(1.789,.008))]
    K.solid(turns,[BLUE_DARK],elbow,'leather',smooth=True)
    stamp(K,A,surf,octagon(1.33,1.711,.095,.039,.026),COPPER,BRASS,.021,.015,
          elbow,'steel')
    part(('Left' if side=='L' else 'Right')+' russet shoulder applique and buttoned sleeve')


def model(K,A,shell,part,w):
    jacket(K,A,part)
    for side,j in A.JOINTS.items():
        sleeve(K,A,part,side,j)

