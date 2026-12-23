# Antler Kabuto (helm/42)
# Front hero is approximately 547 x 647 px including the broad lamellae.
# Main profile approximately 318 x 410 px. Horns rise about 105 px beyond
# the turquoise dome; the source has a second tine on each horn.
#       Station        Y    half width   fore Z   rear Z
#       antler tip    .772    .252        +.058    -.131
#       dome          .576    .060        +.063    -.114
#       silver brow   .374    .223        +.263    -.258
#       layered lames .139    .271        +.160    -.291
#       crystal beard .024    .091        +.232    -.136
# Use forked gold antlers, blue dome and compact russet lames at the neck.
# A stylized green faceplate and cyan crystal beard replace visible skin.
import math
COVERS='head'
BLUE='#3c7e94'
EDGE='#76a6b6'
CHROME='#88989e'
GOLD='#aa9058'
GOLD_EDGE='#c9b485'
RUSSET='#74463b'
LIGHT_RUSSET='#8a574a'
INK='#242f31'
GREEN='#738953'

S=[(.031,.082,.150,-.102),(.070,.120,.190,-.135),(.118,.150,.216,-.171),
   (.170,.183,.223,-.207),(.228,.211,.231,-.236),(.283,.223,.230,-.253),
   (.336,.227,.223,-.257),(.391,.219,.208,-.251),(.444,.202,.181,-.232),
   (.493,.177,.150,-.205),(.533,.147,.105,-.166),(.561,.110,.067,-.123),
   (.580,.069,.027,-.088),(.592,.008,-.026,-.042)]

def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]

def model(K,A,shell,part,w):
    K.R.MATERIALS['kabuto_eye']=(.25,.14,'#55d3f0',.88)
    def plate(f,p,c,d=.025,e=None,m='helm'):
        A.panel(f,p,c,'',0,d,.004,m,e)
    def trace(p,r,c,m='steel'):
        K.sweep(p,r,c,'',m,segments=6)
    def radial(a,y,d=0):
        w,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((w+d)*math.copysign(abs(s)**.85,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.78,c))
    def inside(p):
        return (-p.x*.076,-.006,-(p.z+.026)*.082)
    K.solid([[radial(math.tau*i/36,y,-.005) for i in range(36)] for y,*_ in S],
            [INK],mat='rubber',smooth=True)
    A.loft([(-.014,.088,.086,0,-.015),(.028,.105,.110,0,-.022),(.088,.126,.138,0,-.030)],
           INK,'','rubber',n=23)
    part('Closed inner kabuto chassis')

    def dome(a,r,d=0):
        base=.350+.030*abs(math.sin(a))-.052*(1-math.cos(a))/2
        return radial(a,base+(.592-base)*r,.016+.022*max(0,math.cos(a))*(1-r)+d)
    for side in (-1,1):
        for l,r in ((0,.614),(.634,1.408),(1.427,2.13),(2.15,math.pi)):
            cols=[side*(l+(r-l)*i/9) for i in range(10)]
            shell([[dome(a,t,-.003 if t in (0,1) else 0) for a in cols]
                   for t in (0,.06,.22,.42,.61,.83,.96,1)],BLUE,inside,mat='helm')
        arc=[side*math.pi*i/30 for i in range(31)]
        shell([[dome(a,t,d) for a in arc] for t,d in ((0,.001),(.024,.008),(.091,.009),(.127,.003))],
              CHROME,inside,mat='steel')
        trace([dome(a,.081,.010) for a in arc],.0020,EDGE)
    part('Blue kabuto dome and continuous metallic brow rim')

    def lame(a,t,d=0):
        s,c=math.sin(a),math.cos(a)
        y=.340-.287*t+.016*s*s-.041*(1-c)/2*max(0,1-t)
        span=.226+.047*t+d
        ext=.246+.044*t+d
        return (span*s,y,-.032+ext*c)
    for side in (-1,1):
        for column,(a,b) in enumerate(((.994,1.54),(1.56,2.08),(2.10,2.62),(2.64,math.pi-.014))):
            arc=[side*(a+(b-a)*i/7) for i in range(8)]
            for i in range(5):
                top=i*.18-.012*column
                low=top+.225
                shell([[lame(a,top+(low-top)*h,d) for a in arc] for h,d in
                       ((0,-.002),(.07,.005),(.56,.009),(.89,.011),(1,.005))],
                      RUSSET if i%2 else LIGHT_RUSSET,inside,mat='leather')
                trace([lame(a,low-.023,.012) for a in arc[1:-1]],.0016,'#b27b65','leather')
    part('Overlapping russet lamellar skirt and sewn edges')

    def face(x,y,d=0):
        w,f,b=at(y)
        q=min(.996,abs(x)/(w+.017))
        return (x,y,(f+b)/2+((f-b)/2+.028)*(1-q**(2/.85))**.39+d)
    for s in (-1,1):
        def eye(x,y,d=0):
            return face(s*x,y,d)
        plate(eye,[(.018,.338),(.065,.368),(.141,.367),(.179,.335),(.157,.282),
                   (.117,.267),(.065,.273),(.034,.298)],GREEN,.031,'#9bac79')
        slit=[(.038,.325),(.065,.343),(.128,.341),(.154,.324),(.134,.297),(.088,.291),(.049,.305)]
        plate(lambda x,y,d:eye(x,y,.008+d),slit,INK,.017,'#3e6164')
        plate(lambda x,y,d:eye(x,y,.012+d),A.shrink(slit,.68),'#549fbe',.012,EDGE,'kabuto_eye')
        plate(eye,[(.123,.252),(.157,.291),(.184,.273),(.173,.206),(.123,.135),(.088,.111),
                   (.083,.159)],BLUE,.028,EDGE)
    plate(lambda x,y,d:face(x,y,.011+d),[(-.036,.318),(0,.348),(.036,.318),(.041,.255),(.020,.218),
          (-.020,.218),(-.041,.255)],GREEN,.026,'#9bac79')
    plate(face,[(-.073,.186),(0,.209),(.073,.186),(.059,.145),(0,.127),(-.059,.145)],INK,.022,EDGE)
    part('Green faceplate and blue eye insets')

    for side in (-1,1):
        for x,y,z,wide in ((.024,.170,.245,.038),(.072,.212,.227,.035),(.120,.225,.196,.037)):
            K.solid([[(side*(x+wide*u),y,z+d) for u,d in ((-1,0),(0,.030),(1,0),(0,-.025))],
                     [(side*(x+wide*u),y-.062,z+.012+d) for u,d in
                      ((-.84,-.003),(0,.024),(.84,-.003),(0,-.022))]],
                    [BLUE,EDGE,'#315f77','#5e9eb2'],mat='helm',smooth=False,
                    tip=(side*(x+.005),y-.137,z-.020))
    part('Six faceted blue beard crystals')

    for side in (-1,1):
        horn=[(side*.136,.460,.077),(side*.173,.500,.061),(side*.219,.564,.014),
              (side*.247,.631,-.027),(side*.253,.707,-.054),(side*.236,.771,-.054)]
        sizes=[.053,.057,.046,.035,.022,.0028]
        path,radii=[horn[0]],[sizes[0]]
        for a,b,ra,rb in zip(horn,horn[1:],sizes,sizes[1:]):
            for t,relief in ((.35,0),(.42,.0024),(.50,0),(1,0)):
                path.append(K.mix(a,b,t))
                radii.append(ra+(rb-ra)*t+relief)
        K.sweep(path,radii,GOLD,'','gold',segments=12,hint=(1,0,0))
        fork=[(side*.199,.533,.041),(side*.229,.581,.025),(side*.278,.614,-.008),
              (side*.299,.670,-.027)]
        K.sweep(fork,[.033,.030,.017,.0023],GOLD_EDGE,'','gold',segments=10,hint=(1,0,0))
        K.rod(horn[0],horn[1],.059,.055,CHROME,mat='steel',segments=14,bevel=.0020)
        part(('Left' if side>0 else 'Right')+' forked gold antler and socket')
