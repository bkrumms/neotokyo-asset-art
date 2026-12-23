# Gravity Gun (weapon/22), target 1.28 m. Source 76 x 240, palm
# (26.52,140.16). Sheet is horizontal; preserve the original upright icon
# orientation with the long illuminated chamber at the +Y end.
# Station register v, u bounds, half depth: 0..47: 0..76, 12;
# 47..83: 4..75, 14; 83..116: 0..71, 11; 116..157: 0..67, 11;
# 157..197: 43..73, 10; 197..239: 18..67, 11.
# The narrow elevation shows a sculpted approximately octagonal bore and
# thick polygonal cheek panels. Rear closure is fitted dark steel on white pad.
# Signatures: silver articulated shell, green elongated insets, and two
# skeletal openings with a central octagonal mechanical joint.
import math

COVERS=None


def model(K,A,shell,part,w):
    w.s = 1.28 / w.art.h
    silver='#c5cbd0'
    light='#e1e4e5'
    mid='#87929d'
    steel='#505c68'
    slate='#3c4854'
    dark='#29333d'
    green='#5eaa76'
    greenlight='#abe8a3'

    def p(u,v,x=0): return w.at(u,v,x)
    def d(v): return w.d(v)
    def rod(a,b,ra,rb,col,n=12,mat='steel'):
        K.rod(p(*a),p(*b),d(ra),d(rb),col,mat=mat,segments=n,bevel=.0015)
    def path(pts,rs,col,n=10,mat='steel'):
        rr=[d(r) for r in rs] if isinstance(rs,list) else d(rs)
        K.sweep([p(*a) for a in pts],rr,col,mat=mat,segments=n)
    def section(rows,col):
        pts=[(-.67,-1),(.67,-1),(1,-.65),(1,.65),
             (.67,1),(-.67,1),(-1,.65),(-1,-.65)]
        K.solid([[p(u+ru*a,v,rx*b) for a,b in pts] for v,u,ru,rx in rows],
                [col],mat='steel')

    # The primary receiver tapers into the distal stock around the original
    # depth. Each joint is supported by one continuous closed core.
    section([(1,56,15,11.1),(6,56,19,12.9),(43,55,20,13.3),
             (48,55,20.1,14.4),(78,54,19.2,13.2),(87,54,15.1,10.9),
             (117,54,13.6,10.6),(150,54,11.5,9.8),(188,55,13.7,10.5),
             (202,51,16.1,11.6),(230,46,16.4,11.7),(239.6,46,13.8,10.2)],
             slate)
    # Octagonal muzzle rim, inset dark barrel wall and backing.
    section([(.4,56,12.5,10.2),(2.4,56,14.6,12),(6,56,14.6,12)],steel)
    rod((56,.3,0),(56,2.7,0),7.8,7.8,dark,n=12,mat='rubber')
    K.torus(p(56,.4),(0,1,0),d(8.5),d(1.4),mid,count=16,segments=6)
    part('Articulated receiver core and octagonal muzzle')

    # Long white armored shell extends along its octagonal underlying core,
    # with a slight extra thickness at major articulation blocks.
    for side in (-1,1):
        w.plate([(39,3),(47,1),(64,1),(73,5),(75,38),(70,49),(63,51),
                 (44,49),(38,44),(35,18)],4.5,silver,x=side*11.6,
                bevel=.32,rim=light)
        w.plate([(61,2),(68,3),(70,7),(71,38),(67,45),(63,45),(62,38)],
                2.0,light,x=side*13.8,bevel=.3,rim='#f4f3ee')
        w.plate([(41,0.6),(46,0.6),(46,41),(43,46),(39,42),(39,9)],
                2.7,'#eff0ed',x=side*11.7,bevel=.3,rim=light)
        w.plate([(48,1),(57,1),(57,38),(54,45),(49,44),(47,39)],
                2.4,steel,x=side*13.4,bevel=.3,rim=mid)
        w.plate([(50,2),(54,2),(54,36),(52,42),(50,39)],
                1.6,green,x=side*14.8,bevel=.25,rim=greenlight)
        w.plate([(51,3),(53,3),(53,35),(52,38)],
                1,greenlight,x=side*15.6,bevel=.18,mat='glow_green')
        w.plate([(40,47),(63,46),(71,49),(73,59),(71,76),(63,85),
                 (54,86),(49,81),(40,79),(34,72),(35,56)],
                4.5,silver,x=side*12.1,bevel=.33,rim=light)
        # Raised shield follows the octagonal joint outline.
        w.plate([(48,51),(61,51),(66,56),(67,71),(63,78),
                 (55,80),(46,76),(44,70),(44,55)],3.1,steel,
                x=side*14.3,bevel=.3,rim=mid)
        rod((54,69,side*15.5),(54,69,side*17.4),7.2,6.6,dark,n=8)
        rod((54,69,side*17.1),(54,69,side*18.5),5.7,5.3,mid,n=8)
        rod((54,69,side*18.2),(54,69,side*19),4.1,3.9,silver,n=8)
        w.plate([(51,55),(56,55),(57,61),(54,64),(51,62)],
                2.3,mid,x=side*16.1,bevel=.27,rim=light)
    part('White forward shell, green conductor and octagonal shield')

    # A series of interlocking aft silver plates matches the narrowed neck
    # between the forward shield and the long stepped rear extension.
    for side in (-1,1):
        w.plate([(45,80),(54,83),(62,82),(66,88),(66,113),(63,121),
                 (65,133),(63,158),(64,172),(63,187),(56,196),
                 (45,197),(42,187),(45,175),(45,153),(42,139),(44,125),
                 (43,109),(41,98)],4.3,silver,x=side*9.8,bevel=.35,rim=light)
        w.plate([(56,87),(60,90),(60,117),(57,122),(54,120),(54,94)],
                2.3,steel,x=side*12.1,bevel=.3,rim=mid)
        w.plate([(56.3,93),(58,94),(58,115),(56.5,117)],
                1.6,green,x=side*13.3,bevel=.21,rim=greenlight)
        w.plate([(60,124),(65,124),(66,131),(65,147),(60,152),(57,149),
                 (58,131)],2.1,mid,x=side*11.0,bevel=.28,rim=light)
        w.plate([(60,164),(65,162),(70,173),(71,185),(65,192),
                 (61,194),(58,189),(60,176)],2.7,silver,x=side*10.9,
                bevel=.32,rim=light)
        for v in (176,188):
            w.plate([(59,v),(62,v),(63,v+3.8),(61,v+5),(59,v+4)],
                    1.2,steel,x=side*12.3,bevel=.2)
    part('Narrow aft conductor with overlapping white cast shells')

    # Skeletal frame and articulated white joints on the left of the main
    # body. The frame is built from individual closed pieces to keep the
    # original holes open from both broad sides.
    w.plate([(1,9),(24,0.3),(29,1),(30,10),(22,18),(14,32),
             (12,44),(8,51),(1,49)],19,slate,bevel=.28,rim=mid)
    w.plate([(9,29),(24,20),(34,20),(38,29),(36,43),(29,55),
             (18,61),(10,56),(8,43)],20,silver,bevel=.35,rim=light)
    w.plate([(19,55),(34,51),(41,55),(42,68),(37,81),(27,90),
             (16,89),(10,81),(11,69)],24,steel,bevel=.33,rim=mid)
    w.plate([(2,67),(12,60),(16,64),(16,78),(10,88),(8,108),(3,116),
             (0.7,110),(0.7,83)],18,steel,bevel=.29,rim=mid)
    w.plate([(11,95),(32,91),(39,94),(39,103),(32,111),(21,113),
             (16,119),(9,116),(9,106)],22,silver,
            bevel=.34,rim=light)
    w.plate([(22,3),(31,3),(40,8),(40,17),(34,23),(29,18),(29,12),(22,11)],
            18,slate,bevel=.3,rim=mid)
    w.plate([(26,48),(39,43),(43,48),(43,61),(36,64),(28,59)],
            20,slate,bevel=.3,rim=mid)
    # Angular support linking the front frame and the gun spine.
    path([(30,6,0),(35,16,0),(35,32,0),(30,50,0)],
         [5.8,5.6,5.5,5.6],mid,n=10)
    for side in (-1,1):
        for pts in [[(2,14),(19,4),(24,4),(25,7),(16,15),(4,22)],
                    [(13,33),(23,28),(28,28),(31,32),(30,42),(23,47),(15,44)],
                    [(3,73),(9,69),(11,72),(11,83),(5,87),(3,84)],
                    [(13,97),(23,95),(32,96),(32,103),(25,107),(14,110)]]:
            w.plate(pts,3.1,silver,x=side*9.3,bevel=.3,rim=light)
        rod((19,78,side*10.8),(19,78,side*13.3),8.0,7.5,mid,n=8)
        rod((19,78,side*13.0),(19,78,side*14.3),6.4,6.1,silver,n=8)
    part('White articulated skeleton and octagonal side pivot')

    # Original palm (26.5,140.2) runs through the lower curved skeleton.
    # Keep the central void physically visible above the black grip saddle.
    path([(10,109,0),(4,117,0),(4,136,0),(8,148,0),(15,152,0),
          (28,144,0),(38,130,0),(40,116,0),(43,108,0)],
         [4.5,5.1,5.3,4.9,4.8,5.0,4.7,4.1,4.0],dark,n=10)
    w.plate([(10,113),(15,114),(16,123),(12,129),(12,138),(17,143),
             (23,139),(31,134),(35,126),(38,122),(40,127),(35,139),
             (27,149),(15,157),(8,154),(2,145),(1.5,119)],
            16.6,steel,bevel=.32,rim=mid)
    for side in (-1,1):
        w.plate([(3,117),(8,115),(12,117),(12,128),(8,134),(9,144),
                 (13,150),(10,153),(5,149),(3,139)],3.2,mid,x=side*8.1,
                bevel=.29,rim=silver)
        w.plate([(17,143),(24,140),(31,135),(34,128),(38,128),(35,137),
                 (27,146),(20,150),(15,149)],3.3,silver,x=side*8.5,
                bevel=.3,rim=light)
    path([(16,148,0),(21,144,0),(26.5,140.16,0),(31,135,0)],
         [4.9,5.1,5.0,4.6],dark,n=10,mat='rubber')
    part('Open lower skeletal grip and original palm saddle')

    # Distal stock has a wedge-shaped heel with a true beveled cap and a
    # second dark narrow return continuing the barrel spine.
    w.plate([(43,185),(55,191),(64,202),(65,215),(59,225),(48,230),
             (41,238),(27,239.5),(23,232),(23,216),(18,210),(20,197),
             (32,189)],21.5,steel,bevel=.35,rim=mid)
    for side in (-1,1):
        w.plate([(39,190),(49,191),(59,202),(57,218),(49,223),
                 (37,226),(28,224),(26,213),(20,209),(23,199),(30,195)],
                4.1,silver,x=side*10.2,bevel=.34,rim=light)
        w.plate([(32,197),(36,197),(36,223),(32,225),(29,222),(29,202)],
                2.0,light,x=side*12.2,bevel=.27,rim='#ecefed')
        w.plate([(29,225),(42,224),(50,222),(48,229),(41,236),(28,239),
                 (25,234)],2.3,mid,x=side*9.7,bevel=.28,rim=silver)
    w.plate([(24,231),(42,229),(45,233),(38,239.5),(27,239.6),(24,236)],
            17.5,dark,bevel=.27,rim=steel)
    part('Fully closed and beveled rear heel')

