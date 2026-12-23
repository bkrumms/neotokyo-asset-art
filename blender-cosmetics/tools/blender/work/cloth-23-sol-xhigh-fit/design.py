"""Gunmetal Carapace, cloth/23. Front/profile cross sections at the Citizen fit:
    belt       y 1.03, half width .213, front .163, rear .158
    inset      y 1.23, half width .212, front .171, rear .164
    chest      y 1.46, half width .285, front .203, rear .186
    collar     y 1.66, half width .118, front .113, rear .128
The dorsal view closes with two swept plates and a segmented central buckle.
Proportion cues are the broad striped gunmetal breastplate, swept segmented
shoulders with inset cyan triangles, and the central graphite stomach guard.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS = 'torso'
TORSO = 'torso'
INK = '#20262e'
SEAL = '#2e3640'
GRAPHITE = '#4a5156'
GUNMETAL = '#5d666d'
STEEL = '#7a909d'
SILVER = '#9baab1'
NAVY = '#323d59'
NAVY_EDGE = '#505e78'
CYAN = '#52c6ce'
CYAN_DARK = '#2e737c'
ROWS = [(1.003,.208,.156,.157),(1.071,.212,.161,.163),(1.158,.202,.164,.163),
        (1.254,.207,.173,.166),(1.337,.241,.183,.174),(1.414,.276,.202,.187),
        (1.489,.293,.201,.188),(1.556,.270,.169,.169),(1.615,.207,.141,.151),
        (1.670,.115,.108,.122)]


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


def screw(K, surf, x, y, offset, size=.009, bone=TORSO):
    K.rod(surf(x, y, offset - .063), surf(x, y, offset + .002), size, size,
          INK, bone, 'steel', segments=8, bevel=.001)
    K.rod(surf(x, y, offset + .001), surf(x, y, offset + .004), size * .58, size * .50,
          STEEL, bone, 'steel', segments=7, bevel=.001)


def arm_surface(a, b, side, r0, r1):
    axis = (b - a).normalized()
    front = (Vector((0, 0, 1)) - axis * axis.z).normalized()
    outward = front.cross(axis) * side

    def surf(u, t, d=0):
        radius = r0 + (r1-r0) * t + d
        return a.lerp(b, t) + radius * (front * math.cos(u) + outward * math.sin(u))
    return surf


def steel_plate(K,A,surf,poly,color,edge,top,thick=.026,bone=TORSO):
    stamp(K,A,surf,poly,color,edge,top,thick,bone,'steel',refine=True)


def liner(K,A,part):
    K.solid([[body(i*math.tau/28,y,-.006) for i in range(28)] for y,*_ in ROWS],
            [NAVY],TORSO,'cloth',smooth=True)
    for s in (-1,1):
        def flank(u,y,d=0):
            return body(u*s,y,d)
        ribs = [(.77,1.395),(1.22,1.440),(2.00,1.424),(2.49,1.371),(2.54,1.307),
                (2.21,1.233),(2.09,1.146),(1.69,1.098),(1.13,1.130),
                (.75,1.187),(.74,1.274)]
        stamp(K,A,flank,ribs,NAVY,NAVY_EDGE,.011,.028,mat='cloth',refine=True)
        for u in (1.02,1.54,2.19):
            seam(K,flank,[(u-.28,1.392),(u-.04,1.345),(u+.10,1.274),
                          (u+.06,1.198),(u+.010,1.146)],.013,SEAL,radius=.003)
        belt = [(.16,1.058),(.67,1.092),(1.33,1.140),(1.89,1.150),
                (2.52,1.105),(3.18,1.073),(3.14,1.020),(2.59,1.044),
                (1.98,1.057),(1.39,1.057),(.84,1.016),(.22,1.008)]
        steel_plate(K,A,flank,belt,GRAPHITE,STEEL,.028,.046)
        for u,y in ((.44,1.048),(1.15,1.093),(1.77,1.112),(2.42,1.081),(2.84,1.054)):
            stamp(K,A,flank,octagon(u,y,.083,.034,.011),SEAL,SILVER,.033,.027,mat='steel')
    A.loft([(1.561,.129,.121,0,-.013),(1.622,.125,.119,0,-.015),
            (1.649,.112,.107,0,-.016),(1.688,.098,.102,0,-.017)],
           SEAL,TORSO,'rubber',p=.83,n=24)
    for s in (-1,1):
        collar = mirror([(.022,1.554),(.037,1.647),(.062,1.681),(.104,1.690),
                         (.128,1.667),(.134,1.615),(.095,1.570),(.067,1.554)],s)
        steel_plate(K,A,front,collar,GRAPHITE,STEEL,.025,.035)
        seam(K,front,mirror([(.052,1.563),(.065,1.618),(.078,1.660),
                             (.103,1.670),(.118,1.651)],s),.028,SEAL,radius=.003)
    buckle=[(-.068,1.053),(-.036,1.073),(.038,1.073),(.067,1.050),(.053,1.013),
            (-.054,1.013)]
    steel_plate(K,A,front,buckle,GUNMETAL,SILVER,.042,.038)
    stamp(K,A,front,octagon(0,1.041,.031,.017,.009),SEAL,STEEL,.051,.020,mat='steel')
    part('Ballistic liner, high split collar and faceted belt')


def cuirass(K,A,part):
    cowl = [(-.266,1.479),(-.255,1.401),(-.229,1.354),(-.207,1.314),(-.173,1.306),
            (-.142,1.333),(-.096,1.364),(-.044,1.381),(.044,1.381),(.096,1.362),
            (.149,1.332),(.173,1.307),(.211,1.316),(.254,1.368),(.270,1.433),
            (.268,1.479)]
    steel_plate(K,A,front,cowl,SEAL,STEEL,.023,.041)
    steel_plate(K,A,front,A.shrink(cowl,.91),GUNMETAL,STEEL,.032,.033)
    for s in (-1,1):
        seam(K,front,mirror([(.154,1.343),(.191,1.357),(.218,1.395)],s),
             .035,GRAPHITE,radius=.0035)

    shield = [(-.112,1.346),(-.076,1.370),(.079,1.371),(.112,1.342),(.118,1.258),
              (.098,1.154),(.076,1.054),(.049,1.031),(-.049,1.031),(-.076,1.054),
              (-.096,1.148),(-.117,1.247)]
    steel_plate(K,A,front,shield,SEAL,STEEL,.027,.039)
    steel_plate(K,A,front,A.shrink(shield,.92),GRAPHITE,GUNMETAL,.043,.025)
    line = [(.081,1.353),(.101,1.305),(.103,1.252),(.087,1.169),(.064,1.069)]
    seam(K,front,line,.046,STEEL,radius=.0045)
    seam(K,front,mirror(line,-1),.045,SEAL,radius=.004)
    part('Inverted thoracic baffle and tapered abdominal guard')

    chest = [(-.248,1.571),(-.194,1.608),(-.111,1.622),(-.049,1.603),
             (.020,1.599),(.084,1.616),(.167,1.605),(.248,1.571),(.277,1.522),
             (.282,1.434),(.240,1.386),(.199,1.377),(-.178,1.377),
             (-.235,1.392),(-.271,1.436),(-.279,1.514)]
    steel_plate(K,A,front,chest,INK,STEEL,.032,.049)
    inlay = A.shrink(chest,.933)
    steel_plate(K,A,front,inlay,GRAPHITE,SILVER,.048,.030)
    for a,b in ((-.247,-.235),(-.183,-.162),(-.147,-.070),(.088,.105),(.139,.190)):
        # Keep the diagonal inlays inside the raised casting.
        poly = inlay[:]
        for bound, direction in ((a,1),(b,-1)):
            cut=[]
            for p,q in zip(poly,poly[1:]+poly[:1]):
                left = direction * (p[0]-(p[1]-1.470)*.48-bound)
                right = direction * (q[0]-(q[1]-1.470)*.48-bound)
                if (left < 0) != (right < 0):
                    t = left/(left-right)
                    cut.append(tuple(u+(v-u)*t for u,v in zip(p,q)))
                if right >= 0:
                    cut.append(q)
            poly=cut
        if len(poly)>2:
            steel_plate(K,A,front,A.shrink(poly,.978),GUNMETAL if b-a<.02 else STEEL,
                        SILVER,.057,.014)
    for i in range(3):
        poly = [(-.222,1.449+i*.021),(-.182,1.442+i*.021),(-.171,1.427+i*.021),
                (-.189,1.423+i*.021),(-.229,1.436+i*.021)]
        stamp(K,A,front,poly,SEAL,STEEL,.061,.014,mat='steel')
        stamp(K,A,front,A.shrink(poly,.67),INK,GRAPHITE,.064,.010,mat='steel')
    screw(K,front,.208,1.410,.057,.008)
    part('Diagonally striped breastplate with recessed triad of vents')

    for s in (-1,1):
        panel = mirror([(.055,1.626),(.136,1.633),(.199,1.596),(.241,1.545),
                        (.241,1.460),(.204,1.408),(.159,1.365),(.124,1.315),
                        (.076,1.318),(.071,1.372),(.082,1.444),(.060,1.500)],s)
        steel_plate(K,A,back,panel,GUNMETAL,STEEL,.034,.034)
        contour = mirror([(.095,1.601),(.097,1.502),(.122,1.450),(.111,1.383),(.125,1.348)],s)
        seam(K,back,contour,.037,GRAPHITE,radius=.0035)
        tail=mirror([(.133,1.351),(.174,1.389),(.225,1.408),(.230,1.365),
                     (.211,1.315),(.176,1.288),(.127,1.274),(.112,1.302)],s)
        steel_plate(K,A,back,tail,GRAPHITE,STEEL,.034,.035)
        seam(K,back,mirror([(.144,1.316),(.181,1.342),(.208,1.354)],s),
             .039,CYAN, radius=.0046)
    dorsal_mount = [(-.040,1.609),(.040,1.609),(.055,1.578),(.054,1.385),
                     (.051,1.264),(.039,1.182),(.038,1.066),(.025,1.036),
                     (-.025,1.036),(-.038,1.066),(-.039,1.182),(-.051,1.264),
                     (-.054,1.385),(-.055,1.578)]
    stamp(K,A,back,dorsal_mount,GRAPHITE,GUNMETAL,.033,.074,mat='armor',refine=True)
    for i,y in enumerate((1.583,1.519,1.458,1.394,1.329,1.264,1.191,1.122,1.060)):
        form=octagon(0,y,.051 if i<6 else .037,.024,.011)
        stamp(K,A,back,form,SEAL,STEEL,.044,.034,mat='steel')
        if i in (2,4):
            stamp(K,A,back,A.shrink(form,.56),CYAN_DARK,STEEL,.051,.015,mat='steel')
    part('Swept rear shells and articulated closure')


def arms(K,A,part,side,j):
    s = j['sx']
    sh,el,hand = j['sh'],j['el'],j['hand']
    arm,elbow = 'arm'+side,'elbow'+side
    upper = arm_surface(sh,el,s,.111,.088)
    lower = arm_surface(el,hand,s,.091,.109)
    K.sweep([sh,sh.lerp(el,.46),el],[.109,.094,.086],NAVY,arm,'cloth',segments=18)
    K.sweep([el.lerp(hand,-.07),el.lerp(hand,.28),el.lerp(hand,.62)],
            [.091,.100,.108],NAVY,elbow,'cloth',segments=18)
    for u in (-.37,.90,2.19):
        seam(K,upper,[(u,.33),(u+.16,.48),(u+.27,.65),(u+.16,.90)],
             .007,NAVY_EDGE,arm,.0031)
    top = [(-.89,.071),(-.56,-.194),(.06,-.289),(.61,-.321),(1.31,-.310),
           (1.91,-.245),(2.39,-.155),(2.83,.025),(2.74,.242),(2.31,.332),
           (1.77,.371),(1.17,.424),(.53,.417),(.10,.407),(-.46,.308),(-.81,.195)]
    steel_plate(K,A,upper,top,SEAL,STEEL,.035,.043,arm)
    shell = A.shrink(top,.94)
    steel_plate(K,A,upper,shell,GUNMETAL,SILVER,.047,.030,arm)
    cap = [(-.227,-.210),(.156,-.277),(.82,-.293),(1.42,-.255),(2.07,-.183),
           (2.53,-.067),(2.46,.054),(1.76,.143),(1.12,.160),(.63,.230),
           (.21,.143),(-.04,-.004)]
    steel_plate(K,A,upper,cap,STEEL,SILVER,.057,.026,arm)
    if s < 0:
        triangle = [(.34,.127),(.60,.057),(.76,.067),(.965,.264),(.894,.303),(.316,.291)]
        stamp(K,A,upper,triangle,SEAL,SILVER,.063,.014,arm,'steel',refine=True)
        stamp(K,A,upper,A.shrink(triangle,.79),CYAN,'#8ee3e1',.068,.014,arm,'steel',refine=True)
    screw(K,upper,1.58,.233,.051,.009,arm)
    part(('Right' if s<0 else 'Left')+' split gunmetal pauldron')

    K.band(sh.lerp(el,.85),el-sh,.093,.096,.037,GRAPHITE,arm,'steel',
           segments=16,bevel=.004,edge=STEEL)
    catch = octagon(1.38,.86,.26,.097,.047)
    stamp(K,A,upper,catch,SEAL,STEEL,.023,.030,arm,'steel')
    K.band(el.lerp(hand,.092),hand-el,.105,.107,.025,SEAL,elbow,'rubber',
           segments=16,bevel=.003,edge=STEEL)
    vambrace = [(-.87,.330),(-.53,.202),(.08,.150),(.78,.178),(1.34,.120),
                (1.94,.191),(2.43,.309),(2.52,.482),(2.26,.681),(1.87,.815),
                (1.20,.875),(.61,.846),(.02,.812),(-.52,.673)]
    steel_plate(K,A,lower,vambrace,SEAL,STEEL,.032,.041,elbow)
    steel_plate(K,A,lower,A.shrink(vambrace,.93),GRAPHITE,SILVER,.049,.025,elbow)
    insert = [(.40,.302),(.78,.240),(1.17,.236),(1.74,.293),(1.98,.479),
              (1.70,.721),(1.33,.811),(.92,.790),(.62,.627),(.60,.481)]
    steel_plate(K,A,lower,insert,GUNMETAL,STEEL,.060,.024,elbow)
    for u,t0,t1 in ((.51,.365,.547),(1.71,.476,.710)):
        seam(K,lower,[(u,t0),(u+.05,(t0+t1)*.5),(u+.12,t1)],.063,INK,elbow,.0075)
        seam(K,lower,[(u,t0+.025),(u+.05,(t0+t1)*.5),(u+.10,t1-.023)],
             .069,CYAN,elbow,.0035)
    part(('Right' if s<0 else 'Left')+' fitted forearm shell and elbow catch')


def shoulder_fit(K, side, joints, color, mat):
    """Overlap the fitted sleeve and torso lining around the moving shoulder."""
    s = joints['sx']
    sh, el = joints['sh'], joints['el']
    K.sweep([(s*.134,1.581,-.012),(s*.206,1.568,-.011),(s*.268,1.554,-.012)],
            [(.092,.082),(.098,.087),(.100,.089)], color,TORSO,mat,segments=15)
    K.ball(sh,(.117,.123,.118),color,'arm'+side,mat,segments=16,rings=10)
    K.ball(el,(.096,.099,.098),color,'elbow'+side,mat,segments=14,rings=8)


def model(K,A,shell,part,w):
    liner(K,A,part)
    cuirass(K,A,part)

    for side,j in A.JOINTS.items():
        shoulder_fit(K, side, j, NAVY, 'cloth')
        arms(K,A,part,side,j)
