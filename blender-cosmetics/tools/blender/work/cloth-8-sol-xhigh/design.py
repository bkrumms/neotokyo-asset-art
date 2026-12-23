"""Crossbelt Duster, cloth/8. Section approximations from the hero:
    torn hem y .967, half width .272, front .179, rear .180
    belt y 1.061, half width .246, front .179, rear .177
    pouch y 1.456, half width .277, front .194, rear .175
    collar y 1.656, half width .121, front .110, rear .123
The sheet has no rear. The diagonal belt loops behind the sleeveless canvas
and returns near the waist. Raw stone canvas, a wide russet cross strap
and brass keepers identify the garment. Both upper arms remain bare.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#302b2a'
SEAL='#51483f'
STONE='#a39b84'
STONE_EDGE='#c3bba2'
STONE_DARK='#766e60'
HIDE='#66503f'
HIDE_EDGE='#967b62'
GOLD='#ac8852'
GOLD_EDGE='#ceb17c'
STEEL='#8e8a7f'
ROWS=[(.958,.272,.179,.180),(1.071,.246,.179,.177),(1.156,.217,.169,.164),
      (1.247,.219,.177,.166),(1.332,.243,.186,.173),(1.416,.270,.197,.179),
      (1.489,.279,.192,.177),(1.549,.256,.167,.162),(1.615,.183,.132,.141),
      (1.663,.117,.109,.125)]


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
    K.rod(surf(x, y, offset - .046), surf(x, y, offset + .002), size, size,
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


def canvas(K,A,shell,part):
    K.solid([[body(i*math.tau/28,y,-.017) for i in range(28)] for y,*_ in ROWS],
            [INK],TORSO,'cloth',smooth=True)
    def cloth(u,y,d=0):
        gap=.172+.048*max(0,min(1,(y-1.11)/.38))+.20*max(0,(y-1.537)/.124)
        angle=gap+(math.tau-2*gap)*u
        side=abs(math.sin(angle))**4
        r=.007*math.sin(angle*9+y*32)+.005*math.cos(angle*14+y*41)
        taper=.013*side*math.exp(-((y-1.485)/.109)**2)
        return body(angle,y,d+r-taper)
    rows=[]
    for j in range(29):
        t=j/28
        row=[]
        for i in range(53):
            u=i/52
            rag=(.007*math.sin(u*156+.9)+.005*math.cos(u*93))*(1-t)**8
            y=.960+.700*t+rag
            row.append(cloth(u,y,.013))
        rows.append(row)
    shell(rows,STONE,lambda p:(-p.x*.036,0,-p.z*.039),TORSO,'cloth')
    for end in (0,1):
        points=[]
        for i in range(29):
            y=.967+.691*i/28
            points.append(cloth(end,y,.011+.004*math.sin(i*3.04)))
        K.sweep(points,.0048,STONE_EDGE,TORSO,'cloth',segments=7)
        K.sweep([cloth(end*.96+.02,.981+.665*i/25,.017) for i in range(26)],
                .0028,STONE_DARK,TORSO,'cloth',segments=6)
    K.sweep([cloth(u,1.662,.012) for u in (i/40 for i in range(41))],
            .008,STONE_EDGE,TORSO,'cloth',segments=8)
    K.sweep(rows[0],.0046,STONE_DARK,TORSO,'cloth',segments=6)
    for s in (-1,1):
        screw(K,front,s*.063,1.584,.019,.012)
        seam(K,front,mirror([(.118,1.524),(.139,1.414),(.145,1.318),(.135,1.204),
                             (.151,1.082),(.158,1.012)],s),.019,STONE_DARK,radius=.0025)
    seam(K,back,[(0,.989),(0,1.099),(0,1.226),(0,1.368),(0,1.509),(0,1.618)],
         .021,STONE_DARK,radius=.003)
    part('Sleeveless rough canvas shell with irregular front and hem')


def straps(K,A,part):
    strap=[(.165,1.647),(.220,1.625),(.214,1.548),(.174,1.473),(.101,1.383),
           (.026,1.294),(-.046,1.218),(-.127,1.140),(-.182,1.094),
           (-.227,1.128),(-.188,1.183),(-.137,1.228),(-.074,1.289),
           (.015,1.375),(.078,1.455),(.126,1.545)]
    stamp(K,A,front,strap,HIDE,HIDE_EDGE,.048,.039,mat='leather',refine=True)
    for off in (-.018,.021):
        line=[(.185+off,1.612),(.150+off,1.527),(.101+off,1.452),(.041+off,1.381),
              (-.039+off,1.289),(-.119+off,1.211),(-.187+off,1.142)]
        seam(K,front,line,.053,HIDE_EDGE,radius=.0022)
    pack=[(.100,1.494),(.149,1.561),(.208,1.548),(.246,1.510),(.226,1.465),
          (.175,1.409),(.124,1.402),(.077,1.435)]
    stamp(K,A,front,pack,SEAL,HIDE_EDGE,.071,.047,mat='leather',refine=True)
    stamp(K,A,front,A.shrink(pack,.893),HIDE,HIDE_EDGE,.085,.031,
          mat='leather',refine=True)
    seam(K,front,[(.124,1.489),(.162,1.483),(.197,1.465),(.223,1.464)],
         .090,SEAL,radius=.004)
    stamp(K,A,front,octagon(.165,1.464,.026,.015,.008),GOLD,GOLD_EDGE,.099,.021,mat='gold')
    buckle=octagon(.091,1.402,.052,.021,.015)
    stamp(K,A,front,buckle,GOLD,GOLD_EDGE,.079,.061,mat='gold')
    stamp(K,A,front,A.shrink(buckle,.61),HIDE,HIDE_EDGE,.084,.022,mat='leather')
    stamp(K,A,front,octagon(-.149,1.169,.043,.026,.013),GOLD,GOLD_EDGE,.065,.022,mat='gold')
    rear=[(-.202,1.118),(-.137,1.119),(-.086,1.188),(-.036,1.297),(.039,1.396),
          (.111,1.502),(.199,1.600),(.194,1.654),(.155,1.641),(.074,1.533),
          (-.004,1.431),(-.079,1.324),(-.142,1.231),(-.194,1.169)]
    stamp(K,A,back,rear,HIDE,HIDE_EDGE,.043,.037,mat='leather',refine=True)
    seam(K,back,[(-.182,1.144),(-.119,1.243),(-.049,1.344),(.034,1.448),
                 (.117,1.555),(.180,1.629)],.047,HIDE_EDGE,radius=.003)
    saddle=[front(.178,1.610,.036),Vector((.178,1.633,.058)),
            Vector((.165,1.644,.019)),Vector((.165,1.643,-.024)),
            Vector((.176,1.631,-.061)),back(.178,1.612,.037)]
    K.sweep(saddle,[(.015,.028),(.019,.027),(.021,.027),(.021,.027),
                    (.019,.026),(.015,.027)],HIDE,TORSO,'leather',segments=12,
            hint=(1,0,0),end='flat')
    for s in (-1,1):
        def belt(u,y,d=0):
            return body(s*u,y,d)
        wrap=[(.01,1.101),(.86,1.111),(1.57,1.119),(2.31,1.107),(3.138,1.100),
              (3.138,1.030),(2.40,1.031),(1.61,1.038),(.83,1.042),(.01,1.034)]
        stamp(K,A,belt,wrap,HIDE,HIDE_EDGE,.040,.048,mat='leather',refine=True)
        for u in (.70,1.48,2.15):
            stamp(K,A,belt,octagon(u,1.070,.084,.044,.015),SEAL,HIDE_EDGE,.049,.032,
                  mat='leather')
    lock=octagon(0,1.072,.058,.043,.014)
    stamp(K,A,front,lock,GOLD,GOLD_EDGE,.062,.071,mat='gold')
    stamp(K,A,front,A.shrink(lock,.69),HIDE,HIDE_EDGE,.067,.029,mat='leather')
    part('Reinforced diagonal carrier, brass latches and waist belt')


def bracers(K,A,part,side,j):
    s=j['sx']
    el,hand=j['el'],j['hand']
    bone='elbow'+side
    surface=arm_surface(el,hand,s,.087,.102)

    def surf(u,t,d=0):
        return surface(u,.060+.268*t,d)
    if s>0:
        turns=[[surf(i*math.tau/24,t,d) for i in range(24)]
               for t,d in ((.201,-.009),(.239,.010),(.421,.015),(.645,.020),(.828,.013))]
        K.solid(turns,[STONE_DARK],bone,'cloth',smooth=True)
    for t in (.335,.520,.701):
        rings=[[surf(i*math.tau/24,t+dt,d) for i in range(24)]
               for dt,d in ((-.073,.011),(-.041,.025),(.044,.024),(.078,.011))]
        K.solid(rings,[HIDE if s>0 else SEAL],bone,'leather',smooth=True)
        stamp(K,A,surf,octagon(1.028,t,.196,.067,.036),GOLD,GOLD_EDGE,
              .035,.023,bone,'gold')
    panel=[(.38,.300),(.78,.211),(1.37,.183),(1.84,.263),(2.03,.418),
           (1.85,.691),(1.49,.811),(.96,.846),(.62,.734),(.65,.482)]
    stamp(K,A,surf,panel,HIDE,HIDE_EDGE,.038,.029,bone,'leather',refine=True)
    seam(K,surf,[(.62,.360),(.76,.452),(.81,.583),(.88,.745)],
         .042,SEAL,bone,.0031)
    part(('Left wrapped' if s>0 else 'Right split')+' leather wrist guard')


def model(K,A,shell,part,w):
    canvas(K,A,shell,part)
    straps(K,A,part)
    for side,j in A.JOINTS.items():
        bracers(K,A,part,side,j)

