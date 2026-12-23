# Recon Scope. Width 255/284, profile with vanes 400/284. Y 0 at collar.
# y | x, forward, rear: 563 | 89,68,-125 ; 444 | 182,315,-219 ;
# 322 | 247,280,-245 ; 128 | 181,288,-161 ; -26 | 61,308,141.
# Vermilion wedge over a green monocular, split round ear discs, blue grille.
# Paired diagonal steel blades intentionally staggered in profile like icon.
# Rear sight housing closes at the central red service hatch.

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

    red,ruby,scarlet='#a1372c','#671f22','#ce4834'
    navy,slate,light='#1c2b42','#364b69','#697896'
    black,gun,steel='#10141d','#263246','#59667b'
    solid([ring(y,r) for y,r in [
        (35,[(70,193),(122,136),(119,10),(62,-91)]),
        (107,[(75,210),(152,114),(171,-99),(99,-173)]),
        (283,[(83,203),(147,122),(199,-113),(127,-226)]),
        (429,[(94,179),(159,112),(170,-95),(118,-208)]),
        (512,[(69,109),(112,69),(135,-69),(101,-135)])]],navy)
    # A stepped snub brow with a narrow leading lip.
    plate(side(1),[(-207,332),(-195,458),(-128,514),(118,520),(275,467),(288,404),
                 (192,383),(16,352)],ruby,147,294,9)
    plate(side(1),[(-180,440),(-135,516),(98,532),(308,452),(308,380),(263,379),(172,426)],red,86,172,9)
    plate(front,mirror([(66,380),(83,394),(76,458)]),red,319,106,7)
    plate(front,A.rect(0,409,131,21),ruby,323,34,4)
    for s in (-1,1):
        f=side(s)
        plate(f,[(-21,404),(-18,452),(19,487),(127,485),(254,439),(261,386),(171,392),
                (142,415),(97,415),(42,378)],red,160,73,7)
        plate(f,[(48,348),(101,413),(168,395),(267,346),(262,298),(133,226),(39,241)],gun,149,76,7)
        eye=lambda x,y,d:(s*x,y,322-.96*x+d)
        plate(eye,[(61,282),(133,241),(164,269),(158,371),(72,385)],slate,8,81,6)
        plate(eye,[(70,311),(146,281),(144,319),(72,347)],light,10,30,4)
    for z,t,r,R,c in [(189,244,94,92,black),(233,269,89,84,ruby),
          (260,282,84,81,red),(278,286,70,69,black),(283,293,61,55,'#1b6828'),
          (289,298,50,45,'#34b72d'),(297,301,39,34,'#50d344')]:
        pin((0,308,z),(0,308,t),r,R,c,'glass' if z>=283 else 'steel',20)
    plate(front,A.rect(-11,313,8,49),'#b4f77c',304,13,2,'glass')
    part('Vermilion brow and emerald optical cell')
    for s in (-1,1):
        f=side(s)
        # Orthogonal plate termini and split hinge cover.
        plate(f,[(-178,360),(-157,421),(-50,472),(52,407),(70,295),(-67,199),(-172,235)],gun,206,86,9)
        for a,b,r,R,c in [(182,215,125,121,slate),(210,235,112,108,black),(228,243,101,98,ruby)]:
            pin((s*a,300,-32),(s*b,300,-32),r,R,c,'steel',18)
        for n in (-1,1):
            poly=[]
            for i in range(10):
                t=.53+.063+i*(math.pi-.126)/9
                poly.append((-32+95*n*math.cos(t),300+95*n*math.sin(t)))
            plate(f,poly,red,252,26,4,'armor',scarlet)
        plate(f,[(-194,341),(-240,352),(-232,421),(-199,437),(-160,482),(-41,428),
                 (-25,354),(-107,322)],gun,190,82,8)
        # Swept blades extend rearward past the nape. A bent base captures the pivot.
        t=1 if s>0 else .75
        tip=-171-285*t if s>0 else -433
        y=431+215*t if s>0 else 564
        blade=[(-112,384),(-82,419),(-153,463),(-164,515),(tip+99,y),(tip,y),
               (-213,484),(-211,421),(-166,384)]
        plate(f,blade,gun,216,51,6)
        plate(f,[(-161,486),(-172,510),(tip+101,y-8),(tip+36,y-8),(-202,482),(-199,448),(-173,448)],steel,220,18,4)
        plate(f,[(-198,443),(-209,429),(-219,415),(-176,386),(-133,407),(-160,438)],slate,225,34,5)
        cheek=lambda z,y,d:(s*(217-.365*z+d),y,z)
        plate(cheek,[(-12,212),(31,265),(135,267),(232,213),(243,139),(164,81),(46,67)],red,16,99,9)
        plate(cheek,[(-36,173),(-11,237),(72,238),(80,136),(157,84),
                 (119,22),(48,22),(-41,84)],steel,29,46,8)
        plate(cheek,[(8,221),(49,233),(56,123),(110,86),(80,51),(16,95)],light,34,35,6)
    part('Staggered receiver rails, disc pivots and jaw links')
    plate(front,mirror([(90,149),(114,181),(67,219)]),red,291,94,7)
    plate(front,A.rect(0,133,139,55),steel,291,118,7)
    plate(front,mirror([(69,-26),(116,21),(89,101)]),navy,299,195,9)
    plate(front,mirror([(64,-19),(82,15),(63,88)]),slate,311,54,7)
    plate(front,mirror([(55,-9),(41,69)]),black,315,27,5)
    for x in (-38,-19,0,19,38):
        plate(front,A.rect(x,27,8,63-abs(x)*.47),slate,319,18,2,'steel')
    part('Blue respirator and ribbed grille')
    plate(back,mirror([(71,111),(154,191),(167,376),(125,439),(68,476)]),gun,228,88,7)
    plate(back,mirror([(58,223),(103,263),(98,391),(61,437)]),ruby,245,75,7)
    plate(back,A.rect(0,329,146,110),red,253,35,7)
    plate(back,A.rect(0,329,102,53),black,257,15,4)
    plate(back,A.rect(0,329,81,34),gun,261,12,4)
    part('Tail access panel')

