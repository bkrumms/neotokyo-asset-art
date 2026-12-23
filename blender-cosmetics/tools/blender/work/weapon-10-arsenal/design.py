# Long Rifle (weapon/10), 1.38 m. Source 73 x 266, original palm
# (26.5,140.18). Rotate sheet side view to muzzle +Y.
# Measured v, u bounds, thickness half-depth: 0..43: 29..72, 8;
# 43..110: 27..72, 10; 110..157: 0..73, 9;
# 157..189: 36..73, 8; 189..235: 17..73, 11;
# 235..266: 31..73, 8. The narrow elevation shows a stepped twin bore
# assembly and flush turquoise glazing; rear is a closed beveled shoulder pad.
# Signature long purple double barrel, ribbed copper foreguard, and angular
# turquoise receiver with cyan cell and dark angled box.
import math

COVERS=None


def model(K,A,shell,part,w):
    w.s = 1.38 / w.art.h
    violet='#46445f'
    violet_dark='#302f45'
    violet_edge='#77758e'
    jade='#659b94'
    jade_edge='#9cbbb0'
    jade_dark='#3c6664'
    charcoal='#30383d'
    steel='#536163'
    dark='#242b32'
    copper='#98543a'
    copper_dark='#683523'
    copper_edge='#c58263'

    def p(u,v,x=0): return w.at(u,v,x)
    def d(v): return w.d(v)
    def path(pts,rs,col,n=12,mat='steel'):
        rr=[d(r) for r in rs] if isinstance(rs,list) else d(rs)
        K.sweep([p(*a) for a in pts],rr,col,mat=mat,segments=n)
    def rod(a,b,ra,rb,col,n=12,mat='steel'):
        K.rod(p(*a),p(*b),d(ra),d(rb),col,mat=mat,segments=n,bevel=.0014)
    def section(rows,col):
        pts=[(-.70,-1),(.70,-1),(1,-.65),(1,.65),(.70,1),
             (-.70,1),(-1,.65),(-1,-.65)]
        K.solid([[p(u+ru*a,v,rx*b) for a,b in pts] for v,u,ru,rx in rows],[col],mat='steel')

    # A continuous teal receiver with clipped dimensions under both barrels,
    # then a sculpted angular rear chassis with the original zig-zag silhouette.
    section([(1,49,16,8),(10,49,19,9),(44,49,20.5,9.6),(100,49,21,9.4),
             (118,52,18,8.6),(132,56,15,8.0)],jade_dark)
    w.plate([(42,42),(55,43),(67,54),(70,109),(72,129),(62,142),
             (60,158),(70,175),(71,187),(67,200),(71,217),(72,244),
             (34,262),(32,255),(45,234),(46,217),(36,194),(47,183),
             (40,166),(35,160),(44,145),(41,128),(33,118),(36,104),
             (30,53)],18,jade,bevel=.31,rim=jade_edge)
    for side in (-1,1):
        w.plate([(52,45),(60,48),(67,58),(68,109),(69,128),(60,141),
                 (57,157),(66,173),(68,185),(63,199),(66,219),(69,241),
                 (36,257),(35,253),(49,233),(49,215),(40,195),(50,183),
                 (43,166),(39,161),(47,145),(44,129),(36,116),(38,103),
                 (35,54)],2.5,jade,x=side*9.3,bevel=.29,rim=jade_edge)
        w.plate([(44,121),(47,128),(48,143),(42,156),(38,161),(42,168),
                 (48,183),(42,190),(49,193),(53,184),(46,164),
                 (46,158),(52,144),(51,132)],1.1,jade_dark,x=side*10.5,bevel=.18)
    part('Clipped receiver and continuous angular teal chassis')

    # Independently seated upper and lower barrels. Axial sections give a
    # true clipped profile, and the smaller dark sockets visibly open at +Y.
    section([(1.0,59.2,9.6,9),(4,59.2,11.2,10.9),
             (91,59.2,11.2,10.9),(113,58.8,10.5,10.5),
             (131,53,5.3,8.3)],violet)
    section([(1.5,35.5,5.7,7.9),(5,35.5,7.0,8.8),
             (46,35.5,7,8.8),(57,37,7.2,8.6)],violet_dark)
    for u,r in [(59.5,7.3),(35.5,4.6)]:
        rod((u,.4,0),(u,4.8,0),r,r,dark,n=12)
        K.torus(p(u,.5),(0,1,0),d(r*.64),d(.9),violet_edge,count=16,segments=6)
        rod((u,.75,0),(u,1.1,0),r*.49,r*.49,dark,n=12,mat='rubber')
    for side in (-1,1):
        w.plate([(52,3),(66,3),(69,8),(69,105),(65,116),(55,125),
                 (51,116),(51,8)],2.6,violet,x=side*10.6,bevel=.34,rim=violet_edge)
        w.plate([(64,7),(67,7),(67,107),(65,113),(63,115),(63,11)],
                1.05,'#87859b',x=side*11.8,bevel=.23)
        w.plate([(30,6),(38,6),(41,9),(41,44),(38,49),(32,46),(29,42)],
                2.2,violet,x=side*8.5,bevel=.3,rim=violet_edge)
        w.plate([(32,11),(34,9),(37,11),(37,42),(34,44),(32,41)],
                1.2,violet_edge,x=side*9.6,bevel=.2)
    part('Long dual purple barrels, stepped muzzles and inset seams')

    # Copper jacket recessed into the lower teal casing. Subtle raised
    # curved ribs run transverse to the barrel over the rounded core.
    section([(44,39,8,9.5),(50,38,10.5,11),(100,38,10.5,11),
             (106,37,7.7,10)],jade_dark)
    section([(53,37,7.5,10),(58,37,9.4,11.5),(99,37,9.4,11.5),
             (103,37,7.7,10)],copper_dark)
    for side in (-1,1):
        w.plate([(30,55),(42,55),(46,59),(46,97),(42,101),(31,101),
                 (27.5,97),(27.5,59)],2.7,copper,x=side*11,
                bevel=.27,rim=copper_edge)
        for v in range(58,98,6):
            w.plate([(29,v),(42,v),(45,v+2),(44,v+3),(31,v+3.2),(29,v+2.5)],
                    1.7,copper_edge,x=side*12.2,bevel=.27,rim='#d69b79')
            w.plate([(29,v+3.2),(42,v+3.2),(44,v+4.2),(41,v+5),(30,v+4.8)],
                    1.2,copper_dark,x=side*12.3,bevel=.18)
    part('Rounded copper ribbed foreguard with fitted sockets')

    # Teal frame crest contains a glowing cyan crystal within an angular
    # deep surround, visible from both broad sides and the narrow elevation.
    w.plate([(62,131),(68,135),(73,144),(72.7,164),(66,173),(59,169),
             (57,161),(58,142)],18.1,dark,bevel=.32,rim=steel)
    for side in (-1,1):
        w.plate([(64,138),(69,141),(71.7,145),(71.7,160),(68,164),
                 (63,164),(61,161),(61,143)],2.5,'#28676a',
                x=side*9,bevel=.26,rim='#79aaac')
        w.plate([(64,141),(68,142),(70,145),(70,159),(68,161),(64,161),
                 (63,159),(63,144)],1.6,'#49d9df',
                x=side*10.4,bevel=.29,rim='#a1f1e7',mat='glow_blue')
    w.plate([(69,142),(72.6,144),(72.6,160),(69,163)],15.5,'#66d9da',
            bevel=.3,rim='#a1f1e7',mat='glass')
    part('Flush cyan energy sight in a faceted crest')

    # Angled removable rear cell follows the depth and diagonal faces of
    # the sheet, seated snugly into the lower frame.
    w.plate([(39,191),(46,190),(54,197),(56,217),(49,230),
             (41,233),(23,224),(17,218),(21,198),(26,191)],
            25,dark,bevel=.31,rim=steel)
    for side in (-1,1):
        w.plate([(26,194),(33,195),(49,206),(52,215),(46,228),
                 (38,228),(21,219),(24,208)],4.1,steel,x=side*11.8,
                bevel=.31,rim='#738485')
        w.plate([(32,193),(45,199),(52,208),(50,217),(43,220),(30,211),
                 (26,203)],2.5,violet,x=side*13.9,
                bevel=.32,rim=violet_edge)
    part('Angled detachable aft box and purple shield')

    # Original curved grip with actual open trigger space and padded heel.
    # Center runs directly through the origin.
    path([(41,107,0),(35,112,0),(34,119,0),(40,124,0)],
         [3.6,3.4,3.0,3.4],dark,n=10)
    w.plate([(34,120),(41,120),(43,126),(41,136),(32,145),(22,152),
             (12,157),(4,155),(1,149),(1,136),(7,131),(18,134),
             (27,130),(32,125)],16.4,charcoal,bevel=.35,rim=steel)
    w.plate([(3,131),(9,132),(14,136),(14,151),(8,157),(3,157.7),
             (0.6,151),(0.6,138)],18.0,dark,bevel=.35,rim=steel)
    for side in (-1,1):
        w.plate([(15,136),(22,138),(31,131),(36,125),(39,125),(39,133),
                 (32,141),(22,148),(14,148)],3.4,violet,
                x=side*8,bevel=.3,rim=violet_edge)
        w.plate([(20,140),(25,138),(31,134),(33,133),(34,136),
                 (28,142),(23,144),(20,144)],1.35,violet_dark,
                x=side*9.7,bevel=.25)
    part('Rooted trigger saddle and molded grip pad')

    # Closed shoulder heel, continuous with the teal zigzag and folded
    # violet caps on either side of the rear stock.
    w.plate([(57,176),(67,180),(72,187),(72.4,246),(39,265.4),
             (31,259),(34,253),(61,240),(61,202)],
            17.2,violet,bevel=.31,rim=violet_edge)
    for side in (-1,1):
        w.plate([(61,181),(68,185),(69,189),(69,243),(66,247),
                 (38,262),(34,258),(36,255),(64,241),(64,194)],
                2.5,violet,x=side*8.5,bevel=.3,rim=violet_edge)
        w.plate([(35,256),(40,256),(44,260),(39,264),(35,263)],
                1.3,violet_dark,x=side*9.7,bevel=.21)
    part('Beveled closed violet shoulder stock')

