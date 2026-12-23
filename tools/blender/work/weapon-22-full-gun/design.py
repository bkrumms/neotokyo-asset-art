# Neo Tokyo BFG 9000, 2.18 from heel to accelerator lip. Measurements in
# thousandths of game units, y along the barrel and h=-z above the palm.
# The 76 x 240 icon cuts the two white cheeks AND the lower yoke at v=0.
# In the sheet the collar is 82 across by 104 high and the grasp 43 across.
# Long silver split rails with green glass, the keyed octagonal switch and
# open two-window suspension identify this weapon. Steel under white ceramic.
# Part                     half-width   y rear..front   h bottom..top
# black heel / white pad         96         -376..-155       2..312
# rear grip                      43          -93..101     -138..151
# switch                         225         474..822       87..414
# split rail                     210         809..1440      29..442
# reconstructed bore lip         147        1765..1804      88..382
import json
import math

COVERS = None


def model(K, A, shell, part, w):
    chalk, white, pearl = '#f9fcff', '#e1e6ea', '#c1cbd5'
    nickel, steel = '#8b99a7', '#596775'
    slate, black, ink = '#344250', '#202934', '#101821'
    jade, mint = '#3e9961', '#94f99d'

    def p(y, h, x=0):
        return (x*.001, y*.001, -h*.001)

    def plate(poly, start, end, c, b=6, rim=None, mat='steel'):
        # start/end along x. A negative end mirrors bevels as well as faces.
        f = A.plane((0, 0, 0), (0, 1, 0), (0, 0, -1), (1 if end>start else -1, 0, 0))
        A.panel(f, [(u*.001, v*.001) for u,v in poly], c, '',
                top=abs(end)*.001,
                thick=abs(end-start)*.001, b=b*.001, edge=rim or K.lighten(c, .16), mat=mat)

    def block(poly, half, c, b=6, rim=None, mat='steel'):
        plate(poly, -half, half, c, b, rim, mat)

    def pair(poly, lo, hi, c, b=6, rim=None, mat='steel'):
        for s in (-1, 1):
            plate(poly, s*lo, s*hi, c, b, rim, mat)

    def trim(poly, lo, hi, c, mat='steel'):
        for s in (-1, 1):
            K.extrude([p(y,h) for y,h in poly], (hi-lo)*.0005, c,
                      centre=s*(hi+lo)*.0005, bevel=0, mat=mat)

    def pivot(y,h,r,lo,hi,c,edge=None):
        for s in (-1,1):
            K.rod(p(y,h,s*lo), p(y,h,s*hi), r*.001, r*.001, c,
                  segments=8, bevel=.003, edge=edge or K.lighten(c,.24))

    def octagonal(stations, colors):
        # Common shoulder chamfer revisited by the core, cap, and gunwale.
        outline = [(-.63,1),(.63,1),(1,.63),(1,-.63),
                   (.63,-1),(-.63,-1),(-1,-.63),(-1,.63)]
        K.solid([[p(y,h+v*dz,u*dx) for u,v in outline] for y,h,dx,dz in stations], colors)

    # The rear shoe curves down below the barrel. Smaller contours of its
    # rubber pad continue over the ends of the faceted white shoulder plates.
    octagonal([(-363,148,72,122),(-305,166,81,134),(-164,211,79,94),
             (65,221,87,98),(382,230,99,113),(516,235,151,147),
             (710,235,170,156),(820,235,181,178),(1368,235,181,176),
             (1456,235,151,146)], [steel,slate,black,slate,black,slate,black,slate])
    octagonal([(-376,144,73,132),(-358,147,94,145),(-314,151,94,146),
             (-290,158,87,130)], [black,slate,black,ink,black,ink,black,slate])
    block([(-333,27),(-240,27),(-164,109),(-108,123),(-168,198),
           (-308,198),(-333,169)],96,pearl,12,white)
    pair([(-323,58),(-259,58),(-191,131),(-214,155),(-299,155),(-323,129)],
         88,103,white,5,chalk)
    block([(-335,227),(-306,299),(-219,332),(-101,332),(-47,305),
           (-78,273),(-207,245)],84,pearl,9,white)
    pair([(-302,187),(-254,279),(-164,296),(153,300),(240,338),
          (395,338),(513,311),(485,170),(330,142),(238,166),
          (-134,166),(-156,190)],66,105,pearl,8,white)
    pair([(-246,211),(-214,255),(83,255),(116,278),(286,278),
          (333,243),(278,202),(92,202),(43,227),(-53,227),(-72,207)],
         97,113,slate,4,steel)
    trim([(-212,223),(-195,241),(32,241),(19,229),(-61,229),(-81,223)],110,117,black)
    trim([(100,217),(132,252),(273,252),(284,240),(261,217)],110,117,jade)
    trim([(116,225),(132,243),(262,243),(251,225)],116,120,mint,'glow_green')
    block([(-46,285),(12,341),(138,341),(160,322),(256,322),(232,291)],53,slate,7)
    obj = part('Tapered spine and capped recoil shoe')
    obj['gunPose'] = 'bfg'
    obj['supportPoint'] = json.dumps([.14,.338,-.004])

    # Rear palm centre (0,0,0). Curve the trigger out of the upper bridge and
    # wrap a white grip around the far edge of the rubber backstrap.
    block([(-32,157),(117,157),(94,100),(56,69),(35,21),
           (-7,-108),(-25,-138),(-86,-138),(-91,-110),(-37,52),(-59,98)],
          43,black,9,slate,'rubber')
    pair([(-23,128),(82,128),(62,95),(19,56),(-34,-104),(-65,-117),
          (-75,-96),(-20,77),(-39,107)],31,54,pearl,6,white)
    block([(55,139),(102,128),(91,79),(89,42),(110,19),
           (99,11),(75,27),(64,58)],17,slate,4,nickel)
    block([(-69,-88),(157,-88),(217,-50),(241,107),(455,110),
           (430,60),(283,60),(270,-77),(181,-136),(-43,-136)],
           35,slate,6,steel)
    block([(-99,-109),(-72,-78),(-23,-78),(21,-125),(4,-158),(-75,-158)],
          55,pearl,8,white)
    # Left hand gets its own outboard knuckle under the spine. Open space
    # on either side of this grip keeps the glove clear of the suspension.
    block([(196,164),(452,174),(511,96),(488,70),(219,70)],113,steel,9,nickel)
    plate([(272,154),(403,154),(410,101),(381,74),(295,74),(266,98)],64,180,pearl,9,white)
    K.sweep([p(-.17*(h-4)+338,h,140) for h in [-105,-54,4,69,108]],
            [.046,.042,.042,.044,.048],black,mat='rubber',segments=10,smooth=False)
    plate([(272,-78),(391,-78),(422,-103),(391,-143),(289,-143),(261,-118)],
          30,194,pearl,8,white)
    block([(236,-65),(313,-110),(530,-68),(705,-47),(686,-138),
           (601,-170),(368,-170),(292,-158),(205,-119)],69,slate,8,steel)
    pair([(399,-101),(485,-70),(644,-76),(673,-94),(636,-150),(423,-150)],
         60,92,pearl,8,white)
    part('Rear trigger and offset left hand stirrup')

    # Beneath the receiver the yoke meets the skids at a large pinned joint.
    # The front window stays open down to the sloped return of the brace.
    block([(477,129),(648,152),(682,8),(643,-82),(570,-124),(479,-68)],
          107,pearl,10,white)
    block([(620,-41),(840,-41),(921,56),(1107,91),(1118,18),
           (1060,-2),(927,-10),(860,-112),(631,-112)],
          94,black,10,slate)
    pair([(709,-58),(843,-58),(930,39),(1002,39),(974,6),
          (919,-4),(856,-98),(709,-98)],88,106,steel,5,nickel)
    pivot(573,-29,91,97,128,slate,nickel)
    pivot(573,-29,74,124,140,black,steel)
    pivot(573,-29,58,137,153,pearl,white)
    pair([(918,52),(1048,101),(1357,70),(1293,-26),(1002,-26)],
         65,146,slate,9,steel)
    pair([(986,46),(1053,81),(1353,64),(1281,-15),(1031,-15)],
         132,157,pearl,6,white)
    for y in (1053,1115,1177,1239):
        trim([(y,0),(y+33,0),(y+74,46),(y+41,46)],153,160,black)
    part('Suspended keel, pinned joint and vent skirts')

    # The ceramic centre boss overlaps both shell segments and surrounds the
    # dark octagon with the original icon's silver key extending forward.
    block([(369,287),(450,381),(632,415),(764,411),(853,349),
           (864,112),(728,72),(475,80),(403,129)],147,slate,13,steel)
    pair([(348,258),(473,362),(562,388),(739,388),(801,337),
          (801,135),(732,91),(478,91),(403,161)],85,185,white,13,chalk)
    pair([(477,268),(526,322),(722,322),(751,295),
          (751,165),(720,135),(530,135),(477,188)],175,199,slate,7,nickel)
    pair([(493,258),(538,306),(716,306),(734,288),
          (734,172),(710,151),(538,151),(493,195)],190,205,black,5,ink)
    pair([(589,262),(705,262),(705,203),(589,203)],200,215,nickel,4,white)
    trim([(610,221),(693,221),(693,243),(610,243)],211,218,slate)
    pivot(565,232,66,197,219,steel,pearl)
    pivot(565,232,51,216,225,pearl,chalk)
    block([(426,344),(489,402),(595,426),(727,426),(758,394),
           (626,372)],81,pearl,8,white)
    K.bar(p(649,426),(.044,.073,.008),black,bevel=.005,edge=steel)
    K.bar(p(649,434),(.018,.051,.004),mint,bevel=.002,mat='glow_green')
    part('Main switch and octagonal boss')

    # Split the upper and lower castings around a long inset, following the
    # same shoulder chamfer over the dorsal/ventral surfaces.
    octagonal([(785,235,152,158),(818,235,188,197),(874,235,189,200),
             (1088,235,189,200),(1121,235,182,189),(1356,235,175,184),
             (1426,235,154,160)], [pearl,white,slate,pearl,nickel,pearl,slate,white])
    for s in (-1,1):
        def rail(poly, a, b, color, bevel, edge):
            pair([(y,235+h*s) for y,h in poly],a,b,color,bevel,edge)
        rail([(787,79),(836,190),(972,194),(1051,180),(1270,180),
              (1320,166),(1437,156),(1488,120),(1473,82),(1360,75),
              (1269,58),(958,58),(930,71)],98,196,pearl,10,chalk)
        rail([(829,119),(857,181),(1010,181),(1049,164),(1205,164),
              (1224,105),(1052,105),(1023,119)],187,207,white,5,chalk)
        rail([(769,128),(821,195),(873,153),(827,77)],171,214,pearl,8,chalk)
    pair([(807,295),(1367,295),(1420,266),(1420,205),
          (1367,175),(811,175)],156,191,black,7,steel)
    pair([(930,277),(1320,277),(1362,253),(1362,219),
          (1321,193),(930,193),(911,212),(911,258)],185,198,steel,5,nickel)
    trim([(925,216),(936,207),(1322,207),(1346,224),
          (1346,247),(1322,263),(936,263),(925,254)],195,201,ink)
    trim([(941,228),(952,218),(1315,218),(1330,229),(1330,241),
          (1315,252),(952,252),(941,242)],198,205,jade)
    trim([(956,235),(963,226),(1310,226),(1321,235),
          (1310,244),(963,244)],203,208,mint,'glow_green')
    trim([(830,218),(891,218),(891,252),(830,252)],187,196,jade)
    trim([(839,226),(882,226),(882,244),(839,244)],195,198,mint,'glow_green')
    block([(861,417),(940,457),(1066,457),(1066,439),(1265,439),(1330,407)],
          71,slate,6,steel)
    block([(902,437),(937,470),(1011,470),(1041,437)],50,pearl,5,white)
    part('Interlocking white conductor rails and green cells')

    # Lathe with a closed cross section. The collar, hollow bore, entry
    # bevel and emissive inner ring are concentric with the long spine.
    def turn(rows,n=16,mat='steel'):
        verts = [p(y,235+r*math.sin((k+.5)*math.tau/n),
                   r*math.cos((k+.5)*math.tau/n)) for y,r,c in rows for k in range(n)]
        faces, colors = [], []
        for i,(_,_,c) in enumerate(rows):
            a,b = i*n,(i+1)%len(rows)*n
            for k in range(n):
                j = (k+1)%n
                faces.append([a+k,a+j,b+j,b+k])
                colors.append(c)
        K.R.closed_solid(verts,faces,colors,mat,'none',False)

    turn([(1330,158,black),(1410,167,steel),(1464,176,slate),
          (1507,176,nickel),(1520,147,black),(1718,147,black),
          (1718,110,ink),(1330,110,black)])
    turn([(1540,142,steel),(1549,160,nickel),(1578,160,slate),
          (1588,142,black),(1588,134,black),(1540,134,black)])
    turn([(1612,140,jade),(1612,152,mint),(1646,152,jade),
          (1646,140,jade)],mat='glow_green')
    turn([(1666,142,slate),(1689,174,steel),(1735,174,slate),
          (1765,150,nickel),(1795,150,pearl),(1804,141,steel),
          (1804,122,black),(1785,109,ink),(1666,109,black)])
    turn([(1708,113,mint),(1708,102,mint),(1733,102,jade),
          (1733,113,jade)],mat='glow_green')
    K.rod(p(1497,235),p(1542,235),.113,.113,ink,mat='rubber',segments=16)
    K.rod(p(1541,235),p(1558,235),.068,.049,mint,mat='glow_green',segments=12)
    # Four ceramic vanes span the gap between the two flanges. Each follows
    # a facet of the bore, stepping down to expose the metal muzzle bevel.
    for k in range(4):
        a = k*math.pi/2
        def facet(y,r,u):
            return p(y,235+r*math.sin(a)+u*math.cos(a),r*math.cos(a)-u*math.sin(a))
        def vane(rows,c):
            K.solid([[facet(y,r+dr,u*b) for dr,u in
                      [(0,-1),(0,1),(d-11,1),(d,.65),(d,-.65),(d-11,-1)]]
                     for y,r,b,d in rows], [slate,nickel,white,c,white,nickel])
        vane([(1374,131,74,69),(1422,126,84,87),(1500,135,84,78),
              (1535,140,71,58),(1653,141,59,57),(1685,130,67,76),
              (1730,136,67,70),(1770,135,48,39)],pearl)
        K.solid([[facet(y,d,u*b) for d,u in [(190,-1),(190,1),(202,1),(202,-1)]]
                 for y,b in [(1544,12),(1560,24),(1627,24),(1643,12)]],
                [ink,steel,slate,steel])
        K.solid([[facet(y,d,u*b) for d,u in [(200,-1),(200,1),(205,1),(205,-1)]]
                 for y,b in [(1558,5),(1570,10),(1615,10),(1628,5)]], [black])
    part('Fluted accelerator, induction band and recessed emitter')
