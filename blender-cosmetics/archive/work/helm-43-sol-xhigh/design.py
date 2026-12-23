# Crimson Oni Mask (helm/43)
# Hero mask is about 396 x 713 px from horns to chin, or 598 px across the
# projecting tusks and mechanical ear housings. The profile shows a narrow
# shoulder frame. Keep the neck work within the head socket for animation.
#      Station       Y    half width   front Z    rear Z
#      curved horn  .821     .199      +.156      -.030
#      metal crown  .590     .069      +.039      -.126
#      gold eyes    .340     .205      +.286      -.260
#      tusks        .181     .225      +.330      -.242
#      jaw          .035     .070      +.239      -.139
# The raised crimson brows, bent horns and curved brass tusks sit on a riveted
# dark steel cap with a plated tail and pair of flexible rear conduits.
import math
COVERS='head'
RED='#792944'
RED_EDGE='#a45165'
DARK_RED='#5f2340'
GUN='#47515a'
STEEL='#77818a'
EDGE='#9ca4a3'
GOLD='#a88e5c'
GOLD_EDGE='#d0b77a'
BLACK='#211c26'

S=[(.025,.082,.169,-.100),(.061,.122,.210,-.135),(.114,.158,.227,-.183),
   (.164,.192,.233,-.222),(.222,.210,.231,-.251),(.275,.223,.225,-.267),
   (.329,.226,.224,-.272),(.384,.220,.218,-.267),(.436,.207,.202,-.248),
   (.483,.178,.168,-.218),(.525,.150,.125,-.181),(.558,.111,.068,-.140),
   (.578,.067,.026,-.099),(.590,.008,-.030,-.050)]

def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]

def model(K,A,shell,part,w):
    K.R.MATERIALS['oni_eye']=(.22,.10,'#f1b837',.83)
    def plate(f,p,c,d=.025,e=None,mat='helm'):
        A.panel(f,p,c,'',0,d,.0043,mat,e)
    def trace(p,r,c,m='steel'):
        K.sweep(p,r,c,'',m,segments=6)
    def radial(a,y,d=0):
        width,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((width+d)*math.copysign(abs(s)**.85,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.77,c))
    def inward(p):
        return (-p.x*.084,-.005,-(p.z+.030)*.082)
    K.solid([[radial(math.tau*i/36,y,-.005) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.015,.087,.086,0,-.016),(.029,.110,.114,0,-.020),(.090,.126,.140,0,-.030)],
           BLACK,'','rubber',n=24)
    part('Closed cybernetic skull liner')

    def cap(a,t,d=0):
        base=.374+.046*abs(math.sin(a))-.106*(1-math.cos(a))/2
        return radial(a,base+(.590-base)*t,.016+d)
    for side in (-1,1):
        for a,b,c in ((0,.461,GUN),(.478,1.03,STEEL),(1.05,1.73,GUN),
                      (1.752,2.40,STEEL),(2.421,math.pi,GUN)):
            cols=[side*(a+(b-a)*i/8) for i in range(9)]
            shell([[cap(a,t,-.004 if t in (0,1) else 0) for a in cols]
                   for t in (0,.062,.22,.44,.68,.86,.97,1)],c,inward,mat='helm')
    part('Gunmetal crown with overlapping plates')

    def face(x,y,d=0):
        width,f,b=at(y)
        v=min(.996,abs(x)/(width+.020))
        return (x,y,(f+b)/2+((f-b)/2+.039)*(1-v**(2/.85))**.385+d)
    for side in (-1,1):
        def wing(x,y,d=0):
            return face(side*x,y,d)
        cols=(0,.09,.24,.43,.63,.82,1)
        shell([[wing(left+u*(right-left),y,d+.003*math.sin(math.pi*u)) for u in cols]
               for y,left,right,d in ((.311,.037,.053,.008),(.327,.017,.089,.012),
                                       (.355,.022,.157,.015),(.383,.024,.206,.017),
                                       (.415,.029,.201,.019),(.443,.044,.196,.022),
                                       (.472,.061,.157,.020),(.484,.070,.139,.013))],
              RED,(0,0,-.056),mat='helm')
        trace([wing(x,y,d) for x,y,d in ((.039,.317,.010),(.084,.341,.017),(.129,.367,.022),
                                         (.162,.395,.023),(.182,.414,.023))],.00165,RED_EDGE,'helm')
        eye=[(.038,.325),(.080,.337),(.130,.354),(.175,.365),(.166,.335),
             (.140,.307),(.092,.293),(.053,.298)]
        plate(lambda x,y,d:wing(x,y,.012+d),eye,BLACK,.024,DARK_RED)
        plate(lambda x,y,d:wing(x,y,.016+d),A.shrink(eye,.72),'#d7aa4c',.014,GOLD_EDGE,'oni_eye')
        plate(lambda x,y,d:wing(x,y,.006+d),[(.043,.279),(.084,.296),(.143,.302),(.189,.324),
              (.203,.279),(.169,.226),(.120,.202),(.073,.219)],RED,.033,RED_EDGE)
    nose=[(-.034,.331),(0,.361),(.034,.331),(.037,.284),(.064,.250),(.033,.219),
          (0,.211),(-.033,.219),(-.064,.250),(-.037,.284)]
    plate(lambda x,y,d:face(x,y,.029+d),nose,RED,.033,RED_EDGE)
    for side in (-1,1):
        plate(lambda x,y,d:face(side*x,y,.036+d),[(.026,.227),(.041,.249),(.063,.253),
              (.053,.236),(.036,.225)],BLACK,.012,DARK_RED,'rubber')
    part('Crimson scowl with separate gold eyes and nostrils')

    mouth=[(-.150,.204),(-.095,.216),(-.039,.198),(0,.189),(.039,.198),(.095,.216),
           (.150,.204),(.139,.139),(.108,.074),(.054,.037),(-.054,.037),(-.108,.074),(-.139,.139)]
    plate(lambda x,y,d:face(x,y,.015+d),mouth,RED,.034,RED_EDGE)
    plate(lambda x,y,d:face(x,y,.024+d),A.shrink(mouth,.80),BLACK,.023,DARK_RED,'rubber')
    for side in (-1,1):
        for i,x in enumerate((.021,.050,.077,.101)):
            for y,sign in ((.166,-1),(.094,1)):
                p=K.V(face(side*x,y+.009*i,.025))
                tip=p+K.V((side*.003,sign*(.020+.003*i),.005))
                K.rod(p,tip,.0104,.0031,GOLD,mat='gold',segments=7,bevel=.0014)
        tusk=[face(side*.113,.177,.014),(side*.137,.144,.284),(side*.170,.137,.301),
              (side*.200,.149,.321),(side*.224,.164,.328)]
        K.sweep(tusk,[.025,.027,.020,.011,.0018],GOLD,'','gold',segments=12)
    plate(lambda x,y,d:face(x,y,.016+d),[(-.083,.091),(-.049,.111),(.049,.111),(.083,.091),
          (.065,.044),(.038,.029),(-.038,.029),(-.065,.044)],DARK_RED,.028,RED_EDGE)
    part('Grinning brass fangs and separate curled tusks')

    for side in (-1,1):
        horn=[(side*.142,.430,.132),(side*.166,.474,.128),(side*.196,.536,.118),
              (side*.218,.607,.111),(side*.226,.678,.120),(side*.222,.743,.137),
              (side*.208,.793,.151),(side*.193,.830,.166)]
        radii=[.049,.058,.054,.044,.034,.023,.012,.0026]
        K.sweep(horn,radii,RED,'','helm',segments=12,hint=(1,0,0))
        K.rod(horn[0],horn[1],.056,.062,DARK_RED,mat='steel',segments=14,bevel=.0025)
        highlight=[]
        for i in range(2,len(horn)-1):
            tangent=(K.V(horn[i+1])-K.V(horn[i-1])).normalized()
            outward=K.V((side*.34,0,.94))
            outward=(outward-tangent*outward.dot(tangent)).normalized()
            highlight.append(K.V(horn[i])+outward*(radii[i]*.956))
        K.sweep(highlight,.0024,RED_EDGE,'','helm',segments=6,hint=(1,0,0))
        for a,b,r,c in ((.207,.244,.096,GUN),(.236,.260,.082,STEEL),(.253,.270,.064,GUN),
                        (.266,.275,.043,STEEL)):
            K.rod((side*a,.326,-.042),(side*b,.326,-.042),r,r*.92,c,
                  mat='steel',segments=20,bevel=.002)
        for offset in (0,.169,.338):
            cable=[(1.87,.303,.005),(1.99,.266,.019),(2.13,.229,.024),(2.30,.190,.024),
                   (2.50,.153,.023),(2.66,.126,.020),(2.79,.112,.009)]
            route,radii=[],[]
            for (a,y,d),(b,h,e) in zip(cable,cable[1:]):
                for i in range(8):
                    t=i/8
                    route.append(radial(side*(a+(b-a)*t-offset),y+(h-y)*t,d+(e-d)*t))
                    radii.append(.015 if i in (0,1,4,5) else .0124)
            a,y,d=cable[-1]
            route.append(radial(side*(a-offset),y,d))
            radii.append(.011)
            K.sweep(route,radii,GUN,'','steel',segments=10,hint=(1,0,0))
            K.rod(route[0],route[5],.019,.016,STEEL,mat='steel',segments=12,bevel=.002)
        shell([[radial(side*(a+u*.185),y,d) for u in (-1,-.80,-.45,0,.45,.80,1)]
               for a,y,d in ((2.53,.099,.010),(2.57,.111,.019),(2.56,.136,.018),
                             (2.51,.155,.012))],GUN,inward,mat='steel')
        part(('Left' if side>0 else 'Right')+' curved horn, recessed ear hub and conduits')

    def rear(x,y,d=0):
        w,f,b=at(y)
        q=min(.996,abs(x)/(w+.015))
        return (x,y,(f+b)/2-((f-b)/2+.019)*(1-q**(2/.85))**.385-d)
    shell([[rear(x*w,y) for x in (-1,-.8,-.43,0,.43,.8,1)]
           for y,w in ((.099,.074),(.137,.102),(.178,.128),(.224,.134),(.278,.125),(.327,.090))],
          GUN,(0,0,.023),mat='helm')
    for y,width in ((.295,.054),(.261,.053),(.225,.048),(.187,.044),(.151,.039)):
        shell([[rear(u*width,h,.005) for u in (-1,-.80,-.43,0,.43,.80,1)]
               for h in (y-.006,y,y+.006)],STEEL,(0,0,.012),mat='steel')
    part('Rear segmented nape spine and cold metal ridges')
