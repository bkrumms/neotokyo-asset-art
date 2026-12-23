"""Jade Mane Half-Mask. A sea-green swept mane sits above a clay-red mask.

The 82 by 100 px icon leaves a dark eye slit above the modeled grin. The sheet's
large view spans about 425 px across the mane, with five main curved plumes.
The lower red armor begins just below the brow and closes in a dark nape
housing. Keep the green hue and narrower lower outline of the icon.
Matched Y / half-width / front / rear:
    .145 / .208 / .313 / -.230   clay cheeks, grille and lined nape
    .306 / .247 / .291 / -.260   silver brow and curved optics
    .460 / .251 / .223 / -.249   jade roots and sweep along the temples
"""
import math

COVERS = 'hair'
FIBER = 'Jade combed fiber'
ALLOY = 'Half-mask graphite alloy'
CLAY = 'Half-mask red composite'
OPTIC = 'Half-mask smoked optic'
INK = '#20242a'
GUN = '#38434b'
PANEL = '#4f5c64'
SILVER = '#a5aaab'
RED = '#97483a'
LIGHT = '#bd604d'
RED_DARK = '#68342d'
JADE = '#4a8069'
PALE = '#a6c7a7'
ROOT = '#274c44'


def comb(K,points,width,height,color,accent):
    a,b,c,d = map(K.V,points)
    rows = []
    profile = ((-1,-.06),(-.81,.43),(-.57,.75),(-.29,.94),(-.08,1),
               (.16,.96),(.40,.85),(.64,.63),(.83,.37),(1,-.06),
               (.58,-.35),(-.06,-.48),(-.73,-.28))
    for j in range(15):
        t = j/14
        f = 1-t
        p = f**3*a+3*f*f*t*b+3*f*t*t*c+t**3*d
        if p.z < -.186 and p.y < .426:
            settle=min(1,max(0,(.426-p.y)/.084))
            settle=settle*settle*(3-2*settle)
            limit=-.025-.286*math.sqrt(max(.10,1-(p.x/.267)**2))
            p.z+=(min(p.z,limit)-p.z)*settle
        axis = (f*f*(b-a)+2*f*t*(c-b)+t*t*(d-c)).normalized()
        outward = p-K.V((0,.278,-.012))
        normal = (outward-axis*axis.dot(outward)).normalized()
        across = axis.cross(normal).normalized()
        taper = .008 + (1-t)**.79*(.70 + .90*math.sin(math.pi*t))
        rows.append([p+taper*(u*width*across+v*height*normal) for u,v in profile])
    K.solid(rows,[ROOT,color,color,accent,accent,color,color,color,color,
                  ROOT,ROOT,ROOT,ROOT],mat=FIBER,smooth=True)


def foundation(K,shell,part):
    arcs = [-math.pi+math.tau*i/56 for i in range(57)]
    rows=[]
    for j in range(17,0,-1):
        row=[]
        for a in arcs:
            t = (1.19 + .323*(1-math.cos(a)))*j/17
            row.append((.247*math.sin(t)*math.sin(a),
                        .281+.262*math.cos(t),-.014+.265*math.sin(t)*math.cos(a)))
        rows.append(row)
    shell(rows,ROOT,lambda p:(-.04*p[0],-.04*(p[1]-.281),-.04*(p[2]+.014)),mat=FIBER)
    K.ball((0,.540,-.014),(.027,.011,.025),ROOT,mat=FIBER,segments=14,rings=8)
    locks = (
        (((-.104,.406,.186),(-.138,.547,.205),(-.127,.670,.064),(-.162,.656,-.140)),.078,.038),
        (((-.047,.410,.199),(-.062,.553,.230),(-.045,.682,.082),(-.059,.644,-.194)),.081,.037),
        (((.018,.408,.205),(.021,.553,.208),(.051,.639,.121),(.070,.620,-.230)),.079,.039),
        (((.082,.408,.192),(.131,.545,.203),(.224,.556,.113),(.263,.441,-.120)),.080,.042),
        (((.125,.404,.158),(.202,.507,.172),(.277,.483,.129),(.300,.327,.050)),.071,.038),
        (((.168,.399,.096),(.258,.435,.121),(.306,.365,.111),(.285,.228,.040)),.058,.033),
        (((.117,.465,-.033),(.231,.532,-.063),(.297,.381,-.157),(.241,.278,-.208)),.071,.037),
        (((.036,.466,-.086),(.088,.572,-.125),(.194,.456,-.215),(.152,.261,-.242)),.058,.036),
        (((-.096,.467,-.063),(-.198,.507,-.132),(-.189,.348,-.254),(-.129,.215,-.228)),.059,.036),
        (((-.159,.414,.038),(-.238,.427,.016),(-.253,.357,-.114),(-.209,.234,-.183)),.045,.030),
        (((.008,.513,-.094),(.017,.510,-.212),(.058,.382,-.275),(.022,.233,-.271)),.052,.033),
        (((-.073,.495,-.131),(-.054,.483,-.251),(-.015,.347,-.278),(-.057,.218,-.284)),.045,.030),
        (((.118,.465,-.097),(.165,.468,-.202),(.147,.342,-.278),(.098,.219,-.263)),.049,.034),
    )
    for i,(points,w,h) in enumerate(locks):
        comb(K,points,w,h,JADE if i < 6 else '#3e715d',PALE if i < 6 else '#6b9d83')
    part('Layered green mane and tapered pale highlights')


def wrap(x,y,d=0):
    return (x,y,.277-.130*(x/.243)**2-.015*((y-.271)/.160)**2+d)


def mask_face(x,y,d=0):
    return (x,y,.290-.123*(x/.235)**2-.024*((y-.152)/.150)**2+d)


def guards(K,A,shell,part):
    arcs = [math.radians(57+i*246/54) for i in range(55)]
    for y,h,w,r in ((.174,.066,.221,.239),(.247,.071,.249,.267),(.326,.075,.253,.270)):
        rows = [[((w+d)*math.sin(a),y+dv-.019*math.cos(a),
                  -.013+(r+d)*math.cos(a)) for a in arcs]
                for dv,d in ((-h/2,-.005),(-h*.40,.004),(h*.35,.010),(h/2,0))]
        shell(rows,GUN,lambda p:(-.045*p[0],0,-.046*(p[2]+.013)),mat=ALLOY)
    for s in (-1,1):
        f=lambda z,y,d:(s*(.249-.040*(z/.230)**2+d),y,z)
        side = ((.126,.373),(.042,.405),(-.033,.386),(-.121,.326),(-.132,.221),
                (-.066,.145),(.004,.124),(.079,.164),(.149,.223),(.166,.310))
        A.panel(f,side,INK,'',top=.010,thick=.049,b=.006,mat=ALLOY,edge=GUN)
        inset = ((.141,.318),(.120,.351),(.042,.365),(-.021,.345),(-.058,.276),
                 (-.032,.227),(.041,.227),(.094,.259))
        A.panel(f,inset,RED_DARK,'',top=.020,thick=.021,b=.005,mat=CLAY,edge=RED)
        seam = ((.086,.204),(.051,.224),(-.048,.218),(-.072,.181),(-.048,.156),
                (.023,.151),(.067,.176))
        A.panel(f,seam,GUN,'',top=.017,thick=.016,b=.0035,mat=ALLOY,edge=PANEL)
        jaw=((.122,.235),(.163,.239),(.205,.211),(.234,.165),(.247,.117),
             (.226,.082),(.202,.093),(.175,.139),(.149,.160),(.112,.174))
        def lower(z,y,d):
            return (s*(.237-.64*max(0,z-.114)-.22*max(0,.20-y)+d),y,z)
        A.panel(lower,jaw,GUN,'',top=.019,thick=.062,b=.004,mat=ALLOY,edge=PANEL)
    f=A.plane((-.077,.258,-.284),(1,0,0),(0,1,0),(0,0,-1))
    A.panel(f,[(-.045,-.023),(.038,-.024),(.048,-.013),(.047,.017),
               (.037,.026),(-.041,.025),(-.047,.012)],
            INK,'',top=.020,thick=.034,b=.004,mat=ALLOY,edge=PANEL)
    A.panel(f,A.rect(0,0,.062,.024),PANEL,'',top=.023,thick=.012,b=.003,mat=ALLOY,edge=SILVER)
    K.rod(f(-.020,0,.026),f(.010,0,.026),.0038,.0033,GUN,
          mat=ALLOY,segments=9,bevel=.0012)
    part('Fitted graphite nape guard and red temple plates')


def visor(K,A,shell,part):
    grid = []
    for i in range(16):
        u = 2*i/15-1
        x = .222*u
        top = .325 + .021*abs(u)**1.5
        low = .243+.024*abs(u)**2 + .011*max(0,1-abs(u)*4)
        grid.append([wrap(x,low+(top-low)*t,.018+.012*math.sin(math.pi*t))
                     for t in (0,.17,.38,.61,.83,1)])
    shell(grid,'#30344c',(0,0,-.030),mat=OPTIC)
    for s in (-1,1):
        brow = [(s*x,y) for x,y in (
            (.003,.313),(.020,.378),(.078,.386),(.126,.410),(.186,.400),
            (.226,.373),(.229,.341),(.194,.353),(.166,.334),(.087,.335),(.033,.311)
        )]
        A.panel(wrap,brow,SILVER,'',top=.023,thick=.038,b=.006,mat=ALLOY,edge='#c7cbca')
        slit = [(s*x,y) for x,y in ((.097,.371),(.107,.381),(.153,.389),(.175,.382),(.130,.365))]
        A.panel(wrap,slit,'#5d6467','',top=.026,thick=.009,b=.0014,mat=ALLOY)
    part('Smoked eye slit and segmented silver brow')


def muzzle(K,A,part):
    base = [(-.218,.219),(-.187,.267),(-.114,.246),(-.063,.246),(0,.265),
            (.063,.246),(.114,.246),(.187,.267),(.218,.219),(.185,.161),(.150,.098),
            (.104,.040),(.059,.018),(-.059,.018),(-.104,.040),(-.150,.098),(-.185,.161)]
    A.panel(mask_face,base,INK,'',top=.008,thick=.073,b=.007,mat=ALLOY,edge=GUN)
    for s in (-1,1):
        cheek = [(s*x,y) for x,y in (
            (.021,.224),(.072,.246),(.115,.232),(.160,.254),(.204,.245),
            (.205,.210),(.178,.179),(.155,.166),(.141,.114),(.113,.074),
            (.088,.070),(.083,.108),(.105,.150),(.062,.180),(.020,.191)
        )]
        A.panel(mask_face,cheek,RED,'',top=.025,thick=.025,b=.006,mat=CLAY,edge=LIGHT)
        slot = [(s*x,y) for x,y in ((.134,.193),(.158,.211),(.171,.209),(.159,.193),(.143,.180))]
        A.panel(mask_face,slot,RED_DARK,'',top=.031,thick=.008,b=.0015,mat=CLAY)
    nose = [(-.075,.199),(-.043,.218),(-.027,.252),(0,.266),(.027,.252),(.043,.218),
            (.075,.199),(.057,.167),(.021,.173),(0,.167),(-.021,.173),(-.057,.167)]
    A.panel(mask_face,nose,LIGHT,'',top=.040,thick=.035,b=.006,mat=CLAY,edge='#c46a54')
    grin = [(-.104,.165),(-.062,.162),(0,.143),(.062,.162),(.104,.165),(.101,.110),
            (.065,.064),(0,.057),(-.065,.064),(-.101,.110)]
    A.panel(mask_face,grin,INK,'',top=.029,thick=.026,b=.004,mat=ALLOY,edge=GUN)
    lower = [(-.107,.121),(-.080,.096),(-.051,.077),(0,.074),(.051,.077),(.080,.096),
             (.107,.121),(.094,.060),(.064,.035),(0,.025),(-.064,.035),(-.094,.060)]
    A.panel(mask_face,lower,RED,'',top=.042,thick=.032,b=.006,mat=CLAY,edge=LIGHT)
    for s in (-1,1):
        tooth = [(s*x,y) for x,y in ((.062,.099),(.072,.091),(.088,.106),(.090,.128),(.079,.113))]
        A.panel(mask_face,tooth,'#8a9396','',top=.046,thick=.013,b=.0025,mat=ALLOY,edge=SILVER)
    part('Sculpted red half-mask with recessed grin')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER] = (.49,.11,None,0)
    K.R.MATERIALS[ALLOY] = (.34,.43,None,0)
    K.R.MATERIALS[CLAY] = (.57,.19,None,0)
    K.R.MATERIALS[OPTIC] = (.158,.27,None,0)
    foundation(K,shell,part)
    guards(K,A,shell,part)
    visor(K,A,shell,part)
    muzzle(K,A,part)
