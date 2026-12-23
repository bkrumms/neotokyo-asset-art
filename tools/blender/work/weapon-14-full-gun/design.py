# Super Shotgun (weapon/14), 1670 mm overall. Source 70x161.
# Sheet side heights along 485 px: muzzle 145..225, pod 224..335,
# angled frame 327..380, ribbed slide 362..454, hinge 461..555.
# At the same stations top-view widths are 42, 94, 67, 55 and 60 px.
# The icon loses both ends. Extend the paired steel channels to bell
# mouths and carry the small aft tang into a contoured blue-black pad.
# Keep the three wine latches, amber window in indigo housing and
# exposed brass return against a silver stepped bridge.
import json
import math

COVERS = None


def model(K, A, shell, part, w):
    # Local millimetres, in the same order as the horizontal sheet.
    # y is towards the muzzle, h is height over the trigger palm, x is left.
    def point(y, h, x=0):
        return x*.001, y*.001, -h*.001

    def plate(profile, width, color, x=0, edge=None, bevel=.30, mat='steel'):
        K.extrude([point(*v) for v in profile], width*.0005, color,
                  centre=x*.001, rim=edge, bevel=bevel, mat=mat)

    def cheeks(profile, half, width, color, edge=None, **kw):
        for side in (-1, 1):
            plate(profile, width, color, side*half, edge, **kw)

    def casing(rows, color, mat='steel'):
        corners = [(-.70,-1),(.70,-1),(1,-.64),(1,.64),(.70,1),
                   (-.70,1),(-1,.64),(-1,-.64)]
        K.solid([[point(y,h+a*r,b*t) for a,b in corners]
                 for y,h,r,t in rows], [color], mat=mat)

    def tube(y0, y1, h, radius, color, x=0, mat='steel', n=12, bevel=1.7):
        K.rod(point(y0,h,x),point(y1,h,x),radius*.001,radius*.001,
              color, mat=mat, segments=n, bevel=bevel*.001)

    def socket(h, wall, color, n=14):
        # Turn both sides of the lip and return down the bore to a recessed floor.
        K.solid([[point(y,h+r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n))
                  for i in range(n)] for y,r in wall], [color])

    steel, bright, pale = '#716f82', '#aaa9bc', '#c6c6d4'
    dark, gray, shadow = '#21212e', '#454453', '#31313d'
    wine, burg, red = '#532032', '#893549', '#b45268'
    blue, indigo, violet = '#1d2145', '#35316b', '#615aa4'
    gold, brass, yellow = '#bc8037', '#ecb966', '#f3e459'
    teal, sea = '#385865', '#6e919c'

    def pipe(path, radius, color=gold):
        K.sweep([point(*p) for p in path], radius*.001, color, segments=8,
                hint=(1,0,0))

    # Sloping bridge cuts around the slide and widens above the hinge.
    plate([(-125,67),(-134,139),(-58,165),(40,172),(86,144),
           (367,144),(461,209),(545,215),(583,165),(573,8),
           (482,0),(432,24),(428,83),(161,83),(109,62)],
          100,steel,edge=bright)
    cheeks([(-105,92),(-112,125),(-44,149),(22,153),(71,130),
            (372,130),(459,192),(515,181),(518,29),(484,11),
            (447,27),(442,98),(153,98),(103,77)],48,14,steel,bright)
    cheeks([(355,121),(460,194),(497,192),(490,170),(418,121)],
           55,7,bright,pale)
    for y in (187,254,321):
        cheeks([(y,97),(y+16,98),(y+48,132),(y+32,132)],55,6,bright,pale)
    for side in (-1,1):
        tube(63,408,149,7,gold,x=side*34)
        tube(86,109,149,10,brass,x=side*34)
        tube(354,379,149,10,brass,x=side*34)
    obj = part('Forged stepped bridge with brass returns')
    obj['gunPose'] = 'shotgun'
    obj['supportPoint'] = json.dumps([.063, .31, -.018])

    # Twin heavy bores nested in separate forged sleeves. The lips
    # flare out over a shadow line and turn back down into the bore.
    casing([(451,116,89,48),(506,119,107,54),(896,119,104,54),
            (957,119,91,49)],shadow)
    for h in (59,181):
        casing([(492,h,50,48),(530,h,58,56),(934,h,58,56),
                (961,h,50,49)],steel)
        tube(945,1226,h,46,gray,n=14)
        tube(978,1151,h,49,steel,n=14)
        tube(1142,1165,h,52,bright,n=14)
        tube(1178,1214,h,55,dark,n=14)
        socket(h, [(1195,52),(1210,59),(1279,59),(1290,51),
                   (1290,41),(1285,37),(1229,37)],steel,n=14)
        tube(1225,1232,h,38,'#141521',mat='rubber',n=14)
        tube(1219,1235,h,60,gray,n=14)
        cheeks([(997,h-13),(1116,h-13),(1145,h+13),(1024,h+13)],
               48,8,gray,bright)
    # One octagonal front collar bridges the two sleeves.
    casing([(906,120,111,54),(924,120,124,65),(968,120,124,65),
            (989,120,103,51)],gray)
    cheeks([(915,37),(941,13),(969,35),(969,202),(949,225),(917,208)],
           64,10,steel,bright)
    cheeks([(937,59),(951,70),(951,169),(937,181)],69,5,shadow,gray)
    plate([(912,234),(929,255),(951,255),(980,231)],50,dark,edge=gray)
    part('Paired flared muzzles and striped breech collar')

    # Clipped red latches in the lower housing, each with a brass
    # return loop bent around the underside.
    for y in (535,658,781):
        casing([(y,58,57,55),(y+14,58,68,68),(y+86,58,68,68),
                (y+97,58,57,55)],wine)
        cheeks([(y+5,25),(y+20,6),(y+82,6),(y+91,21),(y+91,96),
                (y+80,112),(y+12,112),(y+6,89),(y+15,62)],
               66,12,burg,red)
        cheeks([(y+19,17),(y+32,16),(y+41,48),(y+41,73),
                (y+31,98),(y+20,98),(y+30,66),(y+30,46)],
               72,6,wine,burg)
        cheeks([(y+62,16),(y+75,16),(y+83,26),(y+83,88),
                (y+75,103),(y+62,103)],72,5,red,'#d26e80')
        pipe([(y-28,15),(y-26,-9),(y-13,-22),(y+18,-22),
              (y+31,-16),(y+35,-3)],7)
    part('Three wine latches and curved brass hoops')

    # Energy window recessed into the wide two-sided indigo pod.
    casing([(488,192,53,57),(511,192,73,75),(747,192,73,75),
            (783,192,52,57)],blue)
    cheeks([(504,147),(524,128),(744,128),(763,151),(763,234),
            (742,255),(526,255),(504,233)],73,15,indigo,violet)
    cheeks([(524,172),(534,161),(728,161),(741,173),(741,226),
            (731,236),(534,236),(524,226)],80,10,blue,violet)
    cheeks([(536,178),(543,172),(722,172),(729,178),(729,220),
            (722,226),(543,226),(536,220)],85,7,yellow,'#fff991',
           mat='glow_yellow')
    casing([(526,259,10,33),(548,260,17,42),(727,260,17,42),
            (746,259,10,33)],indigo)
    for side in (-1,1):
        pipe([(757,181,side*64),(792,173,side*68),(810,176,side*68),
              (837,197,side*68),(876,197,side*68),(887,186,side*68),
              (887,108,side*68),(857,87,side*63)],8)
        tube(843,862,197,10,brass,x=side*68)
    part('Indigo pod with yellow light well and brass power feed')

    # Scalloped slide, overhanging front lip and narrow sliding rail.
    casing([(123,51,27,35),(160,45,42,47),(449,45,42,47),
            (464,43,32,41)],shadow)
    casing([(147,43,30,37),(179,32,50,48),(212,31,59,53),
            (427,31,59,53),(453,31,49,49)],wine)
    cheeks([(186,-9),(211,-24),(409,-24),(433,-5),(433,70),
            (419,83),(207,83),(186,63)],53,11,burg,red)
    for y in range(208,415,34):
        casing([(y,23,51,53),(y+6,23,58,61),(y+17,23,58,61),
                (y+22,23,51,53)],burg)
        cheeks([(y+3,-6),(y+7,-15),(y+16,-15),(y+17,41),
                (y+10,48),(y+3,44)],61,5,red,'#bd6670')
    cheeks([(188,57),(201,48),(421,48),(437,68),(426,84),(203,84)],
           59,9,wine,red)
    part('Fluted burgundy pump with rear palm stop')

    # Extend the short tang into a shouldered stock. The open, angled
    # joint at its root leaves space behind the grip.
    plate([(-354,-65),(-357,162),(-314,178),(-182,164),(-144,143),
           (-50,150),(-33,65),(-121,66),(-168,45),(-222,43),
           (-295,-56)],85,gray,edge=steel)
    cheeks([(-347,-25),(-344,136),(-317,156),(-187,149),
            (-158,125),(-98,128),(-102,78),(-174,65),(-247,65),
            (-304,-26)],42,11,steel,bright)
    cheeks([(-328,52),(-328,124),(-191,124),(-151,87),(-256,87),
            (-298,34)],48,9,gray,steel)
    cheeks([(-306,104),(-300,112),(-206,112),(-196,102),(-299,102)],
           53,6,gold,brass)
    casing([(-347,152,12,44),(-312,167,19,50),(-196,155,16,50),
            (-143,138,9,43)], teal)
    cheeks([(-322,157),(-313,179),(-202,166),(-175,149),(-211,150)],
           49,6,teal,sea)
    casing([(-380,53,102,40),(-368,53,120,53),(-342,53,120,53),
            (-328,53,106,44)],dark,mat='rubber')
    cheeks([(-372,-32),(-370,140),(-347,157),(-340,123),
            (-340,-32),(-354,-56)],52,8,teal,sea)
    casing([(-111,109,59,46),(-95,109,76,62),(65,109,76,62),
            (91,109,55,48)],shadow)
    for y in (-84,-34,16):
        casing([(y,108,73,61),(y+6,108,84,67),(y+34,108,84,67),
                (y+40,108,73,61)], burg)
    cheeks([(-95,73),(-74,52),(55,52),(79,73),(79,136),
            (58,159),(-81,159),(-95,141)],66,14,steel,bright)
    cheeks([(-82,75),(-66,64),(48,64),(69,85),(69,127),
            (50,141),(-81,141)],73,7,gray,steel)
    for side in (-1,1):
        K.rod(point(23,103,side*74),point(23,103,side*82),.027,.027,
              dark,segments=10,bevel=.003)
        K.rod(point(23,103,side*79),point(23,103,side*86),.016,.016,
              steel,segments=8,bevel=.001)
    part('Hinged rear latch, cheek rest and rubber shoulder closure')

    plate([(-76,-109),(-72,-77),(-27,-9),(-20,46),(-32,62),
           (50,70),(47,18),(30,-27),(24,-98),(-8,-124)],70,
          teal,edge=sea)
    cheeks([(-58,-84),(-32,-43),(-11,16),(-14,39),(32,40),(23,-7),
            (8,-46),(12,-84),(-11,-102)],34,10,'#2b4451',sea)
    for h in (-55,-35,-15,5):
        y=h*.41
        cheeks([(y-15,h-5),(y+16,h+4),(y+17,h+11),(y-17,h+2)],
               39,5,teal,sea)
    plate([(-89,-109),(-74,-84),(18,-83),(30,-94),(25,-121),
           (10,-133),(-66,-133)],77,dark,edge=gray,mat='rubber')
    plate([(30,-9),(120,-9),(150,19),(165,63),(138,77),
           (133,31),(111,7),(26,7)],35,gray,edge=bright,bevel=.2)
    plate([(76,62),(102,70),(94,42),(110,19),(95,21),(78,40)],
          17,bright,edge=pale)
    part('Blue pistol saddle, trigger guard and padded heel')
