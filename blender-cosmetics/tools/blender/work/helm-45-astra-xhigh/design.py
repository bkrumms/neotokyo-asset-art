# Starcrest. Fan 478/338, body 245/270, profile 277/269. Neck at y=0.
# y | x, forward, rear: tips 680 | 474,333,298 ; crest 508 | 90,208,-129
# eye 252 | 224,255,-222 ; cheek 99 | 247,276,-217 ; chin -37 | 34,302,171.
# Four gold blades fan around the magenta keystone. Slashed lavender cheek
# returns flank a white folded muzzle. The central armored back lock has a ruby inset.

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

    pearl,white,mist='#bab2d2','#d4cde6','#9289ab'
    slate,gun,black='#6d6386','#3f3757','#160f26'
    shadow,purple='#221343','#30216c'
    pink,wine,rose='#a12675','#67164b','#d0579e'
    gold,bright,amber='#e6b653','#fce49d','#99652d'
    # Chopped octagonal cranium. Three stepped breaks down to the narrow jaw.
    solid([ring(y,r) for y,r in [
        (9,[(50,179),(118,123),(124,36),(96,-59),(60,-108)]),
        (146,[(81,207),(146,164),(189,45),(158,-115),(92,-193)]),
        (261,[(99,204),(160,148),(207,63),(193,-125),(113,-211)]),
        (360,[(92,172),(141,130),(188,46),(176,-102),(106,-189)]),
        (440,[(65,129),(103,92),(132,24),(132,-82),(85,-139)]),
        (485,[(43,68),(64,44),(86,3),(83,-45),(53,-89)])]],
        [slate,slate,gun,gun,gun,gun,gun,gun,slate,slate])
    arch=[(-230,253),(-210,383),(-126,466),(-14,497),(88,480),(166,423),(199,316),
          (114,262),(11,357),(-96,204)]
    plate(side(1),arch,mist,99,198,9)
    plate(side(1),[(-207,358),(-137,473),(-76,511),(60,516),(155,463),
                   (192,407),(63,426),(-59,421)],slate,51,102,7)
    plate(front,mirror([(57,400),(38,493)]),gun,188,115,7)
    plate(front,mirror([(41,396),(29,479)]),purple,196,43,5,'glass')
    for s in (-1,1):
        f=side(s)
        plate(f,[(-164,284),(-123,374),(-57,421),(45,436),(131,383),
              (178,306),(102,241),(-47,254)],slate,189,91,9)
        plate(f,[(-101,266),(-69,350),(15,394),(77,370),(73,324),(126,293),(92,248)],mist,198,70,8)
        temple=lambda x,y,d:(s*x,y,265-.77*x+d)
        plate(temple,[(76,281),(126,364),(161,369),(207,318),(195,253),(155,202)],mist,15,106,7)
        pin((s*153,309,134),(s*155,309,173),24,19,gun)
        pin((s*155,309,165),(s*155,309,178),14,13,gold)
        pin((s*155,309,175),(s*155,309,181),7,7,black)
    part('Stepped kabuto and temple locks')
    # Bent eyes under a knife-edged brow, with an open dark reveal above the snout.
    for s in (-1,1):
        eye=lambda x,y,d:(s*x,y,272-.55*x+d)
        plate(eye,[(-2,201),(90,151),(152,193),(154,267),(-1,272)],black,1,116,6)
        plate(eye,[(30,224),(73,197),(105,199),(127,220),(111,236),(48,233)],amber,8,29,4)
        plate(eye,[(39,224),(77,205),(103,206),(118,221),(108,232)],'#ffdf72',13,22,3,'glass',bright)
        plate(eye,[(-1,248),(159,266),(109,302),(44,313),(0,290)],pearl,22,78,5,'armor',white)
        plate(eye,[(-1,240),(151,255),(159,266),(-2,254)],shadow,25,33,3)
        for i in range(4):
            x=i*20
            y=187-7*i
            plate(eye,[(x,y),(x+18,y-6),(x+18,y+11),(x,y+17)],wine,6,41,2)
    part('Gold eye wells and split brow')
    for s in (-1,1):
        f=side(s)
        pod=[(-163,110),(-89,202),(-71,252),(59,273),(126,249),
             (123,167),(176,123),(174,39),(74,4),(-73,21)]
        plate(f,pod,slate,227,93,8)
        plate(f,[(-168,112),(-149,181),(-68,239),(59,260),(84,140),(114,102),
                 (113,43),(24,9),(-120,43)],mist,245,65,9)
        plate(f,[(-151,121),(-115,172),(-90,186),(-123,119),(-70,59),(-98,60)],slate,248,54,4)
        plate(f,[(57,43),(87,104),(69,141),(48,230),(65,196),(108,101),(76,29)],pearl,247,58,4)
        plate(f,[(-197,178),(-95,203),(-63,132),(-112,78),(-216,121)],gun,214,76,6)
        # Recessed diagonal vents with four ribs following the side step.
        cheek=lambda x,y,d:(s*x,y,325-.81*x+d)
        rim=[(95,56),(149,12),(222,38),(239,141),(217,261),(181,252),
             (155,202),(101,171)]
        plate(cheek,rim,gun,1,104,8)
        plate(cheek,A.shrink(rim,.96),pearl,9,71,6)
        plate(cheek,[(165,57),(212,69),(215,236),(191,224)],shadow,14,33,4)
        plate(cheek,[(207,31),(226,41),(239,161),(221,246),(208,222),(198,133)],mist,24,63,5)
        for i in range(4):
            x=130+i*10
            y=72+i*39
            plate(cheek,[(x,y+3),(219,y+11),(219,y+23),(x,y+17)],pearl,27,33,3,'armor',white)
    part('Layered lavender cheek vents')
    for s in (-1,1):
        muzzle=lambda x,y,d:(s*x,y,288-.32*x+d)
        plate(muzzle,[(-1,19),(56,1),(89,41),(92,159),(0,186)],white,12,125,6,'armor',pearl)
        for y in (73,116):
            plate(muzzle,[(-1,y),(46,y-23),(46,y-4),(0,y+20)],purple,16,36,2,'steel',shadow)
    plate(front,mirror([(22,-38),(49,2),(26,47)]),wine,299,119,7)
    plate(front,mirror([(15,-33),(32,3),(16,36)]),pink,306,31,5,'glass')
    part('Folded white muzzle and chin jewel')
    # Blades share a deep front mounting slot, widening into a diamond section.
    for s in (-1,1):
        def blade(pts):
            solid([[(s*(x+a*r),y+b*r,z+t*w) for a,b,t in [
                (-1,.68,0),(-.29,-.04,1),(.52,-.66,.45),(1,-1,-.19),(.2,0,-1)]]
                for x,y,z,r,w in pts],[gold,bright,gold,amber,amber],'steel')
        blade([(21,309,214,31,42),(94,351,224,43,35),(128,402,236,29,27),
              (347,577,318,16,15),(476,668,365,3,4)])
        blade([(26,320,227,15,33),(54,374,246,19,31),(74,461,249,17,19),
               (119,689,269,4,4)])
    plate(front,mirror([(18,248),(39,321),(35,432)]),wine,299,127,6)
    plate(front,mirror([(19,307),(32,345),(31,424)]),pink,305,33,5,'glass',rose)
    plate(front,mirror([(14,251),(18,302)]),pink,305,31,4)
    part('Four gold antenna blades and magenta keystone')
    plate(back,mirror([(84,76),(164,144),(177,274),(99,386)]),gun,211,128,9)
    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,-230+.3*x-d)
        plate(f,[(41,156),(137,138),(151,294),(57,331)],mist,11,67,6)
        plate(f,[(56,97),(139,124),(143,161),(52,172)],slate,12,61,5)
    plate(back,mirror([(34,55),(62,119),(43,397),(27,418)]),slate,239,147,7)
    plate(back,A.rect(0,251,78,154),mist,247,32,6)
    plate(back,A.rect(0,267,52,88),black,251,25,4)
    plate(back,A.rect(0,267,36,71),wine,257,17,4,'glass')
    part('Rear armored catch')

