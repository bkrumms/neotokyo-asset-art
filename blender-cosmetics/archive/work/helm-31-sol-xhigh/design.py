# Furnace Crown (helm/31)
# Front casing measures about 305 x 369 px. The fire adds roughly 127 px to
# that height. Side plume rakes rearward and comes through a raised metal cage.
#      Station       Y    half width   front Z    rear Z
#      fire crest   .823    .029        +.025      -.182
#      burner       .566    .107        +.100      -.180
#      copper brow  .398    .229        +.273      -.253
#      lens         .313    .213        +.283      -.259
#      jaw          .042    .083        +.223      -.140
# Use solid faceted tongues like the source, with the sheet's copper armor,
# lavender slot, steel chin and exposed rear burner frame.
import math

COVERS = 'head'

COPPER = '#8c503f'
COPPER_EDGE = '#ac7962'
STEEL = '#78848c'
GUN = '#46545e'
BLACK = '#242b31'

S = [(.023,.085,.158,-.100),(.063,.127,.219,-.144),(.112,.167,.229,-.187),
     (.165,.194,.236,-.222),(.221,.211,.230,-.248),(.274,.225,.224,-.259),
     (.325,.228,.222,-.259),(.379,.221,.215,-.250),(.431,.210,.196,-.232),
     (.480,.184,.160,-.209),(.521,.153,.102,-.168),(.550,.119,.060,-.128),
     (.569,.073,.016,-.081),(.576,.008,-.022,-.039)]


def at(y):
    for a,b in zip(S,S[1:]):
        if y<=b[0]:
            t=max(0,(y-a[0])/(b[0]-a[0]))
            return tuple(p+(q-p)*t for p,q in zip(a[1:],b[1:]))
    return S[-1][1:]


def model(K,A,shell,part,w):
    K.R.MATERIALS['crown_violet']=(.25,.16,'#9461ff',.82)
    K.R.MATERIALS['fire_hot']=(.45,0,'#ff7e31',1.14)
    K.R.MATERIALS['fire_inner']=(.45,0,'#ffd07e',1.04)

    def plate(f,outline,color,dep=.022,edge=None,mat='helm'):
        A.panel(f,outline,color,'',0,dep,.004,mat,edge)

    def trace(path,radius,color,mat='steel'):
        K.sweep(path,radius,color,'',mat,segments=6)

    def radial(a,y,d=0):
        width,f,b=at(y)
        s,c=math.sin(a),math.cos(a)
        return ((width+d)*math.copysign(abs(s)**.80,s),y,
                (f+b)/2+((f-b)/2+d)*math.copysign(abs(c)**.76,c))

    def inward(p):
        return (-p.x*.080,-.004,-(p.z+.025)*.084)

    K.solid([[radial(math.tau*i/36,y,-.005) for i in range(36)] for y,*_ in S],
            [BLACK],mat='rubber',smooth=True)
    A.loft([(-.013,.087,.086,0,-.011),(.027,.105,.112,0,-.017),(.086,.126,.135,0,-.026)],
           BLACK,'','rubber',n=24)
    part('Closed helmet liner and burner mounting shell')

    def brow(a,t,d=0):
        base=.345+.045*abs(math.sin(a))-.078*(1-math.cos(a))/2
        return radial(a,base+(.572-base)*t,.016+.023*max(0,math.cos(a))*(1-t)+d)

    for side in (-1,1):
        for a,b in ((0,.493),(.512,.978),(.998,1.52),(1.542,2.19),(2.219,math.pi)):
            arc=[side*(a+(b-a)*i/9) for i in range(10)]
            shell([[brow(a,h,-.003 if h in (0,.50) else 0) for a in arc]
                   for h in (0,.04,.19,.34,.47,.50)],COPPER,inward,mat='helm')
            shell([[brow(a,h,-.001 if h in (.523,1) else .006) for a in arc]
                   for h in (.523,.56,.66,.78,.90,.979,1)],GUN,inward,mat='helm')
        for angle in (.240,.453,.670,.892,1.146,1.423,1.704):
            shell([[brow(side*(angle+u*width),h,d) for u in (-1,-.74,0,.74,1)]
                   for h,width,d in ((.537,.084,.009),(.570,.097,.020),(.652,.092,.024),
                                     (.753,.085,.025),(.852,.075,.024),(.930,.065,.021),
                                     (.958,.047,.012))],STEEL,inward,mat='steel')
            trace([brow(side*(angle-.054),h,.025) for h in (.588,.649,.731,.818,.893)],
                  .0021,'#a8b1b4')
    part('Copper brow and raised iron heat sink fins')

    def face(x,y,d=0):
        width,f,b=at(y)
        a=min(.996,abs(x)/(width+.016))
        return (x,y,(f+b)/2+((f-b)/2+.037)*(1-a**(2/.80))**.38+d)

    samples=(-1,-.80,-.45,0,.45,.80,1)
    shell([[face(u*width,y,d) for u in samples] for y,width,d in
           ((.349,.025,.004),(.372,.037,.011),(.421,.046,.015),(.468,.043,.012),
            (.511,.035,.010),(.548,.028,.006),(.558,.022,.002))],
          BLACK,(0,0,-.039),mat='steel')
    shell([[face(u*width,y,d) for u in samples] for y,width,d in
           ((.360,.021,.014),(.381,.030,.020),(.416,.037,.022),(.429,.034,.018))],
          GUN,(0,0,-.019),mat='steel')
    shell([[face(u*width,y,d) for u in samples] for y,width,d in
           ((.430,.039,.017),(.436,.045,.023),(.450,.044,.022),(.456,.038,.017))],
          COPPER,(0,0,-.020),mat='helm')
    for y,width in ((.476,.029),(.494,.026),(.512,.023),(.530,.020),(.546,.017)):
        shell([[face(u*width,h,.016) for u in samples] for h in (y-.0035,y,y+.0035)],
              STEEL,(0,0,-.012),mat='steel')
    for x,y in ((-.026,.395),(.026,.395),(-.022,.445),(.022,.445)):
        p=K.V(face(x,y,.022))
        K.rod(p-K.V((0,0,.004)),p+K.V((0,0,.0015)),.0035,.0030,COPPER_EDGE,mat='steel',segments=8)
    part('Central charcoal brow latch, copper lock and iron louvers')

    lens_half=[(0,.285,.335),(.062,.286,.335),(.112,.291,.340),(.151,.307,.351),
               (.178,.321,.362),(.193,.335,.365)]
    lens=[(-x,a,b) for x,a,b in lens_half[:0:-1]]+lens_half
    shell([[face(x,lo+(hi-lo)*t,-.005) for x,lo,hi in lens] for t in (-.18,.30,.72,1.17)],
          BLACK,(0,0,-.020),mat='rubber')
    shell([[face(x,lo+(hi-lo)*t,.004) for x,lo,hi in lens] for t in (.06,.21,.65,.92)],
          '#49377a',(0,0,-.010),mat='glass')
    trace([face(x,lo+(hi-lo)*.58,.007) for x,lo,hi in lens[1:-1]],.0049,'#b88afb','crown_violet')
    part('Stepped violet slot and pressure gasket')

    plate(face,[(-.126,.274),(-.094,.291),(.094,.291),(.126,.274),(.089,.192),
               (.063,.155),(-.063,.155),(-.089,.192)],GUN,.031,STEEL)
    plate(lambda x,y,d:face(x,y,.009+d),[(-.073,.163),(-.054,.182),(.054,.182),(.073,.163),
          (.064,.085),(.043,.032),(-.043,.032),(-.064,.085)],STEEL,.029,'#9da5a5')
    part('Split steel face and solid chin plate')

    for side in (-1,1):
        def flank(z,y,d=0):
            width,f,b=at(y)
            m,e=(f+b)/2,(f-b)/2+.019
            q=min(.996,abs(z-m)/e)
            return (side*((width+.016)*(1-q**(2/.76))**(.80/2)+d),y,z)
        plate(flank,[(.177,.190),(.155,.284),(.108,.355),(.016,.388),(-.093,.364),
                     (-.153,.289),(-.121,.205),(-.030,.161),(.077,.137)],COPPER,.031,COPPER_EDGE)
        plate(lambda z,y,d:flank(z,y,.011+d),[(.041,.238),(.024,.329),(-.037,.365),(-.111,.339),
              (-.146,.291),(-.131,.207),(-.053,.189),(.007,.211)],COPPER,.028,STEEL)
        low=[(.054,.038,.214),(.102,.055,.204),(.146,.074,.177),(.181,.102,.132),
             (.204,.130,.075),(.216,.160,.007),(.215,.188,-.061),(.201,.209,-.123)]
        high=[(.058,.105,.237),(.109,.116,.221),(.154,.146,.195),(.194,.174,.145),
              (.221,.197,.090),(.232,.223,.011),(.232,.244,-.058),(.219,.266,-.117)]
        shell([[(side*(x+(a-x)*t),y+(b-y)*t,z+(c-z)*t) for (x,y,z),(a,b,c) in zip(low,high)]
               for t in (0,.11,.55,.89,1)],GUN,inward,mat='helm')
        for i in range(4):
            z,y=-.030-.031*i,.214+.017*i
            plate(lambda z,y,d:flank(z,y,.013+d),A.rect(z,y,.014,.028),STEEL,.014,GUN)
        part(('Left' if side>0 else 'Right')+' copper ear case and steel jaw rail')

    # Raked rear burner cage and retaining pipes run under the solid flame.
    def heat_exchange(u,t,d=0):
        return brow(math.pi+u*(.38-.165*t),t,.023+d)

    shell([[heat_exchange(u,t,d) for u in samples] for t,d in
           ((.07,-.004),(.11,0),(.21,.003),(.37,.004),(.53,.007),(.68,.010),(.81,.010),
            (.91,.007),(.97,.002))],BLACK,inward,mat='steel')
    for t in (.14,.21,.28,.35,.42,.49,.56,.63,.70,.77,.84,.91):
        shell([[heat_exchange(u,h,.013) for u in (-.79,-.67,-.35,0,.35,.67,.79)]
               for h in (t-.015,t,t+.015)],GUN,inward,mat='steel')
    for side in (-1,1):
        trace([heat_exchange(side*.91,t,.012) for t in (.11,.20,.30,.43,.56,.70,.82,.91,.97)],
              .0067,STEEL)
        for offset in (0,.080,.160):
            trace([brow(side*(a-offset),t,.011) for a,t in
                   ((2.64,.20),(2.60,.26),(2.55,.34),(2.52,.45),(2.51,.54),
                    (2.53,.63),(2.57,.70),(2.65,.77),(2.79,.84),(2.91,.90))],
                  .0072,GUN)
        shell([[brow(side*a,t,.013) for a in (2.42,2.45,2.50,2.59,2.65,2.69)]
               for t in (.17,.22,.30,.41,.49,.53)],COPPER,inward,mat='helm')
    K.bar((0,.542,-.081),(.111,.028,.087),GUN,mat='steel',bevel=.015,edge=STEEL)
    K.bar((0,.566,-.083),(.078,.014,.061),BLACK,mat='rubber',bevel=.010)
    for z in (-.122,-.102,-.082,-.062,-.042):
        trace([(-.070,.578,z),(-.032,.579,z),(.032,.579,z),(.070,.578,z)],.0045,STEEL)
    part('Rear burner cage, conduits and central grille')

    def tongue(rows,palette,material):
        rings=[]
        for j,(x,y,z,width,depth) in enumerate(rows):
            rings.append([(x+width*math.cos(i*math.tau/7+.16*j),y+.009*math.sin(i*math.tau/7),
                           z+depth*math.sin(i*math.tau/7+.16*j)) for i in range(7)])
        K.solid(rings,palette,mat=material,smooth=False)

    for data in (
        [(-.065,.574,-.054,.045,.043),(-.089,.621,-.066,.048,.034),(-.099,.661,-.093,.032,.022),
         (-.082,.710,-.112,.019,.012),(-.085,.746,-.132,.002,.003)],
        [(.042,.572,-.103,.052,.041),(.052,.622,-.100,.051,.041),(.071,.679,-.131,.038,.030),
         (.066,.738,-.157,.021,.016),(.083,.770,-.183,.002,.003)],
        [(0,.575,-.067,.058,.045),(.008,.630,-.068,.064,.046),(-.003,.689,-.091,.049,.038),
         (.009,.744,-.121,.035,.024),(.025,.788,-.140,.017,.012),(.019,.823,-.178,.002,.003)],
    ):
        tongue(data,['#f28c42','#de5a36','#f98747','#db5032','#ec663c','#f99a50','#e96334'],'fire_hot')
    tongue([(.005,.578,-.034,.041,.033),(.006,.629,-.032,.050,.029),(.017,.680,-.064,.037,.024),
            (.012,.735,-.086,.021,.013),(.020,.765,-.107,.002,.003)],
           ['#ffd187','#ffd588','#fec376','#ffab58','#ffb566','#ffd994','#ffba65'],'fire_inner')
    part('Four nested faceted furnace flames')
