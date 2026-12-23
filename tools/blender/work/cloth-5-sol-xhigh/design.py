"""Denim Wrap. A pale circuit undershirt shows through a blue off-shoulder wrap.

The 259 by 175 px icon has a wide uninterrupted pale front with small purple
insets and rolled blue material off both shoulders. The sheet's front is
about 527 by 499 px, with the dark blue wrap open and the pale torso taking
about half its width. The rear closes with a broad V yoke and pointed hem.
Y / half-width / fore / aft:
    1.03 / .244 / .166 / -.168   angled lower wrap
    1.35 / .298 / .208 / -.188   open edges over fitted undershirt
    1.54 / .429 / .172 / -.174   loose shoulders and lowered yoke
"""
import math

COVERS='torso'
JERSEY='Denim wrap pale jersey'
DENIM='Denim wrap indigo twill'
METAL='Denim wrap fittings'
WHITE='#aeb0c8'
BLUE='#335989'
DEEP='#23426e'
LIP='#4d6fa0'
SEAM='#7892b1'
PINK='#bc82b4'
INK='#263045'


def linear(rows,t):
    for (a,x),(b,y) in zip(rows,rows[1:]):
        if t<=b:
            return x+(y-x)*(t-a)/(b-a)
    return rows[-1][1]


def undershirt(a,t,d=0):
    s,c=math.sin(a),math.cos(a)
    y=1.011+(1.648-.041*max(0,c)+.012*abs(s)**4-1.011)*t
    w=linear(((0,.221),(.24,.222),(.45,.252),(.66,.301),(.80,.319),(.89,.288),(.95,.220),(1,.150)),t)
    w+=.078*abs(s)**6*t**7
    r=linear(((0,.155),(.24,.156),(.48,.176),(.67,.194),(.81,.172),(.91,.147),(1,.111)),t)
    fold=.010*math.sin(28*t+2*c+3*s)*math.sin(math.pi*t)
    return (math.copysign(abs(s)**.88,s)*(w+d+.39*fold),y,
            math.copysign(abs(c)**.87,c)*(r+d+fold)-.012*t)


def torso(K,A,shell,part):
    arcs=[-math.pi+i*math.tau/52 for i in range(53)]
    shell([[undershirt(a,j/27) for a in arcs] for j in range(28)],WHITE,
          lambda p:(-.045*p[0],0,-.052*(p[2]+.012)),'torso',mat=JERSEY)
    shell([[undershirt(a,t,.004) for a in arcs] for t in (.953,.975,1)],
          '#8d93a9',lambda p:(-.041*p[0],-.005,-.043*(p[2]+.012)),'torso',mat=JERSEY)
    for s in (-1,1):
        lines=(
            ((.14,.947),(.14,.853),(.279,.821),(.275,.717),(.338,.670)),
            ((.40,.893),(.409,.814),(.454,.783),(.453,.749)),
        )
        for i,path in enumerate(lines):
            points=[undershirt(s*a,t,.005) for a,t in path]
            K.sweep(points,.0026,'#8e6397','torso',JERSEY,segments=7)
            q=K.V(points[-1])
            K.rod(q,q+K.V((0,0,.006)),.008 if i else .011,.007 if i else .010,
                  PINK,'torso',METAL,segments=12,bevel=.0018,edge='#d0a1c7')
    for a,t in ((3.35,.692),(2.88,.765)):
        q=K.V(undershirt(a+.16,t,.002))
        K.sweep([undershirt(a+.16*(1-u),t+u*.216,.005) for u in (0,.13,.31,.48,.71,.87,1)],
                .0027,'#8e6397','torso',JERSEY,segments=7)
        K.rod(q+K.V((0,0,.004)),q+K.V((0,0,-.008)),.010,.008,PINK,'torso',METAL,segments=12,bevel=.0016)
    part('Pale fitted undershirt with inset lilac circuits')

    def wrap(v,t,d=0):
        gap=.26+1.06*t**1.65
        a=gap+(math.tau-2*gap)*v
        s,c=math.sin(a),math.cos(a)
        low=.958+.081*abs(s)+.025*max(0,c)
        high=1.461+.107*abs(s)-.016*max(0,-c)
        y=low+(high-low)*t
        base_t=(y-1.012)/.615
        x,_,z=undershirt(a,max(0,base_t),.022+d)
        lift=.032*max(0,t-.70)*abs(s)
        seam=.009*math.sin(5*a+t*3)*math.sin(math.pi*t)
        return(x+s*lift,y,z+c*seam)
    grid=[[wrap(i/45,j/24) for i in range(46)] for j in range(25)]
    shell(grid,BLUE,lambda p:(-.050*p[0],0,-.062*(p[2]+.012)),'torso',mat=DENIM)
    for i,v in ((0,0),(-1,1)):
        hem=[r[i] for r in grid]
        K.sweep(hem,.0053,DEEP,'torso',DENIM,segments=7)
        K.sweep([wrap(v,j/24,.006) for j in range(25)],.0019,SEAM,'torso',METAL,segments=5)
    for v in (.18,.32,.50,.68,.82):
        track=[wrap(v+.022*math.sin(math.pi*t),t,.003) for t in [j/24 for j in range(25)]]
        K.sweep(track,.0024,SEAM if v==.50 else LIP,'torso',DENIM,segments=6)
    K.sweep(grid[0],.0048,LIP,'torso',DENIM,segments=7)
    yoke=[]
    for d,t in ((.004,.835),(.013,.86),(.020,.927),(.031,.993),(.006,1.0)):
        yoke.append([wrap(i/42,t,d) for i in range(43)])
    shell(yoke,DEEP,lambda p:(-.041*p[0],0,-.048*(p[2]+.012)),'torso',mat=DENIM)
    K.sweep(yoke[2],.0026,LIP,'torso',DENIM,segments=7)
    part('Open indigo denim wrap with fitted V yoke and zipper tracks')


def reskin(K, side,j):
    v,f,c,m,_,smooth=K.R.PIECES.pop()
    b1='arm'+side
    b2='elbow'+side
    weights=[]
    for p in v:
        t=min(1,max(0,(j['el'].y+.077-p.y)/.150))
        t=t*t*(3-2*t)
        weights.append({b1:1-t,b2:t})
    K.R.piece(v,f,c,m,weights,smooth)


def sleeves(K,A,shell,part):
    for side,j in A.JOINTS.items():
        a,b,c=j['sh'],j['el'],j['hand']
        axis=(c-a).normalized()
        front=K.V((0,0,1))
        cross=axis.cross(front).normalized()
        def wrap(t,a0,d=0):
            p=a.lerp(b,.12+.88*t/.49) if t<.49 else b.lerp(c,(t-.49)/.51*.349)
            r=linear(((0,.141),(.25,.135),(.45,.120),(.58,.125),(.82,.114),(1,.113)),t)
            r+=.009*math.sin(28*t+1.8*math.cos(a0))*math.sin(math.pi*t)
            return p+(front*math.cos(a0)+cross*math.sin(a0))*(r+d)
        angles=[-math.pi+i*math.tau/32 for i in range(33)]
        def inward(v):
            ps=min(1,max(0,(K.V(v)-a).dot(axis)/(c-a).length))
            u=K.V(v)-a.lerp(c,ps)
            return -u.normalized()*.008
        rows=[[wrap(t/28,a0) for a0 in angles] for t in range(29)]
        shell(rows,BLUE,inward,'arm'+side,mat=DENIM)
        reskin(K,side,j)
        folded=[[wrap(t,a0,d) for a0 in angles] for t,d in ((0,.005),(.047,.021),(.119,.019),(.145,.005))]
        shell(folded,DEEP,inward,'arm'+side,mat=DENIM)
        reskin(K,side,j)
        shell([[wrap(t,a0,.010) for a0 in angles] for t in (.865,.899,.959,1)],DEEP,inward,
              'elbow'+side,mat=DENIM)
        for t in (.043,.119,.915,.981):
            K.sweep([wrap(t,a0,.012) for a0 in angles],.0019,SEAM,
                    ('elbow' if t>.8 else 'arm')+side,DENIM,segments=5)
        for k in (0,1):
            patch=[[wrap(t,a0,.012) for a0 in (-.68,-.48,-.26,.0,.23,.40)]
                   for t in (.202+k*.083,.230+k*.083,.252+k*.083)]
            shell(patch,DEEP,inward,'arm'+side,mat=DENIM)
        q=wrap(.945,.59,.015)
        u=(q-b.lerp(c,.328)).normalized()
        K.rod(q,q+u*.008,.012,.010,'#ada7a2','elbow'+side,METAL,
              segments=12,bevel=.0024,edge='#ccc5be')
        part('Folded denim sleeve '+side)


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.67,.09,None,0)
    K.R.MATERIALS[DENIM]=(.56,.13,None,0)
    K.R.MATERIALS[METAL]=(.39,.41,None,0)
    torso(K,A,shell,part)
    sleeves(K,A,shell,part)
