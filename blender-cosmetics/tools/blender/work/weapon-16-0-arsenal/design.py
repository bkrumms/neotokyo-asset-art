# Light Saber - original icon calls for a long luminous green blade (73% of
# the total), graphite blue-gray machined emitter, short grip and angled cap.
# The generated shape study extends the handle incorrectly. Use its profile
# to derive the paired emitter jaws, carved channels and octagonal housing.
# Target span 1.49; Y 1.31 tip, -.18 pommel; blade starts .22.
# Blade section half-width .049, half-depth .027; palm .040/.037 at origin.
import math

COVERS = None

def model(K, A, shell, part, w):
    dark='#293744'
    metal='#526779'
    edge='#889dad'
    black='#1b2933'
    green='#24ac4c'
    axis=(0,1,0)

    # Continuous octagonal grip, fitted collars and inset power status window.
    K.rod((0,-.155,0),(0,.24,0),.030,.030,black,segments=12)
    for y,r1,r2,L,col in [(-.114,.039,.040,.053,metal),(-.072,.041,.041,.027,dark),
                          (-.009,.039,.039,.100,dark),(.055,.042,.042,.019,metal),
                          (.091,.040,.040,.053,metal),(.124,.044,.044,.020,dark),
                          (.150,.044,.046,.031,metal)]:
        K.band((0,y,0),axis,r1,r2,L,col,segments=8,edge=edge,bevel=.003)
    # Angled pommel uses a series of offset octagonal sections.
    K.solid([[(r*math.cos(k*math.tau/8),y,z+r*math.sin(k*math.tau/8)) for k in range(8)]
             for y,z,r in [(-.129,0,.040),(-.151,-.009,.044),(-.168,-.025,.033)]],
            [metal,edge,dark,metal]*2,tip=(0,-.18,-.039))
    for s in (-1,1):
        f=A.plane((0,0,0),across=(0,0,1),up=(0,1,0),out=(s,0,0))
        poly=[(-.032,-.057),(-.024,-.066),(.024,-.066),(.032,-.057),
              (.032,.033),(.024,.044),(-.024,.044),(-.032,.033)]
        A.panel(f,poly,metal,'',top=.042,thick=.014,b=.004,mat='steel')
        A.panel(f,A.shrink(poly,.81),black,'',top=.044,thick=.007,b=.002,mat='steel')
        for y in (-.040,-.020,.000,.020):
            K.bar((s*.045,y,0),(.003,.003,.024),dark,bevel=.0015,edge=metal)
        poly=[(-.019,.069),(.019,.069),(.027,.080),(.027,.107),
              (.019,.118),(-.019,.118),(-.027,.107),(-.027,.080)]
        A.panel(f,poly,metal,'',top=.045,thick=.014,b=.003,mat='steel')
        A.panel(f,A.shrink(poly,.76),black,'',top=.047,thick=.007,b=.002,mat='steel')
        A.panel(f,[(-.009,.079),(.009,.079),(.014,.085),(.014,.102),
                   (.009,.108),(-.009,.108),(-.014,.102),(-.014,.085)],
                green,'',top=.048,thick=.005,b=.0015,mat='glow_green')
    part('Graphite machined grip, angled pommel and inset charge indicator')

    # Deep octagonal receiver and independent split retaining jaws.
    def ring(y,x,z):
        return [(x*math.cos((k+.5)*math.tau/8),y,z*math.sin((k+.5)*math.tau/8)) for k in range(8)]
    K.solid([ring(y,x,z) for y,x,z in [(.146,.043,.048),(.160,.054,.065),(.187,.060,.071),
                                       (.207,.052,.062),(.225,.048,.056)]],
            [metal,edge,dark,metal]*2)
    for wing in (-1,1):
        poly=[(.026,.164),(.060,.161),(.073,.182),(.064,.214),(.057,.277),
              (.039,.263),(.026,.234)]
        K.extrude([(0,y,wing*z) for z,y in poly],.042,dark,mat='steel',bevel=.28,rim=edge)
        for s in (-1,1):
            f=A.plane((0,0,0),across=(0,0,wing),up=(0,1,0),out=(s,0,0))
            A.panel(f,[(.035,.173),(.056,.172),(.064,.185),(.055,.215),(.047,.258),(.038,.239),(.034,.205)],
                    metal,'',top=.046,thick=.014,b=.003,mat='steel')
            K.sweep([(s*.046,y,wing*z) for z,y in [(.056,.180),(.041,.206),(.041,.234)]],
                    .0018,edge,segments=5)
    part('Deep blue-gray faceted emitter and split jaws')

    # Bright longitudinal core sits against lower-reflectance green faceted
    # edge, with reduced profile thickness. Tip conforming lens remains joined.
    def field(y,r,d):
        return [(0,y,-r),(.56*d,y,-.83*r),(d,y,-.35*r),(d,y,.35*r),
               (.56*d,y,.83*r),(0,y,r),(-.56*d,y,.83*r),(-d,y,.35*r),
               (-d,y,-.35*r),(-.56*d,y,-.83*r)]
    K.solid([field(y,r,d) for y,r,d in [(.210,.037,.025),(.257,.052,.027),(1.253,.052,.027)]],
            ['#13923f','#42bc5a','#72db80','#42bc5a','#13923f']*2,mat='armor',tip=(0,1.31,0))
    for s in (-1,1):
        def lens(z,y,d): return (s*d*min(1,(1.31-y)/.057),y,z)
        A.panel(lens,[(-.019,.22),(.019,.22),(.020,1.248),(0,1.298),(-.020,1.248)],
                green,'',top=.029,thick=.009,b=.003,mat='glow_green')
    part('Long green faceted energy blade with inset luminous core')
