"""Tide shinobi • width 194 / height 320, profile 125 / 320 before sleeves.
Map to broader Citizen joints. Half X, front and rear Z at shared landmarks
  1.69 neck     .115 .110 .114
  1.48 bust     .287 .237 .206
  1.30 ribs     .220 .202 .195
  1.02 hem      .210 .171 .157
Two jade breastplates on violet bias wraps, right iron feathers / left blue
lamellae, hooked vambraces. Rear matches the front with two scabbard saddles.
"""
from math import sin,cos,pi,tau
from mathutils import Vector as V
COVERS='torso'
T='torso'
ink='#121125'
violet='#321b4e'
jade='#146084'
deep='#103f54'
aqua='#459ec1'
navy='#192658'
azure='#224ba8'
iron='#382c4a'
silver='#ae9cbf'

def model(K,A,shell,part,w):
    A.loft([(.997,.216,.15,0,0),(1.11,.191,.144,0,0),(1.24,.199,.155,0,0),
            (1.39,.25,.168,0,0),(1.51,.286,.169,0,0),(1.572,.275,.147,0,0),
            (1.632,.169,.138,0,0),(1.65,.11,.114,0,0)],'#201433',T,'cloth')
    A.loft([(1.56,.162,.139,0,0),(1.64,.119,.121,0,0),(1.696,.109,.11,0,0)],
           '#0a0c18',T,'leather')
    for i in range(-1,6):
        for s in (-1,1):
            def wrap(u,v):
                y=.997+.074*(i+v)+(.121 if i>=0 else .104)*abs(cos(u))
                y=max(.997+.031*v,y)
                return ((.202+1.18*(y-1.122)**2)*s*sin(u),max(.997,y),.163*cos(u))
            strip=[[wrap(pi*j/14,v) for j in range(15)] for v in (0,.91)]
            shell(strip,violet if i%2 else '#291542',lambda p:(-.10*p.x,0,-.15*p.z),T,'leather')
            K.sweep(strip[1],.004,'#492b6e',T,'leather',6)
    part('Bias cut wrapped jacket and stand collar')
    for side in [1,-1]:
        def flat(x,y,d):
            return V((x,y,side*(d-(.90*x*x))))
        for s in (-1,1):
            def panel(out,c,z,h=.055,b=.004):
                A.panel(flat,[(s*x,y) for x,y in out],c,T,z,h,b)
            for i in range(3):
                y=1.277+.06*i
                u=.068+.025*i
                panel([(.005,y+.057),(u,y+.07),(u+.011,y+.002),(u*.61,y-.033),(.005,y-.011)],
                      deep if i==1 else '#105777',.195+.006*i)
            # Return the lower lip of each pressed plate towards the ribs.
            rows=[[(.014,1.437,.184),(.092,1.386,.18),(.119,1.386,.174),(.13,1.406,.171),(.163,1.406,.164),(.183,1.387,.156),(.227,1.394,.118),(.256,1.418,.058)],
                  [(.013,1.489,.238),(.102,1.446,.231),(.127,1.446,.228),(.142,1.446,.227),(.177,1.446,.22),(.189,1.446,.213),(.242,1.449,.168),(.28,1.47,.089)],
                  [(.012,1.545,.217),(.102,1.53,.224),(.127,1.53,.221),(.142,1.53,.219),(.177,1.53,.208),(.189,1.53,.202),(.242,1.53,.158),(.28,1.533,.068)],
                  [(.016,1.591,.169),(.099,1.595,.161),(.122,1.596,.159),(.14,1.596,.153),(.172,1.598,.14),(.189,1.6,.131),(.239,1.601,.107),(.263,1.585,.062)]]
            p=[[(x*s,y,z*side*(1 if side>0 else .925)) for x,y,z in row] for row in rows]
            for a,b,c in [(0,1,deep),(1,3,jade)]:
                shell(p[a:b+1],c,(0,0,-side*.077),T,'armor',False)
            K.sweep(p[1],.004,aqua,T,segments=6)
            K.sweep([row[0] for row in p],.005,deep,T,segments=6)
            # Stays curl under the pectoral notches.
            path=[(.067,1.006,.182),(.067,1.178,.18),(.168,1.302,.164),(.159,1.406,.179)]
            sections=[]
            for x,y,z in path:
                sections.append([(s*(x+u),y,side*(z+d)) for u,d in
                     [(-.022,-.095),(-.022,.003),(-.016,.009),(.016,.009),(.022,.003),(.022,-.105)]])
            K.solid(sections,[navy,azure,'#203d8c','#365bb9',navy,navy],T)
            panel([(.186,1.555),(.229,1.539),(.245,1.575),(.202,1.595)],azure,.218,.091)
            panel([(.184,1.593),(.237,1.566),(.248,1.61),(.198,1.628)],jade,.206,.103)
            K.sweep([(s*.043,1.591,side*.179),(s*.103,1.611,side*.133),
                     (s*.135,1.633,side*.069),(s*.133,1.648,0)],.02,deep,T,'armor',10)
            for c,z,r in [(navy,.19,.027),(azure,.201,.021)]:
                K.rod((s*.043,1.59,side*.132),(s*.043,1.59,side*z),r,r,c,T,segments=12)
        A.panel(flat,[(-.094,1),(.094,1),(.071,1.069),(-.071,1.069)],jade,T,.196,.066)
        A.panel(flat,[(-.017,1.487),(.017,1.487),(.034,1.424),(.01,1.352),(-.01,1.352),(-.034,1.424)],azure,T,.244,.08,.007)
        part(('Front' if side>0 else 'Back')+' cuirass and scaled abdomen')
    h=V((.195,1.614,-.253))
    d=V((.585,.811,0))
    def shaft(t):
        return h+t*d
    K.sweep([shaft(t) for t in [-.789,-.704,-.35,-.15,-.012]],[0.002,.021,.026,.027,.027],deep,T,'steel',10)
    K.sweep([shaft(t)+V((0,0,-r)) for t,r in [(-.754,.008),(-.69,.019),(-.13,.024)]],.004,aqua,T)
    for t in [-.171,-.599]:
        K.rod(shaft(t),shaft(t)+V((0,0,.163)),.03,.036,navy,T)
        K.band(shaft(t),d,.033,.032,.033,iron,T)
    K.band(h,d,.052,.045,.017,iron,T)
    K.sweep([shaft(-.029),shaft(.17),shaft(.178)],[.019,.015,.014],ink,T,'leather',10)
    for t in [.04,.075,.11,.145]:
        K.band(shaft(t),d,.019,.019,.008,'#b6904a',T,'steel',8,.001)
    part('Twin saddle sheath and bound grip')
    for side,j in A.JOINTS.items():
        s=j['sx']
        sh,el,hand=[j[a] for a in ('sh','el','hand')]
        arm='arm'+side
        fore='elbow'+side
        K.sweep([(s*.177,1.563,0),sh],[.09,.083],violet,T,'cloth',14)
        for a,b,bone,rs in [(sh,el,arm,[.066,.119,.109,.098,.082]),(el,hand,fore,[.054,.095,.095,.084,.077])]:
            K.sweep([a.lerp(b,t) for t in [-.18,0,.42,.78,0.96 if a==el else 1.13]],rs,ink,bone,'cloth',16,hint=(0,0,1))
        K.ball(sh+V((s*.012,-.008,0)),(.132,.136,.128),violet,arm,'cloth',segments=14,rings=8)
        K.ball(el,(.101,.102,.101),ink,fore,'cloth',segments=14,rings=8)
        for t in [.43,.63]:
            K.band(sh.lerp(el,t),el-sh,.114,.111,.043,violet,arm,'leather',14)
        def radial(a,b,u):
            return V((0,0,cos(u)))+V((s*(a.y-b.y),abs(b.x-a.x),0)).normalized()*sin(u)
        for i in range(5 if s<0 else 3):
            t=.02+(.146 if s<0 else .215)*i
            r=.15-.008*i
            rows=[]
            for v in [0,.6,1]:
                row=[]
                for k in range(-6,7):
                    u=pi*.5+k*.32
                    crest=max(0,1-abs(k+(2 if s<0 else 0))*.55)
                    y=t-.26+.299*v+abs(k)*.011+crest*v*(.147 if s<0 else .045)
                    row.append(sh.lerp(el,y)+radial(sh,el,u)*(r-.035*(1-v)**3+.009*v+.024*crest*v*(s<0)))
                rows.append(row)
            shell(rows,iron if s<0 else azure,lambda p:(sh+(el-sh)*(p-sh).dot(el-sh)/(el-sh).length_squared-p)*.29,arm,'armor',s>0)
            K.sweep(rows[-1],.005,silver if s<0 else navy,arm,'steel',6)
        if s>0:
            for u in [.36,.85,1.34]:
                K.rod(sh.lerp(el,-.133)+radial(sh,el,u)*.109,sh.lerp(el,-.207)+radial(sh,el,u)*.158,.023,.014,jade,arm)
        part(side+' shoulder scales and elbow lining')
        def gauntlet(u,v,dr=0):
            crest=max(0,1-abs(u-pi/2)*1.1)
            return el.lerp(hand,.223+.648*v-.194*crest*(1-v))+radial(el,hand,u)*(.113-.019*v+crest*.019+dr)
        for v in [.137,.82]:
            K.band(el.lerp(hand,v),hand-el,.101,.096,.049,violet if v<.5 else azure,fore)
        for a,b,c in [(-1.5,.44,deep),(.44,2.73,jade),(2.73,4.18,deep)]:
            rows=[[gauntlet(a+(b-a)*i/8,v) for i in range(9)] for v in (0,.29,.79,1)]
            shell(rows,c,lambda p:(el+(hand-el)*(p-el).dot(hand-el)/(hand-el).length_squared-p)*.35,fore,'armor',False)
            K.sweep(rows[0],.005,aqua,fore,'steel',6)
        K.sweep([gauntlet(pi/2,t) for t in [0,.29,.79,1]],.005,aqua,fore,'steel',6)
        for v in [.27,.56,.85]:
            p=gauntlet(1.85,v,-.008)
            K.sweep([p+V((s*x,y,0)) for x,y in [(0,0),(.038,.024),(.052,.046),(.053,.079)]],
                    [(.018,.027),(.013,.019),(.009,.011),0],silver,fore,'steel',6,hint=(0,0,1))
        part(side+' three fin bracer')
