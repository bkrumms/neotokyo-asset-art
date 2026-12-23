"""Denim Overalls. Retain the dark blue bib, brick turtleneck, buckle and radio.

The 250 by 193 px icon shows folded red fabric over the arms under two wide
denim straps. The sheet's front spans about 414 by 437 px to the cut of the
trousers. The profile and rear show two denim straps that narrow into a shaped center back
panel. The torso slot covers just the upper overalls and waist.
Y / half-width / front / rear:
    1.022 / .232 / .169 / -.165   denim waist, belt and equipment clip
    1.332 / .269 / .198 / -.181   bib and contrasting pocket topstitch
    1.584 / .415 / .185 / -.181   two dark straps and red sleeve shoulders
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
        p+=amplitude*.78*math.exp(-((t-center)/.058)**2)
        p-=amplitude*.24*math.exp(-((t-center-.051)/.052)**2)
    x=math.copysign(abs(side)**.87,side)
    z=math.copysign(abs(front)**.88,front)
    return (x*(w+.47*p+offset)+.004*math.sin(math.pi*t),y,
            z*(d+p+offset)-.013*t)


def shirt_body(K,shell,part):
    angles=[-math.pi+i*math.tau/52 for i in range(53)]
    shell([[torso(a,j/31) for a in angles] for j in range(32)],
          MAIN,lambda p:(-.034*p[0],0,-.048*(p[2]+.013)),TORSO,mat=JERSEY)
    for c1,c2,color in ((.007,.050,HEM),(.946,1,COLLAR)):
        shell([[torso(a,t,.006) for a in angles] for t in (c1,(c1+c2)*.50,c2)],
              color,lambda p:(-.027*p[0],-.005,-.036*(p[2]+.013)),TORSO,mat=TRIM)
    for t in (.025,.049,.950,.970,.994):
        K.sweep([torso(a,t,.007) for a in angles],.00145,
                SEAM if t < .90 else COLLAR_STITCH,TORSO,TRIM,segments=6)
    part('Fitted jersey body, sewn hem and ribbed neckline')

JERSEY='Overalls brick ribbed knit'
TRIM='Overalls dark cuffs and collar'
DENIM='Overalls indigo denim'
BRASS='Overalls cast brass'
MAIN='#9b392f'
HEM='#8e342e'
COLLAR='#8b342e'
SEAM='#ba5a49'
COLLAR_STITCH='#ad4f43'
HEM_Y=1.030
FOLDS=((.20,-.081,.018),(.29,.086,.015),(.44,-.066,.019),
       (.56,.089,.014),(.72,-.038,.011))
BLUE='#31507f'
MID='#3d5d8e'
DEEP='#273d64'
THREAD='#a58460'

def neckline(K,shell,part):
    points=[-math.pi+i*math.tau/40 for i in range(41)]
    def neck(a,t,d=0):
        x,y,z=torso(a,.946,d)
        top=(.126+d)*math.sin(a),1.675-.026*math.cos(a),-.010+(.110+d)*math.cos(a)
        return tuple(a+(b-a)*t for a,b in zip((x,y,z),top))
    shell([[neck(a,t,d) for a in points]
           for t,d in ((0,.002),(.12,.011),(.59,.015),(.83,.012),(1,.008))],
          MAIN,lambda p:(-.062*p[0],0,-.069*(p[2]+.010)),TORSO,mat=JERSEY)
    for a in points[:-1]:
        K.sweep([neck(a,t,.014) for t in (.18,.40,.66,.86)],.0013,
                SEAM,TORSO,JERSEY,segments=5)
    K.sweep([neck(a,.979,.009) for a in points],.0038,HEM,TORSO,TRIM,segments=7)
    part('Folded rib-knit turtleneck')


def sleeves(K,A,shell,part):
    angles=[-math.pi+i*math.tau/34 for i in range(35)]
    for side,j in A.JOINTS.items():
        sh,el,hand=j['sh'],j['el'],j['hand']
        axis=(hand-sh).normalized()
        K.ball(sh,(.114,.121,.112),MAIN,'arm'+side,JERSEY,segments=20,rings=12)
        forward=K.V((0,0,1))
        sideward=axis.cross(forward).normalized()
        def fit(a,t,d=0):
            p=sh.lerp(el,-.34+1.34*t/.50) if t<.50 else el.lerp(hand,.348*(t-.50)/.50)
            r=linear(((0,.061),(.13,.139),(.24,.143),(.37,.135),(.51,.114),(.63,.122),(.83,.115),(1,.110)),t)
            r+=.010*math.sin(28*t+2.1*math.cos(a))*math.sin(math.pi*t)
            return p+(forward*math.cos(a)+sideward*math.sin(a))*(r+d)
        def inward(p):
            p=K.V(p)-sh
            return -(p-axis*p.dot(axis)).normalized()*.008
        shell([[fit(a,j0/24) for a in angles] for j0 in range(25)],MAIN,inward,
              'arm'+side,mat=JERSEY)
        v,f,c,m,_,smooth=K.R.PIECES.pop()
        weights=[]
        for p in v:
            t=min(1,max(0,(el.y+.08-p.y)/.155))
            t=t*t*(3-2*t)
            weights.append({'arm'+side:1-t,'elbow'+side:t})
        K.R.piece(v,f,c,m,weights,smooth)
        shell([[fit(a,t,.011) for a in angles] for t in (.879,.903,.965,1)],
              HEM,inward,'elbow'+side,mat=TRIM)
        for a in angles[:-1]:
            K.sweep([fit(a,t,.012) for t in (.903,.947,.990)],.0013,
                    SEAM,'elbow'+side,TRIM,segments=5)
        part('Rib-knit sleeve '+side)


def bib(K,A,shell,part):
    def bib_point(s,t,rear,d=0):
        front=((0,1.74),(.15,1.66),(.34,1.53),(.52,1.08),(.66,.72),(.74,.58))
        back=((0,1.72),(.18,1.50),(.31,1.02),(.48,.70),(.61,.51),(.72,.41))
        size=linear(back if rear else front,t)
        a=s*size
        return torso(math.pi-a if rear else a,t,.018+d)
    for rear in (False,True):
        rows=[[bib_point(u,(.726 if rear else .766)*j/23,rear)
               for u in [-1+i/13 for i in range(27)]] for j in range(24)]
        shell(rows,BLUE if not rear else DEEP,lambda p:(-.041*p[0],0,-.058*p[2]),
              TORSO,mat=DENIM)
        outer=rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1]+[r[0] for r in rows[-2:0:-1]]
        K.sweep(outer+outer[:1],.0033,THREAD,TORSO,DENIM,segments=6)
        for side in (-1,1):
            K.sweep([bib_point(side*.956,(.726 if rear else .766)*i/25,rear,.006)
                     for i in range(26)],.0017,THREAD,TORSO,DENIM,segments=6)
    def pocket(a,t,d=0):
        return torso(a,t,.028+d)
    sizes=((.390,.344),(.410,.399),(.447,.456),(.497,.466),
           (.543,.458),(.590,.451),(.637,.440),(.704,.422))
    rows=[[pocket(u*width,t) for u in [i/8 for i in range(-8,9)]] for t,width in sizes]
    shell(rows,MID,lambda p:(-.034*p[0],0,-.075*p[2]),TORSO,mat=DENIM)
    for s in (0,-1):
        K.sweep([row[s] for row in rows],.0019,THREAD,TORSO,DENIM,segments=6)
    K.sweep(rows[0],.0019,THREAD,TORSO,DENIM,segments=6)
    for t in (.671,.695):
        K.sweep([pocket(i*.420/12,t,.003) for i in range(-12,13)],
                .0019,THREAD,TORSO,DENIM,segments=6)
    part('Indigo bib, rear panel and stitched patch pocket')

    for side in (-1,1):
        path=((side*.133,1.488,.190),(side*.147,1.559,.157),(side*.165,1.623,.107),
              (side*.163,1.654,.032),(side*.144,1.660,-.032))
        span=(-1,-.78,-.35,0,.35,.78,1)
        rows=[[(x+side*v*.026,y+(.002 if abs(v)<.9 else 0),z) for v in (-1,-.78,-.35,0,.35,.78,1)]
              for x,y,z in path]
        for i in range(19):
            v=i/18
            a=.780-.419*v
            t=.998-.299*v
            rows.append([torso(math.pi-side*(a+u*.113),t,.017+.011*v**4)
                         for u in span])
        shell(rows,BLUE,lambda p:(-.116*p[0],-.017,-.251*p[2]),TORSO,mat=DENIM)
        for u in (1,-2):
            K.sweep([row[u] for row in rows],.0018,THREAD,TORSO,DENIM,segments=6)
        f=A.plane(path[0])
        A.panel(f,A.rect(0,.015,.061,.023),'#a7854f',TORSO,top=.007,thick=.017,b=.004,
                mat=BRASS,edge='#c4a67c')
        K.rod(f(0,-.015,-.003),f(0,-.015,.014),.018,.016,'#c29e5f',TORSO,BRASS,
              segments=16,bevel=.0033,edge='#d8b675')
    part('Fitted denim shoulder straps and brass slide fasteners')


def belt(K,A,shell,part):
    angles=[i*math.tau/60 for i in range(61)]
    def wrapped(a,y,d):
        return ((.233+d)*math.sin(a),y,(.166+d)*math.cos(a))
    shell([[wrapped(a,y,d) for a in angles] for y,d in ((.986,0),(.995,.012),(1.061,.012),(1.070,0))],
          '#554435',lambda p:(-.06*p[0],0,-.061*p[2]),'hips',mat='leather')
    for a in (-2.51,-1.43,-.64,.56,1.45,2.36):
        shell([[wrapped(a+u,y,.018) for u in (-.059,-.038,.039,.060)]
               for y in (.978,1.002,1.051,1.078)],BLUE,
              lambda p:(-.06*p[0],0,-.051*p[2]),'hips',mat=DENIM)
    f=A.plane((.013,1.027,.186))
    A.panel(f,A.rect(0,0,.111,.069),'#ad8b54','hips',top=.016,thick=.026,b=.008,
            mat=BRASS,edge='#cfaf78')
    A.panel(f,A.rect(0,0,.084,.048),'#534437','hips',top=.019,thick=.011,b=.004,mat='leather')
    K.rod(f(-.038,0,.023),f(.009,0,.023),.006,.005,'#c5a46e','hips',BRASS,
          segments=11,bevel=.001)
    part('Leather work belt and brass frame buckle')

    f=A.plane((-.235,1.010,.070),(0,0,1),(0,1,0),(-1,0,0))
    K.bar(f(0,0,.017),(.026,.084,.040),'#292d33','hips','steel',bevel=.009,
          edge='#4a4f5a')
    A.panel(f,A.rect(0,.021,.060,.083),'#373943','hips',top=.047,thick=.014,b=.003,mat='steel')
    for i in range(5):
        A.panel(f,A.rect(0,.006+i*.011,.044,.004),'#1b2027','hips',top=.049,
                thick=.005,b=.001,mat='steel')
    K.rod(f(-.012,.072,.023),f(-.016,.143,.024),.007,.003,'#292d34','hips','steel',
          segments=11,bevel=.002,edge='#4a515c')
    part('Clipped belt radio')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.87,.02,None,0)
    K.R.MATERIALS[TRIM]=(.79,.03,None,0)
    K.R.MATERIALS[DENIM]=(.72,.07,None,0)
    K.R.MATERIALS[BRASS]=(.39,.42,None,0)
    shirt_body(K,shell,part)
    neckline(K,shell,part)
    sleeves(K,A,shell,part)
    bib(K,A,shell,part)
    belt(K,A,shell,part)

