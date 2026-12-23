"""Mohawk Respirator. Preserve the purple locks, blue lens and green twin filters.

Front measures 274 by 367 px, with the visible lens about 193 by 111 px.
The profile crop places the strap behind the outer lens, the lower filter axis
forward of the ear, and the spiked crest extending rearward above the shell.
The blue shield and respirator enclose the face, and the back closes in
layered black plates and a continuous visor strap.
Matched sections Y / half-width / front projection / rear extent:
    .112 / .317 / .351 / -.220   filter axis and neck guard
    .315 / .251 / .320 / -.250   shield and fitted strap
    .416 / .235 / .278 / -.231   hairline above the frame
    .617 / .190 / .101 / -.285   overlapping main tufts
"""
import math

COVERS = 'head'
INK = '#171a20'
RUBBER = '#272c30'
GUN = '#41494c'
PEWTER = '#8e8c82'
LIP = '#b4ad9f'
OLIVE = '#627d4a'
MOSS = '#49613a'
SILVER_GREEN = '#89a579'
PURPLE = '#58227e'
MID_PURPLE = '#672890'
BRIGHT_PURPLE = '#873caf'
FIBER = 'Mohawk lacquered fiber'
METAL = 'Respirator machined metal'
LENS = 'Respirator blue shield'


def interpolate(points, value):
    for (left, a), (right, b) in zip(points, points[1:]):
        if value <= right:
            return a + (b - a)*(value - left)/(right - left)
    return points[-1][1]


def visor_face(x,y,depth=0):
    return (x,y,.298 - .133*(x/.251)**2 - .010*((y-.320)/.125)**2 + depth)


def eye(u,v,scale,depth):
    width = interpolate(((0,.184),(.105,.214),(.26,.226),(.62,.224),
                         (.82,.207),(1,.169)),v)
    brow = .420 - .018*abs(u)**2 - .011*abs(u)**8
    chin = .208 + .055*max(1 - (abs(u)/.47)**1.5,0) + .032*abs(u)**5
    y = brow*(1-v) + chin*v
    return visor_face(u*width*scale,.317 + (y-.317)*scale,
                      depth + .008*math.sin(math.pi*v)*(1 - .4*u*u))


def eye_grid(scale,depth,rows=20,cols=28):
    return [[eye(2*i/cols-1,j/rows,scale,depth) for i in range(cols+1)]
            for j in range(rows+1)]


def perimeter(grid):
    return grid[0] + [row[-1] for row in grid[1:]] + grid[-1][-2::-1] + [
        row[0] for row in grid[-2:0:-1]
    ]


def bezel(K):
    strips = ((1.111,-.025,GUN),(1.111,.004,GUN),(1.082,.026,LIP),
              (1.042,.032,PEWTER),(.986,.031,PEWTER),(.963,.023,INK),
              (.944,.002,INK),(1.037,-.025,RUBBER))
    verts = []
    faces = []
    colors = []
    for scale,depth,_ in strips:
        loop = perimeter(eye_grid(scale,depth,16,28))
        count = len(loop)
        verts.extend(K.V(p) for p in loop)
    for i,(_,_,color) in enumerate(strips):
        j = (i + 1) % len(strips)
        for a in range(count):
            b = (a + 1) % count
            faces.append((i*count+a,i*count+b,j*count+b,j*count+a))
            colors.append(color)
    K.R.closed_solid(verts,faces,colors,METAL,'',True)


def shell_fit(K, A, shell, part):
    rings = []
    for j in range(16,0,-1):
        row = []
        for i in range(57):
            a = -math.pi + math.tau*i/56
            phi = (1.21 + .40*(1 - math.cos(a)))*j/16
            x = .246*math.sin(phi)*math.sin(a)
            z = -.015 + .258*math.sin(phi)*math.cos(a)
            row.append((x,.278 + .261*math.cos(phi),z))
        rings.append(row)
    shell(rings,RUBBER,lambda p:(-.055*p[0],-.048*(p[1]-.278),-.055*(p[2]+.015)),mat='rubber')
    K.ball((0,.536,-.015),(.030,.011,.025),RUBBER,mat='rubber',segments=12,rings=8)
    angles = [math.radians(67 + j*226/52) for j in range(53)]
    for y,w,h,back in ((.352,.246,.053,.246),(.226,.241,.044,.255),(.165,.219,.035,.248)):
        rows = [[((w + d)*math.sin(a),y + dv - .013*math.cos(a),
                  -.020 + (back + d)*math.cos(a))
                 for a in angles] for dv,d in ((-h/2,0),(-h*.36,.009),(h*.36,.011),(h/2,0))]
        shell(rows,GUN,lambda p:(-.013*p[0]/w,0,-.013*(p[2]+.020)/.241),mat=METAL)
    for side in (-1,1):
        f = lambda z,y,d: (side*(.235 - .031*(z/.22)**2 + d),y,z)
        outline = ((.182,.359),(.115,.370),(.057,.385),(-.032,.385),(-.105,.352),
                   (-.140,.286),(-.148,.221),(-.104,.172),(-.041,.141),(.030,.146),
                   (.103,.123),(.142,.115),(.174,.164),(.199,.217),(.209,.286))
        A.panel(f,outline,'#333d40','',top=.010,thick=.046,b=.005,mat=METAL,edge='#525c5d')
        insert = ((.123,.322),(.085,.344),(.054,.358),(-.015,.357),(-.089,.319),
                  (-.125,.272),(-.122,.230),(-.078,.192),(-.026,.172),(.024,.185),
                  (.086,.176),(.140,.195),(.162,.239),(.167,.286))
        A.panel(f,insert,GUN,'',top=.017,thick=.018,b=.004,mat=METAL,edge='#535e61')
        anchor = ((.154,.368),(.182,.367),(.212,.334),(.209,.293),(.180,.283),(.153,.304))
        A.panel(f,anchor,GUN,'',top=.027,thick=.025,b=.004,mat=METAL,edge=PEWTER)
        for z in (.071,.097):
            K.sweep([f(z,.314,.018),f(z,.346,.023),f(z,.371,.013)],
                    .0053,PEWTER,mat=METAL,segments=7)
    part('Black shell, fitted visor strap and nape bands')


def tuft(K, start, arch, tip, width, color, accent, thread=False):
    a,b,c = map(K.V,(start,arch,tip))
    profile = ((-1,-.04),(-.81,.38),(-.48,.74),(-.11,.86),(.27,.81),
               (.61,.54),(.90,.27),(1,-.04),(.57,-.41),(-.31,-.45),(-.76,-.30))
    rings = []
    for t,amp in ((0,.61),(.15,.87),(.28,1),(.42,.96),(.57,.74),
                  (.73,.50),(.88,.23),(.968,.08),(1,.006)):
        p = (1-t)**2*a + 2*t*(1-t)*b + t*t*c
        forward = ((1-t)*(b-a) + t*(c-b)).normalized()
        axis = K.V((1,0,0))
        wide = (axis - forward*axis.dot(forward)).normalized()
        high = wide.cross(forward).normalized()
        if high.y < 0:
            high = -high
        rings.append([p + width*amp*(wide*u + high*v) for u,v in profile])
    K.solid(rings,[color,accent,accent,accent,color,color,color,'#4a206d',
                   '#461d68','#461d68','#4a206d'],mat=FIBER,smooth=True)
    if thread:
        for i in (2,4):
            track = [ring[i] for ring in rings[1:-1]]
            K.sweep(track,[.0006,.0017,.0018,.0017,.0013,.0007,.0002],
                    '#8a41b8',mat=FIBER,segments=5)


def crest(K, part):
    K.ball((0,.449,-.016),(.210,.130,.232),'#481966',mat=FIBER,segments=22,rings=12)
    locks = (
        ((-.063,.424,.188),(-.064,.658,.143),(-.083,.729,-.069),.080),
        ((.002,.413,.204),(.009,.647,.143),(.025,.744,-.070),.078),
        ((.068,.426,.185),(.113,.604,.156),(.137,.713,-.115),.075),
        ((-.129,.437,.121),(-.183,.598,.074),(-.224,.661,-.131),.068),
        ((.127,.424,.130),(.181,.595,.059),(.218,.638,-.165),.066),
        ((-.164,.411,.065),(-.223,.520,.048),(-.266,.569,-.149),.057),
        ((.167,.408,.059),(.227,.515,.040),(.267,.547,-.160),.057),
        ((-.079,.525,.092),(-.124,.676,-.045),(-.143,.698,-.241),.077),
        ((.039,.536,.069),(.072,.658,-.062),(.083,.721,-.218),.079),
        ((.105,.509,.048),(.161,.591,-.101),(.188,.625,-.261),.069),
        ((-.111,.501,.039),(-.166,.588,-.128),(-.198,.602,-.276),.063),
        ((-.042,.499,-.021),(-.079,.568,-.183),(-.099,.583,-.319),.071),
        ((.053,.515,-.012),(.086,.577,-.184),(.114,.554,-.303),.072),
        ((-.117,.481,-.074),(-.186,.477,-.232),(-.205,.413,-.319),.058),
        ((.118,.481,-.074),(.186,.478,-.232),(.221,.421,-.313),.058),
        ((-.051,.477,-.117),(-.082,.454,-.273),(-.078,.321,-.276),.068),
        ((.027,.488,-.139),(.031,.443,-.289),(.018,.267,-.255),.075),
        ((.104,.474,-.106),(.135,.413,-.245),(.136,.333,-.266),.063),
    )
    for i,(a,b,c,w) in enumerate(locks):
        tuft(K,a,b,c,w,MID_PURPLE if i in (0,1,3,7,8) else PURPLE,
             BRIGHT_PURPLE if i < 5 else '#7839a4',thread=i < 8)
    part('Layered purple mohawk with tapered nape locks')


def window(K, shell, part):
    bezel(K)
    shell(eye_grid(.950,.031,20,36),'#587e9e',(0,0,-.020),mat=LENS)
    lens = part('Shaped blue lens and machined rim')
    tint = lens.data.color_attributes['Col'].data
    idx = lens.data.materials.find(LENS)
    for p in lens.data.polygons:
        if p.material_index != idx:
            continue
        for loop in p.loop_indices:
            x, _, y = lens.data.vertices[lens.data.loops[loop].vertex_index].co
            tone = .87 + .10*math.exp(-30*x*x) + .03*math.sin(128*math.pi*y)
            r,g,b,a = tint[loop].color
            tint[loop].color = (r*tone,g*tone,b*tone,a)


def nose_face(x,y,depth=0):
    return (x,y,.320 + .031*max(0,1 - abs(y-.159)/.145) - .37*abs(x) + depth)


def filter_set(K, A, part):
    body = [(-.103,.177),(-.072,.251),(-.033,.291),(0,.304),(.033,.291),
            (.072,.251),(.103,.177),(.093,.075),(.066,.023),(.039,.007),
            (-.039,.007),(-.066,.023),(-.093,.075)]
    A.panel(nose_face,body,INK,'',top=-.015,thick=.094,b=.010,mat='rubber')
    A.panel(nose_face,A.shrink(body,.952),MOSS,'',top=.018,thick=.057,b=.008,mat=METAL,edge=SILVER_GREEN)
    for side in (-1,1):
        plate = [(side*x,y) for x,y in (
            (.007,.284),(.030,.282),(.066,.243),(.092,.177),(.077,.113),
            (.047,.124),(.034,.202),(.013,.226),
        )]
        A.panel(nose_face,plate,OLIVE,'',top=.027,thick=.018,b=.004,mat=METAL,edge=SILVER_GREEN)
        vent = [(side*x,y) for x,y in ((.036,.253),(.044,.258),(.053,.245),(.045,.239))]
        A.panel(nose_face,vent,INK,'',top=.029,thick=.006,b=.001,mat=METAL)
    socket = [(-.045,.171),(-.028,.195),(.028,.195),(.045,.171),(.050,.068),
              (.025,.034),(-.025,.034),(-.050,.068)]
    A.panel(nose_face,socket,INK,'',top=.032,thick=.025,b=.004,mat=METAL,edge=GUN)
    for i in range(6):
        y = .056 + .020*i
        width = .030 + .010*math.sin(math.pi*(i+.6)/6)
        bar = [(-width,y),(width,y),(width-.002,y+.012),(-width+.002,y+.012)]
        A.panel(nose_face,bar,PEWTER,'',top=.039,thick=.010,b=.0026,mat=METAL,edge=LIP)
    part('Green molded nose housing and recessed intake slats')

    for side in (-1,1):
        p = K.V((side*.134,.128,.175))
        axis = K.V((side*.73,-.035,.683)).normalized()
        def at(d):
            return p+axis*d
        sections = (
            (-.038,.009,.069,.079,RUBBER,GUN),(.004,.039,.081,.088,GUN,PEWTER),
            (.036,.074,.091,.101,MOSS,OLIVE),(.070,.112,.102,.101,OLIVE,SILVER_GREEN),
            (.110,.122,.099,.086,MOSS,SILVER_GREEN),(.118,.128,.079,.078,GUN,PEWTER),
            (.127,.131,.065,.064,OLIVE,SILVER_GREEN),(.129,.135,.042,.043,INK,GUN),
        )
        for a,b,ra,rb,color,edge in sections:
            K.rod(at(a),at(b),ra,rb,color,mat=METAL,segments=24,bevel=.0028,edge=edge)
        for pos,r in ((.070,.101),(.105,.100)):
            K.torus(at(pos),axis,r,.0022,'#344f3b',mat=METAL,count=28,segments=6)
        v = axis.cross(K.V((0,1,0))).normalized()
        up = v.cross(axis).normalized()
        q = at(.132)
        f = A.plane(q,v,up,axis)
        for y in (-.026,-.017,-.008,.001,.010,.019,.028):
            w = math.sqrt(.035**2-y*y)
            A.panel(f,A.rect(0,y,2*w,.0036),'#535b58','',top=.004,thick=.005,b=.001,
                    mat=METAL,edge='#646d69')
        pivot = K.V((side*.194,.214,.177))
        K.rod(pivot-axis*.029,pivot+axis*.015,.037,.039,GUN,mat=METAL,segments=14,edge=PEWTER)
        K.rod(pivot+axis*.014,pivot+axis*.029,.027,.024,INK,mat=METAL,segments=14,edge=PEWTER)
    part('Twin green filter cartridges and couplings')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER] = (.51,.05,None,0)
    K.R.MATERIALS[METAL] = (.32,.42,None,0)
    K.R.MATERIALS[LENS] = (.116,.27,'#6398c6',.033)
    shell_fit(K,A,shell,part)
    crest(K,part)
    window(K,shell,part)
    filter_set(K,A,part)
