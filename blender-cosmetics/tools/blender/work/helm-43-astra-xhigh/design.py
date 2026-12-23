"""Crimson oni. 234x332 front, 349x344 profile incl the tied hair.
Height   half X   forward  rear
.727      .269    .337    open   tapered wine horns
.535      .198    .184    .194   swept salt and pepper locks
.371      .215    .324    .271   knotted brow and brass eyes
.238      .225    .39     .37    flared nostrils and carved cheeks
.119      .194    .37     .358   snarl, tusks, hanging queue
.005      .083    .292    open   scooped red chin
Open mask ends at striped temple stays, swept hair fills the rear.
"""
from mathutils import Vector as V
from math import pi,sin,cos
COVERS='head'
ink='#120e19'
hair='#1c1922'
silver='#5e5869'
red='#86213e'
wine='#64152e'
shadow='#400f21'
edge='#a93252'
gold='#d7a34e'
rope='#213047'

def model(K,A,shell,part,w):
    # Paired swept locks converge just behind the crown. Shrink their cross
    # sections approaching the cord, letting the outer strands curl back out.
    A.loft([(.074,.104,.105,0,-.014),(.135,.144,.127,0,-.031),(.204,.192,.164,0,-.042),(.337,.221,.205,0,-.046),
            (.45,.204,.185,0,-.038),(.539,.149,.151,0,-.023),(.568,.067,.095,0,-.012)],
           ink,'','hair',p=.92,n=20)
    def lock(path,radii,color,hint,steps=2):
        # Interpolate radius with the same knots as the path to carry a
        # strand continuously from the tie into the tapered tip.
        arc=K.R.spline(path,steps)
        r=[max(0,p.x) for p in K.R.spline([(v,0,0) for v in radii],steps)]
        K.sweep(arc,r,color,mat='hair',segments=7,hint=hint)
    for s in [-1,1]:
        for i in range(9):
            t=i/8
            c=silver if i in (1,4,7) else hair if i%2 else '#292534'
            a=t*1.68+.09
            p=[(s*(.011+.173*t),.449-.213*t,.166),
               (s*(.055+.14*t),.559-.318*t,.068),
               (s*.212*sin(a),.338+.228*cos(a),-.071),
               (s*.19*sin(a),.346+.166*cos(a),-.171),
               (s*.128*sin(a),.356+.101*cos(a),-.232),(s*.036,.349,-.276)]
            lock(p,[.041,.048,.052,.049,.043,.026],c,(s*cos(a),-sin(a),0))
            if i in (1,4,7):
                path=K.R.spline(p[1:],2)
                along=V((s*cos(a),-sin(a),0))
                line=[]
                for n,point in enumerate(path):
                    tangent=(path[min(n+1,len(path)-1)]-path[max(0,n-1)]).normalized()
                    outer=along.cross(tangent).normalized()*s
                    line.append(point+outer*(.049-.019*(n/8)**3))
                K.sweep(line,[.001,.003,.003,.003,.004,.004,.004,.003,.001],'#a39ca8',mat='hair',segments=5)
        lock([(s*.035,.458,.167),(s*.062,.541,.112),(s*.061,.593,.042),
                 (s*.043,.641,-.086)],[.046,.053,.034,0],silver if s>0 else hair,(1,0,0))
        for i in range(3):
            t=i/2
            lock([(s*.032,.344,-.254),(s*(.018+.048*t),.323,-.333),
                     (s*(.047+.08*t),.246,-.379),(s*(.033+.076*t),.143+.048*t,-.356),
                     (s*(.066+.072*t),.056+.066*t,-.387)],
                    [.031,.039,.032,.019,0],silver if i==1 else ink,(1,0,0),steps=3)
    for y,z in [(.361,-.261),(.339,-.284),(.316,-.297)]:
        K.torus((0,y,z),(0,-.38,-1),.061,.016,rope,mat='hair',count=16)
    lock([(0,.34,-.273),(0,.238,-.327),(.008,.144,-.295),(-.011,.024,-.319)],
            [.048,.046,.031,0],hair,(1,0,0),steps=3)
    part('Swept black and silver locks and tied queue')

    # The open lacquer shell turns sharply toward the temples behind the cheeks.
    path=[]
    for y,x,z,d in [(.002,.061,.273,.199),(.024,.093,.285,.135),(.083,.148,.265,.078),
                    (.157,.202,.268,.023),(.221,.221,.269,.012),(.31,.209,.283,.021),
                    (.414,.207,.25,.042),(.494,.179,.187,.078)]:
        path.append([(x*sin(i*pi/24),y,d+(z-d)*cos(i*pi/24)) for i in range(-12,13)])
    shell(path,wine,lambda p:(-.127*p.x,.005,-.046),mat='armor')
    K.sweep(path[0],.008,shadow,mat='armor',segments=6)
    for s in [-1,1]:
        def face(x,y,d):
            return V((s*x,y,d-.164*x-2.05*x*x))
        def plate(p,c,z,d=.089,b=.009,m='armor'):
            A.panel(face,p,c,top=z,thick=d,b=b,mat=m,edge=edge if c==red else None)
        eye=[(.021,.342),(.086,.362),(.188,.409),(.169,.335),(.112,.307),(.073,.307)]
        plate(eye,ink,.312)
        plate(A.shrink(eye,.79),'#edd043',.319,.023,.005,'glass')
        brow=[(.003,.425),(.047,.475),(.163,.521),(.197,.493),(.213,.411),
              (.179,.385),(.064,.351),(.019,.358)]
        plate(brow,red,.293,.137,.019)
        K.sweep([face(x,y,d) for x,y,d in [(.014,.444,.289),(.035,.395,.316),
                    (.074,.37,.329),(.149,.391,.323),(.202,.423,.29)]],
                [.011,.027,.029,.031,.012],red,mat='armor',segments=10)
        K.sweep([face(x,y,.301) for x,y in [(.036,.435),(.053,.418),(.101,.425),(.155,.456)]],
                [.004,.009,.011,.002],shadow,mat='armor',segments=6)
        K.sweep([face(x,y,.31) for x,y in [(.045,.453),(.063,.434),(.105,.439),(.15,.461)]],
                [.003,.009,.014,.001],edge,mat='armor',segments=7)
        # A crescent malar ridge curls around the orbit and terminates behind the tusk.
        plate([(.043,.294),(.101,.289),(.163,.318),(.199,.371),(.221,.283),
               (.196,.251),(.123,.228),(.08,.245)],red,.306,.099,.014)
        K.sweep([face(x,y,d) for x,y,d in [(.045,.286,.302),(.091,.257,.301),(.148,.252,.31),
                 (.193,.279,.297),(.207,.316,.266)]],[.012,.018,.028,.027,.012],red,mat='armor')
        K.sweep([face(x,y,d) for x,y,d in [(.165,.267,.245),(.192,.226,.252),(.203,.181,.227),
                 (.181,.137,.229),(.131,.089,.261),(.079,.054,.279)]],
                 [.033,.044,.047,.046,.039,.032],red,mat='armor',segments=10,hint=(0,0,1))
        K.sweep([face(x,y,d) for x,y,d in [(.196,.212,.289),(.197,.17,.284),(.174,.129,.292),
                 (.133,.1,.307)]],[.009,.015,.013,.003],edge,mat='armor',segments=6,hint=(0,0,1))
        side=A.plane((s*.21,0,0),across=(0,0,1),out=(s,0,0))
        A.panel(side,[(-.055,.223),(.061,.286),(.069,.446),(-.054,.391)],rope,top=.021,thick=.072)
        for i in range(3):
            y=.259+i*.045
            A.panel(side,[(-.044,y),(.059,y+.053),(.059,y+.069),(-.044,y+.015)],
                   '#516779',top=.026,thick=.013,b=.002,mat='armor')
        root=face(.139,.469,.236)
        horn=[root,(s*.159,.502,.216),(s*.202,.552,.266),(s*.241,.619,.31),
              (s*.267,.688,.337),(s*.271,.748,.348)]
        K.sweep(horn,[.072,.064,.049,.033,.018,0],wine,mat='armor',segments=12)
        K.torus(root+(V(horn[1])-root)*.58,V(horn[2])-root,.068,.009,shadow,mat='armor',count=16)
        part(('L' if s>0 else 'R')+' wine horn, knotted brow and swept cheek')

    # Sculpt the nostril wings as returns off a central ridged wedge.
    K.solid([[(-x,y,.256),(-x*.76,y,z-.027),(0,y,z),(x*.76,y,z-.027),(x,y,.256),(0,y,.214)]
             for y,x,z in [(.219,.031,.337),(.238,.056,.387),(.274,.048,.372),(.31,.03,.355),(.37,.018,.304)]],
            [wine,red,edge,red,wine,wine],mat='armor')
    for s in [-1,1]:
        K.sweep([(s*.012,.243,.34),(s*.048,.265,.337),(s*.074,.268,.309),(s*.087,.247,.278)],
                [.024,.031,.026,.016],red,mat='armor',segments=9)
        K.sweep([(s*.024,.231,.352),(s*.055,.242,.345),(s*.074,.241,.325)],
                [.009,.017,.006],ink,mat='hair')
    part('Faceted nose and curled nostrils')
    def mouth(x,y,d=0):
        return V((x,y+.059*(x/.148)**2,.278-2.74*x*x+d))
    A.panel(mouth,[(-.159,.152),(-.123,.166),(0,.14),(.123,.166),(.159,.152),(.105,.047),
                   (0,.073),(-.105,.047)],ink,top=.019,thick=.054,b=.01,mat='hair')
    K.sweep([mouth(x,.149,.032) for x in [-.06,0,.06]],.025,red,mat='armor',segments=8)
    for row in [-1,1]:
        for i in range(-4,5):
            x=i*.023
            y=.106+row*.017-.012*(i/4)**2
            tooth=[(x+w,y+row*h) for w,h in [(-.012,.017),(.012,.017),(.01,-.012),
                   (.001,-.014 if abs(i)<3 else -.022),(-.01,-.012)]]
            A.panel(mouth,tooth,'#976739' if row<0 else '#c08a46',top=.036,thick=.042,b=.003,mat='gold')
    for s in [-1,1]:
        K.sweep([mouth(s*x,y,d) for x,y,d in [(0,.151,.039),(.062,.146,.034),(.1,.163,.032),
                 (.135,.168,.018),(.157,.172,-.01)]],[.025,.025,.026,.023,.017],red,mat='armor')
        K.sweep([mouth(s*x,y,d) for x,y,d in [(0,.071,.026),(.068,.064,.034),
                 (.104,.037,.028),(.139,.051,.013)]],[.016,.014,.018,.023],edge,mat='armor')
        K.sweep([(s*.119,.201,.232),(s*.127,.178,.285),(s*.145,.161,.329),
                 (s*.185,.145,.358),(s*.226,.146,.371)],
                 [.027,.03,.022,.013,0],gold,mat='gold',segments=10)
    f=A.plane((0,0,.29))
    A.panel(f,[(-.111,.081),(-.076,.007),(-.042,-.009),(.043,-.009),(.081,.009),(.107,.081),
               (.069,.058),(0,.064),(-.061,.056)],wine,top=.012,thick=.082,b=.009)
    A.panel(f,[(-.066,.011),(-.037,.043),(.038,.043),(.067,.009),(.028,-.007),(-.031,-.007)],
            red,top=.024,thick=.044,b=.008)
    part('Curled lip, carved gold teeth, tusks and chin')
