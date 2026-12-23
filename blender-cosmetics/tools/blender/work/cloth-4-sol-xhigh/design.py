"""Indigo Cowl Top. A sleeveless cropped top hangs over a separate mauve belt.

The 164 x 192 px icon has a dark draped cowl, purple necklace and open
midriff. On the sheet the shoulder span in the center view is about 466 px
and the ragged body is 475 px tall before the gap to the belt. The profile
pictures a broad armhole and shallow chest drape. Keep the split hem and back
fraying. The torso slot uses a muted fitted inner garment behind the crop.
Y / half-width / front Z / rear Z:
    1.028 / .231 / .172 / -.168   decorative belt at the hips
    1.24 / .220 / .174 / -.161   torn crop and exposed contrasting lining
    1.49 / .328 / .206 / -.177   cowl fold and bare armhole edge
"""
import math

COVERS='torso'
KNIT='Indigo cowl jersey'
LEATHER='Indigo waist leather'
ALLOY='Indigo silver closure'
INDIGO='#474778'
SILK='#2d2b58'
PLUM='#745a91'
FADE='#8a7fa5'
SHADOW='#372b45'
INK='#28242e'
SILVER='#a8adba'


def linear(stations,t):
    for (a,x),(b,y) in zip(stations,stations[1:]):
        if t<=b:
            return x+(y-x)*(t-a)/(b-a)
    return stations[-1][1]


def cropped(a,t,d=0):
    s,c=math.sin(a),math.cos(a)
    noise=.025*abs(math.sin(13*a+.9))+.016*abs(math.sin(25*a-1.2))
    y0=1.122+.136*max(0,c+.035)**9+.038*max(0,-c)**3+.036*s+noise
    y1=1.607+.043*abs(s)-.044*max(0,c)
    y=y0+(y1-y0)*t
    w=linear(((0,.225),(.27,.233),(.53,.274),(.74,.321),(.84,.347),(.93,.265),(1,.149)),t)
    r=linear(((0,.156),(.30,.169),(.56,.183),(.73,.188),(.85,.163),(.92,.136),(1,.116)),t)
    gathers=.014*math.sin(24*t+3*s)*math.sin(math.pi*t)*(.30+.70*abs(c))
    x=math.copysign(abs(s)**.85,s)*(w+.56*gathers+d)
    z=math.copysign(abs(c)**.88,c)*(r+gathers+d)-.012*t
    return(x,y,z)


def shell_with_openings(K):
    cols,rows=68,28
    vertices=[K.V(cropped(-math.pi+i*math.tau/cols,j/rows))
              for j in range(rows+1) for i in range(cols)]
    n=len(vertices)
    vertices+=[v+K.V((-.042*v.x,0,-.055*(v.z+.012))) for v in vertices]
    faces=[]
    colors=[]
    edges={}
    for j in range(rows):
        t=(j+.5)/rows
        for i in range(cols):
            a=-math.pi+(i+.5)*math.tau/cols
            holes=((1.5708,.66,.36,.218),(-1.5708,.66,.36,.218),
                   (.47,.19,.099,.083),(.64,.251,.088,.062),(-2.40,.12,.129,.084),
                   (-.69,.058,.106,.074))
            if any(((a-a0)/w)**2+((t-t0)/h)**2 <1 for a0,t0,w,h in holes):
                continue
            q=(i+1)%cols
            f=(j*cols+i,j*cols+q,(j+1)*cols+q,(j+1)*cols+i)
            faces.extend((f,[k+n for k in f[::-1]]))
            colors.extend((INDIGO,SILK))
            for one,two in zip(f,f[1:]+f[:1]):
                key=tuple(sorted((one,two)))
                if key in edges:
                    del edges[key]
                else:
                    edges[key]=(one,two)
    for a,b in edges.values():
        faces.append((a,a+n,b+n,b))
        colors.append(FADE)
    K.R.closed_solid(vertices,faces,colors,KNIT,'torso',True)


def tunic(K,A,shell,part):
    A.loft([(1.032,.205,.147,0,0),(1.126,.211,.151,0,0),(1.234,.218,.151,0,0),
            (1.339,.236,.156,0,-.002),(1.443,.274,.160,0,-.006),
            (1.546,.275,.141,0,-.012),(1.594,.153,.109,0,-.016)],
           SHADOW,'torso',mat=KNIT,p=.86,n=34)
    shell_with_openings(K)
    def track(stations):
        samples=[(a+(b-a)*u/4,t+(v-t)*u/4) for (a,t),(b,v) in zip(stations,stations[1:]) for u in range(4)]
        return [cropped(a,t,.006) for a,t in samples+[stations[-1]]]
    for side in (-1,1):
        points=track([(side*a,t) for a,t in (
            (1.12,.901),(1.08,.804),(.93,.657),(.82,.567),(.71,.492),(.51,.452),(.29,.437)
        )])
        K.sweep(points,.0026,FADE,'torso',KNIT,segments=6)
        back=track([(math.pi-side*a,t) for a,t in (
            (1.28,.906),(.98,.725),(.80,.559),(.63,.496),(.33,.464),(.00,.459)
        )])
        K.sweep(back,.0026,FADE,'torso',KNIT,segments=6)
    for a,t,w,h in ((.47,.190,.093,.071),(.64,.250,.094,.061),(-2.4,.124,.127,.086)):
        outline=[cropped(a+w*math.cos(j*math.tau/20),t+h*math.sin(j*math.tau/20),.004)
                 for j in range(21)]
        K.sweep(outline,.0023,FADE,'torso',KNIT,segments=5)
    part('Sleeveless indigo crop, torn hem and fitted dark inner layer')


def cowl(K,shell,part):
    def drape(a,t,d=0):
        s,c=math.sin(a),math.cos(a)
        w=.128+.082*t+.006*math.sin(t*16)
        z=.105+.087*t+.011*math.sin(t*17+.3)
        y=1.655-t*(.035+.156*max(0,c)**1.5+.121*max(0,-c)**1.35)-.026*c
        return ((w+d)*s,y+.006*s*t,-.013+(z+d)*c)
    arc=[-math.pi+i*math.tau/68 for i in range(69)]
    shell([[drape(a,j/22) for a in arc] for j in range(23)],SILK,
          lambda p:(-.038*p[0],-.007,-.055*(p[2]+.013)),'torso',mat=KNIT)
    for t,r,color in ((.25,.007,'#3d3a68'),(.55,.008,'#36335d'),(.78,.006,'#34325b'),
                      (.97,.005,INDIGO)):
        K.sweep([drape(a,t,.004) for a in arc],r,color,'torso',KNIT,segments=7)
    def collar(a,v):
        c,s=math.cos(a),math.sin(a)
        return ((.127+.008*v)*s,1.672-.036*max(0,c)**2-.024*v,
                -.013+(.105+.016*v)*c)
    shell([[collar(a,t) for a in arc] for t in (0,.30,.66,1)],PLUM,
          lambda p:(-.049*p[0],0,-.052*(p[2]+.013)),'torso',mat=KNIT)
    for a in (-.83,-.36,.39,.84):
        K.sweep([collar(a,1),drape(a,.32,-.004),drape(a,.56,.003)],
                .006,PLUM,'torso',KNIT,segments=7)
    part('Layered drape and violet collar lattice')


def closure(K,A,shell,part):
    angles=[i*math.tau/64 for i in range(65)]
    def at(a,y,d):
        return ((.226+d)*math.sin(a),y,(.162+d)*math.cos(a))
    shell([[at(a,y,d) for a in angles] for y,d in ((.993,0),(.998,.010),(1.058,.010),(1.063,0))],
          INK,lambda p:(-.056*p[0],0,-.058*p[2]),'hips',mat=LEATHER)
    for a in (-2.52,-1.44,-.67,.58,1.51,2.43):
        shell([[at(a+u,y,.016) for u in (-.062,-.041,.043,.061)] for y in (.989,1.005,1.051,1.069)],
              '#5e4359',lambda p:(-.059*p[0],0,-.055*p[2]),'hips',mat=LEATHER)
    f=A.plane((0,1.028,.181))
    for s in (-1,1):
        face=[(s*x,y) for x,y in ((.010,-.014),(.039,-.031),(.081,-.030),(.083,.033),
                                  (.041,.034),(.010,.013))]
        A.panel(f,face,SILVER,'hips',top=.018,thick=.027,b=.006,mat=ALLOY,edge='#c5c9ce')
    A.panel(f,A.rect(0,0,.036,.020),INK,'hips',top=.026,thick=.016,b=.004,mat=ALLOY,edge=SILVER)
    part('Mauve belt loops and two-piece silver buckle')


def model(K,A,shell,part,w):
    K.R.MATERIALS[KNIT]=(.86,.02,None,0)
    K.R.MATERIALS[LEATHER]=(.75,.05,None,0)
    K.R.MATERIALS[ALLOY]=(.39,.45,None,0)
    tunic(K,A,shell,part)
    cowl(K,shell,part)
    closure(K,A,shell,part)
