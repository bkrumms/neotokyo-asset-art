# Pistol. First horizontal broadside points left, palm (535,233).
# Stations x65: v64..149, half-depth 28; x125: v53..160, half-depth 35;
# x230: v54..235, half-depth 42; x365: v54..210, half-depth 38;
# x505: v54..268, grip half-depth 26; x579: v80..334, grip half-depth 30.
# Narrow elevation confirms a tapered grip heel and wide receiver side packs.
# Three signature features: brass slide insert, green underbarrel battery,
# and blue-gray rails with paired diagonal cooling slots.
import math

COVERS = None

def model(K, A, shell, part, w):
    s=.69 / 557
    dark='#243339'
    blue='#42606a'
    blue2='#335064'
    edge='#87a1a8'
    brass='#c6a35c'
    steel='#b2c0bc'
    def p(u,v,x=0):
        return (x*s,(535-u)*s,(v-233)*s)
    def body(pts,d,c,b=4,mat='steel',rim=None):
        A.panel(p,pts,c,'',d,2*d,b*s,mat,rim)
    def plates(pts,x,d,c,b=2,mat='steel',rim=None):
        for side in (-1,1):
            A.panel(lambda u,v,t:p(u,v,side*t),pts,c,'',x,d,b*s,mat,rim)
    # Solid dark frame and actual muzzle shroud, then the blue slide armor.
    body([(81,56),(487,55),(519,77),(547,64),(578,79),(584,117),(569,138),
          (545,146),(503,148),(470,148),(452,156),(135,156),(126,160),
          (82,160),(73,151),(73,72)],29,dark,5,rim=edge)
    body([(82,56),(117,53),(470,52),
          (488,55),(515,69),(546,68),(579,85),(579,109),(564,111),
          (539,111),(520,111),(82,111)],31,blue,4,rim=edge)
    # Distinct clipped plates repeat the upper/back cuts of the sheet.
    plates([(84,61),(126,61),(148,100),(160,100),(142,59),(166,60),
            (186,100),(204,100),(184,60),(220,60),(240,84),(364,84),
            (380,64),(393,63),(393,85),(496,85),(512,105),(84,105)],
           37,13,blue,3,rim=edge)
    plates([(402,60),(485,60),(523,100),(516,107),(489,93),(412,93),
            (401,83)],39,11,blue,3,rim=edge)
    plates([(528,65),(550,58),(578,78),(579,105),(560,107),(545,96)],
           35,10,'#32545d',3,rim=edge)
    for start in (122,170):
        plates([(start,55),(start+21,55),(start+42,94),(start+30,100)],
               39,8,dark,2,rim='#536e80')
        plates([(start+5,58),(start+16,58),(start+34,93),(start+29,94)],
               41,4,blue2,1,rim='#628198')
    body([(90,53),(100,36),(117,36),(130,53)],22,dark,3,rim=edge)
    body([(400,55),(412,39),(486,39),(502,55)],24,dark,3,rim=edge)
    # Fully recessed circular muzzle opening, with an annular steel wall.
    def ring(u,r):
        return [p(u,97+r*math.cos(i*math.tau/24),r*math.sin(i*math.tau/24))
                for i in range(24)]
    K.solid([ring(81,23),ring(64,23),ring(59,19),ring(59,12),
             ring(65,10),ring(84,10),ring(81,23)],[blue],caps=False)
    K.rod(p(85,97),p(84,97),11*s,11*s,'#162025',mat='rubber',segments=20,bevel=0)
    part('Faceted receiver, diagonal vents, sights and recessed muzzle')

    # Brass top insert with a true raised return over the top of the slide.
    body([(229,49),(365,49),(369,70),(359,81),(301,81),(295,85),
          (243,84),(227,69)],33,brass,3,'gold','#efd08a')
    plates([(232,58),(363,58),(364,69),(356,76),(298,76),(293,81),
            (245,80)],38,9,brass,3,'gold','#eed187')
    plates([(83,111),(355,111),(376,127),(509,127),(521,142),(499,148),
            (368,148),(350,136),(143,136),(126,145),(83,145)],
           37,10,blue2,3,rim='#68879a')
    plates([(139,127),(230,126),(244,140),(259,127),(330,127),(349,142),
            (140,144)],40,7,dark,2,rim=edge)
    plates([(154,147),(338,147),(349,159),(326,166),(162,166)],39,7,blue,3,rim=edge)
    part('Brass slide insert and interlocking blue rail')

    # The substantial angular battery hangs below and locks into the frame.
    body([(139,147),(340,147),(361,153),(361,198),(329,233),(214,235),
          (138,198)],35,dark,5,rim=edge)
    plates([(143,155),(161,146),(339,146),(351,157),(349,193),(323,226),
            (214,228),(143,192)],42,15,'#32535d',4,rim=edge)
    plates([(204,166),(340,166),(310,207),(265,207),(250,223),(216,222),
            (208,205)],47,10,blue,3,rim=edge)
    plates([(217,173),(286,173),(261,198),(217,198)],49,4,blue,2,rim='#72939b')
    plates([(150,151),(205,172),(205,225),(194,231),(143,198),(141,165)],
           48,13,dark,4,rim=edge)
    plates([(151,161),(195,180),(195,217),(151,191)],52,8,'#365634',2,rim='#96b875')
    plates([(155,165),(191,182),(191,211),(155,190)],53,4,'#5d9250',2,'glass','#8dc36d')
    part('Layered underbarrel cell with inset green indicator')

    # Hand-fitted swept grip with a contoured heel. Rounded section behind
    # side scales remains dark and tactile across both narrow faces.
    body([(467,143),(522,139),(535,151),(523,170),(542,193),(574,222),
          (597,260),(615,299),(608,315),(576,336),(514,335),(492,314),
          (489,286),(499,269),(496,252),(471,215),(454,198),(451,182)],
         29,dark,7,'rubber',edge)
    plates([(487,173),(512,174),(536,197),(556,226),(573,252),(564,269),
            (543,276),(518,271),(512,251),(494,220),(477,196)],
           34,12,blue2,4,rim='#7999b0')
    plates([(487,181),(508,183),(526,203),(547,231),(560,251),(553,261),
            (542,265),(525,261),(517,237),(495,204)],36,6,'#425e73',3,rim='#65849a')
    for i in range(4):
        u,v=521+i*4,219+i*10
        plates([(u-12,v-3),(u+8,v-3),(u+12,v+3),(u-9,v+3)],
               39,6,dark,2,rim='#617e92')
    body([(494,284),(527,284),(548,291),(600,283),(612,291),(615,306),
          (577,336),(514,336),(489,312)],34,dark,5,'rubber',edge)
    plates([(502,294),(528,294),(548,300),(598,293),(605,306),(575,328),
            (516,328),(499,310)],36,8,blue,3,rim=edge)
    body([(365,144),(379,144),(379,190),(399,200),(432,200),(455,181),
          (450,153),(461,147),(470,186),(437,214),(394,214),(363,197)],
         20,dark,3,rim=edge)
    body([(420,147),(433,146),(441,165),(438,182),(424,195),(412,197),
          (418,187),(424,175),(424,163)],12,'#4b565d',2,rim='#7b9095')
    part('Hollow trigger guard, hooked trigger and beveled sculpted grip')
