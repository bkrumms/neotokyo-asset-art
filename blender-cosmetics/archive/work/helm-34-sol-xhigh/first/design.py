# Dragon Fin Helm (helm/34)
# Front 226 x 326 px, profile hero about 474 x 686 including the spines. The
# longest crest blade adds approximately a fifth of the helmet's height.
#      Station        Y    half width   front Z    rear Z
#      tallest spike .737    .043        +.077      -.116
#      helmet crown  .580    .061        +.044      -.111
#      emerald brow  .330    .222        +.278      -.257
#      cheek blades  .221    .328        +.201      -.290
#      pointed chin  .039    .058        +.231      -.138
# Crown and cheek blades are faceted violet over teal armor. Graphite facial
# plates divide the shape into a dark snout, and two leather belts close aft.
import math
COVERS='head'
TEAL='#3d7272'
GREEN='#4d9b8c'
EDGE='#7eaaa1'
VIOLET='#545388'
LILAC='#8585b2'
BLACK='#24272c'
GUN='#40484d'
STRAP='#53483f'
STEEL='#8c9092'

S=[(.022,.082,.163,-.089),(.057,.117,.206,-.135),(.105,.156,.225,-.175),
   (.161,.190,.229,-.213),(.215,.208,.225,-.245),(.269,.225,.221,-.260),
   (.324,.230,.221,-.265),(.378,.222,.213,-.254),(.434,.207,.198,-.239),
   (.481,.179,.158,-.210),(.522,.147,.112,-.173),(.553,.109,.068,-.131),
   (.575,.063,.022,-.091),(.587,.008,-.026,-.042)]


def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]


def model(K,A,shell,part,w):
    def plate(f,p,c,d=.026,edge=None,mat='helm'):
        A.panel(f,p,c,'',0,d,.004,mat,edge)
    def trace(p,r,c,mat='steel'):
        K.sweep(p,r,c,'',mat,segments=6)
    def radius(a,y,d=0):
        w,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((w+d)*math.copysign(abs(s)**.86,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.79,c))
    def inset(p):
        return (-p.x*.086,-.006,-(p.z+.028)*.085)
    K.solid([[radius(math.tau*i/36,y,-.004) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.012,.088,.087,0,-.015),(.032,.108,.112,0,-.022),(.087,.123,.137,0,-.032)],
           BLACK,'','rubber',n=24)
    part('Closed dragon helm liner')

    def cap(a,r,d=0):
        y=.354+.034*abs(math.sin(a))-.119*(1-math.cos(a))/2
        return radius(a,y+(.587-y)*r,.013+d)
    for side in (-1,1):
        for a,b,c in ((0,.61,TEAL),(.631,1.212,TEAL),(1.231,1.91,'#326468'),
                      (1.933,2.54,TEAL),(2.557,math.pi,'#326468')):
            arc=[side*(a+(b-a)*i/9) for i in range(10)]
            shell([[cap(a,t,-.003 if t in (0,1) else 0) for a in arc]
                   for t in (0,.062,.24,.48,.69,.85,.96,1)],c,inset,mat='helm')
    part('Curved teal scales and divided crown')

    def face(x,y,d=0):
        width,f,b=at(y)
        v=min(.996,abs(x)/(width+.019))
        return (x,y,(f+b)/2+((f-b)/2+.026)*(1-v**(2/.86))**.395+d)

    for side in (-1,1):
        def brow(x,y,d=0):
            return face(side*x,y,d)
        plate(brow,[(.020,.273),(.039,.321),(.082,.348),(.119,.345),(.158,.392),
                    (.199,.375),(.212,.323),(.175,.280),(.132,.263)],GREEN,.029,EDGE)
        plate(lambda x,y,d:brow(x,y,.009+d),[(.034,.277),(.116,.288),(.175,.313),
              (.191,.303),(.156,.261),(.083,.240),(.037,.244)],TEAL,.022,EDGE)
        plate(brow,[(.019,.234),(.092,.252),(.134,.223),(.139,.179),(.111,.104),
                    (.072,.068),(.034,.092)],GUN,.030,STEEL)
    plate(lambda x,y,d:face(x,y,.011+d),[(-.053,.188),(0,.248),(.053,.188),
          (.044,.100),(0,.058),(-.044,.100)],BLACK,.025,GUN)
    part('Emerald brow scales and segmented graphite snout')

    def spar(rows,colors):
        rings=[]
        for x,y,z,wx,dz in rows:
            rings.append([(x-wx,y,z),(x-wx*.43,y-.007,z+dz),(x+wx*.43,y-.007,z+dz),
                          (x+wx,y,z),(x+wx*.44,y+.006,z-dz),(x-wx*.44,y+.006,z-dz)])
        K.solid(rings,colors,mat='helm',smooth=False)
    colors=[VIOLET,LILAC,VIOLET,'#403c72',VIOLET,LILAC]
    for data in (
        [(0,.248,.249,.023,.018),(0,.310,.278,.039,.025),(0,.378,.257,.041,.027),(0,.435,.244,.003,.005)],
        [(0,.379,.223,.031,.024),(0,.444,.230,.052,.031),(0,.533,.209,.054,.033),(0,.619,.163,.041,.027),(0,.694,.112,.002,.003)],
        [(0,.492,.143,.031,.026),(0,.561,.124,.045,.030),(0,.627,.093,.043,.028),(0,.691,.059,.029,.020),(0,.750,.005,.002,.004)],
        [(0,.544,.021,.041,.028),(0,.592,-.011,.045,.028),(0,.651,-.056,.034,.024),(0,.711,-.104,.003,.005)],
        [(0,.525,-.093,.041,.033),(0,.563,-.135,.038,.030),(0,.598,-.186,.028,.024),(0,.620,-.235,.002,.003)],
        [(0,.457,-.181,.038,.024),(0,.483,-.217,.033,.020),(0,.489,-.277,.002,.003)],
    ): spar(data,colors)
    part('Faceted amethyst crest and brow crystal')

    for side in (-1,1):
        def flank(z,y,d=0):
            w,f,b=at(y)
            mid,ext=(f+b)/2,(f-b)/2+.015
            v=min(.996,abs((z-mid)/ext))
            return (side*((w+.017)*(1-v**(2/.79))**(.86/2)+d),y,z)
        plate(flank,[(.159,.208),(.151,.304),(.066,.356),(-.049,.358),(-.101,.311),
                     (-.091,.229),(-.013,.176),(.102,.165)],TEAL,.036,EDGE)
        spar([(side*.206,.258,.106,.025,.023),(side*.241,.305,.082,.039,.028),
              (side*.262,.358,.025,.027,.017),(side*.276,.413,-.068,.002,.004)],colors)
        spar([(side*.209,.215,.061,.027,.026),(side*.250,.251,.014,.036,.028),
              (side*.295,.288,-.051,.028,.020),(side*.331,.317,-.134,.002,.004)],colors)
        spar([(side*.204,.215,-.061,.030,.019),(side*.240,.180,-.112,.039,.028),
              (side*.279,.133,-.171,.025,.019),(side*.302,.111,-.233,.002,.004)],colors)
        part(('Left' if side>0 else 'Right')+' layered emerald cheek and three side spines')

    for level in (.177,.302):
        arc=[1.01+i*(math.tau-2.02)/36 for i in range(37)]
        shell([[radius(a,level+h+.019*math.cos(a),.018) for a in arc]
               for h in (-.018,-.012,.013,.018)],STRAP,inset,mat='leather')
        trace([radius(a,level+.014+.019*math.cos(a),.019) for a in arc],.0018,'#887463','leather')
        for side in (-1,1):
            p=K.V(radius(side*1.78,level+.019*math.cos(1.78),.024))
            loop=[p+K.V((0,y,z)) for y,z in ((-.022,-.029),(.022,-.029),(.022,.029),
                                                   (-.022,.029),(-.022,-.029))]
            trace(loop,.0046,STEEL)
            trace([p+K.V((side*.003,0,-.025)),p+K.V((side*.003,0,.009))],.0025,GUN)
    part('Paired dark leather rear belts and real buckle loops')
