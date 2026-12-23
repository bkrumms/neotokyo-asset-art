# Mantis Flight. Front width 300/331, profile 423/341.
# y | x, forward, rear: crest 529 | 104,73,-108 ; eye 341 | 190,280,-191
# hinge 168 | 228,261,-201 ; grille 57 | 76,261,-1 ; tip -42 | 91,316,298.
# Turquoise chitin brow over a long two-plane violet shield. Folded blue wing
# panels and twin leaf-green rails lead into raised antennae. Vented rear lock.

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

    teal,lit,shade='#236565','#418989','#15494b'
    navy,blue,light='#182746','#365583','#5c7aae'
    ink,steel,pale='#0c1327','#414b68','#7987a9'
    green,lime,forest='#589731','#82bf47','#25501a'
    violet,violettip='#564997','#7063ac'
    # Tapered body with a steep rear bevel opening over the collar.
    solid([ring(y,r) for y,r in [
        (33,[(47,218),(80,188),(101,113),(85,48),(43,21)]),
        (126,[(67,218),(126,156),(149,68),(127,-66),(59,-101)]),
        (269,[(104,216),(162,112),(175,3),(154,-138),(80,-184)]),
        (363,[(102,201),(156,121),(181,-11),(156,-135),(80,-190)])]],ink)
    # Central crest and side plates step together at each transverse break.
    for s in (-1,1):
        rows=[(228,377,86,142,372),(178,434,71,176,356),(93,496,80,190,336),
              (-25,527,62,192,325),(-89,512,58,181,303),(-169,458,73,156,286),
              (-213,359,59,118,259)]
        def ribs(z,y,a,b,base):
            return [(s*x,h,z) for x,h in [(0,base-32),(b,base-17),(b,base+11),
                 (b*.86,base+.56*(y-base)),(a+6,y-23),(a-4,y-20),(0,y-5)]]
        solid([ribs(*r) for r in rows],[shade,shade,teal,teal,ink,lit,shade])
        line([(s*144,363,216),(s*154,385,175),(s*164,387,111),
              (s*159,409,65),(s*158,431,-22)],2.9,shade)
        # Spine covers rivet seam between the two halves.
        solid([[(s*x,h,z) for x,h in [(-2,y-39),(a,y-44),(a-2,y-13),(0,y+3)]]
               for z,y,a,_,_ in rows],[teal,shade,lit,teal])
        visor=lambda x,y,d:(x*s,y,282-.61*x+.046*(y-227)+d)
        pent=[(-1,145),(79,152),(143,261),(155,345),(92,361),(0,348)]
        plate(visor,pent,ink,7,100,6)
        plate(visor,[(-1,153),(73,161),(135,261),(147,337),(91,353),(-1,340)],
              violet if s==1 else violettip,12,49,4,'glass')
        plate(visor,[(32,166),(43,167),(73,343),(59,343)],'#998ad8',15,17,1,'glass')
        plate(visor,[(-3,341),(97,354),(157,336),(172,309),(181,344),(103,388),(-3,376)],
              steel,30,75,5,'steel')
        frame=lambda x,y,d:(x*s,y,295-.72*x+d)
        plate(frame,[(77,58),(119,71),(186,189),(185,303),(151,334),(136,255),(77,150)],
              shade,7,96,7)
        plate(frame,[(93,94),(176,188),(181,284),(159,308),(142,243),(91,148)],teal,15,39,5)
    part('Segmented brow and violet compound shield')
    plate(front,mirror([(27,20),(67,56),(77,154)]),steel,278,105,6,'steel')
    for i in range(3):
        y=64+i*32
        x=24+13*i
        plate(front,[(-x,y+5),(0,y-1),(x,y+5),(x,y+16),(0,y+10),(-x,y+16)],ink,285,26,2)
    plate(front,mirror([(26,-17),(39,22),(34,36)]),shade,236,71,5)
    part('Three-step throat')
    # Bent wings splay out radially as they climb. Negative space under the blades.
    for s in (-1,1):
        wing=lambda z,y,d:(s*(196-.273*z+d),y,z)
        contour=[(84,72),(85,270),(-182,497),(-237,391),(-118,209),(-4,112)]
        plate(wing,contour,navy,20,73,6)
        plate(wing,[(81,206),(82,267),(-181,494),(-202,449)],blue,28,42,5)
        plate(wing,[(76,127),(76,195),(-140,390),(-127,328)],light,26,36,5)
        plate(wing,[(76,75),(76,118),(-12,202),(-21,142)],blue,28,39,5)
        plate(wing,[(-28,145),(-16,207),(-137,320),(-153,402),(-203,443),
                  (-231,393),(-119,215)],blue,27,41,6)
        # Forward green rails drop in front of the chin without closing the gap.
        rail=lambda z,y,d:(s*(220-.405*z+d),y,z)
        plate(rail,[(58,67),(54,181),(301,29),(317,-43),(145,13)],forest,13,30,4)
        plate(rail,[(63,113),(65,170),(299,24),(307,-13)],green,23,25,4,'armor',lime)
        plate(rail,[(68,68),(65,104),(169,51),(170,22)],green,21,29,3)
        plate(rail,[(176,18),(176,47),(307,-22),(312,-39)],green,21,28,3)
        solid([[(s*(x+a*w),y+b*h,z) for a,b in [(-1,-.53),(.2,-1),(1,-.56),
                (.9,.5),(.2,1),(-.85,.56)]] for x,y,z,w,h in
                [(226,406,-148,27,41),(244,478,-241,28,48),(271,565,-357,19,28),(292,626,-452,6,6)]],
              [forest,forest,green,lime,green,forest])
        f=side(s)
        plate(f,[(-165,120),(-217,216),(-186,323),(-39,296),(-22,154),(-121,96)],steel,173,86,7)
    part('Raised antenna blades and layered wing rails')
    plate(back,mirror([(58,137),(121,184),(114,303),(76,326)]),navy,188,132,7)
    plate(back,mirror([(68,221),(104,251),(86,350)]),steel,217,63,6)
    for x in (-63,-21,21,63):
        plate(back,A.rect(x,186,28,64),ink,197,35,4)
    part('Folded rear thorax')

