# Gilded Skull (helm/40)
# The sheet is about 549 x 840 px from crown to cable ends, and the front
# wireframe is 175 x 290 px. Keep the icon's actual teeth, sockets and skull.
# Landmarks in game units: crown (.589, .07, +.02, -.10), red eyes
# (.321, .216, +.287, -.266), teeth (.151, .166, +.250, -.195) and chin
# (.029, .082, +.207, -.098). Rear segmented cap closes on the nape exchanger.
# Recognizable features are red ringed eyes, the shaped cheekbones and two
# visible rows of metal teeth.
BONE='#aa904e'
SHADE='#7b653e'
EDGE='#c6ae73'
TOOTH='#b2985a'
HOSE='#504337'
METAL='gold'
GILDED=True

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
    K.R.MATERIALS['skull_eye']=(.24,.17,'#eb301b',.77)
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

        orbit=[(.031,.323),(.055,.371),(.102,.386),(.152,.369),(.189,.330),(.181,.287),
               (.142,.257),(.082,.255),(.047,.276)]
        plate(face,orbit,BONE,.027,EDGE)
        plate(lambda x,y,d:face(x,y,.010+d),A.shrink(orbit,.78),BLACK,.022,FRAME,'rubber')
        axle=K.V((side*.20,.03,.98)).normalized()
        c=K.V(face(.112,.321,.008))
        for a,b,ra,rb,color,mat in ((-.020,.007,.052,.051,BLACK,'steel'),
                                    (.002,.014,.049,.045,SHADE,METAL),
                                    (.009,.020,.039,.036,'#a62924','skull_eye'),
                                    (.018,.022,.027,.025,'#db4e33','skull_eye'),
                                    (.021,.023,.010,.008,'#1f2023','glass')):
            K.rod(c+axle*a,c+axle*b,ra,rb,color,mat=mat,segments=18,bevel=.0018)
        K.torus(c+axle*.019,axle,.036,.0024,'#9a292a',mat='steel')
        for u in (0,1,2,3,4,5):
            angle=u*math.tau/6
            K.rod(c+axle*.021+K.V((.029*math.cos(angle),.029*math.sin(angle),0)),
                  c+axle*.023+K.V((.029*math.cos(angle),.029*math.sin(angle),0)),
                  .0025,.0023,'#ef6a4a',mat='skull_eye',segments=6,bevel=.0002)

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
            for offset in (.0,.023):
                hose=[flank(-.115-offset,.312,.007),
                      (side*(.218+offset),.256,-.135),
                      (side*(.222+offset),.193,-.098),
                      (side*(.198+offset),.142,-.051),
                      (side*(.165+offset*.60),.102,.025),
                      flank(.080-offset,.093,.006)]
                trace(hose,.0074,HOSE,'leather')
                for start,end in ((hose[0],hose[1]),(hose[-1],hose[-2])):
                    K.rod(start,K.mix(start,end,.22),.0113,.0102,SHADE,mat=METAL,segments=10,bevel=.0015)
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

