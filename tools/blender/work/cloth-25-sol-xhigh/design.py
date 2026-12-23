"""Ember Shop Polo. Preserve the orange body, dark purple contrast and brass.

The 189 by 189 px icon puts a woven chest tag over the right of the image and
contrasting gold bands on the sleeves. The main front of the sheet is about
461 by 527 px. The side pictures show a narrow charcoal insert growing toward
the armpit. Back closure is continuous jersey with a sewn fold-down collar.
Y / half-width / front / rear:
    1.04 / .230 / .158 / -.151   bound hem and separate side fabrics
    1.28 / .240 / .179 / -.170   gathered fitted waist
    1.50 / .342 / .197 / -.182   polo buttons and embroidered tag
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

JERSEY='Ember polo orange pique'
TRIM='Ember polo dark ribbing'
BRASS='Ember polo brass hardware'
MAIN='#bd4c38'
HEM='#aa4334'
COLLAR='#463447'
SEAM='#ce6c53'
COLLAR_STITCH='#9a6572'
HEM_Y=1.037
SLEEVE_END=.233
FOLDS=((.18,-.072,.019),(.28,.084,.020),(.43,-.092,.014),
       (.55,.087,.012),(.73,-.047,.009))

def details(K,A,shell,part):
    for s in (-1,1):
        insert=[]
        for t in (.027+i*.794/31 for i in range(32)):
            spread=.25+.13*math.sin(math.pi*t)
            insert.append([torso(s*(math.pi/2+u*spread),t,.0055)
                           for u in (-1,-.89,-.50,0,.50,.89,1)])
        shell(insert,'#463846',lambda p:(-.034*p[0],0,-.044*(p[2]+.013)),TORSO,mat=TRIM)
        for k in (0,-1):
            K.sweep([r[k] for r in insert],.0018,'#795064',TORSO,TRIM,segments=6)
    part('Shaped plum contrast inserts')
    
    def fold(s,a,t,d=0):
        return torso(s*a,t,.006+d)
    for s in (-1,1):
        pattern=((.861,.352,.382),(.872,.291,.436),(.903,.204,.485),
                 (.929,.167,.573),(.957,.249,.668),(.981,.377,.751),
                 (1,.501,.822))
        rows=[[fold(s,inner+(outer-inner)*u,t,.008*math.sin(math.pi*u))
               for u in (0,.17,.38,.64,.84,1)] for t,inner,outer in pattern]
        shell(rows,COLLAR,lambda p:(-.027*p[0],-.006,-.009),TORSO,mat=TRIM)
        K.sweep([fold(s,outer-.012,t,.004) for t,_,outer in pattern],
                .0017,'#b88b63',TORSO,TRIM,segments=6)
        p=K.V(fold(s,.293,.902,.004))
        K.rod(p-K.V((0,0,.004)),p+K.V((0,0,.008)),.008,.0065,'#c5a064',TORSO,BRASS,
              segments=11,bevel=.0015,edge='#ddc179')
    shell([[torso(a,.765+i*.211/16,.009) for a in (-.113,-.087,-.044,0,.044,.087,.113)]
           for i in range(17)],COLLAR,lambda p:(0,0,-.014),TORSO,mat=TRIM)
    for t in (.800,.865,.934):
        p=K.V(torso(0,t,.008))
        K.rod(p-K.V((0,0,.007)),p+K.V((0,0,.010)),.010,.008,'#c89f59',
              TORSO,BRASS,segments=14,bevel=.002,edge='#e0bd77')
    for side,j in A.JOINTS.items():
        a=[-math.pi+i*math.tau/48 for i in range(49)]
        bone='arm'+side
        shell([[sleeve(K,j,r,t,.009) for r in a] for t in (.887,.903,.960,.986)],
              '#c09151',lambda p:(K.V(p)-j['sh']).normalized()*-.005,bone,mat=TRIM)
        for t in (.906,.963):
            K.sweep([sleeve(K,j,r,t,.011) for r in a],.0017,'#daa86a',bone,TRIM,segments=6)
        rows=[[sleeve(K,j,r,t,.016) for r in (.94,1.03,1.19,1.26)] for t in (.848,.871,.945,.979)]
        shell(rows,'#b98a52',lambda p:(K.V(p)-j['sh']).normalized()*-.008,bone,mat=TRIM)
    part('Fold-down collar, brass buttons and gold sleeve tips')

    def tag(a,t,d=0):
        return torso(.41+a,t,d)
    patch=[(-.242,.704),(.252,.704),(.252,.769),(-.242,.769)]
    A.panel(tag,patch,'#323332',TORSO,top=.007,thick=.013,b=.002,mat=TRIM)
    A.panel(tag,A.shrink(patch,.91),'#c4ad77',TORSO,top=.012,thick=.007,b=.001,mat=TRIM)
    font=(
        ('111','010','010','010','010'),('111','100','111','001','111'),
        ('101','101','101','101','111'),('110','101','110','101','101'),
        ('101','101','101','101','111'),('111','100','101','101','111'),
        ('111','010','010','010','111'),
    )
    for n,glyph in enumerate(font):
        for j,row in enumerate(glyph):
            for i,p in enumerate(row):
                if p=='1':
                    x=-.201+(4*n+i)*.0152
                    y=.759-j*.009
                    A.panel(tag,A.rect(x,y,.014,.0086),'#544937',TORSO,top=.014,
                            thick=.002,b=0,mat=TRIM)
    part('Woven TSURUGI shop badge')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.82,.025,None,0)
    K.R.MATERIALS[TRIM]=(.70,.055,None,0)
    K.R.MATERIALS[BRASS]=(.39,.42,None,0)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    details(K,A,shell,part)

