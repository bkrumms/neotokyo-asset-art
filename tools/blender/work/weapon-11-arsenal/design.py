# 50 Cal Magnum. First sheet broadside points left, palm (482,265).
# Stations x24: v111..178, half-depth 22; x132: v109..181, half-depth 27;
# x280: v107..198, half-depth 30; x385: v96..250, half-depth 33;
# x470: v106..355, grip half-depth 25; x527: v153..365, grip half-depth 29.
# Narrow view has twin apertures and a long raised central slide ridge.
# Dark gunmetal dual barrel, bronze-violet faceted chamber, silver inlays.
# Closed dark heel with brass magazine cap and recessed curved grip scales.
import math

COVERS = None

def model(K, A, shell, part, w):
    s=.76/531
    dark='#252d37'
    gun='#414a5a'
    steel='#8492a2'
    light='#bac3cc'
    mauve='#625059'
    bronze='#b39a62'
    def p(u,v,x=0):
        return (x*s,(482-u)*s,(v-265)*s)
    def body(pts,d,c,b=4,mat='steel',rim=None):
        A.panel(p,pts,c,'',d,2*d,b*s,mat,rim)
    def plates(pts,x,d,c,b=2,mat='steel',rim=None):
        for side in (-1,1):
            A.panel(lambda u,v,t:p(u,v,side*t),pts,c,'',x,d,b*s,mat,rim)

    # Upper and lower barrel housings are separate deep castings with a
    # dark seam and reinforced rear spine.
    body([(28,113),(135,112),(160,104),(319,103),(342,112),(450,106),
          (487,108),(526,151),(529,166),(512,176),(470,183),(434,197),
          (280,198),(267,182),(133,182),(27,175),(24,168),(24,123)],
         25,dark,5,rim='#616d78')
    body([(31,111),(147,111),(149,118),(134,140),(31,140),(26,135),(26,116)],
         28,gun,4,rim=steel)
    body([(28,143),(124,143),(135,158),(135,175),(29,175),(24,172),(24,148)],
         27,'#333b45',4,rim='#67737e')
    body([(141,108),(162,102),(328,102),(328,114),(167,114),(156,120),(133,120)],
         23,gun,3,rim=steel)
    plates([(140,139),(171,119),(325,119),(334,129),(182,130),(163,144)],
           29,11,gun,2,rim=steel)
    body([(132,106),(147,103),(162,94),(190,94),(195,106),(169,110),(130,110)],
         15,dark,3,rim=steel)
    for v,r in [(126,12),(160,11)]:
        # Closed annulus follows the barrel bore into a recessed dark floor.
        def ring(u,radius):
            return [p(u,v+radius*math.sin(i*math.tau/20),radius*math.cos(i*math.tau/20))
                    for i in range(20)]
        K.solid([ring(29,r+4),ring(24,r+3),ring(24,r),ring(30,r-1),
                 ring(38,r-1),ring(29,r+4)],[gun],caps=False)
        K.rod(p(36,v),p(35,v),(r-1)*s,(r-1)*s,'#141b23',mat='rubber',bevel=0,segments=20)
    part('Double bore, long machined barrel and top sight')

    # Bright inlays in the cast lower rail and dark frame extending rearward.
    plates([(124,146),(260,146),(283,163),(270,183),(135,183),(125,173)],
           34,15,gun,4,rim=steel)
    plates([(133,150),(258,150),(274,163),(262,172),(151,172),(130,158)],
           38,9,steel,3,rim=light)
    plates([(137,152),(255,152),(267,161),(254,166),(154,166)],
           40,5,'#b3bec7',2,rim='#e0e3e8')
    plates([(273,165),(386,165),(398,153),(414,162),(399,194),(285,197)],
           34,13,gun,3,rim=steel)
    plates([(289,173),(380,173),(391,163),(398,170),(386,186),(290,188)],
           37,8,dark,2,rim=steel)
    part('Silver chamfered insert and reinforced lower frame')

    # Sculpted dark plum chamber with the two linked inset capsules wrapping
    # across the top and returning to the sides.
    body([(322,109),(333,96),(385,96),(400,104),(419,98),(437,109),
          (451,123),(443,137),(432,144),(333,144),(322,134)],
         31,'#463840',5,rim='#8f7c87')
    plates([(335,100),(385,100),(399,108),(390,117),(336,117),(331,112)],
           36,12,mauve,3,rim='#a18a94')
    plates([(335,120),(390,120),(402,128),(390,139),(335,139),(330,134)],
           37,13,mauve,3,rim='#9f8992')
    plates([(400,109),(410,101),(428,102),(443,116),(433,124),(411,123)],
           37,11,'#6d5962',3,rim='#a38c95')
    plates([(405,130),(414,123),(435,124),(443,133),(429,140),(414,141)],
           37,11,'#55434d',3,rim='#8f7a85')
    body([(454,108),(480,108),(497,126),(464,126)],28,bronze,3,'gold','#e0cc98')
    plates([(447,137),(464,126),(497,128),(525,151),(525,163),(487,166),
            (466,153),(449,165),(431,153)],34,13,gun,3,rim=steel)
    plates([(437,159),(449,171),(473,151),(483,157),(495,171),(485,179),
            (474,165),(449,190),(424,180),(407,164),(407,156)],
           36,13,dark,3,rim=steel)
    part('Faceted violet chamber, brass saddle and nested rear plates')

    # A continuous curved rubber skeleton, fitted grip scales and full guard.
    body([(443,170),(475,167),(491,178),(492,197),(485,214),(493,228),
          (517,254),(537,285),(554,323),(552,347),(497,367),(469,351),
          (460,334),(462,312),(451,288),(435,267),(429,248),(430,228),
          (440,211),(429,195)],25,dark,6,'rubber','#67747e')
    plates([(446,194),(469,184),(482,188),(477,208),(484,231),(500,252),
            (516,281),(489,297),(466,301),(454,281),(442,258),(446,238),
            (450,218),(442,205)],31,10,mauve,4,rim='#897880')
    for i in range(3):
        u,v=459+i*5,261+i*12
        plates([(u-12,v+4),(u+10,v-8),(u+14,v-3),(u-8,v+9)],34,7,'#302b32',2,rim='#6e5e67')
    body([(462,317),(485,310),(498,310),(526,295),(538,295),(554,324),
          (548,346),(495,364),(468,351),(461,336)],29,gun,5,'rubber',steel)
    plates([(469,323),(490,315),(502,315),(528,301),(537,303),(548,326),
            (541,343),(494,359),(473,346)],32,8,dark,3,rim='#667687')
    body([(468,349),(497,360),(549,341),(551,351),(545,359),(491,371),
          (478,364)],28,bronze,3,'gold','#e0c794')
    body([(310,193),(326,194),(345,242),(396,245),(421,231),(427,198),
          (441,197),(435,239),(403,257),(343,254),(331,245)],
         18,dark,3,rim=steel)
    body([(383,198),(397,198),(400,215),(397,229),(389,240),(379,243),
          (385,232),(389,221),(388,211)],11,'#626b76',2,rim=steel)
    part('Recessed palm scales, brass heel and hollow trigger guard')
