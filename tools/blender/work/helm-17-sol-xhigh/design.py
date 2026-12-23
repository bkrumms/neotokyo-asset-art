"""Rose Shades & Teal Pompadour.

The icon shows a forward rolled forelock above shaped pink lenses, a visible
lower face and two descending locks. The full sheet widened the lenses into a
single curtain and interpreted the hair as a shell. The profile's round sweep
and tail remain, with real rose glasses fitted beneath the strands.

In the front sheet the teal crown is about 220 px wide and rose section 240 px;
top to tail is 404 px, with lenses centered 180 px below the crest. The profile
holds its highest point aft of the front edge. Matched Y / half-width / Z fore
/ Z aft in game units are .27/.231/.287/-.239 at the lenses, .47/.211/.315/-.215
at the front roll, and .59/.150/.336/-.145 above the brow. The rear closes as
overlapping tapered hair, with two shorter side locks framing the jaw.
"""
import math

COVERS = 'hair'
SHADE = '#143b48'
OCEAN = '#1d5263'
TEAL = '#256a7e'
HIGHLIGHT = '#388395'
ROSE = '#bf536d'
ROSE_DARK = '#743144'
ROSE_EDGE = '#d98193'
INK = '#202632'
FIBER = 'Pompadour teal fiber'
OPTIC = 'Rose polished lenses'
FRAME = 'Rose hinge alloy'

ROLL = (
    (-.253,.005,.282,.055,.075),
    (-.224,.001,.346,.113,.139),
    (-.185,-.006,.374,.158,.172),
    (-.131,-.011,.405,.193,.176),
    (-.065,-.004,.434,.214,.171),
    (.009,.011,.455,.216,.163),
    (.087,.021,.484,.215,.146),
    (.162,.026,.515,.204,.132),
    (.227,.030,.530,.171,.119),
    (.279,.029,.547,.139,.105),
    (.317,.024,.561,.105,.089),
    (.340,.022,.574,.065,.066),
    (.350,.021,.578,.032,.042),
    (.356,.020,.581,.008,.012),
    (.357,.020,.582,.001,.001),
)


def roll_point(row,angle,depth=0):
    z,x,y,w,h = row
    return (x + (w+depth)*math.sin(angle),
            y + (h+depth)*math.cos(angle),
            z)


def strand(K,shell,part):
    # Continuous root with deliberately separated raised locks following the same roll.
    strips = []
    for r in ROLL:
        strips.append([roll_point(r,i*math.tau/42) for i in range(42)])
    K.solid(strips,[TEAL if i < 9 or i > 33 else OCEAN for i in range(42)],
            mat=FIBER,smooth=True)
    zones = (
        (-2.05,-1.80,-.27,OCEAN),(-1.78,-1.43,-.27,OCEAN),(-1.41,-1.07,-.26,TEAL),
        (-1.050,-.73,-.15,OCEAN),(-.705,-.39,-.06,TEAL),
        (-.36,-.010,.05,HIGHLIGHT),(.018,.367,.095,TEAL),
        (.391,.724,.20,OCEAN),(.74,1.05,.18,TEAL),(1.073,1.38,.27,OCEAN),
        (1.409,1.70,.30,TEAL),(1.73,2.03,.32,OCEAN)
    )
    for n,(a,b,shear,color) in enumerate(zones):
        rows = []
        portion = ROLL[1:]
        for i,r in enumerate(portion):
            v = i/(len(portion)-1)
            shape = max(0,math.sin(math.pi*v))**.42
            mid = (a+b)*.5 + shear*(v - .42)
            rows.append([roll_point(r,mid+(b-a)*.5*u*(.16+.84*shape),
                                    .0006+.010*shape*(1-.75*u*u))
                         for u in (-1,-.72,-.36,0,.36,.72,1)])
        shell(rows,color,lambda p:(-.028*p[0],-.019*(p[1]-.407),0),mat=FIBER)
        if n in (1,3,4,5,7):
            track = [r[2] for r in rows[1:-1]]
            K.sweep(track,[.00135*math.sin(math.pi*(i+.5)/len(track)) + .0003
                           for i in range(len(track))],
                    '#377b8d' if n in (3,4,5) else '#2d697a',
                    mat=FIBER,segments=5,hint=(0,1,0))
    part('Forward rolled teal pompadour and shaped strands')


def lock(K, points, radii, color):
    K.sweep(points,radii,color,mat=FIBER,segments=14,hint=(1,0,0))


def temples(K,shell,part):
    # A close scalp liner fills the exposed space behind the rolled crest.
    rows = []
    for j in range(14,0,-1):
        row = []
        for i in range(49):
            a = -math.pi + i*math.tau/48
            t = (1.11 + .40*(1 - math.cos(a)))*j/14
            row.append((.247*math.sin(t)*math.sin(a),
                        .279 + .261*math.cos(t),
                        -.010 + .263*math.sin(t)*math.cos(a)))
        rows.append(row)
    shell(rows,SHADE,lambda p:(-.044*p[0],-.043*(p[1]-.27),-.047*(p[2]+.01)),mat=FIBER)
    for side in (-1,1):
        lock(K,[(side*.126,.419,.096),(side*.190,.410,.099),
                (side*.217,.350,.055),(side*.227,.281,.041),
                (side*.219,.209,.038),(side*.211,.157,.051),
                (side*.204,.112,.087)],
             [(.020,.027),(.040,.045),(.044,.037),(.040,.035),
              (.035,.029),(.023,.020),(.001,.001)],TEAL)
        lock(K,[(side*.148,.395,-.042),(side*.205,.363,-.070),
                (side*.223,.285,-.090),(side*.218,.215,-.095),
                (side*.199,.149,-.087),(side*.174,.097,-.047)],
             [(.024,.032),(.039,.047),(.041,.046),(.040,.040),(.028,.029),(.001,.001)],OCEAN)
        lock(K,[(side*.110,.435,-.123),(side*.148,.371,-.170),
                (side*.152,.303,-.203),(side*.125,.228,-.219),
                (side*.121,.167,-.225),(side*.105,.123,-.210)],
             [(.033,.046),(.034,.053),(.044,.042),(.033,.036),(.021,.022),(.001,.001)],TEAL)
    lock(K,[(.004,.456,-.108),(.009,.379,-.200),(.005,.313,-.237),
            (-.005,.241,-.251),(-.021,.163,-.265),(-.032,.118,-.261)],
         [(.047,.059),(.057,.067),(.055,.057),(.052,.046),(.030,.030),(.001,.001)],OCEAN)
    part('Curled sideburns, scalp liner and tapered nape')


def lens_face(x,y,depth=0):
    return (x,y,.265 - .108*(x/.226)**2 - .009*((y-.273)/.073)**2 + depth)


def shade_panel(K,poly,center,rims,mat):
    vertices = []
    n = len(poly)
    faces = [list(reversed(range(n)))]
    palette = [rims[0][2]]
    for j,(scale,depth,color) in enumerate(rims):
        vertices.extend(K.V(lens_face(center[0]+scale*(x-center[0]),center[1]+scale*(y-center[1]),depth))
                        for x,y in poly)
        if not j:
            continue
        for i in range(n):
            k = (i+1)%n
            faces.append([(j-1)*n+i,(j-1)*n+k,j*n+k,j*n+i])
            palette.append(color)
    hub = len(vertices)
    vertices.append(K.V(lens_face(*center,rims[-1][1]+.004)))
    for i in range(n):
        faces.append([(len(rims)-1)*n+i,(len(rims)-1)*n+(i+1)%n,hub])
        palette.append(rims[-1][2])
    K.R.closed_solid(vertices,faces,palette,mat,'',True)


def glasses(K,A,part):
    for side in (-1,1):
        poly = [(side*x,y) for x,y in (
            (.005,.295),(.028,.319),(.102,.326),(.153,.323),(.199,.313),(.222,.287),
            (.221,.264),(.202,.236),(.174,.212),(.100,.212),(.035,.223),(.011,.241),(.005,.270)
        )]
        center = (side*.119,.272)
        shade_panel(K,poly,center,
                    ((.93,-.022,INK),(1,-.007,INK),(1,.006,ROSE_DARK),
                     (.93,.019,ROSE_EDGE),(.86,.018,ROSE_DARK)),FRAME)
        shade_panel(K,poly,center,
                    ((.881,.006,ROSE_DARK),(.899,.020,ROSE_DARK),(.852,.027,ROSE_EDGE),
                     (.69,.034,ROSE),(.38,.036,'#c25b75')),OPTIC)
        K.sweep([(side*.212,.293,.165),(side*.225,.292,.125),(side*.240,.285,.062),
                 (side*.235,.279,-.004),(side*.222,.260,-.057)],
                [(.015,.017),(.013,.015),(.011,.012),(.010,.011),(.009,.008)],
                '#2d3940',mat=FRAME,segments=10,hint=(0,1,0))
        f = A.plane((side*.222,.292,.118),(0,0,1),(0,1,0),(side,0,0))
        polygon = [(-.026,0),(-.015,.010),(.014,.010),(.025,.003),
                   (.019,-.012),(-.021,-.012)]
        A.panel(f,polygon,ROSE_DARK,'',top=.016,thick=.021,b=.003,mat=FRAME,edge=ROSE_EDGE)
    bridge = [(-.044,.305),(-.027,.313),(0,.310),(.027,.313),(.044,.305),
              (.033,.255),(.018,.244),(0,.252),(-.018,.244),(-.033,.255)]
    A.panel(lens_face,bridge,ROSE_DARK,'',top=.023,thick=.025,b=.003,mat=FRAME,edge=ROSE_EDGE)
    tint = [(-.029,.294),(-.015,.302),(0,.300),(.015,.302),(.029,.294),
            (.022,.264),(0,.262),(-.022,.264)]
    A.panel(lens_face,tint,ROSE,'',top=.031,thick=.011,b=.003,mat=OPTIC,edge=ROSE_EDGE)
    part('Wraparound rose glasses with shaped bridge and hinges')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER] = (.46,.10,None,0)
    K.R.MATERIALS[OPTIC] = (.123,.31,'#de5988',.027)
    K.R.MATERIALS[FRAME] = (.32,.37,None,0)
    strand(K,shell,part)
    temples(K,shell,part)
    glasses(K,A,part)
