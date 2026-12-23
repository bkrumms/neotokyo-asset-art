# Energy Sword - original narrow paired cyan blades, central open oval and
# unequal recurved aft tips. The generated sheet suggests faceted metallic
# edges, inset dark blue emitter, and blue-gray construction. Its elongated
# hilt is inconsistent with the icon; the original internal palm grip is kept.
# Game span (-.543 .. .867)=1.410; broad width about .36. Profile thickness
# .035 at upper shaft, .051 at widest shoulder, .047 around hand.
# The repeated broad faces and profile show a matching reverse with solid roots.
import math

COVERS = None

def model(K, A, shell, part, w):
    blue='#4a96b3'
    pale='#b7e8f4'
    bright='#77c4de'
    shaded='#377f9e'
    dark='#162b3d'
    collar='#315970'
    steel='#8096a5'

    # Compact rubber pad on a solid central tang leaves the upper opening
    # unobstructed and fixes the fist at Y=0.
    K.rod((0,-.107,0),(0,.095,0),.030,.029,dark,segments=12)
    A.loft([(-.087,.030,.034,0,0),(-.070,.037,.041,0,0),(.067,.037,.041,0,0),(.083,.031,.035,0,0)],
           '#304052','',mat='rubber',p=.75,n=12)
    for y in (-.057,-.019,.019,.057):
        K.band((0,y,0),(0,1,0),.037,.037,.008,'#222e3a',mat='rubber',segments=12,bevel=.001)
    K.band((0,-.09,0),(0,1,0),.044,.045,.019,steel,segments=10,edge='#acbfc9')
    K.band((0,.083,0),(0,1,0),.039,.039,.014,collar,segments=10,edge=steel)
    part('Compact internal hand grip and end ferrules')

    # Two emitter arms anchor the light blades below the palm, with open space
    # on the forward side. All faces have actual thickness.
    for side in (-1,1):
        outline=[(.017,-.119),(.065,-.135),(.126,-.122),(.150,-.080),
                 (.137,-.057),(.106,-.083),(.050,-.080),(.025,-.063)]
        K.extrude([(0,y,side*z) for z,y in outline],.041,collar,mat='steel',bevel=.3,rim=steel)
        for s in (-1,1):
            f=A.plane((0,0,0),across=(0,0,side),up=(0,1,0),out=(s,0,0))
            A.panel(f,[(.022,-.110),(.067,-.125),(.120,-.115),(.136,-.087),
                       (.125,-.083),(.107,-.098),(.052,-.092)],dark,'',
                    top=.044,thick=.012,b=.003,mat='steel')
            K.sweep([(s*.045,y,side*z) for z,y in [(.040,-.111),(.070,-.113),(.113,-.106),(.129,-.088)]],
                    .0023,bright,mat='glow_blue',segments=6)
        # Long metallic retaining pads are inset into each wing's shoulder.
        K.bar((0,-.087,side*.13),(.044,.047,.025),collar,bevel=.009,edge=steel)
    part('Internal fork emitter bridge and retaining pads')

    # Both solid swept blades are defined by measured silhouette stations.
    # Outer and inner U coordinates follow the original art's paired leaves.
    sphere=.00632287
    def coord(u,v,x): return (x,(137-v)*sphere,(25-u)*sphere)
    left=[(218,16,17,.006),(205,11,15,.015),(185,4,12,.024),(165,0,9,.034),
          (145,0,8,.044),(126,0,8,.047),(111,1,15,.050),(100,4,21,.047),
          (76,10,24,.039),(49,16,24,.028),(20,20,24,.016),(4,22,23.5,.006)]
    right=[(191,47,48,.005),(174,43,50,.017),(157,42,55,.035),(141,43,58,.046),
           (122,42,55,.050),(111,36,49,.050),(100,30,45,.045),
           (77,29,37,.039),(50,29,33,.028),(20,29,31,.016),(4,29,30.5,.006)]
    for stations,tail,tip in [(left,(17,223),(23,0)),(right,(48,195),(29,0))]:
        def section(v,a,b,d):
            mid=(a+b)*.5
            return [coord(a,v,0),coord(mid-.23*(b-a),v,.73*d),coord(mid,v,d),
                    coord(mid+.23*(b-a),v,.73*d),coord(b,v,0),
                    coord(mid+.23*(b-a),v,-.73*d),coord(mid,v,-d),coord(mid-.23*(b-a),v,-.73*d)]
        # Thin tails taper to a single sharp point. Upper end is a separate
        # point on the same closed solid; no paper-thin stand-in faces.
        rings=[section(v,a,b,d) for v,a,b,d in stations]
        vertices=sum(rings,[])
        vertices.extend([coord(tail[0],tail[1],0),coord(tip[0],tip[1],0)])
        colors=[pale,bright,blue,shaded,shaded,blue,bright,pale]
        faces=[]
        shades=[]
        for row in range(len(rings)-1):
            for i in range(8):
                j=(i+1)%8
                faces.append([row*8+i,row*8+j,(row+1)*8+j,(row+1)*8+i])
                shades.append(colors[i])
        for i in range(8):
            j=(i+1)%8
            faces.extend([[i,j,len(vertices)-2],[(len(rings)-1)*8+i,(len(rings)-1)*8+j,len(vertices)-1]])
            shades.extend([colors[i],colors[i]])
        K.R.closed_solid(vertices,faces,shades,'armor','none',False)
        # The two central luminous tracing ridges lie on the actual solid.
        for s in (-1,1):
            points=[coord((a+b)*.5,v,s*(d-.001)) for v,a,b,d in stations[1:-1]]
            K.sweep(points,[.0018+.0015*math.sin(math.pi*i/(len(points)-1)) for i in range(len(points))],
                    bright,mat='glow_blue',segments=6)
    part('Two independent cyan faceted energy blades with recurved aft tips')


