"""Violet mic shades. 279 by 326 front, 313 by 318 profile.
Auburn upward break and curled widow's peak, single translucent indigo eyepiece,
rectangular teal receiver and dogleg boom. Hair falls to V closure.
y/half width/forward/aft in millimetres:
542 194 234 -302   405 257 304 -341   244 292 292 -268    107 264 292 -225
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

    gold=('#2d171c','#512928','#663332','#884540')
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
            b=(1.48-.36*cos(a)+.18*(1-cos(a)))*(1-j*.108)
            row.append(V((236+11*max(0,cos(a)))*sin(a)*sin(b),289+263*cos(b),-19+(238+14*max(0,cos(a)))*cos(a)*sin(b)))
        hair.append(row)
    shell(hair,gold[0],lambda p:(-.08*p.x,-.08*(p.y-.289),-.08*p.z),mat='hair')
    K.ball((0,.549,-.018),(.02,.006,.02),gold[1],mat='hair',segments=10,rings=4)

    for i in range(-5,6):
        a=i*.279
        u,v=sin(a),cos(a)
        def rear(x,y,r):
            return (x+r*u,y,-19-r*v)
        h=61+71*abs(u)+15*cos(3*i+1)
        lock([rear(30,458,123),rear(34,394,234),rear(15,253,284),rear(-14,h,195)],63,45,(u,-.1,-v))
        lock([rear(7,446,115),rear(-9,427,254),rear(-28,375,287),rear(-46,h+104,257)],52,42,(u,.2,-v))
    for i in range(-3,4):
        x=i*57
        lock([(x*.5,490,51),(x,590-abs(x)*.24,-119),(x*1.4,504-abs(x)*.3,-229),(x*1.25,321+21*sin(i*3.4),-309)],61,42,(x*.003,.7,-1))
    part('Crisscrossed chestnut nape')

    for s in [-1,1]:
        for i in range(3):
            lift=(i*54)+(10 if s>0 else -5)
            lock([(103*s,417,102),(235*s,424+lift,39),(253*s,360+lift,-108),((211+i*27)*s,213+lift*1.4,-279-i*25)],60,49,(s,.35,0))
        lock([(29,430,156),(136*s,501,192),(232*s,432,140),(214*s,330,88)],48,45,(.4*s,.6,.6))
    lock([(28,415,168),(77,579,295),(266,505,-103),(313,499,-246)],74,63,(.3,1,.3))
    lock([(42,409,160),(110,565,245),(194,546,145),(222,607,-99)],61,48,(.5,1,.2))
    lock([(31,414,159),(95,549,249),(38,576,61),(96,676,-108)],61,51,(.25,1,.5))
    lock([(21,417,175),(-30,576,213),(-47,521,-5),(-146,683,-193)],78,67,(0,1,.2))
    lock([(10,411,154),(-66,578,228),(-147,489,-71),(-242,588,-300)],69,58,(-.3,1,.1))
    lock([(19,400,150),(-92,528,198),(-188,494,-100),(-307,475,-288)],62,58,(-.4,1,.2))
    lock([(18,419,153),(43,510,236),(11,535,225),(-26,595,167)],40,37,(.3,.8,.6))
    lock([(26,437,174),(50,438,223),(78,411,269),(73,346,275)],30,30,(0,1,.5))
    part('High windblown crest with front curl')

    dark='#16222e'
    teal='#224457'
    indigo='#2d2665'
    side=lambda z,y,d:V(-d,y,z)
    cup=[(-73,283),(-45,310),(61,310),(61,121),(41,106),(-32,124),(-73,173)]
    plate(side,cup,dark,267,58,8,'rubber')
    plate(side,cup,teal,291,43,9)
    plate(side,A.shrink(cup,.865),'#31576b',297,14,6)
    plate(side,A.rect(27,257,11,61),dark,300,5,1)
    block=[(-39,166),(-7,124),(-78,67),(-119,121)]
    plate(side,block,'#292539',285,80,8)
    plate(side,A.shrink(block,.76),'#39354f',289,15,5)
    K.rod(V(-252,297,36),V(-252,372,36),.025,.025,teal,mat='armor')
    K.rod(V(-252,328,36),V(-252,340,36),.027,.027,dark,mat='armor')
    K.solid([[V(x+d,y+h,z-d*bend) for d,h in [(-13,-33),(13,-33),(18,-28),(18,28),(13,33),(-13,33),(-18,28),(-18,-28)]]
        for x,y,z,bend in [(-240,246,44,0),(-232,244,137,.3),(-203,252,204,.7),(-174,256,230,1)]],
        [indigo,'#383569',indigo,'#514484'],mat='armor')
    plate(side,A.rect(73,242,24,84),'#241b4c',267,46,4)
    part('Single teal receiver and hinged indigo arm')

    glass=pane('Violet monocular',.48)
    eyepiece=lambda x,y,d=0:V(x-17*max(0,(x+160)/140),y,266+(x+22)*.186+d)
    plate(eyepiece,[(-202,282),(-171,294),(-163,291),(-163,218),(-201,220)],indigo,4,27)
    shape=[(-174,297),(-154,297),(-150,302),(-51,302),(-45,297),(-20,297),(-20,206),(-29,206),(-29,194),(-59,194),(-63,188),(-129,188),(-161,217),(-174,217)]
    plate(eyepiece,shape,'#8c80df',4,10,2,glass)
    K.sweep([eyepiece(x,y,0) for x,y in shape+[shape[0]]],.004,'#443977',mat='armor',segments=6)
    for shape in [[(-157,239),(-157,253),(-120,293),(-106,293)],
                  [(-138,212),(-126,199),(-110,199),(-30,285),(-30,291),(-65,291)],
                  [(-82,198),(-73,198),(-29,244),(-29,254)]]:
        plate(eyepiece,shape,'#cfcaff',5.5,3,0,glass)
    part('Hinged single-eye violet display')
    p=[V(-271,154,42),V(-260,149,106),V(-218,106,198),V(-181,94,235),V(-151,91,255),V(-59,83,288)]
    plate(lambda z,y,d:V(-d,y,z),[(12,171),(47,191),(105,175),(90,117),(50,112),(22,121)],teal,312,78,7)
    K.rod(V(-307,153,54),V(-318,153,54),.025,.023,dark,mat='armor',segments=10)
    K.sweep(p,(.016),indigo,mat='armor',segments=8)
    K.bar(V(-32,82,286),(.049,.037,.039),'#333148',mat='armor',bevel=.009)
    K.bar(V(-32,82,324),(.035,.022,.005),dark,mat='rubber',bevel=.003)
    for x in (-54,-39,-24,-9):
        K.bar(V(x,82,327),(.003,.016,.003),'#4d4961',mat='armor',bevel=.001)
    part('Dogleg arm and box microphone')
