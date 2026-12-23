"""DJ Headset. The icon keeps the Citizen hair inside the open teal visor band.

Front sheet assembly spans 397 x 346 px, with a roughly 215 px wide visor band
between yellow-purple carriers. The carriers are taller than the band and
attach with dark gimbals. Profile separates the brim from the canisters and
shows the two visible hose returns. Match the open crown and rear strap.
Sections Y / half-width / frontal projection / rear extent:
    .190 / .330 / .110 / -.184   stepped nozzles and tail
    .365 / .356 / .367 / -.257   mounted carriers, visor brim and strap
    .475 / .355 / .218 / -.195   canister shoulders and open band
    .659 / .206 / -.036 / -.137  crest of the linked hose
"""
import math

COVERS = None
TEXTILE = 'DJ teal band textile'
ALLOY = 'DJ brushed receiver alloy'
PAINT = 'DJ yellow and violet carrier enamel'
HOSE = 'DJ green hose'
TEAL = '#284b55'
TEAL_EDGE = '#41717a'
INK = '#19202a'
GUN = '#353f48'
STEEL = '#687681'
YELLOW = '#d8ae50'
YLIP = '#ecc878'
VIOLET = '#5242a8'
GREEN = '#4f7747'


def band_point(a,t,step=0):
    fore=max(0,math.cos(a))
    return ((.260-.022*t+step)*math.sin(a),
            .380 + .126*t - .032*abs(math.sin(a)) - .020*max(0,-math.cos(a)),
            -.007 + (.269+.007*t+step)*math.cos(a)+.025*fore**2.3)


def headband(K,A,shell,part):
    angles = [math.radians(-107+214*i/64) for i in range(65)]
    rows = [[band_point(a,j/12) for a in angles] for j in range(13)]
    shell(rows,TEAL,lambda p:(-.055*p[0],0,-.054*(p[2]+.007)),mat=TEXTILE)
    for t,r,col in ((.028,.0052,TEAL_EDGE),(.936,.0031,'#385e64')):
        K.sweep([band_point(a,t,.001) for a in angles],r,col,mat=TEXTILE,segments=7)
    for a in (-.94,-.46,.46,.94):
        K.sweep([band_point(a+(t-.45)*.055,t,.0004) for t in (.10,.25,.45,.65,.82,.92)],
                .0016,'#43757a',mat=TEXTILE,segments=6)
    for side in (-1,1):
        # The bottom corner protector intersects the shaped cloth band and pedestal.
        def keeper(a,y,d):
            x,_,z = band_point(side*a,.22,d)
            return (x,y,z)
        A.panel(keeper,[(.90,.378),(.97,.414),(1.13,.436),(1.28,.413),(1.27,.371),(1.09,.367)],
                GUN,'',top=.014,thick=.025,b=.004,mat=ALLOY,edge=STEEL)

    brim = []
    for j in range(13):
        t = j/12
        row = []
        for i in range(35):
            u = 2*i/34-1
            a = u*1.07
            x,y,z = band_point(a,.022)
            row.append((x+u*.021*math.sin(math.pi*t),
                        y-.057*t+.018*u*u*t,
                        z + (.121 - .079*abs(u)**2.15)*t))
        brim.append(row)
    shell(brim,TEAL,(0,-.016,-.003),mat=TEXTILE)
    for index,color,r in ((9,'#3c626c',.0017),(11,'#46707a',.0017),(12,TEAL_EDGE,.0040)):
        K.sweep(brim[index],r,color,mat=TEXTILE,segments=7)

    rear = [math.radians(92+176*i/40) for i in range(41)]
    strap = [[((.247+d)*math.sin(a),.371+dy+.012*math.cos(a),
               -.009+(.250+d)*math.cos(a)) for a in rear]
             for dy,d in ((-.015,.0),(-.010,.008),(.010,.008),(.015,0))]
    shell(strap,INK,lambda p:(-.012*p[0]/.25,0,-.012*(p[2]+.009)/.25),mat='rubber')
    f = A.plane((0,.359,-.261),(1,0,0),(0,1,0),(0,0,-1))
    A.panel(f,A.rect(0,0,.085,.042),GUN,'',top=.007,thick=.021,b=.004,mat=ALLOY,edge=STEEL)
    A.panel(f,A.rect(0,0,.050,.019),INK,'',top=.010,thick=.008,b=.002,mat=ALLOY)
    part('Open teal visor band, sewn brim and rear clasp')


def cans(K,A,part):
    ports = {}
    for side in (-1,1):
        center = K.V((side*.279,.353,-.021))
        axis = K.V((side*.105,.973,-.202)).normalized()
        forward = (K.V((0,0,1))-axis*axis.z).normalized()
        cross = axis.cross(forward).normalized()
        def at(h):
            return center + axis*h
        mesh=[]
        for y,r in ((-.129,.067),(-.121,.069),(.110,.070),(.120,.066)):
            mesh.append([at(y)+r*(math.cos(a)*forward+math.sin(a)*cross)
                         for a in [i*math.tau/32 for i in range(32)]])
        K.solid(mesh,[YELLOW],mat=PAINT,smooth=True)
        for a,b,ra,rb,color,material in (
            (-.132,-.118,.072,.071,YLIP,PAINT),(.108,.125,.070,.066,YLIP,PAINT),
            (-.155,-.130,.063,.064,GUN,ALLOY),(-.194,-.154,.043,.058,GUN,ALLOY),
            (-.205,-.190,.039,.043,STEEL,ALLOY),
            (-.211,-.200,.029,.033,INK,ALLOY),(.119,.134,.056,.055,GUN,ALLOY),
            (.133,.140,.047,.044,INK,ALLOY),(.139,.152,.026,.023,GUN,ALLOY),
        ):
            K.rod(at(a),at(b),ra,rb,color,mat=material,segments=36,bevel=.003,
                  edge=YLIP if material==PAINT else STEEL)
        def wrap(a,y,d):
            return at(y) + (.0707+d)*(math.cos(a)*forward+math.sin(a)*cross)
        # The diagonal enamel mark follows the can radius through every change of direction.
        cuts = (
            (-1.77,-.060,-.004),(-1.46,-.043,.020),(-1.10,-.022,.046),(-.70,.005,.075),
            (-.48,.022,.093),(-.46,-.039,.047),(-.19,-.024,.064),(.14,-.002,.087),
            (.31,.010,.094),(.33,-.044,.037),(.63,-.022,.058),(1.00,.004,.082),
            (1.38,.031,.100),(1.70,.053,.100),(1.88,.072,.100),
        )
        for (a,lo,hi),(b,blo,bhi) in zip(cuts,cuts[1:]):
            A.panel(wrap,[(a,lo),(b,blo),(b,bhi),(a,hi)],VIOLET,'',
                    top=.0014,thick=.0021,b=0,mat=PAINT)
        for i in range(9):
            a = i*math.tau/9
            v = forward*math.cos(a) + cross*math.sin(a)
            K.sweep([at(-.192)+v*.044,at(-.175)+v*.052,at(-.157)+v*.059],
                    .0033,STEEL,mat=ALLOY,segments=6)
        K.torus(at(-.207),axis,.037,.0031,GUN,mat=ALLOY,count=30,segments=7)
        K.torus(at(.135),axis,.049,.0025,GUN,mat=ALLOY,count=30,segments=6)
        K.rod((side*.225,.402,-.006),(side*.253,.399,-.006),.052,.049,INK,
              mat=ALLOY,segments=20,bevel=.003,edge=STEEL)
        K.rod((side*.236,.398,-.007),(side*.272,.388,-.009),.039,.046,GUN,
              mat=ALLOY,segments=20,bevel=.002,edge=STEEL)
        housing = A.plane(center + K.V((0,0,-.055)),(1,0,0),(0,1,0),(0,0,-1))
        case = [(-.038,-.079),(-.049,-.060),(-.044,.050),(-.031,.076),
                (.029,.076),(.043,.061),(.046,-.075),(.033,-.087)]
        A.panel(housing,case,GUN,'',top=.023,thick=.043,b=.006,mat=ALLOY,edge=STEEL)
        sockets = []
        for v in (-.037,.017):
            start = housing(0,v,.022)
            end = housing(0,v,.050)
            K.rod(start,end,.025,.020,INK,mat=ALLOY,segments=15,bevel=.002,edge=STEEL)
            sockets.append(end)
        ports[side] = (at(.147),at(-.207),sockets)
    part('Twin yellow carriers with violet flashes and fitted gimbals')
    return ports


def ribbed(K,points,r):
    points = [K.V(p) for p in points]
    steps = []
    for i in range(len(points)-1):
        a,b,c,d = (points[max(0,i-1)],points[i],points[i+1],points[min(len(points)-1,i+2)])
        for j in range(12):
            t = j/12
            steps.append(.5*((2*b) + (-a+c)*t + (2*a-5*b+4*c-d)*t*t
                             + (-a+3*b-3*c+d)*t*t*t))
    steps.append(points[-1])
    K.sweep(steps,[r*(.94 if i%4 in (0,1) else 1.04) for i in range(len(steps))],
            GREEN,mat=HOSE,segments=10,hint=(0,0,1))


def cables(K,ports,part):
    l_top,l_low,l = ports[-1]
    r_top,r_low,r = ports[1]
    ribbed(K,[l_top,(-.278,.573,-.066),(-.213,.649,-.117),(-.124,.664,-.107),
              (-.040,.650,-.074),(.066,.610,-.056),(.178,.623,-.078),
              (.249,.579,-.070),r_top],.019)
    for i in (0,1):
        y = .305+.052*i
        ribbed(K,[l[i],(-.270,y,-.214),(-.204,y-.004,-.323),(-.059,y+.003,-.380),
                  (.087,y-.005,-.375),(.206,y-.005,-.310),(.271,y-.003,-.211),r[i]],.015)
    for low,side in ((l_low,-1),(r_low,1)):
        if side == 1:
            end = K.V((.149,.094,.052))
            ribbed(K,[low,(.282,.135,.039),(.250,.106,.056),(.198,.091,.066),end],.016)
            K.rod(end+K.V((.014,0,.004)),end,.017,.015,GUN,mat=ALLOY,segments=14,bevel=.002)
        else:
            tip = K.V((-.280,.125,.074))
            K.sweep([low,(-.271,.133,.045),tip],[.017,.015,.011],
                    INK,mat='rubber',segments=12)
    part('Ribbed green supply loops and capped terminal')


def model(K,A,shell,part,w):
    K.R.MATERIALS[TEXTILE] = (.72,.03,None,0)
    K.R.MATERIALS[ALLOY] = (.34,.40,None,0)
    K.R.MATERIALS[PAINT] = (.44,.26,None,0)
    K.R.MATERIALS[HOSE] = (.63,.02,None,0)
    headband(K,A,shell,part)
    ports = cans(K,A,part)
    cables(K,ports,part)
