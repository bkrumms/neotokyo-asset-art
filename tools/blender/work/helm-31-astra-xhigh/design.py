# Furnace Crown. Pixel icon only. Projected width 72/119, steel teeth 15/119,
# visor 43x17, short upper lip 23x14, tall square-ended lower lip 20x24.
# Y (thousandths at neck) | X radius, forward, rear
# 532 | 193,158,-151    steel teeth inset from the overhanging ledge
# 395 | 234,223,-193    notched oxide rim with a deep blue central socket
# 283 | 165,261,-158    lavender slats are the forwardmost point
# 165 | 144,219,-138    first jaw step recedes towards the chin
# -23 | 82,197,86       blue-gray terminal plate
# Dark compression collar closes at the rear beneath the projecting furnace.
# Three staggered red-orange flame peaks lean toward the open side of the rim.

import math

COVERS = 'head'


def model(K, A, shell, part, w):
    # Reproject unscaled stations at the icon's 38 degree view, fitting .47 wide by .745 tall.
    # Section coordinates in thousandths of one game unit, neck pivot at zero.
    def xyz(x,y,z):
        return x*.000941,y*.001,z*.000931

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

    def mirror(half):
        return [(-x,y) for x,y in reversed(half)]+half

    def ring(y,half):
        return [(x,y,z) for x,z in mirror(half)]

    rust,red,bright='#7e2a21','#963928','#bd6150'
    wine,oxide,black='#431915','#5c211c','#20141c'
    iron,blue,steel,ice='#102833','#234c60','#406c80','#7499a5'
    violet,purple,mauve='#1a132d','#3a3059','#776c94'

    # A narrow, undercut head casing. The red lip above overhangs by 70 at the temples.
    casing=[
        (15,[(65,129),(101,98),(94,75),(70,23),(33,17)]),
        (110,[(80,148),(119,113),(133,20),(124,-48),(68,-103)]),
        (198,[(83,166),(134,125),(145,26),(142,-87),(72,-151)]),
        (299,[(93,169),(142,128),(152,24),(143,-94),(70,-158)]),
        (360,[(99,172),(140,133),(148,22),(139,-90),(72,-148)]),
        (385,[(96,177),(156,130),(166,33),(161,-86),(76,-167)])]
    # The underside rises continuously from the lower jaw to the hanging intakes.
    body=[ring(y,r) for y,r in casing]
    body[0]=[(x,6+(129-z)*.56,z) for x,y,z in body[0]]
    body[1]=[(x,92+(148-z)*.20,z) for x,y,z in body[1]]
    solid(body,[wine,oxide,wine,'#321718',wine,
                                            black,wine,'#321718',wine,oxide])
    # The rear has the same dark reveal as the space beneath the red front ledge.
    plate(back,mirror([(58,134),(116,176),(127,296),(96,345)]),oxide,154,94,6,'armor',wine)
    plate(back,mirror([(48,144),(94,175),(94,252),(69,272)]),wine,162,38,4,'rubber',black)
    for y in (168,190,212,234):
        plate(back,A.rect(0,y,137,12),iron,167,23,3,'steel',blue)
    part('Recessed side walls and rear firing chamber')

    # Ears hang from an angled link under the rim, with open channels facing ahead.
    for s in (-1,1):
        f=lambda z,y,d:(s*(d-4),y,z+29)
        plate(f,[(-141,293),(-146,330),(-109,367),(-67,350),(-48,300),
                 (-53,268),(-101,243)],wine,183,78,6,'armor',oxide)
        plate(f,[(-124,165),(-126,278),(-79,303),(-18,283),(-12,134),
                 (-78,128)],black,206,108,5,'rubber','#140f17')
        # Cuboid red duct closes around three sides of the black intake.
        case=[(-151,156),(-151,253),(-123,293),(-45,299),(-33,265),
              (-39,114),(-109,119)]
        plate(f,case,rust,226,73,6,'armor',red)
        plate(f,[(-137,165),(-137,254),(-106,281),(-54,287),(-55,123),
                 (-106,132)],oxide,229,35,4,'armor',rust)
        plate(f,[(-117,293),(-57,306),(-19,300),(-26,277),(-60,252),(-145,252)],
              red,227,56,4,'armor',bright)
        plate(f,[(-50,115),(-52,249),(-24,270),(-9,264),(-10,122)],'#0b151c',
              224,60,3,'rubber','#121520')
        for y in (148,180,212,244):
            plate(f,A.rect(-28,y,37,9),'#21303a',227,26,1,'rubber','#11232c')
            plate(front,A.rect(s*187,y,52,8),'#21303a',23,29,1,'rubber','#11232c')
        f=side(s)
        # The cheek steps above and below the ear, projecting down past the casing.
        cheek=[(-36,327),(11,362),(135,358),(163,332),(173,222),(138,192),
               (129,23),(81,61),(66,79),(18,101),(11,207),(-19,242)]
        plate(f,cheek,wine,151,71,5,'armor',black)
        plate(f,[(14,342),(136,346),(142,250),(105,218),(96,53),(70,81),
                 (71,209),(16,251)],rust,155,47,4,'armor',red)
        plate(f,[(48,94),(48,204),(82,215),(81,74)],oxide,156,52,4,'armor',red)
        # Front flank rolls back into the narrow side wall rather than extending the lip.
        flank=lambda x,y,d:(s*x,y,258-.60*x+d)
        outer=[(73,-14),(117,8),(141,40),(146,200),(162,227),(164,353),(70,348)]
        plate(flank,outer,wine,2,101,6,'armor',oxide)
        plate(flank,[(81,12),(127,32),(134,46),(135,194),(157,222),
                    (158,335),(74,333)],red,7,57,6,'armor',bright)
        plate(flank,[(76,-15),(113,1),(120,19),(121,143),(76,181)],wine,
              14,47,4,'armor',oxide)
        plate(flank,[(80,-10),(109,5),(114,21),(115,137),(82,166)],rust,
              18,31,3,'armor','#a34833')
    part('Hanging rear intakes and stepped oxide cheeks')

    # The eight teeth follow a shallow wrap at the center and a tight one at each end.
    # All fronts share the same pitch. The dark bridge behind fills the grooves.
    path=[(0,258),(39,257),(77,253),(113,244),(145,215)]
    for s in (-1,1):
        solid([[(s*x,y,z+u) for y,u in [(224,-62),(224,0),(334,0),(334,-72)]]
               for x,z in path],[black,violet,black,purple])
        for i,((x,z),(x2,z2)) in enumerate(zip(path,path[1:])):
            dx,dz=x2-x,z2-z
            width=math.hypot(dx,dz)
            frame=lambda a,y,d:(s*(x+dx*a/width-dz*d/width),y,
                                 z+dz*a/width+dx*d/width)
            plate(frame,A.rect(width*.5,279,width-3,94),purple,7,33,3,'steel','#514968')
            plate(frame,A.rect(width*.5+2,280,width-10,87),mauve,10,18,3,'steel','#968daa')
    part('Deep violet wrap and lavender visor teeth')

    # The upper steel jaw descends toward the neck. A second vertical plate sits behind it.
    # Flat dark returns at both joints make the two projecting steps legible.
    upper=lambda x,y,d:(x,y,209+.34*(y-125)+d)
    plate(upper,mirror([(83,122),(88,232)]),iron,4,108,5,'armor','#0a1722')
    plate(upper,mirror([(77,130),(80,224)]),steel,10,40,4,'steel',blue)
    plate(upper,mirror([(71,138),(75,221)]),ice,13,31,3,'steel','#9ac0c4')
    plate(front,mirror([(67,-27),(83,-14),(83,110),(74,128)]),iron,201,113,6,'armor',black)
    plate(front,mirror([(65,-21),(78,-11),(78,109),(70,118)]),steel,206,36,5,'steel',blue)
    plate(front,mirror([(63,-12),(71,-6),(71,106),(65,115)]),ice,210,28,5,'steel','#96b8bb')
    part('Receding two-step square jaw')

    # Flared rim, with a notch in the foremost sector aligned above the visor.
    # Station 0 is inside the aperture. Stations 1-5 follow the upper ledge.
    outline=[(64,220),(142,201),(208,132),(233,36),(228,-63),
             (185,-140),(102,-183),(0,-195)]
    for s in (-1,1):
        def rimline(x,z):
            return [(s*x*k,y,z*k) for y,k in [(316,.67),(350,.962),(362,1),
                    (422,.981),(447,.93),(447,.68),(370,.64)]]
        solid([rimline(x,z) for x,z in outline],
              [wine,oxide,rust,red,bright,wine,wine])
        # Undercut return where the overhang joins the cheek.
        plate(side(s),[(-140,289),(-113,319),(-138,359),(117,367),(158,343),
              (70,314),(-32,315)],wine,161,53,5,'armor',oxide)
    plate(front,mirror([(26,334),(44,345),(53,414)]),iron,226,97,5,'steel',black)
    plate(front,mirror([(21,339),(38,352),(48,401)]),blue,231,37,4,'steel',iron)
    plate(front,mirror([(44,401),(59,417),(59,437)]),oxide,229,80,5,'armor',wine)
    plate(front,mirror([(47,417),(57,434)]),red,235,56,3,'armor',bright)
    part('Overhanging broken rim and blue draft gate')

    # Each grate segment is a full-depth cast fin, backed by a nearly black recess.
    for s in (-1,1):
        for p,q in zip(outline,outline[1:]):
            n=max(1,round(math.dist(p,q)/41))
            def pos(t,y,k):
                return (s*(p[0]+(q[0]-p[0])*t)*k,y,(p[1]+(q[1]-p[1])*t)*k)
            solid([[pos(t,y,k) for y,k in [(426,.77),(445,.89),(529,.736),(531,.65)]]
                  for t in (0,1)],[iron,black,iron,iron])
            for j in range(n):
                a,b=(j+.092)/n,(j+.908)/n
                # Deep front groove, narrow bright bevel, blue-gray main facet.
                solid([[pos(a,y,k-.019),pos(a+.11/n,y,k),pos(b,y,k),pos(b,y,k-.14),
                        pos(a,y,k-.14)] for y,k in [(439,.932),(451,.94),(530,.817),(536,.799)]],
                      ['#8eb3c3',steel,iron,blue,blue],'steel')
    horizontal=lambda x,z,d:(x,d,z)
    plate(horizontal,mirror([(67,165),(134,115),(161,15),(137,-103),(61,-136)]),
          '#361910',443,94,8)
    for x in range(-119,120,34):
        K.bar(xyz(x,445,12),xyz(8,10,124),iron,'','steel',bevel=.003)
    part('Inclined steel castings over the coal bed')

    # Offset flames with warm shoulders and an unbroken central golden heart.
    K.R.MATERIALS['furnace_core']=(.94,0,'#ffb50c',.75)
    def flame(x,z,h,rx,rz,dx,dz,colors,mat='armor'):
        rows=[]
        for t,k,u in [(0,.79,0),(.26,1,-.1),(.47,.87,.1),(.67,.57,-.14),
                      (.84,.30,.04),(1,.026,0)]:
            rows.append([(x+dx*t*t+rx*(a*k+u),427+h*t,z+dz*t+rz*b*k)
                         for a,b in [(-.5,1),(.48,1),(1,.38),(.71,-.85),
                                     (-.31,-1),(-1,-.38)]])
        solid(rows,colors,mat)
    hot=['#ff5e1e','#f82c0a','#df2705','#ff420e','#ff6813','#f53808']
    orange=['#ff9923','#ff7110','#fd5c08','#ff8f18','#ff8723','#ff6010']
    for args in [(-73,-49,192,61,55,-22,-15),(-18,-16,249,67,69,-15,27),
                 (20,56,291,77,73,16,48),(99,38,154,44,54,18,60),
                 (-82,58,172,50,61,-28,25),(71,-56,199,56,60,18,-12)]:
        flame(*args,hot)
    for args in [(-53,41,163,61,56,-14,27),(10,81,235,60,65,19,27),
                 (82,75,148,47,43,35,47),(-56,-63,146,47,48,-9,-6)]:
        flame(*args,orange)
    for args in [(-38,104,129,59,58,-7,39),(11,118,176,63,47,10,19),
                 (62,105,112,36,48,19,21),(13,-88,119,49,36,-13,-24)]:
        flame(*args,['#ffda53','#ffb322','#ffa830'],'furnace_core')
    part('Offset flame tongues and yellow furnace core')

