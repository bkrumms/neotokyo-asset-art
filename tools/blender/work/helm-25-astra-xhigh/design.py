# Uplink Antenna. Front breadth 277/275 below mast, profile 291/275.
# y | x, forward, rear: 535 | 132,99,-134 ; eye 372 | 215,275,-210
# ear 210 | 277,238,-242 ; chin -30 | 62,292,116 ; mast top 691, x -331.
# Olive canopy with paired gold tracks, ice trapezoid, teal scanner and single brass whip.
# Rear track locks either side of a three-slat teal exhaust.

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

    olive,pale,forest='#586b40','#798c59','#33472f'
    ink,coal,iron='#0e1720','#243338','#43565a'
    gold,light='#bd9137','#f2d16a'
    blue,teal='#246282','#188085'
    solid([ring(y,r) for y,r in [
        (12,[(55,214),(105,160),(134,19),(64,-105)]),
        (125,[(88,237),(169,142),(185,-64),(137,-153)]),
        (298,[(113,213),(181,130),(200,-109),(121,-209)]),
        (392,[(107,213),(183,112),(181,-112),(126,-202)]),
        (465,[(78,169),(143,102),(146,-67),(95,-157)])]],coal)
    # Top bands are extruded through a stepped longitudinal profile.
    top=[(-221,302),(-205,402),(-156,481),(-75,527),(51,536),
         (142,520),(211,473),(217,438),(136,414),(-99,373),(-126,286)]
    plate(side(1),top,forest,137,274,8)
    for s in (-1,1):
        f=side(s)
        plate(f,[(z,y+9) for z,y in top],gold,114,45,6,'steel',light)
        plate(f,[(-198,283),(-184,409),(-123,473),(-54,493),(67,479),(118,429),
                (21,324),(-45,289)],forest,189,79,10)
        plate(f,[(-169,315),(-156,393),(-103,450),(14,456),(78,432),
                 (-15,337),(-72,304)],olive,202,45,8)
        plate(f,[(6,266),(15,327),(128,431),(207,413),(214,282),(106,213)],olive,188,68,7)
        plate(f,[(33,319),(182,423),(204,317),(146,278),(74,268),(69,298)],pale,194,32,5)
    part('Olive canopy with paired gold runners')
    face=lambda x,y,d:(x,y,316-y*.13+d)
    pane=mirror([(118,288),(114,411),(79,454)])
    plate(face,pane,ink,2,130,8)
    plate(face,A.shrink(pane,.929),blue,8,29,5,'glass','#56b0c3')
    plate(face,A.shrink(pane,.854),'#99c1cc',13,16,4,'glass')
    for u,v in [(-84,-61),(-17,-7),(9,46)]:
        plate(face,[(u,311),(v,311),(v+47,429),(u+47,429)],'#d8ffff',16,10,1,'glass')
    plate(front,mirror([(63,224),(127,269),(114,293)]),olive,279,141,8)
    plate(front,A.rect(0,472,114,48),forest,250,100,7)
    plate(front,A.rect(0,469,64,24),pale,258,27,4)
    part('Frosted trapezoid and locking sill')
    # Comms box with raised binocular display.
    plate(front,A.rect(0,529,74,103),ink,206,84,7)
    plate(front,A.rect(0,613,134,117.1),forest,228,116,7)
    plate(front,A.rect(0,613,132,112),blue,237,44,6)
    plate(front,[(-54,566),(12,566),(54,601),(54,659),(-54,659)],teal,242,17,3)
    for y in (586,612,641):
        plate(front,A.rect(-30,y,29,22),ink,248,14,3)
        plate(front,A.rect(-30,y,15,13),'#8eae42',251,9,2,'glass')
    plate(front,A.rect(22,628,45,53),ink,247,17,4)
    plate(front,A.rect(22,628,36,46),'#d23c39',251,10,3,'glass')
    part('Twin field scanner and protected stem')
    for s in (-1,1):
        f=side(s)
        ear=[(-193,272),(-127,318),(-47,309),(-22,285),(-24,75),(-74,63),(-189,135)]
        plate(f,ear,forest,247,94,9)
        plate(f,A.shrink(ear,.92),'#365370',261,43,7)
        plate(f,[(-111,295),(-77,310),(-29,286),(-29,99),(-61,88),(-87,111)],'#4a7691',269,57,6)
        plate(f,[(-187,171),(-135,149),(-103,166),(-103,229),(-177,257)],iron,273,42,6)
        plate(side(s),[(35,256),(153,237),(201,178),(189,103),(95,122),(25,196)],forest,149,82,8)
        # Stepped diagonal cheek pads sitting outside the chin rail.
        cheek=lambda z,y,d:(s*(187-.34*z+d),y,z)
        plate(cheek,[(-19,185),(36,210),(155,203),(222,105),(214,43),(155,9),
               (51,35),(-20,84)],forest,26,69,9)
        plate(cheek,[(27,186),(129,201),(196,122),(199,67),(145,32),(91,39),
                     (33,106)],olive,34,47,9)
        plate(cheek,[(-9,168),(49,164),(62,81),(121,38),(35,59),(-15,102)],coal,37,55,6)
        plate(lambda x,y,d:(s*x,y,309-.57*x+d),
              [(73,232),(122,280),(174,250),(131,191),(101,196)],olive,22,61,7)
        plate(front,[(s*x,y) for x,y in [(52,-26),(96,13),(93,160),(117,204),
                   (84,220),(42,177)]],gold,250,153,8,'steel',light)
    plate(front,mirror([(42,-32),(61,-9),(54,206),(41,230)]),coal,289,162,8)
    plate(front,mirror([(46,-7),(47,99),(22,123)]),iron,297,48,6)
    for y in (25,57,89):
        poly=[(-33,y-10),(0,y+7),(33,y-10),(33,y+2),(0,y+21),(-33,y+2)]
        plate(front,poly,ink,302,18,2)
        plate(front,A.shrink(poly,.76),teal,304,9,1,'steel')
    part('Paired blue hinge locks and brass respirator')
    pin((-222,295,-100),(-222,350,-100),46,37,olive)
    pin((-222,344,-100),(-222,382,-100),32,24,ink)
    mast=[(340,-220,-102,16,25),(400,-238,-103,18,29),(605,-305,-124,17,34),
          (657,-322,-131,14,30),(689,-331,-136,9,8)]
    solid([[(x+a*h,y,z+b*d) for a,b in [(-1,.57),(-.44,1),(1,.66),(1,-.66),(-.3,-1),(-1,-.62)]]
           for y,x,z,h,d in mast],[light,gold,light,gold,'#805f24',gold],'steel')
    part('Single raked brass antenna and socket')
    plate(back,mirror([(94,133),(146,171),(152,315),(112,369)]),forest,228,156,8)
    plate(back,A.rect(0,250,146,163),coal,239,41,7)
    plate(back,A.rect(0,245,99,87),ink,243,22,5)
    for y in (219,244,269):
        plate(back,A.rect(0,y,77,14),teal,248,18,3,'steel')
    part('Recessed return vent')

