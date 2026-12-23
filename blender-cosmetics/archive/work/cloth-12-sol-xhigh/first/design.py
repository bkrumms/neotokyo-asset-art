"""PUNK Graffiti Tee.

The 191 by 179 px icon shows a plum tee with diagonal magenta letters across
the chest. The main front of the sheet is about 516 by 461 px before the
trousers. The print begins below the neck on the upper right and drips below
the lower left. The back has a smooth yoke and gathered hem.
Matched sections Y / half-width / forward / back:
    1.07 / .225 / .166 / -.160   flat belt and sewn hem
    1.29 / .243 / .183 / -.172   fitted waist
    1.48 / .343 / .201 / -.185   chest and sleeve roots
    1.58 / .445 / .148 / -.154   short sleeve caps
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
        p+=amplitude*math.exp(-((t-center)/.059)**2)
        p-=amplitude*.27*math.exp(-((t-center-.055)/.055)**2)
    x=math.copysign(abs(side)**.87,side)
    z=math.copysign(abs(front)**.88,front)
    return (x*(w+.47*p+offset)+.004*math.sin(math.pi*t),y,
            z*(d+p+offset)-.013*t)


def shirt_body(K,shell,part):
    angles=[-math.pi+i*math.tau/64 for i in range(65)]
    shell([[torso(a,j/40) for a in angles] for j in range(41)],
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
    angles=[-math.pi+i*math.tau/48 for i in range(49)]
    for side,j in A.JOINTS.items():
        bone='arm'+side
        K.ball(j['sh'],(.113,.119,.111),MAIN,bone,JERSEY,segments=20,rings=12)
        axis=(j['el']-j['sh']).normalized()
        def back(p):
            offset=K.V(p)-j['sh']
            return -(offset-axis*offset.dot(axis)).normalized()*.008
        shell([[sleeve(K,j,a,v/20) for a in angles] for v in range(21)],
              MAIN,back,bone,mat=JERSEY)
        shell([[sleeve(K,j,a,v,.005) for a in angles] for v in (.947,.972,1)],
              HEM,back,bone,mat=TRIM)
        for t in (.125,.940,.985):
            K.sweep([sleeve(K,j,a,t,.0055) for a in angles],.00145,SEAM,bone,TRIM,segments=6)
        part('Fitted sleeve '+side)

JERSEY='Punk cotton jersey'
TRIM='Punk knit edge'
MAIN='#57436f'
HEM='#4d3d62'
COLLAR='#493653'
SEAM='#6a5585'
COLLAR_STITCH='#614d75'
HEM_Y=1.066
SLEEVE_END=.207
FOLDS=((.20,-.067,.015),(.31,.084,.011),(.42,-.091,.007),
       (.53,.103,.013),(.70,-.060,.008))


def print_art(K,shell,part):
    # The graphic is authored as chunky broken strokes on the curved jersey.
    letters = (
        ('011100','110110','110100','111100','110000','110000','100000','100000'),
        ('100010','100110','100110','110110','110110','110110','111110','011100'),
        ('100010','110110','111110','111110','110110','110110','110110','100010'),
        ('100110','100100','101000','111000','111100','110110','110110','100100'),
    )
    def print_point(x,y,d):
        a=-1.06+x*.092+y*.009
        t=.727-.048*y+.010*x
        return torso(a,t,d)
    for n,font in enumerate(letters):
        for j,row in enumerate(font):
            for i,pixel in enumerate(row):
                if pixel=='0':
                    continue
                x=n*6+i
                jitter=.10*math.sin(3.1*x+2.5*j)
                q=x+jitter
                rows=[[print_point(q+u,j+v,.0038) for u in (-.025,.48,1.025)] for v in (-.025,.48,1.025)]
                color='#ca5696' if (x+2*j)%9<8 else '#b24d85'
                shell(rows,color,lambda p:(-.0015*p[0],0,-.011*(p[2]+.013)),
                      TORSO,mat=JERSEY)
    for x,y,length,w in ((.3,7.7,2.6,.27),(3.2,4.15,1.28,.30),(7.7,7.4,2.6,.32),
                         (12.1,7.1,2.05,.23),(15.3,7.3,1.9,.28),(19.2,6.4,1.8,.28)):
        rows=[[print_point(x+u*(w*(1-.78*t)),y+t*length,.004) for u in (-1,1)]
              for t in (0,.25,.48,.73,1)]
        shell(rows,'#b94e8a',lambda p:(-.0018*p[0],0,-.012*(p[2]+.013)),TORSO,mat=JERSEY)
    part('Pink PUNK screen print and drips')


def belt(K,A,shell,part):
    def at(a,y,d):
        return ((.230+d)*math.sin(a),y,(.159+d)*math.cos(a))
    a=[i*math.tau/56 for i in range(57)]
    shell([[at(q,y,d) for q in a] for y,d in (
        (.998,0),(1.003,.009),(1.054,.011),(1.060,0))],
        '#343039',lambda p:(-.058*p[0],0,-.060*p[2]),'hips',mat='leather')
    for x in (-.58,.56,-2.49,2.22):
        shell([[at(x+q,y,.016) for q in (-.052,-.042,.042,.052)]
               for y in (.991,1.01,1.039,1.065)],'#443b45',
              lambda p:(-.047*p[0],0,-.048*p[2]),'hips',mat='leather')
    f=A.plane((.011,1.029,.177))
    A.panel(f,A.rect(0,0,.104,.044),'#4a5457','hips',top=.018,thick=.025,b=.006,mat='steel',edge='#87928f')
    A.panel(f,A.rect(0,0,.080,.026),'#457276','hips',top=.020,thick=.008,b=.003,mat='steel',edge='#669498')
    K.rod(f(-.037,0,.025),f(.005,0,.025),.0045,.004,'#aeb6b1','hips','steel',segments=10,bevel=.001)
    part('Black belt and teal buckle')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.86,.02,None,0)
    K.R.MATERIALS[TRIM]=(.79,.02,None,0)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    print_art(K,shell,part)
    belt(K,A,shell,part)

