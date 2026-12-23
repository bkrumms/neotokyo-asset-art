# Horned Bone Mask (helm/54), Astra
# Front 472 x 318 px with open horns. Face 180 x 318. Profile 244 x 330.
# Work in front px, matching the side at x=911 and the neck at y=307.
# Below, front and aft are signed projections in the same units.
#              down   half breadth  front   aft
# vault          44       79         98    -94
# brow          118       88        122   -101
# cheek         172       80        118    -48
# rear notch    211       68        119    -15
# lower jaw     252       70        118    -24
# chin          311       31        113     83
# Aged ivory. The two claret slashes wrap over the vault and split again
# on the occiput. Auburn knotted tassels close the mask behind the jaw.
# Asymmetric facets on folded horns, undercut scowl with blade bridge,
# and a saw of long interlocking teeth above a small square chin.
import math

COVERS = 'head'

def model(K, A, shell, part, w):
    unit = .00194
    def p(x,t,z):
        return K.V((x*unit,(307-t)*unit,(z+7)*unit))

    def lerp(a,b,u):
        return a+(b-a)*u

    def sample(t,rows):
        for a,b in zip(rows,rows[1:]):
            if t <= b[0]:
                u = max(0,(t-a[0])/(b[0]-a[0]))
                return tuple(lerp(x,y,u) for x,y in zip(a[1:],b[1:]))
        return rows[-1][1:]

    # Materials shared by the cast bone, paint and braided silk.
    bone = '#e8dfd0'
    sun = '#f5efe2'
    aged = '#d3c7b7'
    flank = '#bcac9c'
    shade = '#928476'
    umber = '#6f5b53'
    red = '#97253d'
    scarlet = '#93243d'
    wine = '#771f33'
    blood = '#591c2e'
    socket = '#19151a'
    cleft = '#3b2826'
    K.R.MATERIALS['armor'] = (.76,.015,None,0)

    def loft(sections,colors,mat='armor',smooth=False,start=None,end=None):
        m = len(sections[0])
        n = len(sections)
        points = [q for row in sections for q in row]
        faces,cols = [],[]
        for j in range(n-1):
            for i in range(m):
                a,b = j*m+i,j*m+(i+1)%m
                faces.append([a,b,b+m,a+m])
                cols.append(colors(j,i) if callable(colors) else colors[i%len(colors)])
        faces += [list(range(m)), list(range((n-1)*m,n*m))]
        cols += [start or cols[0],end or cols[-1]]
        K.R.closed_solid(points,faces,cols,mat,'none',smooth)

    # Radius, leading edge, trailing edge and side ridge. The vault
    # turns into the narrow forward jaw with a hollow behind it.
    # Last four columns follow the forks and the main painted stripe.
    rows = [
        (0, 9, 11, -11, 0, 2,3,4,6),
        (3, 29, 34, -33, 0, 22,24,25,27),
        (9, 47, 57, -51, 1, 26,35,38,44),
        (18, 60, 76, -70, 2, 25,34,44,55),
        (30, 72, 91, -84, 3, 23,31,39,68),
        (45, 80, 102, -94, 4, 22,26,35,62),
        (56, 85, 107, -98, 5, 21,22,31,61),
        (69, 88, 112, -101, 6, 15,20,26,64),
        (75, 89, 114, -103, 7, 13,21,24,65),
        (80, 89, 115, -104, 8, 12,20,31,66),
        (91, 90, 117, -104, 9, 11,20,35,67),
        (103, 90, 119, -103, 11, 11,21,28,67),
        (117, 89, 122, -100, 14, 11,21,24,66),
        (128, 89, 121, -97, 18, 12,21,33,62),
        (132, 88, 120, -93, 19, 14,22,35,60),
        (146, 87, 116, -86, 21, 14,26,37,54),
        (150, 86, 117, -81, 23, 10,12,14,48),
        (159, 84, 119, -69, 27, 10,14,16,55),
        (171, 80, 119, -49, 30, 10,19,26,64),
        (182, 75, 119, -27, 33, 10,21,35,62),
        (193, 71, 119, -19, 35, 10,20,39,62),
        (206, 69, 119, -15, 36, 9,18,42,61),
        (222, 68, 119, -16, 37, 8,17,43,60),
        (239, 69, 117, -21, 37, 8,17,41,57),
        (251, 70, 116, -24, 39, 8,17,35,55),
        (265, 67, 116, -6, 48, 8,16,29,49),
        (278, 61, 117, 17, 57, 7,15,26,46),
        (294, 52, 117, 45, 70, 7,14,25,43),
        (305, 44, 116, 67, 82, 6,13,24,38),
        (312, 35, 113, 83, 92, 5,12,23,30),
        (316, 27, 108, 92, 96, 4,10,21,24),
        (317, 21, 103, 97, 99, 4,9,16,19)]

    # The eyelid lines pull up into the temples, then tuck inwards. These
    # rings are cut directly into the face, including the four socket walls.
    lids = {
        117: [117,117,117,116,114,111,109,107,110,117],
        128: [128,131,133,130,126,122,119,117,121,128],
        132: [132,135,137,133,130,126,123,121,125,132],
        146: [146,148,150,149,147,145,142,128,137,146],
        150: [150,153,155,154,154,151,148,132,142,150],
        159: [159,162,163,162,160,157,154,149,152,159],
        171: [171,173,175,173,171,169,166,165,167,171]}
    # Position of rear paint. It separates into two prongs behind the ears.
    rear = [(0,.20,.30,.38,.51),(3,.61,.70,.79,.86),
            (10,.50,.57,.68,.92),(29,.35,.47,.61,.8),
            (67,.31,.48,.59,.77),(88,.38,.52,.56,.81),
            (106,.32,.59,.60,.84),(129,.29,.47,.72,.9),
            (148,.36,.56,.78,.93),(176,.43,.61,.81,.94)]
    def face(t,x):
        w,f,b,s,*_ = sample(t,rows)
        # Square the chin slightly and let the planes at the cheek
        # turn more quickly underneath the eye.
        a = sample(t,[(0,2),(94,2.16),(170,2),(246,2.14),(311,3)])[0]
        return s+(f-s)*math.sqrt(max(0,1-(abs(x)/w)**a))

    def half(row,side):
        t,w,f,b,s,i,j,k,l = row
        xs = [0,min(i*.6,6),i,j,k,(k+l)*.5,l,lerp(l,w,.4),lerp(l,w,.8),w]
        if t in (128,132,146,150):
            xs[7] = {128:70,132:67,146:65,150:68}[t]
        line = []
        for n,x in enumerate(xs):
            y = lids[t][n] if t in lids else t
            z = face(t,x)
            if t in (132,146) and 2<=n<=7:
                z -= (4 if n==7 else (13 if n==2 else 19))
            if t in (128,150) and 2<=n<=7:
                z += 1
            line.append(p(side*x,y,z))
        a,c,d,e = sample(t,rear)
        for q in ((1+e)/2,e,d,c,a,0):
            line.append(p(side*q*w,t,s+(b-s)*math.sqrt(1-q*q)))
        return line

    def pigment(j,index):
        n = min(index,29-index)
        t = rows[j][0]
        if 128 <= t < 150 and 2<=n<7:
            return '#100e13' if t==132 else '#22161a'
        if 128 <= t < 150 and n==1:
            return '#695047'
        if n>=10:
            if 3<=t<159 and (n==13 or (n==12 and t<103) or (n==11 and t<150)):
                return red if n!=11 else wine
            if 171<=t<=251: return [shade,umber,'#45312b','#5b423a','#684c41'][n-10]
            if t>251: return shade if n<=12 else umber
            return aged if n<13 else bone
        if n==9 or n==8:
            return flank if t>=128 else aged
        if 3<=t<56 and n==2:
            return red
        if 3<=t<128 and 4<=n<6:
            return red if n==4 else wine
        if 150<=t<312 and 4<=n<6:
            return (red if n==4 else wine) if t<222 else (wine if n==4 else blood)
        if n==7: return aged
        if t>=294: return aged
        return bone

    loft([half(r,1)+half(r,-1)[-2:0:-1] for r in rows],pigment,
         smooth=True,start=sun,end=flank)
    part('01 Carved mask with painted vault and hollow sockets')

    # The narrow bridge hooks forward below the sockets. Cross sections
    # deliberately keep the arris off the cheek so it casts a thin shadow.
    nose = []
    for t,w,z in [(121,4,123),(129,9,130),(139,12,134),(151,10.5,135),
                  (178,7,137),(201,4.6,140),(209,1.8,142),(211,.8,142)]:
        front = face(t,0)
        base = max(front-13,z-(212-t)*1.8)
        lip = max(front+1,z-(212-t))
        shape = [(-w*.6,base),(-w,lip),(-w*.84,max(z-6,lip+.4)),
                 (-w*.12,z),(w*.3,z-.2),(w*.87,max(z-6,lip+.4)),(w,lip),(w*.6,base)]
        nose.append([p(x,t,d) for x,d in shape])
    loft(nose,[shade,flank,bone,sun,aged,shade,umber,shade],end=shade)
    part('02 Pointed nasal blade')

    for side,label in [(-1,'right'),(1,'left')]:
        def on_face(x,t,d):
            return p(side*x,t,face(t,x)+d)

        # Heavy brow tapers up into a bone hook at its outer end. The
        # stripe on the crown rides over the ridge and stops at the lid.
        brow = []
        spans = [(5,121,129,7),(9,116,134,12),(14,111,136,14),
                 (24,104,130,16),(35,97,126,15),(52,94,123,13),
                 (65,96,120,10),(70,97,118,8),(74,93,115,4)]
        for x,top,base,rise in spans:
            profile = [(0,-6),(.12,1),(.46,rise*.82),(.72,rise),
                       (.94,rise*.73),(1,rise*.2),(1,-7)]
            brow.append([on_face(x,lerp(top,base,u),d) for u,d in profile])
        def brow_colour(j,i):
            if j<6:
                return [wine,red,scarlet,red,wine,blood,wine][i]
            return [flank,bone,sun,aged,shade,umber,aged][i]
        loft(brow,brow_colour,smooth=True,start=wine,end=flank)

        # Short engraved fissure in the ivory beside the slash of paint.
        crack = [(11,83,.2),(15,89,1),(14,91,.8),(20,96,1.2),
                 (19,99,1),(25,106,1.15)]
        loft([[on_face(x-r,t,.85),on_face(x+r,t,.85),on_face(x,t,-2.5)]
              for x,t,r in crack],[umber,shade,shade])
        part('03 Swept supraorbital ridge '+label)

        # The pointed crowns interdigitate around the zigzag seam.
        # A dark bevel runs around the root of each ivory facet.
        def tooth(poly,depth):
            n = len(poly)
            cx = sum(u for u,v in poly)/n
            cy = sum(v for u,v in poly)/n
            def ring(sx,sy,d):
                return [on_face(lerp(cx,u,sx),lerp(cy,v,sy),d) for u,v in poly]
            contours = [ring(1,1,-8),ring(1,1,2.7),ring(.78,.86,5.1),
                        ring(.12,.52,depth)]
            def colour(j,i):
                if j==0: return umber
                if j==1: return cleft
                x = poly[i][0]+poly[(i+1)%n][0]-cx*2
                return sun if x < -2 else (aged if x>2 else bone)
            loft(contours,colour,end=bone)
        tooth([(12,201),(22,225),(25,243),(17,252),(12,249),(7,253),(.2,245),(3,226)],11)
        tooth([(20,205),(31,224),(41,242),(32,250),(24,245),(21,230)],10)
        tooth([(48,190),(56,218),(55,238),(50,242),(44,239),(39,246),(42,215)],10)
        tooth([(.2,246),(7,252),(12,248),(17,252),(24,245),(23,264),(17,284),(8,267)],10)
        tooth([(23,246),(32,250),(40,241),(38,262),(32,274)],9)
        tooth([(40,243),(45,238),(51,241),(55,238),(46,265)],9)
        part('04 Six knapped upper and lower fangs '+label)

        # Each fold has its own outer arris, front crest, inner corner
        # and thickness. The high elbow goes behind the temple and the
        # low one returns forward. The final point clears the pauldron.
        def fold(out,crest,inside,thick):
            def at(q,off):
                x,t,z = q
                return p(side*x,t,z-off)
            def between(a,b,r):
                return tuple(lerp(x,y,r) for x,y in zip(a,b))
            return [at(out,5),at(between(out,crest,.12),0),at(crest,0),
                    at(between(inside,crest,.13),1),at(inside,6),
                    at(inside,thick-4),at(between(inside,crest,.16),thick),
                    at(crest,thick+12),at(between(out,crest,.14),thick),
                    at(out,thick-4)]
        joints = [
            fold((74,63,22),(74,82,35),(73,126,25),36),
            fold((96,52,13),(97,72,26),(96,116,18),36),
            fold((141,26,-46),(139,45,-20),(138,84,-22),36),
            fold((222,111,-59),(196,105,-36),(159,111,-38),32),
            fold((160,180,43),(135,178,64),(109,179,51),30)]
        tip = p(side*239,295,109)
        # Score the mitres on the crest as well as on the reverse side.
        horn,lines = [joints[0]],[]
        for j in range(1,len(joints)):
            previous,now = joints[j-1],joints[j]
            focus = (now[2]+now[7])*.5
            lead = [a.lerp(b,.94 if j==1 else .976) for a,b in zip(previous,now)]
            horn.append(lead)
            lines.append(len(horn)-1)
            horn.append([a.lerp(focus,.098) for a in now])
            if j+1 < len(joints):
                run = [a.lerp(b,.022) for a,b in zip(now,joints[j+1])]
            else:
                run = [a.lerp(tip,.015) for a in now]
            horn.append(run)
        horn.append([q.lerp(tip,.98) for q in joints[-1]])
        def horn_colour(j,i):
            if j in lines:
                return '#60483b' if i not in (4,9) else shade
            if j-1 in lines:
                return flank if i in (4,9) else aged
            return [sun,'#e6dac6','#c8bbab',sun,shade,flank,aged,bone,sun,flank][i]
        loft(horn,horn_colour,end=aged)
        part('05 Deep folded lightning horn '+label)

        # An open bone hook behind the cheek ends in a knuckle with a
        # pair of wine-coloured, knotted tassels.
        def stem(stops,colors,n=6,mat='armor',smooth=False):
            rings = []
            for x,t,z,rx,rz in stops:
                rings.append([p(side*(x+rx*math.cos(i*math.tau/n)),t,
                                z+rz*math.sin(i*math.tau/n)) for i in range(n)])
            loft(rings,colors,mat,smooth)
        stem([(54,105,-42,18,18),(57,128,-55,15,15),
              (61,145,-75,10,11),(66,163,-88,6,6),
              (68,170,-89,9,11),(70,176,-88,12,15),
              (70,184,-83,8,11)],[bone,aged,flank,shade,aged,bone],7,smooth=True)
        silk = ['#662c2c','#501d22','#471a1d','#3e1718','#5a2624']
        stem([(69,180,-82,6,6),(69,190,-77,10,9),(69,196,-75,8,9),
              (68,209,-78,14,16),(68,216,-85,17,19),
              (68,218,-84,11,11)],silk,7,'cloth')
        stem([(68,208,-77,8,11),(68,219,-72,12,10),(69,231,-70,9,9),
              (71,245,-77,12,14),(73,253,-83,8,10)],silk,6,'cloth')
        for k in (-1,1):
            stem([(69+k*5,193,-78,4,5),(68+k*13,204,-82,7,8),
                  (69+k*17,211,-93,5,7),(68+k*22,217,-105,1,1)],silk,4,'cloth')
            stem([(68+k*5,226,-73,5,6),(71+k*8,241,-77,6,7),
                  (71+k*9,258,-90,1,2)],silk,4,'cloth')
        stem([(70,190,-81,3,5),(70,207,-91,8,8),
              (70,213,-102,5,7),(70,216,-110,1,1)],silk,5,'cloth')
        stem([(70,223,-76,6,7),(70,236,-83,8,8),
              (70,250,-89,7,8),(70,255,-98,1,1)],silk,5,'cloth')
        stem([(68,198,-76,4,3),(68,205,-57,3,3),
              (68,202,-47,1,1)],silk,4,'cloth')
        part('06 Hook and braided auburn ties '+label)
