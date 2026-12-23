# Obsidian Breather. Front skirt 320/329, profile 442/329, eyes 57/329 each.
# y | half width, front, rear: 570 | 89,103,-140 ; 377 | 196,226,-218
# 305 | 213,238,-245 ; 90 | 269,331,-315 ; -30 | 302,453,-350.
# Segmented obsidian hood with wide bell skirt closing across the nape.
# Dark wine brow, recessed ember glass, folded triangular long breathing grille.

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

    wine='#39293d'
    black='#130f1b'
    dark='#251c2c'
    lip='#503951'
    edge='#5e4965'
    iron='#45505d'
    # Crown and continuous duct spine coupled at every station.
    crown=[(255,193,192,211),(312,198,196,217),(392,192,188,209),(460,179,174,203),
           (508,158,152,182),(556,116,110,148),(583,62,55,93),(589,21,14,50)]
    def cap(y,x,z,b):
        return [(x*math.sin(a*math.pi/12),y,(z+b)*.5*math.cos(a*math.pi/12)+(z-b)*.5)
                for a in range(24)]
    solid([cap(*p) for p in crown],dark,'helm',True)
    path=[(363,214),(393,201),(464,185),(516,161),(565,115),(591,57),(598,12),
          (598,-50),(593,-92),(567,-154),(515,-189),(463,-212),(390,-217),(258,-216)]
    solid([[ (x,y+(d if y>=565 else 0),z+(d if z>0 else -d))
            for x,d in [(-30,-21),(-30,2),(-24,8),(24,8),(30,2),(30,-21)]]
               for y,z in path],[black,dark,wine,dark,black,black])
    part('Seamed high crown')
    # Skirt is hollow underneath. Brow and skirt share a turned inner lip.
    contour=[(0,382,235,0,348,259),(34,383,229,35,348,256),
        (79,390,213,83,360,247),(119,384,193,124,356,225),
        (144,364,166,160,311,188),(162,343,141,198,257,139),
        (178,330,107,236,172,111),(190,311,51,268,37,80),
        (204,311,-7,295,-12,3),(191,305,-95,304,-23,-111),
        (151,292,-168,262,-24,-227),(88,287,-211,169,-23,-321),
        (0,283,-231,0,-21,-351)]
    def track(t,inset=0):
        out=[]
        for x,y,z,u,v,b in contour:
            a=x+(u-x)*t
            c=z+(b-z)*t
            out.append((a*(1+inset/260),y+t*(v-y),c*(1+inset/274)))
        return [(-x,y,z) for x,y,z in out[-2:0:-1]]+out
    for k,c in enumerate([black,dark,black]):
        a,b=[(0,.067),(.062,.976),(.967,1)][k]
        def section(t):
            pts=track(t,4 if k==1 else 0)
            return [xyz(*p) for p in pts+[pts[0]]]
        shell([section(a),section((a+b)*.5),section(b)],c,
              lambda p:(-p.x*.108,0,-p.z*.112),'','helm',True)
    line(track(1)[5:-5],7,black,'rubber')
    part('Bell skirt and stepped brow return')
    # Inner mask extends behind the open temples to the neck.
    solid([ring(y,points) for y,points in [
        (23,[(55,219),(109,149),(157,45),(145,-99),(70,-148)]),
        (148,[(67,211),(148,157),(189,63),(171,-120),(72,-194)]),
        (297,[(60,193),(170,152),(195,65),(167,-119),(76,-193)]),
        (372,[(54,188),(139,157),(175,68),(158,-116),(73,-184)])]],black,'rubber')
    for s in (-1,1):
        eye=lambda x,y,d:(s*x,y,224-.24*x+d)
        lens=[(21,279),(42,257),(114,261),(151,289),(146,319),(109,354),(48,355),(21,339)]
        plate(eye,A.shrink(lens,1.24),wine,16,81,9)
        plate(eye,A.shrink(lens,1.11),black,24,54,8,'rubber')
        plate(eye,A.shrink(lens,.84),'#870813',28,31,9,'glass','#54040f')
        plate(eye,A.shrink(lens,.60),'#e01a0a',32,22,7,'glass','#aa0a04')
        plate(eye,A.rect(73,301,32,10),'#ff7852',35,9,2.5,'glow_red')
        frame=[(6,339),(63,350),(117,348),(171,304),(177,317),(123,372),(67,372),(6,356)]
        plate(eye,frame,iron,34,51,5,'steel','#313445')
    part('Deep ember eye wells')
    plate(front,mirror([(28,188),(34,217),(17,259),(15,348)]),dark,253,95,8)
    plate(front,mirror([(17,197),(22,225),(9,271),(10,335)]),lip,260,43,5)

    for s in (-1,1):
        cheek=lambda x,y,d:(s*x,y,252-.31*x+d)
        poly=[(22,222),(42,246),(123,243),(162,268),(173,210),(144,99),(103,64)]
        plate(cheek,poly,black,10,78,6)
        plate(cheek,A.shrink(poly,.92),wine,19,53,8)
        plate(cheek,[(40,229),(126,226),(125,119)],dark,26,32,7)
        plate(cheek,[(128,226),(157,245),(155,162),(132,114)],lip,21,38,6)
        # Folding cheeks merge into angled side beams.
        solid([[(s*x,y,z) for x,y,z in pts] for pts in [
            [(162,188,85),(174,147,81),(152,55,78),(119,62,75)],
            [(177,148,154),(175,110,167),(142,34,174),(97,39,139)],
            [(136,93,252),(143,68,236),(115,24,232),(77,32,219)],
            [(106,44,361),(117,26,358),(93,6,346),(64,21,336)]]],[lip,wine,dark,black])
        solid([[(s*x,y,z) for x,y,z in pts] for pts in [
            [(37,213,226),(112,135,192),(151,68,198),(78,60,196),(10,160,199)],
            [(32,208,271),(79,170,254),(129,66,249),(100,34,227),(17,146,219)],
            [(21,190,300),(45,170,299),(118,39,345),(91,22,342),(7,165,282)]]],
              [dark,lip,wine,dark,black])
    part('Bridge, malar planes and cheek hinges')
    # Tilted grille. Each vane projects slightly farther than the one above.
    f=lambda x,y,d:(x,y,384-.47*y+d)
    outer=mirror([(103,10),(119,36),(29,200),(15,207)])
    plate(f,outer,wine,6,188,9,'armor',lip)
    opening=mirror([(91,34),(97,45),(17,168),(10,172)])
    plate(f,opening,black,14,40,5,'rubber')
    for i in range(5):
        y=50+22*i
        width=79-i*14
        plate(f,mirror([(width,y-6),(width-8,y+6)]),iron,21,20,3,'steel','#6c7784')
    solid([ring(y,p) for y,p in [(-32,[(19,452),(43,437),(32,330)]),
          (-17,[(42,417),(69,395),(51,250)]),(16,[(88,388),(118,359),(79,149)]),
          (35,[(93,377),(111,348),(77,162)])]],[dark,wine,dark,black,black,wine])
    part('Louvered respirator and tapered chin spur')

