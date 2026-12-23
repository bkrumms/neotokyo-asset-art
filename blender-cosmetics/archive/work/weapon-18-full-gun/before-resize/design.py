# Gravity Gun, weapon/18. 1.72 m end to end. The 106 x 159 icon puts
# the rear palm at (26.5,140.1). Reinterpret the cropped T brace as one of
# three articulated poles. Preserve the ribbed brass, diagonal rotary housing
# and the return of the heel loop from the right-hand Grok view.
# Cross sections in portrait pixels, +x towards the support hand:
#                        v       center u       radius u      radius x
# Curved armature pads -22..-9       50           34             37
# Optical cage            17         50           13             13
# Hinge yoke              44         50           26             19
# Coil cassette           70         50           22             14
# Cast rear flange       101         50           28             15
# Rotary gearbox         119         55           18             19
# Heel / back closure    158          7            6              6

import math
import json
from mathutils import Vector

COVERS = None


def model(K, A, shell, part, w):
    w.s = 1.51 / w.art.h
    gun = '#3c4050'
    dark = '#242431'
    steel = '#827d78'
    trim = '#c0b7a5'
    black = '#23232a'
    brass = '#c5863b'
    brassy = '#efb957'
    groove = '#8c4a21'
    purple = '#484762'
    purple_light = '#787594'
    orange = '#d65b1b'
    hot = '#ff650c'
    K.R.MATERIALS['glow_induction'] = (.38, .0, hot, 2.25)
    light = 'glow_induction'

    def p(u, v, x=0):
        return w.at(u, v, x)

    def d(value):
        return w.d(value)

    def rod(a, b, ra, rb, color, mat='steel', n=12):
        K.rod(p(*a), p(*b), d(ra), d(rb), color, mat=mat, segments=n, bevel=.002)

    def path(points, radii, color, mat='steel', n=12):
        rr = [d(i) for i in radii] if isinstance(radii, list) else d(radii)
        K.sweep([p(*q) for q in points], rr, color, mat=mat, segments=n)

    def oval_profile(rows, color, mat='steel', count=20):
        sections = []
        for v, u, r_u, r_x in rows:
            sections.append([p(u + r_u * math.cos(i * math.tau / count), v,
                               r_x * math.sin(i * math.tau / count)) for i in range(count)])
        K.solid(sections, [color], mat=mat)

    # Closed cast receiver with stepped bevels, a narrow waist and visible
    # tangent sockets moulded to the loop grip and rotary drive.
    oval_profile([(93, 50, 22, 12.2), (94.5, 50, 26.3, 14),
                  (98, 50, 27.8, 15.4), (105, 50, 27.8, 15.4),
                  (107.5, 50, 25.2, 13.4)], steel, count=16)
    oval_profile([(92.4, 50, 22, 11.2), (93.5, 50, 24, 12.7),
                  (95, 50, 24.8, 13.7)], trim, count=16)
    oval_profile([(106.8, 50, 23.8, 12.5), (108.4, 50, 22.5, 11.4),
                  (112, 50, 18.5, 10.4)], dark, count=16)
    w.plate([(35, 107), (62, 108), (75, 115), (75, 134),
             (64, 145), (45, 145), (39, 138), (40, 120)],
            19, '#5b5b58', bevel=.28, rim=steel)
    for side in (-1, 1):
        w.plate([(35, 110), (46, 110), (51, 120), (49, 135),
                 (54, 143), (46, 143), (40, 132), (41, 117)],
                3, steel, x=side*9.5, bevel=.26, rim=trim)
    for side in (-1, 1):
        for u, px, width in [(37,13.0,6),(50,15.2,7),(63,13.0,6)]:
            w.hull([(u-width,96,side*(px-1.5)),(u+width,96,side*(px-1.5)),
                    (u+width,105,side*(px-1.5)),(u-width,105,side*(px-1.5)),
                    (u-width+1,97,side*px),(u+width-1,97,side*px),
                    (u+width-1,104,side*px),(u-width+1,104,side*px)],
                   '#817e76',bevel=.002,edge='#aaa59d')
    receiver=part('Cast receiver and flanged cartridge cradle')
    receiver['gunPose']='gravity'
    receiver['supportPoint']=json.dumps(list(p(26.5,104.5,15)))
    # Left hand on a rubber side handle with twin pinned dogleg mounts.
    for v in [93,116]:
        path([(40,v,6),(36,v,12),(30,v,15),(26.5,v,15)],
             [4.4,3.7,2.7,2.7],gun,n=8)
        rod((37,v,8),(37,v,16),4.2,3.4,steel,n=8)
        rod((37,v,15.5),(37,v,16.8),2.1,2.1,brass,n=8)
        rod((26.5,v-1.6,15),(26.5,v+1.6,15),4.2,4.2,purple_light,n=10)
    rod((26.5,94,15),(26.5,115,15),3.55,3.55,black,mat='rubber')
    for v in [96,99,102,105,108,111,113]:
        rod((26.5,v,15),(26.5,v+.68,15),3.82,3.82,gun,n=10)
    part('Pinned port grip and rubber sleeve')

    # A split bank exposes the hot rail on both sides. Anchor the rails and
    # the tension rods in both castings so none of the coil ends hang free.
    oval_profile([(40,50,16,10),(47,50,20,11),(95,50,20,11)],dark,count=12)
    for side in (-1,1):
        def side_rail(u0,u1,v0,v1,x0,x1,color,mat='steel'):
            w.plate([(u0,v0+2),(u0+1,v0),(u1,v0),(u1,v1-2),(u1-1,v1),(u0,v1)],
                    x1-x0,color,mat=mat,x=side*(x0+x1)/2,bevel=.21,rim=trim if color==steel else None)
        side_rail(45,55,45,95,8,13,gun)
        side_rail(47.2,52.8,47,94,12,13.7,hot,light)
        for u in (45.3,52.3):
            side_rail(u,u+2.4,44,95,10,14.4,steel)
        for v in (49,59,69,79,89):
            w.plate([(46,v),(54,v+2),(54,v+5.5),(46,v+3.5)],2.7,purple,
                    x=side*13.4,bevel=.23,rim=purple_light)
        rod((50+side*21,43,0),(50+side*21,95,0),2.7,2.7,purple,n=10)
    part('Slotted power rails and insulated central spine')

    # Turned, colored ribs are a true stepped profile, including the narrow
    # groove floor. Each canister has a wider cap and shoulder above its ribs.
    def cartridge(u, x, top, radius):
        n = 10
        rows = [(top,radius*.76,dark),(top+1,radius*1.03,steel),
                (top+3,radius*1.03,gun),(top+4,radius*.91,brass)]
        for i in range(9):
            v = top + 5 + 4.45*i
            rows.extend([(v,radius,brassy),(v+1,radius,brass),
                         (v+3,radius*.97,groove),(v+3.5,radius*.88,groove)])
        rows.extend([(89.6,radius*.88,gun),(90,radius*1.04,steel),
                     (93,radius*1.04,dark),(95,radius,groove)])
        verts, faces, cols = [], [], []
        for v, r, c in rows:
            for i in range(n):
                angle = i * math.tau/n
                verts.append(p(u+r*math.cos(angle),v,x+r*math.sin(angle)))
        for i, (_,_,color) in enumerate(rows[:-1]):
            for j in range(n):
                faces.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
                cols.append(color)
        faces += [list(range(n-1,-1,-1)),list(range((len(rows)-1)*n,len(rows)*n))]
        cols += [brass,groove]
        K.R.closed_solid(verts,faces,cols,'gold','none',False)
    for x in (-8,8):
        for u in (32.5,41.5,58.5,67.5):
            cartridge(u, x, 45, 4.55)
    part('Twin banks of copper windings in silver end ferrules')

    # The split yoke ties all three rotating arms into a single solid flange.
    oval_profile([(36,50,18,13),(40,50,25,18),(45,50,26,19),(48,50,23,16)],gun,count=20)
    oval_profile([(39.8,50,24,17),(40.6,50,26.4,19.2),(43.6,50,26.4,19.2),
                  (44.4,50,25.6,18.2)],steel,count=20)
    oval_profile([(45.3,50,25.9,18.8),(46.8,50,24.4,17.4)],brass,'gold',20)
    part('Cast front yoke and copper gasket')

    def radial(angle):
        c,s=math.cos(angle),math.sin(angle)
        return lambda v,r,t=0: p(50+r*c-t*s,v,r*s+t*c)

    def shaft(a,b,ra,rb,col,mat='steel',n=10,rim=None):
        K.rod(a,b,d(ra),d(rb),col,mat=mat,segments=n,bevel=.0022,edge=rim)

    def drum(v1,v2,r1,r2,col,mat='steel',n=20,rim=None):
        shaft(p(50,v1),p(50,v2),r1,r2,col,mat,n,rim)

    # A bright chamber behind a recessed lens. Light can be seen between
    # the three long braces as well as directly through the mouth of the cage.
    drum(38,32,17.8,15,steel,rim=trim)
    drum(33,29.5,15.5,14,dark)
    drum(31,9,10.6,9.8,hot,light)
    for v in (29,24,19,14):
        drum(v+1.1,v-.8,11.7,11.4,groove,'gold',rim=brassy)
    for i in range(6):
        q=radial(math.radians(22+60*i))
        K.hullp([q(v,r,t) for v,r0 in [(31,12),(10,10.8)]
                 for r in (r0-1.3,r0+1.6) for t in (-1.65,1.65)],
                purple,bevel=.004,edge=purple_light)
    drum(11.5,8,13,13.6,gun,rim=steel)
    drum(8.1,5.6,12.7,11.4,steel,rim=trim)
    drum(5.8,3.4,11.1,10.2,dark)
    K.torus(p(50,3.5),(0,1,0),d(9.8),d(1.05),brass,mat='gold',count=20)
    K.torus(p(50,3.25),(0,1,0),d(7.5),d(.64),hot,mat=light,count=20)
    K.ball(p(50,3.4),(d(6.2),d(2.4),d(6.2)),hot,mat=light)
    part('Amber induction chamber, cage and concentric focussing lens')

    # Each pole has an articulated heel, a gusseted elbow and a hydraulic
    # stay. The flared T ends wrap around the aperture, leaving an open bore.
    for i,angle in enumerate((48,168,288)):
        q=radial(math.radians(angle))
        def beam(rows,colors):
            cross=[(-1,-.68),(-.66,-1),(.66,-1),(1,-.68),
                   (1,.68),(.66,1),(-.66,1),(-1,.68)]
            K.solid([[q(v,r+a*h,t*b) for a,t in cross] for v,r,h,b in rows],
                    colors,mat='steel')

        def pivot(v,r,radius,width):
            shaft(q(v,r,-width),q(v,r,width),radius,radius,gun,n=12,rim=steel)
            for sign in (-1,1):
                shaft(q(v,r,sign*(width-.2)),q(v,r,sign*(width+.8)),
                      radius*.72,radius*.62,brass,'gold',8)
                shaft(q(v,r,sign*(width+.6)),q(v,r,sign*(width+1.1)),
                      radius*.39,radius*.39,dark,n=6)

        # A cast socket follows the oval flange and reaches the pivot pin.
        heel=23.7 if i==1 else 19.3
        beam([(47,heel-3,4.2,6),(41,heel,5.3,6.3),(35,heel+2,4.5,5),
              (31,heel+3,2.5,3.9)],[dark,purple_light,purple,gun,gun,purple,steel,dark])
        pivot(35,heel+2,4.8,6.4)
        beam([(36,heel+2,3.6,3.7),(30,heel+4,4.1,4.2),
              (14,34,3.3,3.5),(5,36.4,3.5,3.8),
              (0,36.2,3.3,3.7),(-13,31.6,2.6,3.4)],
             [gun,steel,'#a19d92',purple_light,purple,purple_light,'#a19d92',steel])
        beam([(31,heel+3,4.5,4.4),(26,heel+5.7,4.3,4.4)],
             [dark,groove,brassy,orange,orange,groove,brassy,groove])
        pivot(4,36.5,4.1,4.5)
        shaft(q(33,13),q(19,18),3.1,2.6,dark,rim=steel)
        shaft(q(21,17.2),q(17,18.7),3.2,3.1,brass,'gold')
        shaft(q(18,18.3),q(-6,30.5),1.6,1.6,trim,n=8)
        shaft(q(-4,29.6),q(-9,33.8),2.7,3.2,gun,n=8,rim=purple_light)
        # Strain-relieved feed curls behind the piston, recessed inside the arm.
        cable=[q(42,heel-1,4),q(34,heel-1,6),q(25,heel+1,6.7),
               q(16,27,6.5),q(8,32,5.2),q(4,36,3.9)]
        K.sweep(cable,d(1.18),black,mat='rubber',segments=7)
        part(('Starboard','Lower','Port')[i]+' pivot arm, ram and return hose')

        # The broad shoes curve in both radius and rake. Their inlaid strips
        # face the lens, with a thin leading edge showing in side view.
        def pad(width,v0,v1,ri,ro,cols,material='steel'):
            rows=[]
            for t in (-1,-.88,-.5,0,.5,.88,1):
                f=abs(t)
                edge=max(0,(f-.88)/.12)
                r=-(t*t)*2.65
                row=[(v0+1.1+edge,ri),(v0+edge,ri+1),(v0+edge,ro-1),
                     (v0+1+edge,ro),(v1-1-edge,ro),(v1-edge,ro-1),
                     (v1-edge,ri+1),(v1-1-edge,ri)]
                rows.append([q(v+f*f*1.7,rr+r+.32*(v-v0),width*t) for v,rr in row])
            K.solid(rows,cols,mat=material)
        pad(13,-22,-10,24.8,31.4,[steel,gun,steel,purple,gun,dark,steel,dark])
        pad(11.8,-21.3,-15.5,23.2,26.6,[brassy,orange,brass,groove],'gold')
        pad(11.3,-20,-12.5,30.0,34,[purple,gun,steel,gun,dark,gun,steel,gun])
        # An inset bar runs across the curved outer face between two lugs.
        # Its two ends disappear into the shoe, clear of the piston.
        def brow(v,t,lift):
            f=t/11.3
            return q(v+f*f*1.7,34+.32*(v+20)-f*f*2.65+lift,t)
        for a,b in [(-9,-5.4),(-4,4),(5.4,9)]:
            K.hullp([brow(v,t,h) for v in (-17.45,-15.15)
                     for t in (a,b) for h in (-1.1,.58)],
                    orange if a==-4 else black,mat='gold' if a==-4 else 'rubber',bevel=.002)
        for t in (-8,0,8):
            r=28.1-t*t*.014
            v=-22.6+t*t*.009
            shaft(q(-20,r,t),q(v,r,t),1.95,1.85,steel,n=8)
            shaft(q(v+.15,r,t),q(v-.27,r,t),1.28,1.07,
                  hot if t==0 else dark,light if t==0 else 'steel',8)
        part(('Starboard','Lower','Port')[i]+' curved induction shoe and copper contact')


    # The stepped lower violet axle lies diagonally through the receiver
    # thickness, as indicated by the concentric ellipse in the source.
    center = p(55,119,-2)
    # Put the spindle and hose on the outside, away from the shooter's
    # cheek. The shallow gauge faces the operator and the support handle.
    drive = Vector((-.985,0,-.173)).normalized()
    vertical = Vector((0,1,0))
    radial = drive.cross(vertical)
    def axle(t0,t1,r0,r1,col,n=20,mat='steel'):
        bevel = min(.4,(t1-t0)*.24)
        delta = min(.35,r0*.1,r1*.1)
        rings=[]
        for t,r in [(t0,r0-delta),(t0+bevel,r0),
                    (t1-bevel,r1),(t1,r1-delta)]:
            rings.append([center+drive*d(t)+d(r)*(math.cos(i*math.tau/n)*vertical+
                         math.sin(i*math.tau/n)*radial) for i in range(n)])
        K.solid(rings,[col],mat=mat)

    axle(-14,-10,12,15,dark)
    axle(-10,-5,15.6,17.8,gun)
    axle(-5,4,17.8,17.8,purple)
    axle(4,8,17.8,16.8,dark)
    axle(8,10,16.8,15.6,purple_light)
    axle(10,13.7,14.5,14.5,purple)
    axle(13.7,16.7,14.5,10.2,purple_light)
    axle(16.7,18.5,8.8,7.2,gun)
    axle(18,23,7.0,5.3,gun,n=16)
    axle(22.5,33,4.6,4.6,purple,n=16)
    axle(31,34,5.8,5.8,dark,n=16)
    axle(34,36,5.8,4.9,purple_light,n=16)
    for t in (24,28):
        axle(t,t+1.2,4.9,4.9,brass,n=16,mat='gold')
    K.torus(center+drive*d(10.1),drive,d(14.1),d(.65),purple_light,count=24,segments=6)
    # Recess the end behind its metal rim.
    axle(35.8,36.35,3.2,3.2,black,n=16,mat='rubber')
    K.sweep([center+drive*d(35),center+drive*d(39),p(62,118,-43),p(63,115,-45),
             p(65,111,-45),p(66,107,-42),p(67,103,-33),p(67,102,-19),p(67,102,-8)],
            d(2.2),black,mat='rubber',segments=9,hint=(0,0,1))
    shaft(p(67,102,-9),p(67,102,-17),3.5,3,brass,'gold')
    part('Concentric rotary drive, spindle and insulated return line')

    # Rear opposite face is a functional return bearing; the grip root joins
    # it and the flange, protecting the free opening below the cast cradle.
    axle(-16,-13.4,10,12,steel,n=20)
    axle(-18,-16,10,10,gun,n=20)
    axle(-19,-17.8,9.4,9.4,brass,n=20,mat='gold')
    axle(-19.6,-18.8,8.5,8.9,dark,n=20)
    K.torus(center-drive*d(19.6),drive,d(6.6),d(.7),hot,mat=light,count=20,segments=6)
    axle(-20.8,-19,4.6,5.1,purple_light,n=12)
    axle(-21.2,-20,2.8,2.9,gun,n=6)
    for j in range(6):
        a=j*math.tau/6
        q=center+d(13.5)*(math.cos(a)*vertical+math.sin(a)*radial)
        shaft(q-drive*d(10),q-drive*d(13.5),1.3,1,steel,n=6,rim=trim)
    part('Opposed sealed bearing and illuminated state indicator')

    # Curved, closed stock loop: contoured cast handle with a complete
    # interior return and a compact, rubberized palm saddle at the art grip.
    path([(28,107.6,0),(21,112,0),(17,117.5,0),(17,140,0)],
         [5.6,4.3,2.4,2],dark,n=12)
    w.plate([(17,134),(22,135),(29,133),(34,128),(38,117),(42,114),
             (46,116),(43,129),(37,140),(28,149),(15,155),(8,154),
             (9,145),(14,138)],11,steel,bevel=.28,rim=trim)
    w.plate([(5,132),(11,132),(14,135),(15,147),(11,157),
             (4,158.6),(1.5,154),(1.2,141),(2.2,135)],
            10.7,'#53534e',bevel=.33,rim=steel)
    path([(12,142,0),(17,143.5,0),(24.5,141,0),(31.7,136.1,0),
          (35.5,130,0)],[4.2,4.5,5.2,4.6,3.7],
         '#383634','rubber',n=12)
    for side in (-1,1):
        w.plate([(15,143),(22,144),(30,138),(34,132),(36,132),(33,140),
                 (25,146),(17,149)],2,trim,x=side*5.0,bevel=.25)
        w.plate([(4,134),(10,134),(12,139),(12,151),(9,155),(5,156),
                 (3,151),(3,141)],1.4,'#686660',x=side*5.1,bevel=.32)
    for u,v in [(21.2,142.3),(25,140.7),(28.5,138.1)]:
        K.rod(p(u-1,v+1,-4.3),p(u-1,v+1,4.3),d(.8),d(.8),
              '#252522',mat='rubber',segments=8,bevel=.001)
    part('Sculpted grip, heel pad and open trigger guard')


