# Chrome Skull (helm/39)
# Front sheet width 223 px and height 340 px. Profile ~287 x 341 px. Dark
# eye orbits span roughly 171 px. The lower contour is an articulated mandible.
# Landmarks in game units: crown (.589, .07, +.02, -.10), red eyes
# (.321, .216, +.287, -.266), teeth (.151, .166, +.250, -.195) and chin
# (.029, .082, +.207, -.098). Rear segmented cap closes on the nape exchanger.
# Recognizable features are red ringed eyes, the shaped cheekbones and two
# visible rows of metal teeth.
BONE='#93a4ad'
SHADE='#667e8c'
EDGE='#bec8c8'
TOOTH='#8fa2ac'
HOSE='#4f5c62'
METAL='steel'
GILDED=False

import math

COVERS='head'
BLACK='#1b2024'
FRAME='#40474b'

S=[(.022,.082,.156,-.082),(.062,.109,.207,-.111),(.107,.155,.221,-.160),
   (.160,.178,.218,-.194),(.215,.194,.218,-.224),(.268,.208,.221,-.248),
   (.319,.216,.223,-.266),(.377,.224,.225,-.264),(.430,.211,.207,-.250),
   (.480,.186,.175,-.223),(.522,.149,.127,-.185),(.553,.112,.076,-.140),
   (.577,.068,.025,-.101),(.589,.035,-.012,-.065),(.592,.007,-.032,-.047)]


def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]


def model(K,A,shell,part,w):
    K.R.MATERIALS['skull_eye']=(.24,.17,'#d62217',.56)
    def plate(f,p,c,depth=.024,edge=None,mat=METAL):
        A.panel(f,p,c,'',0,depth,.0036,mat,edge)
    def trace(p,r,c,mat='steel'):
        K.sweep(p,r,c,'',mat,segments=6)
    def radial(a,y,d=0):
        width,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((width+d)*math.copysign(abs(s)**.87,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.79,c))
    def inward(p):
        return (-p.x*.083,-.006,-(p.z+.029)*.087)

    K.solid([[radial(math.tau*i/36,y,-.009) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.012,.083,.088,0,-.016),(.028,.101,.112,0,-.022),(.090,.121,.134,0,-.029)],
           BLACK,'','rubber',n=24)
    part('Cranial chassis and head socket')

    def crown(a,t,d=0):
        lower=.372+.043*math.sin(a)**2-.090*(1-math.cos(a))/2
        return radial(a,lower+(.592-lower)*t,.016+d)

    for side in (-1,1):
        for a,b,tint in ((0,.465,BONE),(.483,1.04,BONE),(1.059,1.696,SHADE),
                         (1.716,2.361,BONE),(2.379,math.pi,SHADE)):
            cols=[side*(a+(b-a)*i/9) for i in range(10)]
            for lo,hi in ((0,.418),(.433,1)):
                shell([[crown(a,lo+(hi-lo)*t,-.004 if t in (0,1) else 0) for a in cols]
                       for t in (0,.064,.24,.45,.67,.87,.97,1)],tint,inward,mat=METAL)
        trace([crown(side*a,.075,.001) for a in (0,.16,.31,.44,.58,.72,.85)],.0019,EDGE)
    part('Cranial armor and crown seams')

    def front(x,y,d=0):
        width,f,b=at(y)
        q=min(.996,abs(x)/(width+.016))
        return (x,y,(f+b)/2+((f-b)/2+.032)*(1-q**(2/.87))**.395+d)

    # The central nasal cavity stays dark, bounded by the brow and cheek plates.
    nose=[(-.042,.222),(-.049,.258),(-.025,.309),(0,.318),(.025,.309),(.049,.258),
          (.042,.222),(0,.213)]
    plate(front,nose,BONE,.027,EDGE)
    plate(lambda x,y,d:front(x,y,.005+d),A.shrink(nose,.752),BLACK,.018,FRAME,'rubber')
    trace([front(0,.223,.006),front(0,.250,.007),front(0,.281,.007)],.0035,SHADE)
    plate(front,[(-.095,.371),(-.064,.416),(0,.402),(.064,.416),(.095,.371),
                 (.056,.331),(.022,.317),(-.022,.317),(-.056,.331)],BONE,.030,EDGE)
    part('Nasal bridge, forehead and dark nasal recess')

    for side in (-1,1):
        def face(x,y,d=0):
            return front(side*x,y,d)

        orbit=[(.028,.324),(.043,.356),(.084,.374),(.141,.381),(.177,.360),
               (.196,.327),(.183,.283),(.142,.262),(.086,.260),(.045,.281)]
        aperture=[(.049,.316),(.063,.339),(.094,.343),(.139,.352),(.166,.341),
                  (.174,.318),(.161,.290),(.133,.279),(.093,.278),(.062,.293)]
        outer=[face(x,y,.014) for x,y in orbit]
        inner=[face(x,y,.024 if y>.320 else .014) for x,y in aperture]
        rear_lip=[face(x,y,-.009) for x,y in A.shrink(aperture,.86)]
        back=[face(x,y,-.044) for x,y in orbit]
        K.solid([outer,inner,rear_lip,back,outer],[BONE],mat=METAL,caps=False)
        plate(lambda x,y,d:face(x,y,-.012+d),A.shrink(orbit,.84),BLACK,.027,FRAME,'rubber')
        brow=[(.037,.334),(.050,.385),(.087,.407),(.148,.404),(.181,.374),
              (.189,.350),(.163,.354),(.121,.352),(.081,.335)]
        plate(lambda x,y,d:face(x,y,.027+d),brow,BONE,.047,EDGE)
        axle=K.V((side*.165,.023,.986)).normalized()
        c=K.V(face(.110,.310,-.007))
        for a,b,ra,rb,color,mat in ((-.034,-.008,.048,.047,BLACK,'steel'),
                                    (-.013,.001,.044,.042,SHADE,METAL),
                                    (-.008,.003,.037,.034,'#332529','steel'),
                                    (-.003,.007,.031,.028,'#942721','skull_eye'),
                                    (.004,.009,.021,.019,'#c53729','skull_eye'),
                                    (.008,.010,.008,.007,'#211b1c','glass')):
            K.rod(c+axle*a,c+axle*b,ra,rb,color,mat=mat,segments=20,bevel=.0014)
        K.torus(c+axle*.004,axle,.029,.0020,'#894137',mat='steel')

        cheek=[(.067,.247),(.105,.267),(.154,.269),(.191,.289),(.207,.266),
               (.180,.223),(.120,.209),(.079,.210)]
        plate(lambda x,y,d:face(x,y,.006+d),cheek,BONE,.030,EDGE)
        plate(lambda x,y,d:face(x,y,.005+d),[(.119,.183),(.148,.216),(.177,.221),
              (.184,.171),(.154,.104),(.108,.064),(.077,.074),(.095,.120)],
              SHADE,.030,EDGE)
        part(('Left' if side>0 else 'Right')+' red ocular recess and shaped cheekbone')

    # Two solid rows of distinct caps follow the jaw arch around the mouth.
    cols=(-1,-.81,-.45,0,.45,.81,1)
    shell([[front(u*width,y,d) for u in cols] for y,width,d in
           ((.060,.057,0),(.090,.098,.009),(.125,.106,.011),(.160,.112,.011),
            (.193,.119,.011),(.216,.096,.007))],BLACK,(0,0,-.043),mat='rubber')
    upper=[(-.127,.192),(-.095,.223),(-.036,.219),(0,.214),(.036,.219),(.095,.223),
           (.127,.192),(.094,.174),(-.094,.174)]
    plate(lambda x,y,d:front(x,y,.012+d),upper,BONE,.024,EDGE)
    for row in (0,1):
        for i in range(10):
            a=(i-4.50)*.152
            x=.154*math.sin(a)
            y=(.169 if row==0 else .132)+.013*abs(a)**1.45
            px,py,pz=front(x,y,.019-.004*abs(a))
            K.bar((px,py,pz),(.0107,.0145 if row==0 else .0125,.013),
                  TOOTH,mat=METAL,bevel=.0031,edge=EDGE,rot=(.032,a*.59,0))
    plate(lambda x,y,d:front(x,y,.007+d),[(-.083,.120),(-.057,.122),(.057,.122),(.083,.120),
          (.069,.062),(.046,.029),(-.046,.029),(-.069,.062)],SHADE,.027,EDGE)
    part('Separate teeth, arched gum and lower mandible')

    for side in (-1,1):
        def flank(z,y,d=0):
            width,f,b=at(y)
            mid,ext=(f+b)/2,(f-b)/2+.018
            t=min(.995,abs((z-mid)/ext))
            return (side*((width+.014)*(1-t**(2/.79))**(.87/2)+d),y,z)
        plate(flank,[(.126,.208),(.108,.295),(.047,.357),(-.042,.377),(-.115,.337),
                     (-.152,.265),(-.124,.194),(-.041,.166),(.061,.171)],BONE,.032,EDGE)
        plate(lambda z,y,d:flank(z,y,.008+d),[(.092,.177),(.027,.217),(-.038,.209),
              (-.072,.168),(-.028,.129),(.044,.094),(.103,.099)],SHADE,.032,EDGE)
        for a,b,r,c in ((.208,.232,.061,FRAME),(.227,.247,.048,EDGE),(.239,.252,.031,SHADE)):
            K.rod((side*a,.285,-.027),(side*b,.285,-.027),r,r*.93,c,
                  mat=METAL,segments=16,bevel=.0022)
        # Separate piston from inner jaw ram to the gear casing.
        path=[(side*.173,.128,.118),(side*.184,.184,.102),(side*.203,.223,.067),
              (side*.221,.271,.006)]
        trace(path,.0097,HOSE,'steel')
        K.rod(path[1],path[2],.013,.012,EDGE,mat=METAL,segments=10,bevel=.0011)
        if GILDED:
            for offset in (.0,.029):
                trace([(side*(x+offset),y,z) for x,y,z in ((.190,.314,-.127),
                       (.212,.251,-.138),(.219,.192,-.099),(.195,.134,-.055),
                       (.156,.074,.022),(.129,.051,.086))],.0074,HOSE,'leather')
        part(('Left' if side>0 else 'Right')+' temple rotation joint and mandibular piston')

    def rear(x,y,d=0):
        width,f,b=at(y)
        q=min(.996,abs(x)/(width+.015))
        return (x,y,(f+b)/2-((f-b)/2+.014)*(1-q**(2/.87))**.395-d)
    shell([[rear(x*width,y) for x in (-1,-.80,-.47,0,.47,.80,1)]
           for y,width in ((.151,.060),(.179,.090),(.211,.119),(.253,.143),
                           (.285,.139),(.329,.116),(.353,.087))],
          SHADE,(0,0,.026),mat=METAL)
    for y,width in ((.298,.061),(.266,.055),(.233,.048),(.200,.032)):
        shell([[rear(u*width,h,.005) for u in cols] for h in (y-.006,y,y+.006)],
              FRAME,(0,0,.012),mat=METAL)
    part('Rear removable plate and nape heat exchange seams')

