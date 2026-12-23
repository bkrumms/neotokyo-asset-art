"""Silver Hoplite. Tall 176:335 front, narrow 217:366 profile.
Height  half X   forward  rear
 .674    .044    .159     .137    segmented wine-red comb with cyan intaglio
 .557    .122    .178     .167    raised blue crown
 .326    .23     .323     .254    hinged steel visor over narrow Y slit
 .107    .206    .293     .248    overlapping nape and swept bevor
-.043    .007    .327     open    pointed lip
"""
from math import pi,sin,cos
from mathutils import Vector as V
COVERS='head'
mid='#354969'
navy='#192541'
edge='#637794'
bright='#c2d3e0'
steel='#91a8bf'
coal='#172035'
red='#922d28'
cyan='#39c4ce'

def model(K,A,shell,part,w):
    # Elliptical back plates are cut forward at the hinge on each side.
    def dome(a,x,y,f,b):
        return V((x*sin(a),y,(f if cos(a)>0 else b)*cos(a)))
    top=[(.229,.322,.231,.248),(.225,.395,.234,.242),(.203,.456,.221,.221),
         (.164,.508,.186,.185),(.115,.549,.151,.142),(.061,.572,.081,.082),(.019,.577,.022,.031)]
    K.solid([[dome(i*pi/16,*row) for i in range(32)] for row in top],[mid],mat='armor',smooth=True)
    for k,(x,y,b,u,v,d) in enumerate([(.227,.344,.249,.218,.203,.233),(.219,.224,.235,.224,.119,.262)]):
        rows=[[dome(1.12+(2*pi-2.24)*i/24,r,h,.186,back) for i in range(25)]
              for r,h,back in [(x-.008,y,b-.009),(x,y-.024,b),(u,v+.009,d),(u-.003,v,d-.007)]]
        shell(rows,mid,lambda p:(-.17*p.x,0,-.17*p.z),mat='armor')
        K.sweep(rows[-1],.005,navy,mat='steel',segments=6)
        for i in [4,20]:
            K.sweep([r[i] for r in rows],.004,navy,segments=6)
    part('Blue steel skull and stepped nape lames')

    # Each half shares its section with the recessed blue lens and the edge piping.
    for s in [-1,1]:
        def xy(row):
            return [V((s*x,y,z)) for x,y,z in row]
        high=xy([(0,.324,.325),(.025,.331,.321),(.055,.339,.302),(.096,.345,.279),
                (.124,.353,.255),(.161,.36,.214),(.172,.355,.193),(.194,.339,.155)])
        low=xy([(0,.208,.326),(.025,.261,.315),(.055,.277,.296),(.096,.289,.271),
                (.124,.298,.244),(.161,.307,.204),(.172,.313,.186),(.194,.331,.155)])
        eye=[[p.lerp(q,t)-V((s*.001,0,.013)) for p,q in zip(low,high)] for t in [-.16,.52,1.21]]
        shell(eye,cyan,lambda p:(-.10*p.x,0,-.035),mat='glass')
        shell([high,
            xy([(0,.468,.305),(.025,.464,.297),(.055,.465,.278),(.096,.461,.264),
                (.124,.46,.239),(.158,.45,.2),(.182,.43,.166),(.201,.405,.134)]),
            xy([(0,.558,.186),(.025,.547,.188),(.055,.534,.181),(.096,.514,.168),
                (.124,.497,.167),(.158,.474,.157),(.182,.452,.138),(.207,.419,.105)])],
            bright,lambda p:(-.116*p.x,-.004,-.055),mat='steel',smooth=False)
        # Lateral cheek rotation blade closes the hinge to the fluted brow.
        plane=lambda z,y,d:V((s*(.238-.95*z*z+d),y,z))
        A.panel(plane,[(-.047,.407),(.112,.434),(.17,.413),(.185,.354),(.15,.347),
              (.149,.31),(.191,.291),(.179,.201),(.125,.185),(.094,.278),(.042,.302),(-.05,.318)],
              steel,top=.005,thick=.065,b=.005)
        for pts,c in [(high,coal),(low,coal)]:
            K.sweep(pts,.006,c,mat='rubber',segments=6)
        K.sweep([high[3],(s*.096,.461,.264),(s*.096,.514,.168)],.005,edge,segments=6)
        bottom=xy([(0,-.043,.327),(.025,-.03,.309),(.055,-.013,.29),(.096,.008,.26),
                   (.124,.024,.238),(.161,.046,.195),(.172,.056,.141),(.193,.069,.057)])
        middle=xy([(0,.036,.292),(.025,.054,.282),(.055,.068,.271),(.096,.079,.25),
                   (.124,.092,.232),(.161,.105,.196),(.179,.111,.144),(.198,.127,.064)])
        shell([low,middle,bottom],steel,lambda p:(-.125*p.x,.007,-.042),mat='steel',smooth=False)
        K.sweep(bottom,.005,bright,segments=6)
        for k in [2,5]:
            K.sweep([low[k],middle[k],bottom[k]],.004,bright,segments=6)
        K.sweep([low[0],middle[0],bottom[0]],.005,navy,segments=6)
        A.panel(plane,[(-.146,.307),(-.091,.354),(.071,.33),(.121,.283),(.105,.158),(.066,.075),
                       (-.08,.121),(-.109,.19)],mid,top=-.006,thick=.051,b=.007)
        A.panel(plane,[(-.094,.387),(-.049,.396),(.005,.393),(.015,.308),(-.045,.291),(-.096,.303)],
                navy,top=.01,thick=.046,b=.008)
        K.rod((s*.224,.344,-.041),(s*.261,.344,-.041),.039,.038,edge,segments=8)
        A.panel(plane,[(.047,.238),(.086,.251),(.103,.164),(.04,.142)],edge,top=.002,thick=.061,b=.005)
        part(('L' if s>0 else 'R')+' pivot, fluted half visor and hooked bevor')
    # Each red tile is cut between matching points on the outer sweep and the inner rail.
    rail=[(.121,.553,.165,.707),(.044,.567,.054,.699),(-.035,.57,-.036,.681),
          (-.116,.54,-.139,.64),(-.184,.492,-.226,.581),(-.226,.423,-.292,.488),
          (-.247,.347,-.316,.376),(-.239,.262,-.314,.269),(-.242,.195,-.298,.18),(-.255,.149,-.277,.129)]
    K.sweep([(0,y,z) for z,y,_,_ in rail],[(.029,.043)]*len(rail),navy,mat='armor',segments=8,hint=(1,0,0))
    side=A.plane((0,0,0),across=(0,0,1),out=(1,0,0))
    for i,(a,b) in enumerate(zip(rail,rail[1:])):
        pts=[a[:2],a[2:],b[2:],b[:2]]
        r=.045-.002*i
        A.panel(side,pts,'#411f29',top=r-.004,thick=2*r-.008,b=.003)
        A.panel(side,A.shrink(pts,.946),red,top=r,thick=2*r,b=.006,edge='#b94f40')
    f=A.plane((0,.621,.146),up=(0,1,.282))
    A.panel(f,A.rect(0,0,.075,.12),navy,top=.006,thick=.028,b=.008)
    A.panel(f,[(-.022,.04),(.022,.04),(.014,-.041),(-.014,-.041)],cyan,
            top=.016,thick=.018,b=.005,mat='glass')
    part('Segmented garnet comb and inset turquoise')
