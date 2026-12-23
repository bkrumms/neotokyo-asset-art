"""Ember Eye Cuirass, cloth/35. The four sheet panels repeat front angles.
The side extents are estimated from their visible shoulder and flank returns.
  waist       y 1.015 half width .218, Z +.160 / -.161
  naval row   y 1.226 half width .221, Z +.177 / -.168
  eye center  y 1.443 half width .289, Z +.208 / -.188
  collar      y 1.653 half width .126, Z +.119 / -.140
The source's deep red collar and breast are retained over dark blue scales.
A pointed amber eye, segmented outboard horns, and ruby bracers distinguish
the gear. The inferred rear uses a stepped blue and red carapace closure.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#21212c'
SEAL='#292537'
GRAPHITE='#4c425b'
STEEL='#81778f'
RED='#8b3843'
RED_DARK='#632d3d'
RED_EDGE='#ae5965'
BLUE='#34476b'
BLUE_DARK='#263953'
BLUE_EDGE='#6279a0'
BONE='#8b809c'
BONE_EDGE='#b6aabf'
GOLD='#ae8050'
GOLD_EDGE='#d1ac70'
AMBER='#ca7440'
AMBER_LIGHT='#f3b775'
LENS='#bd7760'

ROWS=[(.996,.213,.153,.155),(1.069,.220,.163,.161),(1.151,.213,.169,.164),
      (1.229,.218,.178,.170),(1.323,.245,.188,.176),(1.415,.278,.200,.187),
      (1.495,.290,.193,.181),(1.559,.270,.171,.168),(1.618,.192,.136,.147),
      (1.664,.118,.114,.131)]


def body(u, y, d=0):
    for a, b in zip(ROWS, ROWS[1:]):
        if y <= b[0]:
            t = max(0, (y-a[0])/(b[0]-a[0]))
            break
    else:
        t = 1
    w, f, r = [a[i]+(b[i]-a[i])*t for i in (1,2,3)]
    s, c = math.sin(u), math.cos(u)
    return Vector(((w+d)*math.copysign(abs(s)**.84,s), y,
                   ((f if c >= 0 else r)+d)*math.copysign(abs(c)**.84,c)))


def face(x, y, d, reverse):
    width = body(math.pi/2,y).x
    a = math.copysign(math.asin(min(.997, abs(x/width)**(1/.84))),x)
    p = body(math.pi-a if reverse else a,y,d)
    p.x = x + .33*math.sin(a)*d
    return p


def front(x, y, d=0):
    return face(x,y,d,False)


def back(x, y, d=0):
    return face(x,y,d,True)


def octagon(x, y, w, h, cut):
    return [(x - w + cut, y + h), (x + w - cut, y + h), (x + w, y + h - cut),
            (x + w, y - h + cut), (x + w - cut, y - h), (x - w + cut, y - h),
            (x - w, y - h + cut), (x - w, y + h - cut)]


def mirror(poly, side):
    return [(x * side, y) for x, y in poly]


def stamp(K, A, surface, outline, color, edge, top, thick, bone=TORSO,
          mat='armor', bevel=.10, refine=False):
    """Press a closed sheet with a return and a bevel into a curved surface."""
    cap = A.shrink(outline, 1 - bevel)
    if refine:
        center = sum((Vector(p) for p in cap), Vector((0,0))) / len(cap)
        u, v = center
        scale_x = (surface(u+.012,v,top) - surface(u-.012,v,top)).length / .024
        scale_y = (surface(u,v+.012,top) - surface(u,v-.012,top)).length / .024
        scale = Vector((scale_x, scale_y))
        pitch = .048
        samples = []
        for a, b in zip(cap, cap[1:] + cap[:1]):
            a, b = Vector(a), Vector(b)
            span = (b-a) * scale
            steps = max(1, math.ceil(span.length / pitch))
            samples.extend(a.lerp(b, i/steps) * scale for i in range(steps))
        perimeter = list(range(len(samples)))
        low_x, high_x = min(p.x for p in samples), max(p.x for p in samples)
        low_y, high_y = min(p.y for p in samples), max(p.y for p in samples)
        for j in range(math.ceil((high_y-low_y)/pitch)):
            for i in range(math.ceil((high_x-low_x)/pitch)):
                samples.append(Vector((low_x + (i+.37)*pitch, low_y+(j+.51)*pitch)))
        uv, _, triangles, ids, _, _ = delaunay_2d_cdt(samples, [], [perimeter], 1, 1e-6)
        indexes = {i: k for k, origins in enumerate(ids) for i in origins}
        order = [indexes[i] for i in perimeter]
        cap = [(p.x/scale.x, p.y/scale.y) for p in uv]
        outline = [center + (Vector(p) - center) / (1-bevel) for p in cap]
    else:
        triangles = tessellate_polygon([[Vector((u, v, 0)) for u, v in cap]])
        order = list(range(len(outline)))

    bottom = top - thick
    ledge = top - min(thick * .31, .006)
    rim = len(order)
    verts = [surface(*outline[i], d) for d in (bottom, ledge) for i in order]
    verts.extend(surface(x, y, top) for x, y in cap)
    faces = [list(range(rim-1, -1, -1))]
    colors = [color]
    for i in range(rim):
        j = (i+1) % rim
        faces.extend([(i, j, j + rim, i + rim),
                      (i + rim, j + rim, order[j] + rim * 2, order[i] + rim * 2)])
        colors.extend([color, edge])
    faces.extend(tuple(i + rim * 2 for i in tri) for tri in triangles)
    colors.extend([color] * len(triangles))
    K.R.closed_solid(verts, faces, colors, mat, bone, refine)


def seam(K, surf, points, offset, color, bone=TORSO, radius=.004):
    K.sweep([surf(x, y, offset) for x, y in points], radius,
            color, bone, 'rubber', segments=6, end='flat')


def arm_surface(a, b, side, r0, r1):
    axis = (b - a).normalized()
    front = (Vector((0, 0, 1)) - axis * axis.z).normalized()
    outward = front.cross(axis) * side

    def surf(u, t, d=0):
        radius = r0 + (r1-r0) * t + d
        return a.lerp(b, t) + radius * (front * math.cos(u) + outward * math.sin(u))
    return surf


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def plate(K,A,surf,poly,color,edge,top,thick=.030,bone=TORSO,mat='armor'):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,mat,refine=True)


def carapace(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.006) for i in range(28)] for y,*_ in ROWS],
            [SEAL],TORSO,'rubber',smooth=True)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(s*u,y,d)
        for i in range(4):
            y=1.111+i*.077
            poly=[(.45,y+.050),(.92,y+.077),(1.42,y+.069),(2.07,y+.073),
                  (2.59,y+.049),(2.73,y+.019),(2.65,y-.026),(2.12,y-.061),
                  (1.60,y-.041),(1.14,y-.044),(.63,y-.014)]
            plate(K,A,flank,poly,BLUE if i%2==0 else BLUE_DARK,BLUE_EDGE,.024+i*.004,.032)
        pec=mirror([(.028,1.549),(.080,1.631),(.140,1.637),(.215,1.617),(.274,1.563),
                    (.295,1.484),(.274,1.412),(.217,1.374),(.147,1.383),
                    (.068,1.423),(.034,1.483)],s)
        plate(K,A,front,pec,SEAL,STEEL,.043,.045)
        plate(K,A,front,A.shrink(pec,.945),RED,RED_EDGE,.057,.031)
        cut=mirror([(.077,1.461),(.140,1.482),(.208,1.458),(.264,1.462)],s)
        seam(K,front,cut,.060,RED_DARK,radius=.004)
        crest=mirror([(.077,1.584),(.087,1.624),(.108,1.687),(.136,1.732),(.155,1.726),
                      (.154,1.684),(.164,1.639),(.148,1.593),(.108,1.561)],s)
        plate(K,A,front,crest,RED_DARK,RED_EDGE,.045,.031)
        seam(K,front,mirror([(.107,1.595),(.130,1.636),(.141,1.683)],s),
             .050,RED_EDGE,radius=.0034)
        skirt=mirror([(.095,1.107),(.151,1.147),(.217,1.135),(.235,1.092),(.236,1.005),
                      (.205,.987),(.163,1.023),(.130,1.001),(.102,1.022)],s)
        plate(K,A,front,skirt,GRAPHITE,STEEL,.037,.042)
        tile=mirror([(.119,1.108),(.145,1.123),(.168,1.100),(.158,1.052),(.133,1.011),
                    (.109,1.047)],s)
        plate(K,A,front,tile,BONE,BONE_EDGE,.051,.031)
        for i in range(3):
            y=1.328-i*.069
            teardrop=mirror([(.001,y+.052),(.092,y+.055),(.147,y+.019),(.142,y-.016),
                             (.112,y-.040),(.073,y-.054),(.025,y-.039),(.000,y-.017)],s)
            plate(K,A,front,teardrop,BLUE,BLUE_EDGE,.045-i*.005,.035)
    skirt=[(-.090,1.093),(0,1.182),(.090,1.093),(.071,1.021),(0,.986),(-.071,1.021)]
    plate(K,A,front,skirt,GRAPHITE,STEEL,.052,.040)
    gem=[(0,1.144),(.041,1.101),(.035,1.061),(0,1.025),(-.036,1.060),(-.041,1.100)]
    stamp(K,A,front,gem,RED_DARK,GOLD_EDGE,.061,.029)
    stamp(K,A,front,A.shrink(gem,.70),AMBER,AMBER_LIGHT,.070,.022,mat='glass')
    A.loft([(1.589,.127,.117,0,-.012),(1.635,.120,.113,0,-.012),
            (1.682,.109,.109,0,-.016)],RED_DARK,TORSO,'armor',p=.83,n=24)
    part('Red breastplates, indigo scales and pointed hip guards')


def eye(K,A,part):
    y=1.447
    def point(t,w,h):
        c=math.cos(t)
        return (w*math.sin(t)*(.98-.42*abs(c)**2),y+h*c)
    frame=[point(i*math.tau/24,.112,.178) for i in range(24)]
    for side in (-1,1):
        for i in range(4):
            offset=.061-i*.036
            x=.092 if i in (1,2) else .074
            wing=mirror([(x-.026,y+offset+.016),(x+.024,y+offset+.025),
                         (x+.057,y+offset+.023),(x+.035,y+offset-.006),
                         (x+.005,y+offset-.027)],side)
            plate(K,A,front,wing,GOLD,GOLD_EDGE,.064,.036,mat='gold')
    plate(K,A,front,frame,GRAPHITE,STEEL,.068,.045)
    plate(K,A,front,A.shrink(frame,.94),GOLD,GOLD_EDGE,.080,.034,mat='gold')
    plate(K,A,front,A.shrink(frame,.83),SEAL,STEEL,.090,.028)
    def lens(x, yy, d=0):
        push=max(0,1-(x/.104)**2-((yy-y)/.153)**2)
        return front(x,yy,d+push*.023)
    outer=[point(i*math.tau/26,.093,.147) for i in range(26)]
    plate(K,A,lens,outer,RED_DARK,RED_EDGE,.091,.028)
    plate(K,A,lens,A.shrink(outer,.87),LENS,AMBER_LIGHT,.101,.021)
    for s in (-1,1):
        for i in range(1,10):
            t=s*math.pi*i/10
            edge_x, yy=point(t,.075,.124)
            seam(K,lens,[(s*.017,y+(yy-y)*.91),(edge_x*.52,y+(yy-y)*.85),(edge_x,yy)],
                 .105,AMBER_LIGHT if i%2==0 else RED_EDGE,radius=.0027)
    pupil=[(0,y+.127),(.014,y+.075),(.021,y+.018),(.019,y-.029),
           (.012,y-.078),(0,y-.126),(-.012,y-.078),(-.019,y-.030),
           (-.021,y+.018),(-.014,y+.075)]
    stamp(K,A,lens,pupil,AMBER,GOLD_EDGE,.113,.021,refine=True)
    stamp(K,A,lens,A.shrink(pupil,.71),INK,RED_DARK,.120,.017,mat='glass',refine=True)
    part('Raised amber eye socket, radial lens and black slit')


def rear(K,A,part):
    # The backing spans both the torso lining and the undersides of the raised spine tiles.
    backing=[(-.054,1.634),(.054,1.634),(.067,1.566),(.059,1.455),(.052,1.340),
             (.047,1.245),(.044,1.130),(.049,1.015),(-.049,1.015),(-.044,1.130),
             (-.047,1.245),(-.052,1.340),(-.059,1.455),(-.067,1.566)]
    stamp(K,A,back,backing,SEAL,GRAPHITE,.029,.065,mat='rubber',refine=True)
    for s in (-1,1):
        for i in range(4):
            y=1.549-i*.109
            plate_outline=mirror([(.043,y+.044),(.118,y+.068),(.204-i*.015,y+.062),
                                 (.249-i*.015,y+.021),(.216-i*.016,y-.025),
                                 (.144,y-.063),(.055,y-.044),(.022,y-.004)],s)
            plate(K,A,back,plate_outline,RED_DARK if i==0 else BLUE,
                  RED_EDGE if i==0 else BLUE_EDGE,.044-i*.003,.041)
            seam(K,back,mirror([(.082,y+.035),(.145,y+.008),(.185-i*.011,y+.015)],s),
                 .047-i*.003,SEAL,radius=.0033)
    for i,y in enumerate((1.624,1.547,1.474,1.402,1.332,1.262,1.194,1.127,1.063)):
        tile=octagon(0,y,.047 if i<4 else .039,.030,.013)
        stamp(K,A,back,tile,GRAPHITE,STEEL,.046,.035)
        if i in (1,4,7):
            stamp(K,A,back,A.shrink(tile,.72),RED,RED_EDGE,.053,.021)
    part('Inferred rear lamellae with linked spine medallions')


def formed_horn(K,path,radii,bone):
    samples=[]
    for k,(a,b) in enumerate(zip(path,path[1:])):
        for j,scale in enumerate((.89,1.03,1.00,.96,.94)):
            t=j/5
            r=(radii[k]+(radii[k+1]-radii[k])*t)*scale
            samples.append((a.lerp(b,t),r,j))
    n=12
    rings=[]
    for i,(p,r,j) in enumerate(samples):
        before=samples[max(0,i-1)][0]
        after=samples[i+1][0] if i+1<len(samples) else path[-1]
        axis=(after-before).normalized()
        base=Vector((0,0,1))
        v=(base-axis*base.dot(axis)).normalized()
        u=axis.cross(v).normalized()
        rings.extend(p+r*(u*math.cos(j*math.tau/n)+.84*v*math.sin(j*math.tau/n)) for j in range(n))
    faces=[list(range(n-1,-1,-1))]
    tones=[BLUE_DARK]
    for k in range(len(samples)-1):
        for i in range(n):
            a=k*n+i
            b=k*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
            tones.append(BONE if k%5==1 else (BLUE if k%5==2 else BLUE_DARK))
    rings.append(path[-1])
    last=(len(samples)-1)*n
    for i in range(n):
        faces.append((last+i,last+(i+1)%n,len(rings)-1))
        tones.append(BLUE_DARK)
    K.R.closed_solid(rings,faces,tones,'steel',bone,True)


def arms(K,A,part,side,j):
    s=j['sx']
    sh,el,hand=j['sh'],j['el'],j['hand']
    arm,elbow='arm'+side,'elbow'+side
    up=arm_surface(sh,el,s,.113,.086)
    low=arm_surface(el,hand,s,.092,.108)
    shoulder_fit(K,side,j,SEAL,'rubber')
    K.sweep([sh,sh.lerp(el,.52),el],[.113,.099,.086],SEAL,arm,'rubber',segments=18)
    K.sweep([el.lerp(hand,-.068),el.lerp(hand,.36),el.lerp(hand,.68)],
            [.095,.103,.110],SEAL,elbow,'rubber',segments=18)
    for i in reversed(range(3)):
        t=.042+i*.245
        outline=[(-.84,t+.017),(-.43,t-.159),(.21,t-.246),(.88,t-.261),
                 (1.54,t-.238),(2.11,t-.139),(2.56,t+.013),(2.48,t+.204),
                 (1.96,t+.270),(1.27,t+.303),(.71,t+.245),(.11,t+.234),(-.58,t+.198)]
        plate(K,A,up,outline,SEAL,STEEL,.029-.003*i,.038,arm)
        plate(K,A,up,A.shrink(outline,.93),RED if i==0 else BLUE,
              RED_EDGE if i==0 else BLUE_EDGE,.043-.003*i,.029,arm)
    horn=[Vector((s*x,y,z)) for x,y,z in [(.456,1.555,.005),(.507,1.596,.004),
           (.547,1.660,-.007),(.551,1.718,-.023),(.535,1.773,-.030),(.502,1.824,-.023)]]
    formed_horn(K,horn,[.066,.062,.048,.034,.023,0],arm)
    for u in (-.08,.48,1.10):
        a=up(u,-.168,.032)
        b=up(u,-.226,.046)
        K.rod(a,b,.022,.007,GOLD,arm,'gold',segments=9,bevel=.002,edge=GOLD_EDGE)
    part(('Left' if s>0 else 'Right')+' horned shoulder and scalloped arm plates')

    for t in (.021,.109):
        K.band(el.lerp(hand,t),hand-el,.104,.103,.020,GRAPHITE,
               elbow,'rubber',segments=16,bevel=.002,edge=STEEL)
    guard=[(-.88,.324),(-.45,.203),(.04,.158),(.56,.229),(1.19,.098),
           (1.83,.122),(2.32,.255),(2.49,.410),(2.43,.619),(2.18,.763),
           (1.68,.853),(1.12,.880),(.64,.836),(.11,.782),(-.43,.653)]
    plate(K,A,low,guard,SEAL,STEEL,.039,.044,elbow)
    plate(K,A,low,A.shrink(guard,.92),RED,RED_EDGE,.054,.028,elbow)
    for i in range(3):
        t=.295+i*.162
        scale=[(.72,t+.034),(1.16,t-.052),(1.56,t-.091),(2.04,t-.141),
               (2.08,t-.055),(1.83,t+.057),(1.33,t+.106),(.80,t+.103)]
        plate(K,A,low,scale,RED_DARK,RED_EDGE,.062-.003*i,.023,elbow)
    seam(K,low,[(.19,.262),(.34,.393),(.44,.551),(.56,.761)],
         .059,RED_DARK,elbow,.004)
    part(('Left' if s>0 else 'Right')+' ruby bracer with raised fins')


def model(K,A,shell,part,w):
    carapace(K,A,part)
    eye(K,A,part)
    rear(K,A,part)
    for side,j in A.JOINTS.items():
        arms(K,A,part,side,j)
