# Missile Launcher (weapon/12), 1.55 m. The sheet side-on is horizontal;
# rotate it to register the projectile at the same +Y end as source art.
# Source 98 x 280, palm at (26.46,122.08). Stations in source units:
# v     u range    half depth    corresponding sheet assembly
# 0-53  29..65     17            nose cone and segmented silver warhead
# 53-94 28..66     13.5          blue receiver, olive side casting
# 94-144 37..97    14            chrome rail, angled olive sight
# 113-143 0..43    8             original gripping saddle and heel
# 150-252 30..67   14.5          blue rear receiver, angular green inlay
# 252-280 31..68   17.5          stepped flared dark-metal rear closure
# Key features: wine-red domed tip in silver split shell, blue/olive body
# with pale green light slot, and the distinctive angled sight over silver rails.
import math

COVERS = None


def model(K, A, shell, part, w):
    w.s = 1.55 / w.art.h
    blue = '#36576b'
    edge = '#54798b'
    deep = '#263f4b'
    olive = '#4d5748'
    olive_dark = '#37443a'
    olive_edge = '#788274'
    metal = '#a0a4a7'
    silver = '#c9c9c7'
    dark = '#30373e'
    rubber = '#252c2d'
    burgundy = '#56302c'

    def p(u,v,x=0):
        return w.at(u,v,x)

    def d(px):
        return w.d(px)

    def rod(a,b,ra,rb,col,n=14,mat='steel'):
        K.rod(p(*a),p(*b),d(ra),d(rb),col,mat=mat,segments=n,bevel=.002)

    def path(points,radii,col,mat='steel',n=10):
        if isinstance(radii,list):
            radii=[d(radius) for radius in radii]
        else:
            radii=d(radii)
        K.sweep([p(*a) for a in points],radii,col,mat=mat,segments=n)

    def section(rows,col,mat='steel',n=16,power=1.0):
        rings=[]
        for v,u,ru,rx in rows:
            ring=[]
            for i in range(n):
                c,s=math.cos(i*math.tau/n),math.sin(i*math.tau/n)
                ring.append(p(u+ru*math.copysign(abs(c)**power,c),v,
                              rx*math.copysign(abs(s)**power,s)))
            rings.append(ring)
        K.solid(rings,[col],mat=mat)

    # Ogive profile with a red rounded nose. The tip and silver segmented
    # shell follow the same turned profile, independently fitted to its core.
    nose=[(0.4,47,1.1,1.1),(2,47,5.5,5.5),(5.5,47,10,10),
          (11,47,14.0,14),(17,47,16.4,16.4)]
    section(nose,burgundy,n=24)
    section([(15,47,16.2,16.2),(20,47,17.3,17.3),
             (28,47,17.4,17.4),(37,47,16.7,16.7),(47,47,14.8,14.8),
             (51,47,12,12)],dark,n=24)
    # Interlocking silver petals with a genuine recessed, jagged cross-seam.
    for k in range(6):
        for st in ([(16,16.9,0,False),(20,17.6,.055,False),(28,17.7,-.042,True)],
                   [(28.8,17.7,-.042,True),(37,17,-.042,False),
                    (47,15.3,.04,False),(50,12.6,0,False)]):
            rings=[]
            for v,r,shift,zig in st:
                a0=(k+.025)*math.tau/6+shift
                a1=(k+.975)*math.tau/6+shift
                span=[a0,a0+(a1-a0)*.22,a0+(a1-a0)*.5,a0+(a1-a0)*.78,a1]
                offsets=[-1.8,-1.8,1.6,2.6,2.6] if zig else [0]*5
                outer=[p(47+r*math.cos(a),v+off,r*math.sin(a)) for a,off in zip(span,offsets)]
                inner=[p(47+(r-.55)*math.cos(a),v+off,(r-.55)*math.sin(a))
                       for a,off in reversed(list(zip(span,offsets)))]
                rings.append(outer+inner)
            K.solid(rings,[silver,silver,'#b4b6b8',silver,metal,metal],mat='steel')
    rod((47,50,0),(47,54,0),12.8,12,dark,n=20)
    rod((47,54,0),(47,58,0),12,14,deep,n=20)
    rod((47,55.1,0),(47,56.2,0),13.1,13.1,metal,n=20)
    part('Red ogive missile, interlocking silver shell and socket')

    # Contoured octagonal receiver, preserving the original narrower front
    # and the heavier blue aft housing.
    section([(56,47,12,11.8),(61,47,17,13.2),(93,47,17.5,13.6),
             (105,49,17.5,14),(140,49,17.7,14.5),(151,49,16,12.4)],
            blue,n=12,power=.65)
    section([(139,50,14.3,11.9),(144,50,15.3,13.5),(165,50,17.4,14.7),
             (236,50,16.5,14),(246,49,16.5,13.2),(250,49,14.8,12.5)],
            blue,n=12,power=.64)
    section([(245,49,15,12.8),(250,49,15.3,13.2),(252,49,14,12)],deep,n=12,power=.65)
    for side in (-1,1):
        w.hull([(39,59,side*9.6),(56,59,side*9.6),(62,65,side*9.6),
                (60,94,side*9.6),(37,97,side*9.6),(35,65,side*9.6),
                (38,63,side*13),(55,63,side*13.3),(58,67,side*13.3),
                (58,94,side*13),(40,94,side*13.4),(37,68,side*13)],
               blue,bevel=.003,edge=edge)
        w.plate([(30,62),(37,59),(48,61),(51,68),(51,75),(45,81),
                 (45,92),(42,99),(29,98),(27,91),(28,69)],4.3,
                olive_dark,x=side*10.4,bevel=.3,rim=olive_edge)
        w.plate([(31,64),(37,62),(46,64),(48,70),(47,76),(42,80),
                 (42,92),(39,95),(31,95),(30,89)],2.6,
                olive,x=side*12.4,bevel=.32,rim=olive_edge)
        rod((54,70,side*12.3),(54,70,side*14.6),4.8,4.1,dark,n=8)
        rod((54,70,side*14.5),(54,70,side*15.8),3.3,3.1,'#91b5bb',n=8)
        rod((54,70,side*15.6),(54,70,side*16.1),1.7,1.7,'#d5e6dc',n=10)
        w.plate([(34,102),(43,101),(47,106),(44,114),(39,117),(31,113)],
                3.8,olive,x=side*11.3,bevel=.3,rim=olive_edge)
        w.rect(43,103,45,111,1.3,olive_edge,x=side*13.4,bevel=.001)
    part('Blue octagonal receiver with olive castings and hex bosses')

    # Silver saddle and split guide rail, from the side and from the narrow
    # sheet elevation. The tilt-back olive sight contains a real opening.
    section([(90,62,7.5,14.3),(95,62,8.6,15.3),(140,62,8.4,15.3),
             (145,62,6.6,13.3)],metal,n=12,power=.57)
    for side in (-1,1):
        w.plate([(58,93),(68,93),(70,96),(70,140),(67,143),
                 (58,143),(55,139),(55,97)],3.3,silver,x=side*15,
                bevel=.3,rim='#dbdedb')
        w.plate([(58,97),(62,97),(62,138),(58,138)],1.3,'#84898b',
                x=side*17,bevel=.2)
        for v in (102,112,122,132):
            w.plate([(54,v),(57,v),(57,v+6),(55,v+7),(51,v+4),(51,v+1)],
                    2.5,dark,x=side*12.8,bevel=.15)
    w.plate([(59,94),(69,91),(90,93),(96.7,96),(96,102),
             (82,100),(73,105),(72,109),(63,109),(58,104)],
            22,olive_dark,bevel=.3,rim=olive_edge)
    for side in (-1,1):
        w.plate([(62,94),(70,93),(78,96),(73,101),(69,106),
                 (62,106),(60,102)],2.8,olive,x=side*11.8,
                bevel=.3,rim=olive_edge)
    w.plate([(75,103),(83,99.2),(93,100.1),(94,102),(82,101.3)],
            16,'#6d9f9b',bevel=.3)
    part('Machined silver guide rail and angled olive sight')

    # Narrow, sculpted main grip mounting into the lower receiver. It remains
    # a separate contoured casting with a setback on either broad face.
    w.plate([(37,143),(49,148),(52,157),(50,168),(44,182),
             (46,215),(45,244),(39,249),(30,242),(30,196),(34,166)],
            23,olive_dark,bevel=.37,rim=olive_edge)
    for side in (-1,1):
        w.plate([(35,167),(42,163),(49,168),(48,212),(44,236),
                 (38,243),(34,240),(33,194)],4.1,olive,
                x=side*11,bevel=.35,rim=olive_edge)
        w.plate([(37,175),(44,169),(51,174),(53,180),(53,204),
                 (49,209),(42,209),(38,205)],3.1,dark,
                x=side*13,bevel=.3)
        w.plate([(40,176),(44,172),(49,175),(50,180),(50,203),
                 (48,206),(43,206),(40,203)],2.0,'#76ad70',
                x=side*14.5,bevel=.3,rim='#b7d89d')
        w.plate([(43,176),(47,176),(47,202),(44,204),(43,202)],
                1.2,'#a0d697',mat='glow_green',x=side*15.4,bevel=.18)
        rod((40,235,side*12),(40,235,side*14),2.8,2.4,dark,n=8)
        rod((40,235,side*13.8),(40,235,side*14.35),1.5,1.5,metal,n=8)
        w.plate([(54,169),(61,173),(62,235),(60,242),(53,242),
                 (54,217)],2.3,edge,x=side*10.7,bevel=.25)
    # Silver cross-band spans the blue casing and the olive inset grip.
    section([(152,48,16,13.4),(155,48,17.7,15.3),(162,48,18.7,15.6),
             (171,49,16.8,14.5),(174,49,15.7,13.5)],metal,n=12,power=.58)
    for side in (-1,1):
        w.plate([(34,154),(45,153),(56,162),(64,166),(67,171),(64,176),
                 (57,176),(51,169),(44,164),(33,162)],3.1,silver,
                x=side*14.3,bevel=.25,rim='#dcdad2')
    part('Sculpted aft grip, green inset and silver locking band')

    # Flared stacked rear seat. Flat base and sculpted chamfers close the
    # rear view, with progressively larger dark rings from receiver to pad.
    section([(249,49,11.6,10.8),(254,49,13.1,11.8),(257,49,13.9,12.9)],
            deep,n=20)
    rows=[(255,49,13.5,12.2),(259,49,14,13.4),(263,49,14.8,14.1),
          (267,49,16,15.2),(272,49,17.2,16),(277.5,49,18.2,16.7),
          (279.5,49,17.8,16.5)]
    section(rows,dark,n=20)
    for v,ru,rx in [(260,14.3,13.6),(267,16.3,15.5),(274,17.7,16.6)]:
        section([(v,49,ru-.5,rx-.5),(v+.8,49,ru,rx),(v+2.5,49,ru,rx),(v+3.2,49,ru-.3,rx-.3)],'#62676a',n=20)
    section([(277.5,49,17.9,16.4),(279.6,49,17.8,16.4)],rubber,mat='rubber',n=20)
    part('Flared aft seat and closed rear pad')

    # Open guard and curved forward grip sit exactly around the source palm.
    # A compact padded heel is flared toward the lower left of the art.
    path([(36,100,0),(33,109,0),(34,118,0),(41,129,0),
          (43,140,0),(41,148,0)], [3.4,3.1,2.7,2.6,3.0,3.2],dark,n=12)
    path([(45,116,0),(43,123,0),(38.8,129,0)], [2.8,2.5,1.3],dark,n=10)
    w.plate([(37,108),(40,113),(35,119),(30,122),(23,130),
             (13,137),(6,139),(2,135),(2,119),(8,114),(18,115),
             (28,116),(33,112)],16,deep,bevel=.37,rim=edge)
    w.plate([(2,115),(8,114),(13,116),(14,129),(10,137),(5,138),(1,135),(0.8,122)],
            19.2,blue,bevel=.37,rim=edge)
    for side in (-1,1):
        w.plate([(13,117),(20,118),(27,117),(32,114),(35,114),
                 (33,120),(26,125),(20,130),(15,132),(12,126)],
                3,olive,x=side*7.3,bevel=.32,rim=olive_edge)
        w.plate([(14,119),(19,120),(24,119),(27,118),(28,121),
                 (24,125),(17,129),(14,126)],1.8,olive_dark,
                x=side*9.1,bevel=.3)
    path([(16,121,0),(21,121,0),(26.3,122.1,0),(30,121,0)],
         [5.7,5.9,5.5,4.1],rubber,mat='rubber',n=14)
    part('Open trigger guard, forward hand grip and flared heel')



