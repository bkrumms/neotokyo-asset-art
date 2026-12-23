# Minigun. The 87 x 300 icon crops the barrel pair and ribbed gold magazine
# at opposite boundaries. The sheet's twin-bore profile is retained on each
# side of a common rotor, with the missing rear inferred from the icon.
# Sheet landmarks, plan half-width / side full height, then actual dimensions
# in thousandths of a game unit from the right hand, y toward the muzzle:
#                       sheet px    x radius     y front    y back
# silver barrel pair      32/109       109          1620       606
# slate barrel clasp      38/141       146          1504      1390
# stepped blue receiver   47/107       145           596      -103
# coral upper rail        23/26        138           475        18
# gold stack (icon)       12/29        101           -67      -383
# The end curves inward under a dark stepped cap, keyed into the drum.
import json
import math

COVERS = None


def model(K, A, shell, part, w):
    blue, edge, navy = '#365c70', '#628699', '#233d4c'
    wine, red, coral = '#733d42', '#a66061', '#d59089'
    iron, slate, black = '#303b42', '#57666e', '#141e23'
    steel, silver, pale = '#85939c', '#a5b0b6', '#d5d9d7'
    groove, brass, gold = '#764320', '#bd762d', '#e49b49'
    support = [.13, .32, -.03]
    axis = -265

    def p(y, h, x=0):
        return x*.001, y*.001, -h*.001

    def plate(outline, radius, colour, x=0, rim=None, mat='steel', bevel=.26):
        K.extrude([p(*v) for v in outline],radius*.001,colour,centre=x*.001,
                  bevel=bevel,rim=rim,mat=mat)

    def pin(y, h, x0, x1, r, col, edge=None, n=10, mat='steel'):
        K.rod(p(y,h,x0),p(y,h,x1),r*.001,r*.001,col,segments=n,
              bevel=.003,edge=edge,mat=mat)

    # Shared turner's profile for barrel liners, machined rims, drive shaft,
    # and the brass drum. A closed path gives a real return into each bore.
    def turn(rows, x=0, h=axis, n=16, mat='steel', loop=False):
        verts, faces, colours = [], [], []
        for y,r,col in rows:
            for i in range(n):
                a = i*math.tau/n
                verts.append(p(y,h+r*math.cos(a),x+r*math.sin(a)))
        for j in range(len(rows) if loop else len(rows)-1):
            a,b = j*n, (j+1)%len(rows)*n
            for i in range(n):
                k = (i+1)%n
                faces.append([a+i,a+k,b+k,b+i])
                colours.append(rows[j][2])
        if not loop:
            faces += [list(reversed(range(n))),list(range(len(verts)-n,len(verts)))]
            colours += [rows[0][2],rows[-1][2]]
        K.R.closed_solid(verts,faces,colours,mat,'none',False)

    def case(rows, col, trim):
        corners = [(.68,1),(1,.65),(1,-.65),(.68,-1),(-.68,-1),
                   (-1,-.65),(-1,.65),(-.68,1)]
        K.solid([[p(y,axis+h*r,x*rx) for x,h in corners] for y,r,rx in rows],
                [trim,col,slate,iron,slate,col,trim,col])

    # The broad blue receiver has a raised double step, bevelled slate ends
    # and inset coral runners matching the two visible source side plates.
    case([(-108,96,85),(-79,126,116),(-11,131,120),(26,121,112),
          (430,121,112),(470,131,120),(540,131,120),(602,110,100)],slate,steel)
    case([(-10,120,111),(17,136,125),(426,136,125),(464,121,111)],blue,edge)
    for s in (-1,1):
        plate([(-9,-223),(46,-184),(403,-184),(456,-231),(456,-317),
               (407,-356),(169,-356),(143,-336),(29,-336),(-9,-308)],
              16,navy,s*123,rim=edge)
        plate([(8,-232),(52,-200),(399,-200),(440,-236),(440,-307),
               (398,-337),(182,-337),(157,-317),(43,-317),(8,-298)],
              9,blue,s*139,rim=edge)
        plate([(21,-158),(48,-137),(422,-137),(462,-157),(462,-194),
               (425,-215),(53,-215),(21,-195)],
              36,wine,s*112,rim=red)
        plate([(38,-162),(57,-148),(419,-148),(446,-164),(446,-185),
               (416,-201),(56,-201),(38,-188)],
              8,red,s*148,rim=coral)
        plate([(477,-180),(538,-180),(585,-212),(585,-330),
               (532,-370),(477,-370),(455,-342),(455,-207)],
              17,slate,s*118,rim=steel)
        pin(516,-257,s*128,s*144,36,iron,steel,8)
        pin(516,-257,s*142,s*151,22,steel,silver,8)
        plate([(-43,-352),(73,-352),(87,-396),(15,-420),
               (-31,-420),(-54,-392)],24,iron,s*76,rim=slate)
    plate([(52,-372),(439,-372),(471,-392),(438,-419),(133,-419),
           (83,-402)],72,navy,rim=edge)
    obj = part('Blue main casting and coral side rails')
    obj['gunPose'] = 'rotary'
    obj['supportPoint'] = json.dumps(support)

    # A segmented bearing housing separates the fixed body from the rotor.
    turn([(544,117,iron),(558,143,slate),(571,155,navy),(608,155,edge),
          (616,149,iron),(623,142,black),(642,142,slate),(646,132,iron),
          (660,128,iron)],n=20)
    turn([(638,134,steel),(651,148,slate),(704,148,steel),(716,133,iron),
          (716,119,black),(722,113,iron)],n=20)
    for s in (-1,1):
        plate([(542,-167),(578,-147),(610,-147),(618,-181),
               (618,-338),(580,-379),(552,-365)],
              21,navy,s*137,rim=edge)
        plate([(564,-209),(586,-193),(602,-210),(602,-323),
               (586,-339),(564,-321)],9,iron,s*155,rim=slate)
    part('Stationary bearing housing and rotor socket')

    # Both pairs spin about the central shaft. The visible gap running
    # between the barrels is open except at the two spider rings.
    turn([(702,36,iron),(754,36,slate),(762,29,iron),(1340,29,slate),
          (1354,36,iron),(1492,36,steel),(1510,30,slate),(1510,22,iron),
          (1524,22,steel),(1528,17,iron)],n=12)
    for y,depth,r in [(940,57,142),(1390,114,146)]:
        turn([(y,123,iron),(y+9,r-4,steel),(y+17,r,slate),
              (y+depth-15,r,steel),(y+depth-7,r-3,slate),
              (y+depth,125,iron)],n=20)
        for s in (-1,1):
            plate([(y+8,-211),(y+depth-8,-211),(y+depth,-222),
                   (y+depth,-308),(y+depth-8,-319),(y+8,-319),
                   (y,-308),(y,-222)],12,slate,s*(r-1),rim=steel)
            if depth>80:
                plate([(y+19,-256),(y+78,-256),(y+94,-266),(y+79,-275),
                       (y+19,-275)],5,iron,s*(r+10),rim=steel)
    part('Rotary shaft and double barrel braces')

    # Tubes extend through both retainers into a flared sleeve. A stepped
    # chamfer leads into each dark liner, ending well behind the silver lip.
    for s in (-1,1):
        for h in (axis-57,axis+57):
            x = s*57
            turn([(694,47,steel),(718,52,slate),(748,52,pale),(756,46,silver),
                  (1393,46,slate),(1412,44,iron),(1499,44,steel),
                  (1511,52,slate),(1550,52,steel),(1558,46,black),
                  (1558,33,black),(1508,32,black),(1508,5,black)],x,h,n=12)
            turn([(1542,39,iron),(1560,44,steel),(1569,44,slate),
                  (1605,44,steel),(1620,39,silver),(1620,30,iron),
                  (1612,26,black),(1530,26,iron),(1530,38,iron)],
                 x,h,n=16,loop=True)
            # Brushed side flats and chamfered relief keep each silhouette
            # broad in profile, like the sheet's two slab-sided barrels.
            for y,end in ((754,944),(992,1395)):
                plate([(y,h-22),(y+19,h-34),(end-22,h-34),(end,h-24),
                       (end,h+24),(end-22,h+34),(y+19,h+34),(y,h+22)],
                      9,silver,s*98,rim=pale)
                plate([(y+22,h+9),(end-27,h+9),(end-19,h+19),(y+32,h+19)],
                      4,'#bbc3c5',s*106,rim=pale)
    part('Four silver barrel shrouds and recessed bores')

    # The PFP cuts off the orange stack. Finish it with a dark, keyed heel
    # and wrap its ridges continuously around the brass cylinder.
    turn([(-137,95,iron),(-127,117,navy),(-101,124,edge),
          (-93,132,slate),(-75,132,steel),(-60,122,iron)])
    rows = [(-389,88,groove),(-374,95,brass)]
    for i in range(10):
        y = -374 + i*25
        rows.extend([(y+1,94,brass),(y+5,101,gold),(y+19,101,brass),
                     (y+21,94,groove),(y+24,94,groove)])
    rows.extend([(-118,98,brass),(-108,95,groove)])
    turn(rows,mat='gold')
    turn([(-415,84,steel),(-402,103,slate),(-384,110,navy),
          (-367,110,steel),(-361,102,iron),(-361,91,iron)])
    turn([(-420,56,iron),(-414,68,slate),(-406,68,iron)],n=10)
    for s in (-1,1):
        plate([(-401,-222),(-365,-222),(-339,-240),(-339,-289),
               (-365,-306),(-401,-306)],10,navy,s*103,rim=edge)
    part('Ribbed gold magazine with dark keyed end cap')

    # Rear carry handle aligned with +Y and centred on the trigger palm.
    # Wine-coloured uprights preserve the raked contour of the source grip.
    plate([(-109,-187),(-58,-195),(13,-153),(-42,-86),(-44,-39),
           (-76,31),(-120,31),(-143,-3),(-112,-76),(-116,-112)],
          39,wine,rim=red)
    plate([(74,38),(116,38),(195,-80),(221,-134),(174,-165),
           (121,-145),(130,-100),(79,-29)],
          40,wine,rim=red)
    plate([(-100,-176),(162,-176),(224,-125),(180,-108),
           (95,-108),(55,-133),(-74,-133)],61,iron,rim=slate)
    for s in (-1,1):
        plate([(-127,-22),(-108,17),(-78,17),(-65,-26),(-71,-69),
               (-44,-122),(-90,-142),(-102,-69)],10,red,s*37,rim=coral)
        plate([(132,-62),(155,-60),(193,-110),(183,-142),(141,-125)],
              10,red,s*37,rim=coral)
        pin(-90,-20,s*39,s*53,17,iron,steel,8)
    K.rod(p(-104,0),p(108,0),.032,.032,iron,segments=12,bevel=.004)
    K.rod(p(-76,0),p(80,0),.036,.036,'#30292d',segments=12,mat='rubber',bevel=.005)
    for y in (-96,76):
        K.rod(p(y,0),p(y+21,0),.044,.044,wine,edge=red,segments=12,bevel=.004)
    K.sweep([p(105,-22),p(95,-43),p(77,-54),p(43,-55)],
            [.014,.014,.011,.009],red,segments=10,hint=(1,0,0))
    part('Raked trigger bridge and horizontal firing grip')

    # Left bail mounted to bosses on the upper shoulder of the receiver.
    # The handle's clear section runs from X .05 to .21 at the support point.
    plate([(231,-157),(415,-157),(399,-105),(366,-89),(289,-89),(244,-113)],
          73,slate,x=59,rim=steel)
    plate([(268,-116),(369,-116),(360,57),(337,76),(302,76),
           (270,41),(285,-49)],25,navy,x=12,rim=edge)
    K.hullp([p(y,h,x) for h,x0,x1,y0,y1 in
             [(-149,99,151,252,389),(-94,164,206,260,380),
              (7,212,257,273,367),(55,211,253,291,349)]
             for x in (x0,x1) for y in (y0,y1)],
            slate,bevel=.008,edge=steel)
    pin(320,30,-24,264,32,iron,steel,n=12)
    pin(320,30,45,215,37,iron,slate,n=12,mat='rubber')
    for x in (31,209):
        pin(320,30,x,x+20,45,navy,edge,n=12)
    pin(320,30,259,273,27,steel,silver,8)
    pin(320,30,271,277,16,iron,slate,8)
    part('Offset forward support bail and rubber cross grip')
