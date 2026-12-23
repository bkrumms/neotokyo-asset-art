# Red Light Saber - angular red energy blade, brass octagonal fork and
# graphite emitter, ribbed dark shaft with bronze-caged black pommel.
# Sheet front: blade width 47/815; fork width 147/815; grip width 44/815.
# Profile: blade depth ~32, fork ~58. Front and rear repeat and show matching
# brass faces. Y/Z radius/X radius: blade .53/.059/.035, fork .72/.174/.035,
# guard .38/.098/.049, palm 0/.038/.038. Grip extended for two hands.
import math

COVERS = None

def model(K, A, shell, part, w):
    dark='#252a30'
    gunmetal='#49535b'
    edge='#82909b'
    brass='#937042'
    gold='#caac74'
    gold_dark='#624d30'
    axis=(0,1,0)

    # A single continuous metal tube and shallow grip rails. The front hand
    # and support hand both have an unobstructed cylindrical gripping surface.
    K.rod((0,-.18,0),(0,.49,0),.031,.031,dark,segments=16)
    K.band((0,.111,0),axis,.038,.038,.469,gunmetal,segments=16,edge=edge,bevel=.003)
    for y in (-.121,-.102,.333,.350):
        K.band((0,y,0),axis,.0405,.0405,.013,dark,segments=16,edge=edge,bevel=.002)
    for angle in (0,math.pi/2,math.pi,math.pi*1.5):
        c,s=math.cos(angle),math.sin(angle)
        K.bar((.035*c,.117,.035*s),(.004,.200,.010),dark,mat='steel',bevel=.003,rot=(0,-angle,0))
        K.sweep([(.039*c,-.084,.039*s),(.039*c,.292,.039*s)],.0018,edge,segments=5)

    # Fluted nacelle and squared point give the guard a recognizable rear.
    K.band((0,-.135,0),axis,.044,.042,.029,brass,segments=12,edge=gold)
    K.band((0,-.158,0),axis,.042,.047,.032,brass,segments=12,edge=gold)
    K.solid([[(r*math.cos(k*math.tau/8),y,r*math.sin(k*math.tau/8)) for k in range(8)]
             for y,r in [(-.158,.036),(-.183,.042),(-.195,.033)]],[gunmetal,dark]*4,tip=(0,-.21,0))
    for k in range(4):
        angle=k*math.pi/2
        c,s=math.cos(angle),math.sin(angle)
        K.hullp([(r*c-t*s,y,r*s+t*c) for r,y,t in [
            (.036,-.131,-.012),(.036,-.131,.012),(.051,-.151,-.013),(.051,-.151,.013),
            (.051,-.177,-.012),(.051,-.177,.012),(.031,-.197,-.009),(.031,-.197,.009)]],
            brass,mat='gold',bevel=.003,edge=gold)
    part('Two-hand machined hilt and caged pointed pommel')['supportGrip']=.245

    # Cylindrical coupler transitions into a closed emitter, aligned to Y.
    for y,r1,r2,ln,col in [(.365,.041,.047,.022,brass),(.391,.053,.051,.031,brass),
                          (.419,.047,.047,.022,dark),(.445,.054,.060,.030,brass),
                          (.471,.061,.063,.029,gunmetal),(.493,.060,.060,.023,dark)]:
        K.band((0,y,0),axis,r1,r2,ln,col,segments=12,edge=gold if col==brass else edge,bevel=.003)
    for angle in range(8):
        a=angle*math.tau/8
        K.bar((.046*math.cos(a),.419,.046*math.sin(a)),(.007,.010,.013),
              brass,bevel=.0015,rot=(0,-a,0))
    # Angular forks wrap back into the thick receiver, leaving genuine open slots.
    for wing in (-1,1):
        outline=[(.042,.405),(.092,.413),(.176,.502),(.174,.687),(.114,.755),
                 (.105,.705),(.126,.672),(.126,.530),(.077,.478),(.051,.475)]
        K.extrude([(0,y,wing*z) for z,y in outline],.034,brass,mat='gold',bevel=.34,rim=gold)
        for s in (-1,1):
            f=A.plane((0,0,0),across=(0,0,wing),up=(0,1,0),out=(s,0,0))
            A.panel(f,[(.063,.424),(.087,.43),(.167,.508),(.165,.684),(.117,.738),
                       (.113,.704),(.137,.675),(.137,.522),(.081,.466)],
                    '#a48753','',top=.036,thick=.009,b=.003,mat='gold')
            K.sweep([(s*.037,y,wing*z) for z,y in [(.090,.439),(.163,.514),(.163,.679),(.123,.724)]],
                    .0024,gold,mat='gold',segments=6)
            for y,z in ((.51,.15),(.579,.15),(.639,.15),(.454,.075)):
                K.sweep([(s*.038,y,wing*(z-.012)),(s*.038,y-.010,wing*(z+.012))],
                        .0013,gold_dark,mat='gold',segments=5)
        clamp=[(.028,.485),(.061,.482),(.074,.508),(.074,.585),(.052,.557),(.038,.553)]
        K.extrude([(0,y,wing*z) for z,y in clamp],.044,gunmetal,mat='steel',bevel=.28,rim=edge)
        K.extrude([(0,y,wing*z) for z,y in [(.044,.49),(.061,.485),(.063,.543),(.051,.558)]],
                  .046,dark,bevel=.18,rim=gunmetal)
    part('Gold open pronged guard with dark blade emitter')

    # A narrow red faceted energy edge surrounds a brighter axial core.
    # The profile thickness is lower than the face width as shown in the sheet.
    def blade_ring(y,r,d):
        return [(0,y,-r),(.70*d,y,-.80*r),(d,y,-.37*r),(d,y,.37*r),
                (.70*d,y,.80*r),(0,y,r),(-.70*d,y,.80*r),(-d,y,.37*r),
                (-d,y,-.37*r),(-.70*d,y,-.80*r)]
    K.solid([blade_ring(y,r,d) for y,r,d in [(.484,.044,.028),(.525,.059,.034),(1.542,.059,.034)]],
            ['#b80f28','#d91a32','#ed4050','#d91a32','#b80f28']*2,mat='armor',tip=(0,1.62,0))
    for s in (-1,1):
        def lens(z,y,d): return (s*d*min(1,(1.62-y)/.078),y,z)
        A.panel(lens,[(-.024,.519),(.024,.519),(.025,1.535),(0,1.60),(-.025,1.535)],
                '#ff5767','',top=.036,thick=.012,b=.005,mat='glow_red')
    # Edge field stabilizers interrupt the perfectly straight silhouette.
    for y in (.667,.757,.851,1.018,1.25,1.352,1.452):
        for wing in (-1,1):
            K.extrude([(0,y-.012,wing*.052),(0,y-.008,wing*.063),
                       (0,y+.009,wing*.065),(0,y+.013,wing*.052)],
                      .012,'#b90e2b',mat='armor',bevel=.20,rim='#e63a4f')
    part('Red faceted energy edge and emissive central field')

