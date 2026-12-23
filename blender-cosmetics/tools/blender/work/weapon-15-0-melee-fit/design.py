"""Charge Blade, twin axe. First complete broadside is u=175, v=10..702.
Game axes use the right palm as origin and +Y toward the spike.
The central haft is deliberately longer where the icon crops it.

   landmark        height      half span z    depth x
   blade tip        1.660         .055          .022
   cleaver points   1.535         .234          .010
   X frame          1.126         .098          .090
   crescent belly   1.089         .514          .047
   lower tips        .578         .205          .010
   amber cell        .735         .039          .082
   left palm         .310         .041          .041
   right palm        .000         .041          .041
   pommel           -.400         .067          .054
The sheet shows the deployed axe. During the overhead cut each crescent
turns on a separate pin and the central blade telescopes up the throat.
The axe spans 277/692 of the broadside height. The X brace and its
opposite plate close over the same throat, 50/694 in the edge view.
Both sides retain the silver crescent grinds, teal X and amber cell.
The sheet omits the extended sword. Two hollow sleeves inside the
approved axe carry the chisel to .532 + 1.5 * (2.188 - .532) = 3.016.
"""
import math
from mathutils import Matrix

COVERS=None
NIGHT,CHAR,IRIS,MAUVE,LAVENDER='#161928','#272937','#44405a','#5d5878','#8986a8'
OXIDE,PETROL,TEAL,ICE='#273e4b','#466877','#7195a0','#b9d3df'
GUN,STEEL,EDGE,WHITE='#495262','#7e8b9c','#c6d1db','#f0f6ff'
BRASS,HONEY,FIRE='#af6e20','#f9b52d','#ffeb99'
METAL='Split temper steel'
GRIP='Wrapped graphite'
CORE='Charged cell'


def model(K,A,shell,part,w):
    K.R.MATERIALS[METAL]=(.31,.44,None,0)
    K.R.MATERIALS[GRIP]=(.58,.07,None,0)
    K.R.MATERIALS[CORE]=(.25,.13,'#ffa01c',1.08)
    def rod(a,b,r,q,c,edge=STEEL,n=12,bevel=.002,mat=METAL):
        K.rod((0,a,0),(0,b,0),r,q,c,mat=mat,segments=n,bevel=bevel,edge=edge)
    def rivet(y,z,x,r,c=STEEL):
        for s in (-1,1):
            for a,b,d,e,t in [(x-.009,x+.002,r*1.21,r*1.17,NIGHT),
                                 (x+.001,x+.009,r,r*.85,c)]:
                K.rod((s*a,y,z),(s*b,y,z),d,e,t,mat=METAL,segments=10,bevel=.0016,edge=EDGE if t!=NIGHT else GUN)
    def panel(poly,x,d,c,bevel=.004,rim=EDGE,mat=METAL):
        for s in (-1,1):
            A.panel(lambda z,y,u:(s*u,y,z),poly,c,'',x,d,bevel,mat,rim)
    def body(poly,x,c,bevel=.004,rim=EDGE):
        A.panel(lambda z,y,u:(u,y,z),poly,c,'',x,2*x,bevel,METAL,rim)

    # A continuous core through both wraps. A bare band separates the two palms.
    rod(-.172,.498,.036,.037,OXIDE,TEAL,16)
    for i,(lo,hi,c) in enumerate([(-.116,.121,IRIS),(.189,.418,PETROL)]):
        rod(lo,hi,.041,.041,c,MAUVE if i==0 else TEAL,16,.003,GRIP)
        for j in range(7):
            y=lo+.019+j*(hi-lo-.04)/6
            path=[(.0406*math.cos(t),y+.011*math.sin(t),.0406*math.sin(t))
                  for t in [math.tau*k/18 for k in range(19)]]
            K.sweep(path,.0026,NIGHT if not i else OXIDE,mat=GRIP,segments=5,end='flat')
        for y in (lo,hi):
            rod(y-.011,y+.011,.047,.047,CHAR,STEEL,14)
    rod(.132,.178,.039,.039,TEAL,ICE,12)
    rod(.146,.164,.04,.04,GUN,EDGE,12)
    rod(-.17,-.12,.055,.048,STEEL,EDGE,12)
    rod(-.192,-.164,.069,.061,GUN,EDGE,10)
    rod(-.300,-.186,.055,.067,CHAR,MAUVE,10)
    rod(-.381,-.276,.041,.061,STEEL,EDGE,8)
    rod(-.400,-.35,.004,.05,GUN,EDGE,8)
    for s in (-1,1):
        body([(s*z,y) for z,y in [(.041,-.204),(.095,-.24),(.098,-.332),(.077,-.353),
             (.074,-.264),(.041,-.257)]],.026,GUN,.005,EDGE)
        panel([(s*z,y) for z,y in [(.009,-.197),(.052,-.206),(.041,-.306),(.005,-.344)]],
              .061,.038,GUN,.003,STEEL)
    rivet(-.232,0,.062,.013)
    part('Twin wrapped grips and clawed counterweight')['supportGrip']=.31

    # Guard notch and recessed crystal in a steel carriage.
    body([(-.127,.493),(-.108,.532),(.099,.532),(.127,.502),(.127,.38),(.106,.37),
          (.10,.449),(-.125,.449)],.066,IRIS,.007,LAVENDER)
    panel([(-.102,.463),(-.101,.502),(.095,.502),(.109,.463)],.069,.021,CHAR,.003,MAUVE)
    for z in (-.08,.078):
        rivet(.483,z,.070,.010)
    rod(.51,.581,.068,.058,CHAR,STEEL)
    rod(.551,.58,.062,.062,PETROL,ICE)
    rod(.57,1.205,.059,.079,OXIDE,STEEL,12)
    for s in (-1,1):
        K.rod((0,.58,s*.043),(0,1.12,s*.058),.026,.034,STEEL,mat=METAL,segments=10,bevel=.003,edge=EDGE)
        K.rod((0,.586,s*.055),(0,.842,s*.063),.021,.021,TEAL,mat=METAL,segments=8,bevel=.002,edge=ICE)
    for y in (.589,.845,.908):
        rod(y-.011,y+.011,.079,.079,GUN,EDGE)
    jewel=[(0,.608),(-.033,.645),(-.032,.815),(0,.847),(.032,.815),(.033,.645)]
    panel(A.shrink(jewel,1.14),.068,.042,NIGHT,.004,STEEL)
    panel(jewel,.079,.028,BRASS,.004,FIRE)
    panel(A.shrink(jewel,.8),.083,.016,HONEY,.003,FIRE,CORE)
    panel([(-.012,.651),(-.004,.639),(-.004,.799),(-.012,.779)],.085,.005,FIRE,.0008,WHITE,CORE)
    for y in (.688,.758):
        panel([(-.019,y+.031),(-.018,y+.039),(.018,y+.004),(.018,y)],.086,.007,FIRE,.0005,WHITE,CORE)
    part('Notched guard, brushed steel guides and illuminated amber cell')
    # Both flanges have a hollow return below the hub. Each hinge spans
    # the two cover plates and the volume swept by the cleaver root.
    frame=[(-.098,1.304),(.098,1.304),(.098,.972),(0,.884),(-.098,.972)]
    body(frame,.062,NIGHT,.009,OXIDE)
    for s in (-1,1):
        poly=[(s*z,y) for z,y in [(.055,1.255),(.167,1.292),(.222,1.343),(.261,1.325),
                                  (.25,1.012),(.214,1.029),(.184,1.068),(.070,1.063)]]
        body(poly,.050,CHAR,.009,IRIS)
        panel(A.shrink(poly,.935),.058,.023,OXIDE,.005,TEAL)
        panel([(s*z,y) for z,y in [(.097,1.263),(.185,1.293),(.22,1.332),(.22,1.223),(.17,1.184),(.098,1.184)]],
              .064,.013,PETROL,.004,ICE)
        panel([(s*z,y) for z,y in [(.103,1.174),(.21,1.174),(.207,1.117),(.097,1.122)]],
              .063,.013,IRIS,.004,LAVENDER)
        rivet(1.136,s*.221,.072,.022)
    panel(frame,.078,.032,TEAL,.007,ICE)
    panel(A.shrink(frame,.882),.082,.018,NIGHT,.004,OXIDE)
    panel(A.shrink(frame,.757),.084,.009,IRIS,.004,MAUVE)
    panel([(-.055,1.27),(.055,1.27),(.033,1.233),(-.033,1.233)],.089,.014,STEEL,.003,ICE)
    panel([(-.056,.987),(0,.93),(.056,.987),(.033,1.017),(-.033,1.017)],.089,.014,PETROL,.004,ICE)
    cross=[(-.085,1.038),(-.085,1.088),(-.024,1.152),(-.085,1.22),(-.085,1.269),
           (0,1.181),(.085,1.269),(.085,1.22),(.024,1.152),(.085,1.088),(.085,1.038),(0,1.123)]
    panel(cross,.095,.022,TEAL,.004,ICE)
    part('Pierced petrol yoke with paired pivot bolts and inset X brace')

    # A common single-edged section leaves clearance for each moving
    # stage. The ridge, spine and cutting bevel continue around the back.
    def section(offset):
        x=.024+offset
        half=[(0,-.065-1.45*offset),(x,-.026-.65*offset),(x,-.010),
              (x+.001,-.006),(x+.001,.018),(x,.022),
              (x,.055+.85*offset),(x-.003,.059+offset)]
        return half+[(-u,z) for u,z in half[:0:-1]]

    def sleeve(base,mouth,bore,slide,name):
        # Loop back down the bore to leave both ends open. The recessed
        # seam and polished return are part of the wall at the mouth.
        face=[EDGE,MAUVE,LAVENDER,IRIS,NIGHT,MAUVE,STEEL]
        outside=face+[OXIDE]+face[::-1]
        rings=[(base,bore+.006,outside),(mouth-.023,bore+.006,[GUN]),
               (mouth-.019,bore+.004,[OXIDE]),(mouth-.013,bore+.004,[ICE]),
               (mouth-.010,bore+.006,[PETROL]),(mouth-.003,bore+.006,[EDGE]),
               (mouth,bore+.004,[STEEL]),(mouth,bore,[NIGHT]),(base,bore,[GUN])]
        n=len(outside)
        verts,faces,colors=[],[],[]
        for i,(y,offset,palette) in enumerate(rings):
            verts.extend((x,y,z) for x,z in section(offset))
            a,b=i*n,(i+1)%len(rings)*n
            for j in range(n):
                k=(j+1)%n
                faces.append([a+j,a+k,b+k,b+j])
                colors.append(palette[j%len(palette)])
        K.R.closed_solid(verts,faces,colors,METAL,'none',False)
        part(name,{'dy':slide})

    # Slides are absolute offsets from the grip. Minimum engagement at
    # full stroke is .050 in the yoke, .050 and .054 in the sleeves.
    sleeve(.968,1.296,.010,.286,'Outer sliding blade and teal lock')
    sleeve(.872,1.300,.000,.660,'Inner sliding blade and teal lock')
    K.blade([((0,.550,0),.039,.039),((0,.624,0),.054,.052),((0,1.263,0),.054,.052),
             ((0,1.33,0),.061,.056),((0,1.554,0),.062,.054)],.021,MAUVE,EDGE,
             tip=(0,1.660,-.057),profile='single',mat=METAL)
    panel([(-.016,.606),(.018,.626),(.018,1.30),(.027,1.551),(-.016,1.60)],
          .022,.011,IRIS,.0015,LAVENDER)
    for y in (1.331,1.414,1.497):
        panel([(-.019,y),(-.019,y+.024),(.042,y+.065),(.042,y+.044)],.024,.011,LAVENDER,.001,STEEL)
    part('Telescoping chisel point',{'dy':1.356})

    # Each crescent has a diamond grind, a broad silver cutting bevel and
    # two long lavender facets. Tip taper is both transverse and axial.
    #   v       inner   outer   body half-thickness
    stations=[(.580,.202,.206,.004),(.655,.203,.285,.018),(.760,.204,.379,.030),
              (.865,.205,.443,.036),(.965,.207,.488,.043),(1.060,.208,.508,.045),
              (1.158,.210,.511,.045),(1.242,.212,.491,.041),(1.334,.218,.447,.036),
              (1.412,.223,.383,.028),(1.485,.229,.304,.017),(1.542,.232,.236,.003)]
    for s in (-1,1):
        rings=[]
        for y,a,b,h in stations:
            width=b-a
            bevel=min(width*.54,.082)
            lip=a+min(.018,width*.10)
            mid=a+(b-bevel-a)*.50
            edge=b-bevel
            outline=[(h*.55,a),(h,lip),(h*1.15,mid),(h,edge),(h*.92,edge+.06*bevel),
                     (h*.22,b-.12*bevel),(0,b)]
            contour=outline+[(-x,z) for x,z in outline[-2::-1]]
            rings.append([(x,y,s*z) for x,z in contour])
        K.solid(rings,[LAVENDER,MAUVE,IRIS,STEEL,EDGE,WHITE,WHITE,EDGE,STEEL,IRIS,MAUVE,LAVENDER,CHAR],
                '',METAL,False)
        # The tang overlaps the fixed pivot. Its leading corner remains
        # hidden behind the circular pin when the edge is deployed.
        tongue=[(.158,1.094),(.159,1.169),(.199,1.205),(.254,1.341),(.294,1.09),(.237,1.012)]
        body([(s*z,y) for z,y in tongue],.038,IRIS,.004,MAUVE)
        for y,z,h in [(.774,.267,.036),(.975,.349,.047),(1.178,.368,.047),(1.353,.319,.037)]:
            rivet(y,s*z,h,.0165)
        obj=part(('Near' if s==1 else 'Far')+' forged crescent',{'rx':s*.211})
        pivot=K.B((0,1.136,s*.221))
        obj.data.transform(Matrix.Translation(-pivot))
        obj.location=pivot
