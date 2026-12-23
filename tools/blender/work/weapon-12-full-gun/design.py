# Missile Launcher. The 98 x 280 icon has a continuous breech-to-bell tube.
# The sheet turns its back into a pistol grip. Keep the shoulders of that grip
# on the trigger handle and follow the icon for the long axis and exhaust.
# Sheet landmarks, front half-width / side full height, then local y extent
# in thousandths of a game unit measured forward from the trigger palm:
#                 sheet px    x radius     y front    y back
# split shell       33/78       122           1130       776
# blue jacket       29/70        98            720      -740
# hood and rail     43/76       115            335       -30
# olive shoe        39/85       111           -100      -723
# exhaust flare     36/46       123           -740      -960
# Maroon nose in silver petals, blue and olive jacket with a green window,
# and upswept sight with silver guides. The rear bell returns to a dark throat.
import json
import math

COVERS = None


def model(K, A, shell, part, w):
    blue, edge, navy = '#355b71', '#66889c', '#223f51'
    olive, forest, sage = '#515e50', '#354338', '#82927e'
    steel, silver, pearl = '#838e96', '#c5c9ca', '#e5e4df'
    iron, slate, black = '#303941', '#535e65', '#151e23'
    wine = '#6e3831'
    support = [.15, .25, 0]

    def p(y, h, x=0):
        return x*.001, y*.001, -h*.001

    def plate(outline, radius, colour, x=0, rim=None, mat='steel', bevel=.26):
        K.extrude([p(*v) for v in outline], radius*.001, colour, centre=x*.001,
                  bevel=bevel, rim=rim, mat=mat)

    def pin(y, h, x0, x1, r, col, edge=None, n=10):
        K.rod(p(y,h,x0), p(y,h,x1), r*.001, r*.001, col, segments=n,
              bevel=.002, edge=edge)

    # Profile pairs follow the same axis through the round and octagonal parts.
    def point(y, r, a):
        return p(y, 220+r*math.cos(a), r*math.sin(a))

    def turn(rows, col, n=20, mat='steel'):
        K.solid([[point(y,r,i*math.tau/n) for i in range(n)] for y,r in rows],
                [col], mat=mat)

    def jacket(rows, col, trim):
        corners = [(.66,1),(1,.64),(1,-.64),(.66,-1),(-.66,-1),
                   (-1,-.64),(-1,.64),(-.66,1)]
        K.solid([[p(y,220+h*r,x*rx) for x,h in corners] for y,r,rx in rows],
                [trim,col,navy,col,navy,col,trim,col])

    # A steel load tube runs beneath the contrasting angled jackets.
    turn([(-791,78),(-773,84),(748,84),(753,80)],iron)
    jacket([(294,91,88),(316,109,98),(673,109,98),(708,93,87),(721,83,78)],blue,edge)
    jacket([(-168,92,82),(-136,101,91),(273,101,91),(303,92,84)],blue,edge)
    jacket([(-757,85,76),(-721,103,93),(-155,103,93),(-128,91,87)],blue,edge)
    turn([(708,84),(718,93),(728,93),(732,87),(762,87),(770,94),(781,94)],iron)
    turn([(732,84),(736,90),(744,90),(748,84)],steel)
    turn([(752,84),(759,87),(772,87),(780,95),(792,95)],slate)
    obj = part('Continuous load tube and blue octagonal jackets')
    obj['gunPose'] = 'launcher'
    obj['supportPoint'] = json.dumps(support)

    # Six stepped shell seams. Each half of each petal returns into the dark
    # under-shell, so the narrow diagonal seams have a real floor.
    turn([(774,89),(799,107),(853,115),(951,117),(1000,115),(1023,110)],iron,24)
    turn([(1011,112),(1030,110),(1067,96),(1097,72),(1118,44),
          (1128,19),(1130,5)],wine,24)
    for k in range(6):
        for profile in (
                [(785,101,0,0),(808,114,-.05,0),(857,121,-.03,0),
                 (929,124,.05,1)],
                [(937,124,.05,1),(992,122,.02,0),(1019,116,0,0)]):
            rings = []
            for y,r,bias,zig in profile:
                angles = [math.tau*(k+f)/6+bias for f in (.025,.25,.47,.65,.975)]
                seam = [-16,-16,12,23,23]
                row = [(y+z*zig,a) for z,a in zip(seam,angles)]
                rings.append([point(u,r,a) for u,a in row] +
                             [point(u,r-15,a) for u,a in reversed(row)])
            K.solid(rings,[silver,pearl,silver,'#b6bfc4',steel,iron,iron,iron,iron,steel])
    part('Maroon nose and interlocking silver shell')

    # Both forward trunnions share the sloping lower castings. The aft end
    # of the left casting carries the offset vertical handhold.
    plate([(256,167),(690,174),(695,115),(662,87),(326,87),(265,106)],
          75,forest,rim=sage)
    for s in (-1,1):
        plate([(285,177),(425,177),(445,191),(445,239),(479,274),(553,274),
               (590,233),(590,187),(650,187),(684,156),(681,115),
               (654,93),(316,93),(285,120)],17,forest,s*94,rim=olive)
        plate([(302,163),(439,163),(460,184),(460,231),(486,257),(546,257),
               (574,228),(574,174),(643,174),(668,151),(663,120),
               (645,106),(323,106),(302,126)],9,olive,s*111,rim=sage)
        pin(515,216,s*111,s*126,33,iron,steel,8)
        pin(515,216,s*125,s*133,24,'#89b5be',pearl,10)
        pin(515,216,s*131,s*136,13,'#c8e3e3',silver)
        plate([(321,248),(379,248),(400,269),(400,283),(341,283),(321,263)],
              5,navy,s*98,rim=edge)
    part('Olive front shell and trunnions')

    # Undercut hood and cyan optical strip above a split silver rail.
    plate([(-35,281),(335,281),(323,343),(297,355),(-12,355),(-35,336)],
          75,iron,rim=slate)
    for s in (-1,1):
        for y in (12,102,192):
            plate([(y,308),(y+76,308),(y+76,276),(y+57,254),(y+17,254),(y,275)],
                  12,iron,s*88,rim=slate)
        plate([(-22,305),(303,305),(326,327),(326,358),(307,372),(-16,372),(-36,353),(-36,320)],
              23,silver,s*78,rim=pearl)
        plate([(-20,322),(296,322),(308,334),(298,343),(-20,343)],
              5,steel,s*102,rim=slate)
    plate([(116,351),(278,351),(278,397),(223,472),(189,483),
           (-58,483),(-87,470),(-85,441),(69,438),(116,391)],
          69,forest,rim=sage)
    plate([(-77,443),(72,442),(121,393),(124,411),(80,456),(-57,457)],
          66,iron,rim=slate)
    plate([(-63,431),(64,431),(79,449),(-60,449)],
          68,'#64bcb5',rim='#8ad8da',mat='glass',bevel=.04)
    for s in (-1,1):
        plate([(127,370),(263,370),(263,396),(216,458),(192,465),
               (127,438)],13,olive,s*69,rim=sage)
        pin(192,403,s*78,s*88,22,iron,steel,8)
    part('Overhung olive sight and twin silver guides')

    # Swept silver lock and a long contoured energy cell along each side.
    jacket([(-187,102,92),(-172,110,101),(-121,110,101),(-112,101,94)],silver,pearl)
    jacket([(-747,89,82),(-733,103,96),(-711,105,97),(-706,101,92)],navy,edge)
    for s in (-1,1):
        plate([(-710,219),(-483,219),(-452,245),(-243,245),(-168,197),(-168,142),
               (-210,115),(-402,115),(-434,140),(-695,140),(-715,166)],
              15,forest,s*94,rim=sage)
        plate([(-698,204),(-478,204),(-446,231),(-253,231),(-189,190),(-189,155),
               (-223,129),(-391,129),(-425,154),(-680,154),(-698,172)],
              9,olive,s*109,rim=sage)
        plate([(-464,188),(-432,222),(-274,222),(-240,189),(-265,151),(-431,151)],
              9,iron,s*116,rim=forest)
        plate([(-445,187),(-424,212),(-282,212),(-257,186),(-278,163),(-425,163)],
              6,'#78b96d',s*124,rim='#b3e59d',mat='glass')
        plate([(-428,188),(-417,196),(-286,196),(-275,186),(-286,178),(-417,178)],
              4,'#ceffaf',s*130,rim='#a1e98e',mat='glow_green')
        plate([(-186,317),(-117,317),(-112,282),(-65,227),(-65,139),
               (-89,119),(-150,119),(-150,198),(-186,248)],
              17,silver,s*100,rim=pearl)
        pin(-106,166,s*115,s*123,15,slate,steel,8)
    part('Silver lock and paired green energy windows')

    # The shoulder contact dips slightly at both ends of the rubber rest.
    plate([(-405,154),(-340,180),(-91,175),(-60,147),(-70,108),(-372,104)],
          77,navy,rim=edge)
    plate([(-380,118),(-79,120),(-80,84),(-100,75),(-145,90),
           (-275,90),(-341,73),(-377,81)],81,iron,rim=slate,mat='rubber',bevel=.12)
    part('Curved rubber shoulder cushion')

    # The flared exhaust folds back into a deep, shaded bore. No flat cap.
    profile = [(-745,81,iron),(-761,94,slate),(-783,94,iron),(-806,93,iron),
               (-810,100,slate),(-824,100,steel),(-828,97,iron),
               (-852,101,iron),(-859,110,slate),(-874,111,steel),
               (-878,108,iron),(-903,112,iron),(-912,121,slate),
               (-928,122,steel),(-931,119,iron),
               (-944,125,steel),(-960,120,iron),(-960,96,steel),(-948,87,slate),
               (-914,86,iron),(-870,71,black),(-788,51,black),(-747,51,black)]
    n = 20
    verts = [point(y,r,math.tau*i/n) for y,r,_ in profile for i in range(n)]
    faces, colours = [], []
    for j,(_,_,col) in enumerate(profile):
        a,b = j*n, (j+1)%len(profile)*n
        for i in range(n):
            k = (i+1)%n
            faces.append([a+i,a+k,b+k,b+i])
            colours.append(col)
    K.R.closed_solid(verts,faces,colours,'steel','none',False)
    part('Ribbed exhaust bell with recessed throat')

    # Offset the supporting handle on a load-bearing clevis. Both grips
    # have a 68 mm palm section, rolled heel, and an inset rubber cheek.
    plate([(175,176),(312,176),(344,148),(339,101),(307,76),
           (216,76),(175,103)],63,forest,x=115,rim=sage)
    plate([(194,148),(307,148),(324,130),(297,92),(213,92),(194,118)],
          10,olive,x=176,rim=sage)
    pin(255,122,180,193,21,iron,steel,8)
    plate([(205,106),(292,106),(282,58),(282,13),(305,-58),
           (324,-92),(224,-100),(225,-65),(213,-24),(216,41)],
          35,navy,x=150,rim=edge)
    plate([(212,-61),(307,-52),(332,-82),(325,-111),(236,-126),
           (217,-107)],42,blue,x=150,rim=edge)
    for s in (-1,1):
        plate([(219,68),(272,68),(271,12),(301,-61),(239,-76),(224,-23)],
              8,olive,x=150+s*34,rim=sage)
        plate([(230,39),(264,39),(264,-1),(285,-53),(245,-62),(231,-18)],
              5,forest,x=150+s*41,rim=olive,mat='rubber')
    part('Left hand rest and offset trunnion bracket')

    plate([(-85,155),(183,155),(176,90),(147,72),(71,72),(34,46),
           (-28,55),(-67,97)],64,navy,rim=edge)
    plate([(132,99),(173,103),(161,69),(124,7),(104,-7),(26,-7),
           (26,11),(95,11),(108,20),(140,75),(128,84)],16,iron,rim=slate)
    K.sweep([p(69,82),p(72,64),p(72,47),p(61,27),p(53,22)],
            [.013,.012,.011,.009,.006],iron,segments=9,hint=(1,0,0))
    plate([(-47,118),(44,87),(44,32),(31,7),(18,-36),(16,-94),
           (-73,-94),(-72,-56),(-36,33)],34,blue,rim=edge)
    for s in (-1,1):
        plate([(-24,46),(31,32),(12,-44),(9,-79),(-54,-79),(-57,-58)],
              8,forest,x=s*33,rim=olive,mat='rubber')
        plate([(1,24),(18,20),(1,-39),(-4,-58),(-26,-58)],
              6,'#80c472',x=s*40,rim='#cde79e',mat='glass')
        pin(-10,83,s*60,s*70,16,iron,steel,8)
    plate([(-71,-72),(20,-75),(25,-103),(-63,-119),(-83,-98)],
          40,iron,rim=slate)
    part('Open trigger guard and raked firing grip')
