# Amber Patrol Visor (helm/52)
# The front measures about 342 x 393 px, profile 475 x 392 px. The sheet
# puts the brow up to 42 px forward of the optics, over a 227 px amber lens.
#      Station        Y    half width   front Z    rear Z
#      olive crown   .575    .065        +.068      -.133
#      patrol peak   .385    .250        +.339      -.270
#      amber glass   .274    .224        +.293      -.284
#      lower jaw     .135    .227        +.272      -.227
#      chin block    .040    .062        +.230      -.132
# No straight rear is included. The top and side angles support a continuation
# of the shell's stepped armor and a graphite closure below the olive girdle.
import math

COVERS = 'head'
OLIVE = '#64744b'
DARK_OLIVE = '#4b593d'
EDGE = '#88976e'
GUN = '#404850'
BLACK = '#222a2e'
STEEL = '#78858a'

S = [(.028,.089,.157,-.092),(.064,.135,.236,-.139),(.111,.172,.245,-.183),
     (.161,.205,.241,-.224),(.216,.232,.237,-.257),(.272,.237,.235,-.279),
     (.324,.239,.231,-.285),(.380,.233,.216,-.270),(.434,.218,.199,-.248),
     (.482,.193,.166,-.221),(.521,.157,.121,-.184),(.550,.121,.076,-.145),
     (.573,.076,.034,-.104),(.583,.036,-.009,-.067),(.587,.007,-.036,-.051)]


def shape(y):
    for a, b in zip(S, S[1:]):
        if y <= b[0]:
            t = max(0, (y - a[0]) / (b[0] - a[0]))
            return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return S[-1][1:]


def model(K, A, shell, part, w):
    def plate(f, points, tint, dep=.023, edge=None, material='helm'):
        A.panel(f, points, tint, '', 0, dep, .004, material, edge)

    def trace(path, radius, tint, mat='steel'):
        K.sweep(path, radius, tint, '', mat, segments=6)

    def radial(a, y, d=0):
        width, front, back = shape(y)
        s, c = math.sin(a), math.cos(a)
        return ((width + d) * math.copysign(abs(s) ** .79, s), y,
                (front + back) / 2 + ((front - back) / 2 + d) * math.copysign(abs(c) ** .74, c))

    def inward(p):
        return (-p.x * .077, -.009, -(p.z + .031) * .080)

    K.solid([[radial(math.tau * i / 36, y, -.007) for i in range(36)] for y, *_ in S],
            [BLACK], mat='rubber', smooth=True)
    A.loft([(-.011,.087,.092,0,-.018),(.031,.109,.112,0,-.023),(.094,.129,.143,0,-.028)],
           BLACK,'','rubber',n=24)
    part('Closed patrol cranial liner')

    def crown(a, h, d=0):
        base = .376 + .032 * abs(math.sin(a)) - .060 * (1 - math.cos(a)) / 2
        return radial(a, base + (.587 - base) * h, .016 + .012 * max(0, math.cos(a)) * (1 - h) + d)

    for side in (-1,1):
        for a,b,tint in ((0,.465,OLIVE),(.481,1.094,OLIVE),(1.112,1.724,DARK_OLIVE),
                         (1.745,2.322,OLIVE),(2.345,math.pi,DARK_OLIVE)):
            cols = [side * (a + (b-a)*i/9) for i in range(10)]
            shell([[crown(p,h,-.003 if h in (0,1) else 0) for p in cols]
                   for h in (0,.06,.22,.43,.65,.83,.95,1)], tint,inward,mat='helm')
            trace([crown(side*(a + .03),h,.002) for h in (.19,.39,.62,.81)],.0014,EDGE)
    part('Olive overlapping crown plates')

    def peak(a,t,d=0):
        st, ct = math.sin(a), math.cos(a)
        return ((.228+.020*t)*st,.406-.039*t+.018*abs(st)+d,
                -.017+(.237+.123*t)*max(0,ct)**.74)

    arc = [i*1.43/22 for i in range(-22,23)]
    shell([[peak(a,t) for a in arc] for t in (0,.066,.20,.54,.81,.96,1)],OLIVE,
          (0,-.027,-.005),mat='helm')
    trace([peak(a,.976,-.013) for a in arc],.0052,DARK_OLIVE)
    trace([peak(a,.91,.001) for a in arc],.0019,EDGE)
    part('Extended patrol peak and thick underside return')

    half = [((0,.211,.271),(0,.363,.294)),((.051,.211,.270),(.054,.364,.290)),
            ((.076,.196,.258),(.092,.368,.282)),((.112,.201,.239),(.131,.371,.265)),
            ((.148,.226,.216),(.168,.367,.237)),((.177,.248,.185),(.199,.355,.203)),
            ((.203,.272,.142),(.219,.340,.158)),((.212,.289,.114),(.222,.325,.114))]
    cells = [tuple((-x,y,z) for x,y,z in p) for p in half[:0:-1]] + half

    def visor(p,t,d=0):
        low,high = p
        x,y,z = (a+(b-a)*t for a,b in zip(low,high))
        return (x+d*x*1.6,y,z+.012*math.sin(math.pi*t)+d*(1-2*abs(x)))

    trim = ([visor(p,0,-.005) for p in cells] + [visor(p,1,-.005) for p in cells[::-1]] +
            [visor(cells[0],0,-.005)])
    trace(trim,.0094,BLACK,'rubber')
    shell([[visor(p,t) for p in cells] for t in (0,.075,.20,.40,.61,.84,1)],'#ad8443',
          (0,0,-.013),mat='glass')
    shell([[visor(p,t,.0019) for p in cells] for t in (.038,.097,.142)],'#d1ac6b',
          (0,0,-.005),mat='glass')
    for i in (4,6,10,12):
        trace([visor(cells[i],t,.0021) for t in (.17,.32,.58,.82,.96)],.0018,'#e3c992','glass')
    part('Stepped amber glass and pressure gasket')

    for side in (-1,1):
        def flank(z,y,d=0):
            width,fore,back = shape(y)
            mid,ext = (fore+back)/2,(fore-back)/2+.021
            s = min(.994,abs((z-mid)/ext))
            return (side*((width+.016)*(1-s**(2/.74))**(.79/2)+d),y,z)

        plate(flank,[(.134,.253),(.118,.329),(.053,.379),(-.057,.379),(-.134,.328),
                     (-.164,.270),(-.122,.226),(-.053,.213),(.010,.223),(.088,.239)],OLIVE,.034,EDGE)
        plate(flank,[(-.129,.269),(-.171,.317),(-.232,.338),(-.267,.308),(-.265,.239),
                     (-.220,.183),(-.150,.185)],DARK_OLIVE,.032,EDGE)
        plate(lambda z,y,d:flank(z,y,.016+d),A.rect(.060,.294,.064,.064),GUN,.024,STEEL)
        low = [(.049,.041,.223),(.092,.050,.219),(.127,.073,.200),(.167,.098,.169),
               (.196,.122,.124),(.219,.140,.059),(.229,.162,-.014),(.227,.175,-.076),(.209,.194,-.141)]
        high = [(.053,.189,.260),(.094,.187,.253),(.144,.204,.230),(.179,.220,.194),
                (.210,.245,.144),(.233,.262,.083),(.248,.278,.015),(.244,.287,-.065),(.220,.294,-.126)]
        shell([[(side*(x+(a-x)*t+.003*math.sin(math.pi*t)),y+(b-y)*t,z+(c-z)*t)
                for (x,y,z),(a,b,c) in zip(low,high)] for t in (0,.08,.23,.52,.87,1)],
              OLIVE,inward,mat='helm')
        for i in range(4):
            z,y = .142-.027*i,.146+.013*i
            plate(lambda z,y,d:flank(z,y,.020+d),[(z-.012,y-.020),(z+.008,y-.012),
                   (z+.009,y+.019),(z-.010,y+.024)],GUN,.016,STEEL)
        part(('Left' if side>0 else 'Right')+' vented jaw and layered ear armor')

    def chin(x,y,d=0):
        return (x,y,.259-.031*(abs(x)/.085)**1.8+.095*(y-.095)+d)
    plate(chin,[(-.061,.187),(.061,.187),(.070,.099),(.048,.043),(-.048,.043),(-.070,.099)],
          OLIVE,.033,EDGE)
    plate(lambda x,y,d:chin(x,y,.009+d),A.rect(0,.155,.070,.037),GUN,.020,STEEL)
    plate(lambda x,y,d:chin(x,y,.002+d),A.rect(0,.076,.064,.022),STEEL,.015,EDGE)
    part('Central patrol chin bridge and silver fasteners')

    def rear(x,y,d=0):
        width,fore,back = shape(y)
        v = min(.994,abs(x)/(width+.013))
        return (x,y,(fore+back)/2-((fore-back)/2+.014)*(1-v**(2/.79))**(.74/2)-d)
    cols = (-1, -.82, -.46, 0, .46, .82, 1)
    shell([[rear(u*width,y,d) for u in cols] for y,width,d in
           ((.131,.071,-.004),(.171,.124,0),(.201,.140,0),(.229,.152,0),
            (.258,.139,0),(.284,.126,-.004))],GUN,(0,0,.033),mat='helm')
    for y,width in ((.244,.059),(.223,.054),(.199,.049),(.172,.041)):
        shell([[rear(u*width,h,.005) for u in cols] for h in (y-.005,y,y+.005)],
              BLACK,(0,0,.012),mat='steel')
    part('Rear closure and lower cooling grille')
