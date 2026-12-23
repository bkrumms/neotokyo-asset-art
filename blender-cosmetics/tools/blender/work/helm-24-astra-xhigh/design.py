# Rangefinder. Sheet front width .72 of height, profile 1.32 shortened for the icon.
# y | x, forward, rear: 534 | 162,134,-164 ; 431 | 221,243,-256
# 284 | 192,283,-210 ; 118 | 194,247,-185 ; -21 | 67,222,81.
# Forest stepped cheek blocks, ruby central spine, protruding polarised window.
# Rear locking block and cyan return optic. Icon has two short points under visor only.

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

    pine,green,lit='#173633','#245048','#3e6958'
    black,gun,edge='#101827','#233646','#5d7583'
    red,redlit='#972536','#c03c4a'
    sky,ice,snow='#6aa4bc','#acd6e6','#e4faff'
    # Core deliberately cut back under the window.
    solid([ring(y,r) for y,r in [
        (26,[(54,167),(89,148),(104,17),(71,-73)]),
        (88,[(51,180),(117,132),(152,-101),(104,-162)]),
        (261,[(78,167),(150,124),(178,-133),(122,-186)]),
        (453,[(90,190),(153,128),(174,-134),(121,-197)]),
        (506,[(73,139),(118,80),(131,-88),(103,-171)])]],black,'rubber')
    # Dorsal rail and U-shaped front stop.
    plate(side(1),[(-176,435),(-180,514),(-147,555),(66,554),(202,520),(212,443)],
          red,70,140,10,'armor',redlit)
    plate(front,mirror([(69,440),(60,502)]),gun,219,72,7,'steel')
    plate(front,A.rect(0,463,75,34),black,232,28,5)
    plate(front,A.rect(0,460,47,15),edge,238,21,3,'steel')
    part('Ruby locking bridge and square internal seal')
    for s in (-1,1):
        f=side(s)
        plate(f,[(-193,314),(-189,480),(-164,536),(77,534),(207,470),(44,310)],green,176,124,10)
        plate(f,[(-162,322),(-152,490),(53,491),(154,448),(13,312)],pine,194,73,8)
        plate(f,[(-163,334),(-152,469),(39,471),(134,432),(7,328)],green,201,32,6)
        plate(f,[(-214,319),(-215,475),(-184,520),(-135,518),(-138,323)],pine,186,95,8)
        plate(f,[(-209,267),(-199,322),(7,316),(65,253)],green,200,84,5)
        plate(f,[(-191,373),(-182,448),(-57,448),(-57,373)],pine,222,45,7)
        for z,b,r,t,c in [(-108,-69,52,52,gun),(-75,-47,49,49,sky),
                 (-57,-13,45,44,black),(-17,-3,39,38,pine),(-5,4,29,26,black),
                 (0,9,22,19,'#19f4c4')]:
            pin((s*212,409,z),(s*212,409,b),r,t,c,'glass' if z==0 else 'steel',10)
    part('Stepped receivers and turquoise short sights')
    face=lambda x,y,d:(x,y,351-y*.239+d)
    pane=mirror([(141,272),(162,290),(158,360),(123,460)])
    plate(face,pane,sky,0,146,10,'glass',ice)
    center=mirror([(63,278),(78,305),(78,351),(92,368),(74,404),(73,460)])
    plate(face,center,gun,11,41,5)
    plate(face,A.shrink(center,.965),ice,17,21,5,'glass',snow)
    plate(face,[(-62,304),(-44,284),(67,423),(65,450),(52,450)],snow,20,13,1,'glass')
    plate(face,[(-70,334),(-68,354),(12,452),(27,451)],'#c5eef7',20,12,1,'glass')
    for s in (-1,1):
        plate(face,[(s*x,y) for x,y in [(86,313),(86,338),(129,406),(138,387)]],ice,5,16,2,'glass')
        plate(side(s),[(3,317),(160,452),(165,312),(187,294),(184,253),(79,258)],sky,167,66,8,'steel')
    part('Proud ice lens and polished facet seams')
    # Swept cheek rails taper sharply toward the diagonal lower panels.
    for s in (-1,1):
        f=side(s)
        plate(f,[(-195,258),(54,250),(75,186),(84,70),(72,45),(11,94),(-177,126)],pine,189,96,8)
        fac=lambda z,y,d:(s*(204-.44*max(z,0)+d),y,z)
        plate(f,[(-180,247),(42,232),(54,106),(17,85),(-179,124)],green,202,39,7)
        plate(fac,[(0,243),(41,232),(191,111),(163,39),(59,39),(17,85),(0,97)],green,4,76,9)
        plate(fac,[(42,231),(89,232),(200,146),(207,66),(174,32),(132,37),(136,112)],lit,9,49,6)
        plate(fac,[(67,204),(84,207),(185,133),(185,84),(172,66),(171,122)],pine,14,29,4)
        plate(fac,[(70,56),(130,60),(130,-4),(99,-6)],'#1886a0',-2,40,4)
        plate(fac,[(85,224),(157,213),(227,126),(224,6),(183,-12),(154,25),(169,122)],red,-24,60,7)
        plate(side(s),[(146,161),(182,224),(219,224),(243,201),(242,127),(215,107)],gun,70,48,5,'steel')
    plate(front,mirror([(52,-22),(55,186),(44,222)]),pine,255,128,7)
    plate(front,mirror([(42,-8),(44,204)]),green,259,25,5)
    for y in (44,80,116):
        plate(front,[(-34,y-16),(0,y+4),(34,y-16),(34,y),(0,y+22),(-34,y)],black,264,25,2)
    part('Raked cheek blocks and chevron chin')
    plate(back,mirror([(98,121),(129,155),(129,269),(92,305)]),pine,212,106,8)
    plate(back,A.rect(0,208,190,126),green,222,41,7)
    for z,b,r,t,c in [(-140,-211,112,107,gun),(-204,-246,99,94,black),
            (-237,-258,84,78,gun),(-251,-266,64,59,black),(-261,-269,44,42,'#118e87')]:
        pin((0,399,z),(0,399,b),r,t,c,'steel',14)
    part('Rear scope collar and nape latch')

