# Crystal Spire. Front 293/351, cropped shell 188/271 ; profile 206/351.
# y | x, forward, rear: 652 | 53,257,198 ; 507 | 162,263,-137 ;
# 285 | 196,246,-196 ; 132 | 251,241,-193 ; -44 | 12,251,208.
# Twin cobalt uprights, stepped axial crystal and hooked violet cheek splinters.
# Layered blue return plates meet at a slim dorsal keel and dark transverse lock.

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

    sky,ice,white='#54a2c4','#8fdaf2','#c4f3ff'
    teal,deep,black='#245b79','#173649','#0c1f2f'
    iris,blue,dark,lav='#6657bc','#3851b5','#202476','#8899fa'
    # Flat plated core with a raised chin and clipped rear corners.
    solid([ring(y,r) for y,r in [
        (5,[(28,181),(47,144),(65,46),(52,-50),(32,-101)]),
        (61,[(64,187),(111,144),(131,32),(119,-111),(76,-147)]),
        (209,[(91,182),(163,108),(185,-15),(158,-148),(86,-179)]),
        (410,[(91,176),(154,121),(181,-18),(155,-148),(81,-178)]),
        (489,[(60,173),(112,133),(141,25),(122,-119),(63,-148)]),
        (516,[(32,135),(65,92),(90,4),(85,-68),(40,-134)])]],
        [teal,deep,teal,black,black,deep,black,black,teal,deep])
    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,225-.33*x+d)
        # Lower and upper facets use the same splay around a recessed wine slit.
        lower=[(10,-3),(81,21),(128,57),(174,109),(179,271),(31,266)]
        upper=[(12,288),(150,301),(170,443),(115,492),(12,524)]
        plate(f,lower,sky,5,119,8,'armor',ice)
        plate(f,upper,sky,5,103,7,'armor',ice)
        plate(f,[(18,4),(82,28),(89,60),(89,258),(26,258)],ice,11,29,5,'armor',white)
        plate(f,[(93,34),(123,61),(133,102),(138,254),(99,256)],'#70bdd9',10,37,5)
        plate(f,[(18,299),(94,302),(94,368),(77,383),(17,384)],ice,10,39,5)
        plate(f,[(21,390),(90,390),(107,417),(107,484),(18,515)],'#68bbdd',10,33,5)
        plate(f,[(18,258),(163,259),(158,303),(61,306)],black,1,88,3)
        plate(f,[(33,271),(158,272),(151,292),(58,294)],'#682f56',4,25,3,'glass')
    part('Chiseled cyan front and narrow wine sights')
    # Crystal: asymmetric facets join shaped diamond sections, including square steps.
    def crystal(stations,colors):
        solid([[(x+r*a,y+tilt*(1-1.55*abs(a)),z+d*b) for a,b,t in
               [(-1,-.65,-1),(-1,.37,-1),(-.22,.94,.44),(.02,1,1),(.86,.41,-.76),
                 (1,-.33,-.85),(.27,-1,.17)]]
              for x,y,z,r,d,tilt in stations],colors,'steel')
    crystal([(0,-37,226,25,32,-14),(0,131,226,26,32,0),(0,135,226,22,29,0),
              (0,292,226,23,29,0),(0,334,222,54,42,0),(0,543,222,54,42,0),
              (0,550,221,50,40,0),(0,636,221,50,40,17)],
             [dark,blue,lav,iris,blue,dark,dark])
    for s in (-1,1):
        crystal([(s*105,196,204,9,12,-4),(s*119,214,200,18,22,0),
              (s*167,302,167,33,42,0),(s*169,318,166,32,40,0),
              (s*169,513,166,32,40,0),(s*169,518,165,29,37,0),
              (s*169,587,165,29,37,13)],[dark,blue,lav,iris,blue,dark,dark])
        f=side(s)
        plate(f,[(7,164),(35,335),(105,398),(140,271),(118,159)],teal,175,96,5)
        plate(f,[(-159,94),(-195,213),(-159,413),(-48,454),(26,399),(26,149)],black,199,76,7)
        plate(f,[(-207,146),(-154,82),(-42,101),(-29,148),(-113,197)],deep,222,90,8)
        plate(f,[(-172,405),(-176,443),(-82,485),(63,507),(113,445),(9,341),(-87,397)],teal,208,90,6)
        # Elbowed cheek fins project out and sweep backwards.
        def splinter(stations,colors):
            solid([[(s*(x+a*r),y+t*h,z) for a,t in [(-1,-.58),(-.42,-1),(.61,-.93),(1,.04),(.44,.93),(-1,.73)]]
                  for x,y,z,r,h in stations],colors,'steel')
        splinter([(157,197,112,26,41),(223,221,32,31,39),(242,232,-18,30,37)],
                 [dark,dark,iris,blue,lav,dark])
        splinter([(236,222,-7,31,37),(278,280,-96,26,47),(289,323,-151,12,17)],
                 [dark,dark,iris,'#5a44bc',lav,dark])
    part('Stepped trident and hooked violet cheek fins')
    for s in (-1,1):
        g=lambda x,y,d:(s*x,y,-202+.35*x-d)
        plate(g,[(13,29),(112,86),(145,180),(135,441),(23,506)],teal,3,88,5)
        plate(g,[(18,63),(88,94),(95,315),(72,336),(18,350)],sky,8,36,4)
        plate(g,[(18,359),(78,345),(108,373),(111,444),(18,485)],sky,7,36,5)
        plate(g,[(0,128),(146,138),(164,211),(0,190)],deep,23,79,5)
    crystal([(0,7,-204,21,28,-12),(0,124,-205,26,31,0),(0,136,-205,28,35,0),
             (0,313,-205,29,34,0),(0,319,-205,26,31,0),(0,521,-191,27,32,17)],
            [dark,blue,iris,lav,dark,blue,iris])
    part('Dorsal spar and transverse nape lock')

