"""Prism Tank. Preserve the square gem neck, marbled blue panel and one plum arm.

The source frame is 256 x 173 px. Cool gray shoulders outline a blue, green
and lilac front panel and the lower right sleeve is distinctly violet. The
sheet's front is about 345 x 447 px, with a flared bound hem and a narrow square
neck. The back closes continuous, with a gray chevron over the marbled satin.
Y / half-width / forward / back:
    .884 / .281 / .181 / -.174   flared satin hem
    1.21 / .246 / .177 / -.168   fitted body
    1.49 / .329 / .196 / -.178   square gems, shoulders and upper sleeves
"""
import math

COVERS='torso'
FABRIC='Prism charcoal gabardine'
PURPLE='Prism violet velvet'
SATIN='Prism marbled satin'
GEM='Prism jewel trim'
GRAY='#6c697e'
INK='#3f3a54'
PLUM='#6a3e68'
COOL='#8b91b2'
GEMS=('#574596','#77aeae','#596fa5','#7855b4','#73a69a')


def linear(rows,t):
    for (a,x),(b,y) in zip(rows,rows[1:]):
        if t<=b:
            return x+(y-x)*(t-a)/(b-a)
    return rows[-1][1]


def body(a,t,d=0):
    s,c=math.sin(a),math.cos(a)
    bottom=.884+.032*abs(s)+.010*c
    top=1.626-.040*max(0,c)+.033*abs(s)
    y=bottom+(top-bottom)*t
    w=linear(((0,.273),(.19,.260),(.34,.238),(.51,.244),
              (.67,.286),(.79,.326),(.86,.322),(.92,.261),(1,.144)),t)
    h=linear(((0,.174),(.20,.170),(.40,.160),(.55,.174),(.72,.191),
              (.82,.177),(.92,.144),(1,.121)),t)
    rumple=.010*math.sin(t*19+3*s)*math.sin(math.pi*t)
    return (math.copysign(abs(s)**.82,s)*(w+.63*rumple+d),y,
            math.copysign(abs(c)**.81,c)*(h+rumple+d)-.013*t)


def garment(K,shell,part):
    angles=[-math.pi+j*math.tau/54 for j in range(55)]
    shell([[body(a,j/26) for a in angles] for j in range(27)],GRAY,
          lambda p:(-.042*p[0],0,-.044*(p[2]+.013)),'torso',mat=FABRIC)
    sym=lambda a:.719+.063*max(0,math.cos(a))**3+.106*max(0,-math.cos(a))**5
    rows=[[body(a,sym(a)*j/29,.009) for a in angles] for j in range(30)]
    shell(rows,'#cedff0',lambda p:(-.043*p[0],0,-.049*(p[2]+.013)),'torso',mat=SATIN)
    K.sweep(rows[0],.0053,COOL,'torso',SATIN,segments=8)
    K.sweep(rows[-1],.0040,INK,'torso',FABRIC,segments=7)
    obj=part('Gabardine upper and flared marbled silk body')
    mesh=obj.data
    layer=mesh.color_attributes['Col'].data
    m=mesh.materials.find(SATIN)
    swatches=[K.R.lin(s) for s in ('#5072b1','#8573be','#78a0c7','#b2d1ce','#d0e6db','#9182c1')]
    def color_at(x,y,z):
        phase=18*x+8*z+10*y
        t=.50+.24*math.sin(phase+1.6*math.sin(25*y-4*x))+.18*math.sin(22*y+12*x+9*z)
        t=max(0,min(4.999,5*t))
        left=int(t)
        return swatches[left].lerp(swatches[left+1],t-left)
    ref=K.R.lin('#cedff0')
    for p in mesh.polygons:
        if p.material_index!=m:
            continue
        for loop in p.loop_indices:
            x,z,y=mesh.vertices[mesh.loops[loop].vertex_index].co
            c=color_at(x,y,-z)
            r,g,b,a=layer[loop].color
            layer[loop].color=(r*c.x/ref.x,g*c.y/ref.y,b*c.z/ref.z,a)


def fit_to_arm(K,side,j):
    v,f,c,m,_,smooth=K.R.PIECES.pop()
    weights=[]
    for p in v:
        t=min(1,max(0,(j['el'].y+.080-p.y)/.156))
        t=t*t*(3-2*t)
        weights.append({'arm'+side:1-t,'elbow'+side:t})
    K.R.piece(v,f,c,m,weights,smooth)


def sleeves(K,A,shell,part):
    for side,j in A.JOINTS.items():
        sh,el,hand=j['sh'],j['el'],j['hand']
        axis=(hand-sh).normalized()
        K.ball(sh,(.114,.121,.112),GRAY,'arm'+side,FABRIC,segments=20,rings=12)
        z=K.V((0,0,1))
        q=axis.cross(z).normalized()
        def sleeve(a,t,d=0):
            p=sh.lerp(el,-.34+1.34*t/.50) if t<.50 else el.lerp(hand,.333*(t-.50)/.50)
            r=linear(((0,.059),(.13,.137),(.24,.142),(.32,.133),(.50,.113),(.63,.120),(.81,.108),(1,.103)),t)
            r+=.008*math.sin(t*32+2*math.cos(a))*math.sin(math.pi*t)
            return p+(z*math.cos(a)+q*math.sin(a))*(r+d)
        angles=[-math.pi+i*math.tau/33 for i in range(34)]
        def back(p):
            v=K.V(p)-sh
            return -(v-axis*v.dot(axis)).normalized()*.009
        shell([[sleeve(a,t/26) for a in angles] for t in range(27)],
              GRAY,back,'arm'+side,mat=FABRIC)
        fit_to_arm(K,side,j)
        if side=='L':
            shell([[sleeve(a,.265+.735*j0/22,.006) for a in angles] for j0 in range(23)],
                  PLUM,back,'arm'+side,mat=PURPLE)
            fit_to_arm(K,side,j)
            K.sweep([sleeve(a,.269,.011) for a in angles],.0042,INK,
                    'arm'+side,FABRIC,segments=7)
        shell([[sleeve(a,t,.015) for a in angles] for t in (.900,.920,.982,1)],
              INK,back,'elbow'+side,mat=FABRIC)
        for i in range(12):
            angle=i*math.tau/12
            def f(x,y,d):
                return sleeve(angle+x,.951+y,d+.017)
            A.panel(f,A.rect(0,0,.41,.078),GEMS[i%len(GEMS)],'elbow'+side,
                    top=.008,thick=.018,b=.004,mat=GEM)
        part('Bound long sleeve '+side)


def gems(K,A,shell,part):
    one=[(.0,.944),(.24,.943),(.48,.953),(.66,.979),(.83,.994),(1.00,.999)]
    both=[(-a,t) for a,t in one[:0:-1]]+one
    lead=[body(a,t,.011) for a,t in both]
    K.sweep(lead,.009,INK,'torso',FABRIC,segments=9,hint=(0,0,1))
    path=[]
    for a,b in zip(lead,lead[1:]):
        a,b=map(K.V,(a,b))
        n=max(1,round((b-a).length/.032))
        path.extend((a.lerp(b,(i+.5)/n),(b-a).normalized()) for i in range(n))
    for i,(p,tangent) in enumerate(path):
        up=K.V((0,1,0))
        v=(up-tangent*up.dot(tangent)).normalized()
        f=A.plane(p,tangent,v,K.V((p.x*3,.20,1)).normalized())
        A.panel(f,A.rect(0,0,.031,.027),GEMS[i%len(GEMS)],'torso',
                top=.011,thick=.016,b=.004,mat=GEM,edge='#acb5c5')
    angles=[math.radians(67+i*226/44) for i in range(45)]
    shell([[body(a,t,.012) for a in angles] for t in (.949,.970,.990,1)],INK,
          lambda p:(-.049*p[0],-.004,-.044*p[2]),'torso',mat=FABRIC)
    part('Square-cut purple and aqua gemstone neckline')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FABRIC]=(.79,.06,None,0)
    K.R.MATERIALS[PURPLE]=(.66,.08,None,0)
    K.R.MATERIALS[SATIN]=(.47,.17,None,0)
    K.R.MATERIALS[GEM]=(.19,.32,None,0)
    garment(K,shell,part)
    sleeves(K,A,shell,part)
    gems(K,A,shell,part)
