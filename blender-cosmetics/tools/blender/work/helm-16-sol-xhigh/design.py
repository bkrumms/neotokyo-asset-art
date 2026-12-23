"""Color Bar CRT. The source places wavy bright channels in a dark wine bezel.

Reference front is about 398 by 492 px, with a 267 by 313 px domed screen.
The profile keeps the screen forward of the slab-sided exposed ear mount.
The rear is dark with a stepped red frame return and layered graphite vents.
Use the source's coral channel in addition to the sheet's yellow and cyan.
Y / half-width / forward Z / rear Z matched sections:
    .019 / .216 / .283 / -.183   red supports and short chin housing
    .272 / .278 / .329 / -.259   curved color display and side plates
    .494 / .222 / .262 / -.207   upper gasket and forehead modules
"""
import math

COVERS='head'
ALLOY='CRT graphite armor'
ENAMEL='CRT wine enclosure'
OPTIC='CRT glazed color display'
TILE='CRT sensor lenses'
INK='#1a2026'
GUN='#3e464d'
STEEL='#83888d'
WINE='#79404d'
EDGE='#ac6975'


def view(u,v,d=0):
    x=.216*u*(1-.145*abs(v)**8)
    y=.296+.216*v*(1-.105*abs(u)**7)
    z=.325-.096*abs(u)**2.1-.053*abs(v)**2.6+d
    return (x,y,z)


def screen(K,shell,part):
    colors=('#208b78','#d3bf26','#35bfbc','#ba6577','#41c6b1','#a8bd39','#279878')
    limits=(-1,-.76,-.44,-.13,.15,.45,.74,1)
    rows=[]
    ny=35
    columns=4
    for j in range(ny+1):
        v=2*j/ny-1
        bend=.073*math.sin(v*math.pi*1.65+.29)+.031*math.sin(v*math.pi*.65)
        boundaries=[u+bend*(1-u*u) for u in limits]
        uline=[]
        for a,b in zip(boundaries,boundaries[1:]):
            uline.extend(a+(b-a)*i/columns for i in range(columns))
        rows.append([view(u,v,.013) for u in uline+[1]])
    vertices=[K.V(p) for row in rows for p in row]
    width=len(rows[0])
    n=len(vertices)
    vertices+= [p+K.V((0,0,-.020)) for p in vertices]
    faces=[]
    palette=[]
    for j in range(ny):
        for i in range(width-1):
            a=j*width+i
            group=(a,a+1,a+width+1,a+width)
            faces.extend((group,[k+n for k in group[::-1]]))
            base=colors[i//columns]
            if j%3==0:
                base=K.lighten(base,-.035)
            palette.extend((base,INK))
    rim=list(range(width))+[j*width-1 for j in range(2,ny+2)]+[
        ny*width+i for i in range(width-2,-1,-1)]+[j*width for j in range(ny-1,0,-1)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        faces.append((a,b,b+n,a+n))
        palette.append(INK)
    K.R.closed_solid(vertices,faces,palette,OPTIC,'',True)
    part('Convex wavy-band CRT and scan lines')


def bezel(K,shell,part):
    def contour(sx,sy,y0,d):
        out=[]
        steps=32
        coords=[(2*i/steps-1,-1) for i in range(steps)]+[
            (1,2*i/steps-1) for i in range(steps)]+[
            (1-2*i/steps,1) for i in range(steps)]+[
            (-1,1-2*i/steps) for i in range(steps)]
        for u,v in coords:
            x,y,z=view(u,v,d)
            out.append((x*sx,.296+sy*(y-.296)+y0,z))
        return out
    lofts=(
        (1.20,1.147,-.008,-.053,INK),(1.20,1.147,-.008,-.010,WINE),
        (1.167,1.115,-.004,.014,EDGE),(1.090,1.059,-.002,.020,WINE),
        (1.034,1.032,0,.020,INK),(1.009,1.009,0,.016,'#485350'),
        (.985,.985,0,.003,INK),(1.015,1.015,0,-.042,INK),
    )
    v=[]
    f=[]
    c=[]
    for sx,sy,y,d,_ in lofts:
        points=contour(sx,sy,y,d)
        n=len(points)
        v.extend(K.V(p) for p in points)
    for i,(_,_,_,_,color) in enumerate(lofts):
        j=(i+1)%len(lofts)
        for k in range(n):
            p=(k+1)%n
            f.append((i*n+k,i*n+p,j*n+p,j*n+k))
            c.append(color)
    K.R.closed_solid(v,f,c,ENAMEL,'',True)
    part('Machined wine-colored frame and deep graphite gasket')


def hull(K,A,shell,part):
    sections=(
        (-.025,.105,.137,.031),(.013,.169,.190,.012),(.064,.219,.226,.003),
        (.139,.251,.244,-.004),(.258,.263,.252,-.008),(.369,.249,.247,-.014),
        (.459,.219,.224,-.021),(.524,.157,.176,-.031),(.566,.081,.091,-.042),
        (.579,.021,.025,-.045),
    )
    A.loft([(y,x,z,0,c) for y,x,z,c in sections],GUN,'',mat=ALLOY,p=.77,n=36)
    def section(y):
        for u,v in zip(sections,sections[1:]):
            if y<=v[0]:
                t=(y-u[0])/(v[0]-u[0])
                return tuple(a+(b-a)*t for a,b in zip(u[1:],v[1:]))
        return sections[-1][1:]
    def cross(q):
        return max(0,1-abs(q)**(2/.77))**(.77/2)
    for s in (-1,1):
        def f(z,y,d):
            width,depth,center=section(y)
            return (s*(width*cross((z-center)/depth)+d),y,z)
        lines=(
            ((.103,.397),(.062,.437),(-.041,.481),(-.140,.465),(-.174,.398),(-.163,.371)),
            ((.103,.164),(.040,.121),(-.061,.123),(-.154,.164),(-.185,.219),(-.173,.288)),
        )
        for stroke in lines:
            route=[(z+(zz-z)*t/5,y+(yy-y)*t/5) for (z,y),(zz,yy) in zip(stroke,stroke[1:]) for t in range(5)]
            K.sweep([f(z,y,.0025) for z,y in route+[stroke[-1]]],.0022,INK,mat=ALLOY,segments=6)
        ear=((.098,.345),(.060,.389),(-.030,.387),(-.107,.337),(-.122,.260),
             (-.090,.189),(-.017,.165),(.047,.187),(.102,.245))
        A.panel(f,ear,INK,'',top=.008,thick=.044,b=.006,mat=ALLOY,edge=GUN)
        A.panel(f,A.shrink(ear,.873),STEEL,'',top=.027,thick=.024,b=.006,mat=ALLOY,edge='#a0a6aa')
        A.panel(f,A.shrink(ear,.65),'#717982','',top=.031,thick=.013,b=.003,mat=ALLOY,edge=STEEL)
        for z,y in ((.045,.343),(-.071,.274),(.029,.209)):
            A.panel(f,A.rect(z,y,.012,.012),INK,'',top=.036,thick=.006,b=.003,mat=ALLOY)
        brace=((.091,.190),(.143,.175),(.226,.126),(.221,.072),(.151,.040),
               (.059,.061),(-.027,.100),(-.013,.139))
        A.panel(f,brace,WINE,'',top=.026,thick=.047,b=.007,mat=ENAMEL,edge=EDGE)
        for z,y in ((.120,.425),(-.143,.405),(-.158,.302)):
            K.rod(f(z,y,-.002),f(z,y,.006),.010,.008,'#89887f',mat=ALLOY,segments=10,bevel=.0018)
            K.sweep([f(z-.004,y,.008),f(z+.004,y,.008)],.0016,INK,mat=ALLOY,segments=5)
    part('Graphite housing, stepped ear plates and wine lower rails')

    def back(x,y,d):
        width,depth,center=section(y)
        return (x,y,center-depth*cross(x/width)-d)
    for scale,offset,color in ((1,.010,INK),(.89,.018,'#525b65')):
        spine=[(.146,.064),(.173,.082),(.228,.081),(.278,.077),(.336,.075),
               (.388,.074),(.439,.071),(.469,.060),(.492,.045)]
        shell([[back(width*u*scale,.319+(y-.319)*scale,offset) for u in [i/6 for i in range(-6,7)]]
               for y,width in spine],color,(0,0,.017),mat=ALLOY)
    for s in (-1,1):
        track=[(s*x,y) for x,y in ((.165,.146),(.165,.211),(.131,.256),(.112,.280),
                                   (.107,.357),(.101,.435),(.089,.493),(.074,.518))]
        route=[(x+(xx-x)*t/5,y+(yy-y)*t/5) for (x,y),(xx,yy) in zip(track,track[1:]) for t in range(5)]
        K.sweep([back(x,y,.0038) for x,y in route+[track[-1]]],.0032,INK,mat=ALLOY,segments=6)
        for x,y in ((s*.107,.185),(s*.154,.408),(s*.119,.477)):
            K.rod(back(x,y,.002),back(x,y,.009),.010,.009,'#85857b',mat=ALLOY,segments=11,bevel=.0019)
            K.sweep([back(x-.004,y-.003,.011),back(x+.004,y+.003,.011)],.0016,INK,mat=ALLOY,segments=5)
    for y in (.169,.190,.210):
        A.panel(back,A.rect(0,y,.094,.010),INK,'',top=.026,thick=.009,b=.002,mat=ALLOY,edge=GUN)
    rail=[-1+i/12 for i in range(25)]
    shell([[back(u*(.172+.020*t),.076+.072*t+.011*u*u-.006*abs(u),.013+.010*math.sin(math.pi*t))
            for u in rail] for t in (0,.18,.44,.72,1)],WINE,(0,0,.020),mat=ENAMEL)
    part('Rear panel spine and framed exhaust banks')


def sensors(K,A,part):
    for i,color in enumerate(('#93a94c','#389a9e','#91ac50','#a95265')):
        x=-.111+i*.074
        y=.550-.014*abs(x/.111)
        f=A.plane((x,y,.162),(1,0,0),(0,.965,-.26),(0,.26,.965))
        block=[(-.038,-.039),(.038,-.039),(.036,.037),(.025,.048),
               (-.025,.048),(-.036,.033)]
        A.panel(f,block,INK,'',top=.024,thick=.049,b=.006,mat=ALLOY,edge=GUN)
        A.panel(f,A.shrink(block,.91),color,'',top=.033,thick=.027,b=.006,mat=ENAMEL)
        K.rod(f(0,.008,.032),f(0,.008,.044),.016,.014,INK,mat=ALLOY,segments=15,bevel=.002)
        K.rod(f(0,.008,.043),f(0,.008,.046),.009,.007,'#4da7aa',mat=TILE,segments=13,bevel=.001)
    part('Color-coded raised sensor blocks')


def model(K,A,shell,part,w):
    K.R.MATERIALS[ALLOY]=(.34,.48,None,0)
    K.R.MATERIALS[ENAMEL]=(.39,.38,None,0)
    K.R.MATERIALS[OPTIC]=(.119,.27,'#61be9f',.21)
    K.R.MATERIALS[TILE]=(.15,.25,'#55a4b2',.29)
    hull(K,A,shell,part)
    screen(K,shell,part)
    bezel(K,shell,part)
    sensors(K,A,part)
