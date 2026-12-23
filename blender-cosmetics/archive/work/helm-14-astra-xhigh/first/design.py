"""Bitzball comms cap. Source 114x83, sheet profile 440:296 and front 290:293.
Raised white side letters on the raked green headband, a mint staircase
above a black flat peak, cyan notch lens and one plum microphone. Squared
open band closes behind hair and drops narrow swept points at either side.
y/half x/forward/aft in millimetres:
426 254 250 -71    333 278 450 -433    237 249 311 -411   107 222 302 149
"""
from math import sin,cos,pi
COVERS='hair'

def model(K,A,shell,part,w):
    V=lambda x,y,z:K.V((x,y,z))*.001
    def plate(mapper,shape,c,top,thick,b=3,mat='armor',edge=None):
        A.panel(lambda a,b,d:mapper(a,b,d*1000),shape,c,'',top*.001,thick*.001,b*.001,mat,edge)
    def pane(name,alpha):
        K.R.MATERIALS[name]=(.18,.27,None,0)
        material=K.R.material(name)
        material.surface_render_method='BLENDED'
        material.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=alpha
        return name

    def mask(rows,c,t=14,mat='armor',mirror=True):
        grid=[]
        for row in rows:
            other=[(-x,y,z) for x,y,z in row[:0:-1]] if mirror else []
            grid.append([V(*p) for p in other+row])
        shell(grid,c,lambda p:(-p.x*t*.0032,0,-p.z*t*.0035),mat=mat,smooth=False)
        return grid

    def brand(mapper,width,height,c):
        # 39-unit block italic relief. Each counter is open through to the enamel.
        glyph={
            'B':(5,[[(0,0),(1.35,0),(1.35,7),(0,7)],
                 [(1.2,7),(4,7),(5,6),(5,4.3),(4.4,3.5),(5,2.9),(5,1),(4,0),(1.2,0),
                  (1.2,1.3),(3.5,1.3),(3.5,2.9),(1.2,2.9),(1.2,4.1),(3.5,4.1),(3.5,5.7),(1.2,5.7)]]),
            'I':(1.4,[[(0,0),(1.4,0),(1.4,7),(0,7)]]),
            'T':(5,[[(0,7),(5,7),(5,5.6),(3.2,5.6),(3.2,0),(1.8,0),(1.8,5.6),(0,5.6)]]),
            'Z':(5,[[(0,7),(5,7),(5,5.6),(1.8,1.4),(5,1.4),(5,0),(0,0),(0,1.4),(3.2,5.6),(0,5.6)]]),
            'A':(5,[[(0,0),(1.4,7),(3.6,7),(5,0),(3.5,0),(2.5,5.7),(1.5,0)],
                 [(1.5,1.6),(3.5,1.6),(3.5,2.9),(1.5,2.9)]]),
            'L':(4,[[(0,7),(1.4,7),(1.4,1.4),(4,1.4),(4,0),(0,0)]])}
        x=-19.8
        for ch in 'BITZBALL':
            advance,shapes=glyph[ch]
            for shape in shapes:
                plate(mapper,[((x+i+.135*j)*width/39.4,j*height/7) for i,j in shape],c,2,3,0)
            x+=advance+.7

    green='#355d30'
    dark='#1b381f'
    mint='#98b893'
    bill='#111421'
    for s in (-1,1):
        wall=lambda z,y,d:V(s*d,y,z)
        outline=[(-438,180),(-413,333),(109,478),(159,470),(197,445),(197,333),(-395,161)]
        plate(wall,outline,dark,254,46,6)
        plate(wall,[(-395,183),(-395,334),(113,475),(148,460),(167,445),(167,342)],green,261,27,5)
        brand(lambda x,y,d:V((261+d)*s,285+(-x*s)*.279+y,-x*s-120),455,95,'#e8ebd6')
        plate(wall,[(-390,171),(-78,258),(-102,177),(-52,103),(-179,138)],dark,241,39,5)
        plate(wall,[(-365,173),(-89,253),(-111,177),(-69,101),(-166,141)],'#284628',246,17,3)
    mask([
        [(0,342,-405),(172,342,-406),(236,330,-416)],
        [(0,186,-431),(167,180,-434),(241,175,-436)]],green,31)
    mask([
        [(0,222,-426),(156,222,-430),(226,218,-433)],
        [(0,186,-436),(155,183,-440),(226,180,-443)]],dark,17)
    K.bar(V(0,205,-435),(.052,.026,.01),bill,mat='rubber',bevel=.006)
    K.bar(V(0,205,-443),(.036,.017,.006),mint,mat='armor',bevel=.003)
    part('Chiselled team band and swept lower lips')

    mask([
        [(0,472,235),(133,470,225),(181,469,200),(234,459,158)],
        [(0,352,255),(142,350,248),(186,344,228),(241,342,170)]
    ],green,36)
    mask([
        [(0,474,246),(121,472,233),(170,468,213),(224,462,162)],
        [(0,414,259),(136,413,246),(177,410,226),(231,408,169)]
    ],mint,18)
    mask([
        [(0,488,235),(101,487,229),(137,463,224)],
        [(0,471,253),(105,469,246),(147,453,237)]
    ],'#c2d4aa',21)
    # Underside of the black visor is pitched down just four degrees.
    profile=[(0,456),(152,445),(230,413),(276,335),(270,127),(230,86),(173,187),(82,202),(0,207)]
    profile+= [(-x,z) for x,z in profile[-2:0:-1]]
    plate(lambda x,z,d:V(x,d-(z-180)*.07,z),profile,bill,353,27,5)
    part('Mint steps and broad black bill')

    glass=pane('Teal glass',.68)
    shield=[
        [(0,331,316),(37,331,315),(133,330,305),(196,327,273),(229,324,221),(241,321,133)],
        [(0,286,317),(37,282,316),(131,283,301),(192,282,274),(221,281,234),(229,275,144)],
        [(0,214,316),(38,195,315),(128,194,301),(182,194,280),(208,222,251),(219,256,166)]]
    lines=mask(shield,'#25969e',12,glass)
    for line in (lines[0],lines[2]):
        K.sweep(line,.005,'#175661',mat='armor',segments=6)
    mask([
        [(0,221,318),(36,202,317),(99,201,306)],
        [(0,204,319),(34,188,316),(99,194,305)],
        [(0,172,302),(23,184,310),(96,192,303)]],'#1d6575',9,glass)
    for s in (-1,1):
        for x,r in [(82,31),(131,9)]:
            shell([[V((x+t*s*70+s*j*r)*s,202+115*t,321-abs(x+t*s*70+s*j*r)*.127)
                    for j in (0,1)] for t in (0,.4,.8,1)],'#72ced4',(0,0,-.007),mat=glass)
        plate(lambda z,y,d:V(d*s,y,z),[(77,339),(218,353),(211,312),(172,268),(71,261)],bill,255,48,5)
    part('Chamfered cyan screen with pointed nose lip')

    plum='#4a2454'
    K.rod(V(234,278,103),V(275,278,103),.037,.036,bill,mat='armor',segments=10)
    K.rod(V(268,278,103),V(280,278,103),.023,.022,plum,mat='armor')
    path=[(250,286,107),(247,204,125),(237,161,144),(212,121,181),(155,87,237),(91,79,276),(38,81,291)]
    K.sweep([V(*p) for p in path],.016,plum,mat='armor')
    K.solid([[V(x,85+h*r,297+z*r) for h,z in [(-1,-.36),(-1,.42),(-.4,1),(.48,1),(1,.39),(1,-.39),(.46,-1),(-.46,-1)]]
        for x,r in [(-38,13),(-19,27),(39,30),(66,17)]],['#351636',plum,'#693467',plum],mat='armor')
    part('Single violet microphone on a bent arm')

    gold=('#1e1519','#38201e','#482a24','#623a2e')
    def lock(path,width,depth,axis,palette=gold):
        a,b,c,d=[V(*p) for p in path]
        rings=[]
        for t,r in [(0,.52),(.15,.90),(.32,1),(.51,.94),(.69,.68),(.87,.34)]:
            h=1-t
            center=h**3*a+3*t*h*h*b+3*t*t*h*c+t**3*d
            u=(h*h*(b-a)+2*t*h*(c-b)+t*t*(d-c)).normalized()
            v=u.cross(K.V(axis)).normalized()
            n=v.cross(u)
            rings.append([center+.001*r*(v*x*width+n*y*depth) for x,y in
                [(-1,0),(-.77,.52),(-.31,.96),(-.08,.92),(.05,1),(.41,.76),(.84,.35),(1,0),(.3,-.56),(-.39,-.53)]])
        K.solid(rings,[palette[k] for k in [0,1,2,1,3,2,1,0,0,0]],mat='hair',smooth=True,tip=d)

    # Cropped hair raised behind the brow, tucked inside the strap.
    # Follow the Citizen temple and occiput sections under the swept locks.
    A.loft([(.304,.224,.193,0,-.046),
            (.345,.234,.213,0,-.038),(.413,.207,.22,0,-.016),
            (.47,.153,.168,0,-.018),(.502,.081,.093,0,-.018),
            (.516,.023,.031,0,-.018)],gold[0],'','hair',p=.86,n=32)
    hair=[]
    for j in range(8):
        row=[]
        for i in range(33):
            a=pi*i/16
            b=(1.61-.65*cos(a))*(1-j*.137)
            row.append(V(223*sin(a)*sin(b),273+245*cos(b),-16+222*cos(a)*sin(b)))
        hair.append(row)
    shell(hair,gold[0],lambda p:(-.076*p.x,-.075*(p.y-.273),-.076*p.z),mat='hair')
    for i in range(-4,5):
        x=i*45
        lock([(x*.72,469-abs(x)*.36,135-abs(x)*.16),(x*.92-35,568-abs(x)**2*.0025,71),
              (x*1.06-19,562-abs(x)**2*.0026,-124),(x*1.14+4,404-abs(x)*.34,-239+abs(x)*.46)],49,35,(x*.004,1,0))
    for i in range(-4,5):
        theta=i*.32
        def rear(x,y,r):
            return (x+r*sin(theta),y,-15-r*cos(theta))
        lock([rear(-16,462,151),rear(0,443,217),rear(14,368,247),rear(13,299+7*cos(i*2),218)],
            51,27,(sin(theta),.2,-cos(theta)))
        lock([rear(-10,233,203),rear(2,200,214),rear(18,161,191),rear(33,117+38*abs(sin(theta)),180)],
            41,20,(sin(theta),.2,-cos(theta)))
    part('Cropped windswept hair tucked behind strap')
