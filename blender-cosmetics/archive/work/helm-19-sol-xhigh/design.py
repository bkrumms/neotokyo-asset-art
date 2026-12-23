"""Tan plated headgear with green goggles, red side flashes and a blue tube.

The 91 by 73 px icon shows a shallow green eye piece tucked under the bill.
The Grok sheet's main view spans about 610 by 611 px from crown to blue tube,
with earpads ending below the glass. The profile shows the flared edge of
the separate molded bill and the rear latch at the base of the crown.
Sections Y / half-width / forward Z / rear Z:
    .181 / .245 / .217 / -.217   open face under padded ear covers
    .324 / .262 / .334 / -.266   green glass and red saddle plates
    .438 / .213 / .231 / -.233   upper shell seams
"""
import math

COVERS = 'hair'
ENAMEL = 'Tan impact armor'
ALLOY = 'Tan helmet anodized fittings'
OPTIC = 'Tan helmet green optic'
BLUE = 'Clear blue tube jacket'
RED = '#984b40'
ACCENT = '#b16554'
OCHRE = '#b39a64'
LIGHT = '#c7ad78'
INK = '#21272b'
GUN = '#444a4a'
LIP = '#858786'
PAD = '#395a72'


def dome(a,t,d=0):
    stop = (1.29 + .30*abs(math.sin(a)) + .29*max(0,-math.cos(a)))
    phi = stop*t
    return ((.251+d)*math.sin(phi)*math.sin(a),
            .297+(.266+d)*math.cos(phi),
            -.018+(.256+d)*math.sin(phi)*math.cos(a))


def eyewell(x,y,d=0):
    return (x,y,.272-.106*(x/.239)**2-.007*((y-.294)/.092)**2+d)


def cap(K,A,shell,part):
    angles = [-math.pi+i*math.tau/72 for i in range(73)]
    shell([[dome(a,j/22) for a in angles] for j in range(22,0,-1)],OCHRE,
          lambda p:(-.057*p[0],-.049*(p[1]-.297),-.056*(p[2]+.018)),mat=ENAMEL)
    K.ball((0,.560,-.018),(.022,.008,.022),OCHRE,mat=ENAMEL,segments=12,rings=8)
    for a in (-2.74,-2.09,-1.39,-.63,-.28,.28,.63,1.39,2.09,2.74):
        points=[dome(a+(t-.62)*.047,t,.0004) for t in (.24,.32,.43,.55,.68,.78,.89,.98)]
        K.sweep(points,[.0014,.0018,.0024,.0024,.0024,.0024,.0024,.0017],
                '#69593d',mat=ALLOY,segments=6)
    for sign in (-1,1):
        rail = [[dome(sign*(.29+u),j/21,.006*(1-.62*abs(u/.058)**5))
                 for u in (-.058,-.040,0,.040,.058)] for j in range(5,22)]
        shell(rail,LIGHT,lambda p:(-.031*p[0],-.027*(p[1]-.297),-.031*(p[2]+.018)),mat=ENAMEL)
    K.sweep([dome(a,.989,.004) for a in angles],.0061,GUN,mat=ALLOY,segments=7)
    part('Segmented ochre crown and fitted lower seam')

    bill = []
    for j in range(11):
        t = j/10
        row=[]
        for i in range(43):
            u = 2*i/42-1
            a = u*1.10
            y = .398-.013*abs(u)**2.9
            phi = math.acos((y-.297)/.266)
            x = .253*math.sin(phi)*math.sin(a)
            z = -.018+.260*math.sin(phi)*math.cos(a)
            row.append((x+u*.025*math.sin(math.pi*t),
                        y-.013*t+.005*u*u*t,z+(.105-.075*abs(u)**3.6)*t))
        bill.append(row)
    shell(bill,LIGHT,(0,-.016,-.006),mat=ENAMEL)
    K.sweep(bill[-1],.0057,LIP,mat=ALLOY,segments=8)
    K.sweep(bill[-3],.0024,GUN,mat=ALLOY,segments=7)
    part('Flared impact bill with metal lip')


def optics(K,shell,part):
    def grid(scale,d,rows,cols):
        return [[eyewell((2*i/cols-1)*(.226-.012*(2*j/rows-1)**6)*scale,
                         .294 + scale*((1-j/rows)*(.358-.025*abs(2*i/cols-1)**6)
                         + (j/rows)*(.211+.021*max(0,1-abs(2*i/cols-1)*2.4)
                         +.016*abs(2*i/cols-1)**8)-.294),d)
                 for i in range(cols+1)] for j in range(rows+1)]
    shell(grid(1.13,.007,10,26),INK,(0,0,-.040),mat=ALLOY)
    lens = grid(1,.028,23,40)
    shell(lens,'#5b9e68',(0,0,-.018),mat=OPTIC)
    track=[lens[0][i] for i in range(41)]+[row[-1] for row in lens[1:]]+lens[-1][-2::-1]+[
        row[0] for row in lens[-2:0:-1]]
    K.sweep(track+track[:1],.0053,GUN,mat=ALLOY,segments=7)
    obj=part('Curved green window and fitted gasket')
    mesh=obj.data
    tint=mesh.color_attributes['Col'].data
    idx=mesh.materials.find(OPTIC)
    for p in mesh.polygons:
        if p.material_index==idx:
            for loop in p.loop_indices:
                y=mesh.vertices[mesh.loops[loop].vertex_index].co.z
                tone=.96+.035*math.sin(155*math.pi*y)
                r,g,b,a=tint[loop].color
                tint[loop].color=(r*tone,g*tone,b*tone,a)


def sides(K,A,shell,part):
    for s in (-1,1):
        f=lambda z,y,d:(s*(.243-.053*(z/.239)**2+d),y,z)
        shell_case = ((.128,.350),(.057,.383),(-.044,.365),(-.120,.325),
                      (-.162,.260),(-.140,.171),(-.080,.121),(.000,.118),
                      (.069,.147),(.112,.196),(.151,.290))
        A.panel(f,shell_case,INK,'',top=.016,thick=.050,b=.008,mat=ALLOY,edge=GUN)
        red = ((.137,.352),(.081,.369),(.005,.355),(-.089,.320),(-.132,.273),
               (-.133,.189),(-.097,.138),(-.042,.135),(-.026,.151),(-.075,.183),
               (-.088,.264),(-.048,.297),(.060,.322),(.127,.309))
        A.panel(f,red,RED,'',top=.026,thick=.025,b=.006,mat=ENAMEL,edge=ACCENT)
        inset = ((.120,.304),(.060,.327),(-.014,.312),(-.067,.264),(-.064,.194),
                 (-.028,.157),(.024,.152),(.077,.190),(.112,.226))
        A.panel(f,inset,PAD,'',top=.026,thick=.028,b=.007,mat=ALLOY,edge='#688394')
        flash=((.037,.373),(.052,.411),(.071,.433),(.086,.398),(.096,.373))
        def upper(z,y,d):
            w = .251*math.sqrt(max(.02,1-((y-.297)/.266)**2 - ((z+.018)/.256)**2))
            return (s*(w+d),y,z)
        A.panel(upper,flash,RED,'',top=.007,thick=.013,b=.0025,mat=ENAMEL,edge=ACCENT)
    tracks=[math.radians(106+i*148/44) for i in range(45)]
    shell([[((w+d)*math.sin(a),y,-.016+(z+d)*math.cos(a)) for a in tracks]
           for y,w,z,d in ((.169,.204,.207,0),(.183,.223,.226,.005),
                           (.238,.237,.253,.007),(.283,.243,.257,0))],
          INK,lambda p:(-.053*p[0],0,-.057*(p[2]+.016)),mat=ALLOY)
    shell([[((.242+d)*math.sin(a),.284+y,-.016+(.257+d)*math.cos(a)) for a in tracks]
           for y,d in ((-.028,0),(-.021,.011),(.020,.013),(.028,.001))],
          GUN,lambda p:(-.055*p[0],0,-.055*(p[2]+.016)),mat=ALLOY)
    f=A.plane((0,.281,-.276),(1,0,0),(0,1,0),(0,0,-1))
    housing=[(-.043,-.055),(.043,-.055),(.057,-.032),(.056,.044),(.041,.060),
             (-.041,.060),(-.056,.044),(-.057,-.032)]
    A.panel(f,housing,INK,'',top=.013,thick=.032,b=.006,mat=ALLOY,edge=LIP)
    for y in (-.029,-.011,.016,.036):
        A.panel(f,A.rect(0,y,.066,.010),GUN,'',top=.017,thick=.011,b=.002,
                mat=ALLOY,edge=LIP)
    part('Angled red panels, blue ear covers and rear latch')

    p=(.206,.240,.101)
    q=(.221,.185,.179)
    K.rod(p,q,.033,.028,GUN,mat=ALLOY,segments=16,bevel=.003,edge=LIP)
    path=[q,(.221,.157,.197),(.213,.129,.215),(.195,.108,.233),(.173,.100,.241)]
    K.sweep(path,[.023,.023,.023,.019,.004],'#427e9f',mat=BLUE,segments=14)
    for i in (1,2,3):
        a,b,c=map(K.V,path[i-1:i+2])
        K.torus(b,(c-a).normalized(),.020 if i<3 else .015,.0025,LIP,
                mat=ALLOY,count=14,segments=6)
    part('Blue curved auxiliary tube')


def model(K,A,shell,part,w):
    K.R.MATERIALS[ENAMEL]=(.44,.28,None,0)
    K.R.MATERIALS[ALLOY]=(.35,.43,None,0)
    K.R.MATERIALS[OPTIC]=(.120,.37,'#64b076',.043)
    K.R.MATERIALS[BLUE]=(.146,.29,'#408cba',.053)
    cap(K,A,shell,part)
    optics(K,shell,part)
    sides(K,A,shell,part)
