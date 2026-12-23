# Glacier Shield Helm. Width 274/308. Sheet depth 440/308 shortened for more upright icon.
# y | x, forward, rear: 552 | 104,78,-223 ; 418 | 233,239,-248 ;
# 293 | 285,263,-265 ; 85 | 159,320,-179 ; -28 | 56,337,206.
# Ice-blue faceted shield, teal lock under swept plum fins, triple metal chin grille.
# Twin rear jaws meet at indigo dorsal closure with a slim pressed-in ridge.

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

    blue,lit,deep='#363d74','#505a90','#232947'
    plum,violet='#332949','#4a4168'
    steel,ink='#56647b','#0e1122'
    cyan,frost,white='#5dbad4','#a4e9f5','#d0f9ff'
    solid([ring(y,r) for y,r in [
        (63,[(63,165),(115,135),(158,32),(131,-93),(86,-141),(42,-155)]),
        (144,[(76,183),(161,121),(189,57),(183,-121),(111,-196),(55,-215)]),
        (383,[(95,208),(151,146),(197,64),(189,-121),(118,-209),(58,-222)]),
        (459,[(72,201),(127,153),(175,56),(164,-118),(97,-202),(55,-216)]),
        (526,[(57,142),(93,111),(123,34),(123,-84),(89,-161),(45,-176)]),
        (554,[(28,74),(58,55),(72,5),(64,-72),(57,-99),(24,-108)])]],
        [blue,lit,blue,blue,deep,deep,deep,deep,deep,blue,blue,lit])
    ridge=[(163,498),(73,549),(22,566),(-107,571),(-199,536),(-255,497),
           (-231,390),(-165,412),(-36,497),(109,469)]
    plate(side(1),ridge,plum,54,108,7)
    plate(side(1),[(138,501),(54,564),(-118,583),(-207,551),(-224,512),
                  (-126,519),(15,528)],violet,16,32,5)
    plate(front,mirror([(69,411),(46,469)]),violet,227,103,9)
    part('Stepped crown and indigo dorsal ridge')
    for s in (-1,1):
        crown=[(87,423),(131,461),(150,468),(163,458),(164,414)]
        plate(lambda x,y,d:(s*x,y,237-.51*x+d),crown,'#75bd76',14,98,5)
        f=side(s)
        plate(f,[(-220,205),(-190,346),(-51,407),(100,381),(100,136),(-95,102)],ink,202,81,8)
        for z in (-167,-118,-69,-20):
            plate(f,A.rect(z,197,43,97),deep,209,32,3)
        plate(f,[(64,413),(124,395),(127,207),(53,174),(12,263)],ink,220,58,5)
        for y in (253,300,347):
            plate(f,A.rect(90,y,25,26),steel,225,19,3,'steel')
        # Twin pointed shells taper both horizontally and vertically.
        for n in (1,-1):
            solid([[(s*x,302+n*h*y,z) for x,y in [(i,3),(o,3),(o-6,85),(i,97)]]
                   for z,i,o,h in [(68,181,234,.98),(24,174,261,1),(-101,178,273,.58),(-248,236,285,.14)]],
                   [ink,plum,violet,deep])
        pin((165*s,165,50),(217*s,165,50),46,45,ink)
        pin((212*s,165,50),(236*s,165,50),37,33,'#206683')
        pin((234*s,165,50),(240*s,165,50),26,24,'#32a9b5')
        plate(f,[(-176,151),(10,100),(55,111),(84,133),(141,134),(141,62),
                 (-71,65),(-171,98)],plum,203,71,6)
        # Cheek rail closes toward the mouth at the same depth as the shield.
        rail=[(162,92,155,38),(194,121,201,54),(153,204,154,25),(58,312,86,-30),(39,314,87,-35)]
        solid([[(s*(x+a),y,z+d) for a,y,d in [(-41,b+8,-36),(0,b,0),(6,t-8,9),
                (-5,t,9),(-47,t-6,-46)]] for x,z,t,b in rail],[deep,blue,lit,deep,deep])
        railface=lambda x,y,d:(s*x,y,380-1.12*x+d)
        panel=[(65,-21),(91,-3),(97,17),(152,55),(170,112),(168,141),(148,139),(71,82)]
        plate(railface,panel,deep,8,66,4)
        plate(railface,A.shrink(panel,.89),lit,11,25,4)
    part('Swept split ears and turquoise axle pair')

    # One bevelled prismatic shield. Planar face allows wide parallel frost glints.
    face=lambda x,y,d:(x,y,345-.26*y+d)
    pane=mirror([(46,79),(163,277),(145,412)])
    plate(face,pane,'#4799ae',0,39,10,'armor',white)
    plate(face,A.shrink(pane,.968),cyan,8,15,5,'glass',frost)
    for s in (-1,1):
        def return_layer(row):
            return [xyz(s*x,y,z) for x,y,z in row]
        rows=[[(46,79,324),(158,167,181),(183,200,108)],
              [(163,277,273),(188,270,168),(194,266,104)],
              [(145,412,238),(169,398,172),(184,381,99)]]
        shell([return_layer(r) for r in rows],'#438fad',lambda p:(-.118*p.x,0,-.023),'','glass',False)
        line([(s*x,y,z) for x,y,z in [rows[0][0],rows[1][0],rows[2][0],rows[2][1],rows[2][2]]],4,frost,'glass')
        line([(s*x,y,z) for x,y,z in rows[0]],5,deep)
    # Clip each reflection band against the exact hexagonal section.
    for u,v,color in [(-241,-231,frost),(-213,-181,'#85dae6'),(-119,-102,frost),
                      (-102,-71,'#87dae8'),(-25,-20,white)]:
        points=A.shrink(pane,.942)
        for t,k in [(u,1),(v,-1)]:
            clipped=[]
            for a,b in zip(points[-1:]+points[:-1],points):
                p,q=[k*(x-.49*y-t) for x,y in [a,b]]
                if p*q<0:
                    clipped.append(tuple(x+(y-x)*p/(p-q) for x,y in zip(a,b)))
                if q>=0:
                    clipped.append(b)
            points=clipped
        if len(points)>2:
            plate(face,points,color,10,6,.6,'glass')
    glass=K.R.material('glass')
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.89
    glass.surface_render_method='BLENDED'
    part('Prismatic ice glass and frosted glints')
    grille=lambda x,y,d:(x,y,344-.21*y+d)
    plate(grille,mirror([(54,-35),(57,82)]),steel,3,115,7,'steel')
    for y in (-7,21,49):
        plate(grille,A.rect(0,y,81,16),ink,8,12,3)
    plate(back,mirror([(72,97),(112,186),(123,329),(76,425)]),deep,233,129,9)
    plate(back,mirror([(41,116),(77,164),(77,360),(45,398)]),plum,248,69,7)
    for y in (173,232,291):
        plate(back,A.rect(0,y,111,43),violet,256,35,6)
    part('Triple mouth louver and segmented nape')

