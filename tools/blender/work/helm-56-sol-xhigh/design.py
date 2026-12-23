"""Red Cap & Moustache. Preserve the red cap, silver N and brown moustache.

The icon is 77 by 70 px with the crest taking about 47 px and the moustache
following the upper lip. The sheet's cap front is about 366 by 280 px and its
profile about 496 by 265 px to the bill. Its added lower jaw mechanism
replaces the actual moustache in the icon. Use the sheet's fabric seams, sloping
brim and adjustable rear strap on the open cap with the original brown hair.
Sections Y / half-width / front Z / rear Z:
    .181 / .139 / .246 / -.156   fitted moustache and side locks
    .355 / .241 / .385 / -.268   brim root and rear strap
    .463 / .203 / .180 / -.211   red fabric gores and N patch
"""
import math

COVERS = 'hair'
TEXTILE = 'Red cap cotton'
FIBER = 'Brown moustache hair'
ALLOY = 'Cap badge alloy'
RED = '#ad453d'
EDGE_RED = '#c05d54'
SEAM = '#76312f'
STITCH = '#c06b60'
INK = '#26222a'
SILVER = '#aab5b6'
BROWN = '#523522'
MID = '#6f4a31'
LIGHT = '#865f40'


def crown(a,t,d=0):
    bottom = 1.275 + .195*math.sin(a)**2 - .274*max(0,-math.cos(a))**8
    phi = bottom*t
    return ((.252+d)*math.sin(phi)*math.sin(a),
            .292 + (.272+d)*math.cos(phi),
            -.012 + (.270+d)*math.sin(phi)*math.cos(a))


def badge(x,y,d=0):
    cos = (y-.292)/.272
    cap = math.sqrt(max(.02,1 - cos*cos - (x/.252)**2))
    return (x,y,-.012 + .270*cap+d)


def cap(K,A,shell,part):
    angles = [-math.pi+i*math.tau/72 for i in range(73)]
    rows = [[crown(a,j/21) for a in angles] for j in range(21,0,-1)]
    shell(rows,RED,lambda p:(-.053*p[0],-.044*(p[1]-.292),-.052*(p[2]+.012)),mat=TEXTILE)
    K.ball((0,.561,-.012),(.023,.008,.023),RED,mat=TEXTILE,segments=16,rings=8)
    K.rod((0,.559,-.012),(0,.572,-.012),.015,.014,EDGE_RED,mat=TEXTILE,
          segments=16,bevel=.003)
    for a in (0,math.tau/6,2*math.tau/6,math.pi,-2*math.tau/6,-math.tau/6):
        points = [crown(a,j/20,.0005) for j in range(2,21)]
        K.sweep(points,.0016,SEAM,mat=TEXTILE,segments=6)
        for n in range(3,20):
            for s in (-1,1):
                start = (n+.12)/20
                end = (n+.68)/20
                K.sweep([crown(a+s*.018,start,.0008),crown(a+s*.018,end,.0008)],
                        .00085,STITCH,mat=TEXTILE,segments=5)
    K.sweep([crown(a,.994,.001) for a in angles],.0049,EDGE_RED,
            mat=TEXTILE,segments=7)

    brim = []
    for j in range(14):
        t = j/13
        row = []
        for i in range(41):
            u = 2*i/40-1
            x,y,z = crown(u*1.10,1,.001)
            row.append((x+u*.020*math.sin(math.pi*t),
                        y+.006-.050*t+.010*u*u*t,
                        z+(.159-.110*abs(u)**2.40)*t))
        brim.append(row)
    shell(brim,RED,(0,-.018,-.0035),mat=TEXTILE)
    for i in (8,10,12):
        K.sweep(brim[i],.0012,STITCH,mat=TEXTILE,segments=6)
    K.sweep(brim[-1],.0031,EDGE_RED,mat=TEXTILE,segments=7)

    rear = [math.radians(96+i*168/42) for i in range(43)]
    strap = [[((.246+d)*math.sin(a),.363+y-.008*math.cos(a),
               -.014+(.254+d)*math.cos(a)) for a in rear]
             for y,d in ((-.017,0),(-.012,.006),(.011,.007),(.016,0))]
    shell(strap,INK,lambda p:(-.045*p[0],0,-.045*(p[2]+.014)),mat='leather')
    back = A.plane((.012,.371,-.270),(1,0,0),(0,1,0),(0,0,-1))
    A.panel(back,A.rect(0,0,.088,.043),'#3c4146','',top=.006,thick=.019,b=.005,
            mat=ALLOY,edge='#71787c')
    A.panel(back,A.rect(0,0,.057,.017),INK,'',top=.009,thick=.008,b=.002,mat=ALLOY)
    for x in (-.025,0,.025):
        K.rod(back(x,0,.008),back(x,0,.013),.004,.0034,'#6a7576',
              mat=ALLOY,segments=9,bevel=.001)
    part('Stitched red crown, curved bill and adjustable rear strap')

    outline = [(-.066,.423),(-.066,.511),(-.050,.522),(-.029,.522),
               (.025,.466),(.025,.520),(.052,.520),(.064,.507),(.064,.423),
               (.042,.415),(.022,.415),(-.035,.474),(-.035,.421),(-.046,.415)]
    A.panel(badge,outline,INK,'',top=.010,thick=.016,b=.003,mat=ALLOY)
    A.panel(badge,A.shrink(outline,.881),SILVER,'',top=.018,thick=.014,b=.004,
            mat=ALLOY,edge='#c5c8c7')
    part('Raised silver N badge')


def fiber(K,points,r,color):
    K.sweep(points,r,color,mat=FIBER,segments=10,hint=(0,0,1))


def hair(K,part):
    K.ball((0,.317,-.122),(.196,.124,.125),BROWN,mat=FIBER,segments=22,rings=12)
    for side in (-1,1):
        paths = (
            ((side*.170,.388,-.069),(side*.211,.334,-.044),(side*.224,.284,-.058),
             (side*.220,.232,-.078),(side*.196,.185,-.056)),
            ((side*.174,.376,-.137),(side*.197,.335,-.158),(side*.209,.282,-.163),
             (side*.206,.221,-.148),(side*.182,.167,-.117)),
            ((side*.118,.378,-.179),(side*.157,.344,-.222),(side*.160,.283,-.216),
             (side*.159,.235,-.195),(side*.141,.204,-.167)),
        )
        for i,path in enumerate(paths):
            fiber(K,path,[(.023,.023),(.032,.035),(.033,.035),(.024,.026),(.001,.001)],
                  MID if i==0 else BROWN)
    part('Brown temple curls under the cap')

    for side in (-1,1):
        paths = (
            ((side*.006,.170,.223),(side*.031,.181,.236),(side*.064,.176,.225),
             (side*.099,.159,.204),(side*.130,.166,.180),(side*.147,.192,.168)),
            ((side*.008,.164,.220),(side*.040,.165,.239),(side*.068,.157,.230),
             (side*.105,.138,.207),(side*.126,.147,.185),(side*.142,.168,.171)),
            ((side*.012,.156,.217),(side*.038,.152,.231),(side*.063,.143,.216),
             (side*.095,.129,.199),(side*.117,.138,.182),(side*.126,.152,.173)),
        )
        for i,path in enumerate(paths):
            fiber(K,path,[(.008,.010),(.016,.018),(.017,.019),(.014,.013),
                          (.009,.010),(.001,.001)],LIGHT if i==0 else MID if i==1 else BROWN)
    part('Fitted brown handlebar moustache')


def model(K,A,shell,part,w):
    K.R.MATERIALS[TEXTILE] = (.75,.03,None,0)
    K.R.MATERIALS[FIBER] = (.57,.06,None,0)
    K.R.MATERIALS[ALLOY] = (.34,.51,None,0)
    cap(K,A,shell,part)
    hair(K,part)
