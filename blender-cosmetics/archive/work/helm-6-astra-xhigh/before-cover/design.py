"""Flight goggles. Sheet front 285:316, profile 342:323. Blue cheeks hold
a shallow striped peak, violet glass with points, rust leather underchin cup.
Strap closes the open back. Stations y / half x / forward / aft, neck mm:
441 165 308 100    337 274 365 -92    241 283 314 -244    87 225 257 112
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

    ink='#172432'
    blue='#376d88'
    edge='#83bccb'
    tan='#a84d32'
    for s in (-1,1):
        side=lambda z,y,d:V(d*s,y,z)
        plate(side,[(-89,329),(111,326),(151,250),(115,132),(71,108),(-79,196)],ink,263,59,7,'rubber')
        plate(side,[(42,290),(150,292),(155,154),(115,104),(54,149)],'#195371',269,55,6)
        plate(side,[(-131,303),(-115,366),(-17,386),(50,382),(123,301),(64,271),(18,303)],blue,281,53,6)
        plate(side,[(-117,314),(-108,356),(32,362),(90,309),(63,297),(28,320)],'#274c67',285,16,5)
        plate(side,[(36,284),(111,284),(140,250),(118,116),(56,120),(13,214),(13,261)],'#6e3024',284,37,5,'leather')
        plate(side,[(34,280),(101,280),(124,250),(122,121),(71,119),(19,207),(19,262)],tan,291,30,5,'leather')
    def strap(a,h,d):
        return V((222+d)*sin(a),270+h,-25-(213+d)*cos(a))
    K.solid([[strap(a,h,d) for h,d in [(-28,-8),(28,-8),(28,6),(24,10),(-24,10),(-28,6)]]
             for a in (pi*i/24 for i in range(-12,13))],[ink],mat='rubber',smooth=True)
    part('Open rear band and finned cheek frames')

    top=[
        [(0,476,113),(76,472,109),(163,437,64),(211,396,-8),(243,365,-94)],
        [(0,471,211),(86,469,205),(169,435,172),(225,409,86),(255,363,27)],
        [(0,434,307),(97,432,296),(183,415,252),(232,392,183),(263,319,114)],
        [(0,409,328),(103,406,319),(185,394,285),(235,362,207),(267,301,126)]]
    shell([[V(x,y,z) for x,y,z in [(-x,y,z) for x,y,z in row[:0:-1]]+row] for row in top],
          blue,lambda p:(-.063*p.x,-.019,-.028*p.z),mat='armor',smooth=False)
    shell([[V(x,y,z) for x,y,z in row] for row in
        [[(-54,477,108),(0,480,109),(54,477,108)],[(-57,475,207),(0,478,211),(57,475,207)],
         [(-62,439,306),(0,441,311),(62,439,306)],[(-64,409,331),(0,411,334),(64,409,331)]]],
        '#c75229',(0,-.012,-.008),mat='armor',smooth=False)
    peak=mask([
        [(0,424,332),(100,422,325),(175,407,311),(228,373,242),(266,315,141),(269,314,72)],
        [(0,396,379),(103,394,374),(182,378,330),(245,336,267),(282,280,151),(281,281,73)],
        [(0,386,375),(103,384,371),(182,368,329),(245,326,266),(282,270,150),(281,271,73)]],edge,24)
    K.sweep(peak[-1],.006,ink,mat='rubber')
    part('Low cyan peak with tangerine ridge')

    glass=pane('Deep violet polarized glass',.81)
    lens=mask([
        [(0,390,323),(100,389,316),(172,374,288),(195,362,265),(223,318,224),(245,304,156)],
        [(0,195,307),(103,194,302),(170,191,288),(195,189,273),(221,193,234),(242,208,156)]],
        '#383471',11,glass)
    K.sweep(lens[1],.005,'#252449',mat='armor')
    for s in [-1,1]:
        plate(lambda x,y,d:V(s*x,y,285+d-.73*(x-176)),
              [(174,194),(197,193),(188,157),(163,113),(177,160)],'#353170',3,14,2,glass)
        for x,t in [(52,23),(92,7)]:
            shell([[V(s*(x+h*58+j*t),206+h*153,309+h*14-.053*(x+h*58+j*t)) for j in (0,1)] for h in (0,.33,.66,1)],
                 '#968bd7',(0,0,-.005),mat=glass)
    K.sweep(lens[0],.014,ink,mat='rubber')
    part('Wide violet lens with downward swept points')

    rows=[
        [(0,90,250),(75,95,242),(142,107,220),(209,139,173),(259,182,127),(288,221,46)],
        [(0,40,234),(75,40,222),(149,54,201),(220,81,155),(263,112,101),(288,191,21)]]
    mask(rows,'#893423',25,'leather')
    mask([
        [(0,108,253),(77,108,246),(94,92,244)],
        [(0,99,263),(78,98,257),(99,88,249)],
        [(0,37,247),(72,37,241),(96,49,234)],
        [(0,28,228),(71,28,222),(87,46,219)]],tan,39,'leather')
    for s in (-1,1):
        K.sweep([V(s*x,y,z) for x,y,z in [(94,94,235),(142,102,218),(209,134,171),(259,177,125)]],.003,'#c96a46',mat='leather',segments=6)
    part('Curved leather chin harness and padded cup')
    for s in (-1,1):
        K.rod(V(283*s,244,64),V(301*s,244,64),.026,.026,ink,mat='armor',segments=12)
        K.rod(V(298*s,244,64),V(306*s,244,64),.019,.016,edge,mat='armor',segments=10)
        for k in range(5):
            y=148+15*k
            K.rod(V(291*s,y,101),V(291*s,y+8,101),.002,.002,'#d68b52',mat='leather',segments=5,bevel=.0005)
    K.bar(V(0,270,-243),(.055,.037,.012),blue,mat='armor',bevel=.005)
    K.bar(V(0,270,-253),(.04,.023,.006),ink,mat='rubber',bevel=.003)
    K.bar(V(0,270,-259),(.008,.027,.005),edge,mat='armor',bevel=.002)
    part('Chin strap hinge, edge stitching and rear clasp')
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
    A.loft([(.268,.221,.219,0,-.012),(.296,.23,.225,0,-.014),
            (.345,.234,.237,0,-.011),(.413,.207,.22,0,-.016),
            (.47,.153,.168,0,-.018),(.502,.081,.093,0,-.018),
            (.516,.023,.031,0,-.018)],gold[0],'','hair',p=.86,n=32)
    hair=[]
    for j in range(8):
        row=[]
        for i in range(33):
            a=pi*i/16
            b=(1.56-.77*cos(a))*(1-j*.137)
            row.append(V(223*sin(a)*sin(b),273+245*cos(b),-16+222*cos(a)*sin(b)))
        hair.append(row)
    shell(hair,gold[0],lambda p:(-.076*p.x,-.075*(p.y-.273),-.076*p.z),mat='hair')
    for i in range(-4,5):
        x=i*45
        lock([(x*.72,469-abs(x)*.36,104-abs(x)*.16),(x*.92-35,568-abs(x)**2*.0025,71),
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

