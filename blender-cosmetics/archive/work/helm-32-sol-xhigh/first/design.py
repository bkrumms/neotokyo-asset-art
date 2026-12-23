# Crystal Spire Mask (helm/32)
# Front 336 x 473 px from the fin to the helmet base. The sheet lens spans
# about 213 px. The source shows strong upright blue fins running down the
# face, with a narrow pair of aft spikes. Keep the face covered.
#      Station         Y    half width   fore Z     rear Z
#      central spire  .720     .030      +.149       -.121
#      side spires   .665     .181      +.160       -.133
#      teal optics   .285     .217      +.296       -.277
#      chin shield   .050     .068      +.230       -.128
# The sheet's flared collar reduces to a compact mounting collar. The cold
# crystalline fins, cyan faceplate and steel blue jaw rails define the model.
import math

COVERS = 'head'
BLUE = '#415a8b'
LAVENDER = '#6473a1'
ICE = '#91b9cb'
STEEL = '#63717c'
STEEL_EDGE = '#9ba6aa'
DARK = '#28384a'
BLACK = '#18232f'

S=[(.024,.087,.157,-.089),(.057,.119,.210,-.130),(.105,.157,.221,-.174),
   (.158,.188,.233,-.221),(.218,.214,.234,-.253),(.275,.224,.225,-.272),
   (.327,.230,.219,-.276),(.379,.227,.216,-.262),(.431,.212,.194,-.244),
   (.481,.180,.160,-.216),(.524,.148,.114,-.175),(.554,.110,.075,-.138),
   (.578,.066,.023,-.096),(.588,.031,-.010,-.062),(.590,.007,-.031,-.045)]


def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]


def model(K,A,shell,part,w):
    def plate(f,shape,c,dep=.024,edge=None,mat='helm'):
        A.panel(f,shape,c,'',0,dep,.0038,mat,edge)

    def trace(points,radius,color,mat='steel'):
        K.sweep(points,radius,color,'',mat,segments=6)

    def radial(a,y,d=0):
        width,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((width+d)*math.copysign(abs(s)**.81,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.79,c))

    def inside(p):
        return (-p.x*.080,-.005,-(p.z+.029)*.081)

    K.solid([[radial(math.tau*i/36,y,-.006) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.014,.088,.087,0,-.015),(.022,.112,.117,0,-.024),(.078,.128,.142,0,-.034)],
           DARK,'','rubber',n=24)
    part('Closed inner mask and compact neck seat')

    def cap(a,h,d=0):
        y=.382+.073*abs(math.sin(a))-.047*(1-math.cos(a))/2
        return radial(a,y+(.590-y)*h,.018+d)

    for side in (-1,1):
        for a,b,c in ((0,.56,STEEL),(.579,1.19,'#6d7785'),(1.209,1.81,STEEL),
                      (1.829,2.42,'#6d7785'),(2.437,math.pi,STEEL)):
            angles=[side*(a+(b-a)*i/8) for i in range(9)]
            shell([[cap(a,h,-.004 if h in (0,1) else 0) for a in angles]
                   for h in (0,.06,.24,.45,.67,.82,.95,1)],c,inside,mat='helm')
    part('Articulated silver-blue crown plates')

    half=[((0,.122,.265),(0,.369,.283)),((.042,.125,.266),(.055,.373,.277)),
          ((.078,.157,.254),(.099,.384,.266)),((.108,.201,.237),(.130,.399,.246)),
          ((.142,.233,.211),(.162,.405,.219)),((.175,.266,.173),(.197,.387,.185)),
          ((.196,.293,.137),(.215,.365,.140)),((.207,.319,.103),(.220,.349,.104))]
    optics=[tuple((-x,y,z) for x,y,z in p) for p in half[:0:-1]]+half
    def visor(p,t,d=0):
        a,b=p
        x,y,z=(v+(w-v)*t for v,w in zip(a,b))
        return (x+d*x*1.6,y,z+.013*math.sin(math.pi*t)+d*(1-2*abs(x)))
    rim=([visor(p,0,-.006) for p in optics]+[visor(p,1,-.006) for p in optics[::-1]]+
         [visor(optics[0],0,-.006)])
    trace(rim,.0092,DARK,'rubber')
    shell([[visor(p,t) for p in optics] for t in (0,.07,.20,.42,.62,.84,1)],'#3a829e',
          (0,0,-.013),mat='glass',smooth=False)
    trace([visor(p,.096,.002) for p in optics[1:-1]],.0022,'#81cdda','glass')
    for i in (4,6,10,12):
        trace([visor(optics[i],t,.0018) for t in (.18,.30,.54,.74,.92)],.0014,'#73c4d5','glass')
    part('Faceted icy cyan optical shield')

    def crystal(rows,colors):
        rings=[]
        for x,y,z,w,depth in rows:
            rings.append([(x-w,y,z-depth*.24),(x-w*.43,y,z+depth*.82),(x+w*.40,y,z+depth),
                          (x+w,y,z-depth*.22),(x+w*.56,y,z-depth),(x-w*.50,y,z-depth)])
        K.solid(rings,colors,mat='helm',smooth=False)

    crystal([(0,.137,.261,.028,.013),(0,.224,.284,.032,.018),(0,.341,.280,.032,.023),
             (0,.466,.227,.037,.028),(0,.569,.165,.036,.022),(0,.660,.128,.029,.018),
             (.002,.720,.110,.006,.007)], [BLUE,ICE,LAVENDER,BLUE,DARK,LAVENDER])
    for side in (-1,1):
        crystal([(side*.133,.073,.219,.012,.012),(side*.163,.149,.208,.026,.021),
                 (side*.183,.248,.191,.025,.024),(side*.179,.367,.166,.027,.024),
                 (side*.155,.474,.130,.033,.026),(side*.137,.587,.101,.027,.021),
                 (side*.133,.670,.072,.005,.007)], [BLUE,ICE,LAVENDER,BLUE,DARK,LAVENDER])
        crystal([(side*.186,.358,-.143,.021,.016),(side*.192,.459,-.162,.026,.025),
                 (side*.176,.553,-.167,.024,.023),(side*.171,.629,-.173,.005,.006)],
                [BLUE,LAVENDER,ICE,BLUE,DARK,LAVENDER])
    part('Three upright facial crystals and two aft spires')

    for side in (-1,1):
        def flank(z,y,d=0):
            w,f,b=at(y)
            mid,ext=(f+b)/2,(f-b)/2+.015
            v=min(.996,abs((z-mid)/ext))
            return (side*((w+.013)*(1-v**(2/.79))**(.81/2)+d),y,z)
        plate(flank,[(.168,.179),(.149,.252),(.089,.293),(-.014,.313),(-.109,.278),
                     (-.140,.221),(-.082,.176),(.018,.137),(.116,.123)],BLUE,.029,LAVENDER)
        plate(lambda z,y,d:flank(z,y,.011+d),[(.083,.271),(.073,.335),(.014,.370),
              (-.069,.357),(-.093,.306),(-.042,.260),(.028,.257)],STEEL,.025,STEEL_EDGE)
        plate(flank,[(-.108,.217),(-.136,.322),(-.194,.344),(-.249,.307),(-.247,.225),
                     (-.195,.185),(-.147,.173)],BLUE,.026,STEEL_EDGE)
        part(('Left' if side>0 else 'Right')+' blue jaw and offset ear armor')

    chin=A.plane((0,.078,.240),out=(0,-.15,.989))
    plate(chin,[(-.069,.056),(.069,.056),(.061,-.021),(.032,-.040),(-.032,-.040),
                (-.061,-.021)],BLUE,.024,LAVENDER)
    def aft(x,y,d=0):
        width,f,b=at(y)
        q=min(.996,abs(x)/(width+.012))
        return (x,y,(f+b)/2-((f-b)/2+.016)*(1-q**(2/.81))**(.79/2)-d)

    cols=(-1,-.80,-.42,0,.42,.80,1)
    shell([[aft(u*width,y,d) for u in cols] for y,width,d in
           ((.126,.052,-.003),(.168,.103,0),(.201,.120,0),(.239,.137,0),
            (.273,.132,0),(.297,.125,-.004))],STEEL,(0,0,.030),mat='steel')
    for y in (.160,.181,.202):
        shell([[aft(u*.040,h,.006) for u in cols] for h in (y-.005,y,y+.005)],
              DARK,(0,0,.011),mat='steel')
    part('Chin clip and inferred rear cradle plate')
