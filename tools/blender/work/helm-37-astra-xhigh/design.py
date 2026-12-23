# Orbit Pilot Helm (helm/37), Astra
# The front measures 263 x 328, the profile 299 x 340. Work in the side
# view's pixels, with X corrected by 340/328. The neck sits at (895,329).
# Heights measured down from the top of the sheet, distances in profile px.
#                 y    half X  forward  aft
# top of slots   108    85/121   151    136
# ear centres    165    86/136   157    141
# hinge          235    85/126   150    112
# jaw            310    77        90+32  49
# chin           347    56        52+49   0
# Pair of opal lamps and 4/4/3 square diodes in a single violet cowl.
# Petrol nested cups with oxblood relays below split cast-silver arcs.
# Sloping silver intake with blue return. Rear closes with two shoulders
# around a recessed crown spine, rectangular hatch and dark neck latch.
import math

COVERS = 'head'


def model(K, A, shell, part, w):
    unit = .001845

    def point(x, y, z):
        return K.V((x*unit, (329-y)*unit, (z-895)*unit))

    def blend(a, b, t):
        return tuple(i+(j-i)*t for i,j in zip(a,b))

    def interp(x, table):
        for a,b in zip(table,table[1:]):
            if x <= b[0]:
                return blend(a[1:], b[1:], max(0,(x-a[0])/(b[0]-a[0])))
        return table[-1][1:]

    # Connect arbitrary sections, either capped at their ends or turned
    # back on themselves to form an annulus. Keep the bevel colours local.
    def skin(rings, colours, mat='helm', loop=False, smooth=False, cap=None):
        m, n = len(rings[0]), len(rings)
        verts = [p for ring in rings for p in ring]
        faces, paints = [], []
        for j in range(n if loop else n-1):
            h = (j+1)%n
            for i in range(m):
                k = (i+1)%m
                faces.append([m*j+i,m*j+k,m*h+k,m*h+i])
                paints.append(colours(j,i) if callable(colours) else colours[j])
        if not loop:
            faces += [list(range(m))[::-1],list(range(m*(n-1),m*n))]
            paints += [paints[0],cap or paints[-1]]
        K.R.closed_solid(verts,faces,paints,mat,'none',smooth)

    black = '#101223'
    rubber = '#161524'
    iron = '#35485b'
    enamel = '#44356c'
    shade = '#2f264f'
    silver = '#bdcbd6'
    steel = '#8594a4'
    edge = '#e6f2fa'
    # y, z, half-width, y and z where the side rounds over, ridge relief.
    # Sweep from the chin up, over the crown and back down to the nape.
    nose = [
        (88,1035,84, 101,1000,.6), (106,1044,85, 114,1007,.2),
        (130,1049,86, 136,1011,0), (161,1052,86, 162,1013,0),
        (189,1051,86, 187,1012,0), (213,1048,86, 207,1009,0),
        (235,1044,86, 224,1004,0), (247,1039,86, 233,997,0),
        (260,1029,85, 244,988,0), (279,1014,84, 260,977,0),
        (305,995,81, 282,963,0), (331,976,76, 301,947,0),
        (346,964,69, 310,932,0), (351.5,944,60, 314,914,0)]
    roof = [
        (70,1021,83, 91,990,1), (55,1004,83, 80,975,1),
        (42,983,84, 70,958,1), (31,960,86, 62,941,1),
        (22,933,89, 55,919,1), (16,904,91, 50,896,1),
        (14,872,92, 48,870,1), (16,844,93, 50,852,1),
        (20,829,94, 54,841,1), (33,808,94, 64,824,1),
        (53,788,95, 80,809,1), (79,771,95, 99,798,1)]
    nape = [
        (105,760,95, 118,792,1), (133,755,94, 139,789,1),
        (157,754,94, 158,789,1), (183,757,93, 178,791,1),
        (208,761,93, 197,796,1), (222,766,92, 207,800,.9),
        (238,784,89, 218,811,.8), (257,792,87, 230,817,.65),
        (278,802,84, 242,825,.4), (292,819,82, 253,838,.2),
        (307,842,80, 272,859,.1), (328,869,76, 293,878,0),
        (344,891,68, 308,896,0), (351.5,908,60, 313,905,0)]

    # Same section function for the skin, lamp castings and hatch plates.
    # Fraction across, depth into shoulder, relief in px along the flutes.
    bevel = [(0,0,0),(.28,.014,0),(.42,.036,0),(.46,.045,-.5),
             (.49,.054,2.5),(.68,.11,2),(.81,.21,1),(.91,.38,0),
             (.973,.61,0),(1,1,0)]

    def cowl(row, x, out=0):
        y,z,b,iy,iz,relief = row
        d,h = interp(abs(x)/b,bevel)
        d -= (out+h*relief)/math.hypot(iy-y,iz-z)
        return point(x,y+d*(iy-y),z+d*(iz-z))

    def surface(table, x, y, out=0):
        return cowl((y,*interp(y,table)),x,out)

    path = nose[::-1]+roof+nape
    stations = [-s[0] for s in bevel[:0:-1]]+[s[0] for s in bevel]
    mould = [[cowl(r,r[2]*s) for r in path] for s in stations]
    def pigment(j,i):
        y,z,b,iy,iz,h = path[i]
        s = max(abs(stations[j]),abs(stations[j+1]))
        if s >= .973:
            return '#241f3b' if s==1 else shade
        if y < 108 or z < 812:
            if s == .46: return '#30244f'
            if s == .49: return '#685293'
            if s <= .42: return '#3b2f60'
            if s == .68: return '#513e80'
            if s == .81: return '#473772'
        if y>258: return '#382c59' if s<.81 else shade
        return '#3b305f' if s>.81 else enamel
    K.R.MATERIALS['helm'] = (.68,.09,None,0)
    skin(mould,pigment,smooth=True,cap='#241f3b')
    part('01 · Moulded violet cowl')

    # Laminated strips. The outside and inside edges of the lamp follow
    # separate meridians, keeping the crystal seated even at the brow.
    K.R.MATERIALS['opal'] = (.32, .04, '#d3caff', .68)
    for side,name in [(-1,'L'),(1,'R')]:
        def face(x,y,d):
            return surface(nose,side*(38+x),y,d)
        def lamp(rows,back,top,mat,wall,rim,core):
            sections = []
            for y,b in rows:
                belt = [(b,back),(b,top-1.5),(b-2,top),(0,top+.45),
                        (2-b,top),(-b,top-1.5),(-b,back)]
                sections.append([face(x,y,d) for x,d in belt])
            colours = [wall,rim,core,core,rim,wall,wall]
            skin(sections,lambda j,i:colours[i],mat,smooth=True,cap=rim)
        lamp([(105,16.5),(110,21),(130,21),(161,21),(189,21),(206,21),(211,16.5)],
             -4,1.2,'helm','#251a42','#8066b0','#65568c')
        lamp([(108,15),(112,19),(130,19),(161,19),(189,19),(205,19),(209,15)],
             -.8,3.5,'steel','#8277ab','#b4acd8','#c9c6eb')
        lamp([(110.5,13),(114,16),(130,16),(161,16),(189,16),(203,16),(206.5,13)],
             2,6,'opal','#9391ca','#bdb7e9','#eeeefe')
        for y,count in [(99,4),(217,4),(226,3)]:
            for i in range(count):
                u = 8.2*(i-(count-1)/2)
                corners = [(u+dx,y+dy) for dx,dy in [(-2.25,-2.25),(2.25,-2.25),(2.25,2.25),(-2.25,2.25)]]
                skin([[face(x,y,d) for x,y in corners] for d in (-2,1.3)],
                     ['#9291bd'],'opal',cap='#e9eaff')
        part('02 · Opal window and telemetry '+name)

    # The intake tilts back into the underside of the jaw. Each shoulder
    # and throat is a continuous hollow casting, with a deep blue return.
    def mirror(half):
        return half+[(-x,y) for x,y in reversed(half)]

    rimline = mirror([(24,247),(39,259),(48,292),(52,315),(43,339),(27,352)])
    inner = mirror([(14,269),(25,279),(30,300),(31,318),(25,328),(19,336)])
    slope = [(239,1040),(247,1047),(259,1050),(269,1050),(280,1048),
             (298,1040),(318,1024),(337,1007),(347,993),(352,978),(355,970)]
    def port(x,y,d):
        return point(x,y,interp(y,slope)[0]-.0038*x*x+d)
    def ring(t,d,scale=1):
        xy = [blend(a,b,t) for a,b in zip(rimline,inner)]
        return [port(x*scale,300+(y-300)*scale,d) for x,y in xy]

    base = [surface(nose,x*1.02,300+(y-300)*.86,-7) for x,y in rimline]
    flange = [port(x*1.07,y-3.4,-(6 if y<265 else 13)) for x,y in rimline]
    skin([base,flange,ring(.28,-9),ring(.28,-26)],
         [black,'#211c31',black,black],'rubber',loop=True)
    lip_seat = [surface(nose,x,y-max(0,y-300)*.13,-16) for x,y in rimline]
    lip = [lip_seat,ring(.16,-15),ring(.16,-5),ring(.3,-1),
           ring(.82,0),ring(1,-3),ring(1,-13),ring(.97,-30)]
    def lip_paint(j,i):
        ramp = ['#515969',steel,'#96a7b6',silver,'#ebf6ff','#758791','#303e4d','#353e52']
        if i in (3,4,6,7) and j in (2,3):
            return ['#7b8e9e','#a8b5c3'][j-2]
        return ramp[j]
    skin(lip,lip_paint,'steel',loop=True)
    skin([ring(.97,-19),ring(1.01,-9),ring(1.09,-10),ring(1.42,-17),ring(1.45,-32)],
         [black,'#101e2b','#196b8a','#10344b',black],'steel',loop=True)
    core = mirror([(11,277),(18,284),(18,315),(12,324)])
    skin([[port(x*s,300+(y-300)*s,d) for x,y in core] for s,d in
          [(1.8,-40),(1.6,-21),(1.16,-19),(1,-15),(.75,-13)]],
         [black,'#0b1422','#172b3b','#314a5c'],'steel',cap='#4a6277')
    part('03 · Silver breather and recessed blue throat')

    # Section the rear at actual changes in rake so the sliding cover and
    # the dark latch follow the surface down into the neck.
    def cover(f, rows, back, depth, col, bevel_col, wall, b=2, mat='helm'):
        sections = []
        for y,r in rows:
            profile = [(r,back),(r,depth-b),(r-b,depth),(0,depth),
                       (b-r,depth),(-r,depth-b),(-r,back)]
            sections.append([f(x,y,d) for x,d in profile])
        colours = [wall,bevel_col,col,col,bevel_col,wall,wall]
        skin(sections,lambda j,i:colours[i],mat,cap=wall)
    def aft(x,y,d):
        return surface(nape,x,y,d)
    cover(aft,[(181,38),(191,39),(208,39),(222,39),(238,38),(246,36)],
          -4,2.7,'#231f3d','#352952','#141126')
    cover(aft,[(192,29),(208,29),(222,28),(232,28)],
          -.5,5,'#3b315a','#574679','#19152e',1.4)
    cover(aft,[(249,38),(258,37),(269,40),(279,50)],
          -8,2,'#2e254a','#493867','#1d192e',2.2)
    cover(aft,[(282,47),(289,50),(307,46),(328,40),(340,36)],
          -10,6,'#161827','#201d34','#0e0e17',4,'rubber')
    cover(aft,[(285,40),(292,42),(307,41),(328,40),(339,38),(340.5,35)],
          -1,10,'#203041',iron,black,4,'steel')
    cover(aft,[(290,31),(306,30),(326,29),(337,27)],
          7,12,'#2d4052','#405264',black,2,'steel')
    part('04 · Aft service door and neck latch')

    # Extrude a traced polygon with a constant-width bevel. This preserves
    # the narrow tips of the catches and the re-entrant corners on the pods.
    def inset(poly, width):
        area = sum(x*v-y*u for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]))
        def normal(a,b):
            x,y = b[0]-a[0],b[1]-a[1]
            length = math.copysign(math.hypot(x,y),area)
            return -y/length,x/length
        out = []
        for a,p,b in zip(poly[-1:]+poly[:-1],poly,poly[1:]+poly[:1]):
            u,v = normal(a,p)
            s,t = normal(p,b)
            d = width/max(.5,1+u*s+v*t)
            out.append((p[0]+d*(u+s),p[1]+d*(v+t)))
        return out

    for side,name in [(-1,'L'),(1,'R')]:
        def ear(z,y,d):
            # A dished housing. The rear of the pod rolls outward, and
            # narrows at both ends before meeting the yoke.
            width,curve = interp(z,[(758,104,.004),(789,112,.0046),
                                 (821,113,.0021),(860,108,.0012),
                                 (891,102,.001),(926,92,.00076),
                                 (957,83,.00052),(982,79,.00052)])
            fall = (y-168)**2 * curve
            return point(side*(width-fall+d),y,z)
        def pad(poly,back,depth,col,b=0,bevel_col=None,wall=black,mat='steel',f=None):
            f = f or ear
            rings = [[f(x,y,d) for x,y in poly] for d in (back,depth-b)]
            colours = [wall]
            if b:
                rings.append([f(x,y,depth) for x,y in inset(poly,b)])
                colours.append(bevel_col or col)
            skin(rings,colours,mat,cap=col)

        seat = [(766,161),(771,127),(795,89),(810,65),(842,43),
                (881,48),(921,63),(948,81),(965,102),(972,137),
                (978,194),(974,231),(965,257),(944,275),(917,276),
                (876,272),(838,268),(810,257),(786,233),(770,199)]
        pad(seat,-42,-2,'#121b29',4,'#222138','#162333','rubber')
        well = [(773,163),(783,126),(805,92),(867,77),(911,93),
                (939,116),(954,149),(953,200),(935,243),(876,251),
                (824,243),(792,218)]
        pad(well,-11,1,'#152531',3,'#2a4356')
        liner = [(847,174),(860,141),(881,111),(909,124),(935,147),
                 (941,197),(929,214),(857,209),(848,201)]
        pad(liner,-2,4,'#253644',4,'#374b5a')
        pad([(853,174),(873,137),(888,145),(886,177),(907,194),(897,205),
             (862,202),(853,196)],2,6,'#314657',2,'#3b5163',iron)
        # The angled buckled corners are part of the relay, not screws.
        pivot = [(890,146),(904,129),(935,141),(943,173),(941,197),
                 (914,195),(889,175)]
        pad(pivot,-2,7,'#210f1b',2,'#0d141f')
        pad([(894,148),(905,134),(931,144),(936,164),(942,170),
             (939,192),(919,190),(894,174)],5,10,'#60282d',2,'#933d3a','#351923')
        pad([(895,149),(912,157),(913,184),(895,173)],
             8,11.8,'#914543',1.3,'#ab5450','#472128')
        part('05 · Recessed relay and cup lining '+name)

        # Split petrol housing with a rolled back edge. Cross section runs
        # from the inboard seal to the broad chamfer of the outer jaw.
        def rib(rows,d,col,hi,outer,edge_col,back):
            sections = []
            for a,b in rows:
                cross = [(0,back),(0,d-7),(.13,d-2),(.23,d),
                         (.84,d),(1,d-4),(1,back)]
                sections.append([ear(*blend(a,b,t),v) for t,v in cross])
            palette = [outer,edge_col,hi,col,hi,black,black]
            skin(sections,lambda j,i:palette[i],'steel',cap='#172732')

        ribs = [((782,123),(813,135)),((804,93),(850,112)),
                ((817,89),(854,112))]
        rib(ribs,19,'#304453','#405766','#1e2c3b','#304655',-14)
        rib([((781,126),(811,137)),((773,143),(804,151)),
             ((770,163),(797,166)),((771,183),(799,185)),
             ((773,193),(802,196)),((779,216),(808,204))],
            24,'#314b60','#46667b','#152839','#233b4c',-14)
        rib([((780,219),(809,206)),((787,232),(819,219)),
             ((798,243),(826,231)),((815,259),(837,235)),((848,268),(877,239)),
             ((878,270),(880,239))],
            19,'#233845','#324a59','#142331','#283f51',-14)
        rib([((801,167),(818,167)),((811,139),(833,144)),
             ((829,114),(852,116))],16,'#314657','#476177','#132534','#213445',-5)
        rib([((800,168),(818,168)),((802,184),(818,182)),
             ((807,202),(825,195))],17,'#375267','#496579','#132534','#213445',-5)
        rib([((810,205),(828,197)),((833,233),(841,216)),
             ((876,237),(880,219))],16,'#324859','#496376','#132534','#213445',-5)
        # Blue channel nests in the gap between the relay and outer shell.
        rib([((852,115),(881,124)),((835,143),(863,152)),
             ((821,167),(846,173)),((822,184),(848,195)),
             ((827,194),(854,202)),((842,214),(859,207)),
             ((878,217),(891,209)),((927,220),(939,214))],
            10,'#15516f','#236b8e','#173044','#1f455b',-4)
        shoe = [(880,216),(936,220),(937,247),(924,275),(874,270)]
        pad(shoe,-9,17,'#273c4f',4,'#40596b','#122537')
        pad([(918,223),(932,224),(931,244),(917,271),(902,269),
             (905,253),(910,253),(910,243),(915,243)],13,18.4,
            '#477692',1.3,'#6894ad','#223c51')
        part('06 · Segmented petrol housing '+name)

        # Carry the yoke round the jaw into the neck as in the side view.
        def strap(z,y,d):
            x = interp(y,[(251,86),(271,84),(291,80),(307,76),(318,72),(335,59)])[0]
            return point(side*(x+d),y,z)
        pad([(827,253),(856,258),(862,305),(887,335),(865,329),(845,311),(835,298)],
            -20,4,black,2,iron,black,'rubber',strap)
        pad([(832,254),(852,255),(857,306),(882,333),(869,328),(849,310),(839,298)],
            1,7,'#96a2ad',2,silver,'#617284','steel',strap)
        part('07 · Jaw return '+name)

        # A stepped C-shaped yoke with a continuous black seal visible
        # through all the expansion cuts and around the inside of the arc.
        arc = [(799,96),(809,69),(840,43),(881,48),(915,61),(944,78),
               (961,96),(970,117),(976,159),(979,194),(974,232),
               (965,254),(944,276),(915,274),(918,262),(932,241),
               (940,219),(941,162),(934,145),(911,130),(874,117)]
        pad(arc,-9,8,'#171b29',3,'#292b3e',black,'rubber')
        top = [(804,91),(815,68),(842,47),(883,53),(868,75),
               (885,82),(907,88),(925,96),(934,106),(916,105),
               (904,124),(874,113),(835,102)]
        pad(top,3,17,silver,3.1,edge,'#71808f')
        pad([(806,88),(817,69),(842,49),(855,51),(843,68),(833,99)],
            14,18,'#9fadb9',1.7,'#b4c2cc',steel)
        # Outer arc and a separate articulated cheek section.
        back_arc = [(874,75),(888,57),(912,65),(939,81),(953,96),
                    (964,117),(969,156),(971,181),(976,185),(975,196),
                    (968,195),(961,181),(955,143),(948,117),
                    (933,99),(913,87),(891,80)]
        pad(back_arc,3,14.3,'#ccd9e1',2.2,edge,steel)
        guard = [(907,125),(918,110),(936,111),(946,125),(951,144),
                 (954,169),(958,170),(961,186),(968,199),(976,200),
                 (971,231),(962,253),(943,272),(919,271),(921,265),
                 (935,243),(943,223),(945,182),(943,171),(940,170),
                 (937,149),(929,136)]
        pad(guard,2,17,'#c9d4dc',2.6,edge,'#8797a5')
        pad([(942,222),(973,220),(970,231),(960,252),(942,272),
             (919,270),(923,262),(934,245)],13,17.8,'#aebac4',2.5,
            '#cbd8df','#7b8c98')
        part('08 · Three-piece silver yoke '+name)
