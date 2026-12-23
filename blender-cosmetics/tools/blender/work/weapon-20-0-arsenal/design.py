# Sword of Masters - frosty silver blade and three triangles, blue winged guard
# and gold central diamond from the original. The paired views repeat the face;
# side view shows narrow blade and rounded cross-guard.
# Sheet landmarks (700px height): shaft at v40 width 36/depth 23,
# flare v387 width 74/depth 31, wing at v472 width 236/depth 44.
# Game section (Y, half-width, half-depth): 1.52/.046/.028, .77/.09/.035,
# .55/.052/.036, guard .47/.295/.059. Extended hilt fits two palms.
import math

COVERS = None

def model(K, A, shell, part, w):
    blue = '#20457e'
    blue_edge = '#527bad'
    blue_dark = '#172d55'
    silver = '#9fbdc6'
    pale = '#d9e9ed'
    shadow = '#5e7c85'
    gold = '#d6a34d'

    K.rod((0,-.151,0),(0,.48,0),.028,.028,blue_dark,segments=12)
    A.loft([(-.125,.031,.031,0,0),(-.109,.041,.04,0,0),(.332,.04,.04,0,0),(.36,.038,.036,0,0)],blue,'',mat='steel',p=.85,n=16)
    points=[]
    for i in range(181):
        t=i/180
        angle=t*math.tau*8.1
        points.append((.040*math.cos(angle),-.113+.467*t,.040*math.sin(angle)))
    K.sweep([(x*.985,y,z*.985) for x,y,z in points],.0044,blue_dark,mat='steel',segments=6)
    K.sweep([(x*.985,y+.010,z*.985) for x,y,z in points],.0027,blue_edge,mat='steel',segments=6)
    # Asymmetric angled termination, visible from both blade faces.
    def hex_ring(y,z,r,x):
        return [(x*math.cos(a*math.tau/8),y,z+r*math.sin(a*math.tau/8)) for a in range(8)]
    K.solid([hex_ring(-.118,0,.039,.040),hex_ring(-.153,-.018,.045,.042),
             hex_ring(-.19,-.057,.027,.027)], [blue,blue_edge,blue_dark,blue]*2,
            tip=(0,-.22,-.067))
    part('Blue spiral-wrapped grip and swept steel pommel')['supportGrip']=.245

    # Flared shield-shaped ricasso is integral with the double-edged blade.
    # Width rings taper through the concave neck and expand around the crest.
    sections=[(.494,.030,.031),(.55,.040,.033),(.588,.041,.034),
              (.624,.049,.035),(.65,.070,.037),(.672,.091,.037),
              (.716,.091,.037),(.736,.072,.037),(.762,.055,.032),
              (.81,.047,.028),(1.52,.043,.028)]
    def blade_ring(y,r,d):
        return [(0,y,-r),(.72*d,y,-.72*r),(d,y,-.21*r),
                (d,y,.21*r),(.72*d,y,.72*r),(0,y,r),
                (-.72*d,y,.72*r),(-d,y,.21*r),(-d,y,-.21*r),(-.72*d,y,-.72*r)]
    K.solid([blade_ring(y,r,d) for y,r,d in sections],
            [pale,shadow,'#c5dce0',silver,pale,pale,silver,'#c5dce0',shadow,pale],
            tip=(0,1.61,0))
    # Recessed triangular heraldic crest with individually chamfered triangles.
    for s in (-1,1):
        f=A.plane((0,0,0),across=(0,0,1),up=(0,1,0),out=(s,0,0))
        A.panel(f,[(-.057,.672),(.057,.672),(0,.751)],shadow,'',top=.039,thick=.016,b=.003,mat='steel')
        A.panel(f,[(-.048,.677),(.048,.677),(0,.740)],'#293f49','',top=.043,thick=.009,b=.0015,mat='steel')
        triangles=[[(-.044,.681),(-.003,.681),(-.024,.710)],
                   [(.003,.681),(.044,.681),(.024,.710)],
                   [(-.021,.713),(.021,.713),(0,.735)]]
        for poly in triangles:
            A.panel(f,poly,'#bacbd0','',top=.045,thick=.006,b=.0015,mat='steel')
    part('Faceted silver blade and triple-triangle ricasso')

    # Curved collar obscures the tang while clearing both hand placements.
    # The fork assembly is a solid, depth-bearing form with a faceted gold stone.
    K.band((0,.366,0),(0,1,0),.060,.065,.025,blue_dark,segments=16,edge=blue_edge)
    K.bar((0,.437,0),(.053,.077,.075),blue_dark,bevel=.014,edge=blue_edge)
    for s in (-1,1):
        f=A.plane((s*.035,0,0),across=(0,0,1),up=(0,1,0),out=(s,0,0))
        A.panel(f,[(-.073,.423),(-.077,.485),(-.057,.553),(-.039,.552),(-.033,.505),(0,.49),
                   (.033,.505),(.039,.552),(.057,.553),(.077,.485),(.073,.423),(0,.391)],blue,'',
                top=.020,thick=.032,b=.006,mat='steel')
        # Half octagonal guard cup curving down across the blade faces.
        A.panel(f,[(-.091,.385),(-.072,.416),(-.034,.435),(.034,.435),(.072,.416),(.091,.385),
                   (.062,.359),(.036,.386),(-.036,.386),(-.062,.359)],blue,'',top=.028,thick=.044,b=.007,mat='steel')
        diamond=[(-.028,.462),(0,.520),(.028,.462),(0,.409)]
        A.panel(f,diamond,blue_dark,'',top=.027,thick=.018,b=.004,mat='steel')
        vertices=[(s*.063,y,z) for z,y in diamond]+[(s*.083,.462,0),(s*.049,.462,0)]
        K.R.closed_solid(vertices,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],
                         ['#d8a14e','#f9d294','#d09130','#a85c24']*2,'gold','none',False)
    for wing in (-1,1):
        K.rod((0,.526,wing*.052),(0,.557,wing*.052),.017,.014,gold,mat='gold',segments=10)
        # Long double scallop arcs extend from the central hub to the feathered tips.
        for j in (0,1):
            points=[]
            for i in range(17):
                t=i/16
                points.append((0,.447+.042*math.sin(math.pi*t)-j*.045,wing*(.05+.15*t)))
            K.sweep(points,[.035-.011*i/16 for i in range(17)],
                    blue_dark,mat='steel',segments=10,hint=(1,0,0),squash=.85)
            for s in (-1,1):
                K.sweep([(s*(.032-.010*i/16),y+.011,z) for i,(_,y,z) in enumerate(points)],
                        .004,blue_edge,mat='steel',segments=6)
        # Three feathers share a thick root, taper to sharply flared ends.
        for j in range(3):
            root_z=.179+j*.004
            end_z=.230+j*.032
            end_y=.554-j*.037
            rows=[]
            for i in range(7):
                t=i/6
                z=root_z+(end_z-root_z)*t**1.72
                y=.419+(end_y-.419)*t
                width=.010+.019*t
                depth=.029-.011*t
                dz=(end_z-root_z)*1.72*max(.01,t)**.72; dy=end_y-.419
                length=math.hypot(dz,dy)
                rows.append([(depth*math.cos(k*math.tau/8),y-dz/length*width*math.sin(k*math.tau/8),
                              wing*(z+dy/length*width*math.sin(k*math.tau/8))) for k in range(8)])
            K.solid(rows,[blue_edge,blue,blue,blue_dark,blue_edge,blue,blue,blue_dark])
        K.solid([hex_ring(.427,wing*.185,.019,.022),hex_ring(.391,wing*.204,.019,.016)],[blue,blue_dark]*4,
                tip=(0,.367,wing*.213))
    part('Sculpted cobalt winged crossguard and gold diamond')

