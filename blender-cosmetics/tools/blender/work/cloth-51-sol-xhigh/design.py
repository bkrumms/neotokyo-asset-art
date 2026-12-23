"""Ranger Crossbelt. Keep the green tunic, gold lining, brown X and blue stone.

The 252 by 191 px icon shows a green soft tunic open into a gold stand collar,
a diagonal pair of brown belts and narrow blue-edged bracers. The sheet's
full-height front spans roughly 313 px, with torso filling the top 340 px.
The rear returns one dominant diagonal strap to its hip and closes the waist
belt. The game torso slot keeps the original legs and hands.
Y / half-width / fore / aft:
    .967 / .244 / .163 / -.169   folded skirt hem, cuffs and game pants
    1.27 / .268 / .247 / -.204   leather crossing with blue jewel
    1.56 / .415 / .188 / -.164   green sleeve roots and ochre standing collar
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
    y1=1.609+.046*abs(side)**1.4-.066*max(0,front)**4+.018*max(0,-front)
    y=y0+(y1-y0)*t
    w=linear(((0,.251),(.19,.245),(.35,.235),(.53,.289),(.73,.335),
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
    for c1,c2,color in ((.007,.050,HEM),(.946,1,HEM)):
        shell([[torso(a,t,.006) for a in angles] for t in (c1,(c1+c2)*.50,c2)],
              color,lambda p:(-.027*p[0],-.005,-.036*(p[2]+.013)),TORSO,mat=TRIM)
    for t in (.025,.049,.950,.970,.994):
        K.sweep([torso(a,t,.007) for a in angles],.00145,
                SEAM,TORSO,TRIM,segments=6)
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

JERSEY='Ranger tunic green linen'
TRIM='Ranger gold collar fabric'
HIDE='Ranger crossbelt brown hide'
ALLOY='Ranger crossbelt blue steel'
GEM='Ranger inset blue cabochon'
MAIN='#4d794c'
HEM='#3e6740'
COLLAR='#b09b5c'
SEAM='#6b9764'
COLLAR_STITCH='#c2aa70'
HEM_Y=.954
SLEEVE_END=.234
FOLDS=((.15,-.065,.018),(.292,.097,.020),(.43,-.093,.018),
       (.56,.089,.018),(.74,-.052,.009))
BROWN='#5d493b'
DARK='#453830'
LIP='#99806a'
BLUE='#8ba5ac'

def collar(K,A,shell,part):
    for s in (-1,1):
        pattern=((.814,.022,.069),(.843,.051,.167),(.881,.132,.278),(.923,.243,.443),
                 (.963,.376,.638),(1,.534,.848))
        rows=[[torso(s*(lo+(hi-lo)*u),t,.011+.008*math.sin(math.pi*u))
               for u in (0,.17,.38,.64,.84,1)] for t,lo,hi in pattern]
        shell(rows,COLLAR,lambda p:(-.038*p[0],-.007,-.018),TORSO,mat=TRIM)
        K.sweep([row[-1] for row in rows],.0026,'#567e4d',TORSO,JERSEY,segments=7)
    arc=[math.radians(45+i*270/50) for i in range(51)]
    def standing(a,t,d):
        x,y,z=torso(a,.968,d)
        return (x*(1-.085*t),y+.079*t,-.012+(z+.012)*(1-.115*t))
    shell([[standing(a,t,d) for a in arc]
           for t,d in ((0,.004),(.14,.011),(.42,.014),(.87,.012),(1,.006))],
          COLLAR,lambda p:(-.05*p[0],0,-.056*(p[2]+.012)),TORSO,mat=TRIM)
    part('Raised ochre stand collar and bound V opening')


def belts(K,A,shell,part):
    paths=(
        ((-.88,.970),(-.73,.886),(-.47,.764),(-.20,.651),(.08,.518),
         (.42,.389),(.83,.268),(1.20,.183),(1.35,.087)),
        ((.872,.824),(.64,.749),(.48,.668),(.26,.588),(.005,.511),
         (-.28,.421),(-.62,.298),(-1.01,.173),(-1.16,.084)),
        ((4.02,.968),(3.90,.872),(3.61,.749),(3.29,.626),
         (2.97,.506),(2.63,.389),(2.27,.264),(1.98,.177),(1.84,.091)),
    )
    for i,path in enumerate(paths):
        track=[(a+(b-a)*s/5,t+(v-t)*s/5) for (a,t),(b,v) in zip(path,path[1:]) for s in range(5)]+[path[-1]]
        grid=[[torso(a+u*.146,t+u*.023,.015+.006*(1-u*u)+(.008 if i==1 else 0))
               for u in (-1,-.83,-.47,0,.47,.83,1)] for a,t in track]
        shell(grid,BROWN if i==0 else DARK,lambda p:(-.139*p[0],-.005,-.157*p[2]),
              TORSO,mat=HIDE)
        for j in (1,-2):
            K.sweep([row[j] for row in grid],.0023,LIP,TORSO,HIDE,segments=6)
    for a,rear in ((.065,False),(3.05,True)):
        p=K.V(torso(a,.519,.027))
        n=-1 if rear else 1
        f=A.plane(p,(.72,.69,0),(-.69,.72,0),(0,0,n))
        outline=[(-.043,-.025),(-.027,-.044),(.028,-.044),(.043,-.028),
                 (.044,.026),(.027,.042),(-.028,.042),(-.044,.025)]
        A.panel(f,outline,DARK,TORSO,top=.014,thick=.029,b=.005,mat=ALLOY,edge=BLUE)
        A.panel(f,A.shrink(outline,.68),'#5794a6',TORSO,top=.022,thick=.016,
                b=.007,mat=GEM,edge='#9bcbd1')
    part('Front and rear leather crossbelt, with faceted blue inlay')

    arcs=[i*math.tau/57 for i in range(58)]
    def at(a,y,d):
        low,high=torso(a,0)[1],torso(a,1)[1]
        return torso(a,(y-low)/(high-low),d+.024)
    shell([[at(a,y,d) for a in arcs] for y,d in ((.995,0),(1.001,.009),(1.058,.012),(1.064,0))],
          '#544339',lambda p:(-.151*p[0],0,-.178*p[2]),'hips',mat=HIDE)
    for a in (-2.34,-1.55,-.65,.56,1.44,2.39):
        shell([[at(a+u,y,.015) for u in (-.051,-.039,.039,.051)]
               for y in (.989,1.003,1.050,1.069)],BROWN,
              lambda p:(-.056*p[0],0,-.056*p[2]),'hips',mat=HIDE)
    f=A.plane(at(.016,1.030,.014))
    A.panel(f,A.rect(0,0,.109,.060),BLUE,'hips',top=.016,thick=.027,b=.007,mat=ALLOY,
            edge='#a7b9b8')
    A.panel(f,A.rect(0,0,.075,.041),DARK,'hips',top=.020,thick=.010,b=.004,mat=HIDE)
    K.rod(f(-.040,0,.024),f(.009,0,.024),.0045,.004,'#adbbba','hips',ALLOY,
          segments=10,bevel=.0010)
    part('Separate leather waist belt with steel clasp')


def bracers(K,A,shell,part):
    for side,j in A.JOINTS.items():
        el,ha=j['el'],j['hand']
        bone='elbow'+side
        unit=(ha-el).normalized()
        def at(t):return el.lerp(ha,t)
        K.sweep([at(t) for t in (-.25,-.15,-.06,.04,.112)],
                [(.104,.102),(.117,.113),(.113,.109),(.116,.111),(.113,.109)],
                COLLAR,bone,TRIM,segments=18,hint=(0,0,1))
        K.sweep([at(t) for t in (.073,.098,.164,.223,.291,.349)],
                [(.129,.131),(.134,.135),(.138,.135),(.133,.129),(.112,.109),(.106,.105)],
                DARK,bone,HIDE,segments=17,hint=(0,0,1))
        for t,r,h in ((.090,.134,.019),(.328,.113,.017)):
            K.rod(at(t)-unit*h/2,at(t)+unit*h/2,r,r*.98,BLUE,bone,ALLOY,
                  segments=18,bevel=.003,edge='#a2b7bf')
        s=j['sx']
        n=K.V((s*.49,0,.88))
        fingers=K.V((s*.86,0,-.48)).normalized()
        p=at(.226)+n*.121
        f=A.plane(p,fingers,-unit,n)
        armor=[(-.036,-.063),(.032,-.063),(.046,-.040),(.046,.061),
               (.023,.076),(-.028,.076),(-.049,.051),(-.048,-.043)]
        A.panel(f,[(x,y*.54) for x,y in armor],'#645142',bone,top=.014,thick=.021,
                b=.006,mat=HIDE,edge=LIP)
        part('Gold cuff and bound bracer '+side)


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.84,.02,None,0)
    K.R.MATERIALS[TRIM]=(.79,.03,None,0)
    K.R.MATERIALS[HIDE]=(.73,.05,None,0)
    K.R.MATERIALS[ALLOY]=(.33,.44,None,0)
    K.R.MATERIALS[GEM]=(.132,.31,'#5a9cb0',.052)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    collar(K,A,shell,part)
    belts(K,A,shell,part)
    bracers(K,A,shell,part)

