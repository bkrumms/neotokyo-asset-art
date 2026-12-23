"""Antler Kabuto. 367:338 front, 352:339 profile.
 Y    half X    +Z    -Z
.742   .417    .235 -.065   swept forked gold antlers
.507   .225    .311  .204   faceted jewel and russet bowl
.399   .245    .364  .242   double visor over red eyes
.251   .352    .342  .354   folded mint nose and third lame
.083   .46     .298  .479   flared shikoro gathered behind jaw
Icon and three-quarter drawing show closed chin. Preserve that expression.
"""
from mathutils import Vector as V
from math import pi,cos,sin
COVERS='head'
rust='#62291e'
deep='#421f1a'
edge='#aa5138'
navy='#1e3143'
ink='#111621'
blue='#5277bc'
mint='#7aba83'
shade='#468265'
green='#37a58d'
gold='#c99541'

def model(K,A,shell,part,w):
    # Sixteen ribs, raised upper hem, and four undercut rows sweeping out behind.
    rows=[]
    for y,r in [(.393,.226),(.425,.231),(.502,.205),(.558,.151),(.593,.085),(.603,.031)]:
        rows.append([(r*sin(i*pi/8),y,1.065*r*cos(i*pi/8)-.009) for i in range(16)])
    K.solid(rows,[rust,'#693326'],mat='armor')
    for n in range(16):
        K.sweep([r[n] for r in rows],.0035,deep,segments=6)
    K.sweep(rows[0]+[rows[0][0]],.009,deep,segments=8)
    K.band((0,.602,-.009),(0,1,0),.044,.035,.015,navy)
    part('Ribbed russet bowl')
    for i in range(4):
        start=1.03+i*.063
        def rim(a,t):
            radius=.212+.056*(i+t)
            y=.423-.079*(i+t)+.054*(1-abs(cos(a)))*(i+t)/4-.016*sin(3*a)**2
            return V((radius*sin(a),y,1.061*radius*cos(a)-.011))
        for j in range(12):
            a=start+(2*pi-2*start)*j/12
            da=(2*pi-2*start)/12
            rows=[[rim(a+f*da,t)+V((dr*sin(a+f*da),0,dr*cos(a+f*da))) for f in (0,.49,1)]
                   for t,dr in [(-.17,-.023),(.18,-.004),(.955,.018),(1,.01)]]
            shell(rows,rust if (i+j)%3 else '#683026',lambda p:(-.052*p.x,.009,-.052*p.z),mat='armor',smooth=False)
            K.sweep(rows[-2],.005,deep,segments=5)
            K.sweep([r[0] for r in rows],.0055,deep,segments=5)
        part('Overlapping shikoro row '+str(1+i))
    # Lacing straps carry all four plates from the rim of the bowl.
    for a in [pi-1.53,pi-.86,pi,pi+.86,pi+1.53]:
        path=[]
        for t in [0,.5,1,1.5,2,2.5,3,3.5,3.85]:
            r=.207+.056*t
            y=.423-.079*t+.054*(1-abs(cos(a)))*t/4-.016*sin(3*a)**2
            path.append((r*sin(a),y,1.061*r*cos(a)-.011))
        K.sweep(path,[(.011,.016)]*len(path),deep,mat='leather',segments=6,hint=(cos(a),0,-sin(a)))
    part('Leather shikoro ties under the lames')
    for s in [-1,1]:
        def antler(stations):
            rings=[]
            for x,y,z,r,d in stations:
                rings.append([(s*(x+u*r),y-u*r*.38,z+v*d) for u,v in
                              [(-1,0),(-.76,.83),(.73,1),(1,.28),(.86,-.84),(-.78,-.91)]])
            K.solid(rings,['#f1c05e',gold,'#b97d2d','#835027','#a36e2c',gold],mat='gold')
        antler([(.038,.443,.241,.042,.038),(.131,.486,.207,.054,.042),(.207,.564,.149,.038,.031),
                (.243,.668,.115,.048,.028),(.256,.748,.111,.053,.03)])
        antler([(.14,.492,.2,.038,.031),(.227,.568,.141,.036,.029),(.337,.612,.082,.037,.027),
                (.405,.66,.119,.022,.02),(.444,.747,.156,.006,.009)])
        antler([(.293,.602,.1,.029,.021),(.338,.662,.084,.023,.019),(.36,.769,.088,.008,.007)])
        A.panel(A.plane((s*.21,0,0),across=(0,0,1),out=(s,0,0)),
                [(-.078,.408),(.039,.405),(.029,.497),(-.052,.491),(-.087,.466)],
                navy,top=.02,thick=.071,b=.008)
        part(('L' if s>0 else 'R')+' forked gilt antler')
    f=A.plane((0,.533,.235),up=(0,1,-.178))
    gem=[(-.073,.026),(-.029,.082),(.029,.082),(.073,.026),(.043,-.069),(-.043,-.069)]
    A.panel(f,gem,green,top=.047,thick=.141,b=.012,edge='#77dcc5')
    points=[f(x,y,.044) for x,y in A.shrink(gem,.78)]
    K.solid([points,[f(x,y,.064) for x,y in A.shrink(gem,.58)]],['#159054'],mat='glass',tip=f(0,.011,.085))
    for top,color in [(True,navy),(False,blue)]:
        rows=[]
        for y,z,r in ([(.388,.358,.209),(.432,.327,.185),(.472,.259,.135)] if top else
                     [(.332,.339,.186),(.374,.359,.205),(.402,.251,.19)]):
            rows.append([(r*sin(i*.147),y+.014*abs(i/9),z-.26*(1-cos(i*.147))) for i in range(-9,10)])
        shell(rows,color,lambda p:(-.065*p.x,-.016,-.041),mat='armor')
        K.sweep(rows[0],.006,ink if top else '#759be2',segments=6)
    part('Emerald frontal jewel and double brow shelf')

    A.loft([(.062,.134,.119,0,.069),(.127,.188,.192,0,.031),(.256,.212,.217,0,.011),
            (.345,.204,.235,0,.009),(.419,.19,.206,0,-.008)],ink,'','rubber',p=.73,smooth=False)
    for s in [-1,1]:
        def face(x,y,d):
            return V((s*x,y,d-.18*x-2.33*x*x))
        A.panel(face,[(.018,.324),(.161,.355),(.188,.34),(.181,.239),(.127,.195),
                      (.042,.239)],mint,top=.289,thick=.096,b=.009,edge='#a9d895')
        eye=[(.02,.333),(.157,.362),(.152,.322),(.124,.302),(.051,.291)]
        A.panel(face,eye,ink,top=.312,thick=.068,b=.006)
        A.panel(face,A.shrink(eye,.78),'#e32a1f',top=.318,thick=.025,b=.004,mat='glass')
        A.panel(face,[(.078,.219),(.129,.186),(.185,.23),(.206,.195),(.187,.101),(.082,.039)],
                blue,top=.293,thick=.133,b=.012,edge='#809cd8')
        side=A.plane((s*.188,0,0),across=(0,0,1),out=(s,0,0))
        A.panel(side,[(-.079,.368),(.144,.371),(.183,.215),(.047,.148),(-.08,.19)],
                '#897e59',top=.032,thick=.086,b=.008)
        A.panel(side,[(.034,.159),(.143,.224),(.197,.159),(.151,.063),(.031,.1)],
                '#304d83',top=.009,thick=.077,b=.005)
    A.loft([(.192,.062,.037,0,.268),(.215,.085,.05,0,.277),(.244,.056,.046,0,.272),
            (.331,.022,.032,0,.287)],shade,'','armor',p=.6,n=10,smooth=False)
    K.solid([[(-x,y,.254),(0,y,z),(x,y,.254),(0,y,.232)] for y,x,z in
             [(.209,.042,.346),(.245,.05,.361),(.338,.024,.322)]],
            [mint,'#6ba876',shade,shade],mat='armor')
    lip=A.plane((0,0,.291))
    A.panel(lip,[(-.094,.139),(.095,.139),(.091,.2),(-.09,.199)],green,top=.01,thick=.126,b=.009)
    A.panel(lip,[(-.089,.125),(.088,.125),(.086,.057),(.051,.026),(-.051,.026),(-.087,.057)],
            '#4eb099',top=.016,thick=.152,b=.014,edge='#77d1b3')
    part('Mint mask with squared chin and lapis cheek plates')
