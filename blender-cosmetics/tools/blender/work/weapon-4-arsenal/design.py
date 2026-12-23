# Taser. Broadside sheet points muzzle right, with the palm at (151,270).
# Station x100: v160..380, half-depth 32 at grip; x190: v74..335, half-depth
# 35 at palm; x280: v78..269, half-depth 48 at slide; x400: v77..230,
# half-depth 53; x510: v83..230, half-depth 56; x566: v90..202, half-depth
# 31 at electrodes. Top view gives the clipped receiver and capped heel.
# Characteristic gold casing, diagonal warning stripes and purple dial.
import math

COVERS = None

def model(K, A, shell, part, w):
    s = .69 / 565
    dark = '#202b31'
    blue = '#35464c'
    edge = '#73838a'
    gold = '#c6a14f'
    pale = '#edcf84'
    purple = '#786382'
    def p(u,v,x=0):
        return (x*s,(u-151)*s,(v-270)*s)
    def body(pts,d,c,b=4,mat='steel',rim=None):
        A.panel(p,pts,c,'',d,2*d,b*s,mat,rim)
    def plates(pts,x,d,c,b=2,mat='steel',rim=None):
        for side in (-1,1):
            A.panel(lambda u,v,t:p(u,v,side*t),pts,c,'',x,d,b*s,mat,rim)
    def stripe_field(poly,x):
        # Slice real amber inlay bands to the blue panel perimeter.
        for start in range(65,490,57):
            clipped=poly[:]
            for threshold,sign in ((start,1),(start+25,-1)):
                result=[]
                for i,q in enumerate(clipped):
                    a=clipped[i-1]
                    fa=sign*(a[0]-.62*a[1]-threshold)
                    fq=sign*(q[0]-.62*q[1]-threshold)
                    if (fa>=0)!=(fq>=0):
                        f=fa/(fa-fq)
                        result.append((a[0]+f*(q[0]-a[0]),a[1]+f*(q[1]-a[1])))
                    if fq>=0: result.append(q)
                clipped=result
                if not clipped: break
            if len(clipped)>2:
                plates(clipped,x,2.6,gold,.5,'gold',pale)
    # A dark, thick slide with a machined top, mirrored angular armor.
    body([(94,158),(135,158),(144,117),(178,81),(216,72),(242,78),
          (264,93),(281,77),(473,77),(493,100),(508,145),(489,230),
          (314,232),(286,202),(192,202),(94,179)],40,dark,6,rim=edge)
    body([(160,82),(180,74),(216,74),(222,91),(256,96),(276,78),
          (473,78),(480,96),(480,218),(320,218),(272,174),(145,171)],
         45,blue,5,rim=edge)
    plates([(247,118),(274,93),(476,93),(480,194),(314,194),
            (286,171),(269,152),(245,144)],48,11,blue,3,rim=edge)
    plates([(286,171),(312,194),(475,195),(475,228),(315,228),(285,201)],
           43,7,'#29383f',3,rim='#53656c')
    plates([(147,115),(171,82),(205,78),(182,115)],48,9,gold,3,'gold',pale)
    part('Angular charcoal receiver and faceted slide')

    # Two inset, framed warning stripe panels follow the slide silhouette.
    for poly in [[(106,116),(247,116),(279,167),(127,167)],
                 [(307,135),(338,111),(451,112),(465,160),(444,171),(338,171)]]:
        plates(poly,53,19,'#151f25',3,rim=edge)
        inset=A.shrink(poly,.90)
        plates(inset,57,7,blue,2,rim=edge)
        stripe_field(inset,59)
    for side in (-1,1):
        K.rod(p(466,143,side*47),p(466,143,side*61),24*s,23*s,'#342b3f',
              segments=8,bevel=.002,edge=purple)
        K.rod(p(466,143,side*60),p(466,143,side*69),18*s,17*s,purple,
              segments=8,bevel=.002,edge='#b39ebb')
        K.rod(p(466,143,side*68),p(466,143,side*70),12*s,12*s,'#534358',
              segments=8,bevel=.001)
    part('Inset yellow warning plates and purple selector dial')

    # Front gold housing gives the broad head its octagonal top-view depth.
    body([(480,82),(525,82),(544,99),(564,132),(564,153),(537,202),
          (524,228),(480,228)],48,gold,5,'gold',pale)
    plates([(484,88),(522,88),(558,133),(558,151),(532,195),(484,195)],
           53,9,gold,4,'gold',pale)
    body([(481,201),(536,201),(524,228),(481,228)],51,'#98763d',3,'gold',pale)
    for v in (107,190):
        K.rod(p(530,v),p(572,v),15*s,13*s,dark,segments=8,bevel=.002,edge=edge)
        K.rod(p(567,v),p(579,v),8*s,6*s,blue,segments=12,bevel=.001,edge=edge)
    arc=[(577,107),(590,95),(602,116),(595,132),(619,147),
         (603,164),(600,185),(579,190)]
    K.sweep([p(u,v,0) for u,v in arc],2.4*s,'#75eaff',mat='glow_blue',segments=6)
    K.sweep([p(u,v,5) for u,v in [(577,107),(586,127),(580,143),(592,156),
                                  (585,172),(579,190)]],1.5*s,
            '#a0f6ff',mat='glow_blue',segments=6)
    part('Gold insulated nose, electrode pairs and crackling bridge')

    # Contoured grip with rubber front, gold outer scales and polygon heel.
    body([(101,170),(182,174),(210,195),(194,233),(167,273),(157,319),
          (174,348),(158,378),(138,385),(80,385),(57,360),(57,338),
          (83,284),(115,239),(128,215),(121,196)],30,dark,7,'rubber',edge)
    plates([(112,177),(171,178),(181,196),(192,197),(179,223),(157,245),
            (147,266),(142,293),(163,323),(152,339),(123,323),(110,304),
            (104,277),(124,244),(139,214),(135,200)],
           34,12,gold,4,'gold',pale)
    body([(60,329),(84,320),(118,330),(155,331),(172,348),(170,365),
          (156,383),(76,386),(56,361)],36,dark,5,'rubber',edge)
    plates([(76,339),(119,338),(139,354),(162,354),(158,372),(147,380),
            (80,380),(62,358)],38,8,blue,3,rim=edge)
    for i in range(3):
        u,v=151-i*4,283+i*10
        plates([(u-8,v-3),(u+5,v-3),(u+8,v+2),(u-5,v+3)],32,5,gold,1,'gold',pale)
    # Full trigger loop, separate crescent trigger, with a clear opening.
    body([(202,198),(212,201),(208,222),(231,251),(281,251),(308,214),
          (310,198),(322,198),(326,217),(300,270),(235,270),(197,245),
          (190,223)],22,dark,3,rim=edge)
    body([(250,190),(267,192),(260,210),(261,228),(269,240),(260,252),
          (245,238),(240,218)],12,purple,3,rim='#a593ac')
    part('Hollow trigger loop, sculpted grip scales and closed heel')
