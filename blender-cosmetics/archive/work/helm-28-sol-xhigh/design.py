"""Orchid Cyber Cap. Use the source's orchid optics, navy crown and green bang.

The source is 91 by 76 px, with a short purple eye opening and a single
green forelock on one side. The sheet's front spans about 271 by 309 px and
extends the lens over an added jaw enclosure. The game build keeps the lower
face open. The rear is a molded slate band with two tapered cyan receivers.
Matched Y / half-width / forward / rear:
    .172 / .252 / .206 / -.241   drop on ear couplings and fitted liner
    .305 / .286 / .301 / -.266   glass surrounded by frame and one green lock
    .452 / .213 / .207 / -.219   curved segmented navy crown
"""
import math

COVERS='hair'
ENAMEL='Orchid navy shell'
METAL='Orchid anodized receiver'
LENS='Orchid glass'
FIBER='Orchid green forelock'
NAVY='#283650'
MID='#354660'
PALE='#4b5f76'
INK='#191d29'
GUN='#303c50'
BLUE='#3e7897'
TINT='#b46aa5'
COPPER='#8e5048'


def dome(a,t,d=0):
    end=1.285+.235*abs(math.sin(a))+.27*max(0,-math.cos(a))
    phi=end*t
    return ((.251+d)*math.sin(a)*math.sin(phi),
            .290+(.267+d)*math.cos(phi),
            -.017+(.263+d)*math.cos(a)*math.sin(phi))


def front(x,y,d=0):
    return (x,y,.272-.114*(x/.238)**2-.007*((y-.285)/.086)**2+d)


def crown(K,A,shell,part):
    arcs=[-math.pi+i*math.tau/72 for i in range(73)]
    shell([[dome(a,t/23) for a in arcs] for t in range(23,0,-1)],NAVY,
          lambda p:(-.05*p[0],-.047*(p[1]-.29),-.051*(p[2]+.017)),mat=ENAMEL)
    K.ball((0,.555,-.017),(.024,.007,.025),NAVY,mat=ENAMEL,segments=14,rings=7)
    for s in (-1,1):
        outer=[dome(s*(.56+.057*t),t,.0007) for t in (.17,.25,.38,.50,.61,.72,.80,.89,.97,1)]
        inner=[dome(s*(math.pi-.48-.071*t),t,.001) for t in (.22,.31,.43,.58,.70,.82,.93,1)]
        for track in (outer,inner):
            K.sweep(track,.0021,INK,mat=METAL,segments=6)
        seam=((.843,.79),(1.036,.72),(1.34,.71),(1.61,.785),(1.78,.848),
              (2.13,.851),(2.40,.78))
        K.sweep([dome(s*a,t,.001) for a,t in seam],.0024,INK,mat=METAL,segments=7)
        upper=[[dome(s*(a+.08*t),t,.007-.004*abs(a-.98)/.37)
                for a in (.64,.72,.83,.96,1.10,1.23,1.33)]
               for t in (.27,.33,.42,.50,.61,.70)]
        shell(upper,MID,lambda p:(-.03*p[0],-.027*(p[1]-.29),-.031*(p[2]+.017)),mat=ENAMEL)
    # The curved central track is broad at the crown and narrow at the brow.
    arcs2=[-.47+i*.94/28 for i in range(29)]
    rows=[[dome(a*(1.44-.50*t),t,d-.003*abs(a/.47)**4) for a in arcs2]
          for t,d in ((.11,.001),(.17,.009),(.32,.015),(.48,.016),(.61,.013),(.74,.005),(.79,.001))]
    shell(rows,MID,lambda p:(-.033*p[0],-.038*(p[1]-.29),-.036*(p[2]+.017)),mat=ENAMEL)
    brow=[dome(a,1.005,.004) for a in [-1.22+i*2.44/58 for i in range(59)]]
    K.sweep(brow,.0073,INK,mat=METAL,segments=8)
    part('Navy segmented crown and dark brow return')


def optics(K,shell,part):
    def grid(scale,d,ny,nx):
        rows=[]
        for j in range(ny+1):
            v=j/ny
            row=[]
            for i in range(nx+1):
                u=2*i/nx-1
                hi=.341+.026*min(1,max(0,(abs(u)-.30)/.59))-.005*abs(u)**8
                lo=.207+.028*abs(u)**1.7+.018*abs(u)**7
                x=.221*u*(1-.12*v**5-.05*(1-v)**7)
                depth=d+.004*math.sin(math.pi*v)
                row.append(front(x*scale,.297+(hi*(1-v)+lo*v-.297)*scale,depth))
            rows.append(row)
        return rows
    shell(grid(1.121,.002,10,24),INK,(0,0,-.037),mat=METAL)
    g=grid(1,.021,9,18)
    shell(g,TINT,(0,0,-.018),mat=LENS,smooth=False)
    border=g[0]+[row[-1] for row in g[1:]]+g[-1][-2::-1]+[row[0] for row in g[-2:0:-1]]
    K.sweep(border+border[:1],.0043,'#69486d',mat=METAL,segments=7)
    part('Faceted orchid eye shield, open under the nose')


def mounts(K,A,shell,part):
    for s in (-1,1):
        f=lambda z,y,d:(s*(.246-.057*(z/.244)**2+d),y,z)
        pod=((.162,.199),(.133,.250),(.103,.294),(.081,.345),(.035,.374),(-.048,.372),
             (-.122,.320),(-.128,.255),(-.088,.192),(-.023,.166),(.043,.147),(.098,.150))
        A.panel(f,pod,INK,'',top=.011,thick=.045,b=.006,mat=METAL,edge=GUN)
        blue=((.140,.196),(.112,.242),(.088,.279),(.067,.333),(.021,.353),(-.046,.347),
              (-.105,.303),(-.108,.259),(-.074,.210),(-.012,.187),(.041,.166),(.088,.173))
        A.panel(f,blue,BLUE,'',top=.027,thick=.034,b=.006,mat=METAL,edge='#7ba2b0')
        inner=((.065,.249),(.055,.290),(.040,.321),(.011,.331),(-.043,.321),
               (-.082,.287),(-.085,.248),(-.059,.222),(-.013,.216),(.030,.223))
        A.panel(f,inner,GUN,'',top=.035,thick=.014,b=.004,mat=METAL,edge='#6aa0b1')
        rail=((.051,.248),(.038,.288),(.020,.310),(-.014,.311),(-.065,.282),
              (-.067,.256),(-.044,.229))
        K.sweep([f(z,y,.039) for z,y in rail],.0034,'#94e5ee',mat='glow_blue',segments=7)
        latch=((.158,.270),(.139,.313),(.119,.333),(.096,.311),(.104,.274),(.131,.243))
        A.panel(f,latch,COPPER,'',top=.017,thick=.027,b=.004,mat=METAL,edge='#ab6a5f')

    angles=[math.radians(100+i*160/48) for i in range(49)]
    for y,h in ((.210,.053),(.268,.052)):
        shell([[((.234+d)*math.sin(a),y+v-.011*math.cos(a),
                  -.019+(.255+d)*math.cos(a)) for a in angles]
               for v,d in ((-h/2,0),(-h*.35,.009),(h*.36,.010),(h/2,.001))],GUN,
              lambda p:(-.053*p[0],0,-.055*(p[2]+.019)),mat=METAL)
    p=A.plane((0,.245,-.273),(1,0,0),(0,1,0),(0,0,-1))
    pad=[(-.061,-.024),(-.041,-.039),(.041,-.039),(.061,-.022),
         (.067,.024),(.037,.035),(-.037,.035),(-.067,.024)]
    A.panel(p,pad,INK,'',top=.015,thick=.021,b=.005,mat=METAL,edge=GUN)
    for y in (-.016,.003,.022):
        A.panel(p,A.rect(0,y,.070,.010),GUN,'',top=.018,thick=.010,b=.002,mat=METAL)
    part('Blue receiver plates with cyan inlays and rear closure')


def bang(K,part):
    prof=((-1,0),(-.77,.45),(-.44,.81),(-.105,1),(.19,.92),(.46,.71),
          (.75,.42),(1,0),(.52,-.45),(0,-.53),(-.64,-.31))
    samples=(
        (.142,.404,.173,.024,.022),(.175,.404,.181,.051,.027),(.208,.389,.178,.054,.029),
        (.234,.352,.177,.051,.030),(.245,.310,.183,.043,.029),
        (.243,.258,.191,.032,.024),(.236,.209,.197,.024,.021),
        (.216,.165,.207,.016,.014),(.196,.124,.218,.008,.006),(.184,.102,.226,.001,.001),
    )
    vertices=[]
    for i,(x,y,z,w,h) in enumerate(samples):
        a=K.V(samples[max(0,i-1)][:3])
        b=K.V(samples[min(len(samples)-1,i+1)][:3])
        tangent=(b-a).normalized()
        normal=K.V((.62,.02,.78))
        across=tangent.cross(normal).normalized()
        normal=across.cross(tangent).normalized()
        p=K.V((x,y,z))
        vertices.append([p+w*u*across+h*v*normal for u,v in prof])
    K.solid(vertices,['#375042','#516b53','#688268','#536c53','#5c785e',
                      '#456047','#3d5844','#304839','#293b33','#293b33','#334a39'],
            mat=FIBER,smooth=True)
    for i in (2,5):
        K.sweep([row[i] for row in vertices[1:-1]],[.0012,.0015,.0015,.0015,.0012,.0009,.0004,.0002],
                '#627a61',mat=FIBER,segments=6)
    part('Side-swept green forelock')


def model(K,A,shell,part,w):
    K.R.MATERIALS[ENAMEL]=(.31,.46,None,0)
    K.R.MATERIALS[METAL]=(.34,.47,None,0)
    K.R.MATERIALS[LENS]=(.123,.36,'#bb72b4',.037)
    K.R.MATERIALS[FIBER]=(.49,.08,None,0)
    crown(K,A,shell,part)
    optics(K,shell,part)
    mounts(K,A,shell,part)
    bang(K,part)
