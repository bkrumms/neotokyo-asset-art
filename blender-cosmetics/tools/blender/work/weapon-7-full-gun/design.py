# Rifle (weapon/7), 1540 mm overall from heel to muzzle.
# Sheet broadside 598x219 px, end view 65x199 px. At x=57..184 the
# jacket is 85 px tall and 46 wide, at 227..307 the sight and forward
# box reach 219x65. The grip at 397 returns to the stock at 535, with
# a 95x43 stepped heel. Continue the cropped jacket into a fluted barrel.
# Preserve the slate casting and purple channel, gold and red lozenges,
# white forward box and open silver diagonal stock brace.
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

    blue, rim, deep = '#405562', '#748892', '#263942'
    dark, purple, plum = '#19232e', '#4d465e', '#2c293e'
    silver, light, lead = '#a7aea6', '#d6d9ca', '#6d7978'
    gold, brass = '#c4a156', '#f6d185'
    red, red_edge = '#b44936', '#f4815a'

    # Continuous clipped receiver. Shoulder is shallower than the breech.
    casing([(-350,96,84,46),(-288,101,83,45),(-227,102,71,42),
            (-179,107,59,40),(6,111,59,40),(78,119,68,47),
            (382,119,68,47),(428,115,70,50),(739,115,70,50),
            (791,115,61,43)], deep)
    cheeks([(-349,42),(-343,164),(-305,179),(-257,178),(-224,163),
            (10,163),(40,181),(390,181),(429,167),(444,135),
            (455,93),(434,72),(406,62),(142,62),(120,46),(37,46),
            (9,63),(-178,63),(-205,38),(-237,38),(-272,9),(-322,8)],
           44,13,blue,rim)
    # Continuous violet inlay behind the notched lower casting.
    cheeks([(-338,113),(-306,147),(17,147),(45,166),(394,166),
            (414,146),(409,115),(362,115),(322,81),(47,81),
            (17,99),(-308,99)],50,10,purple,plum)
    cheeks([(-346,111),(-319,118),(-305,98),(-263,98),(-248,118),
            (-218,118),(-204,98),(-151,98),(-136,118),(-106,118),
            (-91,98),(-43,98),(-28,118),(4,118),(31,94),(143,94),
            (123,62),(25,62),(3,76),(-185,76),(-204,46),(-240,46),
            (-276,13),(-318,11),(-346,36)],53,11,blue,rim)
    cheeks([(-335,130),(-308,172),(7,172),(36,190),(380,190),
            (411,170),(443,170),(443,135),(386,135),(359,157),
            (56,157),(31,130)],54,12,blue,rim)
    obj = part('Notched receiver casting with violet inlay')
    obj['gunPose'] = 'rifle'
    obj['supportPoint'] = json.dumps([.062, .315, .005])

    # Violet barrel is visible in the gap between the armored lower
    # rail and the scalloped heat shield. An inset bore closes the tip.
    tube(710,1103,118,31,purple,n=16)
    tube(796,847,118,39,plum,n=16)
    tube(858,1012,118,36,deep,n=16)
    for y in (873,989):
        tube(y,y+15,118,39,rim,n=16)
    for h in (103,133):
        cheeks([(883,h-4),(894,h+5),(985,h+5),(973,h-4)],
               32,8,blue,rim)
    tube(1050,1093,118,43,dark,n=16)
    tube(1061,1074,118,45,purple,n=16)
    socket(118,[(1084,38),(1098,44),(1146,44),(1160,36),
                (1160,26),(1155,22),(1103,22)],purple,n=16)
    tube(1099,1106,118,24,'#0e1119',mat='rubber',n=16)
    tube(1102,1113,118,46,plum,n=16)
    casing([(743,116,78,52),(763,116,95,57),(801,116,95,57),
            (825,116,62,42)],blue)
    cheeks([(752,71),(770,40),(797,45),(807,145),(793,191),
            (757,184)],55,9,deep,rim)
    cheeks([(398,111),(422,138),(750,138),(769,123),(749,107),
            (466,107),(441,91)],50,11,purple,plum)
    cheeks([(425,61),(436,97),(468,110),(745,110),(763,89),
            (761,53),(732,28),(476,28)],50,13,blue,rim)
    cheeks([(461,60),(479,87),(722,87),(744,72),(728,47),(478,47)],
           56,9,deep,dark)
    cheeks([(477,62),(491,79),(719,79),(729,69),(713,58)],
           60,6,rim,'#94a7ae')
    part('Fluted barrel, inset muzzle, octagonal collar and lower rail')

    # Spaced saddle ribs taper toward the long central channel.
    casing([(399,164,20,42),(430,164,30,54),(752,164,30,54),
            (780,164,24,50)], dark)
    cheeks([(406,140),(437,160),(744,160),(769,143),(757,134),
            (445,134),(430,120)],54,10,blue,rim)
    for y in range(421,749,48):
        casing([(y,178,22,56),(y+5,178,30,59),(y+26,178,30,59),
                (y+31,178,22,56)],blue)
        cheeks([(y+6,169),(y+12,164),(y+23,164),(y+23,197),
                (y+6,197)],59,4,rim)
    part('Scalloped heat shield and transverse saddle ribs')

    # Rear window slants into a silver sight with a dark foot.
    plate([(144,178),(154,205),(346,205),(370,179)],
          110,deep,edge=rim)
    plate([(181,195),(213,250),(309,250),(342,212),(335,196)],
          97,silver,edge=light)
    plate([(164,198),(207,247),(219,248),(194,195)],90,'#277c81',
          edge='#5abac2',mat='glass')
    cheeks([(202,206),(223,242),(300,242),(329,211),(303,206)],
           48,9,silver,light)
    for start,end,col,edge in [(28,193,red,red_edge),(225,363,gold,brass)]:
        def inset(m):
            return [(start+m,134),(start+24+m,104+m),(end-19-m,104+m),
                    (end-m,130),(end-26-m,167-m),(start+25+m,167-m)]
        cheeks(inset(0),57,14,dark,rim)
        cheeks(inset(6),64,9,col,edge,bevel=.55)
    part('Two inset indicators and sloped silver sight')

    # The slanting silver forward handhold returns up the red magazine
    # catch and seats in a graphite shoe below the receiver.
    plate([(144,63),(156,0),(204,-8),(231,11),(368,11),(383,61),
           (367,84),(186,94)],99,deep,edge=rim)
    plate([(246,51),(252,-16),(336,-58),(434,-29),(421,26),
           (387,74)],93,'#772e29',edge=red)
    for y,h in ((361,14),(372,35),(384,56)):
        cheeks([(y-20,h-8),(y+42,h-8),(y+49,h+7),(y-17,h+7)],
               47,12,red,red_edge)
    plate([(181,46),(264,-123),(347,-124),(441,-64),(446,-41),
           (406,0),(322,9),(272,57)],112,silver,edge=light)
    cheeks([(198,38),(274,-106),(336,-108),(429,-48),(400,-11),
            (316,-4),(262,45)],55,13,silver,light)
    plate([(252,-100),(262,-130),(345,-130),(445,-66),(447,-44),
           (337,-102)],115,lead,edge=silver,bevel=.10)
    cheeks([(160,42),(184,11),(368,61),(397,89),(379,99),(200,63)],
           57,14,blue,rim)
    cheeks([(183,42),(198,31),(365,73),(378,87),(344,81)],
           63,8,rim,'#a6b6be')
    part('Angled forward handhold, red catch and armored shoe')

    # The brace wraps the grip heel while leaving the triangular
    # opening of the sheet. A second open loop surrounds the trigger.
    plate([(-83,-80),(-49,-28),(2,62),(44,73),(64,47),(5,-28),
           (-12,-75)],67,dark,edge=blue)
    cheeks([(-55,-68),(-20,-19),(16,45),(48,42),(4,-20),(-22,-61)],
           32,11,silver,light)
    for h in (-37,-20,-3,14):
        y=h*.65
        cheeks([(y-9,h-6),(y+6,h+4),(y+20,h+4),(y+14,h-5)],
               37,5,deep,rim)
    plate([(25,-6),(120,-6),(154,28),(162,64),(137,72),
           (132,37),(110,11),(26,11)],34,deep,edge=rim,bevel=.2)
    plate([(64,62),(85,68),(82,39),(99,20),(85,22),(67,36)],
          18,rim,edge=silver)
    plate([(-275,53),(-210,54),(-202,8),(16,-70),(22,-103),
           (1,-126),(-266,-25)],87,lead,edge=light)
    cheeks([(-258,35),(-225,42),(-213,-1),(1,-79),(8,-103),
            (-15,-104),(-249,-17)],43,11,silver,light)
    cheeks([(-237,-14),(-218,-18),(-9,-97),(-5,-108),(-214,-30)],
           48,6,lead,silver)
    part('Open triangular grip brace and trigger loop')

    # A thick contoured pad and an ivory cheek rest cap both ends of
    # the rear casting and overlap the silver diagonal.
    casing([(-365,83,66,43),(-336,83,87,48),(-273,83,93,47),
            (-252,83,69,42)],deep)
    casing([(-380,83,73,40),(-370,83,89,50),(-354,83,96,52),
            (-338,83,82,48)],dark,mat='rubber')
    cheeks([(-371,16),(-355,12),(-350,153),(-355,166),(-371,149)],
           50,7,blue,rim)
    plate([(-365,145),(-354,189),(-236,189),(-185,168),
           (-209,145),(-277,145),(-294,132),(-351,132)],111,silver,
          edge=light)
    cheeks([(-353,147),(-345,181),(-238,181),(-204,168),
            (-223,153),(-278,153),(-298,142)],56,12,silver,light)
    part('Closed rubber butt pad and silver cheek rest')
