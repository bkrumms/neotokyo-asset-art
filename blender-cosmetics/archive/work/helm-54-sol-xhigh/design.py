# Horned Bone Mask (helm/54)
# The front hero is roughly 531 x 460 px including the ornaments. The
# central ivory face spans about 250 px. The profile has two raked angular
# horns, and no orthographic rear: close the back with the same pale plates.
#      Station       Y    half width    front Z    rear Z
#      crown        .590    .068         +.047      -.104
#      horns        .500    .382         +.056      -.309
#      eye sockets  .314    .205         +.280      -.269
#      tooth rows   .133    .133         +.273      -.191
#      chin         .029    .070         +.229      -.119
# Follow the source's bent angular horns and crimson painted markings. The
# narrow dark eye cavities and jagged off-white dental plates stay separate.
import math
COVERS='head'
IVORY='#c6c8c3'
BONE='#b4bdbb'
EDGE='#dfded5'
STEEL='#747e84'
RED='#8e3546'
RED_DARK='#733142'
BLACK='#212831'

S=[(.024,.081,.160,-.086),(.062,.115,.208,-.128),(.109,.156,.221,-.173),
   (.160,.184,.230,-.214),(.218,.209,.228,-.244),(.271,.221,.222,-.263),
   (.328,.225,.224,-.271),(.384,.222,.219,-.263),(.436,.208,.199,-.246),
   (.484,.181,.165,-.217),(.523,.153,.127,-.182),(.557,.112,.077,-.140),
   (.579,.068,.027,-.100),(.590,.032,-.010,-.060),(.593,.008,-.029,-.043)]

def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]

def model(K,A,shell,part,w):
    def plate(f,p,c,d=.023,e=None,mat='helm'):
        A.panel(f,p,c,'',0,d,.0036,mat,e)
    def trace(p,r,c,m='steel'):
        K.sweep(p,r,c,'',m,segments=6)
    def radial(a,y,d=0):
        w,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((w+d)*math.copysign(abs(s)**.85,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.79,c))
    def inside(p):
        return (-p.x*.082,-.006,-(p.z+.026)*.084)
    K.solid([[radial(math.tau*i/36,y,-.005) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.014,.089,.087,0,-.016),(.026,.105,.111,0,-.020),(.089,.122,.136,0,-.028)],
           BLACK,'','rubber',n=24)
    part('Closed skull mount and neck liner')

    def cap(a,t,d=0):
        y=.354+.033*abs(math.sin(a))-.110*(1-math.cos(a))/2
        return radial(a,y+(.593-y)*t,.014+.018*max(0,math.cos(a))*(1-t)+d)
    for side in (-1,1):
        for a,b,c in ((0,.603,IVORY),(.619,1.249,IVORY),(1.27,1.936,BONE),
                      (1.956,2.53,IVORY),(2.549,math.pi,BONE)):
            cols=[side*(a+(b-a)*i/10) for i in range(11)]
            shell([[cap(a,t,-.004 if t in (0,1) else 0) for a in cols]
                   for t in (0,.057,.26,.50,.72,.88,.97,1)],c,inside,mat='helm')
        for stations in ([(.0,.184,.522),(.16,.202,.532),(.34,.238,.573),(.55,.273,.502),
                           (.73,.285,.464),(.88,.321,.399),(.973,.363,.387)],
                          [(.22,.088,.111),(.42,.098,.145),(.59,.105,.174),(.75,.132,.188),
                           (.88,.151,.198),(.955,.172,.173)]):
            shell([[cap(side*(a+(b-a)*i/6),t,.005) for i in range(7)] for t,a,b in stations],
                  RED,inside,mat='helm')
    part('Pale bone shell with geometric crimson paint strokes')

    def face(x,y,d=0):
        w,f,b=at(y)
        v=min(.996,abs(x)/(w+.019))
        return (x,y,(f+b)/2+((f-b)/2+.027)*(1-v**(2/.85))**.395+d)
    for side in (-1,1):
        def f(x,y,d=0):
            return face(side*x,y,d)
        brow=[(.020,.309),(.036,.383),(.089,.414),(.153,.422),(.188,.395),(.203,.348),
              (.176,.323),(.108,.298),(.041,.292)]
        plate(f,brow,IVORY,.032,EDGE)
        stripe=[(.025,.310),(.038,.364),(.045,.396),(.070,.405),(.099,.401),
                (.091,.366),(.126,.359),(.115,.328),(.058,.303)]
        plate(lambda x,y,d:f(x,y,.007+d),stripe,RED,.012,RED_DARK)
        hollow=[(.025,.296),(.043,.316),(.093,.324),(.156,.351),(.181,.344),
                (.175,.320),(.153,.294),(.112,.280),(.065,.275),(.038,.281)]
        plate(lambda x,y,d:f(x,y,.010+d),hollow,BLACK,.025,STEEL,'rubber')
        plate(lambda x,y,d:f(x,y,.011+d),A.shrink(hollow,.72),'#161d24',.012,BLACK,'glass')
        cheek=[(.054,.259),(.124,.281),(.182,.303),(.192,.264),(.171,.200),
                (.134,.135),(.098,.098),(.066,.119),(.092,.189)]
        plate(f,cheek,IVORY,.031,EDGE)
        plate(lambda x,y,d:f(x,y,.008+d),[(.066,.258),(.119,.277),(.144,.273),(.160,.248),
              (.137,.219),(.124,.175),(.109,.154),(.093,.175),(.089,.209)],RED,.013,RED_DARK)
        part(('Left' if side>0 else 'Right')+' marked brow, dark eye cavity and cheek')

    plate(lambda x,y,d:face(x,y,.017+d),[(-.038,.322),(0,.349),(.038,.322),(.028,.248),(.016,.214),
          (0,.164),(-.016,.214),(-.028,.248)],IVORY,.028,EDGE)
    cols=(-1,-.79,-.44,0,.44,.79,1)
    shell([[face(u*w,y,d) for u in cols] for y,w,d in
           ((.026,.040,.001),(.055,.083,.005),(.100,.108,.006),(.127,.117,.006),
            (.151,.128,.006),(.173,.100,.005))],BLACK,(0,0,-.035),mat='rubber')
    for i in range(-3,4):
        x=.030*i
        h=.007*abs(i)
        plate(lambda x,y,d:face(x,y,.012+d),[(x-.014,.144+h),(x,.178+h),(x+.014,.145+h),
              (x+.011,.124+h),(x,.113+h),(x-.011,.124+h)],IVORY,.020,EDGE)
        plate(lambda x,y,d:face(x,y,.012+d),[(x-.012,.104+h),(x,.128+h),(x+.012,.104+h),
              (x+.009,.086+h),(x,.079+h),(x-.009,.086+h)],BONE,.018,EDGE)
    plate(lambda x,y,d:face(x,y,.008+d),[(-.071,.085),(-.043,.097),(.043,.097),(.071,.085),
          (.060,.049),(.034,.027),(-.034,.027),(-.060,.049)],IVORY,.026,EDGE)
    part('Pointed nasal ridge and jagged interlocking teeth')

    for side in (-1,1):
        def flank(z,y,d=0):
            width,f,b=at(y)
            mid,ext=(f+b)/2,(f-b)/2+.018
            w=min(.996,abs((z-mid)/ext))
            return (side*((width+.014)*(1-w**(2/.79))**(.85/2)+d),y,z)
        plate(flank,[(.131,.225),(.108,.333),(.053,.410),(-.048,.448),(-.159,.413),
                     (-.201,.342),(-.173,.227),(-.094,.167),(.025,.143),(.092,.173)],BONE,.030,EDGE)
        lead=[(side*.172,.345,.090),(side*.220,.440,.020),(side*.302,.525,-.079),
              (side*.388,.558,-.159),(side*.341,.464,-.200),(side*.279,.370,-.216),
              (side*.337,.303,-.270),(side*.399,.223,-.308)]
        K.sweep(lead,[(.038,.026),(.042,.023),(.038,.022),(.020,.013),(.024,.016),
                     (.026,.016),(.018,.010),(.002,.002)],IVORY,'','helm',segments=6,hint=(0,0,1),smooth=False)
        branch=[(side*.195,.202,.102),(side*.237,.304,.018),(side*.298,.386,-.067),
                (side*.344,.418,-.189),(side*.360,.353,-.221),(side*.377,.278,-.261)]
        K.sweep(branch,[(.027,.017),(.043,.021),(.038,.023),(.021,.016),(.013,.009),(.002,.002)],
                BONE,'','helm',segments=6,hint=(0,0,1),smooth=False)
        K.rod(lead[0],lead[1],.047,.040,STEEL,mat='steel',segments=9,bevel=.0030)
        K.rod(branch[0],branch[1],.037,.040,STEEL,mat='steel',segments=9,bevel=.0030)
        part(('Left' if side>0 else 'Right')+' stepped bent horns and embedded hinge brackets')

    def back(x,y,d=0):
        w,f,b=at(y)
        q=min(.996,abs(x)/(w+.013))
        return (x,y,(f+b)/2-((f-b)/2+.016)*(1-q**(2/.85))**.395-d)
    shell([[back(i*w,y) for i in (-1,-.79,-.44,0,.44,.79,1)]
           for y,w in ((.126,.056),(.161,.086),(.201,.121),(.250,.134),(.296,.103))],
          BONE,(0,0,.021),mat='helm')
    for y,w in ((.275,.048),(.249,.043),(.222,.039),(.196,.032)):
        shell([[back(u*w,h,.005) for u in cols] for h in (y-.004,y,y+.004)],
              STEEL,(0,0,.011),mat='steel')
    part('Pale rear clasp and recessed ridge plate')
