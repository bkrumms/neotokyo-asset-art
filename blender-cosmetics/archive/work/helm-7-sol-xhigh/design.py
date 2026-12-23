"""Sage Scanner Visor. Keep violet eyewear, sage sweep, and the open lower face.

The sheet's front measures about 365 by 456 px from top lock to shield heel,
profile about 440 by 450 px. It extends the lens and brow into a closed helmet.
The icon has a short brow scanner and a clear mouth opening. Its paired ear
rings and short violet shield are kept, with patterned glass adapted from the
sheet. A narrow strap closes behind the loose rear locks.
Sections Y / half-width / front Z / rear Z:
    .269 / .277 / .295 / -.249   eye shield and receivers
    .371 / .244 / .250 / -.245   temple housing and green hairline
    .512 / .206 / .181 / -.261   raised sage crest
"""
import math

COVERS = 'hair'
FIBER = 'Scanner sage fiber'
ALLOY = 'Scanner graphite alloy'
OPTIC = 'Scanner violet shield'
INK = '#1a1d26'
GUN = '#353c46'
SILVER = '#7f8c91'
PEWTER = '#555f69'
GREEN = '#42634d'
DEEP = '#213b31'
SAGE = '#65816a'
VIOLET = '#926ebd'


def fiber(K, path, sizes, shade):
    K.sweep(path,sizes,shade,mat=FIBER,segments=12,hint=(1,0,0))


def strand(K, controls, width, height, shade):
    a,b,c,d=map(K.V,controls)
    rows=[]
    for i in range(17):
        t=i/16
        f=1-t
        p=f**3*a+3*f*f*t*b+3*f*t*t*c+t**3*d
        tangent=(f*f*(b-a)+2*f*t*(c-b)+t*t*(d-c)).normalized()
        outward=p-K.V((0,.279,-.013))
        normal=(outward-tangent*tangent.dot(outward)).normalized()
        cross=tangent.cross(normal).normalized()
        taper=.005+(1-t)**.71*(.44+1.44*math.sin(math.pi*t*.84))
        profile=((-1,0),(-.84,.29),(-.56,.70),(-.22,1),(.13,.88),(.40,.66),
                 (.73,.30),(1,0),(.62,-.35),(-.22,-.46),(-.71,-.27))
        rows.append([p+taper*(u*width*cross+v*height*normal) for u,v in profile])
    K.solid(rows,[DEEP,shade,SAGE,shade,shade,shade,shade,DEEP,DEEP,DEEP,DEEP],
            mat=FIBER,smooth=True)


def hair(K,shell,part):
    rows = []
    for j in range(18,0,-1):
        row = []
        for i in range(53):
            a = -math.pi + math.tau*i/52
            t = (1.10+.40*(1-math.cos(a)))*j/18
            row.append((.248*math.sin(t)*math.sin(a),.279+.262*math.cos(t),
                        -.013+.263*math.sin(t)*math.cos(a)))
        rows.append(row)
    shell(rows,DEEP,lambda p:(-.04*p[0],-.04*(p[1]-.278),-.04*(p[2]+.013)),mat=FIBER)
    K.ball((0,.538,-.013),(.028,.009,.028),DEEP,mat=FIBER,segments=14,rings=8)
    locks = (
        (((-.147,.438,-.105),(-.182,.528,-.034),(-.207,.551,.137),(-.205,.455,.256)),.049,.024),
        (((-.108,.476,-.114),(-.117,.570,-.043),(-.132,.601,.137),(-.115,.504,.294)),.053,.030),
        (((-.047,.489,-.123),(-.052,.593,-.052),(-.053,.627,.123),(-.010,.529,.317)),.061,.031),
        (((.018,.489,-.136),(.023,.589,-.067),(.037,.628,.104),(.090,.530,.302)),.056,.027),
        (((.080,.471,-.123),(.106,.560,-.050),(.136,.597,.104),(.160,.485,.288)),.054,.026),
        (((.133,.447,-.097),(.170,.519,-.024),(.206,.540,.103),(.212,.434,.234)),.048,.024),
        (((.150,.420,-.056),(.181,.463,.017),(.218,.465,.114),(.226,.374,.179)),.041,.021),
        (((-.147,.429,-.040),(-.193,.474,.015),(-.220,.459,.098),(-.229,.381,.171)),.043,.022),
        (((-.082,.497,-.047),(-.098,.533,.063),(-.160,.521,.197),(-.178,.415,.225)),.051,.023),
        (((.105,.461,-.057),(.121,.494,.050),(.183,.478,.174),(.193,.384,.210)),.045,.022),
    )
    for i,(path,w,h) in enumerate(locks):
        strand(K,path,w,h,GREEN if i%3==0 else '#4a6c54')
    for side in (-1,1):
        for i,z in enumerate((-.071,-.136,-.194)):
            fiber(K,[(side*(.181-.021*i),.398,z+.041),(side*(.220-.014*i),.351,z+.014),
                     (side*(.223-.016*i),.286,z),(side*(.199-.022*i),.202,z-.008),
                     (side*(.172-.023*i),.141-.013*i,z+.010)],
                  [(.017,.022),(.033,.034),(.036,.039),(.027,.025),(.001,.001)],
                  GREEN if i == 0 else DEEP)
    for x,y in ((-.120,.181),(-.068,.160),(-.015,.153),(.044,.165),(.100,.177)):
        fiber(K,[(x*.80,.489,-.135),(x,.449,-.211),(x*1.08,.383,-.251),
                 (x*1.13,.308,-.274),(x*1.19,.231,-.267),(x*1.11,y,-.240)],
              [(.009,.014),(.023,.025),(.031,.034),(.032,.032),(.023,.019),(.001,.001)],
              GREEN if x<0 else '#4b6c53')
    part('Sage crest with tapered nape locks')


def lens_face(x,y,d=0):
    return (x,y,.282-.119*(x/.231)**2-.007*((y-.289)/.083)**2+d)


def bounds(u):
    top = .326 + .027*min(1,max(0,(abs(u)-.31)/.34)) - .009*abs(u)**6
    bottom = .219 + .032*abs(u)**2 + .026*abs(u)**8
    return top,bottom


def eye_grid(scale,d,nv=12,nu=28):
    grid = []
    for j in range(nv+1):
        v = j/nv
        row = []
        for i in range(nu+1):
            u = 2*i/nu-1
            high,low = bounds(u)
            y = high*(1-v) + low*v
            x = u*(.224 - .022*v**6 - .012*(1-v)**7)
            row.append(lens_face(x*scale,.287+(y-.287)*scale,d))
        grid.append(row)
    return grid


def rim(grid):
    return grid[0] + [row[-1] for row in grid[1:]] + grid[-1][-2::-1] + [
        row[0] for row in grid[-2:0:-1]
    ]


def optics(K,A,shell,part):
    shell(eye_grid(1.075,.002),INK,(0,0,-.032),mat=ALLOY)
    shell(eye_grid(.980,.021,15,36),VIOLET,(0,0,-.018),mat=OPTIC)
    track = rim(eye_grid(1.001,.023))
    K.sweep(track + track[:1],.0038,'#aa8ac8',mat=OPTIC,segments=7)
    track = rim(eye_grid(1.048,.008))
    K.sweep(track + track[:1],.0058,GUN,mat=ALLOY,segments=7)
    radius = .021
    edges = set()
    for row in range(-2,3):
        for col in range(-7,8):
            x = (col + (row%2)/2)*radius*math.sqrt(3)
            y = .285 + 1.5*radius*row
            points = [(x + radius*math.cos(math.pi*(i+.5)/3),
                       y + radius*math.sin(math.pi*(i+.5)/3)) for i in range(6)]
            for p,q in zip(points,points[1:] + points[:1]):
                key = tuple(sorted(tuple(round(v,5) for v in point) for point in (p,q)))
                if key in edges:
                    continue
                visible = []
                for px,py in (p,q):
                    u = px/.204
                    high,low = bounds(u)
                    visible.append(abs(u)<1 and low+.007<py<high-.008)
                if all(visible):
                    edges.add(key)
                    m = ((p[0]+q[0])*.5,(p[1]+q[1])*.5)
                    K.sweep([lens_face(*v,.0216) for v in (p,m,q)],.00085,
                            '#aa87c9',mat=OPTIC,segments=5)
    brow = [(-.219,.338),(-.192,.365),(-.133,.385),(-.081,.373),(-.052,.354),
            (0,.350),(.052,.354),(.081,.373),(.133,.385),(.192,.365),(.219,.338),
            (.169,.352),(.105,.353),(.061,.326),(0,.323),(-.061,.326),(-.105,.353),(-.169,.352)]
    A.panel(lens_face,brow,GUN,'',top=.021,thick=.051,b=.003,mat=ALLOY,edge=PEWTER)
    A.panel(lens_face,[(-.086,.335),(-.083,.378),(-.023,.382),(-.008,.361),(-.016,.341)],
            INK,'',top=.019,thick=.041,b=.003,mat=ALLOY,edge=PEWTER)
    scanner = A.plane((-.049,.374,.269))
    cover = [(-.033,-.010),(-.029,.012),(-.021,.021),(.026,.019),
             (.036,.008),(.032,-.012)]
    A.panel(scanner,cover,INK,'',top=.008,thick=.033,b=.004,mat=ALLOY,edge=PEWTER)
    for x,color,material in ((-.013,'#e0403e','glow_red'),(.011,'#6ca486','steel')):
        K.rod(scanner(x,.005,.006),scanner(x,.005,.011),.0068,.0055,color,
              mat=material,segments=10,bevel=.001)
    part('Violet patterned lens and inset brow scanner')


def receivers(K,shell,part):
    for side in (-1,1):
        p = K.V((side*.240,.267,-.007))
        u = K.V((side,.03,.21)).normalized()
        def at(d):
            return p+u*d
        K.sweep([(side*.211,.321,.158),(side*.238,.302,.114),(side*.249,.280,.042),
                 at(0)],[(.014,.023),(.016,.024),(.022,.033),(.018,.027)],
                GUN,mat=ALLOY,segments=10,hint=(0,1,0))
        for a,b,r0,r1,color in ((-.023,.012,.086,.084,INK),(.008,.026,.077,.078,GUN),
                                (.022,.039,.073,.069,SILVER),(.036,.043,.062,.059,PEWTER),
                                (.043,.050,.048,.048,INK),(.050,.055,.029,.026,GUN),
                                (.054,.062,.020,.018,'#69292c')):
            K.rod(at(a),at(b),r0,r1,color,mat=ALLOY,segments=22,bevel=.0025,edge=PEWTER)
        K.torus(at(.047),u,.053,.0034,SILVER,mat=ALLOY,count=24,segments=7)
        K.torus(at(.059),u,.024,.0025,'#9c4541',mat=ALLOY,count=20,segments=6)
        K.rod(at(.060),at(.065),.011,.008,'#e94a37',mat='glow_red',segments=12,bevel=.0015)
        upper = K.V((0,1,0))
        across = u.cross(upper).normalized()
        for i in range(8):
            a = i*math.tau/8
            d = upper*math.cos(a)+across*math.sin(a)
            K.rod(at(.039)+d*.061,at(.043)+d*.061,.0039,.003,INK,
                  mat=ALLOY,segments=8,bevel=.0006)
    angles = [math.radians(88 + i*184/44) for i in range(45)]
    grid = [[((.245+d)*math.sin(a),.260+v+.014*math.cos(a),
              -.014+(.258+d)*math.cos(a)) for a in angles]
            for v,d in ((-.018,0),(-.013,.009),(.009,.009),(.014,0))]
    shell(grid,INK,lambda p:(-.05*p[0],0,-.05*(p[2]+.014)),mat=ALLOY)
    arch=[-math.pi/2+i*math.pi/56 for i in range(57)]
    crown=[[((.259+d)*math.sin(a),.274+(.280+d)*math.cos(a),
             -.040+.022*abs(math.sin(a))+v) for a in arch]
           for v,d in ((-.027,0),(-.021,.011),(.018,.011),(.024,0))]
    shell(crown,INK,lambda p:(-.056*p[0],-.045*(p[1]-.274),0),mat=ALLOY)
    for edge in (crown[0],crown[-1]):
        K.sweep(edge,.0036,GUN,mat=ALLOY,segments=7)
    part('Machined receivers with red cores and fitted crown arch')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER] = (.45,.15,None,0)
    K.R.MATERIALS[ALLOY] = (.32,.45,None,0)
    K.R.MATERIALS[OPTIC] = (.143,.29,'#a17cc8',.047)
    hair(K,shell,part)
    optics(K,A,shell,part)
    receivers(K,shell,part)
