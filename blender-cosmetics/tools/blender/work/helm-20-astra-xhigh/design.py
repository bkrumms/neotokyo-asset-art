# Cyclops Raptor Helm. Front width 217/339, profile length 423/344.
# y | x, front, rear: 553 | 172,237,-314 ; 418 | 197,404,-281
# 287 | 181,291,-161 ; 129 | 152,283,-92 ; -42 | 18,350,292.
# Ink dorsal fins frame cutout plum temples, a single cyan telescope and stepped beak.
# Rear respirator slots with two green hoses. Port red relay larger per asymmetric icon.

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

    violet,iris,black='#474280','#655fa9','#181831'
    plum,lilac='#49263d','#864768'
    carbon,gun,steel='#101520','#253848','#617784'
    cyan='#1dd6de'
    # Fuselage. Narrow around the eyes so the apertures are deep.
    solid([ring(y,r) for y,r in [
        (64,[(35,168),(81,111),(98,5),(67,-78),(41,-91)]),
        (122,[(59,211),(119,152),(131,19),(103,-97),(58,-130)]),
        (254,[(76,219),(119,128),(142,5),(128,-129),(66,-187)]),
        (331,[(68,226),(114,113),(125,-18),(123,-154),(60,-217)]),
        (426,[(70,245),(127,99),(131,-57),(123,-159),(51,-219)]),
        (492,[(64,239),(126,92),(128,-48),(115,-147),(56,-182)])]],carbon,'rubber')
    # Top ridge runs continuously to the hooked optical mount.
    for s in (-1,1):
        dorsal=[(-338,494,515,81,177,138),(-284,509,577,57,203,142),
                (-127,492,581,43,199,137),(-52,464,583,91,187,121),
                (28,388,579,130,167,123),(50,289,572,134,159,125),
                (211,315,534,86,126,105),(292,340,491,41,86,66)]
        solid([[(s*x,y,z) for x,y in [(0,lo),(wide,lo),(wide+1,max(lo+3,hi-50)),
                 (cut,hi-10),(0,hi)]] for z,lo,hi,_,wide,cut in dorsal],
                [black,violet,violet,iris,black])
        # Wing cutout returns are continuous top to bottom around the side eye.
        wing=side(s)
        upper=[(-346,517),(-202,514),(-73,502),(0,455),(34,394),(46,293),
               (10,312),(-86,393),(-173,409),(-210,403)]
        lower=[(-346,517),(-231,467),(-196,400),(-131,347),(-61,302),
               (35,315),(45,282),(-94,268),(-184,327)]
        plate(wing,upper,plum,197,69,7,'armor',lilac)
        plate(wing,lower,plum,198,61,7,'armor',lilac)
        line([(s*195,y,z) for y,z in [(503,-74),(487,-32),(446,4),(398,31),(345,42)]],
             6,cyan,'glass')
        pin((s*109,355,-105),(s*156,355,-105),52,46,gun)
        pin((s*149,355,-105),(s*163,355,-105),36,32,black)
        pin((s*161,355,-105),(s*166,355,-105),22,19,cyan,'glass')
    part('Canopy, open orbital fins and side pupils')
    # Suspended telescope with staggered lock ears.
    for s in (-1,1):
        for y in (387,485):
            plate(side(s),[(184,y+6),(185,y+35),(236,y+42),(302,y+18),(304,y-12),(213,y-18)],gun,135,84,7)
    for z,end,r,R,c in [(236,291,100,90,carbon),(284,348,82,83,gun),
            (332,348,84,86,steel),(345,371,87,86,gun),(367,384,80,78,carbon),
            (379,393,66,61,'#155362'),(388,402,54,44,cyan),(400,405,44,34,'#70fbff')]:
        pin((0,411,z),(0,411,end),r,R,c,'glass' if z>=379 else 'steel',24)
    part('Cyan monocular and clamped barrel')

    # Sloped cheek armatures wrap recessed cooling fins and a forked steel stay.
    for s in (-1,1):
        face=lambda z,y,d:(s*(151-.28*z+d),y,z)
        jaw=[(-99,119),(-102,208),(-63,255),(40,277),(186,221),(296,77),(218,21),(-17,63)]
        plate(face,jaw,black,3,74,8)
        plate(face,[(-99,119),(-103,221),(-57,266),(45,282),(7,229),(2,145)],violet,14,51,9)
        plate(face,[(-94,115),(7,137),(38,97),(156,53),(127,10),(-18,57)],violet,9,42,6)
        plate(face,[(22,235),(46,269),(83,186),(183,99),(145,69),(27,153)],steel,17,44,6)
        for k in range(5):
            plate(face,A.rect(14,150+16*k,20,8),gun,9,19,1,'steel')
            u=42+k*17
            v=112-k*8
            plate(face,[(u,v),(u+11,v-6),(u+30,v+18),(u+20,v+24)],gun,12,18,2,'steel')
        plate(face,[(47,276),(166,239),(234,118),(191,96),(92,177)],violet,12,41,7)
        # Coiled red actuator and return hose tucked below the wing.
        r=69 if s==1 else 49
        pin((s*87,333,-177),(s*147,333,-177),r,r-8,'#840c18','glass')
        pin((s*103,245,-120),(s*184,245,-120),60,52,gun)
        pin((s*167,245,-120),(s*188,245,-120),41,35,carbon)
        K.sweep([xyz(s*x,y,z) for x,y,z in [(167,244,-117),(169,244,-184),(178,263,-228),
              (179,301,-268),(175,351,-281),(160,409,-264),(147,450,-221)]],.023,'#4e803e','','rubber',segments=12)
        pin((164*s,244,-132),(169*s,245,-174),31,31,gun)
    part('Jaw cooling ducts and exposed return hoses')
    solid([ring(y,p) for y,p in [
        (86,[(34,272),(48,248),(67,161),(39,118)]),
        (188,[(51,219),(67,204),(93,118),(36,76)]),
        (231,[(55,210),(76,191),(118,98),(62,51)]),
        (272,[(65,260),(91,228),(143,74),(72,42)]),
        (328,[(66,291),(88,261),(121,138),(64,61)])]],
        [violet,iris,violet,black,black,black,violet,iris])
    f=lambda x,y,d:(x,y,329-.69*y+d)
    plate(f,mirror([(29,-39),(66,20),(45,94)]),gun,1,174,7,'steel')
    plate(f,mirror([(20,-26),(39,32),(27,60)]),steel,6,30,4,'steel')
    plate(f,mirror([(58,15),(84,33),(52,99),(35,104)]),plum,17,141,8,'armor',lilac)
    solid([ring(y,r) for y,r in [
        (86,[(39,288),(52,271),(56,226),(24,185)]),
        (104,[(44,284),(54,270),(62,214),(26,154)]),
        (198,[(60,237),(78,225),(98,149),(37,109)]),
        (219,[(70,236),(89,227),(116,113),(55,87)]),
        (263,[(56,263),(95,237),(125,113),(56,85)])]],
        ['#6762ae',iris,violet,black,black,black,violet,iris])
    plate(f,mirror([(57,22),(74,38),(47,99),(35,101)]),plum,24,62,5,'armor',lilac)
    plate(f,mirror([(55,32),(64,42),(43,78),(32,86)]),gun,30,43,4,'steel')
    part('Folded plum and iron beak')
    plate(back,mirror([(43,130),(87,208),(112,392),(73,444)]),gun,221,112,9,'steel')
    plate(back,mirror([(41,220),(56,337),(32,367)]),carbon,228,29,6)
    for i in range(6):
        plate(back,A.rect(0,241+18*i,57,10),steel,233,19,2,'steel')
    plate(back,A.rect(0,396,75,38),black,226,26,5)
    part('Vented rear closure')

