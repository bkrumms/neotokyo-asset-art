# Front width/height ~0.8, profile depth/height ~1.0; rear strap buckle and lower segmented closure.
# Neck pivot (0,0,0), bounds ~ +/-.27 x, -.02.. .59 y. Olive molded shell, smoked purple lens,
# brown leather strap, dark rubber/metal. Signatures: peaked brow, wrap goggles, projecting vented chin.
import math
COVERS='head'
def model(K,A,shell,part,w):
    green='#465b4a'; edge='#283a32'; dark='#20282b'; black='#12191b'; metal='#41494a'; brown='#65483d'; purple='#a947a7'
    A.loft([(0.07,.18,.19,0,-.025),(.12,.235,.225,0,-.025),(.23,.25,.235,0,-.025),(.34,.25,.24,0,-.025),(.43,.235,.225,0,-.025),(.51,.195,.195,0,-.025),(.565,.12,.13,0,-.025),(.585,.012,.02,0,-.025)],green,'',mat='helm',p=.82,n=32)
    part('Molded crown and rear shell')
    # rubber goggle backing curved around the face
    def wrap(y, width, depth, center=.0, n=16):
        return [(width*math.sin(-1.15+2.3*i/n),y,center+depth*math.cos(-1.15+2.3*i/n)) for i in range(n+1)]
    shell([wrap(.265,.255,.253,-.015),wrap(.39,.255,.253,-.015)],black,(0,0,-.014),'',mat='rubber')
    shell([wrap(.277,.265,.286,-.015),wrap(.375,.265,.286,-.015)],purple,(0,0,-.008),'',mat='glass')
    for y in (.27,.384): K.sweep(wrap(y,.268,.283,-.015),.007,dark,'',mat='rubber',segments=6)
    part('Purple wrap goggles and seal')
    # projecting peak, closed shaped plate
    K.hullp([(-.225,.405,.13),(.225,.405,.13),(-.20,.422,.31),(.20,.422,.31),(-.23,.43,.13),(.23,.43,.13),(-.20,.438,.30),(.20,.438,.30)],green,'',mat='helm',bevel=.004)
    K.sweep([(-.20,.421,.31),(0,.418,.325),(.20,.421,.31)],.008,edge,'',mat='rubber',segments=6)
    part('Extended brow peak')
    # side cheek panels joining projecting chin
    for s in (-1,1):
        f=A.plane((s*.227,0,0),across=(0,0,s),up=(0,1,0),out=(s,0,0))
        A.panel(f,[(-.18,.10),(-.20,.20),(-.16,.255),(.04,.25),(.20,.22),(.26,.13),(.21,.055),(.06,.035)],green,'',thick=.025,b=.004,mat='helm')
        A.panel(f,[(.07,.085),(.18,.105),(.18,.15),(.07,.135)],dark,'',top=.016,thick=.006,b=.002,mat='rubber')
        for j in range(3): K.sweep([(s*.246,.093+j*.012,.075),(s*.246,.108+j*.012,.175)],.0025,metal,'',segments=6)
    part('Cheek guards and side vents')
    f=A.plane((0,0,.263))
    A.panel(f,[(-.22,.235),(-.17,.20),(-.105,.13),(-.08,.055),(0,.025),(.08,.055),(.105,.13),(.17,.20),(.22,.235),(.15,.25),(.07,.215),(-.07,.215),(-.15,.25)],green,'',thick=.04,b=.005,mat='helm')
    A.panel(f,[(-.095,.14),(-.065,.185),(.065,.185),(.095,.14),(.071,.055),(.045,.025),(-.045,.025),(-.071,.055)],metal,'',top=.027,thick=.018,b=.004,mat='steel')
    A.panel(f,[(-.053,.135),(-.04,.158),(.04,.158),(.053,.135),(.046,.055),(.028,.037),(-.028,.037),(-.046,.055)],black,'',top=.04,thick=.008,b=.002,mat='rubber')
    for y in (.055,.074,.093,.112,.131): K.bar((0,y,.315),(.043,.004,.004),metal,'',mat='steel',bevel=.002)
    part('Vented projecting chin guard')
    # strap wraps rear around the sides leaving front lens clear
    for y in (.305,.365):
        pts=[(.268*math.sin(t),y,-.025+.265*math.cos(t)) for t in [1.0+(math.tau-2)*i/28 for i in range(29)]]
        if y==.305: low=pts
        else: high=pts
    shell([low,high],brown,(0,0,0),'',mat='leather')
    for pts in (low,high): K.sweep(pts,.003,'#a07b69','',mat='leather',segments=6)
    K.bar((.26,.335,-.10),(.012,.041,.035),metal,'',mat='steel',bevel=.004)
    K.bar((.274,.335,-.10),(.004,.025,.020),brown,'',mat='leather',bevel=.002)
    part('Leather goggle strap and buckle')
    # crown raised seams and rear plate
    for s in (-1,1):
        K.sweep([(s*.075,.435,.19),(s*.09,.50,.12),(s*.09,.56,.02),(s*.09,.55,-.09),(s*.09,.49,-.18)],.004,edge,'',mat='rubber',segments=6)
    K.bar((0,.12,-.253),(.068,.045,.012),dark,'',mat='rubber',bevel=.006)
    for x in (-.15,.15): K.bar((x,.13,-.215),(.025,.045,.012),edge,'',mat='helm',bevel=.004)
    part('Crown channels and rear closure')
