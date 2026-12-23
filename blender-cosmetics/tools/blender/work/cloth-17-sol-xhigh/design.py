"""Midnight Zip Hoodie, cloth/17. The sheet provides two repeated profiles.
    hem y 1.006, half width .214, Z +.160 / -.162
    torn shirt y 1.243, half width .212, Z +.170 / -.165
    shoulder y 1.499, half width .283, Z +.188 / -.182
    folded hood y 1.669, half width .135, Z +.113 / -.141
The rear is inferred as continuous dark blue fabric beneath the fold.
Open silver zipper edges, pale shoulder inserts and the irregular shirt
openings preserve the sprite. The openings reveal an inner fabric layer.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#242839'
SEAL='#30364b'
NIGHT='#363e59'
NIGHT_EDGE='#53607e'
SHIRT='#464e71'
PALE='#8598c5'
PALE_EDGE='#a7b4d5'
STEEL='#8d98ad'
CORD='#c1c5cc'
ROWS=[(.996,.211,.155,.157),(1.071,.216,.161,.163),(1.154,.210,.163,.160),
      (1.243,.217,.170,.166),(1.327,.239,.182,.171),(1.416,.271,.195,.179),
      (1.490,.285,.191,.181),(1.554,.266,.166,.162),(1.619,.194,.135,.141),
      (1.667,.121,.109,.128)]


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


def hem_gap(y):
    body_opening=.061*math.exp(-((y-1.258)/.147)**2)
    return .21+.10*math.cos((y-1.033)*8)+.16*max(0,(y-1.470)/.18)+body_opening


def jacket(K,A,shell,part):
    K.solid([[cloth_body(i*math.tau/30,y,-.022) for i in range(30)] for y,*_ in ROWS],
            [SHIRT],TORSO,'cloth',smooth=True)
    boundary=[(-.076,1.589),(.072,1.589),(.141,1.551),(.161,1.347),
              (.125,1.204),(.118,1.098),(.090,1.067),(-.090,1.067),
              (-.117,1.100),(-.127,1.205),(-.162,1.348),(-.139,1.549)]
    cuts=[
        [(.004,1.302),(.025,1.285),(.039,1.253),(.044,1.224),(.041,1.188),
         (.031,1.180),(.016,1.209),(.006,1.248),(-.003,1.278)],
        [(.019,1.370),(.042,1.349),(.053,1.323),(.057,1.296),
         (.042,1.312),(.023,1.338),(.015,1.357)],
        [(-.068,1.199),(-.037,1.183),(-.015,1.155),(-.022,1.140),
         (-.041,1.147),(-.064,1.164),(-.078,1.181)],
    ]
    vertices=[]
    region=[]
    for outline in [boundary]+cuts:
        region.append(list(range(len(vertices),len(vertices)+len(outline))))
        vertices.extend(Vector(p) for p in outline)
    for i in range(11):
        for j in range(17):
            vertices.append(Vector((-.151+.029*i,1.079+.031*j)))
    uv,_,tris,_,_,face_ids=delaunay_2d_cdt(vertices,[],region,1,1e-6)
    kept=[tri for tri,ids in zip(tris,face_ids) if ids==[0]]
    K.R.piece([cloth_face(x,y,-.009) for x,y in uv],kept,SHIRT,'cloth',TORSO,True)
    for path in cuts:
        stamp(K,A,cloth_face,A.shrink(path,.83),PALE,PALE_EDGE,-.009,.076,
              mat='cloth',refine=True)
        seam(K,cloth_face,path+[path[0]],-.004,NIGHT_EDGE,radius=.0024)
        cx=sum(x for x,y in path)/len(path)
        cy=sum(y for x,y in path)/len(path)
        for x,y in path[::2]:
            tip=(x+(cx-x)*.28,y+(cy-y)*.25)
            seam(K,cloth_face,[(x,y),tip],-.004,PALE_EDGE,radius=.0011)
    def coat(t,y,d=0):
        gap=hem_gap(y)
        return cloth_body(gap+t*(math.tau-2*gap),y,d)
    rows=[[coat(i/36,1.004+.652*j/28,.013) for i in range(37)] for j in range(29)]
    shell(rows,NIGHT,lambda p:(-p.x*.027,0,-p.z*.033),TORSO,'cloth')
    for end in (0,1):
        route=[coat(end,1.011+.632*i/24,.019) for i in range(25)]
        K.sweep(route,.007,INK,TORSO,'cloth',segments=8)
        K.sweep([p+Vector((0,0,.006)) for p in route],.0028,STEEL,TORSO,'steel',segments=7)
        for i in range(1,25,2):
            p=route[i]+Vector((0,0,.006))
            K.rod(p+Vector((-.006,0,0)),p+Vector((.006,0,0)),.0024,.0023,
                  STEEL,TORSO,'steel',segments=6,bevel=.0004)
    for s in (-1,1):
        pocket=mirror([(.083,1.216),(.121,1.227),(.150,1.188),(.199,1.152),
                       (.204,1.098),(.153,1.084),(.098,1.086)],s)
        stamp(K,A,cloth_face,pocket,NIGHT,NIGHT_EDGE,.022,.018,mat='cloth',refine=True)
        seam(K,cloth_face,mirror([(.123,1.216),(.146,1.180),(.179,1.156)],s),
             .026,INK,radius=.003)
    seam(K,coat,[(t,1.061) for t in (i/32 for i in range(33))],
         .017,NIGHT_EDGE,radius=.003)
    part('Open midnight jacket, twin zipper tracks and cut shirt layer')


def hood(K,A,shell,part):
    rows=[(1.563,.118,.128,.143,-.019,-.014),
          (1.586,.152,.122,.173,-.032,-.019),
          (1.610,.169,.114,.185,-.046,-.005),
          (1.634,.171,.108,.186,-.057,.025),
          (1.650,.153,.085,.174,-.057,.035)]
    def fold(row,t,depth=0):
        y,w,f,r,z,rise=row
        a=.73+(math.tau-1.46)*t
        c=math.cos(a)
        tuck=.005*math.sin(a*6)*max(0,-c)
        return Vector(((w+depth)*math.sin(a),y+rise*max(0,-c)-.033*max(0,c),
                       z+c*((f if c>0 else r)+depth+tuck)))
    shell([[fold(row,i/32) for i in range(33)] for row in rows],NIGHT,
          lambda p:(-p.x*.035,-.012,-p.z*.035),TORSO,'cloth')
    K.sweep([fold(rows[-1],i/32,.004) for i in range(33)],.013,
            NIGHT_EDGE,TORSO,'cloth',segments=8)
    for s in (-1,1):
        x=s*.110
        y=1.613
        stamp(K,A,cloth_face,octagon(x,y,.016,.017,.009),INK,STEEL,
              .035,.022,mat='steel')
        route=[cloth_face(x,y,.035),cloth_face(x+s*.013,1.556,.046),
               cloth_face(x+s*.014,1.506,.036),cloth_face(x+s*.012,1.439,.028),
               cloth_face(x+s*.017,1.389,.027)]
        K.sweep(route,.007,CORD,TORSO,'cloth',segments=8)
        K.rod(route[-1]+Vector((0,.007,0)),route[-1]+Vector((0,-.010,0)),.007,.0065,
              STEEL,TORSO,'steel',segments=8,bevel=.0016)
    lock=octagon(0,1.057,.062,.027,.013)
    stamp(K,A,cloth_face,lock,STEEL,CORD,.019,.058,mat='steel',refine=True)
    stamp(K,A,cloth_face,A.shrink(lock,.73),INK,NIGHT_EDGE,.027,.026,mat='steel',refine=True)
    part('Folded midnight hood, drawcords and waist clasp')


def sleeve(K,A,part,side,j):
    s=j['sx']
    arm,elbow='arm'+side,'elbow'+side
    cloth=fit_sleeve(K,side,j,NIGHT,stop=.80,roll=.010)
    patch=[(-.99,.050),(-.62,-.142),(-.09,-.245),(.59,-.273),(1.16,-.258),
           (1.82,-.181),(2.36,-.044),(2.57,.157),(2.33,.390),(1.79,.490),
           (1.10,.614),(.47,.510),(-.08,.437),(-.65,.279)]
    stamp(K,A,cloth,patch,PALE,PALE_EDGE,.013,.022,arm,'cloth',refine=True)
    seam(K,cloth,[(-.51,.353),(.09,.431),(.63,.534),(1.10,.582),
                  (1.68,.510),(2.14,.404)],.015,NIGHT_EDGE,arm,.0025)
    K.solid([[cloth(i*math.tau/32,t,d+.0015*(i%2)) for i in range(32)]
             for t,d in ((1.610,-.003),(1.639,.010),(1.775,.013),(1.801,.007))],
            [PALE if s<0 else INK],elbow,'cloth',smooth=True)
    part(('Left' if s>0 else 'Right')+' cloth sleeve and pale shoulder insert')


def model(K,A,shell,part,w):
    jacket(K,A,shell,part)
    hood(K,A,shell,part)
    for side,j in A.JOINTS.items():
        sleeve(K,A,part,side,j)

