# Triple Lens. Front width 322/309 ; profile 356/335.
# Section y | x, forward, rear: 515 | 140,150,-160 ; upper sight 405 | 208,263,-201
# lower 219 | 214,304,-211 ; cheek 74 | 197,263,-122 ; chin -24 | 67,234,102.
# Three lavender stepped panes on graphite, square blue ear joints, paired exhausts.
# Lower return cylinders sit behind ears, dark hexagonal nape plate folds into back.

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

    petrol,lit,deep='#274943','#51756f','#19342f'
    ink,steel,graphite='#0e1220','#45485c','#272738'
    blue,edge='#325e85','#5987ab'
    lens,shine='#aeacce','#f1ecff'
    solid([ring(y,r) for y,r in [
        (27,[(62,179),(122,104),(136,-44),(85,-140)]),
        (184,[(83,203),(164,113),(195,-69),(135,-187)]),
        (305,[(107,175),(188,119),(208,-87),(135,-211)]),
        (433,[(113,168),(160,81),(166,-104),(119,-162)]),
        (487,[(68,147),(113,70),(118,-94),(96,-146)])]],ink)
    plate(side(1),[(-197,284),(-175,410),(-100,511),(67,534),(151,486),
                 (194,469),(201,358)],petrol,139,278,9)
    plate(side(1),[(-183,377),(-108,502),(-26,535),(106,525),(214,474),
                 (223,432),(103,387)],lit,101,202,9)
    plate(front,mirror([(102,437),(78,489)]),graphite,229,114,6)
    plate(front,mirror([(77,446),(65,468)]),steel,234,26,4)
    for s in (-1,1):
        f=side(s)
        plate(f,[(-176,279),(-160,390),(-74,458),(134,446),(208,390),(52,305)],deep,191,101,9)
        plate(f,[(-140,291),(-138,378),(-66,446),(107,439),(168,391),(57,314)],petrol,206,53,7)
        plate(f,[(-103,382),(-56,427),(53,418),(-12,396),(-44,351)],graphite,210,19,5)
        plate(f,[(-39,396),(76,406),(38,331),(-11,347)],deep,213,17,4)
        # Each fitting is a short socket and a tapered return pipe.
        for x,y,z,dx,dy,dz in [(111,416,-89,39,87,-89),(160,319,-131,46,67,-107)]:
            def joint(t):
                return (s*(x+t*dx),y+t*dy,z+t*dz)
            pin(joint(0),joint(.52),59,62,ink)
            pin(joint(.44),joint(1.13),55,47,steel)
            pin(joint(1.09),joint(1.22),48,41,graphite)
            pin(joint(1.19),joint(1.24),32,30,ink)
    part('Beveled petrol crown and paired exhausts')
    # Three planes step forward 19 units apiece. Side returns connect all three.
    for d,y,h,a,b in [(261,382,65,120,84),(281,316,54,91,91),(304,233,90,103,137)]:
        pane=mirror([(a,y-h/2),(b,y+h/2)])
        plate(front,A.shrink(pane,1.12),graphite,d,128,8)
        plate(front,A.shrink(pane,.94),lens,d+6,22,5,'glass','#d8d4f5')
        glints={382:[(-51,8),(0,10),(29,42)],316:[(-60,13),(1,8),(53,16)],233:[(-74,14),(-13,55)]}
        for x,width in glints[y]:
            dy=.31*h
            plate(front,[(x-.24*h,y-dy),(x+width-.24*h,y-dy),(x+width+.24*h,y+dy),
                         (x+.24*h,y+dy)],shine,d+8,6,1,'glass')
    plate(front,mirror([(133,419),(112,449)]),petrol,251,120,5)
    for s in (-1,1):
        glass=lambda x,y,d:(s*x,y,359-.78*x+d)
        body=[(76,227),(194,234),(206,318),(125,416),(84,341)]
        plate(glass,body,graphite,7,149,6)
        panel=[(108,256),(182,258),(193,305),(129,388),(82,335),(103,300)]
        plate(glass,panel,lens,13,36,5,'glass')
        plate(glass,[(137,281),(166,282),(123,355),(107,336)],shine,16,10,1,'glass')
        plate(glass,[(94,426),(125,450),(224,333),(198,303)],petrol,23,101,6)
    part('Tiered lavender prisms and folded brow')
    for s in (-1,1):
        f=side(s)
        plate(f,[(-171,281),(-103,316),(21,316),(27,60),(-102,97),(-177,153)],blue,234,87,9)
        plate(f,[(-158,264),(-83,304),(13,290),(-4,84),(-121,132),(-161,160)],deep,249,53,8)
        plate(f,[(-147,174),(-149,253),(-114,279),(-47,238),(-44,163),(-87,143)],blue,271,45,7)
        plate(f,[(-135,184),(-132,241),(-117,259),(-65,226),(-59,179),(-84,162)],edge,275,22,5)
        cheek=lambda z,y,d:(s*(204-.30*z+d),y,z)
        pod=[(23,152),(61,198),(149,196),(228,111),(219,21),(174,-3),(67,1),(21,46)]
        plate(cheek,pod,blue,8,58,9)
        plate(cheek,[(22,155),(66,192),(135,187),(206,112),(194,23),(167,2),(62,10),(22,54)],deep,26,62,8)
        plate(cheek,[(40,148),(113,150),(166,102),(157,16),(77,18),(41,62)],petrol,35,29,6)
    plate(front,mirror([(49,-23),(77,0),(83,119),(113,182)]),graphite,249,161,9)
    plate(front,mirror([(43,-9),(61,12),(61,112),(88,158)]),steel,259,37,6)
    plate(front,[(-64,72),(2,72),(25,84),(52,85),(52,94),(-71,94)],graphite,264,19,3)
    part('Independent cheek pods and squared earpieces')
    plate(back,mirror([(86,45),(154,121),(163,285),(98,392)]),deep,215,129,9)
    plate(back,mirror([(64,151),(134,211),(131,302),(76,351)]),petrol,241,53,8)
    plate(back,mirror([(58,47),(89,72),(89,135),(66,156)]),graphite,224,101,6)
    plate(back,A.rect(0,95,99,39),ink,230,29,5)
    part('Hexagonal nape closure')

