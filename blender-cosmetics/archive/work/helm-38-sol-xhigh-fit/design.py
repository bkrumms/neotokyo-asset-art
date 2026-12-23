"""Carved Totem. Tall wooden staves, geometric channels and blue inset eyes.

The 69 by 118 px icon is taller than it is wide, with a round central brow
and large carved flank. The sheet's front measures about 280 by 502 px.
The profile shows angular side boards with routed rectangles over a three-
part shell, and the rear closes at a long stepped join. Keep the iconic
stave tips and the lower central point. Y / half-width / fore / aft:
    .028 / .187 / .259 / -.201   tapered lower mask and rear join
    .301 / .242 / .321 / -.226   carved brow and angled side boards
    .586 / .207 / .244 / -.217   high staves and side maze
"""
import math

COVERS='head'
WOOD='Totem carved timber'
CORE='Totem dark tenons'
EYE='Totem inset blue glass'
AMBER='#926640'
MID='#785237'
LIGHT='#a47b52'
EDGE='#b89369'
SHADOW='#493424'
INK='#242527'


def front(x,y,d=0):
    return (x,y,.262-.072*(x/.232)**2-.037*((y-.29)/.347)**2+d)


def back(x,y,d=0):
    return(x,y,-.217+.080*(x/.239)**2+.049*((y-.296)/.361)**2-d)


def ridge(K,A,shell,f,points,w,depth,color):
    """Build raised grain around a routed channel from a beveled quadrilateral strip."""
    rows=[]
    for i,(x,y) in enumerate(points):
        px,py=points[max(0,i-1)]
        nx,ny=points[min(len(points)-1,i+1)]
        size=math.hypot(nx-px,ny-py)
        u,v=-(ny-py)/size,(nx-px)/size
        rows.append([f(x+u*w*q,y+v*w*q,depth+d) for q,d in (
            (-1,0),(-.73,.006),(-.38,.010),(.38,.010),(.73,.006),(1,0))])
    center=f(0,.315,0)
    off=f(0,.315,-.016)
    shell(rows,color,tuple(b-a for a,b in zip(center,off)),mat=WOOD)


def grain(K,tree,origins,direction,radius):
    axis=K.V(direction)
    points=[]
    for origin in origins:
        hit,_,_,_=tree.ray_cast(K.V(origin),axis)
        if hit is not None:
            points.append(hit-axis*.00025)
    if len(points)>1:
        K.sweep(points,radius,SHADOW,mat=WOOD,segments=5)


def structure(K,A,shell,part):
    A.loft([(.002,.119,.139,0,.049),(.075,.170,.185,0,.019),
            (.189,.221,.225,0,-.006),(.329,.231,.226,0,-.012),
            (.470,.214,.215,0,-.015),(.561,.203,.204,0,-.014),(.625,.147,.174,0,-.018)],
           SHADOW,'',mat=CORE,p=.72,n=30)
    perimeter=[(-.221,.151),(-.224,.234),(-.221,.482),(-.179,.554),(-.130,.587),
               (-.102,.625),(.102,.625),(.130,.587),(.179,.553),(.222,.482),
               (.223,.232),(.221,.153),(.146,.095),(.128,.013),(.077,-.030),
               (-.075,-.030),(-.129,.013),(-.149,.094)]
    A.panel(front,perimeter,MID,'',top=.012,thick=.069,b=.008,mat=WOOD,edge=LIGHT)
    face_tree=K.R.tree(K.R.PIECES[-1:])
    rear=[(-.213,.146),(-.221,.236),(-.214,.459),(-.190,.537),(-.133,.582),(-.095,.615),
          (.095,.615),(.133,.582),(.190,.537),(.213,.458),(.221,.236),(.214,.146),
          (.131,.082),(.101,.010),(0,-.029),(-.101,.010),(-.131,.082)]
    A.panel(back,A.shrink(rear,.980),SHADOW,'',top=.008,thick=.102,b=.006,mat=CORE)
    A.panel(back,rear,MID,'',top=.013,thick=.066,b=.007,mat=WOOD,edge=LIGHT)
    for f in (front,back):
        for s in (-1,1):
            stave=[(s*x,y) for x,y in ((.077,.353),(.109,.374),(.117,.485),(.110,.648),
                     (.100,.668),(.077,.664),(.071,.650),(.075,.508),(.061,.413))]
            A.panel(f,stave,AMBER,'',top=.032,thick=.036,b=.005,mat=WOOD,edge=EDGE)
            path=[(s*x,y) for x,y in ((.024,.615),(.026,.426),(.062,.381),(.115,.368),(.144,.393))]
            ridge(K,A,shell,f,path,.012,.024,AMBER)
            for i in range(4):
                y=.416+i*.046
                ridge(K,A,shell,f,[(s*.037,y),(.069*s,y+.023),(.085*s,y+.036)],
                      .010,.025,LIGHT)
    part('Laminated wooden face, rear scarf and raised staves')
    return face_tree


def sides(K,A,shell,part):
    for s in (-1,1):
        f=lambda z,y,d:(s*(.231-.055*(z/.255)**2-.070*(y-.308)**2+d),y,z)
        outline=((.173,.139),(.194,.240),(.188,.465),(.133,.537),(.016,.594),(-.121,.557),
                 (-.176,.487),(-.185,.221),(-.147,.159),(-.015,.115))
        A.panel(f,A.shrink(outline,.976),SHADOW,'',top=.008,thick=.096,b=.005,mat=CORE)
        A.panel(f,outline,SHADOW,'',top=.012,thick=.056,b=.008,mat=WOOD,edge=MID)
        A.panel(f,A.shrink(outline,.93),MID,'',top=.025,thick=.030,b=.006,mat=WOOD,edge=LIGHT)
        side_tree=K.R.tree(K.R.PIECES[-2:])
        paths=(
            ((-.132,.329),(-.132,.492),(.026,.535),(.139,.490),(.146,.279),
             (-.105,.245),(-.106,.454),(.033,.494),(.106,.454),(.108,.324),
             (-.067,.291),(-.069,.416),(.033,.450),(.069,.413),(.070,.356),
             (-.021,.332),(-.025,.382),(.023,.400)),
            ((.134,.224),(-.068,.206),(-.099,.183),(-.008,.145),(.117,.172),(.131,.212),
             (.017,.191),(.017,.166)),
        )
        for i,path in enumerate(paths):
            ridge(K,A,shell,f,path,.010 if i==0 else .009,.024,AMBER if i==0 else LIGHT)
        for z,y in ((.101,.514),(-.123,.464),(.137,.294),(-.127,.232),(.035,.137)):
            grain(K,side_tree,[(s*.75,y+.012*j,z+j*.018) for j in (-1,0,1)],
                  (-s,0,0),.00135)
    part('Thick flank boards with routed rectangular relief')


def mask(K,A,shell,part,face_tree):
    for s in (-1,1):
        a=[(s*x,y) for x,y in ((.028,.278),(.039,.329),(.083,.355),(.135,.341),
                   (.171,.300),(.155,.253),(.118,.231),(.063,.241))]
        A.panel(front,a,SHADOW,'',top=.036,thick=.025,b=.010,mat=WOOD,edge=LIGHT)
        A.panel(front,A.shrink(a,.71),INK,'',top=.043,thick=.020,b=.006,mat=CORE)
        A.panel(front,A.shrink(a,.47),'#2c6589','',top=.047,thick=.014,b=.007,mat=EYE)
        A.panel(front,A.shrink(a,.25),'#52b8da','',top=.052,thick=.011,b=.004,mat='glow_blue')
        cheek=[(s*x,y) for x,y in ((.045,.236),(.093,.214),(.155,.247),(.184,.232),
                  (.167,.187),(.139,.171),(.132,.121),(.119,.070),(.097,.045),
                  (.093,.133),(.062,.192))]
        A.panel(front,cheek,AMBER,'',top=.027,thick=.031,b=.006,mat=WOOD,edge=LIGHT)
        ridge(K,A,shell,front,[(s*.157,.232),(s*.183,.222),(s*.179,.172),
                             (s*.161,.157),(s*.171,.119)],.008,.029,LIGHT)
    for j,(w,y,h) in enumerate(((.145,.336,.073),(.120,.323,.057),(.081,.312,.050))):
        p=[(-w,y),(-.67*w,y+.77*h),(-.28*w,y+h),(.28*w,y+h),
           (.67*w,y+.77*h),(w,y),(.79*w,y-.023),(0,y+.013),(-.79*w,y-.023)]
        A.panel(front,p,AMBER if j%2 else LIGHT,'',top=.030+j*.009,thick=.029,b=.005,
                mat=WOOD,edge=EDGE)
    nose=[(-.033,.272),(-.021,.317),(.021,.317),(.033,.272),(.030,.157),
          (.066,.137),(.038,.091),(0,.049),(-.039,.093),(-.066,.137),(-.029,.157)]
    A.panel(front,nose,LIGHT,'',top=.061,thick=.044,b=.006,mat=WOOD,edge=EDGE)
    for s in (-1,1):
        for i in range(3):
            x=.016+i*.025
            grain(K,face_tree,[(s*x,y,.75) for y in (.009,.046,.086)],
                  (0,0,-1),.0017)
        ridge(K,A,shell,back,[(s*.098,.274),(s*.082,.220),(s*.053,.181),
                            (s*.018,.114),(s*.018,.052)],.011,.029,AMBER)
    part('Carved brow, shaped central nose and blue recessed eyes')


def model(K,A,shell,part,w):
    K.R.MATERIALS[WOOD]=(.77,.03,None,0)
    K.R.MATERIALS[CORE]=(.82,.06,None,0)
    K.R.MATERIALS[EYE]=(.18,.23,'#3e9ece',.18)
    face_tree=structure(K,A,shell,part)
    sides(K,A,shell,part)
    mask(K,A,shell,part,face_tree)
