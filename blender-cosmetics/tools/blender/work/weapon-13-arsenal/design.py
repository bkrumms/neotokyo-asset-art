# Super Shotgun (weapon/13), target 1.38 m. Source 87 x 300,
# palm (26.535,140.1). The generated sheet drops the rear brass extension;
# preserve its length and orange/gold horizontal banding from the source.
# Source register v, u range, half depth: 0..72: 22..75,12;
# 73..98: 20..85,14; 98..166: 4..86,15; 166..192: 36..84,13;
# rear extension 192..300: 41..71,11. The sheet narrow view confirms
# paired bored barrels and bevelled blue-gray receiver. Rear extension
# interpreted as a closed ribbed brass magazine with a central core.
# Recognizable twin silver steel barrels, muted red rail and blue receiver,
# and the long orange brass ribbed magazine.
import math

COVERS=None


def model(K,A,shell,part,w):
    w.s = 1.38 / w.art.h
    steel='#91989a'
    slate='#57656c'
    rim='#b3b7b4'
    deep='#2e3a42'
    blue='#355a6c'
    edge='#597689'
    burgundy='#744343'
    red='#aa706b'
    gold='#cd9246'
    groove='#855126'

    def p(u,v,x=0): return w.at(u,v,x)
    def d(v): return w.d(v)
    def rod(a,b,ra,rb,col,n=12,mat='steel'):
        K.rod(p(*a),p(*b),d(ra),d(rb),col,mat=mat,segments=n,bevel=.0014)
    def section(rows,col,n=16,power=1,mat='steel'):
        rings=[]
        for v,u,ru,rx in rows:
            ring=[]
            for i in range(n):
                c,s=math.cos(i*math.tau/n),math.sin(i*math.tau/n)
                ring.append(p(u+ru*math.copysign(abs(c)**power,c),v,
                            rx*math.copysign(abs(s)**power,s)))
            rings.append(ring)
        K.solid(rings,[col],mat=mat)
    def path(pts,rs,col,n=12,mat='steel'):
        radii=[d(r) for r in rs] if isinstance(rs,list) else d(rs)
        K.sweep([p(*a) for a in pts],radii,col,mat=mat,segments=n)

    def bore(u):
        # Continuous thick wall around a recessed actual opening. The dark
        # inner wall returns to the barrel plug 9 pixels below the lip.
        n=20
        rows=[(.4,10.2),(2.5,12),(7.5,12),(9.5,10.8),(9.5,7.2),
              (2.2,7.2),(.4,8.2)]
        verts=[p(u+r*math.cos(i*math.tau/n),v,r*math.sin(i*math.tau/n))
               for v,r in rows for i in range(n)]
        faces=[]; colors=[]
        for i in range(len(rows)):
            j=(i+1)%len(rows)
            for k in range(n):
                faces.append([i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k])
                colors.append('#293036' if i in (4,5) else (rim if i==0 else slate))
        K.R.closed_solid(verts,faces,colors,'steel','none',False)
        rod((u,9.2,0),(u,10.4,0),8,8,'#212729',n=16,mat='rubber')

    # Two silver barrels have a narrow black separating return and machined
    # side vent recesses. The lips match the dark steel front collars.
    for u in (35.7,62.5):
        bore(u)
        section([(8.8,u,11.5,11.5),(11,u,12.9,12.9),(17,u,12.9,12.9),
                 (20,u,11.8,11.8)],slate,n=16,power=.75)
        section([(17,u,11.8,11.8),(20,u,12.7,12.7),
                 (76,u,12.7,12.7),(83,u,11.7,11.7)],steel,n=16,power=.75)
        for side in (-1,1):
            w.plate([(u-5.8,19),(u+6.6,19),(u+9.7,22),(u+9.7,75),
                     (u+6.8,80),(u-6.6,80),(u-9.4,75),(u-9.4,23)],
                    2.7,'#929b9d',x=side*11.1,bevel=.33,rim=rim)
            w.plate([(u+4.1,23),(u+6.7,23),(u+7.4,74),(u+4.9,77)],
                    1.0,'#c0c3bd',x=side*12.5,bevel=.18)
    section([(7,49.5,3.5,6),(15,49.5,4.2,8.5),(75,49.5,4.4,8.5),
             (81,49.5,4.6,8)],deep,n=8,power=.65)
    for side in (-1,1):
        for v in (15,50):
            w.plate([(48,v),(51,v),(53,v+4),(53,v+26),(50,v+29),
                     (47,v+26),(47,v+4)],3.7,slate,x=side*10.8,
                    bevel=.3,rim='#7d858b')
            K.extrude([p(48.5,v+4),p(51,v+4),p(51.5,v+25),p(49,v+26),p(48,v+24)],
                      d(1.05),'#283138',mat='steel',bevel=.22,rim='#52636a',centre=side*d(12.9))
    part('Twin bored silver barrels, collar and vented separating rib')

    # Receiver breech assembly has the stepped slate hoop, broad blue
    # saddle and dark beveled underside tied to the trigger body.
    section([(73,49.6,23,13),(77,49.6,26,14.9),(83,49.6,26,14.9),
             (88,49.6,24,14.2)],slate,n=16,power=.61)
    section([(84,50,23.9,13.8),(90,50,29.2,15.8),(101,57,26.5,15.5),
             (168,57,25.8,15.7),(182,58,24.6,14.5),(189,57,20.1,12.6),
             (193,56,15.5,11)],blue,n=16,power=.63)
    w.plate([(25,83),(55,86),(61,100),(59,124),(47,137),(41,139),
             (38,122),(20,129),(10,124),(12,114),(18,106),(20,95)],
            25,deep,bevel=.34,rim=slate)
    for side in (-1,1):
        w.plate([(25,86),(49,84),(62,88),(67,95),(65,110),(55,114),
                 (40,111),(31,117),(19,117),(17,108),(20,95)],3.2,slate,
                x=side*13.6,bevel=.33,rim='#839299')
        w.plate([(50,79),(72,76),(79,79),(83,88),(83,96),(75,100),
                 (50,96),(46,90)],4,blue,x=side*12.5,bevel=.32,rim=edge)
        w.plate([(48,105),(67,105),(72,110),(73,170),(67,178),
                 (50,178),(43,171),(43,113)],4.0,blue,
                x=side*15.0,bevel=.31,rim=edge)
        w.plate([(50,113),(65,113),(68,117),(68,169),(65,173),
                 (50,173),(47,169),(47,117)],1.5,'#406679',
                x=side*16.9,bevel=.25,rim='#608091')
        w.plate([(43,101),(47,98),(50,103),(50,167),(46,171),(42,167)],
                2.4,slate,x=side*13.8,bevel=.3)
        w.plate([(74,96),(82,98),(85,104),(85,160),(82,166),(74,170),
                 (71,166),(71,101)],4.4,burgundy,x=side*13.0,
                bevel=.31,rim='#bb8781')
        w.plate([(77,101),(81,103),(82,106),(82,158),(80,162),
                 (76,164),(75,160),(75,105)],1.9,red,x=side*15.3,
                bevel=.28,rim='#c68e82')
        w.plate([(48,174),(66,173),(77,168),(81,172),(80,180),
                 (75,184),(54,190),(43,184),(42,179)],3.9,slate,
                x=side*11.7,bevel=.33,rim='#829197')
    part('Stepped blue receiver, thick slate breech and coral side rails')

    # Full gray heel socket and undercut trigger guard with the original
    # wine-colored cupped grip and blue insert.
    section([(181,57,20,12.8),(185,57,23,14),(190,55,20,12.8),
             (195,55,15,11.2)],slate,n=12,power=.65)
    path([(26,100,0),(18,106,0),(16,118,0),(21,128,0),
          (33,130,0),(41,124,0),(44,114,0)],[3.5,3.5,2.9,2.8,2.8,3,3.4],
         deep,n=10)
    path([(41,113,0),(36,118,0),(33,126,0)],[2.9,2.2,1.4],burgundy,n=10)
    w.plate([(33,110),(41,111),(45,119),(42,131),(32,141),(20,150),
             (10,155),(4,155),(1.5,149),(1,136),(6,131),(17,134),
             (23,132),(30,123)],17.8,burgundy,bevel=.35,rim='#9a6c6a')
    w.plate([(3,131),(9,131),(13,135),(13,149),(9,156),(4,158),
             (0.6,152),(0.6,137)],20,deep,bevel=.35,rim=slate)
    for side in (-1,1):
        w.plate([(13,137),(21,138),(30,131),(35,123),(39,124),(36,134),
                 (28,141),(18,148),(14,147)],3.8,blue,x=side*8.5,
                bevel=.31,rim='#6c8b94')
        w.plate([(18,139),(22,139),(27,136),(28,138),(25,141),(21,144),(18,143)],
                1.4,'#1b3037',x=side*10.3,bevel=.2)
    path([(16,142,0),(21,141,0),(26.5,140.1,0),(32,135,0)],
         [5.3,5.5,5.3,4.4],'#25282c',mat='rubber')
    part('Closed receiver heel and cupped trigger grip')

    # The source-specific orange extension is a long brass magazine with
    # alternating shaped rings, a stepped socket and a closed rear base.
    section([(191,55,12.8,10.4),(194,55,14,11.1),(298,55,13.2,10.8),
             (299.6,55,12.5,10.5)],groove,n=12,power=.7,mat='gold')
    # Row colors describe the dark floor and bright gold planes of each
    # transverse rib; pitch follows the tiny original icon's band count.
    rows=[(192,13.6,11.0,groove),(194,14.6,11.5,gold)]
    v=196
    while v<294:
        rows.extend([(v,14.2,11.3,gold),(v+.75,13.1,10.3,groove),
                     (v+1.5,13.1,10.3,groove),(v+2.3,14.2,11.3,gold)])
        v+=6.1
    rows.extend([(296.0,14.2,11.3,gold),(298.2,14.3,11.4,'#bf8a3b'),
                 (299.6,13,10.6,groove)])
    n=12
    verts=[]; faces=[]; colors=[]
    for v,ru,rx,col in rows:
        for k in range(n):
            a=k*math.tau/n
            c,s=math.cos(a),math.sin(a)
            tilt=1.4*c
            if v<194 or v>297:
                tilt*=.2
            verts.append(p(55+ru*math.copysign(abs(c)**.68,c),v+tilt,
                         rx*math.copysign(abs(s)**.68,s)))
    for i,(_,_,_,col) in enumerate(rows[:-1]):
        for j in range(n):
            faces.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
            colors.append(col)
    faces+=[list(range(n-1,-1,-1)),list(range((len(rows)-1)*n,len(rows)*n))]
    colors+=[gold,groove]
    K.R.closed_solid(verts,faces,colors,'gold','none',False)
    part('Full-length banded orange brass rear magazine')

