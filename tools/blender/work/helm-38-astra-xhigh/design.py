"""Carved Totem, helm/38. Work in the 118-pixel vertical scale of the icon.
The face is a tall slab, the return on each side is a pair of mitred panels.
At the icon angle only the near chamfer and its deeply routed spiral show.
                   x       y from crest      front     back
   tall pegs      14             0            33       -22
   brow           19            50            38       -25
   temples        32            60             8        -8
   eyes           10            63            32
   arrowhead       7            85            41
   lower notch    22            99            25       -16
   split jaw       9           117            32
"""
import math
import random
import bmesh

COVERS = 'head'
S=.00548
CHAR, DARK, ROOT, BARK='#20120e','#392016','#522d1a','#744023'
CEDAR, OAK, TAN, HONEY='#90502a','#a36838','#b8814b','#c69255'
GOLD, LIGHT, IVORY='#d5a567','#e3b973','#f4d599'
WOOD='Oiled cedar'
HOLE='Charred socket'
GLOW='Azure crystal'


def model(K,A,shell,part,w):
    R=K.R
    R.MATERIALS[WOOD]=(.62,.025,None,0)
    R.MATERIALS[HOLE]=(.64,.07,None,0)
    R.MATERIALS[GLOW]=(.22,.08,'#14d6ff',1.45)
    rng=random.Random(38)

    def point(x,y,z):
        return (x*S,(114-y)*S,z*S)

    def front(x,y,d):
        return (x,y,d)

    def rear(x,y,d):
        return (-x,y,-d)

    # Bisect the visible face of a plank along its grain before triangulating.
    # Each shaving takes its own shade. The grooves and rims are real depth.
    def carve(f,poly,c,h,depth,b=.48,edge=HONEY,mat=WOOD,grain=0):
        bm=bmesh.new()
        n=len(poly)
        base,face=[[bm.verts.new((x,y,d)) for x,y in poly] for d in [h-depth,h]]
        bm.faces.new(base[::-1])
        top=bm.faces.new(face)
        top.material_index=1
        for k in range(n):
            bm.faces.new([base[k-1],base[k],face[k],face[k-1]])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if b:
            cut=bmesh.ops.bevel(bm,geom=face+[bm.edges.get((face[i-1],face[i])) for i in range(n)],
                 affect='EDGES',offset=b,segments=1,clamp_overlap=True)
            for p in cut['faces']:p.material_index=2
        colors=[ROOT if mat==WOOD else c,c,edge]
        if grain:
            x0=min(x for x,y in poly)
            x1=max(x for x,y in poly)
            u=x0+rng.uniform(.36,1)*grain
            while u<x1-.24:
                faces=[p for p in bm.faces if p.material_index==1]
                edges={e for p in faces for e in p.edges}
                verts={v for e in edges for v in e.verts}
                bmesh.ops.bisect_plane(bm,geom=faces+list(edges)+list(verts),dist=.0001,
                                      plane_co=(u,0,h),plane_no=(1,.009,0))
                u+=rng.uniform(.39,1.55)*grain
            for p in bm.faces:
                if p.material_index!=1:continue
                v=rng.uniform(.90,1.073)
                p.material_index=len(colors)
                colors.append('#'+''.join('%02x'%min(255,int(int(c[i:i+2],16)*v)) for i in (1,3,5)))
        for v in bm.verts:
            v.co=point(*f(*v.co))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bmesh.ops.triangulate(bm,faces=bm.faces[:])
        v,fs,tags=R.from_bmesh(bm)
        bm.free()
        R.piece(v,fs,[colors[i] for i in tags],mat,'',False)

    # Short bark checks taper to a point at both ends.
    def check(f,x,y,d,length,width,c=BARK):
        carve(f,[(x,y),(x+width*.57,y+length*.39),(x+width*.32,y+length*.48),
                 (x+.18,y+length),(x-width*.49,y+length*.48)],c,d+.056,.36,0,c)

    # A dark joint between staves, cut back below both cheeks.
    sections=[]
    for y,x,z,b,w,r in [(10,17,25,-18,12,10),(21,25,25,-22,16,14),
                        (51,29,26,-23,14,13),(81,29,26,-23,14,13),
                        (92,25,24,-20,14,12),(98,19,20,-12,12,10)]:
        ring=[(w,z),(x,z-x+w),(x,b+x-r),(r,b)]
        sections.append([point(i,y,j) for i,j in ring+[(-a,b) for a,b in ring[::-1]]])
    K.solid(sections,[DARK,ROOT,CHAR,DARK],'',WOOD,False)
    part('Recessed timber core with cutaway base')
    # Cut a square spiral into each side board. The log behind the spiral
    # forms the floor of the groove. Two bevels catch light at every turn.
    for s in (-1,1):
        for sign in (1,-1):
            def wing(x,y,d):
                # Shear the engraving with the upswept top of the panel.
                return (s*(18+.5*x+.866*d), y+x*(.47-y*.0036),
                        sign*((27 if sign==1 else 23)-.866*x+.50*d))
            shape=[(0,13),(27,18),(29,21),(29,68),(30,73),(30,86),(27,89),(0,100)]
            carve(wing,shape,DARK,1.5,6,.4,BARK)
            carve(wing,[(0,13),(27,18),(29,20),(29,62),(0,67)],BARK,1.92,1.5,.23,CEDAR)
            spiral=[(.6,13.4),(26.5,18.4),(28.6,20.3),(28.6,61.3),(.6,66.45),
                    (.6,22.3),(22.2,25.1),(22.2,54.9),(7,57),(7,32.1),
                    (16.4,33.3),(16.4,48.3),(12.2,48.8),(12.2,39.9),(10.7,39.6),
                    (10.7,51.1),(18,50.4),(18,31.4),(5.45,30),(5.45,59.4),
                    (23.95,56.9),(23.95,23.3),(.6,20.25)]
            carve(wing,spiral,OAK,3.35,2.2,.44,TAN,grain=1.45)
            carve(wing,[(.7,68.9),(28.9,63.7),(29,69.6),(30.5,73.5),(30.5,85.3),
                         (26.4,89.6),(.7,99.8)],BARK,2.45,2,.44,CEDAR)
            lower=[(1.1,69.4),(28.7,64.5),(28.7,69),(31,73.6),(31,85),
                   (26.6,89),(1.1,99.1),(1.1,76),(25.3,71.9),(25.3,83.6),
                   (7,90.5),(7,81),(18.7,79),(18.7,82.6),(10,85),(10,86.55),
                   (20.4,83.5),(20.4,77.1),(5.35,79.4),(5.35,92.9),
                   (26.9,84.9),(26.9,70.2),(1.1,74.3)]
            carve(wing,lower,CEDAR,4.08,2.7,.42,TAN,grain=1.4)
            check(wing,3.2,36,3.35,14,.43)
            check(wing,8.5,24.3,3.35,3.9,.5)
            check(wing,26.1,39,3.35,18,.38)
            check(wing,19.7,86.5,4.08,3.9,.41,ROOT)
        # Fill the triangular roof return with overlapping end-grain strips.
        # The lowest tongue sits behind the tip of the spiral joint.
        slope=lambda x,y,d:(s*(16+(y-8)*.56+d),y,x+1.8)
        carve(slope,[(-19,8),(19,8),(19,14),(3,33),(-3,33),(-19,14)],
              ROOT,1.76,5.1,.5,BARK)
        for j in range(3):
            y=8.7+5.6*j
            a,b=[min(18,30-t*.88) for t in (y,y+5.05)]
            carve(slope,[(-a,y),(a,y),(b,y+5.05),(-b,y+5.05)],
                  CEDAR if j==1 else OAK,2.4,2.7,.4,TAN,grain=2.1)
        # Place the tenon behind the mitre so it clears the rear engraving.
        outside=lambda x,y,d:(s*d,y,x+1.95)
        carve(outside,[(-3,32),(3,31),(5,38),(5,87),(3,93),(-3,92),(-5,87),(-5,37)],ROOT,29.8,7,.48,BARK)
        carve(outside,[(-1.5,32),(1.5,32),(1.5,90),(-1.5,90)],CEDAR,31.35,5,.45,TAN,grain=1)
    part('Mitred return boards with four pairs of recessed spiral cuts')

    # Carved, overlapping wooden feathers behind the tall horned staves.
    for sign in (1,-1):
        z=30 if sign==1 else 25
        plane=front if sign==1 else rear
        carve(plane,[(-19,14),(-14,5),(14,5),(19,14),(19,55),(-19,55)],ROOT,z,9,.54,BARK)
        for s in (-1,1):
            f=lambda x,y,d:plane(s*x,y,d)
            for j in range(5):
                top=5.6+7.26*j
                carve(f,[(3,top),(11,top-.14 if j==0 else top-5.2),(11,top+1.21),
                         (3.2,top+6.29)],TAN if j%2==0 else OAK,z+1.9,3,.46,HONEY,grain=1.4)
            carve(f,[(.18,5),(3.2,5),(3.7,41.9),(.16,48.2)],HONEY,z+3.3,4.15,.48,GOLD,grain=1)
            carve(f,[(10,2),(10.7,.4),(14.65,.4),(15.5,2.15),(15,13),
                     (14.6,38),(12.6,46),(10,48.1),(8.6,40)],TAN,z+4.52,9,.81,LIGHT,grain=1.22)
            carve(f,[(9.7,1.8),(10.5,.1),(15.1,.1),(15.75,1.45),(15.6,4.4),(9.7,4.5)],HONEY,z+4.85,9.4,.5,GOLD,grain=1.1)
            carve(f,[(15.5,13.1),(19,13.9),(20.4,41),(18,49),(14.6,47),(15.2,38)],
                  OAK,z+1.3,5,.59,HONEY,grain=1.3)
            check(f,12.8,9.7,z+4.52,19,.44)
            check(f,11.4,31,z+4.52,7,.22,GOLD)
            check(f,1.84,11,z+3.3,17,.33)
    for j in range(7):
        lid=lambda x,y,d:(x,d,y)
        carve(lid,A.rect(0,-15+j*6.15,27 if j in (0,6) else 33,5.82),BARK if j%2 else CEDAR,11.4,5.8,.46,OAK,grain=2.4)
    part('Cut staves, herringbone crown and tenoned roof')
    # Solid wood beneath the mask, with eye hollows well behind the brow.
    carve(front,[(-18,43),(18,43),(19,77),(16.6,104),(9,115),(-9,115),(-16.6,104),(-19,77)],
          ROOT,28.8,11,.79,BARK)
    eye=[(2.6,62),(10.4,54.7),(15.5,54),(19.3,60),(18.3,67),
         (12.3,70.8),(5,69.4),(2.6,67)]
    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,d)
        carve(f,A.shrink(eye,1.23),DARK,31,7,.7,BARK)
        carve(f,A.shrink(eye,1.045),'#08171a',31.55,2.4,.65,'#132729',HOLE)
        carve(f,A.shrink(eye,.79),'#031219',31.98,1.75,.46,'#14383d',HOLE)
        def jewel(r):
            return [(10.6+r*math.sin(math.tau*j/6),62.65+r*math.cos(math.tau*j/6)) for j in range(6)]
        carve(f,jewel(3.6),'#123a49',32.39,1.1,.55,'#205467',HOLE)
        carve(f,jewel(2.16),'#19d6e8',32.96,1,.46,'#00aabf',GLOW)
        carve(f,jewel(1.19),'#86faff',33.28,.71,.32,'#6bf6ff',GLOW)
        # Cheek rim leads from the top corner of the eye down to the nose.
        carve(f,[(15.8,54),(19.1,51),(21.1,57.4),(20.7,68.4),(12.6,74.7),
                 (5,73.1),(2,69.3),(3,67.2),(6.5,69),(12.5,69.7),(17.2,66.5),
                 (18,60.7)],TAN,34.7,7,.7,GOLD,grain=1.45)
        carve(f,[(11,51.7),(17.8,46),(20.8,45.6),(19.8,52.6),(14.4,56.1)],
              HONEY,35.7,6,.6,LIGHT,grain=1.4)
        carve(f,[(4.3,74),(10,74.8),(8,79.2),(6.8,80.5),(4.3,82.4)],
              CEDAR,32.6,5,.61,TAN,grain=1.2)
        carve(f,[(11,75.8),(19.5,70),(19.1,90.5),(12,86.4),(8,82.7),(10,80.7)],
              OAK,32.8,5,.68,HONEY,grain=1.22)
    part('Underbrow hollows, blue crystal cores and carved cheek ledges')

    # Three projecting concentric arches under the forked crest.
    arch=[(-14.7,54),(-9.4,46.5),(-5,43),(5,43),(9.4,46.5),(14.7,54),
           (10.5,56.3),(4.1,49.8),(-4.1,49.8),(-10.5,56.3)]
    carve(front,arch,TAN,36.65,9,.69,GOLD,grain=1.47)
    carve(front,[(-10.3,56.8),(-4,50.8),(4,50.8),(10.3,56.8),(5.8,59.5),(2.8,56.3),
                 (-2.8,56.3),(-5.8,59.5)],HONEY,37.5,10,.65,LIGHT,grain=1.29)
    carve(front,[(-5.7,60.2),(-2.65,57.1),(2.65,57.1),(5.7,60.2),(3,63),(-3,63)],
          TAN,38.6,10,.59,GOLD,grain=1.05)
    arrow=[(-3.1,61.8),(3.1,61.8),(3.55,81.7),(5.68,79.7),(8.42,83.3),
           (0,98.9),(-8.42,83.3),(-5.68,79.7),(-3.55,81.7)]
    carve(front,arrow,BARK,36.15,8,.57,TAN)
    carve(front,A.shrink(arrow,.953),HONEY,39.4,4.1,.94,LIGHT,grain=1.26)
    check(front,1.19,67.3,39.4,16,.38,OAK)
    check(front,-1.7,80.2,39.4,10,.24,LIGHT)
    part('Layered wooden brow and long arrow nose')

    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,d)
        carve(f,[(8.4,84.5),(18.5,92),(17.2,108.8),(12.3,112),(11.4,97),(5.67,91)],
              TAN,32.2,7,.66,GOLD,grain=1.59)
        carve(f,[(.21,98.5),(5.3,92.15),(10.5,97.8),(10.9,113.5),(6.8,116.9),(.21,117.4)],
              HONEY,33.8,8.6,.76,LIGHT,grain=1.44)
        check(f,7.7,99.4,33.8,12.05,.29,OAK)
        check(f,13.9,93.7,32.2,9.77,.4)
    part('Split chin with diagonal mortises')
    carve(rear,[(-18,42),(18,42),(17.8,94),(6.3,106),(-6.3,106),(-17.8,94)],
          ROOT,24.5,12,.44,BARK)
    for s in (-1,1):
        f=lambda x,y,d:rear(s*x,y,d)
        carve(f,[(4,53),(10,46),(13,48),(18,43),(18.6,52),(4,65)],OAK,27,5,.58,TAN,grain=1.6)
        carve(f,[(5,66),(17.8,54.1),(17,94.5),(11.4,99.2),(11,75.3),(5.1,81)],
              TAN,26.6,6,.66,HONEY,grain=1.61)
        carve(f,[(.34,90),(10.1,76.9),(10.7,100.4),(4,106.3),(.35,107.5)],
              OAK,26.35,6,.66,HONEY,grain=1.75)
    carve(rear,[(-4.1,49),(4.1,49),(3.6,81.27),(0,87),(-3.6,81.27)],
          HONEY,29.5,6,.67,GOLD,grain=1.72)
    part('Interlocked rear staves and pointed central key')
