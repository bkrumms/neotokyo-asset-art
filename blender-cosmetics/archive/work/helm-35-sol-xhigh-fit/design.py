"""Rust brow skull helmet. Preserve the bone jaw and red eye slits of the icon.

The 74 by 88 px source has a two-tone brow, separate red eyes, black nose
opening and a closed angular lower face. The sheet front measures about 360 by 481 px,
profile about 393 by 481 px. Its gray-brown scheme collapses the icon's bone
and rust tones. Use the sheet's recessed side mount, folded brow and panel
lines with the original skull-shaped face and dark nape closure.
Y / half-width / fore / aft:
    .076 / .163 / .270 / -.194   lower bone jaw and back guard
    .293 / .273 / .308 / -.250   red eyes and slotted ear caps
    .413 / .224 / .249 / -.229   rust forehead plates
"""
import math

COVERS='head'
RUST='Skull helmet oxidized armor'
BONE='Skull helmet bone composite'
METAL='Skull helmet dark steel'
INK='#211c1d'
STEEL='#786961'
TAN='#8a513c'
RED='#a4644a'
LIP='#b88565'
IVORY='#bdb29b'
BRIGHT='#d4c8ad'
DARK_BONE='#928774'


def radial(a,t,d=0):
    phi=(1.18+.46*abs(math.sin(a))+.71*max(0,-math.cos(a)))*t
    return ((.249+d)*math.sin(a)*math.sin(phi),
            .294+(.279+d)*math.cos(phi),
            -.017+(.251+d)*math.cos(a)*math.sin(phi))


def face(x,y,d=0):
    curve=.108*(x/.243)**2
    depth=.282-.034*((y-.272)/.289)**2
    return (x,y,depth-curve+d)


def dome(K,shell,part):
    angles=[-math.pi+i*math.tau/64 for i in range(65)]
    shell([[radial(a,t/24) for a in angles] for t in range(24,0,-1)],
          TAN,lambda p:(-.06*p[0],-.05*(p[1]-.294),-.052*(p[2]+.017)),mat=RUST)
    K.ball((0,.570,-.017),(.022,.009,.022),TAN,mat=RUST,segments=14,rings=8)
    for a in (-2.58,-1.98,-1.24,-.61,-.25,.25,.61,1.24,1.98,2.58):
        path=[radial(a+.044*math.sin(7*t),t,.001) for t in (.22,.33,.42,.54,.65,.77,.87,.99)]
        K.sweep(path,.0020,'#4e3026',mat=RUST,segments=6)
    for s in (-1,1):
        arch=[[radial(s*a,t,.006+.004*(1-abs(a-1.56)/.63))
               for a in (.93,1.08,1.24,1.40,1.56,1.73,1.89,2.05,2.19)]
              for t in (.39,.46,.54,.65,.73,.78)]
        shell(arch,RED,lambda p:(-.028*p[0],-.033*(p[1]-.294),-.031*(p[2]+.017)),mat=RUST)
    fin=[math.radians(79+i*202/52) for i in range(53)]
    for t in (.82,.94):
        shell([[radial(a,t+dt,d) for a in fin] for dt,d in ((-.044,0),(-.021,.010),(.021,.010),(.045,.001))],
              '#724934',lambda p:(-.041*p[0],-.034*(p[1]-.294),-.041*(p[2]+.017)),mat=RUST)
    part('Rusted cranial shell and fitted rear panel courses')


def sockets(K,A,part):
    for s in (-1,1):
        brow=[(s*x,y) for x,y in (
            (.010,.342),(.014,.391),(.081,.397),(.156,.411),(.203,.408),
            (.224,.384),(.213,.354),(.163,.345),(.077,.327),(.035,.326))]
        A.panel(face,brow,RED,'',top=.036,thick=.059,b=.007,mat=RUST,edge=LIP)
        frame=[(s*x,y) for x,y in ((.017,.312),(.053,.335),(.116,.337),(.192,.359),
                                  (.206,.328),(.199,.279),(.158,.264),(.073,.252),(.018,.257))]
        A.panel(face,frame,INK,'',top=.028,thick=.049,b=.007,mat=METAL,edge=STEEL)
        led=[(s*x,y) for x,y in ((.040,.294),(.068,.315),(.135,.317),
                                (.183,.328),(.186,.294),(.155,.283),(.079,.270),(.043,.274))]
        A.panel(face,led,'#6b271f','',top=.035,thick=.022,b=.005,mat=RUST,edge='#9b4d3b')
        lit=[(s*x,y) for x,y in ((.052,.294),(.080,.303),(.146,.305),
                                (.174,.316),(.175,.298),(.146,.286),(.080,.279),(.052,.282))]
        A.panel(face,lit,'#e95342','',top=.038,thick=.012,b=.004,mat='glow_red')
    part('Overhanging rust brows and inset red eye optics')


def skull(K,A,part):
    under=[(-.215,.280),(-.175,.296),(-.111,.254),(-.054,.278),(.055,.278),
           (.111,.254),(.175,.296),(.215,.280),(.204,.177),(.178,.102),(.138,.046),
           (.072,.008),(-.072,.008),(-.138,.046),(-.178,.102),(-.204,.177)]
    A.panel(face,under,INK,'',top=.014,thick=.091,b=.008,mat=METAL,edge=STEEL)
    for s in (-1,1):
        cheek=[(s*x,y) for x,y in ((.010,.242),(.045,.268),(.088,.259),(.144,.273),
                   (.185,.293),(.210,.268),(.207,.234),(.169,.203),(.134,.203),
                   (.117,.149),(.093,.125),(.060,.137),(.036,.176),(.012,.194))]
        A.panel(face,cheek,IVORY,'',top=.040,thick=.039,b=.0065,mat=BONE,edge=BRIGHT)
        ridge=[(s*x,y) for x,y in ((.094,.251),(.133,.239),(.180,.264),(.179,.237),
                                    (.146,.221),(.110,.218))]
        A.panel(face,ridge,DARK_BONE,'',top=.046,thick=.012,b=.0025,mat=BONE)
        jaw=[(s*x,y) for x,y in ((.202,.215),(.178,.165),(.148,.126),(.125,.087),
               (.085,.058),(.058,.047),(.059,.021),(.111,.021),(.151,.045),
               (.181,.079),(.204,.141),(.211,.184))]
        A.panel(face,jaw,DARK_BONE,'',top=.023,thick=.047,b=.006,mat=BONE,edge=IVORY)
        for t in (0,1,2):
            x=s*(.143+.014*t)
            y=.142+.022*t
            K.sweep([face(x,y,.022),face(x+s*.018,y+.025,.028),face(x+s*.023,y+.044,.021)],
                    .0086,STEEL,mat=METAL,segments=7)
    nose=[(-.058,.160),(-.048,.196),(-.019,.238),(0,.259),(.019,.238),
          (.047,.195),(.058,.159),(.032,.148),(0,.169),(-.032,.148)]
    A.panel(face,nose,DARK_BONE,'',top=.057,thick=.028,b=.005,mat=BONE,edge=BRIGHT)
    hollow=[(-.041,.160),(-.031,.192),(-.010,.225),(0,.233),(.012,.224),
            (.032,.192),(.043,.161),(.020,.154),(0,.173),(-.022,.153)]
    A.panel(face,hollow,'#151318','',top=.064,thick=.018,b=.003,mat=METAL)
    respirator=[(-.148,.187),(-.090,.201),(-.037,.180),(0,.172),(.038,.181),
                (.088,.201),(.147,.185),(.137,.134),(.102,.112),
                (-.102,.112),(-.137,.136)]
    A.panel(face,respirator,IVORY,'',top=.037,thick=.041,b=.006,mat=BONE,edge=BRIGHT)
    for s in (-1,1):
        inset=[(s*x,y) for x,y in ((.039,.170),(.064,.181),(.112,.174),(.116,.151),
                                   (.081,.133),(.033,.136))]
        A.panel(face,inset,'#b4a68d','',top=.041,thick=.014,b=.004,mat=BONE,edge=BRIGHT)
        path=[face(s*x,y,.043) for x,y in ((.025,.160),(.039,.138),(.041,.117))]
        K.sweep(path,.002,STEEL,mat=METAL,segments=6)
    lip=[(-.133,.123),(-.091,.120),(-.037,.119),(.047,.119),(.094,.122),
         (.134,.125),(.133,.106),(.093,.099),(-.098,.100),(-.133,.107)]
    A.panel(face,lip,INK,'',top=.040,thick=.030,b=.002,mat=METAL,edge='#534a44')
    lower=[(-.129,.102),(-.090,.094),(.091,.094),(.129,.103),(.115,.058),
           (.077,.031),(-.078,.031),(-.117,.057)]
    A.panel(face,lower,IVORY,'',top=.039,thick=.039,b=.006,mat=BONE,edge=BRIGHT)
    chin=[(-.083,.058),(-.063,.069),(.063,.069),(.083,.058),(.067,.019),
          (.048,.002),(-.047,.002),(-.067,.019)]
    A.panel(face,chin,IVORY,'',top=.043,thick=.035,b=.006,mat=BONE,edge=BRIGHT)
    K.sweep([face(x,.033,.0395) for x in (-.050,-.023,0,.023,.050)],.0038,
            DARK_BONE,mat=BONE,segments=7)
    part('Bone respirator, triangular nose opening and segmented lower jaw')


def sides(K,A,part):
    for s in (-1,1):
        f=lambda z,y,d:(s*(.241-.043*(z/.211)**2+d),y,z)
        outer=((.092,.353),(.038,.393),(-.043,.388),(-.108,.335),(-.120,.255),
               (-.087,.195),(-.032,.170),(.042,.176),(.091,.227),(.107,.295))
        A.panel(f,outer,INK,'',top=.017,thick=.036,b=.006,mat=METAL,edge=STEEL)
        A.panel(f,A.shrink(outer,.88),TAN,'',top=.032,thick=.026,b=.008,mat=RUST,edge=LIP)
        A.panel(f,A.shrink(outer,.63),'#765546','',top=.037,thick=.020,b=.006,
                mat=RUST,edge=STEEL)
        def support(z,y,d):
            return (s*(.219-.047*(z/.247)**2-.160*(y-.211)**2+d),y,z)
        brace=((.213,.177),(.227,.122),(.212,.061),(.124,.047),(.045,.077),
               (-.047,.127),(-.085,.179),(-.071,.223),(.043,.250),(.143,.238))
        A.panel(support,brace,INK,'',top=.010,thick=.078,b=.007,mat=METAL,edge=STEEL)
        cheek=((.205,.117),(.206,.077),(.157,.065),(.099,.083),(.039,.116),
               (-.045,.163),(-.058,.194),(-.036,.206),(.048,.174),(.115,.134))
        A.panel(support,cheek,DARK_BONE,'',top=.015,thick=.030,b=.005,mat=BONE,edge=IVORY)
        for z,y in ((.141,.102),(.076,.127),(.011,.161)):
            film=[support(z-.011,y-.007,.020),support(z+.010,y+.008,.021)]
            K.sweep(film,.0029,STEEL,mat=METAL,segments=6)
        for z,y in ((.048,.351),(-.065,.306),(.011,.203)):
            A.panel(f,A.rect(z,y,.014,.016),INK,'',top=.039,thick=.022,b=.002,mat=METAL)
    part('Layered ear cap sockets and dark fastener seats')


def model(K,A,shell,part,w):
    K.R.MATERIALS[RUST]=(.43,.39,None,0)
    K.R.MATERIALS[BONE]=(.51,.15,None,0)
    K.R.MATERIALS[METAL]=(.35,.39,None,0)
    A.loft([(0,.062,.084,0,.136),(.025,.120,.160,0,.081),(.093,.172,.204,0,.038),
            (.171,.205,.228,0,.014),(.258,.221,.225,0,.009),
            (.348,.219,.216,0,.001),(.418,.199,.193,0,-.014)],
           '#332e2e','',mat=METAL,p=.92,n=36)
    part('Fitted dark return under the hinged bone face')
    dome(K,shell,part)
    sockets(K,A,part)
    skull(K,A,part)
    sides(K,A,part)
