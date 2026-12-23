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
        shell([[flank(z+(a-z)*u,y,d) for u in (0,.12,.34,.55,.75,.90,1)]
               for y,z,a,d in ((.195,-.093,.015,0),(.230,-.167,.102,.007),(.252,-.172,.139,.008),
                               (.299,-.182,.124,.009),(.335,-.164,.108,.008),
                               (.374,-.133,.080,.007),(.394,-.095,.056,.005),(.409,-.052,-.016,.001))],
              STEEL,(-side*.031,0,0),mat='steel')
        plate(lambda z,y,d:flank(z,y,.009+d),[(.068,.267),(.015,.309),(-.069,.309),
              (-.127,.265),(-.143,.216),(-.087,.169),(-.011,.175),(.052,.218)],DARK,.029,EDGE)
        plate(flank,[(-.103,.187),(-.149,.241),(-.217,.251),(-.255,.214),(-.234,.157),
                     (-.158,.132)],TEAL,.023,TEAL_EDGE)
        # The ribbed green arm follows a single tapered curved profile.
        stations=[(.236,.256,-.010,.019),(.240,.223,.044,.024),(.229,.182,.088,.024),
                  (.204,.134,.138,.021),(.175,.090,.180,.018),(.135,.046,.217,.014),
                  (.096,.011,.248,.004)]
        path,radii=[],[]
        for (x,y,z,r),(a,b,c,d) in zip(stations,stations[1:]):
            for i in range(7):
                t=i/7
                path.append((side*(x+(a-x)*t),y+(b-y)*t,z+(c-z)*t))
                radii.append((r+(d-r)*t)*(.86 if i in (1,4) else 1))
        x,y,z,r=stations[-1]
        path.append((side*x,y,z))
        radii.append(r)
        K.sweep(path,radii,MOSS,'','steel',segments=9)
        trace([(side*(x+.008),y+.002,z+.005) for x,y,z,_ in stations[1:-1]],.0020,MOSS_EDGE)
        K.rod((side*.221,.268,-.015),(side*.236,.246,.005),.027,.023,STEEL,
              mat='steel',segments=12,bevel=.0016)
        aerial=[(side*.180,.446,-.125),(side*.205,.511,-.142),(side*.222,.568,-.175),
                (side*.238,.629,-.198),(side*.244,.685,-.219)]
        K.rod(aerial[0],aerial[1],.024,.015,DARK,mat='helm',segments=11)
        K.sweep(aerial[1:],[.015,.015,.011,.0028],MOSS,'','steel',segments=8)
        part(('Left' if side>0 else 'Right')+' shell hinges, ribbed green mandible and antenna')

    def rear(x,y,d=0):
        width,f,b=at(y)
        v=min(.996,abs(x)/(width+.014))
        return (x,y,(f+b)/2-((f-b)/2+.016)*(1-v**(2/.84))**.40-d)
    tile(rear,((.107,.057,-.003),(.148,.109,0),(.184,.133,0),(.213,.151,0),
               (.246,.145,0),(.268,.139,-.004)),DARK,.027)
    for y in (.225,.204,.184,.163):
        tile(rear,[(h,.053,.006) for h in (y-.005,y,y+.005)],BLACK,.011,'steel')
    part('Inferred rear maintenance cover and exhaust')
