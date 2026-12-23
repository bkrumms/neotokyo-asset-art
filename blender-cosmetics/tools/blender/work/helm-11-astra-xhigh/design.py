"""Bitzball, 282x313 front, 387x330 profile. Rear inferred from plan view.
Y       X/2    Z+     Z-
.56     .124   .120   .194  raised maroon crown
.397    .244   .269   .313  brow and ear lip
.287    .243   .326   .277  jade shield, inset ear
.125    .261   .412   .213  gold cheek, purple roller, floating cage
.002    .153   .392   open  chin pad on lower rail
"""
from mathutils import Vector as V
from math import cos,sin,pi
COVERS='hair'
wine='#792d42'
lip='#933b4b'
dark='#171622'
foam='#262233'
gold='#b39d5f'
grape='#473777'
tube='#7994a1'

def model(K,A,shell,part,w):
    # Sections measured fore to aft. Rim climbs at the neck opening.
    rows=[]
    for z,width,base,top in [
        (-.318,.018,.383,.385),(-.313,.039,.383,.437),(-.293,.128,.364,.483),(-.247,.193,.348,.525),
        (-.183,.227,.329,.556),(-.094,.249,.297,.584),(.015,.25,.263,.592),
        (.069,.241,.3,.586),(.112,.226,.363,.574),(.184,.199,.398,.543),
        (.237,.143,.406,.492),(.268,.086,.409,.443),(.275,.025,.414,.42)]:
        rows.append([(s*width*x,base+(top-base)*y,z) for s,points in [
           (-1,[(1,0),(.985,.27),(.92,.486),(.814,.676),(.65,.829),(.46,.925),(.24,.981)]),
           (1,[(0,1),(.24,.981),(.46,.925),(.65,.829),(.814,.676),(.92,.486),(.985,.27),(1,0)])] for x,y in points])
    shell(rows,wine,lambda p:(-.099*p.x,-.024,-.08*p.z),mat='helm')
    rim=[r[0] for r in rows]+[r[-1] for r in reversed(rows)]+[rows[0][0]]
    K.sweep(rim,.009,dark,mat='rubber')
    # Short occipital padding with stepped underside leaves a high nape.
    shell([[(x*f,y-.065*abs(x/.228)**3,z*f) for x,z in
            [(-.223,-.039),(-.209,-.14),(-.149,-.225),(-.071,-.26),(0,-.265),(.071,-.26),(.149,-.225),(.209,-.14),(.223,-.039)]]
           for f,y in [(.91,.202),(1,.239),(1.036,.369),(.96,.422)]],foam,
            lambda p:(-.11*p.x,0,-.11*p.z),mat='rubber')
    # Twin outlined inlays follow the rake of the forehead.
    for s in [-1,1]:
        def square(x,y,d):
            return V((s*x,y,.268-.66*(y-.443)-.75*x*x+d))
        for x,y,w,h in [(.027,.446,.045,.005),(.027,.482,.045,.005),
                        (.007,.464,.005,.039),(.047,.464,.005,.039)]:
            A.panel(square,A.rect(x,y,w,h),'#d69599',top=.008,thick=.014,b=.0008)
    part('Claret crown with cutaway neck and padded seam')
    shield=[]
    for y,x,z,bend,drop in [(.21,.198,.283,.138,.032),(.23,.218,.306,.163,.025),
        (.286,.228,.33,.183,.003),(.338,.221,.323,.184,-.022),(.39,.199,.295,.165,-.047),
        (.417,.184,.255,.139,-.052)]:
        shield.append([(x*sin(pi*i/26),y+drop*(i/12)**2,z-bend*(1-cos(pi*i/26))-.112*(abs(i)/12)**5) for i in range(-12,13)])
    shell(shield,'#518665',lambda p:(-.056*p.x,0,-.017),mat='glass')
    for line in [shield[0],shield[-1]]+[[r[i] for r in shield] for i in [0,-1]]:
        K.sweep(line,.009,dark,mat='rubber')
    part('Bottle green shield and seal')
    for s in [-1,1]:
        def side(z,y,d=0):
            return V((s*(.251-1.48*(z+.01)**2+d),y,z))
        def cheek(z,y,d=0):
            return V((s*(.251-.65*(z+.007)**2+d),y,z))
        A.panel(side,[(.058,.208),(.134,.214),(.123,.317),(.108,.352),(.034,.343)],dark,top=-.022,thick=.052,mat='rubber')
        plate=[(-.276,.375),(-.232,.46),(-.179,.494),(-.054,.476),(.044,.449),(.117,.366),
               (.088,.337),(.083,.255),(.116,.218),(.071,.215),(.036,.237),(.009,.286)]
        A.panel(side,plate,lip,top=.009,thick=.054,b=.007,edge='#9f4554')
        vent=[(-.122,.384),(-.065,.444),(.052,.425),(.053,.415),(-.033,.423),
              (-.086,.362),(-.016,.299),(-.041,.31)]
        A.panel(side,vent,dark,top=.016,thick=.028,b=.003,mat='rubber',edge='#431c32')
        A.panel(cheek,[(-.254,.349),(-.123,.331),(.016,.301),(.12,.207),(.093,.065),
                       (-.032,.054),(-.207,.182)],foam,top=-.011,thick=.081,mat='rubber')
        A.panel(cheek,[(-.267,.238),(-.196,.203),(-.066,.104),(.076,.082),(.129,.09),(.091,.025),
                       (.007,.014),(-.114,.089),(-.245,.184)],grape,top=.014,thick=.071,b=.009)
        A.panel(cheek,[(-.196,.333),(-.044,.308),(.045,.253),(-.12,.27),(-.118,.147),(-.189,.193)],
                gold,top=.015,thick=.069,b=.006)
        A.panel(cheek,[(-.111,.26),(.026,.254),(.107,.21),(.098,.093),(.026,.074),(-.109,.147)],
                gold,top=.021,thick=.078,b=.007)
        A.panel(cheek,[(-.092,.298),(.009,.286),(.057,.23),(.063,.165),(-.053,.172)],
                gold,top=.015,thick=.065,b=.005)
        for x,r,c in [(.21,.082,dark),(.252,.069,grape),(.261,.048,'#715298')]:
            K.rod((s*(x-.065),.136,.103),(s*x,.136,.103),r,r*.96,c,segments=10,bevel=.004)
        part(('L' if s>0 else 'R')+' ear relief, cheek pad and violet ratchet')
    # Welded cage. Each return shares coordinates with both adjacent rails.
    rails=[[(.263,.212,.085),(.255,.213,.188),(.209,.216,.306),(.116,.216,.382),(0,.216,.401)],
           [(.266,.166,.062),(.264,.165,.207),(.226,.165,.336),(.123,.164,.404),(0,.163,.423)],
           [(.265,.076,.06),(.237,.043,.198),(.196,.012,.312),(.096,-.002,.381),(0,-.004,.393)]]
    def bar(points):
        K.sweep(points,.012,tube,mat='steel',segments=9,hint=(0,1,0))
    for row in rails:
        bar([(-x,y,z) for x,y,z in row[:-1]]+row[::-1])
    for s in [-1,1]:
        for i in [0,1,3]:
            bar([(row[i][0]*s,*row[i][1:]) for row in rails])

    K.sweep([(-.197,.012,.312),(-.122,.018,.29),(0,.025,.267),(.122,.018,.29),(.197,.012,.312)],.009,tube)
    A.panel(A.plane((0,.023,.295)),[(-.069,-.004),(-.041,.042),(.039,.042),(.07,-.004),(.045,-.023),(-.046,-.023)],
            '#667b89',top=.005,thick=.049,b=.009)
    part('Open steel cage on rollers with chin cradle')
