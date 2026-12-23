"""Bionic Jaw. 316:330 front and 410:310 profile. Open top and eye line
on a low black retention band, one green scope, looped hoses to the plum
ear block. Ribbed jaw rising to pointed blue vent. Neck measurements
y/half x/forward/back: 347 242 161 -252 / 225 285 265 -268 / 106 223 345 -74.
"""
from math import sin,cos,pi
COVERS='hair'

def model(K,A,shell,part,w):
    V=lambda x,y,z:K.V((x,y,z))*.001
    def plate(mapper,shape,c,top,thick,b=3,mat='armor',edge=None):
        A.panel(lambda a,b,d:mapper(a,b,d*1000),shape,c,'',top*.001,thick*.001,b*.001,mat,edge)

    def mask(rows,c,t=14,mat='armor',mirror=True):
        grid=[]
        for row in rows:
            other=[(-x,y,z) for x,y,z in row[:0:-1]] if mirror else []
            grid.append([V(*p) for p in other+row])
        shell(grid,c,lambda p:(-p.x*t*.0032,0,-p.z*t*.0035),mat=mat,smooth=False)
        return grid

    ink='#10121c'
    black='#201f2b'
    rib='#34313c'
    wine='#4f304d'
    plum='#482456'
    violet='#4b477b'
    blue='#34549c'
    cyan='#399fff'
    def hoop(a,d,h):
        return V((223+d)*sin(a),342+h-24*cos(a),-12-(227+d)*cos(a))
    K.solid([[hoop(a,d,h) for d,h in [(-13,-33),(-13,33),(12,33),(18,27),(18,-27),(12,-33)]]
             for a in (i*.12 for i in range(-18,19))],[ink,ink,black,ink,black,ink],mat='rubber')
    for a in (-1.33,1.33):
        K.solid([[hoop(a+t,d,h) for d,h in [(-12,-36),(-12,36),(23,36),(23,-36)]] for t in (-.105,.105)],
                [rib,black,black,ink],mat='armor')
    K.bar(V(0,318,-249),(.058,.04,.017),black,mat='armor')
    for x in (-26,26):
        K.bar(V(x,318,-266),(.01,.024,.005),wine,mat='armor',bevel=.002)
    part('Open black band with rear clasp')

    # A tightly cropped hairline sits above the exposed temple.
    A.loft([(.334,.219,.164,0,-.072),(.378,.218,.207,0,-.024),
            (.416,.199,.212,0,-.016),(.477,.143,.157,0,-.018),
            (.51,.074,.086,0,-.018),(.519,.02,.024,0,-.018)],'#211821','','hair',p=.85,n=28)
    gold=('#15131d','#211928','#302438','#422942')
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

    for i in range(-4,5):
        x=i*43
        q=x*x*.0026
        lock([(x,406-q*.41,164-q*.78),(x*1.12+46,560-q,135-q*.77),
              (x*1.13+35,582-q,-91),(x*.85+22,407-q*.54,-231+q)],47,34,(x*.004,.87,.1))
    for i in range(-3,4):
        a=i*.383
        lock([(106*sin(a),466,-19-106*cos(a)),(170*sin(a),457,-19-170*cos(a)),
              (236*sin(a),416,-19-236*cos(a)),(232*sin(a),356+9*sin(3*i),-19-232*cos(a))],
             41,23,(sin(a),.22,-cos(a)))
    lock([(-119,428,122),(-96,437,184),(-22,393,209),(34,342,222)],33,24,(0,.2,1))
    part('Cropped dark hair above band')
    for s in (-1,1):
        side=lambda z,y,d:V(d*s,y,z)
        plate(side,[(-74,323),(118,323),(141,181),(36,116),(-81,131)],ink,262,63,7,'rubber')
        plate(side,[(-84,352),(106,352),(127,305),(98,271),(-81,267)],plum,270,38,6)
        for i in range(2):
            plate(side,A.rect(13+47*i,312,23,84),'#195055',283,26)
        block=[(-61,242),(-34,274),(62,274),(86,244),(86,137),(52,106),(-31,106),(-61,139)]
        plate(side,block,violet,288,76,8)
        plate(side,A.shrink(block,.83),ink,292,26,4)
        for j in range(5):
            plate(side,A.rect(11,143+j*23,71,12),violet,298,17,3)
        plate(lambda x,y,d:V(x*s,y,d),A.rect(250,190,56,136),ink,92,36)
        for j in range(5):
            K.bar(V(252*s,141+j*24,91),(.018,.006,.008),violet,mat='armor',bevel=.002)
        # Variable-angle side wall. The ribs follow a single jaw contour.
        def cheek(t,h,d):
            a=t*pi*.5
            x=(224+d)*cos(a)+38*sin(a)
            z=57+(211+d)*sin(a)
            return V(x*s,h-57*t,z)
        for i in range(7):
            def lamella(t,h,d):
                return [cheek(t,h,d),cheek(t,h,d-28),cheek(t,65,d-28),cheek(t,65,d)]
            x=i/7
            K.solid([lamella(t,218,0) for t in (x,x+1/7)],[ink],mat='rubber')
            K.solid([lamella(t,213,13) for t in (x+.008,x+.139)],[rib,ink,ink,black],mat='armor')
            K.solid([[cheek(t,y,d) for y,d in [(114,1),(114,17),(57,17),(50,6),(51,-18),(115,-18)]]
                for t in (x+.004,x+.14)],[wine,wine,black,ink,ink,black],mat='armor')
            if i in (1,2,3,4):
                K.sweep([cheek(x+.052,h,17) for h in (57,98)],.004,ink,mat='rubber',segments=6)
    part('Articulated jaw scales and vented violet ear housings')

    K.sweep([V(x,y,z) for x,y,z in [(-249,221,-32),(-299,223,-106),(-304,238,-148),(-298,275,-169),(-265,327,-186),(-231,358,-165),(-203,364,-146),(-160,367,-163)]],
            .019,'#144745',mat='rubber')
    K.sweep([V(x,y,z) for x,y,z in [(-228,86,94),(-262,75,-48),(-267,81,-112),(-263,108,-169),(-251,177,-221),(-232,298,-254),
            (-171,386,-241),(-119,403,-221),(-63,384,-213),(-52,339,-240)]],.017,'#1a2340',mat='rubber')
    K.rod(V(-228,84,73),V(-228,84,117),.027,.028,black,mat='armor')
    K.rod(V(-65,370,-223),V(-53,337,-237),.027,.026,black,mat='armor')
    for x,y,z in [(-298,274,-171),(-288,224,-80),(-267,86,-126)]:
        K.torus(V(x,y,z),(0,1,0) if y>254 else (0,0,1),.018,.003,black,mat='armor',count=12)
    part('Paired teal and navy hoses with ferrules')

    K.solid([[V(w*u,y,z+r*v) for u,v in [(-1,-1),(-1,.33),(-.56,.97),(.56,.97),(1,.33),(1,-1)]]
        for w,y,z,r in [(62,9,268,44),(97,31,271,59),(114,91,281,63),(114,174,283,61),(90,202,279,58),(42,246,256,36)]],
        [violet,violet,'#36335d',violet,violet,ink],mat='armor')
    front=lambda x,y,d:V(x,y,d)
    window=[(-59,172),(-47,185),(48,185),(60,172),(55,105),(45,97),(-46,97),(-56,107)]
    plate(front,window,ink,349,29,5)
    K.R.MATERIALS['Blue muzzle']=(.25,.2,'#116cff',.81)
    for i in range(4):
        plate(front,A.rect(0,111+18*i,80+3*i,14),cyan,353,11,2,'Blue muzzle')
    for i in range(3):
        plate(lambda x,y,d:V(x,y,d+y*.36),A.rect(0,41+i*19,84+6*i,11),ink,321,23,2)
    K.bar(V(0,15,268),(.054,.016,.035),black,mat="armor")
    for s in (-1,1):
        cheek=lambda x,y,d:V(x*s,y,d-(x-60)*.69)
        plate(cheek,[(60,181),(93,196),(132,171),(132,24),(98,12),(60,54)],'#34315d',347,84,6)
        plate(cheek,[(71,177),(100,183),(124,163),(124,37),(96,21),(71,53)],'#545187',352,19,5)
    part('Pointed violet muzzle and blue louvres')

    # Scope suspended from one upper ear mount, leaving the bridge and other eye open.
    bracket=lambda z,y,d:V(d+.42*(126-z),y,z)
    plate(bracket,[(80,333),(157,326),(202,293),(213,241),(146,224),(98,263)],black,230,55,6)
    origin=V(168,268,193)
    axis=K.V((.19,0,.98)).normalized()
    def tube(a,b,r,c,mat='armor'):
        K.rod(origin+a*.001*axis,origin+b*.001*axis,r*.001,r*.001,c,mat=mat,segments=12,bevel=.003)
    tube(-39,22,62,ink)
    tube(16,48,54,'#414254')
    tube(43,57,48,'#15563f')
    K.torus(origin+axis*.057,axis,.041,.007,'#103320',mat='armor',count=16)
    K.R.MATERIALS['Green sight']=(.125,.25,'#11ed45',.18)
    K.ball(origin+axis*.055,(.038,.038,.016),'#058639',mat='Green sight',segments=16,rings=8)
    K.ball(origin+axis*.067+V(-9,11,0),(.009,.009,.006),'#bcffcd',mat='glass',segments=8,rings=4)
    part('Monocular green rangefinder')

