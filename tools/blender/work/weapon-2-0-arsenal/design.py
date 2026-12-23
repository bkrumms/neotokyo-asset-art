"""Rolled Up Newspaper. Match the long swept outer fold and doubled inner
return of the first two broadsides. Forward tilt follows Rook's +Y carry.
The narrow view shows a roll tighter across X. Palm at v462, u150.
  feature         sheet v    half width    half thickness
  rolled edge       66         .115           .069
  outer crease     198         .090           .061
  second leaf      212         .036           .033
  collar           412         .049           .042
  palm             462         .038           .036
  folded tail      574         .059           .039
  torn corner      678         .008           .012
"""
import math
COVERS=None
PAPER='Indigo newsprint'
TAPE='Spiral tape'
SHADE,COOL,LIGHT,EDGE='#494961','#86869f','#a7a8c4','#e3e2ee'
INK='#262539'

def model(K,A,shell,part,w):
    K.R.MATERIALS[PAPER]=(.72,.025,None,0)
    K.R.MATERIALS[TAPE]=(.57,.04,None,0)
    main=[(-.061,.001,.036,.033,.0),(.001,0,.037,.036,0),
          (.041,.001,.039,.036,0),(.075,.005,.052,.043,.07),
          (.156,.007,.063,.047,.13),(.244,.003,.076,.054,.18),
          (.323,-.008,.088,.059,.25),(.409,-.031,.101,.064,.39),
          (.473,-.05,.109,.068,.43),(.508,-.068,.115,.069,.49)]
    leaf=[(.053,-.016,.025,.024,.03),(.128,-.047,.028,.024,.12),
          (.212,-.072,.035,.027,.22),(.294,-.110,.041,.031,.41),
          (.363,-.16,.045,.034,.59),(.389,-.18,.046,.035,.66)]
    tail=[(-.249,-.114,.005,.005,-.33),(-.216,-.101,.017,.016,-.34),
          (-.19,-.079,.034,.025,-.53),(-.133,-.033,.056,.039,-.46),
          (-.096,-.016,.047,.039,-.22),(-.042,-.004,.038,.035,-.04)]
    def on(curve,u,angle,r=1):
        i=min(len(curve)-2,int(u))
        y,z,w,d,b=[a+(c-a)*(u-i) for a,c in zip(curve[i],curve[i+1])]
        off=w*r*math.sin(angle)
        return (d*r*math.cos(angle),y+off*math.sin(b),z+off*math.cos(b))
    def roll(curve,head=False):
        count=24
        def ring(u,r):
            return [on(curve,u,math.tau*k/count,r) for k in range(count)]
        n=len(curve)-1
        outer=[ring(i,1) for i in range(n+1)]
        K.solid(outer+[ring(n,.918),ring(n-.76,.83)],
          [LIGHT,LIGHT,COOL,COOL,COOL,SHADE,SHADE,SHADE,COOL,COOL,LIGHT,EDGE,
           LIGHT,LIGHT,COOL,COOL,SHADE,SHADE,SHADE,COOL,COOL,LIGHT,EDGE,LIGHT],
           '',PAPER,False,caps=False)
        # Nested rolled paper edges, with a dark recessed core.
        for i in range(3):
            r=.918-.215*i
            K.solid([ring(n-.66,r+.048),ring(n-.04-i*.042,r),
                     ring(n-.04-i*.042,r-.088),ring(n-.62,r-.12)],
                    [EDGE if i%2==0 else LIGHT,COOL,LIGHT],'',PAPER,True,caps=False)
        K.solid([ring(n-.88,.98),ring(n-.57,.79)],[SHADE],'',PAPER,False)
        for a in (.48,math.pi+.48):
            rows=[[on(curve,i,a+v,r) for v,r in ((-.035,1.004),(.025,1.017),(.054,1.01))]
                  for i in range(3 if head else 0,len(curve))]
            shell(rows,EDGE,lambda p:(-p.x*.105,0,0),mat=PAPER,smooth=False)
    roll(main,True)
    roll(leaf)
    part('Nested folded pages and short inner return')
    # The broad page carries staggered lines of type and two headline rules.
    # Follow the same cone exactly so printing never floats off a bent page.
    for curve,n,begin in [(main,14,3.23),(leaf,8,1.17)]:
        for side in [0,math.pi]:
            for j in range(n):
                u=begin+(len(curve)-1.35-begin)*j/(n-1)
                a=side-.91+j%4*.056
                b=side+.27
                height=.113 if j in (4,10) else .037
                face=[[on(curve,u+du,a+(b-a)*k/6,1.019) for k in range(7)] for du in (0,height)]
                shell(face,SHADE if j not in (4,10) else LIGHT,
                      lambda p:(-p.x*.13,0,0),mat=PAPER,smooth=False)
    part('Printed columns on both leaves')
    roll(tail)
    K.rod((0,-.057,0),(0,.061,0),.04,.042,INK,mat=TAPE,segments=16,bevel=.002,edge=SHADE)
    K.sweep([(.0408*math.cos(t),-.055+t*.0041,.0408*math.sin(t))
             for t in [i*math.tau/16 for i in range(74)]],.003,'#343242',mat=TAPE,segments=5,end='flat')
    for y in [-.051,.048]:
        K.band((0,y,0),(0,1,0),.042,.042,.011,INK,mat=TAPE,segments=16,bevel=.001,edge=COOL)
    part('Narrow tied grip and turned lower corner')
