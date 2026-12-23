"""Shredded Rose Tee.

Keep the icon's magenta folds, jagged hem, brown reinforcements and steel studs.
The sheet's main front is about 567 px wide by 501 high before the belt. Its
off-center shoulder plate spans 135 px and the wide scoop interrupts the collar.
Side depth is inferred from the three-quarter and rear views. The back has a
continuous but frayed cloth return and the leather belt has a separate buckle.
Gamespace matching sections Y / half-width / front / rear:
    1.04 / .232 / .171 / -.171   waist, ragged cloth and hips-bone belt
    1.28 / .252 / .179 / -.166   draped lower torso
    1.47 / .342 / .207 / -.183   sleeve joins and folded chest
    1.57 / .421 / .145 / -.153   sleeve cap and shoulder saddle
A dark fitted inner layer reads through the tears above the Citizen waist.
"""
import math

COVERS = 'torso'
FABRIC = 'Rose woven cotton'
TRIM = 'Rose weathered leather'
METAL = 'Rose steel fittings'
ROSE = '#9e396d'
PINK = '#b2527f'
HEM = '#a44a72'
SHADOW = '#672445'
BROWN = '#68464c'
LEATHER = '#79545b'
SEAM = '#9e747b'
GUN = '#535250'
STEEL = '#a19f9b'
WAIST = 'hips'
TORSO = 'torso'


def linear(values,t):
    for (l,a),(r,b) in zip(values,values[1:]):
        if t <= r:
            return a + (b-a)*(t-l)/(r-l)
    return values[-1][1]


def torn(t):
    return .48*abs(math.sin(t*11+.42))+.32*abs(math.sin(t*17-1.04))+.20*abs(math.sin(t*31+.84))


def torso(a,t,depth=0,lining=False):
    side=abs(math.sin(a))
    fore=math.cos(a)
    lift=.071*math.exp(-((a+.94)/.36)**2)
    y0=1.026+lift+.024*side+.012*fore
    y1=1.553+.097*side**1.5-.047*max(0,fore)+.040*max(0,-fore)
    y=y0+(y1-y0)*t
    y+=.077*torn(a)*max(0,1-t)**13+.013*(torn(a+.07)-.55)*max(0,t)**10
    w=linear(((0,.219),(.16,.230),(.33,.234),(.52,.285),(.74,.333),(.83,.332),
              (.90,.272),(.96,.183),(1,.153)),t)
    h=linear(((0,.152),(.25,.159),(.47,.177),(.66,.204),(.78,.193),
              (.89,.163),(.96,.125),(1,.113)),t)
    fold=0
    for c,slope,amp in ((.20,-.087,.016),(.32,.100,.013),(.48,-.126,.016),
                        (.63,.093,.012),(.72,-.075,.009),(.82,.042,.009)):
        center=c+slope*math.sin(a+.29)+.029*math.sin(2*a)
        fold+=amp*math.exp(-((t-center)/.034)**2)-amp*.32*math.exp(-((t-center-.041)/.042)**2)
    fold*=.68+.32*abs(fore)
    if lining:
        fold*=.24
        w-=.026
        h-=.021
    x=math.copysign(abs(math.sin(a))**.87,math.sin(a))
    z=math.copysign(abs(fore)**.87,fore)
    return (x*(w+fold*.56+depth)+.010*math.sin(math.pi*t),y,
            z*(h+fold+depth)-.013*t)


def ragged_surface(K,grid,depth,color,bone,skip,material,inner=SHADOW):
    """Join a shaped fabric sheet to its return, including the edges of each tear."""
    rows,cols=len(grid),len(grid[0])
    vertices=[K.V(v) for row in grid for v in row]
    count=len(vertices)
    vertices+= [v+K.V(depth(v)) for v in vertices]
    faces,colors=[],[]
    edges={}
    for j in range(rows-1):
        for i in range(cols):
            if skip(j,i):
                continue
            ii=(i+1)%cols
            face=(j*cols+i,j*cols+ii,(j+1)*cols+ii,(j+1)*cols+i)
            faces.extend([face,[v+count for v in face[::-1]]])
            colors.extend((color,inner))
            for a,b in zip(face,face[1:]+face[:1]):
                key=tuple(sorted((a,b)))
                if key in edges:
                    del edges[key]
                else:
                    edges[key]=(a,b)
    for a,b in edges.values():
        faces.append((a,a+count,b+count,b))
        colors.append(HEM)
    K.R.closed_solid(vertices,faces,colors,material,bone,True)


def tunic(K,A,shell,part):
    cols,rows=72,32
    angles=[-math.pi+math.tau*i/cols for i in range(cols)]
    grid=[[torso(a,j/rows) for a in angles] for j in range(rows+1)]
    def holes(j,i):
        a=-math.pi+math.tau*(i+.5)/cols
        t=(j+.5)/rows
        return any(((a-c)/w)**2+((t-v)/h)**2 < 1 for c,v,w,h in (
            (-.93,.061,.179,.086),(-.62,.182,.103,.049),(-.40,.082,.127,.072),
            (1.16,.030,.084,.071),(2.64,.062,.120,.073),(-2.17,.079,.102,.058)
        ))
    ragged_surface(K,grid,lambda p:(-.034*p.x,0,-.046*(p.z+.013)),
                   ROSE,TORSO,holes,FABRIC)
    shell([[torso(a,t,lining=True) for a in angles+[math.pi]]
           for t in (-.05,.01,.10,.23,.37,.52,.68,.81,.90,.96)],
          '#54223c',lambda p:(-.051*p[0],0,-.048*(p[2]+.014)),TORSO,mat=FABRIC)
    collar=[[torso(a,t,.005) for a in angles+[math.pi]] for t in (.962,.973,.982,.991,1)]
    shell(collar,LEATHER,lambda p:(-.021*p[0],-.006,-.034*p[2]),TORSO,mat=TRIM)
    for i,a in enumerate((-.258,-.155,.045,.210,.347,-1.15,1.34,2.88,-2.48)):
        y= .937-.013*(i%3)
        b=.038+.011*(i%3)
        rows=[[torso(a+(u-.5)*b*(.14+.86*t),y+(.987-y)*t,.007)
               for u in (0,.25,.5,.75,1)] for t in (0,.2,.49,.72,1)]
        shell(rows,LEATHER,lambda p:(-.030*p[0],0,-.033*p[2]),TORSO,mat=TRIM)
    for path in (
        ((-1.42,.416),(-1.22,.403),(-1.04,.395),(-.84,.383),(-.71,.386)),
        ((-1.36,.299),(-1.21,.310),(-1.01,.338),(-.85,.379),(-.72,.386)),
    ):
        rows=[[torso(a,t+width,.010) for a,t in path]
              for width in (-.021,-.008,.008,.021)]
        shell(rows,BROWN,lambda p:(-.022*p[0],0,-.028*p[2]),TORSO,mat=TRIM)
    part('Folded rose torso, torn edges and leather repairs')


def sleeves(K,A,shell,part):
    for side,j in A.JOINTS.items():
        sx=j['sx']
        center=j['sh']
        arm='arm'+side
        axis=(j['el']-center).normalized()
        fore=K.V((0,0,1))
        outward=fore.cross(axis).normalized()*sx
        K.ball(center,(.116,.122,.114),ROSE,arm,FABRIC,segments=20,rings=12)
        def sleeve(a,t,d=0):
            end=.220+.023*math.sin(a*3+.91*sx)-.071*torn(a+.30*sx)
            distance=-.113+(end+.113)*t
            radius=linear(((0,.042),(.13,.119),(.27,.147),(.43,.147),(.70,.133),(1,.117)),t)
            radius+=.009*math.sin(t*16+a*1.9)+.005*math.cos(a*4-t*2)
            return center+axis*distance+(fore*math.cos(a)+outward*math.sin(a))*(radius+d)
        cols,rows=48,19
        angles=[-math.pi+i*math.tau/cols for i in range(cols)]
        grid=[[sleeve(a,t/rows) for a in angles] for t in range(rows+1)]
        def cut(j,i):
            a=-math.pi+(i+.5)*math.tau/cols
            t=(j+.5)/rows
            return (((a-.62*sx)/.23)**2+((t-.889)/.121)**2<1 or
                    ((a+1.39*sx)/.18)**2+((t-.72)/.25)**2<1)
        def inward(v):
            p=v-center
            return -(p-axis*p.dot(axis)).normalized()*.008
        ragged_surface(K,grid,inward,ROSE,arm,cut,FABRIC)
        verts,faces,colors,mats,_,smooth=K.R.PIECES.pop()
        weights=[]
        for p in verts:
            along=(p-center).dot(axis)
            blend=min(1,max(0,(along+.105)/.094))
            blend=blend*blend*(3-2*blend)
            weights.append({TORSO:1-blend,arm:blend})
        K.R.piece(verts,faces,colors,mats,weights,smooth)
        # The diagonal leather cuff stays on the same upper-arm bone as the sleeve.
        angles2=[-math.pi+i*math.tau/52 for i in range(53)]
        shell([[sleeve(a,.765+dy+.100*math.cos(a-.65),.012) for a in angles2]
               for dy in (-.075,-.050,.041,.074)],
              LEATHER,inward,arm,mat=TRIM)
        if sx < 0:
            for i,a in enumerate((.32,.73,1.13,1.54)):
                t=.765+.100*math.cos(a-.65)
                p=sleeve(a,t,.017)
                v=(fore*math.cos(a)+outward*math.sin(a))
                K.rod(p-v*.004,p+v*(.026+.005*(i%2)),.014,.001,STEEL,arm,METAL,
                      segments=11,bevel=.0015,edge='#c3beb8')
            arcs=[.09+2.38*i/22 for i in range(23)]
            shell([[sleeve(a,t,.018) for a in arcs] for t in (.11,.20,.28,.37,.46)],
                  BROWN,inward,arm,mat=TRIM)
            for a in (.56,1.18,1.86):
                p=sleeve(a,.301,.020)
                v=(fore*math.cos(a)+outward*math.sin(a))
                K.rod(p,p+v*.034,.016,.001,STEEL,arm,METAL,segments=11,bevel=.0016,
                      edge='#c3beb8')
        part('Frayed studded sword sleeve' if sx < 0 else 'Frayed off-hand sleeve')


def belt(K,A,shell,part):
    def at(a,y,d=0):
        return ((.230+d)*math.sin(a),y,(.164+d)*math.cos(a))
    angles=[i*math.tau/64 for i in range(65)]
    shell([[at(a,y,d) for a in angles] for y,d in (
        (.992,0),(.999,.010),(1.050,.012),(1.060,0))],
        '#523c42',lambda p:(-.065*p[0],0,-.071*p[2]),WAIST,mat=TRIM)
    for y in (1.001,1.048):
        K.sweep([at(a,y,.010) for a in angles],.0021,SEAM,WAIST,TRIM,segments=6)
    for a in (-2.42,-1.45,-.61,.56,1.43,2.34):
        shell([[at(a+u,y,.019) for u in (-.056,-.044,.044,.056)]
               for y in (.989,1.002,1.047,1.061)],
              BROWN,lambda p:(-.054*p[0],0,-.059*p[2]),WAIST,mat=TRIM)
    f=A.plane((.018,1.025,.184))
    frame=[(-.046,-.024),(-.038,-.035),(.038,-.035),(.046,-.025),(.046,.026),
           (.038,.034),(-.038,.034),(-.046,.024)]
    A.panel(f,frame,GUN,WAIST,top=.013,thick=.024,b=.005,mat=METAL,edge=STEEL)
    A.panel(f,A.rect(0,0,.061,.043),'#684d52',WAIST,top=.016,thick=.011,b=.003,mat=TRIM)
    K.rod(f(-.043,0,.020),f(.004,0,.020),.0055,.0041,STEEL,WAIST,METAL,
          segments=10,bevel=.001)
    part('Leather waist belt, loops and steel buckle')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FABRIC]=(.89,.02,None,0)
    K.R.MATERIALS[TRIM]=(.76,.06,None,0)
    K.R.MATERIALS[METAL]=(.35,.40,None,0)
    tunic(K,A,shell,part)
    sleeves(K,A,shell,part)
    belt(K,A,shell,part)
