"""Olive Ranger Plate. Run with Blender --background --factory-startup --python build.py.
The design reference is cloth-52-concept.jpg. Model space is +Y up, +Z forward.
All measurements here are for the game Citizen in its rest pose.
"""
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import kitx as K
from kitx import R, ball, bar, band, rod, mix, lighten

JOINTS = R.joints(1.0)
OLIVE = '#62713f'
GREEN = '#536135'
LIGHT = '#76844b'
SHADE = '#404b2f'
STRIPE = '#9ba964'
LIP = '#939c70'
INK = '#171a22'
RUBBER = '#252632'
LINER = '#32333c'
GUN = '#474953'
STEEL = '#737582'
BONE = 'torso'
Y = (0,1,0)


def line(points, radius=.003, color=INK, bone=BONE, surface='rubber'):
    R.tube(points,radius,radius,color,bone,surface,segments=6)


def loft(rows,color,bone=BONE,mat='rubber',p=.78,n=16,smooth=True):
    """Cross sections are (height, half width, half depth, center x, center z)."""
    power=lambda t: math.copysign(abs(t)**p,t)
    ring=[(power(math.sin(i*math.tau/n)), power(math.cos(i*math.tau/n))) for i in range(n)]
    K.solid([[(x+w*a,y,z+d*b) for a,b in ring] for y,w,d,x,z in rows],
            [color],bone,mat,smooth=smooth)


def plane(origin,across= (1,0,0),up=Y,out=(0,0,1)):
    origin,across,up,out=map(V,(origin,across,up,out))
    return lambda x,y,d=0: origin+across*x+up*y+out*d


def shrink(poly,scale):
    x,y=[sum(v)/len(poly) for v in zip(*poly)]
    return [(x+(a-x)*scale,y+(b-y)*scale) for a,b in poly]


def rect(x,y,w,h):
    return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]


def panel(f,poly,color=OLIVE,bone=BONE,top=0,thick=.035,b=.005,mat='armor',edge=None):
    """Closed, outlined plates. Keep concave notches and machine the real edge."""
    bm=bmesh.new()
    count=len(poly)
    loops=[[bm.verts.new(f(x,y,d)) for x,y in poly] for d in [top-thick,top]]
    bm.faces.new(loops[0][::-1])
    bm.faces.new(loops[1])
    for k in range(count):
        bm.faces.new([loops[0][k-1],loops[0][k],loops[1][k],loops[1][k-1]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if b:
        bevel=bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=b,segments=1,
                              affect='EDGES',clamp_overlap=True)
        for face in bevel['faces']:
            face.material_index=1
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    vertices,faces,tags=R.from_bmesh(bm)
    bm.free()
    rim=edge or lighten(color,.235)
    R.piece(vertices,faces,[rim if t else color for t in tags],mat,bone,False)


def badge(f,outline,bone=BONE,c=OLIVE,top=0,depth=.047,b=.006):
    panel(f,outline,INK,bone,top-.011,depth,b,'rubber',RUBBER)
    panel(f,shrink(outline,.96),c,bone,top,depth-.009,b)


def markings(f,outline,bone=BONE,shift=.1,slant=.47,offset=.001,color=STRIPE):
    # Clip each painted stripe to the perimeter of the plate, including angled ends.
    for start,end in [(shift,shift+.015),(shift+.03,shift+.065)]:
        poly=shrink(outline,.912)
        for threshold,direction in [(start,1),(end,-1)]:
            cut=[]
            def side(a):
                return direction*(a[0]-a[1]*slant-threshold)
            for k,v in enumerate(poly):
                p=poly[k-1]
                a,b=side(p),side(v)
                if (a<0)!=(b<0):
                    t=a/(a-b)
                    cut.append(tuple(x+(y-x)*t for x,y in zip(p,v)))
                if b>=0:
                    cut.append(v)
            poly=cut
        if len(poly)>2:
            panel(f,poly,color,bone,offset,.002,0)


def slot(f,x,y,w,h,bone,top=0,n=4):
    panel(f,rect(x,y,w,h),SHADE,bone,top+.004,.014,.003)
    panel(f,rect(x,y,w*.8,h*.88),INK,bone,top+.007,.009,.002,'rubber')
    for i in range(n):
        panel(f,rect(x,y+((i+.5)/n-.5)*h*.81,w*.68,.46*h*.8/n),
              GUN,bone,top+.011,.005,.0014,'steel')


def pin(f,x,y,bone=BONE,top=0,size=.009):
    for r,start,stop,c in [(size,-.006,.003,INK),(size*.65,.002,.004,STEEL),(size*.32,.003,.005,INK)]:
        rod(f(x,y,top+start),f(x,y,top+stop),r,r,c,bone,segments=8,bevel=0)


def core():
    loft([(.995,.2,.142,0,0),(1.08,.204,.153,0,0),(1.195,.203,.154,0,0),
          (1.31,.236,.174,0,0),(1.44,.29,.192,0,-.005),(1.536,.293,.16,0,-.01),
          (1.615,.225,.122,0,-.022),(1.65,.122,.109,0,-.018)],RUBBER)
    loft([(1.56,.115,.11,0,-.01),(1.67,.104,.102,0,-.015),
          (1.79,.092,.089,0,-.01)],INK)
    for y in (1.627,1.651,1.675,1.699):
        band((0,y,-.012),Y,.112,.11,.016,LINER,BONE,'rubber',bevel=.002)
    for s in (-1,1):
        # The lower suit is a stretch layer beneath separate abdominal plates.
        f=plane((0,0,.08),(s,0,-.24),(0,1,.09))
        panel(f,[(.08,1.06),(.069,1.162),(.16,1.237),(.193,1.211),(.189,1.117),
                 (.157,1.063)],LINER,top=.011,thick=.042,b=.008,mat='rubber')
        panel(f,[(.096,1.081),(.089,1.15),(.148,1.201),(.154,1.12),(.137,1.085)],
              GUN,top=.017,thick=.012,b=.003,mat='steel')
    # Central compression fabric and two subtle slash marks.
    f=plane((0,1.07,.171),up=(0,1,.16))
    panel(f,[(-.103,0),(-.089,.094),(-.145,.17),(-.147,.214),(.147,.214),(.145,.17),(.089,.094),(.103,0)],
          LINER,thick=.035,b=.007,mat='rubber')
    markings(f,[(-.082,.01),(-.082,.15),(.082,.15),(.082,.01)],shift=-.092,slant=.92,color='#3e404d')


def breastplate():
    # Central clasp and articulated abdomen.
    center=plane((0,0,.212))
    badge(center,[(-.087,1.36),(-.083,1.442),(0,1.516),(.083,1.442),(.087,1.36),
                  (.057,1.296),(-.057,1.296)],c=GUN)
    for i in range(3):
        w=.128-i*.018
        y=1.296-i*.044
        badge(center,[(-w,y+.05),(w,y+.05),(w-.019,y+.002),(.048,y-.018),
                      (-.048,y-.018),(-w+.019,y+.002)],top=.013-i*.008,c=GREEN if i!=1 else OLIVE,b=.004)
    panel(center,[(-.025,1.362),(.025,1.362),(.046,1.286),(.031,1.264),
                  (-.031,1.264),(-.046,1.286)],LIGHT,top=.031,thick=.037)
    for s in (-1,1):
        # Fixed, sloped pectoral plates with the two pale diagonal bars in the art.
        f=plane((0,1.438,.256),(s,0,-.235),(0,1,-.405))
        crest=[(.012,-.003),(.049,.044),(.077,.121),(.145,.189),
               (.247,.162),(.278,.069),(.267,-.007),(.129,-.023),(.053,-.018)]
        badge(f,crest,c=OLIVE,depth=.079,b=.008)
        markings(f,crest,shift=.093,slant=.49,offset=.0015)
        skirt=plane((0,1.438,.256),(s,0,-.235),(0,1,.37))
        lower=[(.013,-.005),(.053,-.019),(.129,-.024),(.268,-.009),(.259,-.066),
               (.226,-.099),(.145,-.091),(.071,-.058)]
        badge(skirt,lower,c=GREEN,depth=.073,b=.006)
        markings(skirt,lower,shift=.093,slant=.49,offset=.0015,color='#869457')
        panel(skirt,[(.149,-.072),(.249,-.047),(.226,-.09),(.154,-.09)],
              SHADE,top=.006,thick=.018,b=.003)
        # Wing plates tuck under the chest lip.
        side=plane((0,1.34,.233),(s,0,-.226),(0,1,.095))
        badge(side,[(.019,.046),(.14,.027),(.251,.007),(.238,-.071),
                    (.221,-.105),(.171,-.065),(.095,-.041),(.038,-.035)],
              c=OLIVE,depth=.071)
        for x,y in [(.177,-.051),(.102,-.04)]:
            panel(side,rect(x,y,.035,.036),INK,top=.017,thick=.03,b=.004)
            panel(side,rect(x,y,.029,.021),GUN,top=.023,thick=.011,b=.003,mat='steel')
        # Deep shoulder webbing, raised returns and two metal buckle slots.
        p=plane((s*.197,1.59,.165),(s,-.21,-.15),(.19*s,1,-.66))
        strap=[(-.061,-.041),(-.056,.086),(-.041,.1),(.042,.097),
               (.061,.081),(.058,-.054),(.04,-.068),(-.029,-.065)]
        badge(p,strap,c=SHADE,b=.006,depth=.085)
        panel(p,rect(0,.05,.101,.083),OLIVE,top=.008,thick=.024,b=.006)
        panel(p,rect(0,.052,.078,.058),INK,top=.012,thick=.014,b=.003)
        for h in (.038,.064,-.029):
            panel(p,rect(0,h,.072,.02 if h>0 else .04),GUN,top=.017,thick=.012,b=.003,mat='steel')
        for x in (-.024,.024):
            pin(p,x,-.028,top=.017,size=.005)
        bar((s*.21,1.613,-.006),(.065,.046,.142),SHADE,BONE,'armor',bevel=.015,rot=(0,0,-s*.15))
        # Collar sweeps down around the armored throat.
        frame=plane((0,1.495,.214),(s,0,-.235),(0,1,-.55))
        badge(frame,[(.018,-.008),(.055,.003),(.126,.122),(.127,.178),
                     (.093,.168),(.064,.089),(.012,.06)],c=GUN,depth=.079)
        panel(frame,[(.056,.063),(.122,.101),(.116,.064),(.048,.027)],STEEL,top=.004,thick=.012,b=.003)
    badge(plane((0,1.492,.229),up=(0,1,-.26)),
          [(-.04,.05),(.04,.05),(.051,.01),(0,-.04),(-.051,.01)],c=LIGHT,b=.006)


def back():
    rear = plane((0,1.4,-.234), (1,0,0), (0,1,.06), (0,0,-1))
    badge(rear, [(-.075,.214),(.075,.214),(.078,.042),(.062,-.023),
                 (.038,-.08),(-.038,-.08),(-.062,-.023),(-.078,.042)],c=GREEN,depth=.095)
    panel(rear,rect(0,.116,.124,.123),OLIVE,top=.012,thick=.031,b=.007)
    panel(rear,rect(0,.208,.071,.065),GUN,top=.014,thick=.052,b=.006)
    panel(rear,rect(0,.19,.047,.023),LIGHT,top=.018,thick=.021,b=.003)
    # The small dark leaf mark is modelled in the enamel.
    for s in (-1,1):
        leaf=lambda pts: panel(rear,[(s*x,.115+y) for x,y in pts],INK,top=.0136,thick=.003,b=0)
        leaf([(.002,.019),(.026,.027),(.016,.008),(.002,-.002)])
        leaf([(.007,-.004),(.032,.019),(.029,-.007),(.006,-.024)])
        leaf([(.002,-.009),(.012,-.024),(.002,-.034)])
    slot(rear,0,.012,.082,.077,BONE,.004,4)
    for i in range(5):
        y=1.32-i*.048
        bar((0,y,-.147-.06*(y-1.1)),(.037,.023,.052),GUN,BONE,bevel=.005)
    for s in (-1,1):
        p=plane((0,1.45,-.245),(s,0,.25),(0,1,.03),(0,0,-1))
        badge(p,[(.057,.149),(.083,.217),(.206,.199),(.262,.127),(.272,-.115),
                 (.227,-.184),(.154,-.143),(.068,-.038)],c=GREEN,depth=.099)
        panel(p,[(.073,.009),(.144,-.049),(.23,-.13),(.215,-.167),(.078,-.053)],
              OLIVE,top=.009,thick=.036,b=.006)
        for x in (.105,.15,.19):
            line([p(x,-x+.077,.011),p(x+.021,-x+.026,.01)],.0021,SHADE)
        v=plane((s*.195,1.508,-.229),(s,-.137,.19),(.145*s,1,.13),(0,0,-1))
        badge(v,[(-.068,-.096),(.065,-.096),(.072,.123),(.049,.175),(-.047,.175),
                 (-.068,.143)],c=OLIVE,top=.015,depth=.104,b=.01)
        panel(v,rect(0,.117,.093,.072),LIGHT,top=.022,thick=.042,b=.006)
        panel(v,rect(0,.116,.073,.032),GREEN,top=.023,thick=.011,b=.002)
        slot(v,0,.002,.096,.15,BONE,.022,6)
        f=plane((0,1.175,-.175),(s,0,.225),(0,1,-.13),(0,0,-1))
        for k in range(3):
            h=.078-.059*k
            panel(f,[(.049,h+.034),(.159,h+.104),(.195,h+.079),(.09,h),(.045,h)],
                  LINER,top=.015,thick=.03,b=.004,mat='rubber')


def belt():
    bone='hips'
    loft([(.814,.144,.105,0,-.02),(.887,.219,.132,0,0),(.985,.222,.156,0,0),
          (1.089,.194,.14,0,0)],RUBBER,bone)
    loft([(.965,.219,.155,0,0),(.985,.24,.17,0,0),(1.047,.236,.171,0,0),
          (1.067,.213,.159,0,0)],INK,bone,'rubber',p=.7)
    for k in range(14):
        a=k*math.tau/14
        x,z=math.sin(a),math.cos(a)
        f=plane((x*.246,1.018,z*.182),(z,0,-x*.74),Y,(x,0,z))
        w=.105
        panel(f,rect(0,0,w,.081),OLIVE if k%3 else GREEN,bone,.006,.047,.007)
        if k in (1,6,8,13):
            panel(f,rect(0,.025,.041,.043),GUN,bone,.012,.029,.004,'steel')
        if k in (3,4,10,11):
            slot(f,0,.0,.063,.06,bone,.006,3)
    for s in (1,-1):
        f=plane((0,1,.207*s),(s,0,0),(0,1,.14*s),(0,0,s))
        badge(f,[(-.066,.063),(.066,.063),(.079,.014),(.051,-.049),
                 (.034,-.122),(-.034,-.122),(-.051,-.049),(-.079,.014)],bone,OLIVE,depth=.062)
        panel(f,rect(0,.004,.071,.066),SHADE,bone,.013,.03,.005)
        panel(f,[(-.029,.022),(.029,.022),(.024,-.018),(-.024,-.018)],
              LIGHT,bone,.019,.021,.003)


def sleeve(a,b,bone,rows,color=OLIVE,mat='armor',n=12,p=.84):
    # Rings follow the bent arm and leg axes in the bind pose.
    u,v,w=R.frame(b-a,(1,0,0))
    rings=[]
    for t,rx,rz in rows:
        mid=mix(a,b,t)
        curve=lambda q: math.copysign(abs(q)**p,q)
        rings.append([mid+u*(rx*curve(math.cos(j*math.tau/n)))+
                      v*(rz*curve(math.sin(j*math.tau/n))) for j in range(n)])
    K.solid(rings,[color],bone,mat,smooth=mat=='rubber')


def arm(key,j):
    s,sh,el,hand = j['sx'],j['sh'],j['el'],j['hand']
    upper,lower='arm'+key,'elbow'+key
    ball(sh,(.133,.119,.134),INK,upper,'rubber',segments=16,rings=10)
    rod(sh,el,.11,.077,RUBBER,upper,'rubber')
    ball(el,(.084,.085,.084),INK,lower,'rubber',segments=12,rings=9)
    rod(el,hand,.085,.061,LINER,lower,'rubber')
    for i in range(4):
        band(mix(el,hand,-.057+i*.06),hand-el,.096,.096,.015,LINER,lower,'rubber',segments=12,bevel=.0014)

    sleeve(sh,el,upper,[(.143,.115,.12),(.27,.129,.134),(.69,.106,.116),(.79,.091,.10)],GREEN)
    # Stepped pauldron and an inset shoulder badge, attached to the upper arm.
    f=plane((s*.357,1.535,.158),(s,-.26,-.36),(-.19*s,1,-.17))
    shoulder=[(-.084,.03),(-.07,.092),(.022,.121),(.091,.077),(.111,-.032),
              (.093,-.127),(.044,-.118),(-.051,-.038)]
    badge(f,shoulder,upper,OLIVE,depth=.113,b=.009)
    panel(f,[(-.056,.028),(-.034,.073),(.021,.083),(.062,.054),(.064,.006),(.022,-.048)],
          SHADE,upper,.009,.021,.005)
    panel(f,[(-.041,.027),(-.026,.055),(.018,.064),(.045,.045),(.044,.012),(.018,-.023)],
          LIGHT,upper,.013,.01,.004)
    line([f(-.048,-.003,.003),f(.037,-.078,.003),f(.087,-.108,.003)],.0025,INK,upper)
    outside=plane((.497*s,1.497,.014),(0,0,-s),(-.206*s,1,0),(s,0,0))
    badge(outside,[(-.087,.078),(-.054,.131),(.05,.13),(.12,.068),(.131,-.044),
                   (.051,-.114),(-.068,-.097),(-.122,-.037)],upper,GREEN,depth=.09,b=.009)
    panel(outside,rect(0,.021,.098,.135),OLIVE,upper,.014,.04,.007)
    panel(outside,rect(0,.048,.071,.062),LIGHT,upper,.019,.015,.006)
    slot(outside,0,-.055,.067,.069,upper,.016,3)
    cap=plane((s*.357,1.544,-.143),(s,-.25,.37),(-.16*s,1,.19),(0,0,-1))
    badge(cap,shoulder,upper,OLIVE,depth=.112,b=.008)
    panel(cap,shrink(shoulder,.71),GREEN,upper,.009,.018,.004)
    front=plane((s*.388,1.354,.122),(s,-.295,-.14),(-.31*s,1,.124))
    badge(front,[(-.094,.078),(-.06,.114),(.061,.077),(.089,-.056),
                 (.056,-.07),(-.058,-.07)],upper,GREEN,b=.005)
    line([front(.03,.074,.002),front(.04,-.053,.002)],.0026,SHADE,upper)
    band(mix(sh,el,.823),el-sh,.091,.089,.027,GUN,upper,'steel',segments=12,bevel=.003)

    # Armored cuff, recess on the outer side and the top latch.
    sleeve(el,hand,lower,[(.16,.082,.087),(.24,.105,.105),(.43,.112,.107),
                          (.78,.087,.086),(.90,.084,.079)],OLIVE)
    f=plane((s*.464,1.09,.125),(s,-.21,-.115),(-s*.23,1,.043))
    outline=[(-.094,.056),(-.056,.13),(-.054,.075),(.034,.065),(.073,.112),
             (.098,.065),(.074,-.096),(.051,-.118),(-.056,-.121),(-.078,-.046)]
    badge(f,outline,lower,OLIVE,b=.006,depth=.069)
    panel(f,[(-.071,.055),(.008,.024),(.039,-.1),(-.045,-.107)],LIGHT,lower,.006,.014,.004)
    panel(f,rect(-.013,-.085,.049,.022),GREEN,lower,.01,.011,.002)
    pin(f,.052,.023,lower,size=.009)
    outside=plane((s*.581,1.09,.006),(0,0,-s),(-.159*s,1,0),(s,0,0))
    badge(outside,[(-.077,.078),(-.052,.12),(.061,.108),(.094,.043),
                   (.058,-.113),(-.058,-.113)],lower,GREEN,depth=.054)
    slot(outside,0,-.042,.072,.104,lower,n=5)
    backarm=plane((s*.466,1.09,-.113),(s,-.22,.13),(-s*.235,1,.01),(0,0,-1))
    badge(backarm,[(-.081,.068),(-.051,.101),(.064,.106),(.089,.048),(.043,-.097),(-.051,-.099)],
          lower,GREEN,depth=.058,b=.005)
    panel(backarm,[(-.047,.073),(-.038,.095),(.041,.087),(.045,.007),(-.035,-.032)],OLIVE,lower,.006,.011,.003)
    line([backarm(-.059,-.004,.003),backarm(-.034,-.051,.003),backarm(.046,-.008,.003)],.0025,SHADE,lower)
    band(mix(el,hand,.931),hand-el,.093,.086,.035,INK,lower,'rubber',segments=14)
    # Closed glove follows the socket used by melee and ranged weapons.
    palm=hand+V((s*.011,-.059,.013))
    ball(palm,(.082,.09,.095),RUBBER,lower,'rubber',boxy=.78,segments=13,rings=9)
    for i in range(4):
        z=.069-i*.043
        p=palm+V((s*.013,-.056,z))
        path=[p+V((s*.045,.053,0)),p,p+V((-s*.047,.005,0)),p+V((-s*.074,.041,0))]
        K.sweep(path,[.025,.025,.023,.016],LINER,lower,'rubber',segments=7)
        bar(p+V((s*.025,.019,0)),(.025,.028,.018),GUN,lower,bevel=.006,rot=(0,0,-s*.55))
    ball(palm+V((-s*.067,.004,.055)),(.037,.065,.039),LINER,lower,'rubber',
         rot=(.6,0,s*.24),segments=12,rings=8)
    handplate=plane(palm+V((s*.093,0,0)),(0,0,-s),Y,(s,0,0))
    badge(handplate,[(-.058,.066),(.056,.066),(.076,-.024),(.032,-.057),(-.055,-.052)],
          lower,OLIVE,depth=.038)
    panel(handplate,rect(0,.004,.056,.058),GREEN,lower,.008,.023,.005)


def leg(key,j):
    s,hip,knee,ankle = j['sx'],j['hip'],j['knee'],j['ankle']
    thigh,shin = 'leg'+key,'knee'+key
    sleeve(hip,knee,thigh,[(-.12,.104,.089),(.04,.113,.117),(.38,.127,.12),
                           (.68,.119,.111),(1,.089,.086)],RUBBER,'rubber',16)
    sleeve(knee,ankle,shin,[(0,.099,.104),(.31,.125,.115),(.88,.079,.081),
                            (1.03,.085,.079)],LINER,'rubber',16)
    ball(knee,(.102,.101,.106),INK,shin,'rubber',segments=16,rings=8)
    for t in (.36,.6,.79):
        size=.134 if t<.7 else .116
        band(mix(hip,knee,t),knee-hip,size,size,.026,LINER,thigh,'rubber',bevel=.003)
    # Two shells meet on a dark flexible channel down the inside of the thigh.
    f=plane((s*.16,.778,.157),(s,0,-.21),(-s*.052,1,.045))
    outline=[(-.088,.104),(.034,.206),(.098,.15),(.12,.05),
             (.109,-.113),(.056,-.166),(-.019,-.164),(-.066,-.125),(-.042,-.043)]
    badge(f,outline,thigh,OLIVE,depth=.085,b=.008)
    markings(f,outline,thigh,-.005,.47)
    panel(f,[(-.042,-.089),(.025,-.082),(.036,-.123),(-.017,-.151),(-.045,-.128)],
          GREEN,thigh,.009,.022,.005)
    panel(f,rect(-.002,-.111,.048,.014),SHADE,thigh,.013,.009,.002)
    out=plane((s*.295,.794,0),(0,0,-s),(-.026*s,1,0),(s,0,0))
    badge(out,[(-.124,.081),(-.057,.177),(.063,.143),(.136,.024),(.1,-.112),
               (.013,-.145),(-.072,-.118)],thigh,GREEN,depth=.062,b=.007)
    pin(out,0,.096,thigh)
    panel(out,[(-.092,.06),(-.04,.147),(.045,.119),(.089,.028),(.015,-.07),(-.048,-.055)],
          OLIVE,thigh,.008,.016,.004)
    panel(out,rect(0,.008,.062,.027),GREEN,thigh,.013,.012,.003)
    line([out(-.062,.001,.012),out(-.04,-.032,.012),out(.003,-.045,.012)],.0026,SHADE,thigh)
    g=plane((s*.157,.782,-.158),(s,0,.25),(-.05*s,1,-.026),(0,0,-1))
    rear_shape=[(-.06,.046),(.023,.185),(.118,.114),(.108,-.078),(.079,-.122),(-.016,-.091)]
    badge(g,rear_shape,thigh,GREEN,b=.007,depth=.08)
    markings(g,rear_shape,thigh,.022,.41,color='#849056')
    # Knee floating shell, side hinge and flexible rear bellows.
    for i in range(5):
        band((knee.x,.505+i*.017,.012),Y,.116,.117,.012,GUN,shin,'rubber',segments=14,bevel=.002)
    out=V((s,0,0))
    for r,off,c in [(.069,.099,INK),(.054,.114,GUN),(.037,.126,LINER),(.016,.132,STEEL)]:
        band(knee+out*off,out,r,r,.02,c,shin,segments=12,bevel=.003)
    joint=plane((s*.16,.55,.157),(s,0,0),Y)
    badge(joint,[(-.089,.005),(-.06,.089),(.056,.091),(.09,.031),(.037,-.085),
                 (-.036,-.087)],shin,GREEN,b=.008,depth=.091)
    panel(joint,[(-.051,.037),(.051,.037),(.037,-.053),(-.036,-.051)],LIGHT,shin,.014,.035,.007)
    panel(joint,rect(0,-.022,.058,.018),SHADE,shin,.017,.011,.002)
    # Notched shin and wrap-around calf fairing.
    sleeve(knee,ankle,shin,[(.19,.109,.118),(.30,.133,.139),(.52,.129,.119),
                           (.875,.097,.095),(.902,.091,.091)],GREEN)
    shinF=plane((s*.172,.321,.162),(s,0,-.104),(-.038*s,1,.156))
    shinshape=[(-.115,.079),(-.082,.17),(-.04,.11),(.051,.11),(.095,.17),
               (.133,.069),(.093,-.128),(.045,-.163),(-.056,-.148)]
    badge(shinF,shinshape,shin,OLIVE,b=.007,depth=.06)
    markings(shinF,shinshape,shin,-.044,.58)
    panel(shinF,rect(0,-.113,.088,.044),GREEN,shin,.007,.024,.005)
    panel(shinF,rect(0,-.111,.061,.022),LIGHT,shin,.011,.016,.003)
    for side in (-1,1):
        h=plane((s*.16,.325,-.156),(s,0,.094),(0,1,-.218),(0,0,-1))
        if side<0:
            badge(h,[(-.096,.13),(.067,.153),(.116,.063),(.097,-.106),
                     (-.086,-.133),(-.124,.025)],shin,OLIVE,b=.009,depth=.071)
            line([h(-.101,.065,.003),h(.026,.041,.003),h(.101,.079,.003)],.0025,SHADE,shin)
        else:
            h=plane((s*.308,.32,0),(0,0,-s),(.23*s,1,0),(s,0,0))
            badge(h,[(-.127,.062),(-.016,.151),(.096,.101),(.133,-.006),(.069,-.107),
                      (-.047,-.11)],shin,OLIVE,depth=.064,b=.007)
            line([h(-.083,.072,.003),h(-.029,.006,.003),h(.059,-.052,.003)],.003,SHADE,shin)
    foot=ankle.x
    def shoe(rows,c,mat='armor'):
        loft([(h,w,d,foot+s*.095*z,z) for h,w,d,z in rows],c,shin,mat,.62,16,False)
    shoe([(.003,.134,.201,.069),(.016,.147,.212,.069),(.049,.147,.218,.073),
          (.074,.141,.213,.073)],INK,'rubber')
    shoe([(.053,.143,.208,.071),(.069,.142,.21,.071),(.113,.135,.198,.055),
          (.179,.107,.12,.01),(.23,.091,.109,0)],GUN,'rubber')
    shoe([(.047,.138,.1,.197),(.069,.146,.102,.196),(.123,.133,.093,.186),
          (.152,.106,.073,.17)],OLIVE)
    shoe([(.05,.134,.082,-.083),(.13,.125,.081,-.079),(.18,.108,.077,-.059)],GREEN)
    # A three-piece toe cap over the flexible shoe, with staggered heel treads.
    toe=plane((foot+s*.02,.082,.308),(1,0,0),(0,1,-.23))
    for jx in (-1,0,1):
        x=jx*.081
        profile=[(x-.039,-.041),(x+.039,-.041),(x+.039,.018),
                 (x+.027,.046),(x-.022,.046),(x-.039,.027)]
        panel(toe,profile,OLIVE if jx==0 else GREEN,shin,.012-abs(jx)*.011,.069,.005)
        if jx!=0: pin(toe,x,.019,shin,.001,.006)
        bar((foot+s*.02+x,.028,.283),(.033,.018,.028),RUBBER,shin,bevel=.004)
    cap=plane((foot+s*.02,.168,.205),(1,0,0),(0,.39,-1),(0,1,0))
    panel(cap,[(-.116,-.059),(-.082,-.085),(.078,-.085),(.114,-.062),
               (.107,.046),(-.104,.046)],OLIVE,shin,0,.039,.007)
    line([cap(-.078,-.082,.001),cap(-.055,-.048,.001),cap(.059,-.048,.001),
          cap(.079,-.083,.001)],.0023,SHADE,shin)
    for side in (-1,1):
        bar((foot+side*.126,.098,.074),(.016,.036,.061),SHADE,shin,bevel=.008)
    bar((foot,.116,-.16),(.066,.022,.007),SHADE,shin,bevel=.003)
    bar((foot,.171,.121),(.113,.029,.048),GREEN,shin,'armor',bevel=.012,rot=(.46,0,0))
    bar((foot+s*.126,.156,.017),(.026,.052,.052),INK,shin,bevel=.011)
    band((foot+s*.155,.156,.014),out,.042,.04,.022,OLIVE,shin,segments=8,bevel=.004)


def studio(scene):
    from mathutils import Vector
    root=Vector((0,0,.88))
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=3
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Slate')
    scene.world.color=(.15,.16,.18)
    scene.render.resolution_percentage=100
    scene.render.resolution_x=840
    scene.render.resolution_y=1060
    scene.render.image_settings.file_format='PNG'
    def lamp(name,pos,watts,size,rgb):
        data=bpy.data.lights.new(name,'AREA')
        data.energy=watts
        data.shape='DISK'
        data.size=size
        data.color=rgb
        obj=bpy.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        obj.location=pos
        obj.rotation_euler=(root-V(pos)).to_track_quat('-Z','Y').to_euler()
    lamp('Warm key',(-2.7,-3.6,4.4),345,3,(1,.955,.86))
    lamp('Fill',(2.3,-3,2.5),182,2.6,(.8,.88,1))
    lamp('Cool rim',(.3,2.4,3.1),419,2.2,(.91,.95,1))
    cam=bpy.data.objects.new('Armor review',bpy.data.cameras.new('Orthographic'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=1.992
    def aim(yaw,pitch):
        a,p=math.radians(yaw),math.radians(pitch)
        delta=V((math.sin(a)*math.cos(p),-math.cos(a)*math.cos(p), math.sin(p)))*5
        cam.location=root+delta
        cam.rotation_euler=(-delta).to_track_quat('-Z','Y').to_euler()
    aim(27,7)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_distance=2.6
            space.region_3d.view_location=root
            space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            space.region_3d.view_perspective='ORTHO'
            space.overlay.show_overlays=False
            space.shading.type='MATERIAL'
    return aim


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='Olive Ranger Plate | 52'
    R.GAME_LIFT=1.14
    rig=R.armature('RangerRig',1)
    rig['covers']='suit'
    rig['bare']=True
    rig.show_in_front=False
    pieces=[]
    def group(name):
        pieces.append(R.assemble(name,R.take(),rig))
    core()
    group('01 | Compression layer')
    breastplate()
    group('02 | Split breastplate')
    back()
    group('03 | Spinal vents')
    belt()
    group('04 | Belt')
    for key,j in JOINTS.items():
        arm(key,j)
        group('05 | Arm '+key)
        leg(key,j)
        group('06 | Leg '+key)
    bpy.context.view_layer.update()
    # Export one skinned mesh with a small shared material set. Retain all
    # independent assemblies and their weights in the editable master.
    bpy.ops.object.select_all(action='DESELECT')
    copies=[]
    for obj in pieces:
        o=obj.copy()
        o.data=obj.data.copy()
        scene.collection.objects.link(o)
        o.select_set(True)
        copies.append(o)
    bpy.context.view_layer.objects.active=copies[0]
    bpy.ops.object.join()
    suit=copies[0]
    suit.name='Ranger armor'
    rig.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(HERE/'cloth-52.glb'),export_format='GLB',use_selection=True,
                              use_active_scene=True,export_extras=True,export_animations=False)
    bpy.data.objects.remove(suit,do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    aim=studio(scene)
    scene.render.filepath='//ranger.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'cloth-52.blend'),compress=True)
    if '--quick' in sys.argv:
        scene.cycles.samples=4
        scene.render.resolution_percentage=60
    for name,yaw,pitch in [('front',0,0),('rear',180,0),('profile',90,0),('ranger',27,7)]:
        aim(yaw,pitch)
        scene.render.filepath=str(HERE/(name+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__' and bpy.app.background and not bpy.data.filepath:
    build()
