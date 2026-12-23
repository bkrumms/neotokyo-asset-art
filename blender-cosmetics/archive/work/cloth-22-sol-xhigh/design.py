"""Amethyst Waist Wrap. Blue folds, faceted purple badge and fitted leather.

The 132 x 62 px icon shows blue folds over a dark brown skirt belt, with
purple geometry at its center. The main sheet spans about 556 by 398 px
and has three rolled openings above the band. Profile and rear views close
the skirt below small blue inlays on a continuous strap. This leg-slot model
includes subdued tapered breeches below the wearable to meet the boots.
Y / half-width / forward / rear:
    .829 / .285 / .192 / -.175   leather skirt hem
    1.016 / .240 / .214 / -.177   gem, segmented belt and loops
    1.147 / .216 / .160 / -.155   soft blue fabric rolls
"""
import math

COVERS='legs'
CLOTH='Amethyst wrap blue cloth'
LEATHER='Amethyst wrap brown hide'
GEM='Amethyst faceted stone'
BROWN='#55473c'
DEEP='#3e3330'
EDGE='#776052'
BLUE='#567295'
PALE='#859ab8'


def linear(values,t):
    for (a,x),(b,y) in zip(values,values[1:]):
        if t<=b:
            return x+(y-x)*(t-a)/(b-a)
    return values[-1][1]


def waist(a,y,d=0):
    w=linear(((.81,.282),(.85,.282),(.93,.258),(1.01,.237),(1.082,.231),(1.17,.203)),y)
    r=linear(((.81,.180),(.85,.186),(.93,.174),(1.01,.166),(1.082,.166),(1.17,.151)),y)
    return ((w+d)*math.sin(a),y,(r+d)*math.cos(a))


def folded(K,shell,part):
    arc=[-math.pi+i*math.tau/64 for i in range(65)]
    rows=[]
    for y,d in ((.823,-.003),(.835,.012),(.859,.010),(.914,.006),(.974,.004),
                (1.033,.007),(1.075,.003),(1.084,-.002)):
        rows.append([waist(a,y+.010*math.sin(a)*max(0,1-(y-.823)*4),d) for a in arc])
    shell(rows,BROWN,lambda p:(-.046*p[0],0,-.060*p[2]),'hips',mat=LEATHER)
    for row in (rows[1],rows[-2]):
        K.sweep(row,.0037,EDGE,'hips',LEATHER,segments=7)
    for a in [-2.75,-1.96,-1.15,-.45,.45,1.15,1.96,2.75]:
        K.sweep([waist(a*(1+.15*(1.04-y)),y,.010) for y in (.843,.882,.924,.964,1.014)],
                .0022,DEEP,'hips',LEATHER,segments=6)
    part('Fitted skirt hide with tapered leather seams')

    arcs=[-math.pi+i*math.tau/68 for i in range(69)]
    for i in range(3):
        c=1.076+i*.036
        rows=[[waist(a,c+y+.012*math.sin(a+i*.46)+.006*math.cos(2*a),d) for a in arcs]
              for y,d in ((-.023,.001),(-.017,.016),(-.007,.025),(.006,.027),(.017,.017),(.023,.003))]
        shell(rows,BLUE if i<2 else PALE,lambda p:(-.048*p[0],0,-.062*p[2]),
              'hips',mat=CLOTH)
        K.sweep(rows[1],.0023,'#587391','hips',CLOTH,segments=7)
    part('Three overlapping blue waist rolls')


def band(K,A,shell,part):
    arcs=[-math.pi+i*math.tau/64 for i in range(65)]
    shell([[waist(a,y,d) for a in arcs] for y,d in (
        (.971,.003),(.978,.012),(1.022,.014),(1.030,.004))],
        DEEP,lambda p:(-.055*p[0],0,-.063*p[2]),'hips',mat=LEATHER)
    for i in range(15):
        a=-math.pi+i*math.tau/15
        if abs(a)<.27:
            continue
        def f(x,y,d):
            return waist(a+x,y,d)
        A.panel(f,A.rect(0,1.000,.307,.045),'#4a6592','hips',
                top=.019,thick=.017,b=.004,mat=CLOTH,edge=BLUE)
        A.panel(f,A.rect(.167,.999,.077,.067),BROWN,'hips',top=.024,
                thick=.016,b=.003,mat=LEATHER,edge=EDGE)
    f=A.plane((0,1.020,.185))
    outline=[(-.068,-.065),(.068,-.065),(.096,-.034),(.097,.035),
             (.064,.062),(-.063,.062),(-.097,.035),(-.098,-.034)]
    A.panel(f,outline,DEEP,'hips',top=.013,thick=.026,b=.005,mat=LEATHER,edge=EDGE)
    top=[(-.085,.024),(-.054,.052),(.054,.052),(.085,.024),(.085,-.007),
         (.055,-.011),(.034,-.038),(-.032,-.038),(-.055,-.010),(-.085,-.006)]
    lower=[(-.080,-.014),(-.055,-.017),(-.035,-.044),(.035,-.044),(.055,-.016),
           (.080,-.013),(.076,-.042),(.055,-.057),(-.052,-.057),(-.078,-.036)]
    for points in (top,lower):
        A.panel(f,points,'#7765a8','hips',top=.021,thick=.021,b=.004,mat=GEM,edge='#b3a1ce')
    verts=[K.V(f(x,y,.022)) for x,y in top]
    verts.append(K.V(f(.006,.007,.044)))
    colors=('#a283ce','#bb9fe4','#ac8fd4','#836eb1','#9679c3',
            '#6c5997','#9279bd','#a48bc7','#715e9c','#ac8fd4')
    K.R.piece(verts,[(i,(i+1)%10,10) for i in range(10)],list(colors),GEM,'hips',False)
    part('Blue belt inlays, leather keepers and split amethyst')


def legs(K,A,part):
    A.loft([(.842,.185,.121,0,0),(.901,.231,.136,0,0),(.977,.227,.141,0,0),
            (1.035,.210,.131,0,0)],
           '#493c3a','hips',mat=LEATHER,p=.80,n=34)
    for side,j in A.JOINTS.items():
        hip,knee,ankle=j['hip'],j['knee'],j['ankle']
        points=[hip+K.V((0,.029,-.001)),hip.lerp(knee,.19),hip.lerp(knee,.45),
                hip.lerp(knee,.76),knee,knee.lerp(ankle,.23),knee.lerp(ankle,.52)]
        K.sweep(points,[(.121,.121),(.126,.122),(.125,.121),(.108,.104),
                        (.100,.096),(.105,.100),(.104,.101)],
                '#514443','leg'+side,LEATHER,segments=18,hint=(0,0,1))
        v,f,c,m,_,smooth=K.R.PIECES.pop()
        weights=[]
        for p in v:
            t=min(1,max(0,(knee.y+.071-p.y)/.145))
            t=t*t*(3-2*t)
            weights.append({'leg'+side:1-t,'knee'+side:t})
        K.R.piece(v,f,c,m,weights,smooth)
        part('Fitted breech leg '+side)


def model(K,A,shell,part,w):
    K.R.MATERIALS[CLOTH]=(.82,.03,None,0)
    K.R.MATERIALS[LEATHER]=(.76,.045,None,0)
    K.R.MATERIALS[GEM]=(.185,.31,'#8f68c0',.028)
    folded(K,shell,part)
    band(K,A,shell,part)
    legs(K,A,part)
