# Amber Patrol Visor. Front 340/391, side 474/391. Orthogonal sections y | x, front, rear
# crown 558 | 132,98,-108   brow 405 | 240,395,-254   optics 294 | 228,314,-289
# hinge 180 | 266,314,-270   pointed jaw -24 | 85,321,236
# Matte olive split peak, ochre coated wrap lens, vented angular cheek rails.
# Rear inferred from side and top. Nape ratchet under a wraparound relief band.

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

    olive,lit,shade='#586928','#71823b','#39461d'
    ink,carbon,steel='#11151c','#303441','#959ca0'
    # Structural shell, swept down at back.
    sections=[
        (80,[(73,148),(151,113),(178,42),(174,-69),(100,-133),(45,-140)]),
        (166,[(78,218),(182,155),(212,61),(203,-164),(140,-219),(56,-241)]),
        (345,[(97,236),(180,201),(218,104),(209,-172),(138,-230),(65,-260)]),
        (407,[(97,257),(178,207),(224,106),(203,-156),(134,-218),(61,-237)]),
        (504,[(81,160),(146,136),(176,82),(166,-92),(112,-169),(55,-186)]),
        (554,[(60,70),(89,60),(120,29),(119,-71),(82,-102),(42,-110)])]
    solid([ring(y,p) for y,p in sections],shade)
    part('Patrol pressure casing')

    # Continuous front-to-back crown tracks. Peak lip is a true cantilever.
    arc=[(398,391),(427,391),(483,264),(540,150),(566,36),(564,-75),
         (534,-157),(478,-215),(407,-255),(384,-246),(462,-198),
         (513,-146),(543,-68),(545,35),(518,141),(457,252),(408,363),(399,365)]
    def strip(at,seq,colors):
        solid([[(x,y-d,z*k) for y,z in arc] for x,d,k in seq],colors)
    strip(0,[(-64,0,1),(64,0,1)],olive)
    for s in (-1,1):
        strip(s,[(58*s,3,1),(72*s,4,.998)],ink)
        strip(s,[(69*s,-4,1.002),(78*s,-11,1.006),(134*s,-5,.974),
                 (161*s,7,.935),(194*s,24,.858),(227*s,49,.698)],
              [shade,olive,lit,olive,olive,olive,olive,olive,shade])
        for a,t in [(1,.32),(2,.92),(6,.36)]:
            def slot(x,h,k,q):
                y,z=arc[a]
                u,v=arc[a+1]
                return s*x,y+(u-y)*q-h,k*(z+(v-z)*q)
            points=[slot(x,h,k,t) for x,h,k in [(75,-9,1.005),(134,-5,.974),
                        (161,7,.935),(194,24,.858),(227,49,.698)]]
            line(points,2.8,shade,'rubber')
        f=side(s)
        plate(f,[(-203,354),(-116,470),(53,474),(169,416),(193,364),(82,307),(-174,319)],olive,224,67,9)
        plate(f,[(22,393),(18,445),(44,464),(104,452),(135,397)],ink,228,48,4,'rubber')
        plate(f,[(35,403),(31,441),(50,450),(97,440),(115,401)],shade,231,22)
        plate(f,[(94,336),(94,382),(261,422),(336,401),(330,365),(184,329)],ink,209,77,5,'rubber')
        plate(f,[(88,344),(92,397),(265,451),(355,404),(352,376),(122,329)],olive,231,64,7)
    for index in (1,3,5):
        y,z=arc[index]
        u,v=arc[index+1]
        center=lambda x,t,d: (x,y+t*(u-y)+d,z+t*(v-z))
        plate(center,A.rect(0,.5,110,.9),shade,4,16,2)
        plate(center,A.rect(0,.5,100,.76),lit,8,14,4)
    part('Split rail canopy and vented brow')

    # Nested, tapered sections keep the eye seal locked under the canopy.
    lens=[(0,296,164,403),(41,294,164,403),(69,291,144,401),(122,282,154,399),
          (153,266,171,394),(177,236,194,389),(190,190,214,381),(192,116,226,367)]
    def optic(t,offset=0):
        pts=[]
        for x,z,lo,hi in lens:
            pts.append((x+offset*x/190,lo+t*(hi-lo),z+offset+9*math.sin(t*math.pi)+7*t))
        return [(-x,y,z) for x,y,z in pts[:0:-1]]+pts
    def shield(t0,t1,d,color,mat):
        rows=[[xyz(*p) for p in optic(t,d)] for t in (t0,(t0+t1)/2,t1)]
        shell(rows,color,lambda v:(-.15*v.x,0,-.027),'',mat,True)
    shield(-.04,1.03,-6,ink,'rubber')
    shield(.01,.99,3,'#cc8e2d','glass')
    def pane(t):
        pts=optic(t,8)
        kinks=[0,7,18,22,15,15,-7,-7]
        return [(x,y+kinks[abs(i-7)],z) for i,(x,y,z) in enumerate(pts)]
    shell([[xyz(*p) for p in pane(t)] for t in (.17,.39,.57,.74)],'#e4b14b',
          lambda v:(-.11*v.x,0,-.025),'','glass',True)
    for t in (.17,.74):
        line(pane(t),4,'#886023','gold')
        line([(x,y+3,z+3) for x,y,z in pane(t)],2.8,'#ffe494','gold')
    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,324-.16*x+d)
        plate(f,[(38,221),(52,221),(101,316),(81,316)],'#ffe494',4,24,2,'glass')
        plate(f,[(69,222),(76,222),(122,314),(112,314)],'#ffe494',4,24,1,'glass')
    part('Amber ballistic wrap and burnished light catches')

    for s in (-1,1):
        f=side(s)
        plate(f,[(128,350),(90,381),(-85,362),(-165,271),(-111,170),(98,165)],shade,232,58,8)
        plate(f,[(134,338),(61,360),(-69,349),(-117,299),(-89,224),(100,206)],olive,242,30,8)
        pin((222*s,290,63),(249*s,290,63),65,60,ink,'rubber')
        pin((246*s,290,63),(255*s,290,63),47,42,carbon)
        pin((253*s,290,63),(258*s,290,63),23,23,ink)
        plate(f,[(67,243),(137,252),(157,269),(189,269),(189,306),(68,301)],carbon,220,49,6,'steel')
    part('Recessed temple rotors and bridge arms')

    # Air rails loft through the chin, diagonal slat housing, and trailing hinge.
    for s in (-1,1):
        stations=[(32,342,-36,151),(69,340,-24,155),(113,312,0,169),
                  (167,249,30,186),(215,128,71,224),(228,51,96,235),(211,-95,135,251)]
        def rail(x,z,bot,top):
            dx,dz=min(1,x/152),min(1,max(0,z/225))
            return [(s*(x+a*dx),y,z+a*dz) for a,y in
                    [(-56,bot+12),(-17,bot),(0,bot+15),(0,top-17),(-14,top),(-62,top-3)]]
        solid([rail(*st) for st in stations],[shade,olive,olive,lit,shade,shade])
        cheek=lambda z,y,d:(s*(265-.395*z+d),y,z)
        vent=[(122,109),(142,88),(240,54),(255,65),(252,115),(233,133),(144,164),(124,153)]
        plate(cheek,vent,shade,11,44,7)
        plate(cheek,A.shrink(vent,.89),ink,14,22,5,'rubber')
        for i in range(4):
            a=137+26*i
            b=102-9*i
            plate(cheek,[(a,b+8),(a+14,b),(a+21,b+46),(a+7,b+51)],carbon,20,15,3,'steel')
        f=side(s)
        plate(f,[(-100,207),(-80,245),(74,260),(124,242),(124,146),(74,80),(-69,103),(-108,158)],olive,256,68,9)
        plate(f,[(44,245),(100,237),(117,222),(117,139),(70,116),(38,137)],ink,262,20,5)
        for y in (165,212):
            plate(f,A.rect(78,y,28,30),steel,269,17,4,'steel')
        plate(f,[(-57,234),(24,240),(24,128),(-46,129),(-82,165)],lit,263,22,7)
        lock=lambda a,y,d:(s*a,y,384-.63*a+d)
        panel=[(64,6),(80,12),(104,37),(104,69),(93,80),(93,123),(67,129)]
        plate(lock,panel,shade,5,38,4)
        plate(lock,A.shrink(panel,.86),lit,9,25,3)
        pin((258*s,184,-23),(268*s,184,-23),26,24,shade)
        pin((265*s,184,-23),(273*s,184,-23),16,14,carbon)
        plate(f,A.rect(-23,184,17,6),steel,275,7,1,'steel')
        plate(cheek,[(133,189),(242,149),(246,163),(137,205)],shade,6,25,3)
    part('Raked cheek slats and twin hinge locks')
    plate(front,mirror([(41,117),(59,125),(56,180),(34,207)]),carbon,342,115,9,'steel')
    plate(front,mirror([(49,-40),(61,-18),(58,125),(47,144)]),olive,362,145,10)
    for y in (-21,118):
        plate(front,A.rect(0,y,69,38),ink,368,28,4,'rubber')
        plate(front,A.rect(0,y,50,29),steel,373,18,4,'steel')
    part('Nose seal and chin ratchet')
    for y,x,z,c in [(147,183,-239,carbon),(215,217,-280,olive),(311,211,-265,shade)]:
        h=36 if y!=215 else 61
        solid([ring(y+v,[(62,z+d),(x*.69,z+d+19),(x*.94,z+80+d),(x+d*.3,-68),
                       (x-61,-53),(78,z+88)]) for v,d in [(-h,24),(-h+12,2),(h-10,0),(h,19)]],c)
    plate(back,mirror([(56,166),(79,189),(76,266),(52,284)]),olive,292,57,8)
    for y in (206,232):
        plate(back,A.rect(0,y,90,12),ink,296,21,3,'rubber')
    for s in (-1,1):
        plate(back,[(s*x,y) for x,y in [(97,170),(129,176),(151,205),(146,254),(96,264)]],shade,271,53,5)
        plate(back,[(s*x,y) for x,y in [(104,177),(124,181),(141,207),(139,248),(104,256)]],olive,276,22,4)
    part('Occipital ratchet cover')

