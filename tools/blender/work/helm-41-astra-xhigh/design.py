"""Brass automaton. Width:height 251:331 front, 302:331 profile.
The profile and icon show a backed crown with twin brass bands. Preserve its
rear gear stack above the open nape shown on the fourth drawing.
 y      x/2    +Z    -Z
.575    .119   .136  .177   arched brass
.395    .226   .356  .256   steel-rimmed cyan optics
.265    .289   .273  .17    blue concentric slotted earpieces
.113    .164   .293  open   fluted jaw grille
-.009   .096   .299  open   split flat base
"""
from math import sin,cos,pi
from mathutils import Vector as V
COVERS='head'
bronze='#76421e'
metal='#b16a29'
brass='#d18d39'
rim='#f8bd65'
blue='#465c7a'
dark='#202739'
steel='#8295a5'
cyan='#00c4e4'

def model(K,A,shell,part,w):
    # Offset arch. Raise the lower hem behind the ear axle.
    arches=[]
    for y,x,z,d,slope in [(.221,.198,.195,.157,-.065),(.261,.221,.239,.203,-.036),
                       (.344,.228,.248,.255,-.013),(.408,.22,.24,.248,0),
                       (.488,.196,.212,.226,0),(.541,.148,.174,.194,0),
                       (.583,.091,.112,.139,0),(.599,.04,.049,.066,0)]:
        ring=[]
        for i in range(28):
            u=2*pi*i/28
            r=cos(u)
            ring.append((x*sin(u),y+slope*r,(z if r>0 else d)*r))
        arches.append(ring)
    K.solid(arches,[brass if i in (0,1,26,27) else metal for i in range(28)],mat='gold',smooth=True)
    for i in (2,5,11,17,23,26):
        K.sweep([row[i] for row in arches],.005,bronze,mat='leather',segments=6)
    for row in (arches[0],arches[2]):
        K.sweep(row+[row[0]],.004,bronze,mat='leather',segments=6)
    K.sweep([(0,.30,-.21),(0,.35,-.255),(0,.408,-.248),(0,.488,-.226),
             (0,.541,-.194),(0,.583,-.139),(0,.599,-.066)],.004,bronze,segments=6)
    # The neck socket rises behind the jaw inside the arched cutout.
    A.loft([(.073,.096,.099,0,-.008),(.087,.112,.12,0,-.008),(.124,.129,.133,0,-.01),
            (.191,.17,.167,0,-.006),(.246,.194,.179,0,-.006),(.324,.198,.182,0,-.006)],
           dark,'','rubber',p=.84,n=20)
    for y,x,z in [(.084,.115,.126),(.134,.146,.152),(.191,.173,.17)]:
        A.loft([(y,x,z,0,-.008),(y+.011,x+.007,z+.005,0,-.008),(y+.017,x+.005,z,0,-.008)],
               bronze if y>.09 else blue,'','steel',p=.84,n=20)
    part('Arched brass shell and divided crown bands')
    for s in [-1,1]:
        def points(row):
            return [(s*x,y,z) for x,y,z in row]
        # Vertical cheek returns cut down from the hub to the jaw's outside edge.
        top=points([(.001,.277,.261),(.076,.312,.247),(.135,.327,.209),(.186,.342,.162),(.211,.358,.066)])
        seam=points([(.001,.202,.269),(.089,.208,.26),(.152,.237,.212),(.196,.271,.149),(.22,.31,.036)])
        foot=points([(.001,-.006,.268),(.089,-.006,.262),(.153,.066,.19),(.193,.127,.125),(.206,.179,-.019)])
        shell([top,seam,foot],brass,lambda p:(-.195*p.x,0,-.06),mat='gold',smooth=False)
        K.sweep(seam[1:]+[(s*.209,.319,-.013)],.016,blue,mat='steel',segments=8)
        K.sweep([seam[1],foot[1]],.017,blue,mat='steel',segments=8)
        K.sweep([(s*.138,.057,.211),(s*.137,.181,.223),(s*.185,.219,.156),
                 (s*.198,.135,.123)],.006,bronze,segments=6)
        def face(x,y,d):
            return V((s*x,y,d-.26*x-1.28*x*x))
        A.panel(face,[(.001,.382),(.128,.359),(.122,.301),(.002,.234)],brass,
                top=.287,thick=.103,b=.006,mat='gold',edge=rim)
        # Split jaw with long vertical flutes.
        jaw=A.plane((0,0,0),across=(s,0,0))
        A.panel(jaw,[(.002,.187),(.087,.185),(.089,.013),(.062,-.012),(.003,-.012)],
                brass,top=.303,thick=.1,b=.007,mat='gold',edge=rim)
        A.panel(jaw,[(.018,.168),(.058,.168),(.061,.023),(.051,.012),(.016,.012)],
                metal,top=.309,thick=.02,b=.005,mat='gold',edge=rim)
        A.panel(jaw,[(.025,.15),(.036,.163),(.05,.15),(.05,.034),(.039,.023),(.025,.034)],
                bronze,top=.31,thick=.014,b=.003,mat='gold')
        part(('L' if s>0 else 'R')+' brass jaw, flute and steel piping')
        axis=V((s*.055,0,1)).normalized()
        root=V((s*.108,.374,.206))
        for z1,z2,r,c in [(-.039,.062,.074,dark),(.018,.093,.07,blue),(.084,.103,.065,steel),(.1,.128,.06,'#127791')]:
            K.rod(root+axis*z1,root+axis*z2,r,r*.966,c,segments=16,bevel=.003)
        K.torus(root+axis*.127,axis,.051,.009,cyan,mat='steel',count=20,segments=6)
        K.rod(root+axis*.122,root+axis*.133,.044,.043,cyan,mat='glass',segments=18)
        K.rod(root+axis*.131,root+axis*.136,.013,.012,'#18314b',mat='glass',segments=12)
        part(('L' if s>0 else 'R')+' projecting optical barrel and pupil')
        # Stepped side axle with a slotted face and small secondary plug.
        for y,z,r,x in [(.294,-.018,.097,.271),(.369,-.165,.067,.21)]:
            for half,d,c in [(1,x-.021,dark),(.92,x,blue),(.75,x+.013,'#394864')]:
                K.rod((s*(x-.099),y,z),(s*d,y,z),r*half,r*half,c,segments=18,bevel=.005)
            K.torus((s*(x+.011),y,z),(s,0,0),r*.747,.005,steel,count=18,segments=5)
            K.sweep([(s*(x+.012),y+a*r*.512,z+a*r*.512) for a in (-1,1)],.008,dark,segments=6)
        part(('L' if s>0 else 'R')+' paired blue ear axles')
    A.panel(A.plane((0,.18,.28)),[(-.066,-.005),(-.045,.044),(.045,.044),(.066,-.005)],
            dark,top=.008,thick=.075,b=.003,edge=blue)
    part('Recessed mouth slit')
