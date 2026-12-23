# Olive Ranger Plate | cloth/52 | source.png and sheet.jpg
#
# Collar to sole is 806 px. Front widths are measured from the sternum
# (u=232); profile depths use the approximate body axis at u=579.
# Landmark       Sheet row   Front half-width   Profile +Z / -Z (px)
# Collar             70             32                   36 / 43
# Shoulders         140            180                   77 / 96
# Breastplate       188            110                  101 / 83
# Chest skirt       253             99                   90 / 69
# Waist             320             80                   72 / 68
# Belt              366             96                   90 / 77
# Each upper thigh  439             63                   69 / 70
# Knee              585             43                   64 / 35
# Each shin         681             43                   61 / 71
# Each boot         838             50                  118 / 71
#
# Sections below adapt the measured offsets to the 1.0 hip and 1.7
# neck. Limbs follow Citizen pivots, so sleeve and boot break heights
# follow the rig instead of the flat image. The rear closes between
# high slotted radiator housings with a plated vertical spine.
# Olive ceramic, muted yellow-green paint, charcoal textile and slate
# joint inserts. The signatures are the raised twin shoulder intakes,
# diagonally marked split pectorals, and the stepped sternum apron.

import math

from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon


COVERS = 'suit'

OLIVE = '#535f33'
FACE = '#616d3d'
LIGHT = '#717d49'
PAINT = '#8c9a56'
FADE = '#788746'
FLANK = '#47512c'
EDGE = '#363f24'
LINER = '#25282c'
CLOTH = '#303438'
RIB = '#444a4f'
BLACK = '#1b2023'
STEEL = '#535a5d'
NAVY = '#354654'

# y, half-width, front extent, rear extent. The increasing rear
# volume at the shoulder blades leaves room for the recirculator.
CHEST = [
    (1.045,.172,.121,.114), (1.115,.181,.128,.127), (1.215,.183,.129,.132),
    (1.293,.209,.147,.152), (1.385,.233,.168,.164), (1.48,.248,.192,.162),
    (1.557,.256,.177,.148), (1.63,.215,.138,.126), (1.682,.105,.087,.091),
]
PELVIS = [
    (.830,.069,.084,.088), (.891,.170,.094,.116), (.956,.192,.115,.140),
    (1.026,.195,.128,.144), (1.087,.189,.121,.135), (1.142,.177,.115,.122),
]


def sections(rows, y):
    for a, b in zip(rows, rows[1:]):
        if y <= b[0]:
            t = max(0, (y-a[0])/(b[0]-a[0]))
            return tuple(v+(w-v)*t for v,w in zip(a[1:],b[1:]))
    return rows[-1][1:]


def body(rows, sign=1, side=1):
    def surface(x, y, d):
        width, front, rear = sections(rows, y)
        depth = front if sign == 1 else rear
        # A broad sternum, with stronger falloff at the flank.
        q = min(.993, abs(x)/width)
        return Vector((side*x,y,sign*(depth*(1-q**3.3)**.41+d)))
    return surface


def ring_pos(width, front, rear, angle, power=.74):
    s,c = math.sin(angle),math.cos(angle)
    return Vector((width*math.copysign(abs(s)**power,s),0,
                   (front if c >= 0 else rear)*math.copysign(abs(c)**power,c)))


def body_sleeve(K, rows, width_power, bone, color=CLOTH):
    rings = [ [ring_pos(a,b,c,k*math.tau/32,width_power)+Vector((0,y,0))
               for k in range(32)] for y,a,b,c in rows ]
    K.solid(rings,[color],bone,'cloth',smooth=True)


def inset(poly, width):
    area = sum(a.x*b.y-b.x*a.y for a,b in zip(poly,poly[1:]+poly[:1]))
    sign = math.copysign(1,area)
    result = []
    for i,p in enumerate(poly):
        into = (p-poly[i-1]).normalized()
        away = (poly[(i+1)%len(poly)]-p).normalized()
        n1 = Vector((-into.y,into.x))*sign
        n2 = Vector((-away.y,away.x))*sign
        result.append(p+(n1+n2)*(width/max(.50,1+n1.dot(n2))))
    return result


def clipped(poly, slope, bound, keep_more):
    result = []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        va,vb = a[0].x-slope*a[0].y-bound,b[0].x-slope*b[0].y-bound
        if (va>=-1e-8 if keep_more else va<=1e-8):
            result.append(a)
        if va*vb < -1e-17:
            t = va/(va-vb)
            result.append((a[0].lerp(b[0],t),a[1].lerp(b[1],t)))
    return result


def plate(K, surface, outline, color, bone, *, at=.019, thick=.028, chamfer=.006,
          border=FLANK, wall=EDGE, mat='armor', stripe=None):
    """Form a solid rolled-edge panel, with optional color breaks in the same face."""
    poly = list(map(Vector,outline))
    face_poly = inset(poly,chamfer)
    verts,faces,colors = [],[],[]
    indices = {}

    def face(points, tone):
        ids = []
        for v in points:
            key = tuple(round(x,7) for x in v)
            if key not in indices:
                indices[key] = len(verts)
                verts.append(v)
            if not ids or ids[-1] != indices[key]:
                ids.append(indices[key])
        if len(ids)>2 and ids[-1]==ids[0]:
            ids.pop()
        if len(set(ids)) == len(ids) and len(ids)>2:
            faces.append(ids)
            colors.append(tone)

    def cap_point(p):
        return p,Vector(surface(*p,at))

    def cap_face(patch):
        if stripe is None:
            face([p[1] for p in patch],color)
            return
        slope,bands = stripe
        # Interpolate within the finished face, preserving the exact panel surface.
        rest = patch
        for limit,tone in bands:
            if not rest:
                break
            if limit is None:
                piece = rest
            else:
                piece = clipped(rest,slope,limit,False)
                rest = clipped(rest,slope,limit,True)
            face([p[1] for p in piece],tone)

    # Keep broad leaves above the textile surface when crossing a convex section.
    span = max(p.x for p in poly)-min(p.x for p in poly)
    steps = 3 if span>.083 else 1
    bottom = []
    for i in range(len(poly)):
        j = (i+1)%len(poly)
        for k in range(steps):
            t,h = k/steps,(k+1)/steps
            a,b = poly[i].lerp(poly[j],t),poly[i].lerp(poly[j],h)
            lower,upper = surface(*a,at-thick),surface(*b,at-thick)
            d = at-min(thick*.57,chamfer*1.1)
            ea,eb = surface(*a,d),surface(*b,d)
            pa,ca = cap_point(face_poly[i].lerp(face_poly[j],t))
            pb,cb = cap_point(face_poly[i].lerp(face_poly[j],h))
            cuts = []
            if stripe is not None:
                slope,bands = stripe
                lo,hi = pa.x-pa.y*slope,pb.x-pb.y*slope
                for limit,_ in bands:
                    if limit is not None and (lo-limit)*(hi-limit)<-1e-17:
                        cuts.append((limit-lo)/(hi-lo))
            face([lower,upper,eb,ea],wall)
            face([ea,eb,cb]+[ca.lerp(cb,t) for t in sorted(cuts,reverse=True)]+[ca],border)
            bottom.append(lower)
    face(bottom[::-1],wall)
    for i,j,k in tessellate_polygon([face_poly]):
        a,b,c = face_poly[i],face_poly[j],face_poly[k]
        du,dv = (b-a)/steps,(c-a)/steps
        for row in range(steps):
            for col in range(steps-row):
                p = a+du*row+dv*col
                cap_face([cap_point(p),cap_point(p+du),cap_point(p+dv)])
                if row+col < steps-1:
                    cap_face([cap_point(p+du),cap_point(p+du+dv),cap_point(p+dv)])
    K.R.closed_solid(verts,faces,colors,mat,bone,False)


def box(cx, y, half, height):
    return [(cx-half,y-height),(cx+half,y-height),(cx+half,y+height),(cx-half,y+height)]


def trace(points, center=232):
    return [((x-center)*.00216,.018+(865-y)*.00216) for x,y in points]


def banded(slope, lo, hi, base=OLIVE, light=PAINT):
    return slope,[(lo,base),(hi,light),(hi+.014,base),(hi+.025,FADE),(None,base)]


def vent(K, surface, outline, center, y0, y1, width, bone, *, at=.028, count=4):
    plate(K,surface,outline,FACE,bone,at=at,thick=.039,chamfer=.006,border=LIGHT)
    plate(K,surface,box(center,(y0+y1)/2,width,(y1-y0)/2),
          BLACK,bone,at=at+.002,thick=.011,chamfer=.003,border=EDGE,mat='rubber')
    step = (y1-y0-.008)/count
    for i in range(count):
        y = y0+.004+step*(i+.5)
        plate(K,surface,box(center,y,width-.004,step*.27),
              RIB,bone,at=at+.004,thick=.006,chamfer=.0016,border=STEEL,wall=LINER,mat='steel')


class Limb:
    """Common longitudinal surface for a lining, armour leaves and their trim."""

    def __init__(self, start, end, side, stations):
        self.origin = start
        self.length = (end-start).length
        self.axis = (end-start).normalized()
        fwd = Vector((0,0,1))
        self.front = (fwd-self.axis*self.axis.dot(fwd)).normalized()
        self.outer = self.axis.cross(self.front).normalized()*-side
        self.stations = stations

    def point(self, v, angle, depth):
        rx,rz = sections(self.stations,-v/self.length)
        q = ring_pos(rx+depth,rz+depth,rz+depth,angle,.81)
        return self.origin-self.axis*v+self.outer*q.x+self.front*q.z

    def surface(self, angle, radius):
        return lambda u,v,d: self.point(v,angle+u/radius,d)

    def lining(self, K, bone, stations, color=CLOTH, mat='cloth', blend=None):
        n = 20
        nodes = [(v,k*math.tau/n) for v in stations for k in range(n)]
        verts = [self.point(v,ang,0) for v,ang in nodes]
        faces = []
        # Mirrored frames reverse the winding.
        reverse = self.outer.cross(self.front).dot(self.axis) > 0
        faces.append(list(range(n))[::-1])
        for i in range(len(stations)-1):
            faces.extend([[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for k in range(n)])
        faces.append(list(range(len(verts)-n,len(verts))))
        if reverse:
            faces = [p[::-1] for p in faces]
        weights = bone if blend is None else [blend(v) for v,ang in nodes]
        K.R.piece(verts,faces,color,mat,weights)


def weight_between(a,b,t):
    if t <= 0:
        return {a:1.0}
    if t >= 1:
        return {b:1.0}
    return {a:1-t,b:t}


def rolling_ribs(K, limb, bone, center, positions, width, color=RIB, depth=.003, radius=.074):
    s = limb.surface(center,radius)
    for y in positions:
        plate(K,s,[(-width,y-.004),(width,y-.004),(width*.94,y+.004),(-width*.94,y+.004)],
              color,bone,at=depth,thick=.009,chamfer=.0018,border=LINER,wall=LINER,mat='rubber')


def collar(K, front, part):
    # Open dark cuff: the forward dip turns into a rigid back yoke and inner return.
    n = 28
    loops = []
    for height,rx,rz,drop in [(1.635,.099,.084,.019),(1.686,.091,.083,.013),
                             (1.751,.076,.070,.020),(1.751,.067,.062,.020),
                             (1.686,.068,.061,.008),(1.656,.076,.065,.008)]:
        loops.append([ring_pos(rx,rz,rz,i*math.tau/n,.68)+
                      Vector((0,height-drop*math.cos(i*math.tau/n),-.011)) for i in range(n)])
    K.solid(loops+[loops[0]],[LINER],'torso','rubber',smooth=True,caps=False)
    for radius,y,drop,tone in [(.003,1.752,.020,RIB),(.0025,1.711,.017,BLACK)]:
        sweep = [ring_pos(.077 if y>1.73 else .086,.071,.073,i*math.tau/n,.68)+
                 Vector((0,y-drop*math.cos(i*math.tau/n),-.011)) for i in range(n+1)]
        K.sweep(sweep,radius,tone,'torso','rubber',segments=5)
    throat = [(-.079,1.692),(-.051,1.655),(-.032,1.559),(0,1.542),(.031,1.562),
              (.052,1.651),(.079,1.691),(.052,1.705),(-.046,1.705)]
    plate(K,front,throat,NAVY,'torso',at=.014,thick=.026,border=LINER,wall=BLACK)
    for side in (1,-1):
        f = lambda x,y,d: front(x*side,y,d)
        plate(K,f,[(.024,1.538),(.061,1.54),(.099,1.576),(.117,1.620),(.104,1.681),
                   (.082,1.697),(.075,1.637),(.054,1.602),(.023,1.57)],
              RIB,'torso',at=.028,thick=.034,chamfer=.006,border=STEEL,wall=BLACK)
        plate(K,f,[(.023,1.542),(.044,1.533),(.078,1.562),(.090,1.588),(.070,1.597),(.032,1.572)],
              LINER,'torso',at=.037,thick=.018,chamfer=.004,border=RIB,wall=BLACK)
        plate(K,f,[(.037,1.600),(.054,1.607),(.057,1.637),(.046,1.63)],LIGHT,'torso',
              at=.023,thick=.015,chamfer=.002)
    part('Open neck seal and articulated throat guard')


def breast(K, part):
    front = body(CHEST)
    body_sleeve(K,CHEST,.60,'torso')
    for side in (1,-1):
        f = body(CHEST,side=side)
        # Compression seams exposed between the belt and the chest apron.
        plate(K,f,trace([(249,287),(265,302),(281,314),(282,339),(264,364),
                         (248,366),(256,348),(251,321),(232,312)]),
              LINER,'torso',at=.009,thick=.017,chamfer=.005,border=RIB,wall=BLACK,mat='cloth')
        plate(K,f,trace([(290,278),(309,260),(320,272),(309,304),(312,331),
                         (295,344),(289,322),(283,314)]),
              RIB,'torso',at=.011,thick=.019,chamfer=.005,border=LINER,wall=BLACK,mat='cloth')
        plate(K,f,trace([(251,310),(266,307),(278,320),(276,343),(263,357),(256,348)]),
              RIB,'torso',at=.015,thick=.019,chamfer=.004,border=STEEL,wall=BLACK,mat='rubber')
    plate(K,front,[(-.119,1.124),(.039,1.279),(.059,1.283),(.056,1.267),(-.085,1.121)],
          '#363c41','torso',at=.005,thick=.014,chamfer=.002,border=LINER,wall=LINER,mat='cloth')
    part('Compression suit and abdominal reinforcement')

    for side in (1,-1):
        f = body(CHEST,side=side)
        chest = trace([(242,156),(281,119),(322,107),(334,123),(343,162),(340,193),
                       (326,212),(274,213),(251,200),(238,181)])
        plate(K,f,chest,EDGE,'torso',at=.009,thick=.025,chamfer=.005,border=BLACK)
        plate(K,f,trace([(243,157),(280,125),(319,109),(331,120),(339,162),(337,190),
                         (321,208),(274,209),(251,196),(240,180)]),
              OLIVE,'torso',at=.035,thick=.035,chamfer=.010,border=LIGHT,
              stripe=banded(.71,-.981,-.953,OLIVE,PAINT))
        plate(K,f,trace([(244,181),(270,194),(303,193),(334,187),(330,201),
                         (315,213),(273,214),(254,200)]),
              FLANK,'torso',at=.040,thick=.020,chamfer=.005,border=OLIVE)
        plate(K,f,trace([(310,215),(335,198),(344,226),(335,260),(322,283),
                         (307,277),(299,251)]),
              FLANK,'torso',at=.020,thick=.027,chamfer=.007,border=OLIVE)
        plate(K,f,trace([(323,219),(331,212),(332,230),(326,251),(319,255),
                         (316,241)]),OLIVE,'torso',at=.025,thick=.018,chamfer=.004)
    plate(K,front,trace([(219,151),(246,151),(247,168),(236,187),(223,183),(217,167)]),
          FACE,'torso',at=.051,thick=.043,chamfer=.006,border=LIGHT)
    plate(K,front,trace([(232,185),(244,204),(237,220),(223,220),(220,207)]),
          RIB,'torso',at=.039,thick=.028,chamfer=.004,border=BLACK,wall=BLACK,mat='steel')
    part('Split pectorals, fixed keystone and rib wings')

    # The bottom of the cuirass is three successive hooked leaves.
    for points,tone,depth in [
        ([(151,224),(207,202),(229,220),(237,220),(260,202),(315,222),(321,246),
          (310,263),(283,259),(279,281),(258,300),(206,300),(182,281),(177,260),
          (150,264),(142,245)],FLANK,.025),
        ([(172,245),(186,238),(194,265),(209,279),(254,279),(270,265),(277,237),
          (292,244),(284,275),(268,291),(246,293),(239,287),(222,287),(215,294),
          (194,291),(181,276)],OLIVE,.039),
        ([(183,244),(197,240),(203,259),(215,268),(249,268),(262,258),(267,241),
          (280,245),(273,271),(257,285),(209,285),(192,273)],FACE,.049),
        ([(215,231),(223,215),(237,215),(248,238),(253,249),(242,264),(217,263),
          (209,253)],FACE,.064),
    ]:
        plate(K,front,trace(points),tone,'torso',at=depth,thick=.025,
              chamfer=.005,border=LIGHT,wall=EDGE)
    for x,y in [(160,252),(187,244),(268,244),(296,253)]:
        u,v=trace([(x,y)])[0]
        plate(K,front,box(u,v,.016,.015),RIB,'torso',at=.066,thick=.047,chamfer=.003,
              border=STEEL,wall=BLACK,mat='steel')
    part('Three-tier sternum apron and socket latches')
    collar(K,front,part)

    # Front and rear intake pads are two ends of one hard shoulder arch.
    for side in (1,-1):
        def arch(x, y, d):
            # t runs forward to rear around the shoulder ridge.
            angle = y/.153
            return (side*(.199+x+.025*math.cos(angle)),1.551+(.153+d)*math.cos(angle),
                    -.006+(.161+d)*math.sin(angle))

        plate(K,arch,[(-.067,-.202),(.044,-.193),(.058,-.120),(.054,.025),
                     (.038,.171),(.024,.218),(-.066,.217),(-.075,.111),(-.073,-.146)],
              LINER,'torso',at=.011,thick=.068,chamfer=.007,border=RIB,wall=BLACK,mat='rubber')
        plate(K,arch,[(-.059,-.207),(.047,-.196),(.058,-.134),(.057,.031),
                     (.047,.159),(.030,.218),(-.061,.220),(-.069,.105),(-.067,-.143)],
              OLIVE,'torso',at=.025,thick=.041,chamfer=.009,border=LIGHT)
        plate(K,arch,[(-.054,-.08),(.039,-.083),(.048,-.045),(.046,.032),
                     (.035,.061),(-.055,.057)],
              FACE,'torso',at=.034,thick=.019,chamfer=.007,border=OLIVE)
        for rows in [
            ([(-.048,.104),(.040,.105),(.043,.191),(.029,.214),(-.051,.212)],.125,.202,.034,2),
            ([(-.049,-.206),(.034,-.201),(.043,-.104),(-.052,-.102)],-.197,-.112,.031,2),
        ]:
            outline,lo,hi,width,n = rows
            vent(K,arch,outline,-.004,lo,hi,width,'torso',at=.036,count=n)
        f = body(CHEST,-1,side)
        plate(K,f,[(.088,1.635),(.119,1.675),(.173,1.658),(.231,1.624),
                   (.256,1.534),(.250,1.424),(.221,1.337),(.177,1.274),(.106,1.330),
                   (.063,1.401),(.073,1.496)],
              OLIVE,'torso',at=.033,thick=.041,chamfer=.010,border=FACE)
        plate(K,f,[(.073,1.618),(.095,1.622),(.116,1.553),(.142,1.433),
                   (.196,1.355),(.177,1.304),(.135,1.325),(.092,1.414)],
              FACE,'torso',at=.046,thick=.032,chamfer=.006,border=LIGHT)
        plate(K,f,[(.140,1.663),(.214,1.675),(.239,1.62),(.249,1.493),
                   (.233,1.464),(.153,1.459),(.137,1.508)],
              FLANK,'torso',at=.063,thick=.057,chamfer=.008,border=EDGE)
        vent(K,f,[(.142,1.626),(.151,1.661),(.213,1.668),(.232,1.625),
                  (.239,1.512),(.224,1.484),(.155,1.478),(.142,1.511)],
             .186,1.499,1.604,.030,'torso',at=.083,count=5)
        plate(K,f,[(.152,1.646),(.162,1.658),(.212,1.664),(.223,1.645),(.225,1.62),
                   (.151,1.613)],FACE,'torso',at=.089,thick=.018,chamfer=.004,border=LIGHT)
        plate(K,f,[(.038,1.335),(.077,1.370),(.119,1.317),(.162,1.286),(.144,1.183),
                   (.111,1.136),(.086,1.162),(.093,1.238),(.049,1.29)],
              LINER,'torso',at=.013,thick=.023,chamfer=.005,border=RIB,wall=BLACK,mat='cloth')
        plate(K,f,[(.104,1.291),(.149,1.312),(.175,1.279),(.169,1.204),(.144,1.187),
                   (.149,1.25)],RIB,'torso',at=.013,thick=.022,chamfer=.004,border=LINER,
              wall=BLACK,mat='cloth')
        part(('Left' if side==1 else 'Right')+' shoulder arch and rear air housing')

    rear = body(CHEST,-1)
    plate(K,rear,[(-.06,1.659),(.06,1.659),(.073,1.609),(.065,1.481),(.037,1.414),
                  (-.037,1.414),(-.065,1.481),(-.073,1.609)],
          OLIVE,'torso',at=.060,thick=.069,chamfer=.008,border=FLANK)
    plate(K,rear,[(-.043,1.629),(.044,1.629),(.055,1.591),(.049,1.500),(.035,1.477),
                  (-.036,1.477),(-.049,1.502),(-.054,1.589)],
          FACE,'torso',at=.075,thick=.028,chamfer=.005,border=LIGHT)
    for side in (1,-1):
        f = body(CHEST,-1,side)
        plate(K,f,[(.003,1.546),(.014,1.557),(.026,1.567),(.029,1.557),(.021,1.549),
                   (.029,1.542),(.022,1.524),(.003,1.512),(.005,1.526),(.016,1.536)],
              EDGE,'torso',at=.079,thick=.009,chamfer=.0008,border=EDGE,wall=EDGE)
    vent(K,rear,[(-.046,1.474),(.046,1.474),(.055,1.451),(.043,1.393),(.026,1.364),
                 (-.026,1.364),(-.043,1.393),(-.055,1.451)],
         0,1.389,1.456,.025,'torso',at=.039,count=4)
    plate(K,rear,[(-.025,1.374),(.025,1.374),(.026,1.14),(-.026,1.14)],
          LINER,'torso',at=.023,thick=.030,chamfer=.004,border=RIB,wall=BLACK,mat='rubber')
    for y in (1.175,1.218,1.261,1.304,1.347):
        plate(K,rear,box(0,y,.018,.018),RIB,'torso',at=.027,thick=.013,chamfer=.0025,
              border=STEEL,wall=BLACK,mat='rubber')
    part('Rear closure, angular insignia and louvered spine')


def waist(K, part):
    body_sleeve(K,PELVIS,.78,'hips',LINER)

    def belt(u,y,d):
        x,front,rear = sections(PELVIS,y)
        return ring_pos(x+d,front+d,rear+d,u/.155,.73)+Vector((0,y,0))

    for a,b in [(-.489,-.244),(-.244,0),(0,.244),(.244,.489)]:
        plate(K,belt,[(a,1.05),(b,1.05),(b,1.116),(a,1.116)],
              EDGE,'hips',at=.013,thick=.024,chamfer=.005,border=FLANK,wall=LINER,mat='rubber')
    for z in (1,-1):
        f = body(PELVIS,z)
        plate(K,f,[(-.069,1.090),(.069,1.090),(.092,1.048),(.076,.962),(.043,.873),
                   (-.035,.873),(-.062,.918),(-.089,1.043)],
              FLANK,'hips',at=.034,thick=.039,chamfer=.008,border=LIGHT)
        plate(K,f,[(-.032,1.102),(.034,1.102),(.054,1.064),(.052,1.002),(.034,.918),
                   (.022,.889),(-.029,.889),(-.045,.941),(-.048,1.026)],
              FACE,'hips',at=.050,thick=.033,chamfer=.006,border=OLIVE)
        for y,a,b,c in [(1.066,.034,.029,OLIVE),(1.015,.037,.042,LIGHT),
                          (.975,.030,.031,FACE),(.930,.024,.020,FLANK)]:
            plate(K,f,[(-a,y-.017),(a,y-.017),(b,y+.018),(-b,y+.018)],
                  c,'hips',at=.056,thick=.015,chamfer=.004,border=OLIVE)
    for sign in (1,-1):
        for start,end in [(.073,.145),(.150,.240),(.246,.329),(.336,.422)]:
            a,b = sign*start,sign*end
            plate(K,belt,[(a,1.034),(b,1.051),(b,1.127),(a,1.106)],
                  OLIVE,'hips',at=.025,thick=.033,chamfer=.007,border=LIGHT)
        for u in (.080,.234,.356,.416):
            plate(K,belt,box(sign*u,1.080,.011,.026),LINER,'hips',
                  at=.034,thick=.017,chamfer=.0028,border=STEEL,wall=BLACK,mat='steel')
    part('Independent belt links and overlapping hip closure')


def sleeve_arms(K, part, side, j):
    a,e = 'arm'+side,'elbow'+side
    label = 'Left' if side=='L' else 'Right'
    s = j['sx']
    sh,el,hand = j['sh'],j['el'],j['hand']
    upper = Limb(sh,el,s,[(-.18,.052,.055),(-.07,.078,.083),(.14,.091,.095),
                           (.38,.088,.093),(.60,.083,.082),(.82,.073,.065),(1.08,.060,.059)])
    fore = Limb(el,hand,s,[(-.14,.059,.059),(.06,.060,.062),(.25,.075,.072),
                           (.44,.082,.075),(.66,.068,.065),(.88,.053,.052),(1.07,.048,.044)])
    upper.lining(K,a,[.056,.026,-.040,-.108,-.181,-.245,-.296,-.331],
                 blend=lambda v: weight_between(a,e,(-v-.276)/.064))
    fore.lining(K,e,[.042,.017,-.021,-.074,-.135,-.192,-.248,-.305,-.347],
                blend=lambda v: weight_between(a,e,(.036-v)/.078))
    for angle in (0,math.pi):
        rolling_ribs(K,fore,e,angle,[+.014,+.001,-.013,-.026,-.039],.043)
    for angle in (math.pi/2,-math.pi/2):
        f = fore.surface(angle,.063)
        plate(K,f,[(-.027,.014),(-.016,.031),(.014,.029),(.026,.016),(.027,-.015),
                   (.012,-.033),(-.014,-.032),(-.028,-.015)],
              LINER,e,at=.007,thick=.019,chamfer=.004,border=RIB,wall=BLACK,mat='rubber')
    part(label+' flexible arm sleeves and rolled elbow')

    # Shoulder shell starts above the ball and wraps across the side break.
    cap = upper.surface(1.52,.114)
    outline = [(-.108,.020),(-.070,.061),(-.026,.082),(.036,.065),(.105,.023),
               (.108,-.058),(.075,-.123),(.027,-.145),(-.050,-.145),(-.098,-.108)]
    plate(K,cap,outline,FLANK,a,at=.028,thick=.041,chamfer=.012,border=FACE)
    plate(K,cap,[(-.098,.017),(-.061,.053),(-.021,.073),(.033,.057),(.093,.017),
                 (.099,-.053),(.067,-.114),(.024,-.136),(-.047,-.135),(-.089,-.102)],
          OLIVE,a,at=.038,thick=.027,chamfer=.010,border=LIGHT)
    plate(K,cap,[(-.051,.014),(-.022,.045),(.023,.033),(.056,.006),(.055,-.056),
                 (.027,-.116),(-.022,-.118),(-.047,-.080)],
          EDGE,a,at=.047,thick=.020,chamfer=.005,border=FACE)
    plate(K,cap,[(-.039,.012),(-.019,.034),(.023,.022),(.043,-.001),(.040,-.056),
                 (.021,-.092),(-.018,-.096),(-.035,-.069)],
          FACE,a,at=.058,thick=.023,chamfer=.007,border=LIGHT)
    plate(K,cap,box(.004,-.097,.027,.024),BLACK,a,at=.054,thick=.017,
          chamfer=.003,border=FLANK,wall=BLACK,mat='rubber')
    for y in (-.110,-.098,-.086):
        plate(K,cap,box(.004,y,.021,.004),RIB,a,at=.057,thick=.008,
              chamfer=.0015,border=STEEL,wall=BLACK,mat='steel')
    for angle in (.045,3.09):
        f = upper.surface(angle,.089)
        plate(K,f,[(-.059,-.018),(-.038,.029),(-.015,.054),(.018,.038),(.044,.011),
                   (.047,-.051),(.020,-.094),(-.017,-.102),(-.047,-.077)],
              FACE,a,at=.035,thick=.043,chamfer=.008,border=LIGHT,wall=EDGE)
        plate(K,f,[(-.045,-.018),(-.027,.024),(-.011,.039),(.017,.024),(.031,.007),
                   (.032,-.044),(.012,-.077),(-.016,-.081),(-.030,-.061)],
              OLIVE,a,at=.040,thick=.015,chamfer=.004,border=FACE)
    for angle in (.41,2.52):
        f = upper.surface(angle,.086)
        plate(K,f,[(-.069,-.091),(-.026,-.105),(.038,-.102),(.066,-.136),
                   (.056,-.245),(.026,-.288),(-.044,-.276),(-.067,-.235)],
              OLIVE,a,at=.024,thick=.032,chamfer=.010,border=FACE,
              stripe=banded(.57,.096,.116,OLIVE,FADE))
        plate(K,f,[(-.059,-.232),(-.041,-.251),(.029,-.266),(.051,-.244),
                   (.049,-.267),(.026,-.290),(-.043,-.281),(-.061,-.261)],
              FLANK,a,at=.028,thick=.017,chamfer=.005,border=OLIVE)
    part(label+' raised shoulder shield and wrapped biceps')

    # Tall gauntlet leaves articulate around the undercut elbow.
    for angle in (0,1.57,3.14,4.65):
        f = fore.surface(angle,.075)
        if angle==1.57:
            vent(K,f,[(-.056,-.042),(-.024,-.029),(.044,-.052),(.058,-.101),
                      (.048,-.248),(.029,-.290),(-.030,-.295),(-.047,-.251)],
                 .004,-.266,-.172,.018,e,at=.021,count=4)
        else:
            plate(K,f,[(-.049,-.060),(-.021,-.037),(.034,-.052),(.055,-.079),
                       (.052,-.206),(.037,-.283),(.023,-.304),(-.037,-.290),
                       (-.052,-.242),(-.059,-.143)],
                  OLIVE if angle!=0 else FACE,e,at=.020,thick=.029,chamfer=.007,border=LIGHT,
                  stripe=banded(.26,.061,.079,OLIVE,FADE) if angle==3.14 else None)
        if angle in (0,3.14):
            plate(K,f,[(-.034,-.092),(-.016,-.070),(.027,-.082),(.039,-.113),
                       (.030,-.168),(.010,-.188),(-.034,-.169),(-.043,-.142)],
                  FACE,e,at=.033,thick=.022,chamfer=.007,border=FLANK)
            plate(K,f,[(-.026,-.198),(.015,-.196),(.030,-.215),(.023,-.274),
                       (-.025,-.273),(-.034,-.236)],
                  FACE,e,at=.024,thick=.016,chamfer=.004,border=OLIVE)
    for angle in (0,math.pi):
        rolling_ribs(K,fore,e,angle,[-.302,-.313,-.324,-.334],.043,radius=.061)
    part(label+' tapered forearm gauntlet and wrist seal')

    if side=='R':
        gripping_glove(K,e,hand)
        part('Right armored glove with closed socket grip')
        return

    # The relaxed hand has a powered shell on the lateral face.
    palm = Limb(hand,hand+Vector((-s*.018,-.111,.008)),s,
                [(-.3,.042,.041),(0,.047,.044),(.44,.046,.052),(.84,.039,.046),(1,.034,.040)])
    palm.lining(K,e,[.029,0,-.047,-.081,-.111],LINER,'rubber')
    dorsal = palm.surface(1.58,.052)
    plate(K,dorsal,[(-.052,-.019),(-.037,.012),(.032,.010),(.049,-.015),
                    (.045,-.073),(.028,-.094),(-.034,-.095),(-.051,-.073)],
          OLIVE,e,at=.011,thick=.019,chamfer=.006,border=LIGHT)
    plate(K,dorsal,[(-.020,-.009),(.016,-.009),(.025,-.025),(.016,-.050),
                    (-.020,-.050),(-.026,-.036)],
          FACE,e,at=.017,thick=.013,chamfer=.004,border=EDGE)
    for i, z in enumerate((-.041,-.014,.015,.042)):
        root = hand+Vector((-s*.009,-.091,z))
        length = (.075,.087,.095,.084)[i]
        pips = [root+Vector((-s*l,-length*t,.010*t))
                for l,t in [(0,0),(.006,.32),(.021,.66),(.039,.89),(.054,1)]]
        rad = (.012,.014,.0145,.013)[i]
        K.sweep(pips,[rad,rad,rad*.91,rad*.77,rad*.61],LINER,e,'leather',segments=8)
        for idx in (1,2,3):
            K.ball(pips[idx]+Vector((s*.004,.002,0)),(rad*.88,rad*.75,rad*1.02),
                   RIB,e,'rubber',segments=8,rings=5)
    thumb = [hand+Vector((-s*x,y,z)) for x,y,z in [(.023,-.026,.021),(.045,-.046,.044),
                                                   (.058,-.076,.057),(.061,-.102,.052),
                                                   (.057,-.113,.048)]]
    K.sweep(thumb,[.022,.019,.016,.014,.008],LINER,e,'leather')
    K.ball(thumb[2]+Vector((s*.005,.004,0)),(.014,.017,.014),RIB,e,'rubber',segments=8,rings=5)
    part(label+' armored glove with jointed digits')


def gripping_glove(K, bone, hand):
    # The weapon socket is attached to the forearm bone and uses intrinsic XYZ.
    center = hand+Vector((0,-.062,.016))
    wrist_pose = Matrix.Rotation(.90,3,'X') @ Matrix.Rotation(.42,3,'Z')

    def point(x,y,z):
        return center+wrist_pose@Vector((x,y,z))

    palm_sections = [
        [(-.025,-.042),(.023,-.051),(.035,-.044),(.031,-.030),(-.014,-.026),(-.027,-.029)],
        [(-.037,-.049),(.026,-.057),(.040,-.041),(.039,-.025),(-.020,-.024),(-.031,-.028)],
        [(-.040,-.044),(.031,-.054),(.043,-.042),(.037,-.024),(-.023,-.024),(-.039,-.030)],
        [(-.035,-.034),(.025,-.042),(.036,-.038),(.031,-.027),(-.024,-.025),(-.034,-.027)],
    ]
    rings = [[point(x,y,z) for x,z in cross] for y,cross in
             zip((-.054,-.029,.036,.060),palm_sections)]
    K.solid(rings,[LINER],bone,'leather',smooth=True)
    K.sweep([hand+Vector((0,.019,0)),hand,point(.007,.010,-.060),point(.002,.015,-.046)],
            [(.039,.038),(.039,.039),(.035,.040),(.034,.037)],LINER,bone,'rubber',segments=10)

    def dorsal(u,v,d):
        return point(u,v,-.051-d)

    plate(K,dorsal,[(-.036,-.026),(-.021,-.049),(.023,-.049),(.043,-.027),(.044,.028),
                    (.022,.051),(-.019,.048),(-.039,.025)],
          OLIVE,bone,at=.012,thick=.029,chamfer=.007,border=LIGHT)
    plate(K,dorsal,[(-.018,-.009),(.014,-.013),(.026,.004),(.020,.029),(-.015,.031),(-.023,.013)],
          FACE,bone,at=.017,thick=.014,chamfer=.004,border=FLANK)

    for y,spread,r in [(.041,1.15,.014),(.015,1.03,.015),(-.013,1,.0147),(-.040,1.16,.0130)]:
        # The inner radius stays open at the .021 handle across the wrist poses.
        finger = [point(x*spread,y+offset,z) for x,offset,z in
                  [(.023,-.002,-.039),(.036,0,-.026),(.038,0,-.005),
                   (.035,-.002,.016),(.022,-.005,.032),(.003,-.007,.035),
                   (-.018,-.006,.028),(-.029,-.005,.018)]]
        K.sweep(finger,[r*.94,r,r,r*.97,r*.86,r*.80,r*.75,r*.50],
                CLOTH,bone,'leather',segments=8)
        for i in (2,4):
            outer = Vector((.007,.003,.005))
            K.sweep([finger[i-1].lerp(finger[i],.75)+wrist_pose@outer,
                     finger[i]+wrist_pose@outer,
                     finger[i].lerp(finger[i+1],.30)+wrist_pose@outer],
                    [r*.83,r*.89,r*.80],RIB,bone,'rubber',segments=7)

    thumb = [point(x,y,z) for x,y,z in [(-.025,.037,-.038),(-.045,.059,-.022),
             (-.047,.064,.003),(-.039,.055,.022),(-.023,.039,.032),(-.009,.029,.034)]]
    K.sweep(thumb,[.016,.021,.019,.017,.014,.009],LINER,bone,'leather',segments=9)

    def thumb_tip(u,v,d):
        return point(-.017+u*.86-v*.38,.035+v*.91,.042+u*.35+d)

    plate(K,thumb_tip,[(-.014,-.011),(-.006,-.018),(.009,-.016),(.014,-.006),
                       (.012,.010),(-.002,.015),(-.012,.009)],
          FACE,bone,at=.001,thick=.009,chamfer=.0025,border=LIGHT)


def sleeve_legs(K, part, side, j):
    a,b = 'leg'+side,'knee'+side
    label = 'Left' if side=='L' else 'Right'
    s = j['sx']
    hip,knee,ankle = j['hip'],j['knee'],j['ankle']
    thigh = Limb(hip,knee,s,[(-.19,.069,.076),(-.11,.084,.096),(0,.105,.117),
                            (.23,.110,.121),(.46,.098,.108),(.72,.079,.087),(1.13,.064,.064)])
    calf = Limb(knee,ankle,s,[(-.18,.066,.070),(0,.071,.076),(.22,.091,.101),
                             (.38,.096,.111),(.57,.083,.095),(.79,.071,.072),(1.12,.059,.058)])
    thigh.lining(K,a,[.070,.044,.003,-.081,-.168,-.265,-.368,-.424,-.473],
                 blend=lambda v: weight_between(a,b,(-v-.388)/.100))
    calf.lining(K,b,[.059,.010,-.047,-.104,-.169,-.231,-.304,-.383,-.435],
                blend=lambda v: weight_between(a,b,(.048-v)/.095))
    for angle in (-.63,-2.4):
        f = thigh.surface(angle,.081)
        plate(K,f,[(-.034,.008),(.031,.023),(.056,-.044),(.044,-.181),(.033,-.283),
                   (-.020,-.315),(-.047,-.221),(-.056,-.099)],
              LINER,a,at=.013,thick=.022,chamfer=.006,border=RIB,wall=BLACK,mat='cloth')
        for y in (-.095,-.142,-.189,-.236):
            plate(K,f,[(-.027,y-.014),(.033,y-.022),(.034,y+.012),(-.027,y+.020)],
                  CLOTH,a,at=.019,thick=.013,chamfer=.003,border=RIB,wall=LINER,mat='cloth')
    part(label+' hip flex lining and inner-thigh seams')

    for angle,mode in ((.60,'front'),(1.58,'outer'),(2.58,'rear')):
        f = thigh.surface(angle,.100)
        if mode=='outer':
            outline=[(-.048,.027),(-.006,.067),(.041,.042),(.058,-.055),(.058,-.235),
                     (.044,-.330),(.021,-.397),(-.023,-.404),(-.049,-.352),(-.060,-.187)]
        else:
            outline=[(-.053,.006),(-.006,.038),(.041,.022),(.056,-.057),(.054,-.247),
                     (.045,-.326),(.023,-.373),(-.030,-.381),(-.050,-.337),(-.057,-.259),
                     (-.047,-.190),(-.055,-.098)]
        paint = banded(.62,.078,.100,OLIVE,PAINT) if mode!='outer' else None
        plate(K,f,outline,OLIVE,a,at=.023,thick=.035,chamfer=.009,border=LIGHT,stripe=paint)
        if mode=='outer':
            plate(K,f,[(-.035,-.112),(.027,-.105),(.041,-.142),(.033,-.305),(.018,-.339),
                       (-.021,-.339),(-.040,-.303)],
                  FACE,a,at=.031,thick=.018,chamfer=.005,border=OLIVE,
                  stripe=banded(.45,.088,.11,FACE,FADE))
            plate(K,f,[(-.022,-.326),(.023,-.326),(.036,-.344),(.026,-.376),
                       (-.029,-.377),(-.035,-.354)],OLIVE,a,at=.038,thick=.019,chamfer=.005,border=LIGHT)
            for u,v in [(-.022,-.139),(.025,-.144),(-.018,-.309),(.018,-.305)]:
                plate(K,f,box(u,v,.004,.003),LIGHT,a,at=.033,thick=.009,
                      chamfer=.001,border=FLANK)
        else:
            plate(K,f,[(-.045,-.307),(-.026,-.287),(.025,-.291),(.047,-.314),(.039,-.358),
                       (.020,-.382),(-.025,-.385),(-.042,-.364)],
                  FLANK,a,at=.031,thick=.021,chamfer=.006,border=FACE)
    part(label+' split thigh fauld')

    # Dark hinges enclose the joint, and the fixed shin carries the floating patella.
    kneef = calf.surface(0,.076)
    kneed = calf.surface(math.pi,.078)
    for f in (kneef,kneed):
        plate(K,f,[(-.058,.044),(-.036,.065),(.036,.065),(.059,.046),(.061,-.049),
                   (.041,-.080),(-.041,-.080),(-.061,-.047)],
              BLACK,b,at=.009,thick=.021,chamfer=.005,border=RIB,wall=BLACK,mat='rubber')
    rolling_ribs(K,calf,b,math.pi,[.048,.031,.014,-.003,-.020,-.037,-.054,-.071],.047,
                 depth=.014,radius=.078)
    rolling_ribs(K,calf,b,0,[.055,.040,.025,-.063,-.081,-.097],.039,depth=.014,radius=.076)
    plate(K,kneef,[(-.053,.015),(-.027,.041),(.027,.038),(.054,.016),(.060,-.030),
                   (.046,-.101),(.022,-.115),(-.025,-.115),(-.046,-.098),(-.062,-.029)],
          FLANK,b,at=.041,thick=.050,chamfer=.010,border=LIGHT)
    plate(K,kneef,[(-.040,.009),(-.022,.028),(.023,.027),(.041,.007),(.047,-.024),
                   (.037,-.071),(.021,-.089),(-.020,-.089),(-.040,-.052)],
          OLIVE,b,at=.051,thick=.024,chamfer=.010,border=FACE,
          stripe=(.25,[(-.003,OLIVE),(.014,LIGHT),(None,OLIVE)]))
    for side_angle in (math.pi/2,-math.pi/2):
        out = Vector((s*math.copysign(1,side_angle),0,0))
        k = calf.point(.004,side_angle,.011)
        K.rod(k-out*.013,k+out*.009,.034,.031,LINER,b,'rubber',segments=12)
        K.rod(k+out*.008,k+out*.013,.019,.019,RIB,b,'steel',segments=10,bevel=.0015)
        K.rod(k+out*.012,k+out*.016,.007,.007,STEEL,b,'steel',segments=8,bevel=.001)
    part(label+' ribbed knee hinge and beveled patella')

    for angle in (.05,1.51,3.13,4.59):
        f = calf.surface(angle,.078)
        if angle==1.51:
            vent(K,f,[(-.051,-.074),(-.029,-.053),(.035,-.063),(.058,-.097),
                      (.051,-.244),(.036,-.347),(.009,-.397),(-.041,-.382),(-.048,-.323),
                      (-.049,-.193)],0,-.359,-.236,.017,b,at=.020,count=5)
            plate(K,f,[(-.047,-.099),(-.028,-.062),(.032,-.079),(.045,-.108),
                       (.050,-.171),(.034,-.196),(.008,-.236),(-.026,-.206),(-.046,-.163)],
                  OLIVE,b,at=.035,thick=.032,chamfer=.008,border=FACE,
                  stripe=banded(.53,.071,.085,OLIVE,LIGHT))
        else:
            outline = [(-.057,-.070),(-.034,-.080),(.028,-.081),(.051,-.064),(.061,-.112),
                       (.047,-.185),(.039,-.279),(.043,-.368),(.029,-.393),(-.039,-.390),
                       (-.056,-.363),(-.051,-.300),(-.050,-.204),(-.062,-.129)]
            plate(K,f,outline,OLIVE,b,at=.023,thick=.035,chamfer=.008,border=LIGHT,
                  stripe=banded(.50,.115,.140,OLIVE,LIGHT) if angle!=4.59 else None)
            if angle==3.13:
                plate(K,f,[(-.051,-.069),(-.030,-.081),(.030,-.080),(.052,-.067),
                           (.054,-.125),(.036,-.164),(-.028,-.165),(-.054,-.136)],
                      FACE,b,at=.037,thick=.027,chamfer=.008,border=LIGHT,
                      stripe=banded(.42,.043,.057,FACE,FADE))
            if angle in (.05,3.13):
                plate(K,f,[(-.025,-.349),(.013,-.348),(.021,-.368),(.009,-.380),(-.026,-.378)],
                      FACE,b,at=.028,thick=.015,chamfer=.004,border=FLANK)
                for u in (-.027,.023):
                    plate(K,f,box(u,-.331,.003,.010),LIGHT,b,at=.025,thick=.010,
                          chamfer=.001,border=FLANK)
    for angle in (0,math.pi):
        rolling_ribs(K,calf,b,angle,[-.382,-.394,-.407,-.419],.040,radius=.061)
    part(label+' divided greave and ankle bellows')

    # Boot sole shares the Citizen ankle transform and reaches forward into a low toe box.
    x = ankle.x
    foot = [(-.073,-.117),(-.096,-.079),(-.084,.045),(-.103,.141),(-.096,.201),
            (-.065,.231),(.065,.231),(.103,.203),(.110,.153),(.089,.046),(.089,-.088),
            (.063,-.126),(-.049,-.126)]
    rings = [[(x+u*scale,y,z*scale) for u,z in foot]
             for y,scale in [(.014,.98),(.025,1.035),(.049,1.02),(.064,.96)]]
    K.solid(rings,[BLACK,LINER,BLACK,LINER],b,'rubber')
    rings = [[(x+u*scale,y,z*reach+move) for u,z in foot]
             for y,scale,reach,move in [(.039,.95,.97,0),(.081,.99,.96,0),
                                         (.123,.84,.68,-.010),(.156,.61,.39,-.022)]]
    K.solid(rings,[LINER],b,'leather',smooth=True)

    def boot(u,z,d):
        # A rising instep and a flattened toe are reflected in the side view.
        h = .180 - .46*z - .065*abs(u)
        return (x+u,h+d,z)

    boot_toe(K,b,x)
    plate(K,boot,[(-.075,-.001),(-.055,-.034),(.060,-.035),(.080,-.019),(.089,.034),
                  (.071,.070),(-.066,.069),(-.082,.042)],
          FACE,b,at=.013,thick=.062,chamfer=.010,border=LIGHT)
    plate(K,boot,[(-.078,-.102),(-.059,-.117),(.053,-.117),(.082,-.097),(.084,-.061),
                  (.049,-.049),(-.053,-.053),(-.078,-.064)],
          OLIVE,b,at=-.065,thick=.099,chamfer=.009,border=LIGHT)
    for direction in (1,-1):
        f = lambda z,y,d: (x+direction*(.083+.017*max(0,z)/.20+d),y,z)
        plate(K,f,[(-.121,.034),(-.104,.107),(-.066,.137),(-.022,.111),(.007,.077),
                   (-.003,.030),(-.024,.016),(-.108,.016)],
              OLIVE,b,at=.008,thick=.026,chamfer=.006,border=FACE)
        plate(K,f,box(-.084,.046,.006,.020),FLANK,b,at=.011,thick=.010,chamfer=.002,border=OLIVE)
    part(label+' split-toe boot, heel clamp and tread')


def boot_toe(K,bone,center):
    # One closed shell forms the crown, rolled lower rim and full-height toe wall.
    # The black tread remains visibly recessed beneath it all the way around.
    stations = [( .079,.082,.159),(.104,.096,.156),(.155,.111,.138),
                (.200,.108,.115),(.223,.095,.098),(.245,.069,.078)]
    verts,faces,colors = [],[],[]
    for z,w,h in stations:
        mark = -.022+.28*(z-.079)
        outline = [(-.82*w,.032),(-.97*w,.041),(-w,.053),(-w,h-.035),(-.84*w,h-.015),
                   (-.56*w,h-.004),(mark-.014,h),(mark+.006,h+.002),(mark+.018,h+.001),
                   (.60*w,h-.004),(.86*w,h-.015),(w,h-.035),(w,.053),(.97*w,.041),
                   (.82*w,.032)]
        verts.extend((center+x,y,z) for x,y in outline)
    n = len(outline)
    across = [FLANK,EDGE,OLIVE,FACE,OLIVE,OLIVE,LIGHT,FADE,OLIVE,OLIVE,FACE,
              OLIVE,EDGE,FLANK,EDGE]
    faces.append(list(range(n))[::-1])
    colors.append(EDGE)
    for i in range(len(stations)-1):
        for k in range(n):
            a,b = i*n+k,i*n+(k+1)%n
            faces.append([a,b,b+n,a+n])
            colors.append(across[k] if i!=len(stations)-2 else
                          (LIGHT if 4<=k<=9 else FLANK))
    toe = len(verts)-n
    # The lower vertical face is a quadrilateral rail around the leading edge.
    cut_y = .050
    inner_x = .97*stations[-1][1]
    front_z = stations[-1][0]+.002
    start = len(verts)
    verts.extend([(center-inner_x,cut_y,front_z),(center+inner_x,cut_y,front_z)])
    faces.extend([[toe+k for k in range(3,12)]+[start+1,start],
                  [toe,toe+1,toe+2,toe+3,start,start+1,toe+11,toe+12,toe+13,toe+14]])
    colors.extend([FACE,OLIVE])
    K.R.closed_solid(verts,faces,colors,'armor',bone,False)


def model(K, A, shell, part, w):
    breast(K,part)
    waist(K,part)
    for side,j in A.JOINTS.items():
        sleeve_arms(K,part,side,j)
        sleeve_legs(K,part,side,j)
