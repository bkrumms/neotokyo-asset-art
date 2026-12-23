"""Reactor Breath Mask. The 77 x 85 icon determines the silhouette.
At -43 degrees the brow, lens, respirator and chin project to successively
different depths. Coordinates are (half width, distance from the crown,
forward reach) in pixel units, before converting to Citizen head space.

                    x        down       z
  spine             7          0       10
  brow centre       5         22       46
  temple return    32         30       16
  fold in lens     22         29       37
  jaw corner       34         45       17
  inlet vanes      10         65       49
  heel of hood     27         68      -24
  clipped chin      6         82       36
"""
import bmesh

COVERS = 'head'
S = .00686
INK, SOFT, SEAL, SLATE = '#07151a', '#112329', '#20363c', '#314c57'
IRON, STEEL, SILVER, RIM = '#496674', '#678793', '#96b2bb', '#d9ebed'
PINE, DEEP, LEAF, OLIVE = '#1e3917', '#355d20', '#4c7c2b', '#68953c'
LIME, LIGHT, TIP = '#87b650', '#b2d270', '#dee892'


def xyz(x,t,z):
    return (x*S*.915,(83-t)*S,z*S*.944)


def mix(a,b,u):
    return tuple(x+(y-x)*u for x,y in zip(a,b))


def mirror(half):
    return [(-x,t,z) for x,t,z in half[:0:-1]]+half


def model(K,A,shell,part,w):
    R=K.R
    R.MATERIALS['enamel']=(.40,.18,None,0)
    R.MATERIALS['seal']=(.59,.08,None,0)
    R.MATERIALS['titanium']=(.31,.34,None,0)
    R.MATERIALS['aqua']=(.22,.18,'#1cdfd4',.13)

    def mesh(points,faces,colors,mat,bevel=0,edge=None,loop=None):
        bm=bmesh.new()
        verts=[bm.verts.new(xyz(*p)) for p in points]
        for k,face in enumerate(faces):
            bm.faces.new([verts[i] for i in face]).material_index=k
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if bevel:
            edges=[bm.edges.get((verts[loop[k-1]],verts[v])) for k,v in enumerate(loop)]
            made=bmesh.ops.bevel(bm,geom=edges+[verts[i] for i in loop],
                                 offset=bevel*S,segments=1,clamp_overlap=True,affect='EDGES')
            for f in made['faces']:
                f.material_index=len(colors)
            colors.append(edge)
        bmesh.ops.triangulate(bm,faces=bm.faces[:])
        pts,fs,tags=R.from_bmesh(bm)
        bm.free()
        R.piece(pts,fs,[colors[t] for t in tags],mat,'',False)

    def plate(rows,offset,col,mat='enamel',bevel=0,edge=LIGHT,wall=PINE):
        h,n=len(rows),len(rows[0])
        points=[p for row in rows for p in row]
        base=[tuple(x+d for x,d in zip(p,offset(p) if callable(offset) else offset)) for p in points]
        faces=[]; colors=[]
        for j in range(h-1):
            for k in range(n-1):
                a=j*n+k
                f=[a,a+1,a+1+n,a+n]
                faces.extend((f,[i+h*n for i in f[::-1]]))
                colors.extend([col(j,k) if callable(col) else col,wall])
        loop=list(range(n))+list(range(2*n-1,h*n,n))+list(range(h*n-2,h*n-n-1,-1))+list(range(h*n-2*n,0,-n))
        for a,b in zip(loop,loop[1:]+loop[:1]):
            faces.append([a,b,b+h*n,a+h*n]);colors.append(wall)
        mesh(points+base,faces,colors,mat,bevel,edge,loop)

    def panel(f,poly,c,z,d,b=.3,edge=STEEL,mat='titanium'):
        A.panel(lambda x,t,k:xyz(*f(x,t,k)),poly,c,'',z,d,b*S,mat,edge)

    def block(rows,colors,mat='seal'):
        sec=[]
        for t,x,z,back,f,r in rows:
            half=[(f,t,z),(x,t,z-x+f),(x,t,back+x-r),(r,t,back)]
            sec.append([xyz(*p) for p in half+[(-w,t,d) for w,t,d in half[::-1]]])
        K.solid(sec,colors,'',mat,False)

    # The liner recedes well behind the side cheeks and the steep cut at the nape.
    block([(7,12,22,-14,8,8),(15,24,33,-22,13,15),(26,29,38,-29,15,16),
           (38,31,39,-33,16,18),(53,30,37,-32,17,16),(65,25,35,-21,13,13),
           (72,20,34,4,12,11),(79,13,33,17,8,9)], [SOFT,SEAL,INK,SOFT,INK,SEAL,SOFT,INK])
    block([(58,19,21,-17,12,11),(73,18,17,-14,11,11),(79,15,12,-13,10,9)], [INK,SOFT])
    part('Recessed liner and undercut neck seal')

    # Loft the hood from a transverse overhang down the back in one sweep.
    # Side edges turn vertically behind the visor and flare towards the nape.
    hood=[
        [(0,22,46),(6,22,45.6),(11,19,44),(18,15.8,40),(25,14,33),(30,14.2,24),(32,17,15)],
        [(0,18.3,45),(6,18,44.5),(11,16,43),(18,13.2,38),(25,11.6,30),(31.6,12.7,20),(34,18,11)],
        [(0,12.8,39),(6,12.7,38.5),(11,11.8,37),(19,10.5,31),(26,10,23),(32.3,12,14),(35,20,8)],
        [(0,7.5,29),(6,7.5,28),(11,7.8,27),(20,8.3,22),(27,10,15),(33,14,8),(35.6,25,7)],
        [(0,4.3,13),(6,4.6,13),(13,5.6,12),(21,7.8,9),(28.8,12,6),(34,19,3),(36,34,7)],
        [(0,4,-2),(7,4.4,-2),(14,6,-3),(22.6,9.4,-4),(30.5,15,-5),(35.8,26,-4),(36.8,41,11)],
        [(0,7.6,-17),(8,8,-17),(16,10,-17),(24,15,-17),(31.3,23,-16),(36,36,-11),(37,54,5)],
        [(0,15,-30),(9,15.5,-30),(17,18,-30),(25,24,-28),(32,33,-25),(36,47,-17),(36,62,-3)],
        [(0,26,-38),(9,26,-38),(19,29,-37),(26,34,-34),(32.4,43,-30),(35,56,-22),(34,66,-12)],
        [(0,40,-41),(10,40,-41),(19,41,-40),(26,46,-37),(31,53,-33),(32,63,-26),(30,68,-19)],
        [(0,58,-41),(10,58,-41),(18,58,-40),(23,59,-38),(27,62,-34),(28,67,-29),(26,69,-24)],
        [(0,64,-38),(8,64,-38),(14,65,-37),(18,66,-35),(21,67,-32),(22,68,-29),(21,69,-25)]]
    def lining(p):
        x,t,z=p
        return (-x*.123,(38-t)*.123,-z*.14)
    def paint(j,k):
        band=abs(k-5.5)-.5
        if j==0:return [LIME,LIME,LIME,LIME,OLIVE,LEAF][int(band)]
        if j<=2:return [OLIVE,OLIVE,LIME,OLIVE,LEAF,LEAF][int(band)]
        return [DEEP,LEAF,LEAF,LEAF,DEEP,LEAF][int(band)] if j<7 else DEEP
    # Let the brim lap cleanly over the brow seal.
    hood[0]=[(x+max(0,x-17)*.086,t,z+1.05+min(1.38,max(0,x-17)*.2)) for x,t,z in hood[0]]
    plate([mirror(row) for row in hood],lining,paint,'enamel',.5,LIGHT,PINE)
    for s in [-1,1]:
        # Wear strip down each side of the cowl, and a darker return at the hem.
        def tracks(k,u,v,first,last,d):
            return [[(s*(p[0]+d),(p[1]-37)*1.012+37,p[2]*1.012)
                     for p in [mix(row[k],row[k+1],f) for f in (u,v)]] for row in hood[first:last]]
        plate(tracks(4,.66,.78,3,11,.53),(-s*1.6,1,1),PINE,'seal',wall=PINE)
        plate(tracks(4,.78,.84,3,11,.58),(-s*1.6,1,1),OLIVE,wall=DEEP)
        plate(tracks(5,.85,1,4,11,.26),(-s*2,.2,0),DEEP,wall=PINE)
    part('Swept green cowl with low rear skirt and projecting brow')
    # Low dark raised crown and transverse heat exchanger slats.
    path=[(17.5,42,8),(11,39.4,9.2),(4,32,10.6),(-.35,22,11),(-1.4,9,11.5),(-.9,-4,11.5),
          (3,-19,11.5),(11,-32,11.5),(24,-41,11.4),(34,-43,10),(41,-43,9)]
    ridge=[mirror([(0,t,z),(.65*x,t+.13,z),(.84*x,t+.52,z*.992),(x,t+2,z*.95)]) for t,z,x in path]
    plate(ridge,lambda p:(-.08*p[0],7,-.134*p[2]),lambda j,k:[SLATE,STEEL,SEAL,SEAL,STEEL,SLATE][k],
          'titanium',.38,IRON,SOFT)
    for i in range(1,10):
        rr=[[(x,t-.32,z*1.011) for x,t,z in (mix(p,q,u) for p,q in zip(ridge[i-1][1:-1],ridge[i][1:-1]))] for u in (.06,.27,.78)]
        plate(rr,lambda p:(0,1.35,-p[2]*.051),lambda j,k:IRON if j==0 else SLATE,'titanium',.2,STEEL,INK)
    part('Recessed crown exchanger and titanium cross ribs')

    # Upper pane has a V cut into its leading edge. The lower pane steps
    # behind it, leaving a physical ledge and a thin polished reflection.
    top=[(0,27,44),(6,27,43.7),(10,25,42.8),(17,19,40.5),(22,18,37.3),(27,18,32),(31,20,24),(31,23,18)]
    fold=[(0,38.7,44.6),(6,38.7,44.2),(10.7,38.4,43.3),(18,32.3,41.1),(22.7,28.8,38),(27,28,33),(31.6,29,24.2),(32,30.7,18)]
    bottom=[(0,45,41.8),(5,45,41.5),(9.6,47.8,40.6),(15.2,45,39.3),(20,37.5,36.8),(24.7,35.6,32.4),(30.5,33.7,24),(31.4,31.9,18.2)]
    def move(row,dx=0,dt=0,dz=0):
        return [(x+dx*(x/31),t+dt,z+dz*(z/44)) for x,t,z in row]
    def inside(p):
        x,t,z=p
        return (-x*.14,0,-z*.13)
    # Pressure frame, with an inner seal around the glass.
    upper=[(0,21,45),(6,21,44.7),(11,18,43.2),(18,15,39.8),(24,13.8,33.6),(28,13.9,27),(31,14,21),(32,16,14)]
    lower=[(0,50.2,41),(6,50.4,40.6),(10,52,39.8),(17,49,38),(22,42,35.6),(27,40,30),(32,37.7,22),(33,35,14)]
    plate([mirror(move(r,-3.1,0,-4.2)) for r in [upper,fold,lower]],inside,INK,'seal',wall=INK)
    for rows in ([upper,move(top,1.2,-1,1.25),move(top,.2,.35,.48)],
                 [move(bottom,.18,-.3,.25),move(bottom,1,1,1),lower]):
        plate([mirror(r) for r in rows],inside,lambda j,k:(IRON if j==0 else SOFT) if rows[0]==upper else (SOFT if j==0 else IRON),
              'titanium',.32,STEEL,SOFT)
    for s in [-1,1]:
        f=lambda z,t,x:(s*x,t,z)
        panel(f,[(9,16),(16,13),(25,15),(23,19),(18,24),(18,32),(26,37),(24,40),(10,35),(8,29)],IRON,33.9,6,.6,STEEL)
        panel(f,[(12,18),(16,16),(22,17),(16,23),(15.8,29),(12,27)],INK,34.2,1,.22,SEAL,'seal')
        for j in range(3):
            panel(f,[(13+j*1.3,19-j*.35),(13.65+j*1.3,18.7-j*.35),(13.65+j*1.3,25-j),(13+j*1.3,25.4-j)],SLATE,34.45,.6,.08,IRON)
    part('Stepped steel window surround and temple vents')

    inset=move(fold,-.92,1,-1.25)
    bands=['#3db1af','#52c7c2','#68d9d2','#5ac7c4','#54c3bc','#66d6cd','#6ad6ce']
    plate([mirror(r) for r in [top,fold,move(fold,-.07,.36,-.11),inset,bottom]],inside,
          lambda j,k:bands[int(abs(k-6.5)-.5)] if j==0 else ['','#d0fffa','#12464d','#49b5b3'][j],
          'aqua',.16,'#adfff2','#193f4a')
    for s in [-1,1]:
        def flash(i,uv,c):
            a,b=top[i:i+2]
            d,e=fold[i:i+2]
            def on_glass(u,v,offset):
                x,t,z=mix(mix(a,b,u),mix(d,e,u),v)
                return (s*x*(1+offset/38),t,z*(1+offset/43))
            panel(on_glass,uv,c,.17,.4,0,c,'aqua')
        flash(3,[(.20,.06),(.51,.05),(.5,.99),(.18,.99)],'#b3fff1')
        flash(4,[(.0,.03),(.075,.05),(.07,.98),(0,.99)],'#225965')
        flash(5,[(.13,.11),(.79,.19),(.66,.65),(.17,.85)],'#b1f9f1')
        flash(2,[(.04,.60),(.72,.05),(.94,.10),(.17,.92)],'#a1f1e9')
        flash(1,[(.12,.78),(.8,.11),(.87,.16),(.22,.87)],'#8de5dd')
    part('Two level aqua shield with folded shelf and prismatic reflections')

    # Wrap each cheek from below the lens to the side of the intake.
    for s in [-1,1]:
        jaw=[
          [(34.3,36,11),(34.1,38,16),(32.2,40,24),(28,43,31.7),(23,46,36.5),(18,50,39)],
          [(35.9,41,10),(35.8,42,16),(34.5,45,24),(30.2,48,32.3),(24.6,51,36.8),(19,54,39)],
          [(36,49,8),(36,50,15),(34.7,54,22.8),(30,58,30.8),(24,61,35.8),(19,64,38)],
          [(35.5,55,7),(35,57,13),(33,62,21),(28.8,67,28),(23,70,32.8),(18,74,36)],
          [(32.6,58,6),(32.2,60,13),(30,65,21),(26,70,28),(21,73.4,32.8),(16,76,35)]]
        def side(rows):
            return [[(s*x,t,z) for x,t,z in row] for row in rows]
        for row in jaw:
            x,t,z=row[-1]
            row[-1]=(x-1.2,t,z-2.6)
            x,t,z=row[-2]
            row[-2]=(x-.65,t,z-1.35)
        plate(side(jaw),lambda p:(-s*6,-.5,-3),lambda j,k:([LEAF,OLIVE,OLIVE,LIME,LIME] if j==0 else
             [DEEP,LEAF,LEAF,LEAF,DEEP] if j==3 else [OLIVE,LIME,LIME,LIME,LEAF])[k],
             'enamel',.65,LIGHT,PINE)
        def stripe(rows,u,v,c,dx=.36):
            a,b=jaw[rows:rows+2]
            r=[[(s*(x+dx),t,z+dx*.53) for x,t,z in (mix(p,q,k) for p,q in zip(a,b))] for k in (u,v)]
            plate(r,(-s*1,0,-1),c,'enamel',wall=DEEP)
        stripe(0,.87,1,PINE)
        stripe(1,0,.064,TIP)
        stripe(2,.75,.91,TIP)
        stripe(2,.91,1,DEEP)
        stripe(3,.67,1,PINE)
        f=lambda z,t,d:(s*d,t,z)
        panel(f,[(7,38),(12,36),(16,38),(12,44),(11,51),(7,52),(4,48)],DEEP,36.7,4,.5,OLIVE,'enamel')
        panel(f,[(7.5,40),(11.6,39),(10,43),(9,48),(7,49),(6.4,46)],SOFT,36.93,1,.22,PINE,'seal')
        for j in range(4):
            panel(f,A.rect(9.34-.36*j,41+j*1.85,2.65,.76),SLATE,37.19,.71,.10,STEEL)
    part('Diagonal lime jaw plates with cut vents and double edge stripes')
    # Twin recessed filter ducts. The dark channel is set below the silver
    # rim and each intake vane turns round the side towards the jaw.
    front=lambda x,t,z:(x,t,z)
    block([(46,13,40,20,8,9),(52,22,42,16,9,13),(62,22,42.7,10,9,12),
           (72,19,41,14,10,11),(77,15,40,17,9,9),(82,10,36,21,6,7)],
          [SLATE,SEAL,SEAL,SOFT,SEAL,SEAL,SLATE,IRON],'titanium')
    for s in [-1,1]:
        cheek=lambda u,t,d:(s*(14.34+.824*u+.566*d),t,41.38-.566*u+.824*d)
        outline=[(-8,55),(2,48),(10,48.7),(13.6,52.5),(12.1,63),(8.5,73),(2.5,75.1),(-3.7,72.2),(-7,67)]
        panel(cheek,A.shrink(outline,1.09),SOFT,.6,6,.53,SLATE,'seal')
        panel(cheek,outline,SILVER,2.25,4,.71,RIM)
        aperture=[(-5.3,56.3),(2.5,51.4),(8.2,52.1),(10.2,54.6),(8.8,62.6),(6.1,70.7),(2,72),(-1.8,70),(-4.4,65)]
        panel(cheek,A.shrink(aperture,1.06),SLATE,2.4,2,.25,IRON)
        panel(cheek,aperture,INK,2.57,1.3,.19,SEAL,'seal')
        for j in range(6):
            t=54.5+2.69*j
            u=7.4-max(j-1,0)*.68
            panel(cheek,[(u-5,t+1.3),(u,t-.4),(u-.3,t+1.2),(u-5.55,t+2.75)],SEAL,2.96,.83,.14,SLATE)
    part('Split silver respirator wings and black filter ducts')

    nose=[(-9,48.5),(-5,45),(5,45),(9,48.5),(6.4,54.6),(0,56),(-6.4,54.6)]
    panel(front,nose,SEAL,43.3,5,.65,SLATE,'seal')
    panel(front,A.shrink(nose,.84),IRON,44.6,3,.82,STEEL)
    intake=[(-6,53.5),(6,53.5),(10.3,58),(10,68),(6,75),(-6,75),(-10,68),(-10.3,58)]
    panel(front,intake,SLATE,44.8,5,.97,IRON)
    panel(front,A.shrink(intake,.94),INK,45.6,3,.6,SEAL,'seal')
    for s in [-1,1]:
        rail=[(6,53.7),(10.7,58),(10.4,68),(6.1,75),(4.7,73.7),(8.5,67.7),(8.7,59),(5,55)]
        panel(front,[(s*x,t) for x,t in rail],STEEL,46.3,3.2,.45,SILVER)
    for i,(t,width,h,z) in enumerate([(54,6.2,3.4,48),(58.4,9,2.55,49.1),(62.2,9.4,2.45,49.6),
                                      (66,9,2.45,49.5),(69.6,7.65,2.3,48.5),(73,5.5,1.8,47.2)]):
        def vane(dt,dz):
            return mirror([(0,t+dt,z+dz),(.62*width,t+dt-.18,z+dz-.3),(width,t+dt-1,z+dz-2.75)])
        plate([vane(0,-.64),vane(.55,0),vane(h-.36,0),vane(h,-.6)],(0,0,-4.5),
              lambda j,k:[RIM,SILVER,IRON][j],'titanium',.14,RIM,SLATE)
    plate([mirror(r) for r in [[(0,74,42),(7,73.6,41.7),(15.4,71,37),(19,66,34)],
                               [(0,77.8,41.1),(7,77,40.8),(14,74.9,37),(18,71,33)],
                               [(0,81.6,37),(6.5,81.5,36.4),(11,79.8,34),(15,76,30)]]],
          (0,-.55,-4.6),lambda j,k: (IRON if j==0 else SLATE) if 1<=k<=4 else SEAL,
          'titanium',.37,STEEL,SOFT)
    part('Clipped graphite chin and six curved titanium louvres')

    back=lambda x,t,d:(x,t,-d)
    panel(back,[(-10,35),(10,35),(13,40),(13,59),(8,65),(-8,65),(-13,59),(-13,40)],PINE,42,5,.8,LEAF,'enamel')
    panel(back,[(-8,36),(8,36),(10,39.5),(10,59),(6.5,63),(-6.5,63),(-10,59),(-10,39.5)],SLATE,43.5,4,.78,STEEL)
    panel(back,[(-5,41),(5,41),(7,43),(7,56),(5,58),(-5,58),(-7,56),(-7,43)],INK,43.9,1.7,.4,SOFT,'seal')
    for i in range(6):
        panel(back,A.rect(0,43.32+i*2.36,11.7,1.16),IRON,44.35,1.15,.26,SILVER)
    for s in [-1,1]:
        side=lambda x,t,d:(s*(20+x*.86+d*.5),t,-39.8+x*.5-d*.86)
        shape=[(-3,44),(4,46),(7,52),(6,60),(-1.5,59),(-4,56)]
        panel(side,shape,DEEP,1.6,6,.5,OLIVE,'enamel')
        panel(side,A.shrink(shape,.79),SOFT,1.94,1.4,.29,SLATE,'seal')
        for j in range(4):
            panel(side,A.rect(.4+j*.57,48.9+j*2.45,4.25+.2*j,.98),SLATE,2.35,1.36,.17,IRON)
    part('Rear service hatch and flanking purge vents')
