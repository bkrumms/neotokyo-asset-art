"""Windswept Gold Locks
Icon 104:70 and sheet front 434:320, profile 392:325. Left fan and
opposite recurved hook, turquoise teardrop, leaf cloth with a tucked nape.
Cross sections from both views in mm at the neck pivot (y, half x, z+, z-)
520  190 190 -250    365  333 315 -379    195 295 223 -469
"""
from math import sin,cos,tau
COVERS='hair'

def model(K,A,shell,part,w):
    V=lambda x,y,z:K.V((x,y,z))*.001
    def stocking(x,y,z,rx,ry,angle,fold,twist):
        ring=[]
        for i in range(48):
            a=tau*i/48
            f=fold*(sin(6*a+twist)+.45*sin(9*a+.4*twist))
            d=sin(a)*(ry+f)
            ring.append(V(x+cos(a)*(rx+f),y+d*sin(angle),z+d*cos(angle)))
        return ring
    # Cut across the bias, then roll the seam outward.
    body=[
        (0,316,-16,239,260,.69,0,0),(0,320,-18,263,288,.69,1,0),
        (0,340,-38,268,294,.69,3,.1),(0,367,-60,271,288,.70,6,.3),
        (0,402,-92,264,260,.77,10,.7),(6,422,-140,239,222,.94,13,1.3),
        (15,422,-202,205,185,1.18,16,1.8),(38,402,-265,164,151,1.5,16,2.3),
        (62,368,-319,119,117,1.84,14,2.5),(80,308,-359,90,86,2.14,12,2.2),
        (92,240,-388,76,66,2.37,8,1.6),(105,206,-399,55,45,2.42,7,1.3),
        (123,168,-427,36,32,2.29,4,1.1),(156,114,-477,5,5,2.24,0,1)]
    K.solid([stocking(*v) for v in body],['#1f511a'],mat='cloth',smooth=True)
    band=[(311,-9,240,260),(311,-9,260,288),(315,-14,272,297),(338,-33,278,302),(347,-42,275,298),(350,-44,262,284)]
    seam=[stocking(0,y,z,x,r,.69,0,0) for y,z,x,r in band]
    shell([r+[r[0]] for r in seam],'#2a6224',lambda p:(-p.x*.05,-(p.y-.326)*.05,-(p.z+.02)*.05),mat='cloth')
    K.sweep(seam[3]+[seam[3][0]],.0028,'#70873e',mat='cloth',segments=6)
    part('Bias folded green stocking and flopped point')

    def lock(path,width,depth,axis=(0,0,1),base='#bd9132'):
        a,b,c,d=[V(*p) for p in path]
        rings=[]
        for t,r in [(0,.40),(.12,.78),(.25,.97),(.38,1),(.53,.88),(.67,.70),(.82,.46),(.94,.17)]:
            h=1-t
            center=h**3*a+3*t*h*h*b+3*t*t*h*c+t**3*d
            u=(h*h*(b-a)+2*t*h*(c-b)+t*t*(d-c)).normalized()
            v=u.cross(K.V(axis)).normalized()
            n=v.cross(u)
            rings.append([center+.001*r*(v*x*width+n*y*depth) for x,y in
                [(-1,0),(-.86,.39),(-.62,.79),(-.37,.86),(-.22,1),(-.10,.95),(.31,.87),(.55,.77),(.83,.49),(1,0),(.48,-.59),(-.48,-.59)]])
        K.solid(rings,['#866120',base,'#e1b348',base,'#f2d470','#d5a33e','#edc25d',base,'#ad792a','#805219','#865a1c','#8e601c'],mat='hair',smooth=True,tip=d)

    lock([(92,498,99),(-40,487,168),(-114,423,267),(-192,231,255)],58,42)
    lock([(80,508,122),(-39,436,222),(-226,332,238),(-324,173,111)],74,58)
    lock([(101,495,139),(-23,447,206),(-196,344,320),(-387,232,203)],52,45)
    lock([(89,505,130),(48,485,235),(-44,344,301),(-71,288,293)],44,32)
    lock([(90,506,140),(160,453,214),(178,305,233),(136,174,224)],36,38)
    part('Swept gold fan and long tapered forelock')

    lock([(113,458,118),(205,473,232),(308,469,166),(357,335,130)],69,64)
    lock([(155,431,110),(252,400,144),(309,300,153),(298,209,144)],45,46)
    lock([(193,364,93),(235,325,98),(282,267,135),(255,137,145)],46,44)
    for s in (-1,1):
        lock([(s*205,382,62),(s*251,305,75),(s*239,216,86),(s*258,172,4)],58,41,(s,0,.25))
        for j in range(4):
            a=.25+.385*j
            def under(r,h,d):
                return (s*r*cos(a)-d*(.45+.5*sin(a)),h,-r*sin(a))
            lock([under(206,329,0),under(219,270,0),under(216,181,14),under(205,107-18*cos(6*a),49)],
                 62,36,(s*cos(a),0,-sin(a)))
    part('Split hook and nape feathering')

    K.sweep([V(-245,248,155),V(-260,215,151),V(-263,174,158),V(-259,155,165)],.005,'#8c6525',mat='gold')
    K.torus(V(-261,163,163),(0,0,1),.011,.003,'#dfa63d',count=12)
    K.sweep([V(-259,159,165),V(-259,147,165),V(-259,122,165),V(-265,110,165),V(-266,100,165),V(-263,76,165)],
            [.007,.014,.019,.014,.016,0],'#13a99e',hint=(0,0,1),mat='glass',segments=10)
    part('Gold hook and turquoise earring')
