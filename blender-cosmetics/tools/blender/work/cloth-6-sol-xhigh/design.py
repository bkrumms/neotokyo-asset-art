"""Olive utility vest with pink pouches.

The 225 by 185 px icon places a gray T-shirt beneath an open green vest,
magenta pockets, and a rose belt. The main front of the sheet measures about
410 by 424 px. A shallow high collar follows the upper shoulder over the
arms. The profile and back show a sewn yoke with belt-mounted accessories
near both hips. Match the contrasting light sleeves and pink blocks.
Y / half-width / fore / aft:
    1.025 / .237 / .187 / -.164   belt and flexible vest hem
    1.31 / .287 / .252 / -.183   pink pocket gussets
    1.52 / .348 / .197 / -.180   open collar, split yoke and sleeve
"""

import math

COVERS = 'torso'
TORSO = 'torso'


def linear(stations,t):
    for (a,x),(b,y) in zip(stations,stations[1:]):
        if t <= b:
            return x+(y-x)*(t-a)/(b-a)
    return stations[-1][1]


def torso(a,t,offset=0):
    side,front=math.sin(a),math.cos(a)
    y0=HEM_Y+.016*math.cos(2*a)+.010*math.sin(a+.32)
    y1=1.609+.046*abs(side)**1.4-.036*max(0,front)+.018*max(0,-front)
    y=y0+(y1-y0)*t
    w=linear(((0,.223),(.19,.227),(.35,.235),(.53,.289),(.73,.335),
              (.83,.331),(.90,.268),(.97,.169),(1,.145)),t)
    d=linear(((0,.157),(.20,.159),(.39,.174),(.57,.192),(.71,.198),
              (.84,.175),(.91,.155),(.97,.117),(1,.107)),t)
    p=0
    for c,m,amplitude in FOLDS:
        center=c+m*side+.022*math.cos(2*a-.41)
        p+=amplitude*.77*math.exp(-((t-center)/.059)**2)
        p-=amplitude*.21*math.exp(-((t-center-.055)/.055)**2)
    x=math.copysign(abs(side)**.87,side)
    z=math.copysign(abs(front)**.88,front)
    return (x*(w+.47*p+offset)+.004*math.sin(math.pi*t),y,
            z*(d+p+offset)-.013*t)


def shirt_body(K,shell,part):
    angles=[-math.pi+i*math.tau/54 for i in range(55)]
    shell([[torso(a,j/32) for a in angles] for j in range(33)],
          MAIN,lambda p:(-.034*p[0],0,-.048*(p[2]+.013)),TORSO,mat=JERSEY)
    for c1,c2,color in ((.007,.050,HEM),(.946,1,COLLAR)):
        shell([[torso(a,t,.006) for a in angles] for t in (c1,(c1+c2)*.50,c2)],
              color,lambda p:(-.027*p[0],-.005,-.036*(p[2]+.013)),TORSO,mat=TRIM)
    for t in (.025,.049,.950,.970,.994):
        K.sweep([torso(a,t,.007) for a in angles],.00145,
                SEAM if t < .90 else COLLAR_STITCH,TORSO,TRIM,segments=6)
    part('Fitted jersey body, sewn hem and ribbed neckline')


def sleeve(K,j,a,t,depth=0):
    center=j['sh']
    axis=(j['el']-center).normalized()
    forward=K.V((0,0,1))
    outside=forward.cross(axis).normalized()*j['sx']
    distance=-.112+(SLEEVE_END+.112+.023*math.cos(a-.52))*t
    r=linear(((0,.041),(.12,.118),(.28,.146),(.40,.143),(.66,.131),(1,.116)),t)
    r+=.008*math.cos(3*a+.8*t)*math.sin(math.pi*t)
    r+=.008*math.sin(12*t+.75*a)
    return center+axis*distance+(forward*math.cos(a)+outside*math.sin(a))*(r+depth)


def sleeves(K,A,shell,part):
    angles=[-math.pi+i*math.tau/36 for i in range(37)]
    for side,j in A.JOINTS.items():
        bone='arm'+side
        K.ball(j['sh'],(.113,.119,.111),MAIN,bone,JERSEY,segments=20,rings=12)
        axis=(j['el']-j['sh']).normalized()
        def back(p):
            offset=K.V(p)-j['sh']
            return -(offset-axis*offset.dot(axis)).normalized()*.008
        shell([[sleeve(K,j,a,v/18) for a in angles] for v in range(19)],
              MAIN,back,bone,mat=JERSEY)
        shell([[sleeve(K,j,a,v,.005) for a in angles] for v in (.947,.972,1)],
              HEM,back,bone,mat=TRIM)
        for t in (.125,.940,.985):
            K.sweep([sleeve(K,j,a,t,.0055) for a in angles],.00145,SEAM,bone,TRIM,segments=6)
        part('Fitted sleeve '+side)

JERSEY='Utility gray knit'
TRIM='Utility inner knit binding'
OLIVE='Utility green canvas'
POUCH='Utility magenta canvas'
ALLOY='Utility buckles'
MAIN='#a2aaa8'
HEM='#909a9a'
COLLAR='#94999b'
SEAM='#b8bcba'
COLLAR_STITCH='#a6aaa8'
HEM_Y=1.043
SLEEVE_END=.218
FOLDS=((.20,-.070,.016),(.30,.087,.021),(.49,-.081,.013),
       (.60,.068,.013),(.76,-.055,.009))
GREEN='#53674a'
LIGHT='#718269'
SHADE='#364d38'
ROSE='#973f6d'
ROSE_LIGHT='#b76288'
PINK_DARK='#67415d'
SILVER='#a4aca9'
INK='#292b2e'

def green_over(K,A,shell,part):
    def vest(u,t,d=0):
        gap=.20+.052*t+.090*t**4
        a=gap+(math.tau-2*gap)*u
        return torso(a,t,.023+d)
    grid=[[vest(i/61,j/29) for i in range(62)] for j in range(30)]
    shell(grid,GREEN,lambda p:(-.143*p[0],0,-.158*p[2]),TORSO,mat=OLIVE)
    for t in (.021,.05,.846):
        K.sweep([vest(i/61,t,.004) for i in range(62)],.0027,LIGHT,
                TORSO,OLIVE,segments=6)
    for v in (0,1):
        K.sweep([vest(v,i/30,.005) for i in range(31)],.0051,SHADE,TORSO,OLIVE,segments=7)
        K.sweep([vest(.001 if v==0 else .999,i/30,.009) for i in range(31)],
                .0016,SILVER,TORSO,ALLOY,segments=6)
    for q in (.165,.327,.50,.674,.833):
        K.sweep([vest(q+.013*math.sin(math.pi*t),t,.002)
                 for t in [.08+j*.82/23 for j in range(24)]],
                .0021,LIGHT if q==.50 else SHADE,TORSO,OLIVE,segments=6)
    loft=[]
    for t,d in ((.936,.004),(.962,.015),(.981,.020),(1,.016)):
        loft.append([vest(.090+.82*i/48,t,d) for i in range(49)])
    shell(loft,SHADE,lambda p:(-.135*p[0],-.022,-.141*p[2]),TORSO,mat=OLIVE)
    part('Open olive vest with seamed yoke and zipper rails')

    for s in (-1,1):
        def f(a,t,d=0):return torso(s*a,t,.024+d)
        marks=((.68,.737),(.68,.776),(.83,.776),(.83,.818))
        K.sweep([f(a,t,.005) for a,t in marks],.00185,LIGHT,TORSO,OLIVE,segments=6)
        p=K.V(f(.822,.823,.007))
        A.panel(A.plane(p),A.rect(0,0,.022,.016),SILVER,TORSO,
                top=.006,thick=.008,b=.0014,mat=ALLOY)
        low=((.47,.147),(.88,.149),(.914,.218),(.483,.227))
        A.panel(f,low,SHADE,TORSO,top=.012,thick=.020,b=.003,mat=OLIVE,edge=LIGHT)
        center=(s*.143,1.316,.199)
        plane=A.plane(center,(1,0,-s*.28),(0,1,0),(s*.27,0,.96))
        pouch=[(-.055,-.089),(-.044,-.112),(.040,-.113),(.055,-.094),
               (.054,.099),(-.052,.099)]
        A.panel(plane,pouch,PINK_DARK,TORSO,top=.052,thick=.063,b=.010,
                mat=POUCH,edge=ROSE)
        A.panel(plane,A.shrink(pouch,.90),ROSE,TORSO,top=.061,thick=.018,
                b=.005,mat=POUCH,edge=ROSE_LIGHT)
        cap=[(-.056,.047),(-.049,.109),(.049,.109),(.057,.066),(.033,.031),(-.037,.031)]
        A.panel(plane,cap,ROSE,TORSO,top=.073,thick=.024,b=.005,mat=POUCH,edge=ROSE_LIGHT)
        K.sweep([plane(.003,y,.076) for y in (-.012,.013,.047,.072,.105)],
                .0065,SILVER,TORSO,ALLOY,segments=8)
        A.panel(plane,A.rect(.003,-.012,.022,.028),SILVER,TORSO,
                top=.083,thick=.013,b=.003,mat=ALLOY,edge='#b9c2be')
        A.panel(plane,A.rect(0,.125,.042,.062),SHADE,TORSO,top=.024,thick=.044,b=.004,mat=OLIVE)
        axis=K.V((s*.27,0,.96))
        K.torus(plane(0,.141,.024),axis,.020,.0036,SILVER,TORSO,ALLOY,count=17,segments=6)
    part('Deep magenta flap pockets and silver keepers')


def belt(K,A,shell,part):
    a=[i*math.tau/56 for i in range(57)]
    def at(q,y,d):return ((.231+d)*math.sin(q),y,(.162+d)*math.cos(q))
    shell([[at(q,y,d) for q in a] for y,d in ((.992,0),(1.001,.012),(1.061,.012),(1.067,0))],
          ROSE,lambda p:(-.057*p[0],0,-.059*p[2]),'hips',mat=POUCH)
    for q in (-2.11,-1.76,1.59,1.97,2.29):
        def f(x,y,d):return at(q+x,y,d)
        A.panel(f,A.rect(0,1.016,.226,.113),PINK_DARK,'hips',top=.029,
                thick=.041,b=.006,mat=POUCH,edge=ROSE)
        A.panel(f,A.rect(0,.995,.073,.025),SILVER,'hips',top=.035,
                thick=.011,b=.002,mat=ALLOY)
    f=A.plane((.005,1.025,.183))
    A.panel(f,A.rect(0,0,.102,.051),SILVER,'hips',top=.016,thick=.027,b=.005,
            mat=ALLOY,edge='#c4c5bc')
    A.panel(f,A.rect(0,0,.073,.031),INK,'hips',top=.020,thick=.009,b=.003,mat=ALLOY)
    part('Rose waist strap, steel clasp and small hip pouches')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.85,.02,None,0)
    K.R.MATERIALS[TRIM]=(.79,.03,None,0)
    K.R.MATERIALS[OLIVE]=(.78,.05,None,0)
    K.R.MATERIALS[POUCH]=(.78,.045,None,0)
    K.R.MATERIALS[ALLOY]=(.34,.45,None,0)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    green_over(K,A,shell,part)
    belt(K,A,shell,part)

