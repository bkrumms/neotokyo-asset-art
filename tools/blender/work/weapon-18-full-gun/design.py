# Gravity Gun (weapon/18), length 1.72 m. The frame clips the field emitter.
# Extend v=0 to -22 with a recessed lens surrounded by three pole shoes.
# Source 106 x 159, grip (26.5,140.1). The single-weapon sheet at right
# matches the icon, while the left view duplicates the angled side brace.
# Registration in source pixel units (height, half depth, u range):
# barrel tip     0-5      5      57-67
# brace          12-40    4      1-81
# cartridge bank 35-94   12     27-75
# cast flange    94-108  15     23-79
# rotary drive   108-143 17     31-105
# curved grip    131-159  5      1-40
# The narrow sheet elevation indicates a shallow oval cross-section, capped
# fore and aft with machined metal holders; rear has matching gold cylinders.
# Materials are honey brass, worn warm-gray cast metal, violet gunmetal and
# black rubber. Signatures: flared ribbed gold canisters, hollow angled T brace,
# and the stepped violet rotary axle with its projecting spindle.
import math
import json
from mathutils import Vector

COVERS = None


def model(K, A, shell, part, w):
    w.s = 1.51 / w.art.h
    gun = '#454451'
    dark = '#303039'
    steel = '#797777'
    trim = '#9a9690'
    black = '#29292c'
    brass = '#c49445'
    brassy = '#d3a251'
    groove = '#946423'
    purple = '#525264'
    purple_light = '#737184'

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

    # Tight central spine. The gray separator remains visible between the
    # gold tubes and is dovetailed into the cast base.
    oval_profile([(39, 50, 13, 6), (42, 50, 16, 8),
                  (92, 50, 18, 8.8), (95, 50, 19, 9.5)], dark, count=12)
    for side in (-1,1):
        w.hull([(42, 37, side*6), (51,37,side*6), (52,93,side*7),
                (41,93,side*7), (44,38,side*12.7), (48,38,side*13.2),
                (49,92,side*13.8), (43,92,side*12.7)],
               steel, bevel=.003, edge=trim)
        w.rect(46.8, 42, 48.8, 91, 1.2, '#b8b6ae', x=side*13.4, bevel=.0015)
    rod((42,24,0),(42,40,0),.65,1.35,gun)
    rod((49,29,8),(49,41,8),1,1.45,dark)
    rod((49,29,-8),(49,41,-8),1,1.45,dark)
    part('Axial steel dividers and valve stems')

    # Turned, colored ribs are a true stepped profile, including the narrow
    # groove floor. Each canister has a wider cap and shoulder above its ribs.
    def cartridge(u, x, top, radius):
        n = 10
        rows = [(top, radius*.62, groove), (top+.8,radius*.93,brass),
                (top+2,radius*1.06,brassy)]
        v = top + 3.5
        while v < 90.3:
            rows.extend([(v, radius, brassy), (v+.35,radius*.97,groove),
                         (v+1.85,radius*.97,groove), (v+2.15,radius,brass)])
            v += 5
        rows.extend([(92.6,radius,brass), (93.7,radius*1.06,brassy),
                     (95,radius*.95,groove)])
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
        rod((u,top-4,x),(u,top,x),radius*.28,radius*.44,dark)
        rod((u,top-5.5,x),(u,top-2,x),radius*.18,radius*.21,steel,n=8)

    for x in (-7.2, 7.2):
        cartridge(33, x, 42, 4.3)
        cartridge(41, x, 36, 5)
        cartridge(57, x, 43, 5.0)
        cartridge(67, x, 40, 4.8)
    cartridge(29.8,0,42,3.4)
    cartridge(71.3,0,42,3.4)
    part('Ribbed brass cartridge bank')

    # The top bore is capped by a thick annular collar, with an actual
    # dark sunken aperture and reinforced sleeve at the bottom.
    rod((58,43,0),(58,35,0),5.2,5.4,gun,n=10)
    rod((58,36,0),(60.6,4.6,0),4.0,3.2,gun,n=12)
    for t in range(5):
        v = 7 + 5.6*t
        u = 60.6 - (v-4.6)*2.6/31.4
        rod((u,v,0),(u-.11,v+1.4,0),3.9,4.05,purple,n=12)
    rod((60.7,4.9,0),(61,0.5,0),5.1,4.6,dark,n=16)
    rod((61,1.7,0),(61,.35,0),4.3,4.3,purple,n=16)
    rod((61,1.4,0),(61,-9,0),4.75,5.4,gun,n=16)
    for v in [-1.2,-3.3,-5.4]:
        rod((61,v,0),(61,v-.85,0),5.6,5.65,brass,n=16)
    rod((61,-7,0),(61,-10,0),5.75,8.5,purple_light,n=16)
    rod((61,-10,0),(61,-14,0),8.4,8.0,dark,n=16)
    K.torus(p(61,-14,0),(0,1,0),d(6.7),d(1.35),purple_light,count=16,segments=8)
    K.torus(p(61,-14,0),(0,1,0),d(4.5),d(.57),brassy,count=16,segments=6)
    K.ball(p(61,-14.2,0),(d(3.85),d(1.55),d(3.85)),'#ae9aff',mat='glow_violet')
    for i in range(3):
        a=i*math.tau/3
        def shoe(v,r,t):
            return p(61+r*math.cos(a)-t*math.sin(a),v,r*math.sin(a)+t*math.cos(a))
        def jaw(rows,col):
            K.solid([[shoe(v,r+u*h,t*b) for u,t in
                [(-1,-.6),(-.65,-1),(.65,-1),(1,-.6),(1,.6),(.65,1),(-.65,1),(-1,.6)]]
                for v,r,h,b in rows],[col],mat='steel')
        jaw([(-8,6,.9,2),(-11,8,1.8,3),(-17,9.4,1.65,2.4),
             (-20,8.5,1.5,2.3),(-22,7.4,1.2,1.65)],purple)
        jaw([(-16.8,9.45,1.7,2.47),(-18.2,9.05,1.8,2.55)],brassy)
        K.rod(shoe(-12,9.5,0),shoe(-16.8,11,0),d(.62),d(.47),trim,mat='steel',segments=8)
    part('Triangular field emitter and ceramic shoes')

    # Angled T grip has the original two struts and lower return, all
    # touching the same cast bracket. No artificial symmetry in elevation.
    x = 0
    path([(2.5,37,x),(24.8,12,x)],[2.0,2.0],gun)
    path([(7.5,31.7,x),(26.5,52,x),(30,52,x)],[1.6,1.85,2.0],gun)
    path([(16,22,x),(31,39.6,x)],[1.8,2.2],gun)
    path([(14,39.3,x),(19,45.7,x),(24.5,52,x)],[1.9,1.7,1.75],purple)
    for a,b in [((4,35.5,x),(22,15.6,x))]:
        rod(a,b,1.05,1.1,purple_light,n=8)
    rod((27,51,0),(31.2,51,0),2.6,2.6,dark)
    path([(65,18,0),(69,25,0),(77,39,0),(73,44,0)],
         [2.3,2.4,2.25,1.8],gun)
    rod((64,18,0),(66,21.5,0),2.8,2.7,purple)
    rod((75,40,0),(77.2,39,0),2.7,2.5,purple_light)
    path([(69.7,26,0.15),(74.5,34.7,.15)],1.1,purple_light)
    part('Open angled charging handles and hinged struts')

    # The stepped lower violet axle lies diagonally through the receiver
    # thickness, as indicated by the concentric ellipse in the source.
    center = p(60,125,-3)
    drive = Vector((.72,0,-.694)).normalized()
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
    axle(22.5,49,4.6,4.6,purple,n=16)
    axle(48,51,5.8,5.8,dark,n=16)
    axle(51,54,5.8,4.9,purple_light,n=16)
    for t in (25,45,49):
        axle(t,t+1.2,4.9,4.9,gun,n=16)
    K.torus(center+drive*d(10.1),drive,d(14.1),d(.65),purple_light,count=24,segments=6)
    # Recess the end behind its metal rim.
    axle(53.8,54.15,2.8,2.8,black,n=16,mat='rubber')
    part('Concentric rotary drive and long output spindle')

    # Rear opposite face is a functional return bearing; the grip root joins
    # it and the flange, protecting the free opening below the cast cradle.
    axle(-16,-13.4,10,12,steel,n=20)
    axle(-17.5,-16,8.4,10,gun,n=18)
    axle(-19,-17.5,5.2,8.1,purple_light,n=16)
    K.torus(center-drive*d(19),drive,d(4.1),d(.7),dark,count=16,segments=6)
    part('Opposed sealed bearing')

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


