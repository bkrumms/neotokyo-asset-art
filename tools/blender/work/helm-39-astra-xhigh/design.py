"""Chrome Skull, helm/39. Coordinates from the front and right profile.

Front x=330 is center and y=666 is bottom of chin. Height 302, width 226,
orbital centers +/-47,183. Profile x=900 corresponds to z=0, y=341 to
chin. Height 332 and depth 324, normalized to the 302-pixel front view.
Sections in jaw-relative pixels before scaling by .00196 at the neck pivot

  Y   half-width   Z front    Z rear
 302       42         44        -58     cut crown
 278       84         90        -99     forehead break
 227      104        134       -133     brow
 182      101        139       -126     orbit
 160      113        159       -106     nasal tip and cheek wings
 125       94        143        -71     hinge
  94       53        149        -51     maxilla
  48       82        146        -52     mandible
   0       30        137        -53     chin

Cut silver-blue chrome planes around a sunken temple, ruby pin optics in
black machined orbits, skeletal jaw with an open side and a double rack of
teeth. The stepped occipital plate locks into a short black steel nape.
"""
import math
import bmesh

COVERS = 'head'

S=.00196
INK, SEAL, ONYX, SHADE='#050b17','#0d1624','#182333','#233648'
GUN, NAVY, STEEL, BLUE='#374b5d','#465f75','#597994','#779bb8'
ICE, PALE, GLINT, WHITE='#95bcd9','#b4d9f0','#d9f2ff','#edfaff'


def xyz(x,y,z):
    return (x*S,(y-3)*S,z*S)


def mirror(half):
    return [(-x,y,z) for x,y,z in half[:0:-1]]+half


def model(K, A, shell, part, w):
    K.R.MATERIALS['chrome']=(.28,.32,None,0)
    K.R.MATERIALS['socket']=(.52,.19,None,0)
    K.R.MATERIALS['ruby']=(.25,.10,'#ff0b07',1.12)

    def surface(rows,offset,cols,b=0,rim=PALE,wall=GUN,mat='chrome'):
        # The long broad faces carry different tints across the breaks in
        # curvature. Only the exposed perimeter has a narrow machined bevel.
        h,n=len(rows),len(rows[0])
        flat=[p for row in rows for p in row]
        inner=[tuple(a+d for a,d in zip(p,offset(p) if callable(offset) else offset)) for p in flat]
        faces=[]; colors=[]
        for j in range(h-1):
            for k in range(n-1):
                a=j*n+k
                f=[a,a+1,a+1+n,a+n]
                faces.extend([f,[i+h*n for i in f[::-1]]])
                c=cols if isinstance(cols,str) else cols[(j*(n-1)+k)%len(cols)]
                colors.extend([c,wall])
        loop=list(range(n))+list(range(n*2-1,h*n,n))+list(range(h*n-2,h*n-n-1,-1))+list(range(h*n-2*n,0,-n))
        for a,d in zip(loop,loop[1:]+loop[:1]):
            faces.append([a,d,d+h*n,a+h*n]);colors.append(wall)
        bm=bmesh.new()
        v=[bm.verts.new(xyz(*p)) for p in flat+inner]
        for i,f in enumerate(faces):
            bm.faces.new([v[k] for k in f]).material_index=i
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if b:
            edges=[bm.edges.get((v[loop[i-1]],v[k])) for i,k in enumerate(loop)]
            made=bmesh.ops.bevel(bm,geom=edges+[v[i] for i in loop],affect='EDGES',
                                 offset=b*S,segments=1,clamp_overlap=True)
            for f in made['faces']:
                f.material_index=len(colors)
        colors.append(rim)
        bmesh.ops.triangulate(bm,faces=bm.faces[:])
        verts,fs,tags=K.R.from_bmesh(bm)
        bm.free()
        K.R.piece(verts,fs,[colors[t] for t in tags],mat,'',False)

    def block(rows,cols,mat='chrome'):
        sections=[]
        for y,width,f,r,wf,wr in rows:
            pts=[(wf,f),(width,f-width+wf),(width,r+width-wr),(wr,r)]
            sections.append([xyz(x,y,z) for x,z in pts+[(-x,z) for x,z in pts[::-1]]])
        K.solid(sections,[cols] if isinstance(cols,str) else cols,'',mat,False)

    # The central dark housing stays back from the socket and temple cutouts.
    block([(111,54,76,-57,30,30),(145,73,97,-88,44,48),
           (186,84,100,-111,57,52),(225,86,100,-116,59,53),
           (273,70,74,-93,44,42),(292,40,38,-63,26,27)],SEAL,'socket')
    part('Recessed cranial housing')

    # Broad cut crown with two side planes falling into the temple.
    surface([mirror([(0,298,-82),(42,296,-82),(75,279,-90)]),
             mirror([(0,302,10),(42,302,10),(83,283,6)]),
             mirror([(0,299,46),(41,299,46),(82,280,87)])],
            (0,-20,0),[GUN,STEEL,BLUE,NAVY,NAVY,BLUE,ICE,STEEL],1,PALE,NAVY)
    # Recessed gasket following the three steps in the forehead plane.
    def ridge(g):
        return [mirror([(0,301,19+g),(40,301,19+g)]),
                mirror([(0,289,75+g),(40,289,70+g)]),
                mirror([(0,232,125+g),(37,235,121+g)]),
                mirror([(0,227,129+g),(35,229,125+g)])]
    surface(ridge(-4),(0,-10,-22),SEAL,1,GUN,SEAL,'socket')
    surface(ridge(0),(0,-8,-10),[NAVY,STEEL,BLUE,ICE,NAVY,BLUE],1.3,GLINT,NAVY)
    for s in (-1,1):
        def half(rows,colors,b=1.2,edge=PALE,wall=NAVY,off=(-10,0,-12)):
            surface([[(s*x,y,z) for x,y,z in r] for r in rows],(s*off[0],*off[1:]),
                    colors,b,edge,wall)
        half([[(42,301,19),(75,283,18),(83,278,12)],
              [(42,289,70),(80,276,87),(87,266,74)],
              [(40,237,120),(78,238,114),(92,226,92)],
              [(38,224,130),(81,226,121),(94,211,97)]],
             [STEEL,NAVY,ICE,BLUE,PALE,STEEL],1.1,GLINT,NAVY,(-9,-8,-16))
    # Sharp central lower edge, with a narrow polished front and dark underside.
    arch=[mirror([(0,225,128),(32,226,126),(43,234,120),(78,238,114)]),
          mirror([(0,217,140),(24,218,137),(34,222,137),(82,224,120)]),
          mirror([(0,197,150),(13,196,149),(33,207,142),(81,211,122)])]
    surface(arch,(0,-8,-16),[BLUE,ICE,PALE,ICE,BLUE,ICE,STEEL,BLUE,ICE,PALE,ICE,BLUE],1.1,WHITE,GUN)
    part('Cut crown and stepped chrome brow')

    def profile(s,outline,c,d,base,b=1.2,edge=ICE,mat='chrome'):
        # Profile art coordinates. An outward bevel preserves the chamfer at
        # the lower cut of the ear bracket in both side and rear projections.
        def f(u,v,x):
            # Tuck the upper run under the crown and recess the forward
            # returns behind the orbital rims.
            x-=.41*max(0,90-v)+.87*max(0,35-v)
            x-=.19*max(0,809-u)+.13*max(0,u-978)+.24*max(0,v-190)
            z=(u-900)*.91-.52*max(0,u-992)
            if u>935:
                z-=.73*max(0,52-v)
            return xyz(s*x,(341-v)*.91,z)
        # Machine only the exposed rim of each side panel.
        bm=bmesh.new()
        rear,front=[[bm.verts.new(f(u,v,t)) for u,v in outline] for t in (base,d)]
        bm.faces.new(rear[::-1]); cap=bm.faces.new(front)
        for i in range(len(outline)):
            bm.faces.new([rear[i-1],rear[i],front[i],front[i-1]])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        made=bmesh.ops.bevel(bm,geom=list(cap.edges)+front,affect='EDGES',
                             offset=b*S,segments=1,clamp_overlap=True)
        for p in made['faces']:
            p.material_index=1
        bmesh.ops.triangulate(bm,faces=bm.faces[:])
        v,fs,tags=K.R.from_bmesh(bm)
        bm.free()
        K.R.piece(v,fs,[edge if t else c for t in tags],mat,'',False)

    for s in (-1,1):
        # Hollow temple liner and the recessed rectangular vane inside it.
        profile(s,[(775,93),(847,41),(976,55),(1005,113),(967,178),
                   (803,181)],INK,85,47,1.7,SEAL,'socket')
        profile(s,[(808,106),(846,69),(955,77),(926,111),(926,154),
                   (871,151),(854,170),(815,164)],STEEL,92,58,2,ICE)
        profile(s,[(819,109),(849,72),(954,79),(926,111)],ICE,94,80,1.3,GLINT)
        profile(s,[(819,112),(924,115),(924,153),(871,150),(854,169),(824,162)],
                NAVY,94,79,1.3,BLUE)
        profile(s,[(933,122),(960,92),(985,121),(970,142),(960,128),(944,145)],
                GUN,94,74,2,STEEL)
        profile(s,[(935,131),(960,148),(952,160),(935,157)],STEEL,93,65,1.2,ICE)
        # Outer angular arch sweeps from the occiput to the brow.
        profile(s,[(757,90),(801,25),(896,11),(1009,35),(1064,126),
                   (1035,150),(986,129),(997,108),(967,70),(846,60),(813,99),
                   (815,163),(768,157)],STEEL,101,80,2.3,ICE)
        profile(s,[(759,90),(802,26),(825,37),(778,95),(781,156),(765,155)],
                NAVY,104,76,1.5,BLUE)
        profile(s,[(783,93),(829,37),(905,26),(990,45),(1035,103),
                   (1002,117),(970,69),(843,56),(805,99),(809,159),(787,157)],
                BLUE,105,82,1.7,GLINT)
        profile(s,[(787,96),(805,100),(808,159),(788,157)],GUN,105.5,84,1,ICE)
        profile(s,[(766,158),(810,161),(828,181),(854,188),(865,231),
                   (832,219),(785,193)],GUN,99,47,2.1,STEEL)
        profile(s,[(820,173),(852,181),(872,154),(958,160),(991,123),
                   (1036,143),(1051,188),(1015,214),(983,193),(884,173),
                   (866,194),(874,229),(859,222),(837,210)],STEEL,97,81,1.8,PALE)
    part('Hollow temple sockets and angled side arches')

    def turned(rings,bands,mat,cap):
        n=len(rings[0])
        v=[xyz(*p) for r in rings for p in r]
        faces=[list(range(n))]; cols=[INK]
        for j,c in enumerate(bands):
            for i in range(n):
                a=j*n+i; d=j*n+(i+1)%n
                faces.append([a,d,d+n,a+n])
                cols.append(c if isinstance(c,str) else c[i%len(c)])
        faces.append(list(range(len(v)-n,len(v))))
        cols.append(cap)
        K.R.closed_solid(v,faces,cols,mat,'',False)

    contour=[(14,186),(19,193),(33,201),(72,205),(80,191),
             (80,172),(71,161),(33,163),(21,169),(15,177)]
    for s in (-1,1):
        def socket(x,y,d):
            return (s*x,y,149-.39*x+d)
        def opening(radius,d):
            return [socket(47+(x-47)*radius,183+(y-183)*radius,d) for x,y in contour]
        rings=[opening(r,d) for r,d in [(1.25,-37),(1.25,-3),(1.19,2),(1.05,3),
                                        (1,0),(.97,-5),(.89,-6),(.83,-13)]]
        turned(rings,[NAVY,[ICE,STEEL,BLUE,NAVY,STEEL,ICE,GLINT,ICE,BLUE,STEEL],
                      [NAVY,STEEL,NAVY,GUN,STEEL,BLUE,ICE,PALE,BLUE,NAVY],
                      GLINT,GUN,ONYX,INK],'chrome',INK)
        # Cylinders are slightly canted out to stay visible at three quarters.
        def lens(r,d,n):
            return [socket(47+r*math.cos(math.tau*i/n),183+r*math.sin(math.tau*i/n),d)
                    for i in range(n)]
        turned([lens(r,d,12) for r,d in [(18,-19),(18,-7),(15.5,-5),(13.5,-5),(12,-7)]],
               [INK,GUN,ONYX,INK],'socket',SEAL)
        turned([lens(r,d,12) for r,d in [(13,-10),(13,-5),(10.4,-1),(7,1),(5,1),(4.5,0)]],
               ['#4a0c13','#5b1319','#991823','#cc2527','#420f19'],'chrome','#1f0a10')
        turned([lens(r,d,10) for r,d in [(3.9,-2),(3.7,1),(2.25,2)]],
               ['#dc1018','#ff4030'],'ruby','#fff0d6')
    part('Faceted orbital sockets, ruby collimators and pinlights')

    # Slender nasal bridge and the maxillary wings frame a hollow triangular
    # aperture. The septum stands well behind the polished leading edge.
    surface([mirror([(0,200,149),(9,199,148),(17,193,141)]),
             mirror([(0,186,150),(8,186,150),(14,185,145)]),
             mirror([(0,166,160),(7,166,159),(13,164,153)])],
            (0,0,-26),[STEEL,ICE,BLUE,STEEL,NAVY,BLUE,PALE,ICE],1.1,GLINT,NAVY)
    surface([mirror([(0,169,140),(7,169,140)]),
             mirror([(0,132,127),(27,132,125)]),
             mirror([(0,112,128),(18,112,127)])],
            (0,0,-39),[INK,SEAL,INK,INK],0,SEAL,INK,'socket')
    surface([mirror([(0,147,133),(1,146,133)]),mirror([(0,116,145),(3.6,116,144)])],
            (0,0,-20),[GUN,NAVY],.6,ICE,GUN)
    for s in (-1,1):
        half([[(7,166,159),(14,181,145),(28,163,138),(61,155,125),(74,147,113)],
              [(25,132,145),(29,133,146),(38,143,144),(53,139,130),(61,129,117)],
              [(20,119,147),(27,119,148),(37,119,146),(47,118,133),(55,114,116)],
              [(20,96,149),(28,96,148),(38,97,144),(48,98,132),(55,100,112)]],
             [STEEL,BLUE,ICE,PALE,ICE,ICE,BLUE,STEEL,GLINT,ICE,STEEL,NAVY],
             1.1,GLINT,GUN,(-1,0,-37))
        # Zygoma. Top crest catches the key light, then cuts back sharply.
        half([[(28,164,140),(55,161,133),(74,158,125),(85,174,116),(98,192,91)],
              [(40,154,140),(54,154,137),(77,153,134),(92,170,117),(105,179,72)],
              [(53,140,130),(63,134,135),(85,130,131),(99,154,113),(113,171,56)],
              [(59,131,117),(68,125,122),(83,121,119),(97,142,99),(107,155,57)]],
             [ICE,PALE,GLINT,STEEL,NAVY,STEEL,BLUE,ICE,GUN,SHADE,NAVY,STEEL],
             1.1,GLINT,GUN,(-14,0,-17))
    surface([mirror([(0,118,148),(22,118,147)]),mirror([(0,96,151),(22,96,149)])],
            (0,0,-38),[BLUE,PALE],1,GLINT,STEEL)
    part('Nasal bridge, hollow aperture and swept cheekbones')

    # Separate upper and lower racks on the same elliptical bite line.
    # Each tooth has a narrow root, rolled shoulders and a bright chamfer.
    bite=math.pi/14
    def gum(a,y,t):
        return (math.sin(a)*(56+t),y+6*(1-math.cos(a)),88+61*math.cos(a)+t*math.cos(a))
    surface([[gum(i*bite,y,-3) for i in range(-7,8)] for y in (102,49)],
            lambda p:(-p[0]*.42,0,-22),INK,0,INK,INK,'socket')
    for i in range(-7,7):
        for upper in [False,True]:
            a=(i+.50)*bite
            yc=82 if upper else 62
            high=8.6 if upper else 7.4
            def tooth(r,y):
                return [gum(a+b*bite*r,yc+y*high,t) for b,t in
                         [(-.44,-7),(-.44,-.9),(-.28,1),(.28,1),(.44,-.9),(.44,-7)]]
            rings=[tooth(.74,-1),tooth(1,-.72),tooth(.93,.52),tooth(.58,1)]
            if not upper:
                rings[0]=tooth(.75,-1)
            colors=[GUN,STEEL,ICE,BLUE,GUN,SEAL] if upper else [GUN,NAVY,BLUE,STEEL,GUN,SEAL]
            turned(rings,[NAVY,colors,PALE],'chrome',STEEL)
    part('Upper and lower machined dentition')

    # Square chin and a pair of long windowed jaw spars on separate hinges.
    surface([mirror([(0,53,149),(25,53,147),(38,55,141),(51,60,121)]),
             mirror([(0,48,149),(26,48,147),(38,51,141),(51,56,121)]),
             mirror([(0,11,145),(26,11,143),(38,11,131),(51,20,110)]),
             mirror([(0,0,137),(26,0,135),(34,3,126),(49,13,104)])],
            (0,0,-41),[STEEL,ICE,GLINT,PALE,ICE,STEEL,GUN,STEEL,BLUE,ICE,NAVY,STEEL,
                       SHADE,GUN,NAVY,STEEL,GUN,SHADE],1.4,GLINT,GUN)
    for s in (-1,1):
        # Projected profile positions follow the side view. As the jaw
        # advances the outer face narrows from the hinge towards the chin.
        def mandible(u,v,d):
            z=(u-900)*.91
            return xyz(s*(d-.33*z+.055*(208-v)),(341-v)*.91,z)
        jaw=[(906,188),(923,189),(932,215),(943,216),(971,191),(983,198),
             (955,230),(960,265),(1036,310),(1038,335),(917,290)]
        A.panel(mandible,jaw,STEEL,'',91,14,2.1*S,'chrome',PALE)
        A.panel(mandible,[(913,194),(922,194),(931,219),(945,219),(965,202),
                          (955,229),(958,268),(923,285)],BLUE,'',92,7,1.15*S,'chrome',ICE)
        A.panel(mandible,[(922,286),(958,270),(1027,311),(1035,334)],
                NAVY,'',92,7,1.1*S,'chrome',ICE)
        # Hinge housing bridges the small gap between the spar and cheek.
        profile(s,[(896,177),(921,170),(946,177),(948,206),(931,215),(907,206)],
                GUN,84,51,2,STEEL)
    part('Tapered articulated jaw and square chin')

    def axle(p,q,r,c,mat='chrome',segments=8,bevel=0):
        K.rod(xyz(*p),xyz(*q),r*S,r*S,c,'',mat,segments=segments,bevel=bevel*S)
    for s in (-1,1):
        axle((s*52,138,19),(s*89,138,19),12,SEAL,'socket',10,0)
        axle((s*76,138,19),(s*91,138,19),8.8,STEEL,'chrome',10,0)
        # Diagonal polished pistons, with a dark housing and short collars.
        for upper,lower in [((58,134,66),(52,29,101)),((65,127,41),(57,47,62))]:
            def point(t):
                x,y,z=[a+(b-a)*t for a,b in zip(upper,lower)]
                return s*x,y,z
            axle(point(-.05),point(1.05),4.4,ICE)
            axle(point(.02),point(.46),7,ONYX,'socket')
            axle(point(.40),point(.49),7.2,STEEL)
            axle(point(.72),point(1.05),6.4,GUN)
            axle(point(.67),point(.73),6.8,BLUE)
    part('Jaw pivots, rams and guide sleeves')

    # Stepped occipital shield with dark openings either side of the latch.
    spine=[mirror([(0,300,-58),(42,297,-60),(73,281,-76)]),
           mirror([(0,280,-100),(43,280,-99),(82,261,-89)]),
           mirror([(0,261,-121),(44,261,-119),(77,247,-97)])]
    surface(spine,(0,-10,30),[NAVY,STEEL,BLUE,NAVY,STEEL,BLUE,ICE,STEEL],
            1.2,PALE,NAVY)
    surface([mirror([(0,262,-121),(41,262,-120),(52,259,-115)]),
             mirror([(0,202,-138),(36,202,-136),(48,202,-131)]),
             mirror([(0,146,-125),(31,146,-123),(50,141,-115)]),
             mirror([(0,136,-113),(30,136,-111),(49,129,-94)])],
            (0,0,41),[STEEL,ICE,PALE,BLUE,NAVY,GUN,GUN,NAVY,SHADE,GUN,NAVY,GUN],
            1.3,PALE,GUN)
    for s in (-1,1):
        half([[(43,284,-100),(79,272,-77),(84,260,-61)],
              [(74,241,-116),(92,232,-116),(102,226,-99)],
              [(76,183,-124),(94,196,-111),(99,202,-93)],
              [(56,169,-126),(96,171,-114),(103,173,-88)],
              [(53,112,-91),(76,117,-82),(89,132,-64)]],
             [STEEL,NAVY,ICE,STEEL,NAVY,GUN,STEEL,NAVY],1.2,PALE,GUN,(-17,0,27))
        half([[(38,203,-132),(47,202,-132),(62,178,-126)],
              [(33,144,-125),(48,141,-121),(55,127,-113)],
              [(31,136,-113),(43,132,-111),(50,111,-91)]],
             [NAVY,STEEL,GUN,NAVY],1.3,BLUE,GUN,(-8,0,26))
    part('Occipital shield and nape closure')

    # The Citizen's neck remains attached to the torso during a cut. A dark
    # throat sleeve closes behind the rams while the outer spar stays open.
    block([(0,48,56,-53,31,31),(30,49,59,-53,31,31),
           (107,49,58,-49,31,31),(134,47,40,-65,30,31)],INK,'socket')
    for i,y in enumerate((5,28,51,74,97)):
        width=55-i
        rear=-58
        h=18
        block([(y,width-2,27,rear+2,31,32),(y+2,width,28,rear,32,33),
               (y+h-2,width,28,rear,32,33),(y+h,width-2,27,rear+2,31,32)],
              [ONYX,SHADE,GUN,SHADE,NAVY,SHADE,ONYX,GUN],'socket')
        surface([mirror([(0,y+h-1,rear-2),(29,y+h-1,rear-2)]),
                 mirror([(0,y+2,rear-2),(29,y+2,rear-2)])],
                (0,0,11),[GUN,SHADE],1,STEEL,INK)
    for s in (-1,1):
        axle((s*42,10,-34),(s*42,123,-34),4.5,GUN)
    part('Stacked black steel cervical bearings')
