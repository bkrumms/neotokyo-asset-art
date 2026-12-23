# Mantis Flight Helm (helm/33)
# Front 360 x 493 px, profile 418 x 400 px. The helmet body is around 449 px
# tall, with ribbed paired mandibles reaching another 45 px below it. The
# original also shows two green antennae extending above the aft shell.
#      Station        Y    half width   front Z    rear Z
#      antennae      .687    .252        -.053      -.223
#      teal crown    .578    .070        +.053      -.126
#      violet lens   .278    .213        +.289      -.271
#      mandible tip  .009    .094        +.247      -.135
# Rear construction is inferred from the visible taper: inset charcoal vents
# sit within the same teal shell, between the paired silver side pads.
import math

COVERS = 'head'

TEAL = '#487b83'
TEAL_EDGE = '#70969c'
STEEL = '#697680'
EDGE = '#9ba2a4'
MOSS = '#597846'
MOSS_EDGE = '#8faa69'
DARK = '#334452'
BLACK = '#1a2630'

S=[(.026,.088,.166,-.099),(.063,.124,.208,-.139),(.111,.160,.223,-.185),
   (.167,.190,.232,-.225),(.223,.214,.230,-.251),(.278,.226,.230,-.267),
   (.337,.233,.225,-.274),(.392,.225,.216,-.264),(.446,.212,.193,-.245),
   (.490,.185,.164,-.220),(.529,.155,.123,-.183),(.557,.118,.077,-.143),
   (.576,.073,.033,-.102),(.587,.035,-.008,-.065),(.591,.007,-.029,-.046)]


def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]


def model(K,A,shell,part,w):
    def plate(f,p,c,d=.025,edge=None,mat='helm'):
        A.panel(f,p,c,'',0,d,.004,mat,edge)
    def trace(p,r,c,mat='steel'):
        K.sweep(p,r,c,'',mat,segments=6)
    def tile(mapping,stations,tint,thickness,mat='helm'):
        shell([[mapping(u*width,y,d) for u in (-1,-.80,-.43,0,.43,.80,1)]
               for y,width,d in stations],tint,(0,0,thickness),mat=mat)
    def radial(a,y,d=0):
        width,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((width+d)*math.copysign(abs(s)**.84,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.80,c))
    def inset(p):
        return (-p.x*.072,-.006,-(p.z+.026)*.078)
    K.solid([[radial(math.tau*i/36,y,-.006) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.012,.086,.088,0,-.017),(.031,.103,.111,0,-.023),(.084,.125,.137,0,-.028)],
           BLACK,'','rubber',n=24)
    part('Closed flight pressure shell')

    def crown(a,h,d=0):
        y=.370+.032*abs(math.sin(a))-.10*(1-math.cos(a))/2
        return radial(a,y+(.591-y)*h,.015+.020*max(0,math.cos(a))*(1-h)+d)
    for side in (-1,1):
        for a,b,tint in ((0,.536,TEAL),(.553,1.161,TEAL),(1.178,1.77,'#3f6e78'),
                         (1.79,2.36,TEAL),(2.38,math.pi,'#3f6c75')):
            cols=[side*(a+(b-a)*i/9) for i in range(10)]
            for lo,hi in ((.111,.490),(.505,1)):
                shell([[crown(a,lo+(hi-lo)*t,-.004 if t in (0,1) else 0) for a in cols]
                       for t in (0,.075,.29,.52,.75,.92,1)],tint,inset,mat='helm')
        arc=[side*1.16*i/22 for i in range(23)]
        shell([[crown(a,t,d) for a in arc] for t,d in ((0,.008),(.03,.012),(.083,.012),(.124,.005))],
              STEEL,inset,mat='helm')
        trace([crown(a,.081,.013) for a in arc],.0017,EDGE)
    part('Teal segmented crown and silver brow armor')

    half=[((0,.198,.265),(0,.364,.286)),((.051,.201,.262),(.054,.363,.282)),
          ((.089,.214,.250),(.094,.365,.271)),((.129,.227,.223),(.138,.368,.250)),
          ((.159,.245,.203),(.170,.361,.226)),((.180,.268,.168),(.196,.350,.189)),
          ((.204,.294,.124),(.215,.331,.141)),((.211,.312,.098),(.217,.325,.097))]
    lenses=[tuple((-x,y,z) for x,y,z in p) for p in half[:0:-1]]+half
    def optic(p,t,d=0):
        x,y,z=(a+(b-a)*t for a,b in zip(*p))
        return (x+x*d*1.7,y,z+.010*math.sin(math.pi*t)+d*(1-2.6*abs(x)))
    loop=([optic(p,0,-.006) for p in lenses]+[optic(p,1,-.006) for p in lenses[::-1]]+
          [optic(lenses[0],0,-.006)])
    trace(loop,.0091,BLACK,'rubber')
    shell([[optic(p,t) for p in lenses] for t in (0,.06,.20,.42,.63,.81,1)],'#53427f',
          (0,0,-.013),mat='glass')
    trace([optic(p,.09,.002) for p in lenses[1:-1]],.0022,'#9b87b9','glass')
    for i in (4,6,8,10):
        trace([optic(lenses[i],t,.0017) for t in (.17,.38,.60,.78,.94)],.0016,'#9580b6','glass')
    part('Broad dark violet flight visor')

    def face(x,y,d=0):
        width,f,b=at(y)
        a=min(.996,abs(x)/(width+.018))
        return (x,y,(f+b)/2+((f-b)/2+.028)*(1-a**(2/.84))**.40+d)
    tile(face,((.045,.043,-.004),(.095,.080,0),(.138,.098,0),(.180,.115,0),
               (.206,.090,-.004)),STEEL,-.033,'steel')
    for y,width in ((.154,.142),(.127,.122),(.101,.097),(.078,.071)):
        tile(face,[(h,width*.5,.006) for h in (y-.005,y,y+.005)],BLACK,-.011,'steel')
    plate(lambda x,y,d:face(x,y,.007+d),A.rect(0,.052,.090,.031),TEAL,.019,TEAL_EDGE)
    part('Silver slotted jaw plate and teal throat latch')

    for side in (-1,1):
        def flank(z,y,d=0):
            w,f,b=at(y)
            m,e=(f+b)/2,(f-b)/2+.018
            a=min(.997,abs(z-m)/e)
            return (side*((w+.013)*(1-a**(2/.80))**(.84/2)+d),y,z)
        swept=[(.104,.274),(.104,.322),(.008,.393),(-.114,.392),(-.169,.356),
               (-.163,.304),(-.057,.241),(.057,.224)]
        stepped=[(.053,.220),(-.074,.290),(-.168,.341),(-.179,.290),(-.143,.253),
                 (-.143,.219),(-.084,.183),(-.044,.155),(.016,.164)]
        for shape,face_tint,depth in ((swept,STEEL,.020),(stepped,'#52616f',.016)):
            plate(lambda z,y,d:flank(z,y,depth+d),shape,DARK,.048,EDGE)
            plate(lambda z,y,d:flank(z,y,depth+.006+d),A.shrink(shape,.87),face_tint,.024,EDGE)
        plate(flank,[(-.116,.188),(-.152,.235),(-.198,.249),(-.225,.218),(-.205,.163),
                     (-.158,.136)],TEAL,.025,TEAL_EDGE)
        for z,y in ((.073,.265),(-.097,.369),(-.148,.303),(-.107,.223)):
            point=K.V(flank(z,y,.018))
            n=K.V((side,.035,z)).normalized()
            K.rod(point-n*.036,point+n*.014,.0062,.0048,BLACK,mat='steel',segments=8,bevel=.001)

        rails=(
            [(.233,.253,.023,.018),(.235,.216,.064,.019),(.223,.174,.097,.020),
             (.199,.130,.140,.018),(.168,.093,.180,.015),(.132,.056,.214,.012),
             (.095,.028,.242,.0048)],
            [(.232,.225,-.022,.016),(.236,.184,.024,.018),(.222,.144,.070,.019),
             (.202,.105,.111,.018),(.170,.073,.155,.014),(.137,.046,.198,.011),
             (.107,.021,.226,.0043)],
        )
        shell([[(side*(x+(a-x)*u-.015),y+(b-y)*u,z+(c-z)*u)
                for u in (0,.25,.50,.75,1)] for (x,y,z,_),(a,b,c,_) in zip(*rails)],
              DARK,(-side*.031,0,-.007),mat='helm')
        for stations in rails:
            path,radii=[],[]
            for (x,y,z,r),(a,b,c,d) in zip(stations,stations[1:]):
                for i in range(8):
                    t=i/8
                    path.append((side*(x+(a-x)*t),y+(b-y)*t,z+(c-z)*t))
                    radii.append((r+(d-r)*t)*(.88 if i in (1,5) else 1))
            x,y,z,r=stations[-1]
            path.append((side*x,y,z))
            radii.append(r)
            K.sweep(path,radii,MOSS,'','steel',segments=10,hint=(1,0,0))
            for i in (0,5):
                x,y,z,r=stations[i]
                a,b,c,_=stations[i+1]
                root=K.V((side*x,y,z))
                axis=(K.V((side*a,b,c))-root).normalized()
                K.rod(root-axis*.011,root+axis*.006,r*1.33,r*1.20,STEEL,
                      mat='steel',segments=10,bevel=.0016)
        aerial=[(side*.180,.446,-.125),(side*.205,.511,-.142),(side*.222,.568,-.175),
                (side*.238,.629,-.198),(side*.244,.685,-.219)]
        K.rod(aerial[0],aerial[1],.024,.015,DARK,mat='helm',segments=11)
        K.sweep(aerial[1:],[.015,.015,.011,.0028],MOSS,'','steel',segments=8)
        part(('Left' if side>0 else 'Right')+' swept temple panels, mounted twin mandible rails and antenna')

    def rear(x,y,d=0):
        width,f,b=at(y)
        v=min(.996,abs(x)/(width+.014))
        return (x,y,(f+b)/2-((f-b)/2+.016)*(1-v**(2/.84))**.40-d)
    tile(rear,((.107,.057,-.003),(.148,.089,0),(.184,.105,0),(.213,.117,0),
               (.246,.117,0),(.268,.107,-.004)),DARK,.027)
    for y in (.225,.204,.184,.163):
        tile(rear,[(h,.053,.006) for h in (y-.005,y,y+.005)],BLACK,.011,'steel')
    part('Inferred rear maintenance cover and exhaust')
