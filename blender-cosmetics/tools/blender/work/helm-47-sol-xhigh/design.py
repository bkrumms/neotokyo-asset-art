"""Pixel Punk Shades.

The 92 by 104 px source is a pixel portrait of brown spikes over a purple
display and a visible lower face. The sheet's hair spans about 409 px across
406 px tall, with a display window about 249 by 98 px. Its rear is a dense
layer of pointed locks over a fitted strap. Keep the face open and use the
sheet's diagonal pixel highlights as a chevron in the display.
Y / half-width / fore / aft:
    .262 / .260 / .304 / -.280   violet eye display, nose and ear hinges
    .396 / .280 / .227 / -.318   dark brown layers at the temples
    .543 / .232 / .146 / -.248   swept crown spikes
"""
import math

COVERS='hair'
FIBER='Pixel Punk brown fiber'
FRAME='Pixel Punk visor metal'
SCREEN='Pixel Punk violet display'
PIXEL='Pixel Punk backlit pixels'
INK='#1c1c2b'
GUN='#3e4150'
SILVER='#858891'
BROWN='#543438'
MID='#663b40'
DARK='#362329'


def scalp(a,phi,d=0):
    return ((.249+d)*math.sin(phi)*math.sin(a),.279+(.263+d)*math.cos(phi),
            -.014+(.263+d)*math.sin(phi)*math.cos(a))


def spike(K,origin,mid,end,width,shade):
    a,b,c=map(K.V,(origin,mid,end))
    profile=((-1,-.04),(-.72,.53),(-.42,.84),(-.30,.74),(-.16,.92),(.01,1),
             (.21,.79),(.39,.86),(.67,.57),(1,-.04),(.68,-.39),(0,-.50),(-.68,-.39))
    rows=[]
    for t,s in ((0,.46),(.115,.72),(.24,.99),(.39,1),(.55,.83),(.71,.61),
                (.83,.39),(.92,.19),(.98,.044),(1,.007)):
        p=(1-t)**2*a+2*(1-t)*t*b+t*t*c
        axis=((1-t)*(b-a)+t*(c-b)).normalized()
        normal=(p-K.V((0,.275,-.014))).normalized()
        across=axis.cross(normal).normalized()
        normal=across.cross(axis).normalized()
        rows.append([p+s*width*(u*across+.56*v*normal) for u,v in profile])
    K.solid(rows,[DARK,shade,shade,BROWN,shade,MID,BROWN,shade,shade,DARK,DARK,DARK,DARK],
            mat=FIBER,smooth=True)


def hair(K,shell,part):
    a=[-math.pi+i*math.tau/60 for i in range(61)]
    shell([[scalp(t,(1.13+.40*(1-math.cos(t)))*j/19) for t in a] for j in range(19,0,-1)],
          DARK,lambda p:(-.042*p[0],-.044*(p[1]-.279),-.044*(p[2]+.014)),mat=FIBER)
    K.ball((0,.538,-.014),(.025,.008,.026),DARK,mat=FIBER,segments=14,rings=8)
    for ring,(latitude,count) in enumerate(((.34,7),(.66,11),(.98,15),(1.29,18))):
        for i in range(count):
            a0=-math.pi+(i+.51*(ring%2))*math.tau/count
            k=math.sin(i*2.13+ring*.82)
            near=max(0,math.cos(a0))
            origin=scalp(a0,latitude,-.016)
            middle=scalp(a0+.09+.063*k,latitude+.155,.040+.014*near)
            tip=K.V(scalp(a0+.23+.075*k,latitude+.41,.079+.027*k))
            tip.z-=.025+.061*max(0,-math.cos(a0))
            tip.y+=.041+(1-ring/3)*.066-.041*near
            tip.x+=.019*(k+.17)
            if ring==3 and near>.65:
                tip.y+=.067
                tip.z-=.043
            spike(K,origin,middle,tip,.043+(.006 if ring==1 else 0), BROWN if (i+ring)%3 else '#5c353a')
    for i in range(17):
        a0=1.06+i*4.14/16
        k=math.sin(i*2.31)
        origin=scalp(a0,1.22+.07*k,-.041)
        middle=scalp(a0+.035,1.43+.061*k,.030)
        tip=scalp(a0+.079+.052*k,1.76+.11*k,.063+.014*k)
        spike(K,origin,middle,tip,.032+.003*k,BROWN)
    bangs=(
        ((-.032,.492,.146),(-.085,.477,.236),(-.153,.348,.199)),
        ((.040,.498,.143),(.014,.473,.246),(-.006,.343,.223)),
        ((.059,.499,.139),(.112,.473,.219),(.144,.359,.180)),
        ((.140,.460,.096),(.188,.457,.176),(.216,.343,.134)),
        ((-.106,.453,.095),(-.177,.425,.171),(-.213,.348,.126)),
    )
    for i,(a,b,c) in enumerate(bangs):
        spike(K,a,b,c,.042 if i<3 else .038,BROWN)
    part('Layered brown pixel-punk spikes with shaped fringe')


def front(x,y,d=0):
    return (x,y,.274-.101*(x/.239)**2-.007*((y-.278)/.077)**2+d)


def display(K,A,shell,part):
    def grid(scale,d,nx,ny):
        rows=[]
        for j in range(ny+1):
            v=2*j/ny-1
            row=[]
            for i in range(nx+1):
                u=2*i/nx-1
                x=.218*u*(1-.075*abs(v)**7)*scale
                y=.279+.069*v*(1-.20*abs(u)**7)*scale
                row.append(front(x,y,d+.005*(1-v*v)))
            rows.append(row)
        return rows
    for scale,d,c in ((1.12,.001,INK),(1.075,.015,GUN),(1.028,.024,SILVER),(.987,.032,INK)):
        shell(grid(scale,d,22,9),c,(0,0,-.021),mat=FRAME)
    glass=grid(.937,.039,34,18)
    shell(glass,'#422371',(0,0,-.016),mat=SCREEN)
    rail=glass[0]+[r[-1] for r in glass[1:]]+glass[-1][-2::-1]+[r[0] for r in glass[-2:0:-1]]
    K.sweep([K.V(p)+K.V((0,0,.001)) for p in rail+rail[:1]],.0027,'#9c57fa',mat=PIXEL,segments=7)
    for j,(i,k) in enumerate(((0,8),(1,7),(1,7),(2,6),(2,6),(3,5),(4,4))):
        for x in sorted(set((i,i+1,k-1,k))):
            if j==6 and x != 4:
                continue
            y=.328-j*.012
            u=(x-4)*.015
            outline=[(u-.0063,y-.0051),(u+.0063,y-.0051),
                     (u+.0063,y+.0051),(u-.0063,y+.0051)]
            A.panel(front,outline,'#d79cf9','',top=.047,thick=.002,b=0,mat=PIXEL)
    part('Faceted shade housing and luminous pixel chevron')

    for s in (-1,1):
        f=lambda z,y,d:(s*(.241-.047*(z/.235)**2+d),y,z)
        bones=((.182,.331),(.156,.355),(.071,.340),(-.023,.321),
               (-.043,.277),(.041,.245),(.124,.248),(.170,.276))
        A.panel(f,bones,INK,'',top=.014,thick=.038,b=.005,mat=FRAME,edge=GUN)
        plate=((.166,.323),(.143,.340),(.086,.332),(.043,.309),(.045,.273),(.124,.265),(.159,.287))
        A.panel(f,plate,GUN,'',top=.024,thick=.020,b=.005,mat=FRAME,edge=SILVER)
        K.sweep([f(.101,.289,.028),f(.102,.307,.028),f(.103,.319,.028)],
                .0031,'#9d5ce6',mat=PIXEL,segments=6)
    arcs=[math.radians(91+i*178/49) for i in range(50)]
    shell([[((.245+d)*math.sin(a),.296+y-.017*math.cos(a),
              -.012+(.251+d)*math.cos(a)) for a in arcs]
           for y,d in ((-.014,0),(-.009,.007),(.010,.007),(.016,0))],
          INK,lambda p:(-.050*p[0],0,-.051*(p[2]+.012)),mat=FRAME)
    part('Hinged metal temples and discreet rear strap')


def model(K,A,shell,part,w):
    K.R.MATERIALS[FIBER]=(.55,.08,None,0)
    K.R.MATERIALS[FRAME]=(.32,.44,None,0)
    K.R.MATERIALS[SCREEN]=(.26,.19,'#6e38bc',.24)
    K.R.MATERIALS[PIXEL]=(.41,.10,'#b568ee',.76)
    hair(K,shell,part)
    display(K,A,shell,part)
