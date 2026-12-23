"""Courier Bandolier. Retain the orange jersey, crossed brown harness and silver.

The 195 by 178 px source is cropped at the waist. The sheet's front and side
place an angled harness above a broad belt, with a separate small chest pocket.
Its X-shaped back closure sits between the shoulder blades and both ends
return around the sides. The torso slot keeps the game's actual arms and legs.
Y / half-width / fore / aft:
    1.031 / .232 / .174 / -.168   fitted belt under orange jersey
    1.315 / .282 / .244 / -.199   main diagonal strap with fastener
    1.525 / .350 / .222 / -.191   flat shoulder pads and pocket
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

JERSEY='Courier orange cotton'
TRIM='Courier warm ribbed knit'
HIDE='Courier saddle leather'
ALLOY='Courier brushed hardware'
MAIN='#b37445'
HEM='#995d35'
COLLAR='#835134'
SEAM='#cf905c'
COLLAR_STITCH='#b9824f'
HEM_Y=1.034
SLEEVE_END=.215
FOLDS=((.17,-.070,.020),(.31,.093,.021),(.43,-.105,.014),
       (.55,.080,.018),(.74,-.049,.009))
BROWN='#664a39'
DARK='#4d372f'
EDGE='#a98266'
STEEL='#9dabae'

def material_patch(K,shell,part):
    for s in (-1,1):
        rows=[]
        for t in (.12+i*.861/27 for i in range(28)):
            a=.615+.048*math.sin(t*4.3)
            width=.254-.062*t
            rows.append([torso(s*(a+u*width),t,.009+.008*(1-u*u))
                         for u in (-1,-.86,-.52,-.20,.20,.52,.86,1)])
        shell(rows,BROWN,lambda p:(-.042*p[0],0,-.058*p[2]),TORSO,mat=HIDE)
        for k in (1,-2):
            K.sweep([r[k] for r in rows],.0021,EDGE,TORSO,HIDE,segments=6)
    part('Sewn side holster and shoulder panels')


def bandolier(K,A,shell,part):
    paths=(
        ((.88,.956),(.77,.896),(.48,.778),(.16,.665),(-.12,.545),
         (-.44,.424),(-.70,.307),(-.90,.209)),
        ((2.10,.950),(2.34,.876),(2.67,.735),(2.92,.633),(3.29,.511),
         (3.61,.403),(3.90,.274),(4.43,.181)),
        ((4.18,.953),(3.99,.881),(3.70,.755),(3.43,.641),(3.10,.554),
         (2.73,.438),(2.42,.298),(1.83,.173)),
    )
    for index,path in enumerate(paths):
        rows=[]
        track=[(a+(b-a)*s/5,t+(v-t)*s/5) for (a,t),(b,v) in zip(path,path[1:]) for s in range(5)]+[path[-1]]
        for a,t in track:
            loft=.011*math.exp(-((t-.547)/.09)**2) if index==2 else 0
            wide=index==0
            da,dt=(.182,-.068) if wide else (.167,.027)
            d=.024 if wide else .017
            rows.append([torso(a+u*da,t+u*dt,d+.008*(1-u*u)+loft)
                         for u in (-1,-.85,-.48,0,.48,.85,1)])
        shell(rows,BROWN if index==0 else DARK,lambda p:(-.156*p[0],-.006,-.181*p[2]),
              TORSO,mat=HIDE)
        for k in (1,-2):
            K.sweep([r[k] for r in rows],.0025,EDGE,TORSO,HIDE,segments=6)
    for sign in (-1,1):
        arcs=[1.18+i*1.04/19 if sign>0 else -1.18-i*1.04/19 for i in range(20)]
        shell([[torso(a,t+.021*math.cos(a),.014) for a in arcs] for t in (.147,.179,.220)],
              DARK,lambda p:(-.040*p[0],0,-.055*p[2]),TORSO,mat=HIDE)
    part('Crossed stitched leather straps with side returns')

    def front_buckle(u,v,d):
        return torso(.189+.171*u+.385*v,.664-.065*u+.143*v,d)
    A.panel(front_buckle,A.rect(0,0,2.05,1.29),DARK,TORSO,
            top=.038,thick=.032,b=.005,mat=HIDE,edge=EDGE)
    A.panel(front_buckle,A.rect(0,0,1.70,1.09),'#566364',TORSO,
            top=.044,thick=.016,b=.003,mat=ALLOY,edge=STEEL)
    for v in (-.40,-.131,.138,.407):
        A.panel(front_buckle,A.rect(0,v,1.49,.184),STEEL,TORSO,
                top=.051,thick=.014,b=.002,mat=ALLOY,edge='#c0c9c7')

    def load(u,v,d=0):
        return torso(-.498+.265*u+.238*v,.407-.078*u+.117*v,d)
    walls=[(-.92,-.61),(-.65,-.81),(.73,-.79),(.96,-.56),(.96,.57),
           (.75,.83),(-.68,.83),(-.93,.57)]
    A.panel(load,walls,DARK,TORSO,top=.062,thick=.074,b=.009,mat=HIDE,edge=EDGE)
    flap=[(-.93,.34),(-.81,.81),(.84,.81),(.98,.33),(.75,.02),(.08,-.098),(-.68,.02)]
    A.panel(load,flap,BROWN,TORSO,top=.073,thick=.025,b=.007,mat=HIDE,edge=EDGE)
    stitches=A.shrink(flap,.88)
    K.sweep([load(u,v,.075) for u,v in stitches+stitches[:1]],.0019,
            EDGE,TORSO,HIDE,segments=6)
    A.panel(load,A.rect(.01,.072,.228,.21),STEEL,TORSO,top=.080,
            thick=.013,b=.003,mat=ALLOY,edge='#a7b4b1')

    def plain(a,t,d=0):
        return torso(a,t,d)
    pouch=[(.463,.616),(.773,.612),(.822,.794),(.755,.855),(.479,.855)]
    A.panel(plain,pouch,DARK,TORSO,top=.061,thick=.072,b=.008,mat=HIDE,edge=EDGE)
    lid=[(.465,.785),(.482,.852),(.760,.851),(.813,.806),(.743,.769),(.610,.748)]
    A.panel(plain,lid,BROWN,TORSO,top=.071,thick=.029,b=.0045,mat=HIDE,edge=EDGE)
    p=K.V(torso(.657,.782,.071))
    n=K.V((.56,0,.828))
    K.rod(p-n*.004,p+n*.008,.010,.008,'#7d8585',TORSO,ALLOY,segments=10,bevel=.0016)
    A.panel(plain,[(-.798,.800),(-.458,.795),(-.452,.845),(-.791,.851)],
            STEEL,TORSO,top=.037,thick=.038,b=.003,mat=ALLOY,edge='#b5bec1')

    def rear_buckle(u,v,d=0):
        return torso(2.96+.133*u+.313*v,.631-.046*u+.113*v,d)
    A.panel(rear_buckle,A.rect(0,0,1.91,1.08),DARK,TORSO,top=.035,thick=.034,b=.003,mat=HIDE,edge=EDGE)
    for v in (-.31,-.099,.112,.323):
        A.panel(rear_buckle,A.rect(0,v,1.42,.148),STEEL,TORSO,
                top=.041,thick=.013,b=.0016,mat=ALLOY,edge='#b3c0c0')
    part('Silver adjusters, chest badge and flap pouch')


def belt(K,A,shell,part):
    arc=[i*math.tau/56 for i in range(57)]
    def at(a,y,d):return ((.228+d)*math.sin(a),y,(.163+d)*math.cos(a))
    shell([[at(a,y,d) for a in arc] for y,d in ((.995,0),(1.003,.011),(1.056,.010),(1.062,0))],
          DARK,lambda p:(-.058*p[0],0,-.056*p[2]),'hips',mat=HIDE)
    for a in (-2.44,-1.52,-.61,.58,1.53,2.40):
        shell([[at(a+t,y,.018) for t in (-.053,-.039,.036,.053)]
               for y in (.991,1.013,1.046,1.065)],BROWN,
              lambda p:(-.05*p[0],0,-.055*p[2]),'hips',mat=HIDE)
    f=A.plane((.012,1.029,.185))
    A.panel(f,A.rect(0,0,.086,.052),STEEL,'hips',top=.016,thick=.027,b=.006,
            mat=ALLOY,edge='#b4bdbf')
    A.panel(f,A.rect(0,0,.054,.029),'#657477','hips',top=.019,thick=.010,b=.003,mat=ALLOY)
    part('Utility waist belt with silver closure')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.83,.02,None,0)
    K.R.MATERIALS[TRIM]=(.79,.025,None,0)
    K.R.MATERIALS[HIDE]=(.72,.05,None,0)
    K.R.MATERIALS[ALLOY]=(.35,.43,None,0)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    material_patch(K,shell,part)
    bandolier(K,A,shell,part)
    belt(K,A,shell,part)

