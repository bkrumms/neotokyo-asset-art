# Plasma Rifle (weapon/10), 1850 mm from pad to upper emitter.
# Source 73x266. Sheet broadside is 435x175, top view 534x62.
# Broadside x=15..103 twin bores (height 89), 118..210 copper sleeve
# (43), 262..317 raked grip (110), 357..426 removable cell (79).
# Top view half-widths / overall length: .047 at the muzzle, .058 at
# the sleeve and .039 at the closed shoulder. The cropped forward half
# continues as a violet double shroud with a smaller lower projector.
# Keep the teal zigzag, luminous dorsal crystal and copper finger flutes.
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

    def socket(h, wall, color, n=16):
        # Turn both sides of the lip and return down the bore to a recessed floor.
        K.solid([[point(y,h+r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n))
                  for i in range(n)] for y,r in wall], [color])

    violet, violet_edge = '#494665', '#777692'
    purple, dark = '#2c293f', '#1c202b'
    jade, jade_edge, jade_dark = '#619890', '#96bdb3', '#365c5d'
    copper, copper_edge, oxide = '#984c31', '#c27d58', '#512c26'
    steel, gray = '#51616a', '#2c3741'
    cyan = '#48dae1'

    # The angled front shoulder blends into the fore-end. A V-shaped
    # notch at the back of the action carries the removable crystal.
    plate([(-356,106),(-339,169),(-220,190),(-182,185),(-105,136),
           (-41,136),(24,192),(504,192),(602,152),(600,62),(544,30),
           (159,28),(119,57),(-75,57),(-130,24),(-214,72),(-305,-4),
           (-344,-36)], 92, jade, edge=jade_edge)
    cheeks([(-336,99),(-325,152),(-220,171),(-176,164),(-105,119),
            (-42,119),(34,175),(394,175),(546,123),(547,47),
            (186,46),(119,70),(-74,70),(-129,40),(-211,86),(-308,11)],
           45, 10, jade, jade_edge)
    cheeks([(-205,82),(-128,38),(-78,66),(114,66),(123,58),(-69,55),
            (-130,21),(-211,67)], 43, 11, jade_dark, jade)
    obj = part('Teal receiver and angular shoulder frame')
    obj['gunPose'] = 'rifle'
    obj['supportPoint'] = json.dumps([.066, .315, -.022])

    # Two separate projectors with a stepped, vented gap ahead of the
    # handguard. The lower one is shorter and has a smaller diameter.
    casing([(22,117,12,37),(135,142,58,56),(926,142,58,56),
            (977,142,53,52),(1001,142,43,45)], violet)
    casing([(510,51,36,43),(548,51,42,47),(927,51,42,47),
            (976,51,37,42),(1000,51,29,34)], purple)
    for h, r, end in [(142,39,1465),(51,30,1426)]:
        tube(951,end-49,h,r-7,gray,n=16)
        for y, length in [(974,49),(1262,13),(end-103,38)]:
            tube(y,y+length,h,r,violet_edge if length<20 else purple,n=16)
        socket(h, [(end-71,r-4),(end-61,r+4),(end-8,r+4),(end,r-3),
                   (end,r-10),(end-4,r-14),(end-46,r-14)], violet)
        tube(end-50,end-44,h,r-13,dark,mat='rubber',n=16)
        tube(end-46,end-42,h,r-18,cyan,mat='glow_blue',n=16,bevel=.6)
        tube(end-45,end-40,h,r-21,dark,n=16,bevel=.5)
    casing([(1013,143,46,47),(1045,143,53,53),(1241,143,53,53),
            (1260,143,46,48)], violet)
    casing([(1020,51,32,36),(1044,51,38,40),(1210,51,38,40),
            (1240,51,34,36)], violet)
    cheeks([(25,100),(135,187),(927,187),(964,159),(964,119),
            (938,99)],54,10,violet,violet_edge)
    cheeks([(86,144),(142,183),(923,183),(940,164),(142,164)],
           59,5,violet_edge,'#9693ad')
    cheeks([(164,110),(183,120),(930,120),(919,110)],59,5,purple,violet)
    cheeks([(559,27),(549,73),(930,73),(960,50),(942,27)],
           46,9,violet,violet_edge)
    cheeks([(575,61),(584,68),(925,68),(939,61)],50,5,violet_edge)
    cheeks([(1034,129),(1077,172),(1238,172),(1238,133),(1212,115),
            (1050,115)],51,9,violet,violet_edge)
    for y in (1072,1113,1154,1195):
        cheeks([(y,127),(y+15,127),(y+39,160),(y+24,160)],
               55,5,purple,violet)
    # A recessed stripe between two long bevels reads from above, too.
    casing([(119,194,5,14),(165,196,9,27),(868,196,9,27),
            (928,194,5,17)], purple)
    casing([(146,202,3,10),(174,205,4,15),(865,205,4,15),
            (907,202,3,10)], violet_edge)
    casing([(1048,191,6,17),(1075,194,8,24),(1218,194,8,24),
            (1238,192,6,17)], purple)
    # Spine bridges both barrels at the junction, with a narrow cyan slit.
    casing([(934,99,77,49),(959,99,85,59),(993,99,85,59),
            (1005,99,75,50)], jade_dark)
    cheeks([(949,125),(956,157),(989,157),(995,117),(992,52),(954,52)],
           58,8,jade,jade_edge)
    cheeks([(964,72),(976,72),(976,126),(964,138)],62,5,cyan,mat='glow_blue')
    part('Twin jacketed projectors and recessed emitter rings')

    # The copper handguard wraps the rounded core and flares at each
    # stop. Recessed lanes separate the ribs above and below the band.
    casing([(136,47,37,46),(167,44,62,55),(480,44,62,55),
            (517,53,48,49)], jade_dark)
    casing([(176,39,53,53),(202,39,62,59),(447,39,62,59),
            (472,39,53,53)], oxide)
    for y in range(201,439,32):
        casing([(y,39,61,58),(y+5,39,66,64),(y+21,39,66,64),
                (y+26,39,61,58)], copper)
    cheeks([(180,22),(194,14),(450,14),(465,24),(465,52),
            (445,63),(199,63),(180,53)],62,12,copper,copper_edge)
    cheeks([(197,22),(446,22),(455,30),(205,30)],68,4,oxide,copper)
    part('Fluted copper handguard and flared end stops')

    plate([(-193,173),(-144,207),(-28,207),(13,174),(-41,130),(-107,130)],
          80,dark,edge=steel)
    plate([(-154,155),(-142,199),(-122,207),(-45,207),(-34,197),
           (-34,157),(-49,149),(-128,149)],84,jade_dark,edge=jade_edge)
    cheeks([(-137,163),(-129,201),(-49,201),(-46,165),(-52,158),(-129,158)],
           42,10,cyan,'#affaf5',mat='glow_blue')
    plate([(-135,196),(-131,209),(-50,209),(-44,196)],73,cyan,mat='glow_blue')
    part('Faceted cyan dorsal crystal and recessed mount')

    # Removable cell is seated in the lower diagonal of the stock.
    plate([(-318,27),(-283,78),(-259,84),(-140,-14),(-141,-57),
           (-239,-92),(-268,-83)],110,gray,edge=steel)
    cheeks([(-295,33),(-268,71),(-162,-16),(-169,-47),(-246,-76)],
           55,12,steel,'#809195')
    cheeks([(-280,47),(-266,73),(-161,-12),(-177,-37),(-219,-21)],
           61,10,violet,violet_edge)
    cheeks([(-280,-18),(-259,-42),(-161,-51),(-158,-61),(-246,-80)],
           54,9,dark,steel)
    # A continuous wrap turns down onto a tall, closed rubber heel.
    plate([(-374,-48),(-376,136),(-363,165),(-218,194),(-184,189),
           (-219,144),(-315,121),(-319,-12),(-343,-55)],96,violet,
          edge=violet_edge)
    casing([(-385,57,93,43),(-377,57,109,50),(-353,57,110,50),
            (-342,57,101,46)],purple,mat='rubber')
    cheeks([(-378,140),(-355,147),(-352,18),(-361,-27),(-377,-33)],
           49,7,violet,violet_edge)
    part('Angled cell, wrapped violet comb and shoulder pad')

    # The diagonal grip passes through the trigger palm, leaving actual
    # open space both in front of the trigger and beneath the receiver.
    plate([(-63,-100),(-61,-67),(-14,35),(-15,74),(69,71),(65,38),
           (28,-14),(17,-47),(26,-92),(-14,-112)],69,gray,edge=steel)
    cheeks([(-41,-77),(-36,-40),(0,32),(10,47),(50,46),(20,-15),
            (8,-55),(11,-73)],33,10,violet,violet_edge)
    for h in (-45,-21,3):
        y=h*.46
        cheeks([(y-16,h),(y+9,h+9),(y+16,h+1),(y-15,h-10)],38,5,
               purple,violet)
    plate([(-77,-102),(-59,-69),(14,-65),(29,-81),(27,-113),
           (11,-126),(-52,-126)],78,dark,edge=gray,mat='rubber')
    plate([(37,-5),(122,-5),(146,24),(153,56),(131,60),(124,27),
           (111,10),(30,10)],36,gray,edge=steel,bevel=.18)
    plate([(72,63),(90,61),(88,41),(99,20),(87,22),(75,38)],
          18,steel,edge='#91a2ab')
    part('Raked trigger saddle, finger guard and heel')
