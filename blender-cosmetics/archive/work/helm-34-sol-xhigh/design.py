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
    meridian=[(0,.307,.257),(0,.370,.243),(0,.426,.224),(0,.481,.186),
              (0,.526,.142),(0,.560,.084),(0,.588,.022),(0,.598,-.040),(0,.586,-.101),
              (0,.556,-.155),(0,.521,-.195),(0,.472,-.232),(0,.412,-.259),
              (0,.353,-.278),(0,.297,-.280),(0,.266,-.277)]
    center=K.V((0,.326,-.030))

    def crest(s,u,width,height):
        i=min(int(s),len(meridian)-2)
        p=K.V(K.mix(meridian[i],meridian[i+1],s-i))
        normal=(p-center).normalized()
        return p+K.V((u*width,0,0))+normal*height

    cols=(-1,-.77,-.42,0,.42,.77,1)
    shell([[crest(i,u,.055-.0022*i,.009*(1-u*u)) for u in cols] for i in range(len(meridian))],
          '#403c72',lambda p:(center-p)*.18,mat='helm')
    for a,b,w,h in ((.15,3.35,.054,.060),(2.38,5.71,.064,.103),(4.88,8.07,.060,.133),
                    (7.04,10.46,.054,.109),(9.52,12.80,.047,.078),(11.8,14.5,.040,.058),
                    (13.42,15,.036,.042)):
        stages=((0,.81,.008),(.20,1,.014),(.49,.88,.040),(.74,.60,.070),(1,.034,h))
        shell([[crest(a+(b-a)*t,u,w*span,side+h*.54*(1-abs(u))*max(.13,1-abs(t-.62)))
                for u in (-1,-.54,0,.54,1)] for t,span,side in stages],
              VIOLET,lambda p:(center-p)*.19,mat='helm',smooth=False)
    spar([(0,.223,.240,.003,.005),(0,.251,.261,.029,.020),(0,.294,.285,.042,.025),
         (0,.340,.266,.038,.023),(0,.377,.241,.003,.006)],colors)
    part('Continuous shingled amethyst crown and brow crystal')

    for side in (-1,1):
        def flank(z,y,d=0):
            w,f,b=at(y)
            mid,ext=(f+b)/2,(f-b)/2+.015
            v=min(.996,abs((z-mid)/ext))
            return (side*((w+.017)*(1-v**(2/.79))**(.86/2)+d),y,z)
        plate(flank,[(.159,.208),(.151,.304),(.066,.356),(-.049,.358),(-.101,.311),
                     (-.091,.229),(-.013,.176),(.102,.165)],TEAL,.036,EDGE)
        for z,y in ((.103,.263),(.042,.226),(-.068,.215)):
            plate(lambda z,y,d:flank(z,y,.008+d),
                  [(z-.025,y-.015),(z-.020,y+.030),(z+.018,y+.029),(z+.033,y-.011),
                   (z+.014,y-.029)],GREEN,.033,EDGE)
        spar([(side*.205,.258,.106,.032,.029),(side*.241,.305,.082,.041,.028),
              (side*.262,.358,.025,.027,.017),(side*.276,.413,-.068,.002,.004)],colors)
        spar([(side*.209,.215,.061,.034,.031),(side*.250,.251,.014,.038,.028),
              (side*.295,.288,-.051,.028,.020),(side*.331,.317,-.134,.002,.004)],colors)
        spar([(side*.204,.215,-.061,.038,.028),(side*.240,.180,-.112,.041,.028),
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
