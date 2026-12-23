# Blades of Chaos - dark blue forged blade, segmented bright teeth, bronze
# hooked guard and dark brown cross-wrapped grip. Sheet: blade tip at v15;
# left/right bounds at v220 are 80..249 (width 169, profile 46), heel at
# v440 bounds 105..218 (width 113, profile 48). The mirror view establishes
# reverse edge geometry, and profile shows a shared tang with deep guard.
# Map blade y=1.575..0.22, z=(221-u)*.00265. Wrist-sized grip remains centered.
import math

COVERS = None

def model(K, A, shell, part, w):
    steel='#8399a6'
    bright='#c1cbd0'
    dark='#344956'
    bronze='#b96c28'
    gold='#eaaa52'
    brown='#33251f'
    K.rod((0,-.172,0),(0,.28,0),.029,.030,'#3d3430',segments=12)
    A.loft([(-.15,.034,.035,0,0),(-.135,.043,.042,0,0),(.118,.042,.042,0,0),(.159,.038,.037,0,0)],
           brown,'',mat='leather',p=.85,n=16)
    for direction in (1,-1):
        points=[]
        for i in range(89):
            t=i/88
            a=math.tau*t*4.25*direction
            points.append((.042*math.cos(a),-.139+.287*t,.042*math.sin(a)))
        K.sweep(points,.0042,'#221c19' if direction==1 else '#654a3d',mat='leather',segments=6)
    # Angled bronze cast pommel with secondary hook.
    K.solid([[(r*math.cos(k*math.tau/8),y,z+r*math.sin(k*math.tau/8)) for k in range(8)]
             for y,z,r in [(-.145,0,.043),(-.164,-.014,.052),(-.184,-.030,.043),(-.192,-.037,.027)]],
            [bronze,gold,'#9c541e',bronze]*2)
    K.hullp([(-.023,-.18,-.043),(.023,-.18,-.043),(.019,-.195,-.066),(-.019,-.195,-.066),
             (0,-.205,-.064),(-.025,-.176,-.026),(.025,-.176,-.026)],gold,bevel=.002)
    part('Cross-laced leather tang and hooked bronze pommel')

    # Corresponding contour pairs create the real cutting facets. The teeth
    # and deep cutouts are part of the steel body, not pasted decorations.
    pairs=[
        ((304,15),(249,56)),((281,49),(242,75)),((272,73),(238,97)),
        ((257,109),(228,118)),((271,122),(227,125)),((259,140),(227,144)),
        ((250,163),(226,170)),((268,182),(226,181)),((275,187),(230,191)),
        ((263,200),(232,207)),((246,225),(228,225)),((262,245),(232,246)),
        ((252,258),(230,260)),((248,278),(229,280)),((250,302),(230,304)),
        ((264,340),(231,343)),((227,420),(212,409)),((107,443),(139,430)),
        ((99,404),(136,401)),((94,374),(133,377)),((80,337),(127,341)),
        ((99,326),(131,329)),((113,320),(139,320)),((92,310),(141,307)),
        ((78,302),(138,298)),((99,283),(139,282)),((120,268),(137,268)),
        ((109,253),(136,251)),((77,236),(136,235)),((87,222),(132,221)),
        ((106,213),(129,208)),((83,220),(137,194)),((113,172),(160,162)),
        ((146,127),(188,127)),((183,89),(213,95)),((235,47),(237,71))]
    def coord(u,v,x):
        return (x,1.575-(v-15)*1.355/430,(221-u)*.00265)
    outline=[a for a,b in pairs]
    core=[b for a,b in pairs]
    n=len(pairs)
    def depth_at(v):
        return min(.055,.013+(v-15)*.00048)
    # Thin cutting perimeter, thick ground shoulder, darker raised core.
    verts=[]
    for s,inners in [(-1,True),(-1,False),(1,False),(1,True)]:
        ring=core if inners else outline
        verts.extend([coord(u,v,s*(depth_at(v) if inners else .006)) for u,v in ring])
    faces=[list(range(n))[::-1]]
    colors=[dark]
    for row in range(3):
        for i in range(n):
            j=(i+1)%n
            faces.append([row*n+i,row*n+j,(row+1)*n+j,(row+1)*n+i])
            colors.append('#46565f' if row==1 else (bright if i%5 in (0,1,4) else steel))
    faces.append(list(range(3*n,4*n)))
    colors.append(dark)
    K.R.closed_solid(verts,faces,colors,'steel','none',False)
    # Surface bands follow the blue core and are clipped by the real contour.
    def clip(poly,bound,greater):
        result=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            ka=a[1]>=bound if greater else a[1]<=bound
            kb=b[1]>=bound if greater else b[1]<=bound
            if ka: result.append(a)
            if ka!=kb:
                t=(bound-a[1])/(b[1]-a[1])
                result.append((a[0]+t*(b[0]-a[0]),bound))
        return result
    for s in (-1,1):
        def blade_face(u,v,d): return coord(u,v,s*(depth_at(v)+d))
        for lo,hi,color in [(114,125,'#77939f'),(198,268,'#64818f'),
                            (292,315,'#668695'),(365,414,'#688996')]:
            band=clip(clip(core,lo,True),hi,False)
            A.panel(blade_face,band,color,'',top=.0015,thick=.003,b=0,mat='steel')
        for line in [[(202,105),(184,145),(191,162),(174,198),(179,247),(170,280),(174,312),(165,349),(171,413)],
                     [(231,96),(219,155),(213,172),(218,210),(210,246),(219,306),(207,332),(212,401)],
                     [(142,221),(152,249),(144,264),(165,278),(182,278),(200,293),(224,279)],
                     [(140,326),(169,343),(188,331),(212,355),(226,346)]]:
            K.sweep([blade_face(u,v,.002) for u,v in line],.0015,'#2b414d',segments=5)
    part('One-piece curved sawblade with ground steel teeth and fractured blue core')

    # Thick gold guard connects to the full blade heel and circles the tang.
    def guard(u,v,d):
        return (d,.22-(v-445)*.0025,(221-u)*.00265)
    def gold_piece(poly,col,half):
        K.extrude([guard(u,v,0) for u,v in poly],half,col,mat='gold',bevel=.26,rim=gold)
    gold_piece([(107,441),(162,433),(191,420),(229,387),(249,355),(264,340),
                (279,364),(292,401),(292,438),(277,458),(251,470),(227,448),
                (204,441),(183,457),(142,473),(97,479),(95,507),(105,545),
                (82,527),(61,491),(51,461),(61,431),(71,408),(78,413),(75,436),
                (84,447)],bronze,.067)
    # The upper shoulder is an independent thicker forged face and catches the light.
    for s in (-1,1):
        def face(u,v,d): return guard(u,v,s*d)
        A.panel(face,[(196,423),(226,389),(249,354),(263,348),(278,381),(285,410),
                     (277,438),(251,458),(224,440)],'#cf8739','',top=.080,thick=.032,b=.005,mat='gold')
        K.sweep([face(u,v,.084) for u,v in [(257,355),(271,379),(278,410),(268,439),(252,453)]],
                .006,gold,mat='gold',segments=6)
        K.sweep([face(u,v,.067) for u,v in [(71,426),(69,455),(78,480),(89,508),(98,530)]],
                .005,gold,mat='gold',segments=6)
    # Two nested hooked collars visible in the side silhouette.
    for offset in (0,13):
        gold_piece([(279+offset,381),(288+offset,390),(301+offset,415),(303+offset,441),
                    (288+offset,462),(278+offset,466),(271+offset,457),(286+offset,439),
                    (291+offset,416)],bronze,.065-.008*offset/13)
    part('Thick hooked bronze crossguard and layered shoulder collars')
