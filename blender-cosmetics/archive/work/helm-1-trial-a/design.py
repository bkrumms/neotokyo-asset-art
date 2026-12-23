# Sheet landmarks: front x=55..397, y=44..431, center 226; profile nose x=486, pivot x=740,
# rear x=920, height 384. Width/height .88, depth/height 1.13. Neck pivot at y=0.
# Crown, integral extended brow, shaped violet goggle, full chin/cheek band, rear liner and strap.
# Molded olive armor, dark rubber, magenta lens, brown leather and gunmetal fittings.
import math
COVERS='head'
def model(K,A,shell,part,w):
    green='#465848'; green2='#516451'; dark='#1a2223'; rubber='#10191a'; gray='#40494a'; brown='#62453a'; stitch='#a47b69'; violet='#a3429c'
    def radial(t,y,rx=.252,rz=.245,zc=-.015): return (rx*math.sin(t),y,zc+rz*math.cos(t))
    def inward(p):
        h=math.hypot(p.x,p.z+.015) or 1
        return (-.012*p.x/h,0,-.012*(p.z+.015)/h)
    def lerp(a,b,t): return a+(b-a)*t
    def interp(x,pts):
        for (a,u),(b,v) in zip(pts,pts[1:]):
            if x<=b: return lerp(u,v,max(0,min(1,(x-a)/(b-a))))
        return pts[-1][1]
    # Crown only; lower rear remains independently wrapped.
    A.loft([(.385,.249,.236,0,-.015),(.415,.247,.236,0,-.015),(.455,.235,.229,0,-.015),(.49,.216,.217,0,-.015),(.52,.184,.194,0,-.015),(.55,.14,.155,0,-.015),(.572,.085,.103,0,-.015),(.581,.004,.006,0,-.015)],green,'',mat='helm',p=.90,n=64)
    part('Crown')
    # Rear skirt behind the open eye port.
    angles=[1.22+(math.tau-2.44)*i/48 for i in range(49)]
    shell([[radial(t,y,rx,rz) for t in angles] for y,rx,rz in [(.16,.23,.225),(.25,.249,.239),(.39,.25,.238)]],green,inward,'',mat='helm')
    part('Rear shell')
    # A broad integral peak with sloped crown junction, not a straight floating shelf.
    angles=[-1.25+2.5*i/40 for i in range(41)]
    brow=[]
    for q in (0, .5, 1):
        brow.append([(radial(t,0,.249+.015*q,.236+.085*q)[0], .404+.019*(1-q)+.012*abs(t)/1.25, radial(t,0,.249+.015*q,.236+.085*q)[2]) for t in angles])
    shell(brow,green,(0,-.018,0),'',mat='helm')
    K.sweep(brow[-1],.0045,'#27392f','',mat='rubber',segments=8)
    part('Shaped peak')
    # Eye port bottom follows the raised central nose bridge and dropped cheeks.
    ang=[-1.2+2.4*i/48 for i in range(49)]
    def lower(t): return interp(abs(t),[(0,.284),(.24,.284),(.42,.261),(.72,.269),(1.0,.294),(1.2,.316)])
    def eye(rad, lift=0):
        return [[radial(t,lerp(lower(t)+lift,.385-lift,j/8),rad,rad*1.12,-.012) for t in ang] for j in range(9)]
    shell(eye(.259,-.009),rubber,(0,0,-.012),'',mat='rubber')
    shell(eye(.267,.002),violet,(0,0,-.006),'',mat='glass')
    for offset,color,r in [(-.008,rubber,.268),(.002,'#633660',.271)]:
        K.sweep([radial(t,lower(t)+offset,r,r*1.12,-.012) for t in ang],.004,color,'',mat='rubber',segments=8)
        K.sweep([radial(t,.385-offset,r,r*1.12,-.012) for t in ang],.004,color,'',mat='rubber',segments=8)
    for s in (-1,1):
        path=[radial(s*t,y,.270,.303,-.012) for t,y in [(.15,.366),(.62,.366),(.88,.34),(.72,.292),(.43,.28)]]
        K.sweep(path,.0012,'#d97acb','',mat='glass',segments=6)
    part('Contoured purple lens and twin seal')
    # Complete integral chin wraps continuously through the cheeks to rear.
    ang=[-math.pi+math.tau*i/80 for i in range(81)]
    def chin_top(t): return interp(abs(t),[(0,.265),(.25,.265),(.45,.246),(.78,.258),(1.15,.292),(1.5,.257),(2.3,.235),(math.pi,.235)])
    def chin_bottom(t): return interp(abs(t),[(0,.025),(.4,.037),(.8,.073),(1.2,.09),(1.6,.085),(2.3,.10),(math.pi,.105)])
    def chinpoint(t,k,add=0):
        a=abs(t); rx=interp(a,[(0,.258),(.7,.255),(1.5,.251),(math.pi,.229)])+add
        rz=interp(a,[(0,.335),(.7,.31),(1.5,.25),(math.pi,.225)])+add
        return radial(t,lerp(chin_bottom(t),chin_top(t),k),rx,rz,-.015)
    rows=[[chinpoint(t,j/8) for t in ang] for j in range(9)]
    shell(rows,green,inward,'',mat='helm')
    K.sweep([chinpoint(t,1,.002) for t in ang],.005,edge if False else '#273a31','',mat='rubber',segments=6)
    K.sweep([chinpoint(t,0,.001) for t in ang],.008,dark,'',mat='rubber',segments=8)
    part('Continuous cheek and chin band')
    # Angular front grille is layered flush to projected nose.
    f=A.plane((0,0,.322))
    A.panel(f,[(-.095,.17),(-.067,.202),(.067,.202),(.095,.17),(.071,.063),(.047,.027),(-.047,.027),(-.071,.063)],gray,'',top=.005,thick=.015,b=.004,mat='steel')
    A.panel(f,[(-.057,.154),(-.043,.174),(.043,.174),(.057,.154),(.049,.066),(.032,.043),(-.032,.043),(-.049,.066)],rubber,'',top=.019,thick=.006,b=.002,mat='rubber')
    for y in (.06,.078,.096,.114,.132,.15): K.bar((0,y,.348),(.043,.003,.004),'#737d79','',mat='steel',bevel=.002)
    part('Layered mouth grille')
    # Side mesh lies on curved cheek, surrounded by stepped inset frames.
    for s in (-1,1):
        ts=[s*t for t in (.85,.94,1.03,1.12,1.21)]
        mesh=[[chinpoint(t,k,.006) for t in ts] for k in (.30,.38,.46,.54)]
        shell(mesh,rubber,inward,'',mat='rubber')
        for k in (.32,.37,.42,.47,.52): K.sweep([chinpoint(t,k,.009) for t in ts],.002,'#606d66','',mat='steel',segments=6)
        for t in (ts[0],ts[-1]): K.sweep([chinpoint(t,k,.008) for k in (.3,.38,.46,.54)],.003,'#26362f','',mat='rubber',segments=6)
        # Narrow joint between front cheek and rear segment.
        t=s*1.5
        K.sweep([chinpoint(t,k,.003) for k in (.1,.3,.5,.7,.9)],.004,dark,'',mat='rubber',segments=6)
        # Fitted raised shoulder following the cheek across the side/rear junction.
        ts=[s*(.52+1.05*i/18) for i in range(19)]
        panel=[[chinpoint(t,k,.0045) for t in ts] for k in (.64,.72,.80,.88)]
        shell(panel,green2,inward,'',mat='helm')
        K.sweep([chinpoint(t,.64,.006) for t in ts],.0025,'#314239','',mat='rubber',segments=6)
    # Rear padded return and separate central closure continue the lower circumference.
    for lo,hi in [(2.0,2.55),(2.60,3.13),(-3.13,-2.60),(-2.55,-2.0)]:
        ts=[lo+(hi-lo)*i/12 for i in range(13)]
        shell([[chinpoint(t,k,.005) for t in ts] for k in (.03,.12,.20,.27)],dark,inward,'',mat='rubber')
        K.sweep([chinpoint(t,.27,.007) for t in ts],.003,gray,'',mat='rubber',segments=6)
    part('Inset cheek meshes and rear liner')
    # Leather band follows outside radius and is thickened inward.
    ang=[1.02+(math.tau-2.04)*i/80 for i in range(81)]
    def strap(t,y,r=.264): return radial(t,y,r,.257,-.015)
    shell([[strap(t,y) for t in ang] for y in (.307,.327,.347,.367)],brown,inward,'',mat='leather')
    for y in (.311,.363):
        K.sweep([strap(t,y,.267) for t in ang],.0017,stitch,'',mat='leather',segments=6)
        for i in range(0,80,2): K.sweep([strap(ang[i],y,.269),strap(ang[i+1],y,.269)],.0013,'#c39b83','',mat='leather',segments=5)
    for s in (-1,1):
        # Open frame follows tangent plane at side.
        t=s*1.57
        p=strap(t,.337,.272); x,y,z=p
        for yy in (.308,.366): K.sweep([(x,yy,z-.033),(x,yy,z+.033)],.0045,gray,'',mat='steel',segments=8)
        for zz in (z-.033,z+.033): K.sweep([(x,.308,zz),(x,.366,zz)],.0045,gray,'',mat='steel',segments=8)
        K.sweep([(x+s*.002,.309,z),(x+s*.002,.365,z)],.003,gray,'',mat='steel',segments=8)
    part('Stitched strap and open side buckles')
    # Moulded crown channels follow dome surface via measured stations.
    for s in (-1,1):
        for x in (.075,.165):
            # curved top from front over dome to rear
            path=[]
            for i in range(21):
                t=-1.05+2.1*i/20
                y=.392+.183*math.cos(t)*math.sqrt(max(0,1-(x/.255)**2))
                z=-.015+.238*math.sin(t)
                path.append((s*x,y,z))
            K.sweep(path,.003,'#293b32','',mat='rubber',segments=6)
        f=A.plane((s*.205,.475,-.015),across=(0,0,s),up=(0,1,0),out=(s,0,0))
        A.panel(f,[(-.06,0),(.01,.018),(.04,.005),(-.04,-.012)],dark,'',thick=.006,b=.001,mat='rubber')
    part('Crown channels and side vents')

