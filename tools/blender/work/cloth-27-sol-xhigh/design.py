"""Iridescent Hood Vest, cloth/27. Front and side estimates:
    hem y .990, half width .219, Z +.164 / -.160
    slanted pockets y 1.186, half width .221, Z +.181 / -.163
    high baffles y 1.479, half width .279, Z +.203 / -.182
    collar flaps y 1.673, half width .118, Z +.111 / -.130
The rear illustration closes as four continuous baffles, bordered by
dark armhole tape and matte side panels. The sheen uses a pale opalescent
vertex finish so its diagonal cyan/lilac shifts survive the GLB export.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#302f49'
SEAL='#41405b'
GRAPHITE='#59617b'
NAVY='#414e76'
NAVY_EDGE='#6b7ca4'
GLINT='#91a8d0'
ICE='#83c3e1'
LILAC='#aa91d5'
PLUM='#654b66'
PLUM_EDGE='#96728f'
STEEL='#919eaf'
ROWS=[(.988,.215,.153,.156),(1.069,.224,.163,.162),(1.156,.219,.166,.158),
      (1.242,.222,.174,.163),(1.334,.243,.185,.174),(1.421,.273,.198,.184),
      (1.496,.284,.189,.180),(1.555,.262,.164,.162),(1.618,.188,.136,.143),
      (1.668,.116,.107,.128)]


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


def puffer(K,A,part):
    K.R.MATERIALS['opalescent_nylon']=(.27,.17,None,0)
    def fabric(u,y,d=0):
        phase=(y-.999)/.135
        puff=.023*abs(math.sin(phase*math.pi))**.65
        seam=.005*math.cos(8*u+5*y)
        matte=1-.58*max(0,(abs(math.sin(u))-.81)/.19)
        return body(u,y,d+.006+puff*matte+seam)
    count=54
    ys=[.991+(1.660-.991)*i/49 for i in range(50)]
    verts=[fabric(i*math.tau/count,y) for y in ys for i in range(count)]
    palette=[K.R.lin(c) for c in (GLINT,ICE,LILAC,'#d3b9dc','#b6dcdf')]
    colors=[]
    for y in ys:
        for i in range(count):
            u=i*math.tau/count
            wave=math.sin(4.1*u+28*y)+.55*math.sin(7.2*u-17*y)
            pearl=math.cos(6.1*u-29*y)
            colors.append(palette[0].lerp(palette[1] if wave>0 else palette[2],
                                         min(.90,abs(wave)*.65))
                          .lerp(palette[4] if pearl>0 else palette[3],.36*abs(pearl)))
    faces=[list(range(count-1,-1,-1))]
    for r in range(len(ys)-1):
        for i in range(count):
            j=(i+1)%count
            k=r*count
            faces.append([k+i,k+j,k+count+j,k+count+i])
    faces.append(list(range(len(verts)-count,len(verts))))
    # The ring winding points outward in game space.
    K.R.piece(verts,faces,('vertex',colors),
              'opalescent_nylon',TORSO,True)
    for s in (-1,1):
        def matte(u,y,d=0):
            return fabric(s*u,y,d)
        stripe=[(1.31,1.391),(1.53,1.408),(1.79,1.388),(1.93,1.265),
                (1.96,1.091),(1.88,1.001),(1.43,1.000),(1.32,1.073),
                (1.30,1.217)]
        stamp(K,A,matte,stripe,SEAL,GRAPHITE,.013,.029,mat='cloth',refine=True)
        armhole=[(.63,1.566),(.94,1.596),(1.38,1.575),(1.80,1.559),(2.19,1.558),
                 (2.42,1.547),(2.32,1.488),(2.06,1.429),(1.79,1.392),
                 (1.52,1.391),(1.23,1.410),(1.01,1.470),(.69,1.502)]
        stamp(K,A,matte,armhole,NAVY,NAVY_EDGE,.020,.029,mat='cloth',refine=True)
        pocket=mirror([(.102,1.246),(.133,1.261),(.153,1.219),(.170,1.156),
                       (.160,1.126),(.133,1.139),(.116,1.194)],s)
        stamp(K,A,front,pocket,NAVY,NAVY_EDGE,.041,.029,mat='cloth',refine=True)
        seam(K,front,mirror([(.122,1.246),(.133,1.216),(.148,1.167),(.150,1.144)],s),
             .046,INK,radius=.0032)
    yoke=[(0,.993),(0,1.135),(0,1.267),(0,1.405),(0,1.546),(0,1.635)]
    seam(K,front,yoke,.035,NAVY,radius=.011)
    seam(K,front,yoke,.044,STEEL,radius=.0036)
    stamp(K,A,front,octagon(0,1.576,.014,.023,.008),STEEL,ICE,.048,.021,mat='steel')
    part('Opalescent baffles, recessed pockets and a slate zipper')


def collar(K,A,shell,part):
    def rim(t,y,w,d=0):
        u=.71+(math.tau-1.42)*t
        return Vector(((w+d)*math.sin(u),y-.042*max(0,math.cos(u)),
                       -.010+(w+d)*math.cos(u)))
    stations=[(1.587,.138),(1.612,.145),(1.653,.135),(1.690,.116),(1.698,.107)]
    shell([[rim(i/32,y,w) for i in range(33)] for y,w in stations],
          LILAC,lambda p:(-p.x*.071,0,-p.z*.065),TORSO,'opalescent_nylon')
    K.sweep([rim(i/32,1.698,.107,.001) for i in range(33)],.011,
            NAVY,TORSO,'cloth',segments=9)
    for s in (-1,1):
        flap=mirror([(.037,1.598),(.077,1.637),(.110,1.681),(.134,1.671),
                     (.143,1.634),(.109,1.585),(.050,1.574)],s)
        stamp(K,A,front,flap,LILAC,ICE,.038,.029,mat='opalescent_nylon',refine=True)
        screw(K,front,s*.083,1.607,.046,.013)
    part('Rimmed opalescent collar with front snap fasteners')


def model(K,A,shell,part,w):
    puffer(K,A,part)
    collar(K,A,shell,part)
    for side,j in A.JOINTS.items():
        cloth=fit_sleeve(K,side,j,PLUM,stop=-.23,roll=.007)
        seam(K,cloth,[(i*math.tau/24,.749) for i in range(25)],
             .007,PLUM_EDGE,'arm'+side,.0044)
        part(('Left' if side=='L' else 'Right')+' short plum undersleeve')

