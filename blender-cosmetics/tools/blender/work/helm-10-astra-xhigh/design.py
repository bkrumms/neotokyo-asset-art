"""Deep Scan Optics, helm/10.

Front from (342,696), profile from (954,356), bench +Y up and +Z forward.
The 325 px body is 275 wide across transducers, 220 across cheek plates,
300 deep. Measurements in the two views, before 0.00190 scale to neck socket
at y=16 (y=0..325 -> -.0304.. .5871). Ring radius 92 splits the 84 front
and 96 profile readings. Blade tips reach x=202 and z=-255 at crown height.

    y    half width   front   rear
   325       39         66     -25    pilot lamp hood
   282       94        144    -110    forehead
   200      109        141    -145    temple / ear seat
   128      110        144    -145    cheek break
    61      106        143    -130    skirt
    32       92        141     -66    jaw return
     0       37        110      -5    chin

Petrol enamel bridge with upright mint optics and a recessed inverted U,
periwinkle steel transducers with a dogleg split, segmented silver aerials
swept aft and up. At the rear the stepped latch closes over a ribbed boot.
The blue-violet chin continues to a smaller three-port rear clasp.
"""
import math
import bmesh

COVERS = 'head'

S = .00190
INK, SEAL, LINER = '#0a1122', '#181f35', '#2a334d'
DEEP, TEAL, AQUA, LIGHT = '#104159', '#14617a', '#227992', '#53adc5'
BLUE, IRIS, CORNER = '#333e73', '#47568f', '#727fb3'
TITAN, SILVER, EDGE = '#7482ad', '#96a5cf', '#c8d8f6'
MINT = '#14f6d0'


def pos(x,y,z):
    return (x*S,(y-16)*S,z*S)


def face(x,y,d):
    return pos(x,y,d)


def back(x,y,d):
    return pos(x,y,-d)


def side(s):
    return lambda z,y,d:pos(s*d,y,z)


def bilateral(half):
    return half+[(-x,y) for x,y in half[::-1]]


def section(w,f,r,cf,cr):
    # Corner facets shared by the inner shell, cheek breaks and jaw.
    return bilateral([(w-cf,f),(w,f-cf),(w,r+cr),(w-cr,r)])


def model(K, A, shell, part, w):
    K.R.MATERIALS['mint_optics'] = (.30,.10,'#00d6a9',.47)

    def plate(f,points,c,top,base,b=2,mat='helm',edge=None):
        rim=edge or K.lighten(c,.16)
        if base<0 or top==146:
            # Both faces of the aerial and full crown crosspieces are visible.
            A.panel(f,points,c,'',top,top-base,b*S,mat,rim)
            return
        # Inset plates have a buried underside. Bevel the exposed contour only.
        bm=bmesh.new()
        rear,front=[[bm.verts.new(f(x,y,d)) for x,y in points] for d in (base,top)]
        bm.faces.new(rear[::-1])
        cap=bm.faces.new(front)
        for i in range(len(points)):
            bm.faces.new([rear[i-1],rear[i],front[i],front[i-1]])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bevel=bmesh.ops.bevel(bm,geom=list(cap.edges)+front,affect='EDGES',
                              offset=b*S,segments=1,clamp_overlap=True)
        for p in bevel['faces']:
            p.material_index=1
        bmesh.ops.triangulate(bm,faces=bm.faces[:])
        v,faces,tags=K.R.from_bmesh(bm)
        bm.free()
        K.R.piece(v,faces,[rim if tag else c for tag in tags],mat,'',False)

    def body(rows,c,mat='helm'):
        rings=[[pos(x,y,z) for x,z in section(*row)] for y,*row in rows]
        K.solid(rings,[c] if isinstance(c,str) else c,'',mat,smooth=False)

    # Sealed octagonal chassis. Keep the mouth well behind the forward cheek
    # returns. Both the optic bridge and the rear latch bed into this piece.
    body([(34,78,75,-68,26,22),(61,99,91,-125,42,37),
          (128,102,110,-137,45,41),(202,102,110,-137,45,41),
          (274,94,110,-112,36,33),(301,71,69,-80,25,21),
          (314,45,31,-43,15,15)],SEAL,'rubber')
    part('Pressure liner')

    # A forked face with a deep, chamfered return. The bridge projects beyond
    # both windows, which turn sharply inwards toward the temple plate.
    mask=bilateral([(56,282),(56,264),(30,238),(30,161),(56,134),
                    (56,61),(39,61),(39,108),(20,127)])
    under=bilateral([(56.3,281),(56.3,265),(28,239),(28,160),(56.3,133),
                     (56.3,62),(33,62),(33,106),(17,122)])
    plate(face,under,TEAL,140,87,1.2,'helm','#217289')
    plate(face,mask,TEAL,146,123,2.6,'helm',LIGHT)
    well=bilateral([(41,126),(42,63),(29,63),(29,99),(20,109)])
    plate(face,well,'#0a2436',127,81,2,'rubber','#1f4051')
    plate(face,bilateral([(38,112),(38,53)]),INK,105,74,1.7,'rubber')
    plate(face,bilateral([(29,105),(29,95)]),BLUE,116,91,1.7,'helm',IRIS)
    part('Optics bridge and recessed intake')

    for s in (-1,1):
        def window(x,y,d):
            return pos(s*x,y,d-.74*(x-30))
        plate(window,[(22,256),(59,270),(59,132),(22,151)],INK,140,82,1.2,'rubber',SEAL)
        plate(window,[(30,240),(55,264),(55,135),(30,160)],'#076054',142,131,1.7,'helm','#20aa9c')
        plate(window,[(32,237),(53,258),(53,141),(32,162)],'#07a192',143.5,135,1.5,'mint_optics',MINT)
        plate(window,[(34,235),(48,249),(48,150),(34,164)],'#00a58d',144.3,139,1.2,'mint_optics','#28dcc3')
        # The inner facets of both cheeks return towards the two outer planes.
        def inner(x,y,d):
            return pos(s*x,y,d-1.12*(x-55))
        plate(inner,[(54,278),(82,288),(82,158),(58,121),(54,127)],TEAL,125,70,2.1,'helm','#3893ae')
        plate(inner,[(55,126),(82,160),(82,62),(55,60)],TEAL,124,77,2.2,'helm','#3186a2')
    part('Cantilevered window seals and twin scan optics')

    # Consecutive side facets meet along the same measured X/Z edge. At y=128
    # the long cheek seam descends toward the front corner of the skirt.
    for s in (-1,1):
        f=side(s)
        def outer(x,y,d):
            return pos(s*x,y,d-1.32*(x-81))
        plate(outer,[(79,287),(103,271),(109,179),(82,185),(79,187)],
              '#1c5b74',96,54,1.9,'helm','#2a7894')
        plate(outer,[(80,183),(109,176),(109,93),(96,88),(77,61),
                     (58,61),(58,120),(80,151)],TEAL,96,54,2.2,'helm','#3f92ac')
        plate(outer,[(110,91),(110,70),(82,62),(97,87)],AQUA,96,58,1.7,'helm',LIGHT)
        # Profile fits the rear sweep of the temple clamp and hugs the rim.
        plate(f,[(-57,263),(-29,266),(52,260),(64,248),(64,188),
                 (42,185),(35,180),(-22,180)],TEAL,104,79,2.5)
        plate(f,[(0,175),(34,176),(40,181),(62,183),
                 (62,61),(47,61),(8,88),(-30,88),(-38,108)],
              TEAL,109.5,78,2.4,'helm','#3a8da5')
        plate(f,[(-34,84),(8,84),(43,60),(-10,60),(-34,72)],AQUA,111,77,1.8,'helm',LIGHT)
        # The upper cheek strip steps in and behind the overhead clamp.
        plate(f,[(42,283),(88,283),(92,274),(92,123),(66,151),(66,218),(42,218)],
              TEAL,81,49,2.2)
    part('Stepped cheeks and angled skirt inlays')

    # Faceted mandible, separate from the hanging face. The lower corners
    # tilt inward to clear the collar while the pads wrap back past the hinge.
    body([(1,59,106,-56,21,24),(7,74,116,-62,33,30),
          (26,92,132,-80,47,45),(56,102,134,-98,54,57),
          (62,96,122,-91,48,53)],[BLUE,'#26315b','#222c51',BLUE,'#27325b','#222c51',BLUE,IRIS])
    for s in (-1,1):
        f=side(s)
        plate(f,[(-54,66),(74,66),(94,58),(88,34),(19,34),
                 (4,14),(-18,14),(-54,42)],BLUE,97,57,3,'helm',CORNER)
        plate(f,[(19,30),(86,30),(81,12),(5,12)],IRIS,93,54,2,'helm',CORNER)
        def wing(x,y,d):
            return pos(s*x,y,d-1.08*(x-45))
        plate(wing,[(45,44),(80,53),(78,27),(47,8)],SEAL,137,98,1.7,'rubber')
        plate(wing,[(49,39),(77,48),(75,29),(51,12)],IRIS,139,113,1.8,'helm',CORNER)
    part('Mandible with articulated side returns')

    def ports(f,count,z,anchor):
        # Build the bezel as connected quad strips and sink each port into
        # its own well. One continuous dark sleeve sits behind the cutouts.
        width=43
        plate(f,bilateral([(34,58),(45,46),(43,8),(35,0)]),BLUE,z-9,anchor,2)
        plate(f,bilateral([(34,53),(41,44),(40,10),(34,5)]),INK,z-4,z-16,1,'rubber')
        v=[]; faces=[]; cols=[]
        def ring(section,d):
            indices=list(range(len(v),len(v)+len(section)))
            v.extend(f(x,y,d) for x,y in section)
            return indices
        def join(a,b,c):
            for i in range(len(a)):
                faces.append([a[i-1],a[i],b[i],b[i-1]])
                cols.append(c)
        def arc(l,r,b,t,bl,br,top):
            return [(l+bl,b),(r-br,b),(r,b+br),(r,t-br*top),
                    (r-br,t),(l+bl,t),(l,t-bl*top),(l,b+bl)]
        for i in range(count):
            p=(i-(count-1)/2)*(38 if count==2 else 22)
            l,r=2*width*i/count-width,2*width*(i+1)/count-width
            a=arc(l,r,1,52,7 if i==0 else 2,7 if i==count-1 else 2,1.2)
            if i: a[0],a[5],a[6],a[7]=(l+2,1),(l+2,52),(l,52),(l,1)
            if i<count-1:a[1],a[2],a[3],a[4]=(r-2,1),(r,1),(r,52),(r-2,52)
            outer=ring(a,z)
            lip=ring(arc(p-6.4,p+6.4,9,36,1.3,1.3,1),z)
            throat=ring(arc(p-5,p+5,10.4,34.6,.7,.7,1),z-2)
            base=ring(arc(p-5,p+5,10.4,34.6,.7,.7,1),z-9)
            join(outer,lip,BLUE)
            join(lip,throat,CORNER)
            join(throat,base,SEAL)
            faces.append(base); cols.append(INK)
            # A return from the bezel into the solid backing closes each tile.
            skirt=ring(a,z-13)
            join(skirt,outer,BLUE)
            faces.append(skirt); cols.append(BLUE)
        K.R.closed_solid(v,faces,cols,'helm','',False)
    ports(lambda x,y,d:pos(x,y,d+.46*(y-50)),2,147,92)
    ports(lambda x,y,d:pos(x,y,-d-.69*(y-50)),3,104,52)
    part('Twin intake and three rear exhaust ports')

    # Rear closure. The indigo compression channels are visible inside the
    # open lower end of the latch, above the chimney block.
    plate(back,bilateral([(67,268),(67,63),(47,57),(30,70)]),SEAL,136,91,2.5,'rubber')
    plate(back,bilateral([(34,265),(38,278),(65,278),(64,211),(40,211),(34,218)]),TEAL,145,85,2.3)
    for s in (-1,1):
        f=lambda x,y,d: pos(s*x,y,-d+.22*(x-35))
        plate(f,[(36,207),(65,207),(65,120),(65,59),(45,59),(45,90),
                 (32,103),(32,135),(36,148)],TEAL,148,106,2.3)
        plate(f,[(37,144),(64,117),(64,60),(46,60),(46,91),(32,105),(32,136)],DEEP,151,139,2)
        plate(back,[(s*x,y) for x,y in [(65,266),(79,263),(85,239),(84,70),(67,63)]],
              BLUE,136,87,3)
    plate(back,bilateral([(34,167),(34,112)]),DEEP,142,109,2)
    plate(back,bilateral([(30,116),(30,107)]),'#2a4556',143,113,1)
    plate(back,bilateral([(35,217),(39,212),(39,148),(34,138)]),TEAL,156,111,3,'helm','#4189a1')
    part('Boot and rear latch')

    # Rear spine and the stepped forward pilot lamp housing share the same
    # crown break. The front and rear indicators are separate tilted windows.
    plate(side(1),[(-141,238),(-109,302),(-65,321),(-39,322),(9,310),
                  (25,279),(14,255),(-35,242)],LINER,73,-73,4,'helm','#495576')
    body([(272,80,120,-7,22,15),(287,78,117,-3,22,16),
          (308,71,104,13,20,18),(315,51,91,25,16,15)],
         [TEAL,'#205670',TEAL,'#205670',TEAL,'#205670',TEAL,AQUA])
    plate(side(1),[(-32,298),(24,325),(75,325),(99,318),
                   (113,280),(38,281),(2,292)],TEAL,39,-39,3.8,'helm','#4497ad')
    plate(face,bilateral([(34,320),(47,283)]),TEAL,120,81,2.3)
    def lamp(x,y,d):
        return pos(x,y,d-.17*(y-282))
    plate(lamp,bilateral([(19,318),(25,281)]),DEEP,126,109,2)
    plate(lamp,bilateral([(15,314),(21,283)]),MINT,128,115,2,'mint_optics','#64ffdf')
    plate(back,bilateral([(27,321),(33,315),(35,266)]),TEAL,112,57,3)
    def tail(x,y,d):
        return pos(x,y,-d+.95*(y-266))
    plate(tail,bilateral([(32,296),(36,266)]),DEEP,148,97,2)
    plate(tail,bilateral([(29,293),(33,268)]),MINT,150,105,2,'mint_optics','#66ffe4')
    part('Stepped forehead cowl and pilot lamps')

    # Two-part temple braces socket over a raised black gasket. Narrow spine
    # and fork plates terminate at the upper edge of each driver housing.
    for s in (-1,1):
        f=lambda z,y,d:pos(s*(d+1.2-.045*(y-220)),y,z)
        plate(f,[(-66,254),(-65,280),(-36,304),(38,304),(70,275),
                 (70,215),(40,215),(9,248)],INK,109,53,3,'rubber',LINER)
        plate(f,[(-63,258),(-62,280),(-37,301),(-21,301),(-21,281),(-48,258)],
              IRIS,111,80,2.2,'helm',CORNER)
        plate(f,[(-43,257),(-17,281),(-17,301),(0,301),(0,280),(38,243),
                 (38,220),(29,220),(-7,257)],IRIS,111,74,2,'helm',CORNER)
        plate(f,[(3,301),(38,301),(61,276),(61,220),(42,220),(42,244),(3,282)],
              BLUE,111,79,2.3,'helm',CORNER)
        plate(f,[(42,302),(53,301),(75,275),(75,220),(64,220),(64,278)],
              BLUE,108,72,2,'helm','#5b679e')
    part('Indigo temple braces')

    # Machine a stepped transducer with a recessed face and a thick proud
    # indigo bezel. A single turned profile keeps the interfaces concentric.
    for s in (-1,1):
        def point(d,r,a):
            return pos(s*d,163+r*math.sin(a),-59+r*math.cos(a))
        steps=[(74,98,LINER),(79,101,LINER),(95,102,SEAL),(105,100,SEAL),
               (110,96,INK),(110,90,BLUE),(122,92,IRIS),
               (128,89,CORNER),(131,86,BLUE),(131,78,'#27305e'),
               (128,74,SEAL),(124,73,INK),(125,71,LINER),
               (132,69,TITAN),(136,64,IRIS)]
        n=32
        v=[point(d,r,i*math.tau/n) for d,r,c in steps for i in range(n)]
        faces=[list(range(n))]; cols=[INK]
        for j,(_,_,col) in enumerate(steps[:-1]):
            for i in range(n):
                a=j*n+i
                b=j*n+(i+1)%n
                faces.append([a,b,b+n,a+n])
                cols.append(col)
        faces.append(list(range(len(v)-n,len(v))))
        cols.append(SEAL)
        K.R.closed_solid(v,faces,cols,'helm','',False)
        f=side(s)
        # Curved withdrawal track behind the rim, visible from the nape.
        def track(r,count):
            return [(-59+r*math.cos(a),163+r*math.sin(a))
                    for a in [math.radians(121+118*i/count) for i in range(count+1)]]
        plate(f,track(107,11)+track(92,11)[::-1],LINER,92,68,1,'rubber','#353e58')
        def arc(start,end,n):
            return [(-59+64*math.cos(a),163+64*math.sin(a))
                    for a in [math.radians(start+(end-start)*i/n) for i in range(n+1)]]
        wide=arc(124,-54,18)+[(-42,122),(-59,122),(-76,154),(-63,184)]
        narrow=arc(128,302,18)+[(-44,118),(-61,118),(-81,154),(-68,184)]
        plate(f,wide,TITAN,140,130,2.3,'steel','#a4b4db')
        plate(f,narrow,'#626f99',142,131,2,'steel',SILVER)
    part('Stepped transducers and split steel covers')

    # A swept plane ties outward flare in front view to the long diagonal
    # in profile. The two engraved blade segments interlock over a tang.
    for s in (-1,1):
        f=side(s)
        plate(f,[(-131,188),(-111,205),(-94,185),(-99,165),(-119,157),(-134,170)],
              SEAL,147,122,3,'rubber',LINER)
        def fin(z,y,d):
            return pos(s*(138-.415*(z+104)+d),y,z)
        plate(fin,[(-118,165),(-213,254),(-220,285),(-191,269),(-105,190)],
              '#38435e',5,-5,1.8,'steel','#626b88')
        plate(fin,[(-120,156),(-137,168),(-166,197),(-178,208),(-178,226),
                   (-194,243),(-194,267),(-160,234),(-145,224),(-100,185),(-104,165)],
              TITAN,9,-7,2.8,'steel','#bdc9ea')
        def tip(z,y,d):
            return fin(z,y,d*(350-y)/125)
        plate(tip,[(-180,193),(-244,258),(-256,337),(-196,271),
                   (-196,241),(-180,224)],'#8797c1',10,-8,2.6,'steel',EDGE)
    part('Paired swept aerials and captured roots')
