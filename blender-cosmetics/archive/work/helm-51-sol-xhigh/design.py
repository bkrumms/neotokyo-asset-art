"""Windswept Gold Locks. Keep the icon's long swept silhouette and short hooks.

The icon is 104 by 70 px, with the main sweep running about 80 px and the
small cyan pendant tucked beneath it. The sheet's left view spans 470 by 384 px
including the pendant. Its high part and side hooks close into overlapping
strands at the rear. This build uses fine golden strands in that silhouette,
without the sheet's heavy metallic shell and segmented plates.
Matched sections Y / half-width / front Z / rear Z:
    .514 / .160 / .205 / -.175    front part and rear sweep
    .382 / .253 / .230 / -.269    dominant side strands
    .223 / .239 / .179 / -.267    trailing ribbons and hooks
"""
import math

COVERS = 'hair'
FIBER = 'Windswept golden fiber'
AQUA = 'Windswept pendant glass'
ROOT = '#5c441c'
DARK = '#846328'
GOLD = '#b59048'
LIGHT = '#d0aa5a'
FINE = '#e0ba6b'


def scalp(K,shell,part):
    rings = []
    for j in range(18,0,-1):
        row = []
        for i in range(57):
            a = -math.pi + i*math.tau/56
            phi = (1.12 + .40*(1-math.cos(a)))*j/18
            row.append((.248*math.sin(phi)*math.sin(a),
                        .280 + .261*math.cos(phi),
                        -.014 + .263*math.sin(phi)*math.cos(a)))
        rings.append(row)
    shell(rings,DARK,lambda p:(-.040*p[0],-.041*(p[1]-.279),-.040*(p[2]+.014)),mat='hair')
    K.ball((0,.537,-.014),(.020,.009,.020),DARK,mat='hair',segments=12,rings=8)
    part('Fitted golden hairline')


def lock(K,points,width,height,main=GOLD,light=LIGHT,detail=False):
    """A combed strand with an outward crescent, thin shoulders and a pointed tip."""
    a,b,c,d = map(K.V,points)
    rings = []
    stations = ((0,.25),(.09,.62),(.20,.92),(.33,1),(.47,.95),(.60,.80),
                (.72,.62),(.84,.39),(.93,.18),(.98,.061),(1,.006))
    cross = ((-1,0),(-.84,.47),(-.55,.82),(-.28,.95),(-.04,1),(.21,.96),
             (.46,.79),(.71,.55),(.92,.25),(1,0),(.65,-.31),(-.04,-.45),(-.70,-.29))
    hub = K.V((0,.280,-.014))
    for t,s in stations:
        f = 1 - t
        p = f*f*f*a + 3*f*f*t*b + 3*f*t*t*c + t*t*t*d
        tangent = (f*f*(b-a) + 2*f*t*(c-b) + t*t*(d-c)).normalized()
        offset = p-hub
        radius = math.sqrt((offset.x/.248)**2+(offset.y/.261)**2+(offset.z/.263)**2)
        surface = .977+.049*max(0,math.sin(math.pi*t))**.38
        if radius < surface:
            p = hub+offset*(surface/radius)
        outward = (p - hub)
        normal = (outward - tangent*outward.dot(tangent)).normalized()
        along = tangent.cross(normal).normalized()
        rings.append([p + along*(u*width*s) + normal*(v*height*s) for u,v in cross])
    columns = [DARK,main,light,main,light,main,light,main,main,DARK,ROOT,ROOT,DARK]
    K.solid(rings,columns,mat=FIBER,smooth=True)
    if detail:
        for n in (2,5,7):
            points = [r[n] for r in rings[1:-1]]
            K.sweep(points,[.00045 + .00085*math.sin(math.pi*(j+.5)/len(points))
                            for j in range(len(points))],FINE,mat=FIBER,segments=5)


def locks(K,part):
    long = (
        (((.089,.507,.124),(-.024,.554,.125),(-.163,.520,-.038),(-.277,.332,-.261)),.066,.024),
        (((.112,.504,.106),(.002,.548,.092),(-.174,.531,-.154),(-.272,.265,-.276)),.066,.023),
        (((.089,.506,.080),(-.120,.554,-.004),(-.225,.433,-.153),(-.305,.237,-.237)),.065,.026),
        (((.087,.492,.047),(-.102,.529,-.018),(-.226,.445,-.201),(-.259,.181,-.282)),.070,.027),
        (((.080,.471,.010),(-.101,.522,-.104),(-.207,.407,-.235),(-.218,.154,-.261)),.061,.023),
        (((.047,.473,-.042),(-.053,.480,-.195),(-.131,.327,-.260),(-.156,.143,-.256)),.058,.025),
        (((.010,.454,-.080),(-.045,.471,-.198),(-.058,.311,-.252),(-.079,.172,-.261)),.054,.024),
        (((.031,.474,-.039),(.012,.486,-.168),(.049,.327,-.253),(.046,.184,-.259)),.053,.023),
        (((.070,.461,-.041),(.096,.486,-.162),(.135,.337,-.247),(.108,.178,-.251)),.052,.022),
        (((.141,.458,-.036),(.165,.472,-.103),(.194,.337,-.210),(.182,.199,-.228)),.055,.025),
        (((.027,.464,-.031),(.010,.497,-.144),(.017,.358,-.255),(.006,.198,-.255)),.050,.024),
        (((-.015,.468,-.040),(-.067,.480,-.143),(-.085,.371,-.264),(-.038,.199,-.252)),.057,.024),
    )
    for i,(points,width,height) in enumerate(long):
        lock(K,points,width,height,GOLD if i%3 else '#bd984e',LIGHT,detail=i < 6)
    part('Long golden strands swept over the rear and left')

    wheat = (
        (((.120,.502,.142),(.044,.499,.254),(-.151,.440,.252),(-.230,.298,.193)),.070,.027),
        (((.101,.499,.154),(.012,.475,.270),(-.164,.379,.268),(-.230,.261,.195)),.061,.026),
        (((.118,.503,.159),(.109,.489,.219),(.153,.374,.264),(.179,.281,.199)),.046,.024),
        (((.092,.499,.112),(-.104,.483,.238),(-.234,.338,.208),(-.275,.224,.147)),.056,.024),
        (((.134,.462,.025),(.226,.469,.068),(.269,.371,.021),(.244,.222,-.027)),.053,.026),
        (((.141,.475,-.016),(.215,.477,-.013),(.276,.370,-.064),(.243,.230,-.107)),.052,.026),
        (((.078,.491,.122),(.112,.555,.181),(.217,.478,.218),(.233,.359,.190)),.051,.025),
        (((.109,.468,.136),(.184,.498,.180),(.247,.393,.166),(.254,.302,.121)),.049,.023),
        (((.151,.410,.131),(.217,.440,.157),(.263,.317,.123),(.226,.241,.089)),.043,.020),
        (((.174,.340,.105),(.223,.365,.114),(.250,.256,.100),(.205,.169,.069)),.037,.021),
        (((.158,.460,.000),(.209,.482,-.039),(.251,.364,-.094),(.233,.245,-.130)),.042,.022),
        (((.122,.467,-.073),(.182,.476,-.157),(.200,.339,-.220),(.175,.181,-.228)),.047,.023),
        (((.077,.500,.150),(.014,.538,.208),(-.125,.495,.205),(-.200,.355,.142)),.062,.023),
        (((.077,.500,.163),(-.016,.529,.227),(-.130,.454,.240),(-.212,.284,.165)),.046,.022),
        (((.002,.485,.143),(-.088,.494,.214),(-.203,.427,.148),(-.240,.261,.121)),.052,.021),
        (((-.094,.473,.111),(-.183,.475,.134),(-.231,.350,.041),(-.234,.195,.005)),.045,.021),
    )
    for i,(points,width,height) in enumerate(wheat):
        lock(K,points,width,height,'#b89145',LIGHT,detail=i in (0,1,2,3,6,7,12,13))
    part('Short hooked locks around the open face')


def charm(K,A,part):
    # Narrow teal inlay and a captured bead under the long side strand.
    K.sweep([(-.125,.483,-.093),(-.177,.449,-.133),(-.206,.390,-.158),
             (-.230,.319,-.177),(-.239,.245,-.192)], [.004,.006,.006,.005,.002],
            '#2a6161',mat='leather',segments=7)
    a = K.V((-.265,.247,.166))
    b = K.V((-.274,.220,.186))
    c = K.V((-.288,.162,.200))
    K.rod(a,b,.006,.008,'#b48e43',mat='gold',segments=10,bevel=.001)
    d = (c-b).normalized()
    K.torus(a,d,.010,.0025,'#ad8638',mat='gold',count=14,segments=6)
    K.rod(b - d*.003,b + d*.009,.016,.015,'#bd9748',mat='gold',segments=14,bevel=.002)
    K.sweep([b + d*.008,b + d*.016,b + d*.040,b + d*.052,c],
            [.012,.015,.013,.009,.001],'#32bed1',mat=AQUA,segments=10)
    K.torus(b + d*.015,d,.013,.0015,'#a1dce0',mat=AQUA,count=14,segments=6)
    part('Threaded teal pendant and strand inlay')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER] = (.37,.31,None,0)
    K.R.MATERIALS[AQUA] = (.115,.29,'#47cfe6',.10)
    scalp(K,shell,part)
    locks(K,part)
    charm(K,A,part)
