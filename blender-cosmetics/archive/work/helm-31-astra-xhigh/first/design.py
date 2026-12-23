# Furnace Crown. Front width 294/244 below flames, depth 330/244 shortened for icon.
# y | x, forward, rear: 500 | 191,146,-182 ; brow 365 | 240,197,-218 ;
# cheek 176 | 269,238,-188 ; chin -24 | 103,304,75 ; fire tip y 697.
# Rust-stepped box cheeks, segmented violet louver, paired glacier-blue mouth steps.
# Back closes over the forge insulation with a recessed steel exhaust and folded lip.

import math

COVERS = 'head'


def model(K, A, shell, part, w):
    # Section coordinates in thousandths of one game unit, neck pivot at zero.
    def xyz(x,y,z):
        return x*.001,y*.001,z*.001

    def plate(frame, outline, color, top, depth, bevel=4, mat='armor', edge=None):
        A.panel(lambda a,b,d: xyz(*frame(a,b,d*1000)), outline, color, '',
                top*.001, depth*.001, bevel*.001, mat, edge)

    def front(x,y,d):
        return x,y,d

    def back(x,y,d):
        return x,y,-d

    def side(s):
        return lambda z,y,d: (s*d,y,z)

    def solid(rows, colors, mat='armor', smooth=False):
        K.solid([[xyz(*p) for p in row] for row in rows],
                [colors] if isinstance(colors,str) else colors, '', mat, smooth)

    def pin(a,b,r1,r2,color,mat='steel',n=12):
        K.rod(xyz(*a),xyz(*b),r1*.001,r2*.001,color,'',mat,segments=n,bevel=.002)

    def line(points,r,color,mat='steel'):
        K.sweep([xyz(*p) for p in points],r*.001,color,'',mat,segments=6)

    def mirror(half):
        return [(-x,y) for x,y in reversed(half)]+half

    def ring(y,half):
        return [(x,y,z) for x,z in mirror(half)]

    red,lit,wine='#9e4137','#c56350','#642823'
    blue,steel,edge='#244855','#426782','#7c9fb3'
    ink,coals='#0f1820','#33211d'
    lavender,purple='#8074a4','#4b405e'
    solid([ring(y,r) for y,r in [
        (2,[(91,160),(181,112),(171,-28),(126,-102)]),
        (133,[(112,186),(192,155),(194,-107),(129,-187)]),
        (300,[(108,181),(197,141),(202,-119),(142,-203)]),
        (377,[(114,177),(198,148),(210,-141),(122,-196)])]],wine)
    for s in (-1,1):
        f=side(s)
        plate(f,[(-175,302),(-119,370),(135,374),(184,279),(177,6),
                 (109,-6),(-49,21),(-180,157)],red,201,74,9)
        plate(f,[(-146,283),(-100,343),(113,329),(106,188),(62,149),
                (55,9),(-47,27),(-159,151)],wine,209,40,6)
        plate(f,[(-140,111),(-128,234),(-41,259),(38,246),(41,72),(-65,46)],ink,256,88,8)
        plate(f,[(-155,118),(-136,237),(-59,255),(-13,225),(-15,68),(-63,52)],red,276,87,8)
        plate(f,[(-11,76),(-11,225),(-24,238),(-33,73)],lit,280,46,4)
        for y in range(88,232,32):
            plate(f,A.rect(11,y,56,20),blue,260,42,3,'steel')
        plate(f,[(75,17),(71,143),(122,193),(119,347),(171,353),(192,206),
                 (172,25)],lit,215,56,6)
        plate(front,[(s*x,y) for x,y in [(104,-19),(185,-1),(193,243),(116,271)]],red,205,124,7)
        plate(front,[(s*x,y) for x,y in [(106,-9),(158,-2),(159,117),(109,166)]],lit,219,54,5)
    part('Forged shoulders and flared exhausts')

    # Nine lavender louver caps on a beveled horizontal register.
    plate(front,mirror([(172,181),(182,271)]),purple,236,89,7)
    for i in range(-4,5):
        x=i*38
        frame=lambda a,y,d:(x+a,y,250-abs(i)*2-.035*i*a+d-.17*(y-235))
        plate(frame,A.rect(0,227,36,78),lavender,1,54,4,'steel','#c3bae0')
    plate(side(1),[(137,39),(208,34),(264,84),(239,187),(155,184)],blue,107,214,7)
    plate(side(1),[(223,81),(268,87),(245,184),(204,185)],edge,101,202,6,'steel')
    plate(side(1),[(127,5),(224,-23),(302,-23),(305,21),(259,77),(177,74)],blue,111,222,7)
    plate(side(1),[(235,-17),(308,-15),(308,23),(266,76),(213,74)],edge,103,206,6,'steel')
    part('Lavender shutter and twin stepped mouth')
    # Forge rim. Each tooth follows a section of the octagonal opening.
    loop=[(58,205),(160,200),(221,126),(226,-85),(168,-198),(78,-216)]
    solid([ring(y,[(x*k,z*k) for x,z in loop]) for y,k in [(294,.94),(318,1),(386,.966)]],red)
    plate(front,mirror([(42,281),(67,311),(61,387)]),blue,214,56,8)
    plate(front,A.rect(0,368,127,21),lit,224,39,4)
    path=mirror(loop)
    def node(p,y,k):
        return (k*p[0],y,k*p[1])
    for i,(p,q) in enumerate(zip(path,path[1:]+path[:1])):
        n=max(1,round(math.dist(p,q)/39))
        def interp(t):
            return tuple(a+(b-a)*t for a,b in zip(p,q))
        if i==len(loop)-1:
            continue
        for j in range(n):
            a=interp((j+.027)/n)
            b=interp((j+.973)/n)
            solid([[node(a,y,k),node(b,y,k),node(b,y,k-.18),node(a,y,k-.18)]
                 for y,k in [(371,.969),(387,.991),(468,.858),(475,.831)]],[steel,blue,ink,blue])
    plate(lambda x,z,y:(x,y,z),mirror([(91,163),(141,124),(162,-91),(111,-170)]),
          coals,393,42,5)
    for x in range(-120,121,30):
        K.bar(xyz(x,401,0),xyz(8,12,142),ink,'','steel',bevel=.003)
    part('Cast uprights and recessed open grate')

    # Volumetric tongues taper through displaced hexagonal sections.
    def tongue(x,z,h,r,lean,c,d,mat):
        rows=[]
        for t,k,u,v in [(0,.67,0,0),(.26,1,-.23,-.09),(.49,.83,.22,.04),
                        (.68,.53,.06,.29),(.86,.29,.18,.60),(1,.034,0,1)]:
            rows.append([(x+lean*v+r*(a*k+u),386+h*t,z+.66*r*b*k-19*t)
                        for a,b in [(-.64,1),(.37,1),(1,.21),(.56,-1),(-.48,-1),(-1,-.31)]])
        solid(rows,[c,d,d,c,d,d],mat)
    for x,z,h,r,a in [(-102,-13,221,47,-22),(-39,-42,279,59,-14),(20,-18,307,66,18),
                     (89,-14,238,57,24),(117,36,190,34,12),(-73,55,201,54,19),
                     (1,43,238,61,-9),(55,45,196,49,10)]:
        tongue(x,z,h,r,a,'#ff842b','#f33712','armor')
    for x,z,h,r,a in [(-74,89,128,38,-5),(-6,99,195,51,13),(57,99,143,48,26),
                     (-61,-91,155,52,-9),(32,-78,203,59,22)]:
        tongue(x,z,h,r,a,'#ffc954','#ff9c25','armor')
    tongue(0,129,154,42,-8,'#ffefac','#ffce5f','glow_yellow')
    part('Layered flame crown')
    plate(back,mirror([(78,29),(148,129),(146,291)]),red,210,119,9)
    plate(back,mirror([(62,76),(116,145),(113,259)]),wine,223,58,7)
    plate(back,mirror([(56,103),(95,158),(94,243)]),ink,229,31,5)
    for y in range(133,242,30):
        plate(back,A.rect(0,y,104+y*.21,16),steel,240,27,3,'steel')
    part('Shuttered rear duct')

