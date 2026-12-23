"""Saffron-Trim Robe, cloth/42. The hero and cropped rears establish:
    trailing drape y .659, half width .293, Z +.182 / -.234
    lower torso y 1.084, half width .221, Z +.170 / -.162
    shoulder y 1.486, half width .281, Z +.198 / -.182
    saffron neck y 1.670, half width .123, Z +.115 / -.133
The rear carries an inverted blue fold with a pointed gold hem. The deep
lapis fabric is held by the V-shaped saffron collar and thin trailing
sleeve hems. The loose outer body stops above the existing boots.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#262d46'
SEAL='#344463'
LAPIS='#4168b1'
LAPIS_DARK='#31528e'
LAPIS_EDGE='#6c90cc'
SAFFRON='#ba9966'
SAFFRON_EDGE='#d6ba88'
SAFFRON_DARK='#987b52'
ROWS=[(.652,.325,.224,.240),(.752,.302,.215,.222),(.860,.279,.199,.199),
      (.974,.248,.179,.181),(1.080,.221,.169,.162),(1.164,.212,.169,.161),
      (1.245,.217,.178,.168),(1.334,.241,.190,.176),(1.422,.274,.195,.183),
      (1.496,.283,.192,.182),(1.556,.267,.167,.166),(1.616,.196,.136,.146),
      (1.671,.121,.111,.127)]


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


def mantle_offset(angle, y):
    hem_taper=.130*abs(math.sin(angle))**1.2
    length=.986-2*hem_taper
    height=max(0,y-.666-hem_taper)
    t=min(1,2*height/(length+math.sqrt(length*length+4*hem_taper*height)))
    folds=.023*math.sin(angle*8.1+t*15.2)*math.sin(math.pi*t)**.8
    return .023+folds+.009*math.sin(16*angle+7*t*t)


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


def drape(K,A,shell,part):
    K.solid([[body(i*math.tau/34,y,-.005) for i in range(34)] for y,*_ in ROWS if y>=.974],
            [LAPIS_DARK],TORSO,'cloth',smooth=True)
    def mantle(a,t,d=0):
        # The diagonal folds converge under the right side of the collar.
        y=.666+.986*t
        taper=.130*abs(math.sin(a))**1.2*(1-t)**2
        y+=taper
        return body(a,y,d+mantle_offset(a,y))
    outer=[[mantle(.31+(math.tau-.62)*i/58,t/37)
            for i in range(59)] for t in range(38)]
    shell(outer,LAPIS,lambda p:(-p.x*.035,-.002,-.035*p.z),TORSO,'cloth')
    K.sweep([mantle(a,0,.008) for a in (.31+(math.tau-.62)*i/58 for i in range(59))],
            .008,SAFFRON,TORSO,'cloth',segments=8)
    for side in (-1,1):
        a=.31 if side>0 else math.tau-.31
        K.sweep([mantle(a,i/35,.006) for i in range(36)],.008,
                SAFFRON_DARK,TORSO,'cloth',segments=8,hint=(1,0,0))

    # Front hanging fold, with a real turned edge and held under the collar at the top.
    def front_fold(t,v,d=0):
        y=.671+.929*v+.064*(1-v)**2*abs(t)
        x=.009+.087*(1-v)*(-1)+t*(.106+.128*(1-v))
        out=.040+.022*(1-t*t)*math.sin(v*math.pi)
        return front(x,y,.034+out+.007*math.sin(t*math.tau+v*5)+d)
    shell([[front_fold(2*i/35-1,j/34) for i in range(36)]
           for j in range(35)],LAPIS,lambda p:(0,0,-.013),TORSO,'cloth')
    for t in (-1,1):
        K.sweep([front_fold(t,.963*j/31,.003) for j in range(32)],.010,
                SAFFRON,TORSO,'cloth',segments=8,hint=(1,0,0))
    K.sweep([front_fold(2*i/32-1,0,.003) for i in range(33)],.0078,
            SAFFRON,TORSO,'cloth',segments=8)
    part('Continuous lapis mantle with a deep gathered front fold')

    collar=[(-.133,1.701),(-.093,1.680),(-.069,1.638),(-.027,1.595),
            (0,1.569),(.035,1.618),(.075,1.651),(.099,1.698),(.131,1.702),
            (.140,1.646),(.096,1.599),(.060,1.561),(0,1.520),
            (-.055,1.557),(-.100,1.603),(-.144,1.652)]
    stamp(K,A,front,collar,SAFFRON_DARK,SAFFRON_EDGE,.058,.042,mat='cloth',refine=True)
    stamp(K,A,front,A.shrink(collar,.94),SAFFRON,SAFFRON_EDGE,.068,.033,
          mat='cloth',refine=True)
    x=[(-.010,1.540),(.049,1.545),(.055,1.423),(.049,1.257),(.031,1.086),
       (.025,.814),(-.019,.795),(-.032,1.089),(-.030,1.247),(-.023,1.430)]
    def ribbon_surface(x,y,d=0):
        v=max(0,min(1,(y-.674)/.929))
        t=(x-.009+.087*(1-v))/(.106+.128*(1-v))
        return front(x,y,.074+.022*(1-t*t)*math.sin(v*math.pi)+.007*math.sin(t*math.tau+v*5)+d)
    stamp(K,A,ribbon_surface,x,SAFFRON,SAFFRON_EDGE,.008,.022,mat='cloth',refine=True)
    seam(K,ribbon_surface,[(.012,1.500),(.019,1.410),(.015,1.279),(.009,1.153),
                           (.002,1.014),(.001,.834)],.011,SAFFRON_DARK,radius=.0035)
    K.sweep([body(.84+(math.tau-1.68)*i/31,1.665,.019) for i in range(32)],
            [( .012,.021 )]*32,SAFFRON,TORSO,'cloth',segments=9)
    part('Folded V collar and long saffron ribbon')


def rear(K,A,shell,part):
    def backfold(u,t,d=0):
        y=.724+.889*t+.123*abs(u)*(1-t)
        w=.287-.125*t
        x=u*w
        radius=body(math.pi/2,y).x
        a=math.copysign(math.asin(min(.997,(abs(x)/(radius+.030))**(1/.84))),x)
        depth=mantle_offset(math.pi-a,y)
        a=math.copysign(math.asin(min(.997,(abs(x)/(radius+depth))**(1/.84))),x)
        relief=.012+.027*(1-t)**2+.011*(1-u*u)*math.sin(t*14+.9*u)*math.sin(math.pi*t)
        z=body(math.pi-a,y,mantle_offset(math.pi-a,y)+relief+d).z
        return Vector((x,y,z))
    shell([[backfold(2*i/36-1,j/33) for i in range(37)] for j in range(34)],LAPIS_DARK,
          lambda p:(0,0,.032),TORSO,'cloth')
    for u in (-1,1):
        K.sweep([backfold(u,j/30,.001) for j in range(31)],.007,
                LAPIS_EDGE,TORSO,'cloth',segments=8)
    K.sweep([backfold(2*i/34-1,0,.001) for i in range(35)],.008,
            SAFFRON,TORSO,'cloth',segments=8)
    part('Pointed back drape with turned saffron edging')


def sleeve(K,A,part,side,j):
    s=j['sx']
    arm,elbow='arm'+side,'elbow'+side
    dress=fit_sleeve(K,side,j,LAPIS_DARK,.77,.006)
    n=38
    ts=[-.36+1.76*i/29 for i in range(30)]
    def draped(a,t,d=0):
        drop=max(0,t/1.4)
        return dress(a,t+.10*drop**5*math.sin(a),.020+.064*drop**1.9+
                     .010*math.sin(a*5+t*9)+d)
    verts=[draped(i*math.tau/n,t) for t in ts for i in range(n)]
    faces=[list(range(n-1,-1,-1))]
    colors=[LAPIS]
    for r in range(len(ts)-1):
        for i in range(n):
            k=r*n
            q=(i+1)%n
            faces.append((k+i,k+q,k+n+q,k+n+i))
            colors.append(SAFFRON if r==len(ts)-2 else LAPIS)
    faces.append(list(range(len(verts)-n,len(verts))))
    colors.append(LAPIS_DARK)
    weights=[]
    for t in ts:
        amount=max(0,min(1,(t-.87)/.30))
        weights += [{arm:1-amount,elbow:amount}]*n
    K.R.closed_solid(verts,faces,colors,'cloth',weights,True)
    seam(K,dress,[(1.43,-.241),(1.45,-.072),(1.53,.112),(1.50,.316)],
         .035,LAPIS_EDGE,arm,.0033)
    part(('Left' if s>0 else 'Right')+' blue draped bell sleeve and gold edge')


def model(K,A,shell,part,w):
    drape(K,A,shell,part)
    rear(K,A,shell,part)
    for side,j in A.JOINTS.items():
        sleeve(K,A,part,side,j)

