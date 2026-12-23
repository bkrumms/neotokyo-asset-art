"""Island Lei Shirt. A cobalt hibiscus shirt under a gathered orange-pink lei.

The 197 by 197 px source places large pale blossoms under the flower garland.
The sheet's main front measures about 394 by 466 px and the back repeats the
printed motifs below a sewn yoke. Side pictures show the slight shirt-tail
curve and the garland following the folded collar all around the neck.
Y / half-width / fore / aft:
    1.04 / .228 / .161 / -.158   rounded button-front hem
    1.31 / .254 / .181 / -.178   loose woven shirt with flat printed motifs
    1.50 / .343 / .236 / -.198   front lei petals, shirt and cap sleeves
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
    angles=[-math.pi+i*math.tau/52 for i in range(53)]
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
        shell([[sleeve(K,j,a,v/17) for a in angles] for v in range(18)],
              MAIN,back,bone,mat=JERSEY)
        shell([[sleeve(K,j,a,v,.005) for a in angles] for v in (.947,.972,1)],
              HEM,back,bone,mat=TRIM)
        for t in (.125,.940,.985):
            K.sweep([sleeve(K,j,a,t,.0055) for a in angles],.00145,SEAM,bone,TRIM,segments=6)
        part('Fitted sleeve '+side)

JERSEY='Island printed cotton'
TRIM='Island collar and hem cotton'
PETAL='Island fresh lei petals'
SEED='Island brass and pollen'
MAIN='#3267a4'
HEM='#2a568a'
COLLAR='#274676'
SEAM='#608abb'
COLLAR_STITCH='#6b9ec8'
HEM_Y=1.037
SLEEVE_END=.237
FOLDS=((.16,-.060,.016),(.30,.087,.020),(.43,-.070,.013),
       (.55,.079,.014),(.73,-.043,.010))

def imprint(K,shell,map_point,a,t,r,aspect,tilt,bone):
    def xy(u,v):
        return map_point(a+r*u,t+r*aspect*v,.0045)
    for petal in range(5):
        angle=tilt+petal*math.tau/5
        cs,sn=math.cos(angle),math.sin(angle)
        points=[K.V(xy(cs*h-sn*w*u,sn*h+cs*w*u))
                for h,w in ((.12,.11),(.32,.23),(.55,.36),(.82,.39),(1.02,.24),(1.08,.027))
                for u in (-1,0,1)]
        quads=[(i,i+1,i+4,i+3) for i in range(14) if i%3!=2]
        n=K.V(map_point(a,t,.020))-K.V(map_point(a,t,0))
        if (points[1]-points[0]).cross(points[4]-points[1]).dot(n)<0:
            quads=[q[::-1] for q in quads]
        K.R.piece(points,quads,'#aac9dd',JERSEY,bone,True)
    track=[xy(q*.53,q*1.18) for q in (.08,.23,.42,.66,.83,1)]
    K.sweep(track,[.0018,.0028,.0026,.0022,.0015,.0016],'#a9c7df',bone,JERSEY,segments=5)


def prints(K,A,shell,part):
    for a,t,r,angle in (
        (-1.02,.73,.172,.68),(-.55,.49,.233,.30),(.38,.58,.224,-.44),
        (.93,.79,.193,.12),(1.85,.73,.195,.8),(2.47,.93,.157,-.36),
        (2.89,.54,.26,.48),(-2.57,.76,.229,.26),(-1.93,.435,.195,-.52),
        (2.24,.25,.225,.72),(-2.67,.23,.204,.4),(-1.23,.187,.223,.24),
        (-.19,.175,.222,-.42),(.835,.244,.237,.56),(1.46,.405,.193,.3),
        (-.361,.889,.147,.85),(3.15,.17,.182,-.33),
    ):
        imprint(K,shell,torso,a,t,r,.44,angle,TORSO)
    part('Pale hibiscus screen printing on front and back')
    for side,j in A.JOINTS.items():
        def mapped(a,t,d):return sleeve(K,j,a,t,d)
        for a,t,r,tilt in ((.02,.505,.320,.33),(1.56,.655,.325,-.43),
                           (-1.85,.513,.320,.71),(2.62,.357,.274,.13)):
            imprint(K,shell,mapped,a,t,r,.68,tilt,'arm'+side)
        part('Printed hibiscus sleeve '+side)


def tailored(K,A,shell,part):
    # The front opening and collar overlapping the sewn shirt body.
    rows=[[torso(a,t,.012) for a in (-.111,-.086,-.024,.026,.091,.112)]
          for t in (.012+i*.96/23 for i in range(24))]
    shell(rows,'#2c5790',lambda p:(-.032*p[0],0,-.044*p[2]),TORSO,mat=TRIM)
    for a in (-.081,.079):
        K.sweep([torso(a,t,.015) for t in [i/27 for i in range(1,27)]],.0017,SEAM,
                TORSO,TRIM,segments=6)
    for t in (.18,.29,.40,.51,.62,.73,.83):
        p=K.V(torso(0,t,-.002))
        K.rod(p,p+K.V((0,0,.028)),.011,.010,'#c5a064',TORSO,SEED,
              segments=14,bevel=.0025,edge='#e3c07c')
        for x in (-.0024,.0024):
            a=p+K.V((x,0,.0255))
            K.rod(a,a+K.V((0,0,.003)),.0016,.0014,'#7f6646',TORSO,SEED,
                  segments=7,bevel=.0005)
    for s in (-1,1):
        lapel=((.847,.393,.410),(.858,.327,.458),(.884,.238,.493),(.918,.197,.556),
               (.947,.239,.639),(.975,.363,.717),(.995,.480,.814))
        rows=[[torso(s*(inner+(outer-inner)*u),t,.009+.009*math.sin(math.pi*u))
               for u in (0,.17,.38,.64,.84,1)] for t,inner,outer in lapel]
        shell(rows,COLLAR,lambda p:(-.030*p[0],-.006,-.015),TORSO,mat=TRIM)
        K.sweep([row[-1] for row in rows],.0018,SEAM,TORSO,TRIM,segments=6)
    pocket=[(.415,.579),(.761,.579),(.780,.743),(.414,.743),(.371,.696)]
    A.panel(torso,pocket,'#3267a0',TORSO,top=.010,thick=.012,b=.003,mat=JERSEY,edge=SEAM)
    K.sweep([torso(a,t,.015) for a,t in pocket+pocket[:1]],.0016,SEAM,TORSO,TRIM,segments=6)
    a=[math.radians(111+j*138/40) for j in range(41)]
    K.sweep([torso(q,.869,.006) for q in a],.0022,SEAM,TORSO,TRIM,segments=6)
    part('Tailored collar, sewn pocket and brass button closure')


def lei(K,shell,part):
    def necklace(a):
        c=math.cos(a)
        front=max(0,c)
        t=.987-.247*front**1.82
        x,y,z=torso(a-.29*math.sin(2*a)*front,t,.031+.016*front)
        return K.V((x,y+.006*max(0,-c),z))
    arc=[-math.pi+i*math.tau/72 for i in range(73)]
    K.sweep([necklace(a) for a in arc],.008,'#617251',TORSO,'leather',segments=8)
    colors=('#cb6996','#d98b56','#d7ab5f','#d5789b','#d88860')
    for i in range(22):
        a=i*math.tau/22
        front=max(0,math.cos(a))
        p=necklace(a)
        outward=K.V((math.sin(a)*.79,.50+.30*front,math.cos(a))).normalized()
        along=(necklace(a+.05)-necklace(a-.05)).normalized()
        up=outward.cross(along).normalized()
        along=up.cross(outward).normalized()
        p+=outward*(.004+.014*front)
        count=5
        r=.031+.020*front+.003*math.sin(i*3)
        for j in range(count):
            angle=j*math.tau/count+i*.39
            u=up*math.cos(angle)+along*math.sin(angle)
            v=outward.cross(u).normalized()
            rows=[]
            for h,w,z in ((0,.13,0),(.29,.36,.05),(.61,.46,.19),(.85,.36,.20),(1,.035,.14)):
                rows.append([p+u*(r*h)+v*(r*w*k)+outward*(r*(z-.12*k*k))
                             for k in (-1,0,1)])
            color=colors[i%len(colors)]
            shell(rows,color,tuple(-outward*.004),TORSO,mat=PETAL)
            if i%3==0 and front>.4:
                K.sweep([row[1] for row in rows[1:-1]],.0010,
                        K.lighten(color,.28),TORSO,PETAL,segments=5)
        K.rod(necklace(a)-outward*.002,p+outward*.011,.006,.004,'#d5a254',TORSO,SEED,
              segments=9,bevel=.0016)
        K.ball(p+outward*.011,.0035,'#dfb76c',TORSO,SEED,segments=7,rings=4)
    part('Strung pink, orange and gold hibiscus lei')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.82,.03,None,0)
    K.R.MATERIALS[TRIM]=(.74,.04,None,0)
    K.R.MATERIALS[PETAL]=(.62,.03,None,0)
    K.R.MATERIALS[SEED]=(.48,.22,None,0)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    prints(K,A,shell,part)
    tailored(K,A,shell,part)
    lei(K,shell,part)

