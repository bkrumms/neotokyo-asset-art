"""Rustbone. Front icon 72/88, orthos 282/332 front, 300/326 profile.
The high forehead and temple are softened into the icon's octagonal crown.
Height  +X   +Z    -Z
.534   .162 .144 .196   curved crown and incised rust temple
.361   .228 .288 .254   stepped brow over scarlet eye slots
.222   .262 .316 .235   black nasal hollow and angular ears
.102   .178 .278 .026   recessed mouth, squared off rear undercut
.004   .137 .252 open   ivory split mandible
"""
from mathutils import Vector as V
COVERS='head'
rust='#8f563f'
burnt='#633929'
dark='#301d1b'
ivory='#c69d80'
cream='#dfbda0'
sand='#a47d61'
black='#120f16'

def model(K,A,shell,part,w):
    crown=[]
    for y,x,f,b,r in [(.173,.21,.111,.225,.38),(.193,.224,.133,.24,.33),(.285,.232,.162,.254,.31),
                      (.369,.231,.201,.249,.295),(.456,.227,.198,.236,.3),(.483,.219,.192,.221,.32),
                      (.515,.193,.172,.197,.345),(.546,.142,.125,.155,.375),(.56,.086,.08,.091,.4)]:
        crown.append([(s*x*u,y,z) for s,half in [
            (1,[(0,f),(.65,f*.99),(1-r*.24,f*.81),(1,f*.46),(1,-b*.46),(.9,-b*.8),(.67,-b*.97),(0,-b)]),
            (-1,[(.67,-b*.97),(.9,-b*.8),(1,-b*.46),(1,f*.46),(1-r*.24,f*.81),(.65,f*.99)])] for u,z in half])
    K.solid(crown,[rust,rust,rust,'#814930',burnt,burnt,burnt,burnt,burnt,burnt,'#814930',rust,rust,rust],mat='leather')
    K.sweep(crown[5]+[crown[5][0]],.0035,dark,mat='leather',segments=6)
    K.sweep(crown[0]+[crown[0][0]],.006,dark,mat='leather',segments=6)
    for i in [2,12]:
        K.sweep([r[i] for r in crown[5:]],.0035,burnt,mat='leather',segments=6)
    part('Cutaway occipital shell with carved octagonal crown')
    A.loft([(.006,.132,.071,0,.156),(.026,.155,.101,0,.13),(.108,.19,.135,0,.105),
            (.18,.209,.177,0,.047),(.273,.212,.168,0,.038),(.357,.201,.12,0,.076)],
           dark,'','rubber',p=.38,n=16,smooth=False)
    part('Inner jaw and dark mouth recess')
    for s in [-1,1]:
        def face(x,y,d):
            return V((s*x,y,d-.082*x-1.9*max(x-.115,0)**1.5))
        def panel(points,c,z,depth=.069,b=.005,edge=None,mat='armor'):
            A.panel(face,points,c,top=z,thick=depth,b=b,edge=edge,mat=mat)
        panel([(.007,.313),(.039,.365),(.18,.374),(.208,.349),(.193,.21),(.089,.202),(.012,.218)],
              sand,.241,.117,.006)
        eye=[(.034,.298),(.057,.347),(.173,.364),(.186,.351),(.181,.302)]
        panel(eye,black,.246,.044,.004,mat='rubber')
        panel(A.shrink(eye,.82),'#ca241a',.25,.023,.004,'#e64028','glass')
        # Tapering ridge casts a real shadow onto the narrow slot.
        panel([(.002,.313),(.013,.388),(.188,.425),(.222,.414),(.225,.375),(.019,.311)],
              burnt,.276,.137,.006)
        panel([(.006,.327),(.012,.381),(.188,.418),(.219,.412),(.218,.38),(.024,.323)],
              rust,.297,.116,.009,'#ac7052')
        panel([(.057,.3),(.159,.305),(.181,.281),(.179,.225),(.064,.221),(.026,.261)],ivory,.252,.063)
        panel([(.004,.137),(.004,.204),(.083,.248),(.134,.24),(.218,.245),(.218,.179),
              (.176,.157),(.174,.105),(.145,.137)],ivory,.276,.118,.007,cream)
        panel([(.005,.114),(.133,.114),(.148,.099),(.176,.118),(.154,.017),(.126,.003),(.003,.004)],
              '#bb9478',.268,.11,.006,cream)
        panel([(.003,.113),(.124,.113),(.145,.097),(.128,.012),(.004,.014)],ivory,.275,.037,.004)
        panel([(.003,.136),(.149,.136),(.167,.118),(.15,.098),(.127,.111),(.003,.111)],
              '#241820',.254,.057,.003,mat='rubber')
        # Deep, triangular nasal opening cut through a tapered bone surround.
        outer=[(.0,.312),(.023,.31),(.093,.222),(.089,.185),(.03,.184),(.003,.212)]
        inner=[(.0,.299),(.015,.294),(.075,.223),(.069,.193),(.033,.194),(.003,.222)]
        shell([[face(x,y,z) for x,y in p] for p,z in [(outer,.233),(outer,.296),(inner,.305),(inner,.269)]],
              ivory,(-s*.004,-.003,-.01),mat='armor',smooth=False)
        panel(outer,black,.272,.073,.003,edge='#302326',mat='rubber')
        part(('L' if s>0 else 'R')+' orbital ridge, cut cheek and mandible')
        side=A.plane((s*.211,0,0),across=(0,0,1),out=(s,0,0))
        A.panel(side,[(-.122,.399),(-.054,.474),(.094,.468),(.139,.424),(.098,.362),
                      (.123,.264),(.07,.167),(-.072,.149),(-.063,.289)],burnt,top=.025,thick=.054,b=.006)
        A.panel(side,[(-.141,.25),(-.087,.301),(.077,.281),(.106,.179),(.142,.156),(.138,.056),(.02,.086)],
                burnt,top=-.012,thick=.087,b=.008)
        A.panel(side,[(.043,.251),(.191,.242),(.191,.174),(.047,.195)],ivory,top=.012,thick=.063,b=.005)
        ear=[(-.152,.299),(-.128,.337),(-.047,.337),(-.019,.301),(-.019,.162),
             (-.044,.129),(-.128,.129),(-.152,.16)]
        for scale,z,c,d in [(1,.046,sand,.067),(.76,.051,dark,.018),(.51,.055,burnt,.014)]:
            A.panel(side,A.shrink(ear,scale),c,top=z,thick=d,b=.005)
        A.panel(side,[(-.125,.264),(-.087,.263),(-.089,.194),(-.125,.191)],burnt,top=.059,thick=.038,b=.004)
        part(('L' if s>0 else 'R')+' bronze temple and squared ear relief')
