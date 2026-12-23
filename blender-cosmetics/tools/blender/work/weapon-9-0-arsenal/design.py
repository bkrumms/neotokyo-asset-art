# Cyber Katana. Silver wave-tempered cutting edge and dark steel spine,
# open elongated ricasso aperture, bronze pierced octagonal tsuba, teal cloth
# over warm red diamond inlays. The rear mirrors the long tempered blade;
# the side establishes the thin cutting section and through-opening.
# Sheet: blade width 41/690, depth 18/690 at v480; tsuba width 96/depth 80;
# grip 40/depth 30. Game units Y .19..1.35 blade, -.21.. .16 hilt.
# At y=.20/.72/1.25, Z center 0/-.018/-.112 and half width .045/.041/.028.
import math

COVERS = None

def model(K, A, shell, part, w):
    bronze='#8c6433'
    gold='#bfa36a'
    dark='#202c34'
    blue='#134258'
    red='#8d3725'
    K.rod((0,-.189,0),(0,.241,0),.030,.030,dark,segments=12)
    A.loft([(-.184,.028,.031,0,0),(-.162,.037,.041,0,0),(.131,.037,.041,0,0),(.150,.033,.036,0,0)],red,'',mat='leather',p=.82,n=16)
    # Flat overlapping cloth ribbons leave the red lozenge-shaped openings.
    for direction in (-1,1):
        rows=[]
        for i in range(169):
            t=i/168
            a=direction*math.tau*6.5*t
            y=-.164+.294*t
            r0=.036 if direction==-1 else .039
            r1=r0+.007
            rows.append([(r*math.cos(a),y+dy,r*1.03*math.sin(a)) for r,dy in [
                         (r0,-.014),(r1,-.012),(r1,.012),(r0,.014)]])
        K.solid(rows,['#1c394c',blue,'#23576d','#102f42'],mat='cloth')
    for y in (-.185,.142):
        K.band((0,y,0),(0,1,0),.042,.042,.022,bronze,mat='gold',segments=12,edge=gold,bevel=.003)
        K.band((0,y-.013,0),(0,1,0),.039,.039,.007,dark,segments=12,bevel=.0015)
    K.band((0,-.202,0),(0,1,0),.033,.039,.016,dark,segments=12,edge='#465862')
    part('Teal cross-wrapped grip with red lozenges and bronze ferrules')

    # Pierced octagonal guard with real depth and sloped lip.
    def rim(y,x,z):
        return [(x*math.cos((k+.5)*math.tau/8),y,z*math.sin((k+.5)*math.tau/8)) for k in range(8)]
    rows=[rim(.150,.083,.108),rim(.155,.092,.118),rim(.171,.092,.118),rim(.177,.084,.109),
          rim(.177,.063,.087),rim(.170,.058,.083),rim(.157,.058,.083),rim(.150,.063,.087)]
    verts=sum(rows,[])
    faces=[]
    colors=[]
    for row in range(8):
        next_row=(row+1)%8
        for i in range(8):
            j=(i+1)%8
            faces.append([row*8+i,row*8+j,next_row*8+j,next_row*8+i])
            colors.append(gold if row in (0,2,3,6) else bronze)
    K.R.closed_solid(verts,faces,colors,'gold','none',False)
    K.band((0,.163,0),(0,1,0),.055,.055,.026,bronze,mat='gold',segments=12,edge=gold)
    for k in range(4):
        a=k*math.pi/2
        K.hullp([(r*math.cos(a)-d*math.sin(a),y,r*math.sin(a)+d*math.cos(a))
                 for r,y,d in [(r,y,d) for r in (.046,.089 if k%2 else .076)
                                       for y in (.153,.174) for d in (-.008,.008)]],
                bronze,mat='gold',edge=gold,bevel=.002)
    # Habaki follows the blade section, wrapping tightly above the hub.
    K.solid([[(x,y,z) for x,z in [(d,-r),(.026,-.022),(.025,.038),(d,r),
                                (-d,r),(-.025,.038),(-.026,-.022),(-d,-r)]]
             for y,d,r in [(.174,.014,.052),(.190,.015,.051),(.221,.013,.043)]],
            [bronze,gold,bronze,bronze]*2,mat='gold')
    part('Pierced bronze tsuba, radial spokes, and wrapped blade collar')

    # Column mesh allows the aperture through the narrow spine side to be cut
    # directly out of the steel rather than painted onto a continuous plane.
    rows=[.195,.235,.245,.251,.264,.285,.316,.337,.349,.355,.365]
    rows += [.39+i*.023 for i in range(40)]
    rows += [1.31]
    rows=sorted(set(rows))
    def center(y): return -.150*((y-.195)/1.155)**2.75
    def width(y):
        if y>1.23: return .039*(1.35-y)/.12
        return .046-.007*(y-.195)/1.05
    def columns(y):
        t=(y-.195)/1.155
        wave=.27+.045*math.sin(t*math.tau*14)+.015*math.sin(t*math.tau*29)
        aperture=max(.004,.115*math.sqrt(max(0,1-((y-.300)/.055)**2)))
        return [0,wave,.42,.55,.72-aperture,.72+aperture,1]
    def blade_vertex(side,y,col):
        t=columns(y)[col]
        z=center(y)+width(y)*(2*t-1)
        thickness=[.001,.012,.020,.023,.024,.024,.018][col]
        thickness*=min(1,(1.35-y)/.095)
        return (side*thickness,y,z)
    n=len(rows)
    m=7
    side_n=m*n
    vertices=[blade_vertex(s,y,col) for s in (1,-1) for y in rows for col in range(m)]
    faces=[]
    colors=[]
    def face(indices,color):
        faces.append(indices)
        colors.append(color)
    for side in (0,side_n):
        for r,(a,b) in enumerate(zip(rows,rows[1:])):
            for col,color in enumerate(('#cbd7da','#7b8e98','#3b4d56','#25343d','#26353e','#26353e')):
                if col==4 and a>=.245 and b<=.355:
                    continue
                i=side+r*m+col
                face([i,i+1,i+1+m,i+m],color)
    for r,(a,b) in enumerate(zip(rows,rows[1:])):
        i=r*m
        for col in (0,m-1):
            k=i+col
            face([k,k+m,k+m+side_n,k+side_n],'#a9b9c1' if col==0 else '#26343d')
        if a>=.245 and b<=.355:
            for col in (4,5):
                k=i+col
                face([k,k+m,k+m+side_n,k+side_n],'#151d21')
    for y in (.245,.355):
        k=rows.index(y)*m+4
        face([k,k+1,k+1+side_n,k+side_n],'#151d21')
    for col in range(m-1):
        k=col
        face([k,k+1,k+1+side_n,k+side_n],dark)
    tip=len(vertices)
    vertices.append((0,1.35,-.150))
    for side in (0,side_n):
        for col in range(m-1):
            k=side+(n-1)*m+col
            face([k,k+1,tip],'#cbd7da' if col<2 else '#30424d')
    face([(n-1)*m,(n-1)*m+side_n,tip],'#b1c2c9')
    k=n*m-1
    face([k,k+side_n,tip],dark)
    K.R.closed_solid(vertices,faces,colors,'steel','none',False)
    # Subtle polished edges frame the cutout; the slot remains open in profile.
    for s in (-1,1):
        points=[blade_vertex(s,y,col) for col,ys in ((4,rows),(5,list(reversed(rows))))
                for y in ys if .245<=y<=.355]
        K.sweep(points+[points[0]],.0014,'#6e858f',segments=5)
    part('Hamon-faceted curved steel blade with real ricasso aperture')
