# Rifle (weapon/7), target 1.35 m. Source 81 x 233 with grip at
# (26.49,140.03). Rotate the horizontal sheet to place the muzzle at +Y.
# Measured stations (v, silhouette u range, half depth): 0..10: 45..64,5;
# 10..70: 32..71,9; 70..100: 0..81,12; 100..128: 27..71,10;
# 130..199: 0..67,9; 199..233: 24..69,9.
# Narrow sheet elevations show an octagonal dark-blue receiver, purple
# recessed slide, pale metal angled magazine, and closed butt cap.
# Signature gold and red inset lozenges, ribbed upper cooling jacket,
# and open triangular silver stock wrapping the original hand.
import math

COVERS=None


def model(K,A,shell,part,w):
    w.s = 1.35 / w.art.h
    blue='#40525d'
    deep='#27353e'
    rim='#76858a'
    purple='#4a435b'
    silver='#959b94'
    silverlight='#bac0b5'
    dark='#222e33'
    gold='#c5a65d'
    red='#c65b40'

    def p(u,v,x=0): return w.at(u,v,x)
    def d(v): return w.d(v)
    def rod(a,b,ra,rb,col,mat='steel',n=12):
        K.rod(p(*a),p(*b),d(ra),d(rb),col,mat=mat,segments=n,bevel=.0015)
    def path(pts,rs,col,mat='steel',n=10):
        radii=[d(r) for r in rs] if isinstance(rs,list) else d(rs)
        K.sweep([p(*a) for a in pts],radii,col,mat=mat,segments=n)

    def body(rows,col):
        # Octagonal section has substantial flat faces with broad clipped
        # corners, shared by the sleeve and aft housing.
        sections=[]
        for v,u,ru,rx in rows:
            points=[(-.67,-1),(.67,-1),(1,-.63),(1,.63),
                    (.67,1),(-.67,1),(-1,.63),(-1,-.63)]
            sections.append([p(u+ru*a,v,rx*b) for a,b in points])
        K.solid(sections,[col],mat='steel')

    # Bore plug and stepped collar, then the continuous receiver backbone.
    rod((50,.4,0),(50,4.7,0),5.2,5.2,purple,n=16)
    rod((50,4.4,0),(50,10.6,0),7,7,deep,n=16)
    K.torus(p(50,.6),(0,1,0),d(3.6),d(.9),rim,count=16,segments=6)
    rod((50,.8,0),(50,1.05,0),3.1,3.1,dark,mat='rubber',n=16)
    body([(7,50,9.5,8),(10,50,16.7,9.4),(14,51,18.5,9.8),
          (70,51,18.1,10),(82,51,18.9,10.8),(104,51,17.6,10.1),
          (120,50,16.9,9.7),(142,49,15.6,9.4)],
         deep)
    body([(137,49,15.2,9.5),(164,48,14.9,9.2),(200,48,17.7,10.4),
          (222,48,20.2,10.7),(230,48,17.3,9.5),(232.4,48,13.8,8.4)],
         deep)
    part('Bored muzzle, clipped receiver and full rear spine')

    # Long gray-blue armor plates follow the actual center spine contours,
    # leaving an inset purple channel running the length of the firearm.
    for side in (-1,1):
        w.plate([(34,12),(47,7),(64,7),(70,13),(70,65),(66,72),
                 (67,84),(71,98),(66,119),(63,137),(61,151),(66,165),
                 (64,184),(68,204),(67,228),(47,231),(43,223),(45,202),
                 (41,187),(43,164),(39,150),(40,133),(35,112),
                 (39,100),(36,82),(34,65)],3.8,blue,
                x=side*9.1,bevel=.3,rim=rim)
        w.plate([(51,14),(62,14),(62,66),(66,73),(66,91),(62,98),
                 (62,124),(59,143),(61,152),(57,164),(58,178),
                 (61,187),(59,199),(63,212),(62,225),(53,225),
                 (53,207),(49,201),(52,186),(49,181),(51,166),
                 (48,159),(51,143),(50,127),(52,100),(49,91),
                 (51,76)],2.1,purple,x=side*11.0,bevel=.28)
        w.plate([(36,13),(45,10),(48,14),(48,61),(44,65),
                 (36,65),(33,60),(33,18)],2.4,blue,
                x=side*10.7,bevel=.32,rim=rim)
        w.plate([(35.8,17),(40.5,17),(43,19),(43,60),(40,63),(35.8,61)],
                1.25,'#283e48',x=side*11.9,bevel=.21)
        w.plate([(37,18),(39.3,18),(40.2,20),(40.2,59),(38,61),(37,60)],
                .9,'#61717a',x=side*12.85,bevel=.2)
        # Cast zig-zag shoulders on the aft receiver.
        w.plate([(53,130),(60,126),(64,132),(61,143),(64,152),(60,158),
                 (65,170),(60,176),(65,185),(60,193),(64,201),(61,208),
                 (55,204),(54,194),(57,184),(54,178),(57,167),(53,161),
                 (56,152),(52,143)],2.3,blue,x=side*11.8,
                bevel=.25,rim=rim)
    part('Fitted side armor, long violet channels and zig-zag returns')

    # Repeated vents are cutout channels in the raised saddle, with visible
    # lower dark surfaces and discrete ribs spanning the true thickness.
    body([(9,63,6.3,6.4),(12,63,7,7),(66,63,7,7),(69,63,6,6.4)],deep)
    for v in (13,21,29,37,45,53,61):
        K.bar(p(65,v,0),(d(7.5),d(1.9),d(4.2)),blue,
              bevel=.0017,edge=rim)
        K.bar(p(65,v+3.9,0),(d(7),d(.85),d(3.6)),dark,bevel=.001)
    for side in (-1,1):
        for v in (14,22,30,38,46,54,62):
            w.plate([(65,v),(69.8,v),(70.5,v+2.6),(66.8,v+3.2),(65,v+2.7)],
                    1.3,dark,x=side*11.2,bevel=.2)
            w.plate([(68,v+3.2),(71,v+3.2),(71,v+4.4),(68,v+4.4)],
                    .85,rim,x=side*11.2,bevel=.15)
    part('Cooling jacket and discrete transverse vent ribs')

    # Axial optical block and contrasting capsule insets. The top sight is
    # a shaped silver housing with cyan glass on its narrow rear face.
    w.plate([(66,71),(75,72),(80.5,78),(80.5,90),(74,95),(66,95),
             (64,91),(64,75)],21,silver,bevel=.3,rim=silverlight)
    for side in (-1,1):
        w.plate([(66,74),(72,75),(77,79),(77,90),(73,92),(66,90)],
                2.8,silver,x=side*10.2,bevel=.27,rim=silverlight)
        w.plate([(74,91),(80,88),(80,81),(75,77),(73,83)],
                2.3,'#2c7076',x=side*9.1,bevel=.3,mat='glass')
        for v0,v1,col,edge in [(73,95,gold,'#e8c97a'),(104,132,red,'#f28560')]:
            w.plate([(55,v0+2),(61,v0),(67,v0+3),(67,v1-3),
                     (63,v1),(55,v1-2),(52,v1-5),(52,v0+5)],
                    2.7,dark,x=side*11.2,bevel=.25)
            w.plate([(55,v0+4),(61,v0+2),(65,v0+5),(65,v1-5),
                     (62,v1-2),(55,v1-4),(54,v1-7),(54,v0+7)],
                    1.9,col,x=side*12.6,bevel=.45,rim=edge)
    part('Silver optical block, gold capsule and red power inset')

    # The forward box magazine tapers into its seat. A true beveled casing
    # has a separate brass-red ribbed root and a full bottom plate.
    body([(56,37,7.6,8.5),(61,33,10,10.2),(84,29,12,11.4),
          (95,30,9,10.2),(100,34,6.3,9)],deep)
    w.plate([(11,48),(23,49),(30,56),(38,68),(42,83),(34,94),
             (18,94),(3,86),(.6,76),(1.2,64)],22,silver,
            bevel=.35,rim=silverlight)
    w.plate([(2,66),(7,65),(9,80),(14,87),(16,91),(5,87),
             (1,82)],24,'#72827f',bevel=.28,rim=silver)
    for side in (-1,1):
        w.plate([(12,50),(22,52),(28,58),(36,70),(39,81),(32,89),
                 (20,89),(11,84),(8,75)],3.1,silver,x=side*10.2,
                bevel=.33,rim=silverlight)
        for v in (66,71,76):
            w.plate([(31,v),(39,v+1),(40,v+3.8),(33,v+3.6)],
                    2.7,red,x=side*10.3,bevel=.24)
        w.plate([(30,78),(42,71),(47,75),(42,90),(35,100),(31,96)],
                2.8,blue,x=side*11.4,bevel=.3,rim=rim)
    part('Faceted silver magazine and red catch rails')

    # Real stock opening: casting rim, diagonal finger grip, reinforced
    # angled return and a compact guard that meets the receiver.
    path([(47,102,0),(39,103,0),(32,110,0),(33,120,0),
          (41,125,0),(46,124,0)],[3.5,3.5,3.4,3.0,2.6,3.3],deep)
    w.plate([(43,112),(39,117),(33,125),(29,133),(22,137),(17,134),
             (20,130),(26,124),(32,115),(37,111)],
            13.5,dark,bevel=.32,rim=rim)
    w.plate([(15,135),(23,133),(29,136),(35,143),(35,149),(31,154),
             (26,149),(23,143),(19,142)],14,deep,bevel=.35,rim=rim)
    path([(29,136,0),(26.5,140,0),(23,144,0),(20,145,0)],
         [4.9,5.5,5.2,4.5],dark,mat='rubber',n=10)
    w.plate([(4,130),(10,130),(17,136),(27,156),(39,181),
             (42,192),(36,199),(29,198),(20,184),(8,154),(0.5,137)],
            21.0,'#747f79',bevel=.35,rim=silverlight)
    for side in (-1,1):
        w.plate([(6,133),(11,134),(18,144),(30,167),(39,187),
                 (39,192),(35,196),(30,194),(22,181),(11,156),(4,140)],
                2.9,silver,x=side*10.3,bevel=.31,rim=silverlight)
        w.plate([(12,136),(20,137),(29,133),(35,126),(37,129),(35,136),
                 (27,141),(19,143)],1.8,blue,x=side*6.5,bevel=.27,rim=rim)
        rod((17,140,side*7),(17,140,side*8.5),2,1.7,dark,n=8)
    # Butt cap terminates the stock rim and rear receiver with a physical step.
    body([(197,47,16.3,9.8),(207,48,19.6,10.4),(226,48,19.8,10.4),
          (232.2,48,17.1,9.2)],deep)
    for side in (-1,1):
        w.plate([(57,198),(64,193),(68,198),(69,228),(63,231),
                 (58,228),(55,221)],3.0,silver,x=side*11.6,
                bevel=.3,rim=silverlight)
    part('Open triangular stock, trigger guard and reinforced heel')

