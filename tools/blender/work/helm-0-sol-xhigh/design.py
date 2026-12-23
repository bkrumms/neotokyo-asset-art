"""Teal Sweep Comms. The item sprite has blue goggles, a mic and an open face.

The sheet's front silhouette is 375 by 469 px with the crest first 201 px.
Its profile sweeps 315 px back from the forelock, with the tip above the cup.
The sheet replaced the lower face and glasses with a sealed silver mask. This
build keeps the silver brow, teal locks and indigo fins and fits an open headset
to the Citizen. The rear connects both cups behind the nape with room for locks.
Matched game sections give Y, half width, front Z, rear Z:
    glasses and cups  .277   .286   .291  -.238
    brow and fins     .380   .253   .229  -.252
    crest shoulders   .483   .190   .181  -.272
    crest tips        .598   .114   .019  -.302
"""
import math

COVERS = 'hair'
TEAL = '#226e74'
SHADE = '#16474e'
INK = '#191e2a'
GUN = '#303b4a'
SILVER = '#9aa8b7'
PEWTER = '#5e6f80'
NAVY = '#263e67'
BLUE = '#768fcb'
FIBER = 'Teal swept fiber'
ALLOY = 'Comms anodized alloy'
OPTIC = 'Comms blue optics'


def brow_face(x, y, depth=0):
    return (x, y, .258 - .121*(x/.234)**2 - .26*(y - .315) + depth)


def eye_face(x, y, depth=0):
    return (x, y, .285 - .117*(x/.228)**2 - .006*(y - .270)**2/.064**2 + depth)


def cap_point(a, t, depth=0):
    # Low behind the ears, high at the center of the forehead.
    phi = (1.12 + .44*(1 - math.cos(a)))*t
    return ((.248 + depth)*math.sin(phi)*math.sin(a),
            .279 + (.261 + depth)*math.cos(phi),
            -.011 + (.264 + depth)*math.sin(phi)*math.cos(a))


def hair_lock(K, sections, shade, main, highlight):
    """A swept wedge with sloping shoulders and a sharp end hidden at its root."""
    rings = []
    for x,y,z,width,rise,bank in sections:
        profile = (
            (-1,-.13),(-.83,.24),(-.48,.76),(-.13,1),
            (.28,.87),(.62,.54),(1,-.13),(.78,-.39),
            (.21,-.56),(-.42,-.52),(-.82,-.37),
        )
        rings.append([(x + width*u, y + rise*v + width*u*bank, z) for u,v in profile])
    K.solid(rings, [shade, main, highlight, highlight, main, main, shade,
                    shade, shade, shade, shade], mat=FIBER, smooth=True)


def hair(K, shell, part):
    rows = [[cap_point(-math.pi + i*math.tau/72, j/20)
             for i in range(73)] for j in range(20,0,-1)]
    shell(rows, '#26656c', lambda p: tuple((v-c)*-.058 for v,c in zip(p,(0,.279,-.011))), mat=FIBER)
    K.ball((0,.537,-.011),(.028,.008,.028),'#26656c',mat=FIBER,segments=14,rings=8)

    hair_lock(K, (
        (-.029,.405,.174,.018,.012,-.11),(-.029,.421,.184,.034,.023,-.11),
        (-.026,.461,.164,.045,.028,-.08),
        (-.021,.503,.128,.052,.030,-.02),(-.021,.540,.078,.052,.034,.01),
        (-.012,.565,.020,.053,.037,.03),(.003,.579,-.056,.050,.033,-.03),
        (.023,.583,-.138,.041,.025,-.01),(.058,.586,-.210,.028,.019,0),
        (.080,.592,-.269,.014,.009,.01),(.093,.592,-.301,.001,.001,0)
    ), SHADE, TEAL, '#368a8f')
    for side in (-1,1):
        hair_lock(K, tuple((side*x,y - (.010 if side < 0 else 0),z,w,r,side*b)
                           for x,y,z,w,r,b in (
            (.054,.405,.176,.017,.012,-.32),(.058,.423,.179,.033,.020,-.32),
            (.070,.457,.157,.047,.030,-.32),
            (.084,.492,.103,.049,.035,-.30),(.098,.515,.043,.049,.038,-.33),
            (.112,.523,-.027,.049,.037,-.30),(.126,.526,-.093,.039,.033,-.26),
            (.142,.526,-.161,.031,.027,-.27),(.160,.529,-.232,.018,.015,-.26),
            (.174,.531,-.272,.002,.002,0)
        )), SHADE, '#226b75', '#34878e')
        hair_lock(K, tuple((side*x,y,z,w,r,side*b) for x,y,z,w,r,b in (
            (.123,.371,.153,.023,.013,-.57),(.127,.388,.164,.037,.022,-.57),
            (.146,.414,.131,.047,.025,-.52),
            (.170,.439,.076,.047,.031,-.49),(.192,.453,.003,.040,.034,-.46),
            (.201,.454,-.066,.039,.028,-.42),(.206,.453,-.129,.033,.021,-.38),
            (.215,.452,-.190,.021,.016,-.34),(.221,.450,-.232,.002,.002,0)
        )), '#144852', '#236b75', '#308086')
        # The lower locks curve down below the rear attachment, like the icon.
        for i,(z,end) in enumerate(((-.101,.094),(-.157,.058),(-.194,.099))):
            pts = [(side*(.143 - .012*i),.392,z + .044),
                   (side*(.197 - .022*i),.290,z),
                   (side*(.194 - .025*i),.214,z - .018),
                   (side*(.173 - .030*i),.143,z - .015),
                   (side*(.151 - .032*i),end,z + .017)]
            K.sweep(pts, [(.018,.025),(.038,.052),(.033,.042),(.022,.027),(.001,.001)],
                    '#236a73' if i == 1 else '#1e6069', mat=FIBER, segments=10, hint=(1,0,0))
    for x, y in ((-.081,.164),(-.005,.136),(.064,.147)):
        K.sweep([(x*.8,.471,-.115),(x,.407,-.204),(x*1.16 + .028,.319,-.242),
                 (x*.93 + .033,.234,-.250),(x*.87 + .030,y,-.227)],
                [(.025,.024),(.030,.036),(.030,.041),(.022,.033),(.001,.001)],
                '#205d65' if x < 0 else '#22646c', mat=FIBER, segments=10)
    part('Swept teal crest with shaped nape locks')


def chamfer(K, mapper, outline, center, rings, material, smooth=False):
    """Offset the perimeter in its drawing plane, then form a sealed beveled solid."""
    x0,y0 = center
    sections = [[mapper(x0 + (x - x0)*scale, y0 + (y - y0)*scale, depth)
                 for x,y in outline] for scale,depth,_ in rings]
    n = len(outline)
    faces = [list(reversed(range(n)))]
    colors = [rings[0][2]]
    for i in range(1,len(rings)):
        for j in range(n):
            k = (j + 1) % n
            faces.append([(i-1)*n+j,(i-1)*n+k,i*n+k,i*n+j])
            colors.append(rings[i][2])
    vertices = [K.V(v) for row in sections for v in row]
    hub = len(vertices)
    vertices.append(K.V(mapper(x0,y0,rings[-1][1] + .002)))
    base = (len(rings) - 1)*n
    for j in range(n):
        faces.append([base+j,base+(j+1)%n,hub])
        colors.append(rings[-1][2])
    K.R.closed_solid(vertices, faces, colors, material, '', smooth)


def glasses(K, A, part):
    for side in (-1,1):
        outline = [(side*x,y) for x,y in (
            (.014,.301),(.043,.334),(.132,.339),(.189,.327),(.218,.307),
            (.226,.280),(.200,.236),(.167,.213),(.079,.211),(.047,.223),(.018,.253)
        )]
        center = (side*.120,.273)
        chamfer(K,eye_face,outline,center,
                ((.91,-.028,INK),(1,-.008,INK),(1,.009,GUN),
                 (.93,.018,'#4f6489'),(.76,.015,GUN)),ALLOY)
        chamfer(K,eye_face,outline,center,
                ((.89,.007,INK),(.89,.019,'#4b6195'),(.83,.026,'#a9bfe9'),
                 (.72,.031,BLUE),(.41,.035,'#7895cd')),OPTIC)
        brow = [(side*x,y) for x,y in (
            (.008,.331),(.035,.360),(.067,.361),(.110,.392),(.155,.383),
            (.211,.359),(.225,.327),(.206,.316),(.173,.329),(.112,.338),(.049,.335)
        )]
        chamfer(K,brow_face,brow,(side*.109,.349),
                ((1,-.013,INK),(1,.007,GUN),(.95,.015,PEWTER),
                 (.87,.019,SILVER),(.64,.023,'#8494aa')),ALLOY)
        shoulder = [(side*x,y) for x,y in (
            (.191,.342),(.218,.350),(.245,.322),(.243,.287),
            (.223,.274),(.207,.289)
        )]
        def joint(x,y,d):
            return (x,y,.132 - .85*(abs(x)-.191) + d)
        A.panel(joint,shoulder,GUN,'',top=.016,thick=.038,b=.005,mat=ALLOY,edge=PEWTER)
        K.sweep([(side*.209,.310,.177),(side*.235,.302,.124),(side*.248,.301,.070),
                 (side*.249,.297,.038)], [(.015,.023),(.014,.025),(.016,.025),(.015,.020)],
                GUN, mat=ALLOY, segments=8, hint=(0,1,0))
    bridge = [(-.043,.322),(-.022,.337),(0,.331),(.022,.337),(.043,.322),
              (.028,.292),(.015,.298),(0,.301),(-.015,.298),(-.028,.292)]
    A.panel(eye_face,bridge,GUN,'',top=.032,thick=.031,b=.0035,mat=ALLOY,edge=PEWTER)
    A.panel(brow_face,[(-.038,.357),(-.021,.352),(.021,.352),(.038,.357),
                       (.027,.333),(-.027,.333)],
            PEWTER,'',top=.033,thick=.021,b=.004,mat=ALLOY,edge=SILVER)
    part('Open silver brow and twin faceted blue goggles')


def ear_set(K, A, shell, part):
    housing = ((.090,.319),(.070,.353),(.030,.369),(-.036,.365),(-.089,.328),
               (-.104,.266),(-.083,.219),(-.032,.197),(.027,.212),(.077,.236))
    inner = ((.051,.317),(.031,.342),(-.024,.342),(-.067,.314),(-.074,.265),
             (-.052,.236),(-.012,.224),(.030,.243),(.060,.276))
    fin = ((-.010,.344),(-.053,.390),(-.127,.443),(-.200,.481),(-.237,.482),
           (-.243,.456),(-.204,.434),(-.167,.404),(-.117,.349),(-.066,.319))
    for side in (-1,1):
        mount = A.plane((side*.237,0,0),(0,0,1),(0,1,0),(side,0,0))
        def pivot(z,y,d):
            return (side*(.229 - .041*(abs(z)/.240)**2 + d),y,z)
        chamfer(K,pivot,fin,(-.124,.399),
                ((1,-.010,INK),(1,.009,INK),(.96,.017,NAVY),
                 (.87,.024,'#415b85'),(.64,.025,NAVY)),ALLOY)
        chamfer(K,mount,housing,(-.001,.284),
                ((1,-.020,INK),(1,.004,INK),(.97,.016,GUN),
                 (.87,.030,PEWTER),(.72,.031,GUN)),ALLOY)
        chamfer(K,mount,inner,(-.012,.284),
                ((1,.024,INK),(1,.032,PEWTER),(.91,.041,SILVER),
                 (.78,.045,'#54747b'),(.50,.046,'#3e5f6a')),ALLOY)
        insert = ((-.079,.319),(-.068,.321),(-.069,.280),(-.079,.267),(-.087,.276))
        A.panel(mount,insert,INK,'',top=.034,thick=.009,b=.002,mat=ALLOY,edge=GUN)
        for y in (.249,.264,.279):
            K.sweep([mount(.073,y,.012),mount(.075,y+.003,.020),mount(.070,y+.008,.025)],
                    .0028,INK,mat='rubber',segments=6)
        accent = ((.045,.242),(.065,.257),(.068,.241),(.052,.220),(.035,.218))
        A.panel(mount,accent,'#7d4249','',top=.032,thick=.019,b=.002,mat=ALLOY,edge='#a7666c')

    rows = []
    for dv,d in ((-.016,0),(-.011,.008),(.008,.008),(.014,0)):
        row = []
        for i in range(49):
            a = math.radians(82 + i*196/48)
            row.append(((.225+d)*math.sin(a), .266 + dv - .011*math.cos(a),
                        -.012 + (.236+d)*math.cos(a)))
        rows.append(row)
    shell(rows,GUN,lambda p:(-.014*p[0]/.23,0,-.014*p[2]/.23),mat=ALLOY)
    part('Indigo ear fins, anodized receivers and rear bridge')

    points = [(-.263,.250,.061),(-.271,.214,.083),(-.271,.177,.102),
              (-.250,.140,.147),(-.219,.113,.197),(-.176,.111,.234),(-.126,.123,.256)]
    K.sweep(points,[.015,.013,.010,.009,.0085,.0085,.0085],INK,
            mat='rubber',segments=10,hint=(0,0,1))
    p,q = map(K.V,points[:2])
    for i in range(5):
        a,b = p.lerp(q,.09+i*.143),p.lerp(q,.16+i*.143)
        K.rod(a,b,.016,.016,GUN,mat=ALLOY,segments=10,bevel=.0013)
    p,q = map(K.V,points[-2:])
    u = (q-p).normalized()
    v = (K.V((0,1,0)) - u*u.y).normalized()
    f = A.plane(q,u,v,u.cross(v))
    capsule = ((-.021,-.010),(-.014,-.015),(.026,-.015),(.037,-.008),
               (.037,.008),(.026,.014),(-.015,.014),(-.022,.010))
    A.panel(f,capsule,INK,'',top=.014,thick=.031,b=.006,mat=ALLOY,edge=GUN)
    for u0 in (-.002,.006,.014,.022,.030):
        K.sweep([f(u0,-.006,.015),f(u0,.007,.015)],.0014,PEWTER,mat='steel',segments=6)
    part('Isolated microphone boom and capsule')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER] = (.48,.10,None,0)
    K.R.MATERIALS[ALLOY] = (.30,.47,None,0)
    K.R.MATERIALS[OPTIC] = (.15,.32,'#5f8ddb',.024)
    shader = K.R.material(OPTIC).node_tree.nodes['Principled BSDF']
    shader.inputs['Coat Weight'].default_value = .25
    shader.inputs['Coat Roughness'].default_value = .12
    hair(K,shell,part)
    glasses(K,A,part)
    ear_set(K,A,shell,part)
