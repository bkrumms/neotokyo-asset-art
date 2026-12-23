"""Ammo Chest Rig. Preserve the muted olive carrier and three tan flap pockets.

The 230 by 194 px sprite has a purple rolled undershirt, icy chest window,
three grouped pockets and an angled side holder. The sheet's only full view
is frontal, about 1005 by 896 px including the long sleeves. Profile depth is
inferred from side straps and visible pocket gussets. Use a plain tapered
carrier back plate to close those straps, and the sprite's shorter sleeves.
Y / half-width / fore / aft:
    1.031 / .233 / .176 / -.166   waist belt with steel buckle
    1.297 / .281 / .295 / -.202   lined pouch modules and wrapped carrier
    1.53 / .355 / .232 / -.180   shoulder mounts and recessed icy plate
"""

import math

COVERS = 'torso'
TORSO = 'torso'


def linear(stations,t):
    for (a,x),(b,y) in zip(stations,stations[1:]):
        if t <= b:
            return x+(y-x)*(t-a)/(b-a)
    return stations[-1][1]


def torso(a,t,offset=0):
    side,front=math.sin(a),math.cos(a)
    y0=HEM_Y+.016*math.cos(2*a)+.010*math.sin(a+.32)
    y1=1.609+.046*abs(side)**1.4-.036*max(0,front)+.018*max(0,-front)
    y=y0+(y1-y0)*t
    w=linear(((0,.223),(.19,.227),(.35,.235),(.53,.289),(.73,.335),
              (.83,.331),(.90,.268),(.97,.169),(1,.145)),t)
    d=linear(((0,.157),(.20,.159),(.39,.174),(.57,.192),(.71,.198),
              (.84,.175),(.91,.155),(.97,.117),(1,.107)),t)
    p=0
    for c,m,amplitude in FOLDS:
        center=c+m*side+.022*math.cos(2*a-.41)
        p+=amplitude*.77*math.exp(-((t-center)/.059)**2)
        p-=amplitude*.21*math.exp(-((t-center-.055)/.055)**2)
    x=math.copysign(abs(side)**.87,side)
    z=math.copysign(abs(front)**.88,front)
    return (x*(w+.47*p+offset)+.004*math.sin(math.pi*t),y,
            z*(d+p+offset)-.013*t)


def shirt_body(K,shell,part):
    angles=[-math.pi+i*math.tau/54 for i in range(55)]
    shell([[torso(a,j/32) for a in angles] for j in range(33)],
          MAIN,lambda p:(-.034*p[0],0,-.048*(p[2]+.013)),TORSO,mat=JERSEY)
    for c1,c2,color in ((.007,.050,HEM),(.946,1,COLLAR)):
        shell([[torso(a,t,.006) for a in angles] for t in (c1,(c1+c2)*.50,c2)],
              color,lambda p:(-.027*p[0],-.005,-.036*(p[2]+.013)),TORSO,mat=TRIM)
    for t in (.025,.049,.950,.970,.994):
        K.sweep([torso(a,t,.007) for a in angles],.00145,
                SEAM if t < .90 else COLLAR_STITCH,TORSO,TRIM,segments=6)
    part('Fitted jersey body, sewn hem and ribbed neckline')


def sleeve(K,j,a,t,depth=0):
    center=j['sh']
    axis=(j['el']-center).normalized()
    forward=K.V((0,0,1))
    outside=forward.cross(axis).normalized()*j['sx']
    distance=-.112+(SLEEVE_END+.112+.023*math.cos(a-.52))*t
    r=linear(((0,.041),(.12,.118),(.28,.146),(.40,.143),(.66,.131),(1,.116)),t)
    r+=.008*math.cos(3*a+.8*t)*math.sin(math.pi*t)
    r+=.008*math.sin(12*t+.75*a)
    return center+axis*distance+(forward*math.cos(a)+outside*math.sin(a))*(r+depth)


def sleeves(K,A,shell,part):
    angles=[-math.pi+i*math.tau/36 for i in range(37)]
    for side,j in A.JOINTS.items():
        bone='arm'+side
        K.ball(j['sh'],(.113,.119,.111),MAIN,bone,JERSEY,segments=20,rings=12)
        axis=(j['el']-j['sh']).normalized()
        def back(p):
            offset=K.V(p)-j['sh']
            return -(offset-axis*offset.dot(axis)).normalized()*.008
        shell([[sleeve(K,j,a,v/18) for a in angles] for v in range(19)],
              MAIN,back,bone,mat=JERSEY)
        shell([[sleeve(K,j,a,v,.005) for a in angles] for v in (.947,.972,1)],
              HEM,back,bone,mat=TRIM)
        for t in (.125,.940,.985):
            K.sweep([sleeve(K,j,a,t,.0055) for a in angles],.00145,SEAM,bone,TRIM,segments=6)
        part('Fitted sleeve '+side)

JERSEY='Ammo rig plum cotton'
TRIM='Ammo rig cloth binding'
CARRIER='Ammo rig olive textile'
TAN='Ammo rig tan pouch canvas'
ALLOY='Ammo rig gunmetal hardware'
GLASS='Ammo rig icy window'
MAIN='#544a60'
HEM='#453a4c'
COLLAR='#453b4c'
SEAM='#6e5f70'
COLLAR_STITCH='#8b6264'
HEM_Y=1.037
SLEEVE_END=.264
FOLDS=((.18,-.070,.016),(.29,.086,.018),(.43,-.102,.014),
       (.56,.077,.018),(.74,-.046,.009))
OLIVE='#5d675e'
OLIVE_DARK='#4d5550'
INK='#2a3035'
SLATE='#4b5961'
STEEL='#7f9398'
SAND='#977c5e'
SAND_EDGE='#b2997a'

def carrier(K,A,shell,part):
    for rear in (False,True):
        grid=[]
        for j in range(21):
            t=.145+(.70 if not rear else .63)*j/20
            width=linear(((.145,.88),(.24,1.01),(.44,1.03),(.62,.96),(.81,.77),(.88,.71)),t)
            row=[]
            for i in range(35):
                u=2*i/34-1
                a=u*width
                row.append(torso(math.pi-a if rear else a,t-.030*abs(u)**5,.036+.006*(1-u*u)))
            grid.append(row)
        shell(grid,OLIVE_DARK if rear else OLIVE,lambda p:(-.158*p[0],0,-.214*p[2]),
              TORSO,mat=CARRIER)
        track=grid[0]+[r[-1] for r in grid[1:]]+grid[-1][-2::-1]+[r[0] for r in grid[-2:0:-1]]
        K.sweep(track+track[:1],.0055,'#424c4a',TORSO,CARRIER,segments=7)
    for sign in (-1,1):
        arcs=[sign*(.88+i*1.46/26) for i in range(27)]
        for t in (.322,.486,.613):
            shell([[torso(a,t+dy+.035*math.cos(a),.045) for a in arcs]
                   for dy in (-.034,-.024,.022,.032)],INK,
                  lambda p:(-.176*p[0],0,-.184*p[2]),TORSO,mat=CARRIER)
        path=[(sign*.151,1.488,.219),(sign*.170,1.567,.183),(sign*.183,1.624,.115),
              (sign*.185,1.647,.017),(sign*.176,1.632,-.085),(sign*.167,1.562,-.156),
              (sign*.152,1.457,-.192)]
        shell([[(x+sign*u*.032,y+.004*(1-u*u),z) for u in (-1,-.76,-.28,.28,.76,1)]
               for x,y,z in path],SLATE,lambda p:(-.108*p[0],-.031,-.211*p[2]),
              TORSO,mat=CARRIER)
        f=A.plane(path[0])
        A.panel(f,[(-.036,-.035),(.034,-.038),(.036,.029),(.025,.043),
                   (-.027,.042),(-.038,.024)],SLATE,TORSO,top=.009,thick=.022,b=.007,mat=ALLOY,edge=STEEL)
        A.panel(f,A.rect(0,0,.058,.042),'#86a4ae',TORSO,top=.012,thick=.010,b=.003,
                mat=ALLOY,edge='#aabdc0')
    f=A.plane((0,1.453,.222))
    A.panel(f,[(-.087,.017),(.087,.017),(.068,-.024),(-.065,-.024)],
            INK,TORSO,top=.014,thick=.028,b=.004,mat=ALLOY)
    A.panel(f,[(-.076,.010),(.076,.010),(.060,-.018),(-.060,-.018)],
            '#71bdc1',TORSO,top=.018,thick=.015,b=.003,mat=GLASS,edge='#b1dadd')
    part('Olive carrier, side webbing and recessed cyan window')


def pouches(K,A,shell,part):
    for x in (-.115,0,.115):
        f=A.plane((x,1.303-.018*abs(x/.115),.226-.017*abs(x/.115)))
        walls=[(-.050,-.094),(-.034,-.110),(.032,-.108),(.049,-.091),
               (.050,.075),(.034,.099),(-.034,.101),(-.050,.075)]
        A.panel(f,walls,'#806b55',TORSO,top=.066,thick=.077,b=.014,mat=TAN,edge=SAND)
        A.panel(f,A.shrink(walls,.914),SAND,TORSO,top=.074,thick=.019,b=.006,
                mat=TAN,edge=SAND_EDGE)
        A.panel(f,A.rect(0,-.020,.028,.145),'#8f7b62',TORSO,top=.078,thick=.012,
                b=.0026,mat=TAN,edge=SAND_EDGE)
        flap=[(-.052,.044),(-.040,.102),(.039,.104),(.053,.044),(.039,.029),(-.039,.029)]
        A.panel(f,flap,'#a78b69',TORSO,top=.081,thick=.026,b=.006,mat=TAN,edge=SAND_EDGE)
        track=A.shrink(flap,.87)
        K.sweep([f(q,y,.0825) for q,y in track+track[:1]],.0015,
                SAND_EDGE,TORSO,TAN,segments=5)
        K.rod(f(0,.051,.081),f(0,.051,.090),.010,.008,'#a3a9a5',TORSO,
              ALLOY,segments=12,bevel=.0018,edge='#ccd1c7')
    part('Three buttoned tan pockets and sewn front webbing')

    f=A.plane((-.255,1.230,.102),(.60,.17,.78),(-.12,.98,-.07),(-.79,-.04,.61))
    outline=[(-.048,-.113),(-.040,-.132),(.043,-.131),(.054,-.111),(.048,.113),
             (.035,.128),(-.037,.128),(-.047,.110)]
    A.panel(f,outline,'#807261',TORSO,top=.045,thick=.065,b=.009,mat=TAN,edge=SAND_EDGE)
    A.panel(f,A.shrink(outline,.83),SAND,TORSO,top=.051,thick=.016,b=.004,
            mat=TAN,edge=SAND_EDGE)
    for x in (-.023,.021):
        K.sweep([f(x,y,.054) for y in (-.099,-.051,.009,.073,.102)],.0022,
                '#6f614f',TORSO,TAN,segments=6)
    K.rod(f(0,-.071,.050),f(0,-.071,.056),.006,.0048,STEEL,TORSO,ALLOY,
          segments=10,bevel=.001)
    part('Fitted side utility case')


def waist(K,A,shell,part):
    arcs=[i*math.tau/56 for i in range(57)]
    def at(a,y,d):return ((.232+d)*math.sin(a),y,(.165+d)*math.cos(a))
    shell([[at(a,y,d) for a in arcs] for y,d in (
        (.994,0),(1.000,.011),(1.057,.011),(1.064,0))],
        '#272d34',lambda p:(-.055*p[0],0,-.057*p[2]),'hips',mat=CARRIER)
    for a in (-2.70,-1.45,-.59,.62,1.45,2.68):
        shell([[at(a+v,y,.017) for v in (-.055,-.042,.042,.055)]
               for y in (.99,1.011,1.046,1.071)],SLATE,
              lambda p:(-.055*p[0],0,-.055*p[2]),'hips',mat=CARRIER)
    f=A.plane((.005,1.031,.183))
    A.panel(f,A.rect(0,0,.105,.059),STEEL,'hips',top=.017,thick=.027,b=.007,
            mat=ALLOY,edge='#b1c6c8')
    A.panel(f,A.rect(0,0,.076,.035),'#3b525e','hips',top=.021,thick=.011,b=.003,mat=ALLOY)
    part('Dark waist webbing and blue-gray coupling')


def model(K,A,shell,part,w):
    K.R.MATERIALS[JERSEY]=(.83,.02,None,0)
    K.R.MATERIALS[TRIM]=(.78,.03,None,0)
    K.R.MATERIALS[CARRIER]=(.74,.05,None,0)
    K.R.MATERIALS[TAN]=(.82,.03,None,0)
    K.R.MATERIALS[ALLOY]=(.34,.46,None,0)
    K.R.MATERIALS[GLASS]=(.25,.27,'#91c8cf',.16)
    shirt_body(K,shell,part)
    sleeves(K,A,shell,part)
    carrier(K,A,shell,part)
    pouches(K,A,shell,part)
    waist(K,A,shell,part)

