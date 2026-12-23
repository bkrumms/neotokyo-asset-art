"""Violet Mic Shades.

Keep the icon's sweep of brown locks, violet eye shield, fitted receiver and
teal microphone. The Grok sheet's front and profile suggest fine corrugation
on the locks and a pinstriped lens. Its jaw armor extended well past the
icon's open face. Use a shallow teal brow and an open microphone headset.
Front sheet crest spans about 422 px across 489 px when measured to lock tips.
The wide visor spans about 278 px at its brow. The flattened receiver is
just behind the side edge. Matching sections Y / half-width / front / rear:
    .261 / .275 / .291 / -.230   violet eye shield and ears
    .391 / .250 / .222 / -.251   brown hairline and ear fin
    .513 / .190 / .245 / -.272   forward crest and rear locks
"""
import math

COVERS = 'hair'
FIBER = 'Violet headset swept fiber'
OPTIC = 'Violet pinstriped optic'
ALLOY = 'Violet mic anodized alloy'
INK = '#191f2b'
GUN = '#2a4651'
TEAL = '#3c6770'
SILVER = '#788e99'
BROWN = '#48272a'
ROOT = '#362126'
MID = '#583135'
LIGHT = '#684044'
LENS = '#917ccf'


def cap(K,shell):
    rows = []
    for j in range(16,0,-1):
        row = []
        for i in range(57):
            a = -math.pi + math.tau*i/56
            t = (1.10+.43*(1-math.cos(a)))*j/16
            row.append((.247*math.sin(t)*math.sin(a),.280+.262*math.cos(t),
                        -.015+.263*math.sin(t)*math.cos(a)))
        rows.append(row)
    shell(rows,ROOT,lambda p:(-.046*p[0],-.044*(p[1]-.28),-.047*(p[2]+.015)),mat=FIBER)
    K.ball((0,.539,-.015),(.026,.008,.026),ROOT,mat=FIBER,segments=14,rings=8)


def textured_lock(K, controls, width, height, color, shade, chopped=False):
    a,b,c,d = map(K.V,controls)
    rings = []
    sections = 22 if chopped else 17
    for j in range(sections):
        t = j/(sections-1)
        f = 1-t
        p = f**3*a + 3*f*f*t*b + 3*f*t*t*c + t**3*d
        tangent = (f*f*(b-a)+2*f*t*(c-b)+t*t*(d-c)).normalized()
        away = p-K.V((0,.265,-.013))
        vertical = (away - tangent*tangent.dot(away)).normalized()
        across = tangent.cross(vertical).normalized()
        thick = (.31 + 1.65*math.sin(math.pi*t*.84))*(1-t)**.78 + .008
        if chopped:
            thick *= 1 + .047*math.sin(j*math.pi*.83)
        rings.append([p+thick*(width*math.sin(i*math.tau/11)*across
                                + height*math.cos(i*math.tau/11)*vertical)
                      for i in range(11)])
    K.solid(rings,[shade,shade,color,color,ROOT,ROOT,ROOT,color,color,shade,shade],
            mat=FIBER,smooth=True)


def hair(K,shell,part):
    cap(K,shell)
    for i in range(-3,4):
        side = i/3
        jitter=math.sin(i*1.92)
        controls = (
            (.148*side,.389+.022*abs(side)+.010*jitter,.192-.038*abs(side)),
            (.173*side+.004,.570-.065*abs(side),.193-.029*side),
            (.187*side+.023,.646-.072*abs(side),-.004+.034*jitter),
            (.203*side+.053,.582-.055*abs(side)+.034*jitter,-.245+.054*abs(side)+.035*jitter),
        )
        textured_lock(K,controls,.056-.010*abs(side),.039,
                      BROWN if i%2 else MID,LIGHT)
    for i,side in enumerate((-.86,-.42,.05,.46,.83)):
        textured_lock(K,((.172*side,.377+.012*math.sin(i),.191-.027*abs(side)),
                         (.185*side,.462,.221-.062*abs(side)),
                         (.231*side,.512,.068),(.250*side+.026,.454+.016*i,-.152-.026*i)),
                      .046,.029,BROWN,MID)
    for side in (-1,1):
        for i in range(5):
            q = i/4
            controls = (
                (side*(.139+.040*q),.397+.040*q,.143-.085*q),
                (side*(.233+.011*q),.466+.006*q,.085-.123*q),
                (side*(.240-.060*q),.388+.024*q,-.146-.091*q),
                (side*(.205-.080*q),.223-.064*q,-.213-.072*q),
            )
            textured_lock(K,controls,.031,.033,BROWN,MID,chopped=True)
        for i in range(3):
            z=.163-.074*i
            textured_lock(K,((side*(.103+.026*i),.463+.015*i,z+.014),
                             (side*(.164+.028*i),.455,z+.038),
                             (side*(.227+.016*i),.387,z+.018),
                             (side*(.238+.006*i),.325-.012*i,z-.034)),
                          .032,.030,BROWN,MID,chopped=True)
    for i in range(3):
        x = (i-1)*.076
        textured_lock(K,((x,.487,-.139),(x*1.2,.474,-.239),
                         (x*1.13,.310,-.282),(x*.74+.006,.154,-.265)),
                      .040,.038,ROOT,BROWN,chopped=True)
    part('Sculpted brown sweep and textured rear locks')


def face(x,y,d=0):
    return (x,y,.282-.125*(x/.229)**2-.007*((y-.276)/.074)**2+d)


def lenses(scale,d,rows=16,cols=32):
    grid = []
    for j in range(rows+1):
        v = j/rows
        row = []
        for i in range(cols+1):
            u = 2*i/cols-1
            top = .323 + .031*min(1,max(0,(abs(u)-.26)/.51))-.009*abs(u)**8
            low = .217+.038*abs(u)**2+.018*abs(u)**8
            x = u*(.220-.017*v**5-.009*(1-v)**7)
            row.append(face(x*scale,.275+(top*(1-v)+low*v-.275)*scale,d))
        grid.append(row)
    return grid


def perimeter(grid):
    return grid[0] + [r[-1] for r in grid[1:]] + grid[-1][-2::-1] + [
        r[0] for r in grid[-2:0:-1]
    ]


def shades(K,A,shell,part):
    shell(lenses(1.077,.006),INK,(0,0,-.041),mat=ALLOY)
    glass = lenses(1,.026,24,44)
    shell(glass,LENS,(0,0,-.020),mat=OPTIC)
    track = perimeter(lenses(1.023,.020))
    K.sweep(track+track[:1],.0048,'#55527d',mat=ALLOY,segments=7)
    brow = [(-.227,.336),(-.203,.368),(-.161,.387),(-.095,.378),(-.064,.347),
            (-.026,.344),(.026,.344),(.064,.347),(.095,.378),(.161,.387),
            (.203,.368),(.227,.336),(.164,.354),(.079,.336),(.041,.321),
            (-.041,.321),(-.079,.336),(-.164,.354)]
    A.panel(face,brow,GUN,'',top=.023,thick=.033,b=.004,mat=ALLOY,edge=SILVER)
    for side in (-1,1):
        plate = [(side*x,y) for x,y in (
            (.102,.361),(.127,.374),(.163,.375),(.190,.361),(.159,.355)
        )]
        A.panel(face,plate,TEAL,'',top=.026,thick=.011,b=.002,mat=ALLOY,edge='#62858b')
    optic=part('Violet pinstriped glass and teal temple brow')
    mesh=optic.data
    tint=mesh.color_attributes['Col'].data
    code=mesh.materials.find(OPTIC)
    for p in mesh.polygons:
        if p.material_index!=code:
            continue
        for loop in p.loop_indices:
            x,_,y=mesh.vertices[mesh.loops[loop].vertex_index].co
            y-=.022*(x/.225)**2
            bands=.95+.035*math.cos(y*math.pi*180)+.024*math.cos(y*math.pi*65)
            r,g,b,a=tint[loop].color
            tint[loop].color=(r*bands,g*bands,b*bands,a)


def mic(K,A,part):
    for side in (-1,1):
        p = K.V((side*.233,.272,.015))
        outward = K.V((side,.005,.21)).normalized()
        def at(depth):
            return p+outward*depth
        for a,b,r0,r1,color in ((-.020,.006,.087,.087,INK),(.001,.019,.078,.077,GUN),
                                (.015,.033,.067,.062,TEAL),(.030,.043,.049,.044,GUN),
                                (.041,.046,.035,.032,'#436168')):
            K.rod(at(a),at(b),r0,r1,color,mat=ALLOY,segments=18,bevel=.0025,edge=SILVER)
        K.torus(at(.032),outward,.054,.0035,SILVER,mat=ALLOY,count=22,segments=6)
        K.sweep([(side*.210,.320,.154),(side*.233,.313,.114),(side*.245,.288,.069),at(.002)],
                [(.015,.018),(.018,.021),(.022,.025),(.025,.025)],GUN,
                mat=ALLOY,segments=9,hint=(0,1,0))
        f = A.plane((side*.243,0,0),(0,0,1),(0,1,0),(side,0,0))
        wing = ((.082,.315),(.099,.351),(.070,.370),(.006,.344),(-.033,.299),(.028,.289))
        A.panel(f,wing,TEAL,'',top=.007,thick=.031,b=.005,mat=ALLOY,edge=GUN)
    part('Fitted teal receivers and temple hinges')

    path = [K.V(p) for p in (
        (-.247,.224,.023),(-.247,.185,.053),(-.230,.158,.101),(-.206,.129,.158),
        (-.165,.115,.218),(-.126,.117,.249),(-.099,.121,.264))]
    K.sweep(path,[.019,.018,.013,.010,.009,.008,.008],GUN,mat=ALLOY,segments=11,hint=(0,1,0))
    for i in range(4):
        a,b = [path[0].lerp(path[1],.08+i*.18+t) for t in (0,.094)]
        K.rod(a,b,.020,.020,INK,mat=ALLOY,segments=10,bevel=.002)
    q = path[-1]
    fore = (q-path[-2]).normalized()
    up = (K.V((0,1,0))-fore*fore.y).normalized()
    f = A.plane(q,fore,up,fore.cross(up))
    housing = ((-.025,-.011),(-.019,-.018),(.024,-.018),(.033,-.009),
               (.033,.009),(.024,.017),(-.019,.017),(-.025,.011))
    A.panel(f,housing,GUN,'',top=.015,thick=.031,b=.005,mat=ALLOY,edge=SILVER)
    for x in (-.001,.006,.013,.020):
        A.panel(f,A.rect(x,0,.0032,.015),INK,'',top=.016,thick=.004,b=.001,mat=ALLOY)
    part('Teal wraparound boom and microphone')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER] = (.58,.05,None,0)
    K.R.MATERIALS[ALLOY] = (.34,.43,None,0)
    K.R.MATERIALS[OPTIC] = (.141,.30,'#8e76cb',.041)
    shader=K.R.material(FIBER).node_tree.nodes['Principled BSDF']
    shader.inputs['Specular IOR Level'].default_value=.29
    hair(K,shell,part)
    shades(K,A,shell,part)
    mic(K,A,part)
