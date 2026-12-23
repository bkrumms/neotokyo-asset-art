# Brass Automaton (helm/41)
# Front 215 x 255 px, profile 256 x 249 px. Each luminous iris spans about
# 44 px across. A riveted brass shell closes into a square graphite rear plate.
#      station       Y    half width   fore Z    rear Z
#      crown        .590     .067      +.039      -.105
#      eye barrels  .310     .230      +.316      -.264
#      jaw          .101     .168      +.248      -.182
#      chin         .038     .065      +.226      -.129
# Keep the flat split brass chin, charcoal ear disks and paired blue eyes.
import math
COVERS='head'
GOLD='#a47c46'
LIGHT='#c3a36f'
SHADE='#876a41'
STEEL='#68747e'
EDGE='#a5acac'
DARK='#38454e'
INK='#1a252d'

S=[(.026,.082,.169,-.095),(.061,.117,.209,-.142),(.113,.155,.227,-.184),
   (.167,.185,.233,-.219),(.226,.208,.227,-.249),(.280,.221,.222,-.266),
   (.335,.228,.220,-.270),(.389,.219,.214,-.264),(.442,.204,.194,-.246),
   (.490,.177,.161,-.220),(.530,.147,.118,-.180),(.558,.110,.072,-.142),
   (.580,.067,.027,-.104),(.591,.033,-.009,-.064),(.594,.007,-.031,-.047)]

def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]

def model(K,A,shell,part,w):
    K.R.MATERIALS['automaton_eye']=(.18,.12,'#3bd2e9',.89)
    def plate(f,p,c,th=.023,e=None,m='gold'):
        A.panel(f,p,c,'',0,th,.004,m,e)
    def trace(p,r,c,m='steel'):
        K.sweep(p,r,c,'',m,segments=6)
    def radial(a,y,d=0):
        width,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((width+d)*math.copysign(abs(s)**.87,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.80,c))
    def inset(p):
        return (-p.x*.084,-.005,-(p.z+.029)*.078)
    K.solid([[radial(math.tau*i/36,y,-.005) for i in range(36)] for y,*_ in S],
            [INK],mat='rubber',smooth=True)
    A.loft([(-.010,.086,.087,0,-.018),(.031,.108,.109,0,-.025),(.086,.127,.132,0,-.032)],
           INK,'','rubber',n=24)
    part('Closed automaton liner and head socket')

    def cap(a,t,d=0):
        y=.342+.024*abs(math.sin(a))-.142*(1-math.cos(a))/2
        return radial(a,y+(.594-y)*t,.016+.014*max(0,math.cos(a))*(1-t)+d)
    for side in (-1,1):
        for a,b,c in ((0,.473,GOLD),(.493,1.072,GOLD),(1.09,1.722,SHADE),
                      (1.739,2.42,GOLD),(2.438,math.pi,GOLD)):
            cols=[side*(a+(b-a)*i/8) for i in range(9)]
            shell([[cap(a,t,-.003 if t in (0,1) else 0) for a in cols]
                   for t in (0,.055,.22,.43,.64,.85,.97,1)],c,inset,mat='gold')
        trace([cap(side*.428,t,.002) for t in (.15,.31,.51,.68,.82,.95)],.003,LIGHT)
    part('Five overlapping brass cranial plates')

    def face(x,y,d=0):
        width,f,b=at(y)
        a=min(.996,abs(x)/(width+.017))
        return (x,y,(f+b)/2+((f-b)/2+.024)*(1-a**(2/.87))**.40+d)
    plate(face,[(-.069,.315),(0,.359),(.069,.315),(.045,.249),(0,.219),(-.045,.249)],GOLD,.025,LIGHT)
    for side in (-1,1):
        def brow(x,y,d=0):
            return face(side*x,y,d)
        plate(brow,[(.034,.270),(.066,.342),(.104,.372),(.167,.368),(.191,.322),
                    (.190,.288),(.153,.253),(.077,.225)],GOLD,.028,LIGHT)
        center=K.V(brow(.102,.318,.016))
        norm=K.V((side*.185,.025,.982)).normalized()
        for a,b,rad,c,m in ((-.020,.012,.061,INK,'steel'),(.001,.028,.055,STEEL,'steel'),
                              (.018,.042,.048,DARK,'steel'),(.034,.048,.039,'#59d8e2','automaton_eye'),
                              (.045,.051,.016,'#183d49','glass')):
            K.rod(center+norm*a,center+norm*b,rad,rad*.93,c,mat=m,segments=16,bevel=.002)
        K.torus(center+norm*.045,norm,.035,.0027,'#8ddce6',mat='automaton_eye')
        jaw=[(.058,.054),(.042,.095),(.060,.193),(.119,.227),(.169,.233),
             (.186,.206),(.159,.139),(.125,.091),(.093,.067)]
        plate(brow,jaw,DARK,.034,STEEL,'steel')
        plate(lambda x,y,d:brow(x,y,.012+d),A.shrink(jaw,.85),GOLD,.023,LIGHT)
        part(('Left' if side>0 else 'Right')+' cyan iris barrel and brass cheek tile')

    for side in (-1,1):
        plate(lambda x,y,d:face(side*x,y,.015+d),[(.006,.041),(.050,.041),(.070,.086),
              (.061,.162),(.021,.174),(.007,.153)],GOLD,.025,LIGHT)
    shell([[face(x,y,-.002) for x in (-.040,-.029,-.015,0,.015,.029,.040)]
           for y in (.185,.191,.197)],INK,(0,0,-.029),mat='steel')
    part('Split upright brass chin and vent')

    for side in (-1,1):
        for a,b,r,c in ((.208,.238,.091,INK),(.229,.253,.084,DARK),
                         (.245,.270,.074,STEEL),(.264,.278,.058,DARK)):
            K.rod((side*a,.289,-.035),(side*b,.289,-.035),r,r*.93,c,
                  mat='steel',segments=20,bevel=.0026)
        K.torus((side*.275,.289,-.035),(side,0,0),.053,.0027,STEEL,mat='steel')
        trace([(side*.280,.248,.002),(side*.281,.328,-.070)],.0038,STEEL)
    part('Pair of concentric grille-like ear disks')

    def rear(x,y,d=0):
        width,f,b=at(y)
        span=min(.996,abs(x)/(width+.011))
        return (x,y,(f+b)/2-((f-b)/2+.015)*(1-span**(2/.87))**.40-d)
    shell([[rear(x*w,y) for x in (-1,-.78,-.43,0,.43,.78,1)]
           for y,w in ((.087,.050),(.118,.084),(.151,.111),(.181,.124),(.198,.105))],
          DARK,(0,0,.027),mat='helm')
    for y,w in ((.180,.057),(.155,.051),(.131,.046),(.106,.036)):
        shell([[rear(u*w,h,.005) for u in (-1,-.78,-.43,0,.43,.78,1)]
               for h in (y-.005,y,y+.005)],INK,(0,0,.011),mat='steel')
    part('Rear chassis access plate and four ribs')
