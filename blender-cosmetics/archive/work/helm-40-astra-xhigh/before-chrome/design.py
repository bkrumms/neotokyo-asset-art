"""Gilded skull. Sheet front 221/335, profile 310/342.
 y      half X    +z    -z
.582     .102    .117  .179    segmented cranium
.39      .214    .282  .251    recessed ruby optics beneath sharp brows
.278     .225    .321  .199    projecting malar arches and hollow nose
.144     .127    .292  open    individually cut top and lower teeth
.028     .082    .235  open    suspended jaw with two hinge axles
"""
from mathutils import Vector as V
from math import cos,sin,pi
COVERS='head'
yellow='#c6a234'
light='#fae175'
tarnish='#936029'
copper='#a77136'
dark='#302118'
black='#151417'
steel='#506075'

def model(K,A,shell,part,w):
    # Pinch the occipital plates behind the jaw hinge and arch over the orbits.
    crown=[]
    for y,x,z,r in [(.216,.149,.033,.182),(.266,.196,.113,.226),(.356,.219,.149,.25),
                    (.426,.217,.193,.246),(.502,.201,.212,.209),(.562,.146,.158,.167),
                    (.592,.098,.111,.122),(.606,.036,.041,.063)]:
        crown.append([(x*sin(i*pi/14),y,(z if i<8 or i>20 else r)*cos(i*pi/14)-.01) for i in range(28)])
    K.solid(crown,[yellow],mat='gold',smooth=True)
    K.sweep([r[0] for r in crown[4:]]+[r[14] for r in reversed(crown)],.004,dark,segments=6)
    for i in [4,10,18,24]:
        K.sweep([r[i] for r in crown[2:]],.0035,dark,segments=6)
    for i in [1,3]:
        K.sweep(crown[i][7:22],.004,dark,segments=6)
    K.bar((0,.369,-.259),(.017,.039,.01),black,bevel=.004)
    # Three stepped rings on the occipital bearing seat the neck joint without
    # closing the two apertures between the molars and mandibular levers.
    A.loft([(.034,.095,.092,0,-.003),(.051,.104,.102,0,-.003),
            (.131,.109,.112,0,-.012),(.202,.119,.132,0,-.028),(.236,.129,.139,0,-.033)],
           '#252231','','rubber',p=.78,n=16)
    for y,r,d,c in [(.055,.111,.113,tarnish),(.104,.115,.122,steel),(.16,.121,.135,copper),
                    (.194,.132,.148,tarnish)]:
        A.loft([(y-.011,r-.004,d-.005,0,-.011),(y-.006,r,d,0,-.011),
                (y+.009,r,d,0,-.011),(y+.013,r-.006,d-.004,0,-.011)],c,'','steel',p=.8,n=16)
    for s in [-1,1]:
        K.rod((s*.093,.071,-.063),(s*.113,.231,-.109),.021,.026,tarnish,segments=8,bevel=.003)
    A.panel(A.plane((0,0,-.153),out=(0,0,-1)),[(-.054,.229),(.054,.229),(.051,.174),(.03,.161),
            (-.032,.161),(-.051,.174)],dark,top=.017,thick=.039,b=.004,mat='steel')
    K.rod((-.041,.194,-.169),(.041,.194,-.169),.021,.021,steel,segments=10)
    part('Segmented antique gold cranium')
    for s in (-1,1):
        def face(x,y,d):
            return V((s*x,y,d-.27*x-1.5*x*x))
        def cast(poly,z,h,c=yellow,b=.007):
            A.panel(face,poly,c,top=z,thick=h,b=b,mat='gold',edge=light if c==yellow else None)
        socket=[(.024,.421),(.099,.454),(.18,.444),(.204,.376),(.191,.31),(.144,.288),(.061,.3),(.025,.326)]
        cast(socket,.275,.151,black,.012)
        # Rubies recessed into individual dark cups. Small saturated pupils.
        axis=V((s*.235,0,1)).normalized()
        p=face(.112,.369,.272)
        for h,r,c,m in [(.003,.064,'#47121b','steel'),(.013,.044,'#981321','glass'),
                        (.021,.027,'#fd2922','glass'),(.027,.012,'#ffdcb0','glass')]:
            K.rod(p-.024*axis,p+h*axis,r*1.13,r,c,segments=14,bevel=.004,mat=m)
        K.torus(p,axis,.064,.007,'#240f11',count=16,segments=6)
        cast([(.001,.414),(.004,.491),(.062,.523),(.162,.501),(.191,.467),(.207,.399),
              (.176,.424),(.129,.437),(.058,.423),(.034,.399)],.316,.196,yellow,.012)
        K.sweep([face(x,y,.317) for x,y in [(.005,.462),(.03,.462),(.057,.495),(.109,.483),(.165,.471)]],
                .004,dark,segments=6)
        cast([(.021,.322),(.059,.304),(.139,.294),(.177,.317),(.195,.364),(.226,.29),
              (.204,.245),(.156,.257),(.128,.227),(.104,.255),(.061,.236)],.293,.13)
        # The lower return of the malar arch bridges an open temporal fossa.
        K.sweep([face(.185,.276,.276),(s*.217,.271,.066),(s*.208,.279,-.011),(s*.186,.263,-.092)],
                [.04,.024,.033,.048],yellow,mat='gold',segments=9)
        side=A.plane((s*.196,0,0),across=(0,0,1),out=(s,0,0))
        socket=[(-.148,.394),(-.044,.495),(.055,.5),(.11,.415),(.061,.33),(-.073,.323)]
        A.panel(side,socket,tarnish,top=.019,thick=.063,b=.007,mat='gold')
        A.panel(side,A.shrink(socket,.86),dark,top=.026,thick=.036,b=.004,mat='rubber')
        A.panel(side,A.shrink(socket,.66),copper,top=.029,thick=.032,b=.006,mat='gold')
        part(('L' if s>0 else 'R')+' ruby orbital housing, brow and zygomatic arch')
        # The upper ramus pivots above a narrow lever, clearing the tooth rows.
        stations=[(.248,.181,-.006,.028,.042),(.16,.174,.045,.022,.057),
                  (.101,.161,.075,.029,.067),(.068,.133,.148,.031,.078),(.043,.082,.20,.036,.056)]
        K.solid([[(s*(x+u*r),y,z+v*d) for u,v in [(-1,-.5),(-1,.62),(-.54,1),(.64,1),(1,.53),(1,-.63),(.54,-1),(-.5,-1)]]
                 for y,x,z,r,d in stations],[copper,tarnish,yellow,yellow,copper,tarnish,copper,copper],mat='gold')
        for h,r,c in [(.22,.039,black),(.228,.026,steel),(.23,.012,dark)]:
            K.rod((s*.151,.243,.003),(s*h,.243,.003),r,r,c,segments=10)
        K.sweep([(s*.118,.251,.183),(s*.109,.159,.183),(s*.103,.071,.217)],.01,steel,segments=7)
        K.rod((s*.061,.067,.208),(s*.121,.067,.208),.018,.018,dark,segments=10)
        part(('L' if s>0 else 'R')+' pivot, lower link and damper')
    # Rigid dental arches keep the open bite and gum line visible in profile.
    A.loft([(.176,.13,.071,0,.201),(.218,.12,.065,0,.198),
            (.261,.106,.063,0,.201),(.305,.061,.071,0,.223),(.41,.039,.068,0,.214)],
           yellow,'','gold',p=.73,n=16,smooth=False)
    A.loft([(-.006,.059,.048,0,.195),(.015,.09,.073,0,.188),(.069,.103,.054,0,.204),
            (.105,.121,.071,0,.196)],yellow,'','gold',p=.67,n=16,smooth=False)
    f=A.plane((0,0,0))
    A.panel(f,[(-.059,.062),(.059,.062),(.064,.008),(.043,-.008),(-.042,-.008),(-.067,.009)],
            copper,top=.263,thick=.065,b=.009,mat='gold')
    for y,n,r in [(.167,12,.12),(.115,12,.114)]:
        for i in range(n):
            a=(i+.5-n/2)*.232
            point=V((r*sin(a),y,.189+(r-.022)*cos(a)))
            tooth=A.plane(point,across=(cos(a),0,-sin(a)),out=(sin(a),0,cos(a)))
            w=.014-.002*abs(sin(a))
            A.panel(tooth,[(-w,.018),(w,.018),(w,-.012),(.008,-.019),(-.009,-.019),(-w,-.012)],
                    '#b67836',top=.006,thick=.035,b=.004,mat='gold',edge='#da9c4e')
    part('Twin brass dental arches and chin cap')
    nostril=[(-.01,.338),(-.057,.258),(-.049,.236),(-.025,.234),(0,.249),(.024,.234),(.051,.236),(.058,.259),(.011,.338)]
    A.panel(f,nostril,black,top=.304,thick=.102,b=.004,mat='rubber')
    shell([[(x,y,d) for x,y in poly] for d,poly in [(.263,A.shrink(nostril,1.38)),(.315,A.shrink(nostril,1.18)),(.321,nostril),(.298,nostril)]],
          yellow,(0,0,-.009),mat='gold',smooth=False)
    K.sweep([(.0,.238,.31),(.0,.261,.304),(.0,.312,.302)],[.009,.006,.002],tarnish,segments=6)
    part('Hollow nose bridge')
