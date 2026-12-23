"""Sage Scanner. Front 355/320, side 377/350.
A thin lavender lens hinged from chamfered graphite cups, above them a paired
detector and swept sage tuft. Stepped strap closes below back hair.
Height / half x / forward / aft in mm:
550 174 319 -162    352 283 305 -286   238 314 311 -245   132 296 88 -195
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

    gold=('#16281e','#2b452d','#466442','#73975d')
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

    hair=[]
    for j in range(10):
        row=[]
        for i in range(33):
            a=pi*i/16
            b=(1.49-.34*cos(a)+.16*(1-cos(a)))*(1-j*.108)
            row.append(V(236*sin(a)*sin(b),289+253*cos(b),-19+238*cos(a)*sin(b)))
        hair.append(row)
    shell(hair,gold[0],lambda p:(-.08*p.x,-.08*(p.y-.289),-.08*p.z),mat='hair')
    K.ball((0,.539,-.018),(.02,.006,.02),gold[1],mat='hair',segments=10,rings=4)
    for i in range(-6,7):
        a=i*.231
        u,v=sin(a),cos(a)
        def rear(x,y,r):
            return (x+r*u,y,-19-r*v)
        lock([rear(-30,511,75),rear(-9,519,206),rear(25,396,239),rear(2,327+20*sin(i*2),218)],55,28,(u,.27,-v))
        lock([rear(0,354,192),rear(3,252,247),rear(24,187,234),rear(18,72+21*sin(i*2.4)+72*abs(u),171)],45,25,(u,-.1,-v))
    part('Combed crown and overlapping nape points')

    lock([(-65,507,31),(53,583,122),(136,511,188),(236,448,206)],75,48,(.2,1,.6))
    lock([(168,364,20),(211,392,173),(229,436,216),(265,493,281)],58,42,(.7,.2,1))
    lock([(0,413,117),(103,498,232),(193,454,285),(225,366,277)],62,44,(.5,0,1))
    lock([(-176,392,63),(-125,516,173),(-29,540,282),(202,473,330)],74,54,(-.5,1,.8))
    lock([(-143,443,68),(-95,472,216),(52,474,316),(326,563,360)],71,52,(-.5,1,.8))
    lock([(-94,428,129),(-29,493,235),(136,427,309),(343,493,353)],59,46,(0,1,.85))
    lock([(48,487,71),(167,453,161),(213,514,238),(245,383,270)],62,48,(.6,.2,1))
    lock([(-169,408,49),(-153,441,173),(-114,538,214),(155,546,303)],58,38,(-.5,1,.6))
    for t in (0,1):
        lock([(-198,281,0),(-238,166,18),(-239,77,-14),(-273+37*t,33-15*t,-46+34*t)],25,22,(-1,0,.25))
    part('Raked quiff and tail below receiver')

    ink='#151421'
    shellc='#333345'
    def arch(angle,offset,wide):
        return V((259+offset)*sin(angle),300+(260+offset)*cos(angle),wide-24)
    def rib(f,start,end,n,width,depth,c):
        K.solid([[f(start+(end-start)*i/n,d,z) for d,z in
            [(0,-width+6),(5,-width),(depth-5,-width),(depth,-width+6),(depth,width-6),(depth-5,width),(5,width),(0,width-6)]]
            for i in range(n+1)],[ink,ink,shellc,c,shellc,ink,ink,ink],mat='armor')
    rib(arch,-1.55,1.55,22,52,24,'#393c52')
    rib(arch,-.285,.285,5,57,34,ink)
    def strap(a,d,h):
        return V((252+d)*sin(a),340-38*cos(a)+h,-24-(240+d)*cos(a))
    rib(strap,-1.58,1.58,20,35,23,'#272539')
    for s in [-1,1]:
        rib(strap,1.04*s,1.17*s,2,39,27,shellc)
        K.bar(V(264*s,341,-23),(.027,.046,.061),shellc,mat='armor',bevel=.008)
    part('Graphite headband with sliding adjusters')

    for s in [-1,1]:
        side=lambda z,y,d:V(d*s,y,z)
        box=[(-94,298),(-67,322),(48,322),(79,303),(79,136),(48,97),(-53,97),(-94,133)]
        plate(side,box,ink,300,81,9,'rubber')
        plate(side,A.shrink(box,.958),shellc,315,39,11)
        plate(side,A.shrink(box,.791),'#262535',319,8,3)
        plate(side,[(60,296),(80,296),(80,144),(60,129)],ink,319,15)
        if s==1:
            plate(side,[(1,131),(77,173),(91,105),(143,62),(126,49),(76,71)],shellc,293,46,6)
        K.bar(V(270*s,254,85),(.027,.081,.028),ink,mat='rubber')
        K.rod(V(259*s,271,99),V(291*s,271,99),.027,.027,'#54566a',mat='armor')
    part('Recessed scanner phones, pivot and short return')

    glass=pane('Lavender optical acrylic',.47)
    def lens(a,h,d=0):
        return V((266+d)*sin(a),h,96+(215+d)*cos(a))
    angles=[pi*i/40 for i in range(-20,21)]
    for h in [179,316]:
        K.sweep([lens(a,h) for a in angles],.0037,'#996b9d',mat='armor',segments=6)
    shell([[lens(a,h) for a in angles] for h in (179,316)],'#bb8ec4',lambda p:(-p.x*.026,0,-(p.z-.096)*.03),mat=glass)
    for x,r in [(-.54,.032),(-.31,.102),(.36,.015)]:
        shell([[lens(x+t*.52+j*r,187+t*121,1.6) for j in (0,1)] for t in (0,.33,.67,1)],'#ffe5f9',(0,0,-.002),mat=glass)
    part('Translucent panoramic pane and reflection facets')

    K.sweep([V(-251,347,15),V(-242,355,132),V(-208,353,211),V(-150,353,251)],.032,ink,mat='armor',segments=8)
    K.bar(V(-128,354,246),(.076,.039,.042),shellc,mat='armor',bevel=.009)
    K.bar(V(-128,354,288),(.067,.032,.009),ink,mat='rubber')
    for x,r,c in [(-151,.022,'#ee3113'),(-94,.012,'#55ed21')]:
        K.rod(V(x,355,293),V(x,355,303),r+.005,r+.005,'#464657',mat='armor',segments=8)
        K.rod(V(x,355,301),V(x,355,311),r,r*.93,c,mat='glass',segments=8)
    part('Red and green detector on elbow bracket')
