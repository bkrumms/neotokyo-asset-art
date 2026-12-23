"""Tangerine Ringer Tee.

The 202 by 184 px icon keeps a warm draped torso, teal neck ring and cyan
seams terminating in small circular contacts. The main sheet front measures
about 370 by 426 px, with a longer fitted hem and no belt. The profile shows
copper sheen and continuous side piping. Back stitching runs up both sides to
a bridged yoke below the neck. Keep the collar and shoulder contact sizes.
Y / half-width / forward / rear:
    1.04 / .225 / .167 / -.166   curved bound hem
    1.30 / .244 / .182 / -.177   slight tangerine gathers at waist
    1.50 / .342 / .194 / -.181   narrow luminous seams and cap roots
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
    angles=[-math.pi+i*math.tau/64 for i in range(65)]
    shell([[torso(a,j/38) for a in angles] for j in range(39)],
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

JERSEY='Tangerine jersey satin'
TRIM='Tangerine teal bound edge'
EMIT='Tangerine cyan piping'
MAIN='#b27842'
HEM='#a96d3c'
COLLAR='#377d84'
SEAM='#cd925a'
COLLAR_STITCH='#6ba0a0'
HEM_Y=1.021
SLEEVE_END=.235
FOLDS=((.17,-.074,.022),(.26,.083,.025),(.38,-.108,.021),
       (.49,.130,.018),(.60,-.038,.010),(.73,.069,.012))

def traces(K,A,part):
    front=((.88,.039),(.82,.193),(.80,.332),(.87,.435),(.84,.607),(.76,.751),
           (.57,.825),(.675,.866),(.53,.952))
    rear=((.92,.037),(.84,.233),(.80,.365),(.90,.505),(.87,.698),(.68,.790),
          (.65,.874),(.40,.938),(.03,.947))
    for s in (-1,1):
        for back,path in ((False,front),(True,rear)):
            points=[]
            for (a,t),(b,q) in zip(path,path[1:]):
                for i in range(6):
                    u=i/6
                    angle=(a+(b-a)*u)*s
                    points.append(torso(math.pi-angle if back else angle,t+(q-t)*u,.004))
            a,t=path[-1]
            points.append(torso(math.pi-s*a if back else s*a,t,.004))
            K.sweep(points,.0021,'#8cd6e1',TORSO,EMIT,segments=7)
            a,t=path[3]
            angle=math.pi-s*a if back else s*a
            p=K.V(torso(angle,t,.006))
            axis=K.V((math.sin(angle)*.62,0,math.cos(angle))).normalized()
            K.torus(p,axis,.007,.0024,'#9cdeec',TORSO,EMIT,count=14,segments=6)

    for side,j in A.JOINTS.items():
        bone='arm'+side
        arc=[-math.pi+i*math.tau/54 for i in range(55)]
        K.sweep([sleeve(K,j,a,.925,.0055) for a in arc],.0019,
                '#94dce6',bone,EMIT,segments=6)
        path=((.72,.268),(.68,.410),(.62,.548),(.57,.660),(.50,.786),(.43,.923))
        K.sweep([sleeve(K,j,a,t,.005) for a,t in path],.0021,'#96dce4',bone,EMIT,segments=6)
        q=.71
        for a,t in ((q,.269),(.43,.925)):
            p=sleeve(K,j,a,t,.006)
            axis=(p-j['sh']).normalized()
            K.torus(p,axis,.0064,.0021,'#a1dce4',bone,EMIT,count=14,segments=6)
    part('Cyan circuit piping and contact rings')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.50,.14,None,0)
    K.R.MATERIALS[TRIM]=(.63,.06,None,0)
    K.R.MATERIALS[EMIT]=(.44,.08,'#86d4e6',.24)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    traces(K,A,part)

