"""No. 69 Racing Visor. Preserve the orange number, ochre crown and blue optics.

The sheet's face-on cap spans roughly 314 px and the profile cap spans 399 px.
It adds a closed fabric jaw around several views. The game icon keeps a gap
between its blue eye cover and lower comms boom. Match the open face, flush
color segments and rear strap. The main widths follow the front and profile.
Y / half-width / Z front / Z rear:
    .192 / .247 / .198 / -.224   exposed jaw and temple mounts
    .327 / .260 / .337 / -.272   visor, bill and racing number
    .483 / .197 / .169 / -.218   tapered upper armor sections
"""
import math

COVERS='hair'
PAINT='Racing ochre and orange enamel'
ALLOY='Racing anodized alloy'
OPTIC='Racing blue optical shield'
TAN='#bd965c'
ORANGE='#ad583c'
RIM='#c17652'
INK='#20242d'
GUN='#35404c'
BLUE='#4f8298'
STEEL='#7c9ca9'
CREAM='#e6b486'


def top(a,t,d=0):
    phi=(1.27+.27*abs(math.sin(a))+.26*max(0,-math.cos(a)))*t
    return ((.257+d)*math.sin(a)*math.sin(phi),
            .291+(.270+d)*math.cos(phi),
            -.026+(.270+d)*math.cos(a)*math.sin(phi))


def eye(x,y,d=0):
    return (x,y,.275-.114*(x/.247)**2-.007*((y-.282)/.076)**2+d)


def crown(K,A,shell,part):
    arc=[-math.pi+i*math.tau/68 for i in range(69)]
    shell([[top(a,j/21) for a in arc] for j in range(21,0,-1)],TAN,
          lambda p:(-.05*p[0],-.05*(p[1]-.291),-.05*(p[2]+.026)),mat=PAINT)
    K.ball((0,.557,-.026),(.022,.011,.026),TAN,mat=PAINT,segments=14,rings=8)
    for a in (-2.55,-1.90,-1.20,-.57,-.21,.21,.57,1.20,1.90,2.55):
        points=[top(a+.115*(t-.5),t,.0014) for t in (.26,.37,.48,.61,.72,.82,.93,1)]
        K.sweep(points,.0021,'#665638',mat=ALLOY,segments=6)
    for center in (-1.41,-.47,.47,1.41,2.51):
        arc2=[center-.31+i*.62/20 for i in range(21)]
        shell([[top(a,t,.005+(1-abs(a-center)/.31)*.007) for a in arc2]
               for t in (.56,.63,.73,.83,.94,.99)], '#c39c64',
              lambda p:(-.034*p[0],-.026*(p[1]-.291),-.034*(p[2]+.026)),mat=PAINT)
    part('Segmented ochre crown shell')

    # The orange raised casing follows the full lower edge and closes around the back.
    lower=[]
    for t,d in ((.81,.001),(.845,.012),(.990,.018),(1.041,.014),(1.065,.004)):
        lower.append([top(a,t+.035*math.cos(a*3),d) for a in arc])
    shell(lower,ORANGE,lambda p:(-.066*p[0],0,-.059*(p[2]+.026)),mat=PAINT)
    K.sweep(lower[-1],.0045,GUN,mat=ALLOY,segments=7)
    rows=[]
    for j in range(9):
        t=j/8
        row=[]
        for i in range(39):
            u=2*i/38-1
            x,y,z=top(u*1.17,.960-.125*abs(u)**1.5,.011)
            row.append((x+u*.023*math.sin(math.pi*t),y+.008-.019*t+.006*u*u*t,
                        z+(.112-.082*abs(u)**3.5)*t))
        rows.append(row)
    shell(rows,RIM,(0,-.024,-.004),mat=PAINT)
    K.sweep(rows[-1],.0053,'#bd724e',mat=PAINT,segments=7)
    part('Orange fairing and curved racing bill')

    def racing_mark(x,y,d):
        y+=.045
        z=-.026+math.sqrt((.286+d)**2-(x/.953)**2-(y-.291)**2)
        return (x,y,z)
    panel=[(-.100,.353),(-.090,.411),(-.067,.429),(.066,.431),(.092,.406),
           (.100,.355),(.077,.343),(-.077,.343)]
    A.panel(racing_mark,panel,ORANGE,'',top=.003,thick=.014,b=.003,mat=PAINT,edge=RIM)
    for flip,cx in ((1,-.030),(-1,.030)):
        cy=.387
        ring=[(.019*math.cos(a),.017*math.sin(a)) for a in [j*math.tau/19 for j in range(20)]]
        K.sweep([racing_mark(cx+flip*(x+.24*y),cy-.013*flip+y,.006) for x,y in ring],
                .0055,CREAM,mat=PAINT,segments=6)
        kink=[(-.017,-.014),(-.018,.007),(-.011,.027),(.008,.039)]
        K.sweep([racing_mark(cx+flip*(x+.24*y),cy+flip*y,.0068) for x,y in kink],
                .0057,CREAM,mat=PAINT,segments=6)
    part('Inset number 69 race panel')


def shield(K,A,shell,part):
    def grid(scale,d,ny,nx):
        rows=[]
        for j in range(ny+1):
            v=j/ny
            row=[]
            for i in range(nx+1):
                u=2*i/nx-1
                x=.221*u*(1-.11*v**4-.05*(1-v)**8)
                hi=.347-.023*abs(u)**4
                lo=.211+.017*abs(u)**6+.023*max(0,1-abs(u)*3)**2
                row.append(eye(x*scale,.290+(hi*(1-v)+lo*v-.290)*scale,
                               d+.007*math.sin(math.pi*v)))
            rows.append(row)
        return rows
    shell(grid(1.109,.006,10,28),INK,(0,0,-.035),mat=ALLOY)
    g=grid(1,.023,14,38)
    shell(g,'#72b7d3',(0,0,-.015),mat=OPTIC)
    rim=g[0]+[row[-1] for row in g[1:]]+g[-1][-2::-1]+[row[0] for row in g[-2:0:-1]]
    K.sweep(rim+rim[:1],.0041,STEEL,mat=ALLOY,segments=7)
    for s in (-1,1):
        f=lambda z,y,d:(s*(.244-.060*(z/.259)**2+d),y,z)
        guard=((.152,.343),(.093,.381),(.020,.371),(-.066,.333),(-.127,.282),
               (-.145,.222),(-.077,.176),(-.024,.163),(.039,.184),(.092,.225),(.157,.283))
        A.panel(f,guard,INK,'',top=.010,thick=.049,b=.005,mat=ALLOY,edge=GUN)
        panel=((.139,.323),(.084,.353),(.020,.341),(-.061,.310),(-.091,.254),
               (-.094,.210),(-.045,.181),(.023,.201),(.078,.240),(.139,.276))
        A.panel(f,panel,BLUE,'',top=.025,thick=.029,b=.006,mat=ALLOY,edge=STEEL)
        latch=((.111,.317),(.067,.335),(.038,.322),(.052,.300),(.084,.287),(.114,.297))
        A.panel(f,latch,'#567a8b','',top=.028,thick=.016,b=.003,mat=ALLOY,edge=STEEL)
    part('Fitted blue shield and temple couplings')


def rear(K,A,shell,part):
    arc=[math.radians(86+i*188/49) for i in range(50)]
    for y,h in ((.212,.047),(.265,.052)):
        rows=[[((.237+d)*math.sin(a),y+off-.016*math.cos(a),
                -.020+(.249+d)*math.cos(a)) for a in arc]
              for off,d in ((-h/2,0),(-h*.37,.011),(h*.38,.013),(h/2,0))]
        shell(rows,GUN,lambda p:(-.050*p[0],0,-.048*(p[2]+.02)),mat=ALLOY)
    f=A.plane((0,.242,-.269),(1,0,0),(0,1,0),(0,0,-1))
    A.panel(f,A.rect(0,0,.105,.074),INK,'',top=.015,thick=.024,b=.006,mat=ALLOY,edge=GUN)
    for y in (-.021,0,.021):
        A.panel(f,A.rect(0,y,.075,.010),GUN,'',top=.016,thick=.007,b=.002,mat=ALLOY,edge=STEEL)
    part('Worn rear bands and locking gate')

    q=[(-.231,.240,.091),(-.229,.194,.102),(-.215,.151,.128),
       (-.185,.106,.170),(-.148,.078,.215),(-.106,.069,.255),(-.073,.074,.283)]
    K.sweep(q,[(.024,.028),(.021,.025),(.020,.024),(.018,.021),
               (.014,.017),(.013,.019),(.013,.016)],GUN,mat=ALLOY,segments=10,hint=(0,1,0))
    for a,b in zip(q[:3],q[1:4]):
        a,b=map(K.V,(a,b))
        K.rod(a.lerp(b,.17),a.lerp(b,.81),.029,.025,BLUE,mat=ALLOY,segments=10,
              bevel=.0023,edge=STEEL)
    K.rod((-.100,.069,.272),(-.053,.074,.286),.022,.019,INK,mat=ALLOY,
          segments=12,bevel=.005,edge=GUN)
    part('Articulated open-jaw communications boom')


def model(K,A,shell,part,w):
    K.R.MATERIALS[PAINT]=(.44,.32,None,0)
    K.R.MATERIALS[ALLOY]=(.34,.46,None,0)
    K.R.MATERIALS[OPTIC]=(.115,.32,'#86b5da',.050)
    crown(K,A,shell,part)
    shield(K,A,shell,part)
    rear(K,A,shell,part)
