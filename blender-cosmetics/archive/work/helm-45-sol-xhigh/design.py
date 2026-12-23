# Starcrest Mech Helm (helm/45)
# Front sheet: 356 x 452 px under the spikes, 539 px across the tips. Profile
# width about 381 px. The original has violet glazing and a thin antenna fan.
#      Station         Y    half width   front Z    rear Z
#      starcrest tips .763    .397        +.030      -.147
#      violet shell   .587    .102        +.033      -.132
#      amber optics   .321    .227        +.289      -.274
#      chin           .034    .063        +.236      -.132
# Preserve violet plating, a plum crest, gold antennae and a layered angular
# cheek. The rear closes with layered violet panels and an offset signal unit.
import math
COVERS='head'
VIOLET='#6d638c'
VIOLET_EDGE='#a197bb'
DARK_VIOLET='#504965'
PLUM='#874663'
PLUM_EDGE='#aa7089'
GOLD='#af955b'
GOLD_EDGE='#d1bb82'
GUN='#414a58'
STEEL='#79838b'
BLACK='#1d2631'

S=[(.025,.086,.153,-.092),(.061,.120,.206,-.131),(.110,.164,.223,-.177),
   (.162,.193,.231,-.218),(.219,.212,.224,-.247),(.271,.226,.225,-.266),
   (.323,.232,.226,-.277),(.381,.231,.220,-.271),(.433,.212,.201,-.248),
   (.481,.186,.167,-.217),(.523,.152,.121,-.180),(.555,.110,.077,-.138),
   (.578,.068,.029,-.097),(.590,.033,-.010,-.061),(.594,.008,-.030,-.045)]

def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]

def model(K,A,shell,part,w):
    K.R.MATERIALS['star_eye']=(.20,.17,'#ffbc45',.73)
    def plate(f,p,c,d=.022,e=None,mat='helm'):
        A.panel(f,p,c,'',0,d,.0036,mat,e)
    def trace(p,r,c,m='steel'):
        K.sweep(p,r,c,'',m,segments=6)
    def radial(a,y,d=0):
        width,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((width+d)*math.copysign(abs(s)**.80,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.78,c))
    def inward(p):
        return (-p.x*.078,-.006,-(p.z+.034)*.082)
    K.solid([[radial(math.tau*i/36,y,-.007) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.012,.085,.088,0,-.016),(.025,.106,.111,0,-.021),(.088,.129,.136,0,-.027)],
           BLACK,'','rubber',n=22)
    part('Closed violet mech chassis')

    def crown(a,t,d=0):
        y=.358+.055*abs(math.sin(a))-.115*(1-math.cos(a))/2
        return radial(a,y+(.594-y)*t,.017+.025*max(0,math.cos(a))*(1-t)+d)
    for side in (-1,1):
        for a,b,c in ((0,.409,DARK_VIOLET),(.426,.94,VIOLET),(.961,1.53,VIOLET),
                      (1.550,2.247,DARK_VIOLET),(2.27,math.pi,VIOLET)):
            angles=[side*(a+(b-a)*i/12) for i in range(13)]
            for lo,hi in ((0,.375),(.394,1)):
                shell([[crown(a,lo+(hi-lo)*h,-.003 if h in (0,1) else 0) for a in angles]
                       for h in (0,.067,.29,.54,.78,.94,1)],c,inward,mat='helm')
    part('Faceted violet armored cranium and stepped seams')

    def face(x,y,d=0):
        w,f,b=at(y)
        q=min(.995,abs(x)/(w+.017))
        return (x,y,(f+b)/2+((f-b)/2+.031)*(1-q**(2/.80))**.39+d)

    for side in (-1,1):
        def cheek(x,y,d=0):
            return face(side*x,y,d)
        outline=[(.035,.305),(.068,.338),(.125,.359),(.172,.356),(.190,.333),(.174,.302),
                 (.128,.279),(.071,.270),(.045,.282)]
        plate(cheek,outline,BLACK,.025,VIOLET_EDGE)
        plate(lambda x,y,d:cheek(x,y,.008+d),A.shrink(outline,.68),'#d8ad5a',.014,GOLD_EDGE,'star_eye')
        shell([[cheek(left+u*(right-left),y,d) for u in (0,.14,.32,.51,.69,.84,1)]
               for y,left,right,d in ((.111,.100,.115,-.003),(.147,.066,.148,0),
                                      (.191,.071,.181,.004),(.237,.074,.187,.004),
                                      (.270,.081,.192,.003),(.288,.117,.179,0),(.300,.157,.168,-.003))],
              VIOLET,(0,0,-.036),mat='helm')
        for y in (.237,.208,.177):
            shell([[cheek(.135+u*.027,h,.009) for u in (-1,-.80,-.44,0,.44,.80,1)]
                   for h in (y-.004,y,y+.004)],GUN,(0,0,-.012),mat='steel')
    cols=(-1,-.80,-.44,0,.44,.80,1)
    shell([[face(u*w,y,d) for u in cols] for y,w,d in
           ((.068,.035,.005),(.117,.060,.010),(.162,.064,.010),(.208,.068,.010),
            (.257,.072,.010),(.275,.043,.006))],DARK_VIOLET,(0,0,-.033),mat='helm')
    for y,w in ((.225,.086),(.194,.076),(.164,.064)):
        shell([[face(u*w*.5,h+.015*(1-abs(u)),.016) for u in cols]
               for h in (y-.009,y-.004,y)],'#59667d',(0,0,-.013),mat='steel')
    plate(lambda x,y,d:face(x,y,.014+d),[(-.044,.112),(0,.130),(.044,.112),(.050,.064),
          (.028,.029),(-.028,.029),(-.050,.064)],PLUM,.027,PLUM_EDGE)
    part('Amber eye cells and violet split-face vent armor')

    front_crest=[(-.037,.348),(-.043,.444),(-.026,.526),(.028,.536),(.045,.470),
                 (.042,.372),(0,.337)]
    plate(lambda x,y,d:face(x,y,.019+d),front_crest,PLUM,.036,PLUM_EDGE)
    plate(lambda x,y,d:face(x,y,.024+d),[(-.017,.440),(0,.467),(.017,.440),(0,.421)],
          '#7aa4b0',.014,STEEL,'glass')
    for side in (-1,1):
        outer=[(side*.047,.390,.261),(side*.098,.442,.201),(side*.173,.510,.157),
               (side*.284,.600,.115),(side*.390,.698,.049)]
        inner=[(side*.034,.411,.247),(side*.048,.482,.225),(side*.076,.610,.157),
               (side*.096,.758,.079)]
        K.sweep(outer,[(.024,.013),(.025,.014),(.022,.011),(.017,.008),(.002,.001)],
                GOLD,'','gold',segments=6,hint=(0,0,1),smooth=False)
        K.sweep(inner,[.013,.016,.013,.0018],GOLD_EDGE,'','gold',segments=6,hint=(0,0,1),smooth=False)
        K.rod(outer[0],outer[1],.034,.029,GUN,mat='steel',segments=10,bevel=.0023)
        part(('Left' if side>0 else 'Right')+' gold antenna fan and bronze root')

    for side in (-1,1):
        def flank(z,y,d=0):
            width,f,b=at(y)
            mid,ext=(f+b)/2,(f-b)/2+.016
            q=min(.996,abs((z-mid)/ext))
            return (side*((width+.016)*(1-q**(2/.78))**(.80/2)+d),y,z)
        plate(flank,[(.129,.183),(.134,.288),(.093,.367),(.032,.406),(-.093,.391),
                     (-.169,.327),(-.173,.218),(-.105,.156),(.013,.140)],VIOLET,.035,VIOLET_EDGE)
        plate(lambda z,y,d:flank(z,y,.013+d),[(-.027,.219),(.032,.265),(.073,.289),
              (.079,.357),(.019,.375),(-.064,.327),(-.090,.251)],DARK_VIOLET,.027,VIOLET_EDGE)
        vents=((.201,.056),(.236,.073),(.272,.084),(.307,.085))
        shell([[flank(z+u*.023,y,.019) for u in (-1,-.76,-.38,0,.38,.76,1)]
               for y,z in ((.188,.049),*vents,(.319,.084))],GUN,(-side*.028,0,0),mat='helm')
        for y,z in vents:
            shell([[flank(z+u*.015,h,.025) for u in (-1,-.76,-.38,0,.38,.76,1)]
                   for h in (y-.005,y,y+.005)],STEEL,(-side*.012,0,0),mat='steel')
        part(('Left' if side>0 else 'Right')+' cheek shell with stepped comms vents')

    def rear(x,y,d=0):
        w,f,b=at(y)
        q=min(.995,abs(x)/(w+.011))
        return (x,y,(f+b)/2-((f-b)/2+.016)*(1-q**(2/.8))**.39-d)
    shell([[rear(t*w,y) for t in (-1,-.80,-.45,0,.45,.80,1)]
           for y,w in ((.125,.050),(.167,.084),(.204,.118),(.256,.132),(.310,.108))],
          DARK_VIOLET,(0,0,.022),mat='helm')
    for x,y in ((-.041,.220),(0,.250),(.040,.220)):
        shell([[rear(x+u*.0085,h,.005) for u in (-1,-.72,0,.72,1)]
               for h in (y-.016,y-.012,y+.012,y+.016)],PLUM,(0,0,.013),mat='helm')
    part('Rear panel and three-part star transmitter')
