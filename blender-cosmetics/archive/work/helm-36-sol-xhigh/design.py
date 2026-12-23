"""Bionic Jaw. Preserve the open brow, green sensor and separate blue lower jaw.

The 79 by 84 px icon shows a forehead and nose, purple-gray side hardware,
and one green optical gate. The sheet front is about 255 by 271 px with a
black enclosed visor. Its layered nape and mechanical ears inform the
hardware here, with the source's upper face left visible.
Y / half-width / fore / aft:
    .108 / .242 / .281 / -.217   articulated blue jaw and nape wraps
    .263 / .288 / .255 / -.267   bulky side pods and single green sensor
    .459 / .213 / .178 / -.217   open forehead and blue mounting crest
"""
import math

COVERS='hair'
ALLOY='Bionic blue-gray alloy'
RUBBER='Bionic molded elastomer'
OPTIC='Bionic green lens'
INK='#191e2a'
GUN='#404e66'
BLUE='#536c9a'
PALE='#8293b6'
STEEL='#8596a5'
COPPER='#7f4f44'


def back(a,t,d=0):
    p=(1.44+.51*max(0,-math.cos(a)))*t
    return ((.249+d)*math.sin(p)*math.sin(a),
            .287+(.269+d)*math.cos(p),
            -.015+(.259+d)*math.sin(p)*math.cos(a))


def face(x,y,d=0):
    return (x,y,.274-.113*(x/.239)**2-.015*((y-.17)/.16)**2+d)


def foundation(K,A,shell,part):
    angles=[math.radians(74+i*212/59) for i in range(60)]
    shell([[back(a,t) for a in angles] for t in [j/22 for j in range(22,2,-1)]],
          GUN,lambda p:(-.058*p[0],-.047*(p[1]-.287),-.059*(p[2]+.015)),mat=ALLOY)
    for offset,d in ((.18,.006),(.58,.008),(.90,.005)):
        q=[back(a,offset,d) for a in angles]
        K.sweep(q,.0037,INK,mat=ALLOY,segments=7)
    for y,h,r in ((.172,.054,.220),(.229,.046,.251),(.279,.051,.263)):
        q=[math.radians(101+i*158/44) for i in range(45)]
        shell([[((r+d)*math.sin(a),y+dv,
                  -.016+(.256+d-.056*max(0,(.245-y)/.17))*math.cos(a)) for a in q]
               for dv,d in ((-h/2,0),(-h*.35,.012),(h*.31,.012),(h/2,0))],
              GUN,lambda p:(-.046*p[0],0,-.048*(p[2]+.016)),mat=ALLOY)
    # Brow arches stop at the lateral mounts, keeping the center of the face visible.
    arc=[-math.pi/2+i*math.pi/56 for i in range(57)]
    shell([[((.248+d)*math.sin(a),.277+(.259+d)*math.cos(a),-.057+z)
            for a in arc] for z,d in ((-.030,0),(-.023,.009),(.021,.009),(.028,0))],
          BLUE,lambda p:(-.061*p[0],-.051*(p[1]-.277),0),mat=ALLOY)
    for z in (-.019,.016):
        K.sweep([(.258*math.sin(a),.277+.268*math.cos(a),-.057+z) for a in arc],
                .0023,PALE,mat=ALLOY,segments=7)
    # The wearer sees past the stepped armor edge, across an open brow.
    stations=((.238,.480,1.040),(.266,.392,1.325),(.305,.315,1.455),
              (.421,.315,1.531),(.433,.375,1.548),(.544,.373,1.579),
              (.557,.465,1.589),(.665,.465,1.602),(.684,.547,1.597),
              (.776,.547,1.571),(.792,.612,1.558),(.858,.608,1.507),
              (.888,.673,1.424),(.907,.839,1.304))
    for scale,depth,color in ((1,.007,INK),(.971,.015,'#77728a'),(.912,.020,'#675873')):
        rows=[]
        for t,lo,hi in stations:
            row=[]
            for q in [j/15 for j in range(16)]:
                a=lo+(hi-lo)*q
                row.append(back(.95+(a-.95)*scale,.59+(t-.59)*scale,depth))
            rows.append(row)
        shell(rows,color,lambda p:(-.080*p[0],-.067*(p[1]-.287),-.077*(p[2]+.015)),mat=ALLOY)
    notch=[back(lo+.027,t,.022) for t,lo,_ in stations[2:-2]]
    K.sweep(notch,.0028,'#49465b',mat=ALLOY,segments=7)
    for a,t in ((.963,.319),(1.284,.771),(.889,.851)):
        K.rod(back(a,t,.012),back(a,t,.027),.008,.006,PALE,
              mat=ALLOY,segments=11,bevel=.0018,edge=STEEL)
    def bracket(z,y,d=0):
        return (.245-.041*(z/.232)**2+d,y,z)
    link=((.042,.403),(.042,.430),(.078,.447),(.108,.428),(.106,.389),
          (.077,.367),(.045,.375))
    A.panel(bracket,link,GUN,'',top=.008,thick=.056,b=.006,mat=ALLOY,edge=PALE)
    A.panel(bracket,A.shrink(link,.76),'#6c6379','',top=.014,
            thick=.018,b=.004,mat=ALLOY,edge=PALE)
    K.rod(bracket(.078,.402,.010),bracket(.078,.402,.020),.008,.006,
          STEEL,mat=ALLOY,segments=11,bevel=.002)
    f=A.plane((0,.235,-.270),(1,0,0),(0,1,0),(0,0,-1))
    A.panel(f,A.rect(0,0,.091,.076),INK,'',top=.012,thick=.025,b=.006,mat=ALLOY,edge=GUN)
    for y in (-.020,.001,.021):
        A.panel(f,A.rect(0,y,.061,.010),BLUE,'',top=.015,thick=.009,b=.002,mat=ALLOY,edge=PALE)
    part('Open crown brace and plated rear closure')


def ears(K,A,part):
    for s in (-1,1):
        f=lambda z,y,d:(s*(.245-.041*(z/.232)**2+d),y,z)
        upper=((.076,.282),(.074,.342),(.038,.391),(-.040,.393),
               (-.093,.348),(-.092,.263),(-.063,.225),(.019,.220),(.069,.244))
        A.panel(f,upper,INK,'',top=.014,thick=.054,b=.009,mat=ALLOY,edge=GUN)
        A.panel(f,A.shrink(upper,.866),GUN,'',top=.038,thick=.033,b=.007,mat=ALLOY,edge=PALE)
        A.panel(f,A.rect(.003,.303,.053,.112),BLUE,'',top=.047,thick=.017,b=.005,mat=ALLOY,edge=PALE)
        A.panel(f,A.rect(.003,.302,.023,.077),INK,'',top=.050,thick=.008,b=.003,mat=RUBBER)
        lower=((.096,.220),(.070,.258),(.020,.259),(-.030,.221),(-.032,.138),
               (.003,.090),(.069,.101),(.108,.135))
        A.panel(f,lower,INK,'',top=.010,thick=.044,b=.008,mat=ALLOY,edge=GUN)
        A.panel(f,A.shrink(lower,.84),BLUE,'',top=.026,thick=.027,b=.007,mat=ALLOY,edge=PALE)
        for y in (.133,.152,.172,.192,.210):
            A.panel(f,A.rect(.042,y,.064,.011),GUN,'',top=.031,thick=.011,
                    b=.002,mat=ALLOY,edge=STEEL)
        hinge=((.074,.234),(.136,.232),(.178,.200),(.180,.174),(.155,.139),
               (.093,.166),(.068,.195))
        A.panel(f,hinge,COPPER,'',top=.015,thick=.040,b=.005,mat=ALLOY,edge='#a47672')
    part('Faceted side mounts with blue louver joints')


def jaw(K,A,shell,part):
    base=[(-.177,.187),(-.151,.221),(-.087,.195),(-.051,.171),(0,.163),(.052,.171),
          (.091,.196),(.157,.229),(.177,.187),(.145,.117),(.091,.060),(.063,.039),
          (-.063,.039),(-.091,.060),(-.145,.117)]
    A.panel(face,base,INK,'',top=.014,thick=.070,b=.008,mat=ALLOY,edge=GUN)
    for s in (-1,1):
        poly=[(s*x,y) for x,y in ((.067,.174),(.099,.202),(.148,.220),(.173,.196),
                   (.145,.149),(.127,.100),(.089,.069),(.067,.093))]
        A.panel(face,poly,BLUE,'',top=.025,thick=.029,b=.005,mat=ALLOY,edge=PALE)
    center=[(-.078,.166),(-.056,.181),(.056,.181),(.079,.166),(.072,.093),
            (.045,.047),(-.045,.047),(-.072,.093)]
    A.panel(face,center,BLUE,'',top=.038,thick=.041,b=.006,mat=ALLOY,edge=PALE)
    for i in range(4):
        y=.073+.024*i
        A.panel(face,A.rect(0,y,.079+.009*i,.014),GUN,'',top=.042,
                thick=.010,b=.003,mat=ALLOY,edge=PALE)
    # Lower pads tie the jaw to both sides behind the skin.
    for s in (-1,1):
        K.sweep([(s*.207,.142,.064),(s*.196,.121,.153),(s*.159,.096,.205),
                 (s*.118,.092,.231)],[(.036,.031),(.035,.030),(.032,.028),(.028,.025)],
                INK,mat=RUBBER,segments=10,hint=(0,1,0))
    part('Segmented lower blue jaw and fitted cheek straps')


def sensor(K,A,part):
    p=K.V((.152,.232,.209))
    axis=K.V((.61,.055,.79)).normalized()
    bend=[(.221,.292,.074),(.210,.268,.145),(.179,.246,.194),p]
    K.sweep(bend,[.021,.022,.022,.026],INK,mat=ALLOY,segments=11)
    for a,b,r0,r1,color in ((-.024,.003,.043,.041,INK),(.001,.015,.038,.036,GUN),
                            (.015,.024,.030,.029,'#4b785f')):
        K.rod(p+axis*a,p+axis*b,r0,r1,color,mat=ALLOY,segments=18,bevel=.003,edge=STEEL)
    K.torus(p+axis*.023,axis,.026,.0035,'#83b39e',mat=ALLOY,count=23,segments=6)
    K.rod(p+axis*.024,p+axis*.033,.020,.017,'#70c496',mat=OPTIC,
          segments=18,bevel=.0023,edge='#b3efd0')
    cheek=((.037,.219),(.084,.202),(.131,.208),(.151,.226),
           (.151,.205),(.126,.188),(.084,.185),(.050,.200))
    A.panel(face,cheek,INK,'',top=.008,thick=.022,b=.0023,mat=ALLOY)
    A.panel(face,A.shrink(cheek,.74),'#993f43','',top=.012,thick=.009,
            b=.0014,mat=ALLOY,edge='#c05d61')
    part('Single green sensor and recessed pivot')


def model(K,A,shell,part,w):
    K.R.MATERIALS[ALLOY]=(.36,.45,None,0)
    K.R.MATERIALS[RUBBER]=(.79,.03,None,0)
    K.R.MATERIALS[OPTIC]=(.18,.28,'#67d397',.57)
    foundation(K,A,shell,part)
    ears(K,A,part)
    jaw(K,A,shell,part)
    sensor(K,A,part)
