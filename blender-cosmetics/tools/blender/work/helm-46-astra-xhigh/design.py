"""Ape Mask. Keep the tan muzzle, dark bronze cap and broad rounded ears.

The icon is 99 by 94 px with half-closed violet eyes and a long protruding
muzzle. The main sheet spans about 602 by 710 px. It adds segmented cranial
plates and rear closure, nested ear ports and blue highlights in the cheeks.
The distinctive front stays slightly asymmetrical and muted as on the icon.
Y / half-width / forward / rear:
    .052 / .160 / .327 / -.192   lower sculpted jaw
    .301 / .333 / .340 / -.241   nose bulge and ear loops
    .450 / .215 / .257 / -.225   cast forehead and metal cap division
"""
import math

COVERS='head'
ARMOR='Ape oxidized bronze'
CERAMIC='Ape tan ceramic'
STEEL='Ape steel mounts'
LENS='Ape violet eye lens'
BRONZE='#71503a'
RUST='#916949'
TAN='#b28c5f'
LIGHT='#c5a678'
DEEP='#7d633f'
INK='#292520'
GUN='#484756'
BLUE='#506b92'


def skull(a,t,d=0):
    phi=(1.25+.44*abs(math.sin(a))+.63*max(0,-math.cos(a)))*t
    return ((.241+d)*math.sin(a)*math.sin(phi),
            .290+(.275+d)*math.cos(phi),
            -.027+(.240+d)*math.cos(a)*math.sin(phi))


def field(x,y,d=0):
    return (x,y,.277+.081*math.exp(-((y-.158)/.119)**2)-.122*abs(x/.238)**2.1+d)


def plate(K,f,outline,center,levels,material):
    n=len(outline)
    verts=[]
    faces=[list(reversed(range(n)))]
    tones=[levels[0][2]]
    for j,(scale,depth,color) in enumerate(levels):
        verts.extend(K.V(f(center[0]+scale*(x-center[0]),center[1]+scale*(y-center[1]),depth))
                     for x,y in outline)
        if j:
            for i in range(n):
                k=(i+1)%n
                faces.append(((j-1)*n+i,(j-1)*n+k,j*n+k,j*n+i))
                tones.append(color)
    hub=len(verts)
    verts.append(K.V(f(*center,levels[-1][1]+.004)))
    start=(len(levels)-1)*n
    for i in range(n):
        faces.append((start+i,start+(i+1)%n,hub))
        tones.append(levels[-1][2])
    K.R.closed_solid(verts,faces,tones,material,'',True)


def crown(K,A,shell,part):
    arc=[-math.pi+i*math.tau/68 for i in range(69)]
    shell([[skull(a,t/22) for a in arc] for t in range(22,0,-1)],BRONZE,
          lambda p:(-.054*p[0],-.049*(p[1]-.290),-.050*(p[2]+.027)),mat=ARMOR)
    K.ball((0,.562,-.027),(.024,.009,.026),BRONZE,mat=ARMOR,segments=14,rings=8)
    for a in (-2.62,-2.08,-1.48,-.83,-.35,.35,.83,1.48,2.08,2.62):
        p=[skull(a+.035*math.sin(10*t),t,.001) for t in (.17,.25,.38,.49,.61,.73,.86,.99)]
        K.sweep(p,.0022,INK,mat=ARMOR,segments=6)
    for s in (-1,1):
        arc2=[s*(1.18+i*.61/18) for i in range(19)]
        shell([[skull(a,t,d) for a in arc2] for t,d in (
            (.47,.001),(.52,.009),(.63,.012),(.73,.012),(.79,.004))],
              RUST,lambda p:(-.033*p[0],-.029*(p[1]-.29),-.035*(p[2]+.027)),mat=ARMOR)
    rear=[math.radians(84+i*192/48) for i in range(49)]
    shell([[skull(a,t,d) for a in rear] for t,d in ((.842,0),(.876,.014),(.959,.016),(.993,0))],
          BRONZE,lambda p:(-.047*p[0],-.034*(p[1]-.290),-.041*(p[2]+.027)),mat=ARMOR)
    f=A.plane((0,.226,-.271),(1,0,0),(0,1,0),(0,0,-1))
    A.panel(f,A.rect(0,0,.105,.074),INK,'',top=.011,thick=.023,b=.005,mat=STEEL,edge=GUN)
    for y in (-.025,-.008,.010,.029):
        A.panel(f,A.rect(0,y,.076,.009),BRONZE,'',top=.014,thick=.010,b=.002,mat=ARMOR)
    part('Segmented oxidized cap and rear register')


def eyes(K,A,part):
    for s in (-1,1):
        eye=[(s*x,y) for x,y in ((.010,.342),(.038,.413),(.092,.445),(.146,.438),
                    (.184,.408),(.195,.358),(.179,.297),(.142,.272),(.076,.275),(.037,.297))]
        plate(K,field,eye,(s*.105,.355),((1,-.016,DEEP),(1,.017,TAN),(.94,.036,LIGHT),
                                      (.78,.037,TAN),(.63,.032,DEEP)),CERAMIC)
        hole=[(s*x,y) for x,y in ((.036,.342),(.050,.379),(.085,.400),(.121,.395),
                    (.155,.373),(.162,.342),(.145,.311),(.113,.299),(.075,.301),(.049,.317))]
        plate(K,field,hole,(s*.100,.352),((1,.019,INK),(1,.045,INK),(.88,.050,GUN),
                                          (.74,.047,INK)),STEEL)
        # The pixel icon has a dark violet lid, a straight lower edge and
        # a small pale-blue window underneath. Cut the lens back from the lip.
        lid=[(s*x,y) for x,y in ((.050,.340),(.055,.362),(.071,.381),(.092,.390),
                    (.117,.386),(.138,.374),(.148,.354),(.149,.340),
                    (.129,.338),(.101,.337),(.073,.338))]
        plate(K,field,lid,(s*.100,.357),((1,.036,INK),(1,.054,'#35223f'),
             (.94,.060,'#4e375e'),(.77,.064,'#694e7c'),(.44,.067,'#765b8b')),LENS)
        aperture=[(s*x,y) for x,y in ((.056,.338),(.077,.337),(.101,.336),
                 (.128,.337),(.143,.338),(.137,.322),(.123,.314),
                 (.102,.313),(.079,.314),(.065,.322))]
        plate(K,field,aperture,(s*.100,.326),((1,.040,'#12141f'),(1,.054,'#142532'),
              (.88,.056,'#305668'),(.79,.058,'#80b6c8'),(.53,.059,'#addbe6')),LENS)
        K.sweep([field(s*x,y,.059) for x,y in ((.052,.340),(.074,.338),(.100,.337),
                                                (.129,.338),(.147,.340))],
                .0024,'#161421',mat=STEEL,segments=6)
        for x,y in ((.033,.369),(.150,.406),(.172,.332)):
            p0=field(s*x,y,.036)
            p1=field(s*(x+.010),y-.024,.036)
            K.sweep([p0,p1],.0016,DEEP,mat=CERAMIC,segments=5)
    part('Tan brow loops and separate violet eyelids')


def muzzle(K,A,part):
    lower=[(-.149,.099),(-.158,.069),(-.140,.027),(-.104,.001),(-.053,-.019),
           (.052,-.019),(.103,.001),(.139,.036),(.153,.076),(.140,.100)]
    plate(K,field,lower,(0,.050),((1,-.015,DEEP),(1,.019,DEEP),(.92,.031,LIGHT),
                                 (.74,.038,TAN),(.34,.039,TAN)),CERAMIC)
    muzzle=[(-.156,.095),(-.154,.146),(-.128,.201),(-.086,.250),(-.063,.283),
            (-.029,.291),(0,.278),(.028,.291),(.065,.282),(.094,.243),
            (.130,.190),(.151,.147),(.157,.100),(.117,.082),(.062,.079),
            (0,.081),(-.064,.078),(-.117,.082)]
    plate(K,field,muzzle,(0,.170),((1,-.018,DEEP),(1,.018,DEEP),(.93,.035,LIGHT),
                                  (.78,.042,TAN),(.53,.055,TAN),(.26,.057,LIGHT)),CERAMIC)
    for s in (-1,1):
        hole=[(s*x,y) for x,y in ((.014,.247),(.028,.270),(.052,.275),(.073,.263),
                   (.078,.241),(.062,.228),(.036,.229),(.020,.233))]
        plate(K,field,hole,(s*.047,.252),((1,.040,DEEP),(1,.057,DEEP),(.85,.065,LIGHT),
                                         (.70,.059,INK),(.42,.059,INK)),CERAMIC)
        seam=[field(s*x,y,.048) for x,y in ((.077,.213),(.091,.178),(.113,.150),(.122,.126))]
        K.sweep(seam,[.0009,.0019,.0017,.0008],DEEP,mat=CERAMIC,segments=6)
    lip=[field(x,.081+.026*abs(x/.145)**3,.028) for x in [-.145+i*.29/24 for i in range(25)]]
    K.sweep(lip,.0047,INK,mat=STEEL,segments=7)
    K.sweep([field(0,y,.061) for y in (.099,.128,.167,.209,.244)],
            [.0011,.0019,.0022,.0022,.0012],DEEP,mat=CERAMIC,segments=6)
    part('Sculpted muzzle, recessed nostrils and lower jaw')


def ears(K,A,part):
    for s in (-1,1):
        p=K.V((s*.219,.311,.001))
        n=K.V((s*.71,.035,.705)).normalized()
        K.rod(p-n*.020,p+n*.039,.095,.103,INK,mat=STEEL,segments=22,bevel=.004,edge=GUN)
        K.rod(p+n*.033,p+n*.061,.103,.097,BRONZE,mat=ARMOR,segments=24,bevel=.005,edge=RUST)
        K.torus(p+n*.064,n,.082,.021,BRONZE,mat=ARMOR,count=32,segments=8)
        K.torus(p+n*.052,n,.055,.011,TAN,mat=CERAMIC,count=25,segments=8)
        K.rod(p+n*.052,p+n*.066,.037,.030,INK,mat=STEEL,segments=18,bevel=.003)
        K.rod(p+n*.065,p+n*.071,.018,.015,BLUE,mat=STEEL,segments=12,bevel=.002)
        f=lambda z,y,d:(s*(.233-.052*(z/.236)**2+d),y,z)
        jaw=((.126,.276),(.158,.242),(.158,.171),(.112,.105),(.002,.068),
             (-.065,.076),(-.124,.135),(-.138,.205),(-.108,.236))
        A.panel(f,jaw,BRONZE,'',top=.024,thick=.054,b=.007,mat=ARMOR,edge=RUST)
        notch=((.103,.243),(.118,.215),(.111,.168),(.083,.141),(.054,.144),
               (.071,.171),(.071,.219))
        A.panel(f,notch,INK,'',top=.028,thick=.023,b=.005,mat=STEEL,edge=GUN)
        track=[(.077,.218),(.096,.207),(.095,.185),(.086,.163),(.065,.158)]
        K.sweep([f(z,y,.032) for z,y in track],.0041,BLUE,mat='glow_blue',segments=7)
    part('Nested bronze ear loops and cheek actuators')


def model(K,A,shell,part,w):
    K.R.MATERIALS[ARMOR]=(.55,.37,None,0)
    K.R.MATERIALS[CERAMIC]=(.55,.16,None,0)
    K.R.MATERIALS[STEEL]=(.38,.44,None,0)
    K.R.MATERIALS[LENS]=(.16,.28,'#6b4d8d',.06)
    A.loft([(-.014,.071,.080,0,.174),(.023,.127,.153,0,.107),
            (.092,.172,.216,0,.080),(.161,.205,.240,0,.064),
            (.242,.221,.247,0,.036),(.323,.220,.244,0,.018),
            (.393,.200,.203,0,-.008),(.454,.174,.162,0,-.025)],
           '#422f26','',mat=ARMOR,p=.92,n=36)
    part('Fitted contoured bronze return behind the face')
    crown(K,A,shell,part)
    eyes(K,A,part)
    muzzle(K,A,part)
    ears(K,A,part)
