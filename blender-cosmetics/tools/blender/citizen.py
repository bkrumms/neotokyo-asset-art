"""Build the modular Citizen on the game's 11-bone rig (game coordinates, +Y up).
Run with Blender --background --factory-startup --python tools/blender/citizen.py.
The GLB includes all variants. The .blend shows the default adventurer.
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kitx as K
from kitx import V, R, ball, bar, rod, sweep, mix

J = R.joints(1)
INK, IRON, STEEL = '#221e32', '#39415c', '#879bb5'
HIDE, SADDLE, EDGE = '#482a2a', '#904a2c', '#cc8442'
BRASS, GOLD, MINT = '#bf793b', '#ffcd6d', '#68ffe9'
RED, WINE = '#c83249', '#721937'
WHITE = '#ffffff'
# Tint only these materials in hero.js. White vertex paint carries the baked shadows.
DYES = dict(skin='#d59d73', hairColor='#67402c', pants='#464263',
            boots='#764130', gloves='#965333', outfit='#407fb2')
for key in DYES:
    R.MATERIALS['dye_' + key] = (0.75, 0, None, 0)


def oval(center, radii, color, bone, mat='cloth', **kw):
    ball(center, radii, color, bone, mat, segments=14, rings=9, **kw)


def lathe(rows, color, bone, mat='cloth', n=16, power=1):
    """Cross sections from the ground up, (y, half width, half depth, z, x)."""
    def curve(t):
        return math.copysign(abs(t) ** power, t)
    angles = [i * math.tau / n for i in range(n)]
    rings = [[(x + w * curve(math.sin(a)), y, z + d * curve(math.cos(a))) for a in angles]
             for y, w, d, z, x in rows]
    K.solid(rings, [color], bone, mat, smooth=True)


def band(a, b, pos, width, radius, color, bone, edge=None):
    mid = mix(a, b, pos)
    step = (V(b) - V(a)).normalized() * (width / 2)
    rod(mid - step, mid + step, radius, radius, color, bone, 'steel',
        segments=14, bevel=min(width / 4, .006), edge=edge)


def head():
    # Broad temples and cheeks narrowing into a short, forward-set jaw.
    h, skin = 'head', 'dye_skin'
    lathe([
        (1.77, .065, .070, .083, 0), (1.795, .123, .135, .053, 0),
        (1.86, .17, .177, .026, 0), (1.92, .202, .202, .006, 0),
        (1.975, .215, .215, -.006, 0), (2.045, .215, .22, -.01, 0),
        (2.112, .19, .20, -.015, 0), (2.17, .135, .146, -.018, 0),
        (2.197, .065, .072, -.02, 0), (2.201, .02, .022, -.02, 0),
    ], WHITE, h, skin, 24, .88)
    for s in (-1, 1):
        oval((s*.213, 1.928, -.008), (.045, .069, .045), '#ffefde', h, skin, rot=(0, 0, -s*.38))
        oval((s*.225, 1.93, .019), (.022, .041, .022), '#cd9388', h, skin)
        # Almond sockets, heavy upper lid, dark teal iris and a single bright catchlight.
        rot = (0, s*.36, s*.09)
        oval((s*.085, 1.95, .181), (.065, .045, .023), '#bb7f6f', h, skin, rot=rot)
        oval((s*.085, 1.949, .188), (.059, .039, .023), '#fff3db', h, rot=rot)
        oval((s*.078, 1.951, .208), (.031, .037, .012), '#192238', h, rot=rot)
        oval((s*.078, 1.942, .213), (.024, .026, .01), '#32929a', h, rot=rot)
        oval((s*.078, 1.954, .217), (.018, .025, .009), '#131324', h, rot=rot)
        oval((s*.078-.009, 1.967, .228), .008, WHITE, h)
        sweep([(s*.026,1.96,.211), (s*.068,1.987,.211), (s*.111,1.988,.193),
               (s*.15,1.966,.163)], [.003,.01,.01,0], INK, h, 'cloth')
        sweep([(s*.019,2.003,.218), (s*.045,2.01,.218), (s*.116,2.032,.19),
               (s*.157,2.016,.15)], [.009,.018,.016,0], '#36212a', h, 'cloth')
    lathe([(1.888,.018,.014,.214,0), (1.9,.039,.035,.218,0),
           (1.916,.032,.036,.221,0), (1.971,.014,.016,.202,0)], '#ffeedf', h, skin, 10)
    sweep([(-.069,1.864,.188),(-.046,1.853,.201),(.006,1.849,.204),
           (.044,1.854,.2),(.066,1.858,.187)], [0,.006,.006,.005,0], '#622d32', h, 'cloth')
    oval((.002,1.833,.193), (.037,.009,.007), '#e7a79a', h, skin)


def implant(kind):
    h = 'head'
    if kind == 'angie':
        # The bartender's split brow, tusks and studded scalp.
        for s in (-1,1):
            sweep([(s*.062,1.834,.18),(s*.066,1.854,.21),(s*.061,1.882,.215)],
                  [.014,.012,0], '#ffe7b9', h, 'armor')
            for y,z in [(1.97,.072),(2.015,.077),(2.06,.07)]:
                oval((s*.21,y,z), .014, GOLD, h, 'steel')
        sweep([(-.056,2.102,.191),(-.082,2.05,.205),(-.102,2.006,.204)],
              [0,.01,.004], '#56384c', h, 'skin')
        for i in range(4):
            rod((-.194+i*.027, 2.08+i*.023, -.047),(-.228+i*.029,2.16+i*.021,-.064),
                .024,.004,IRON,h,'steel',segments=7)
    elif kind == 'fence':
        # Vex's plated temple, narrow mirrored spectacles and gold ear hoop.
        for s in (-1,1):
            rot = (0,s*.32,s*.095)
            oval((s*.09,1.95,.216), (.082,.051,.024), BRASS,h,'gold',rot=rot,boxy=.66)
            oval((s*.09,1.95,.225), (.078,.044,.024), '#352043',h,'glass',rot=rot,boxy=.66)
            bar((s*.086,1.959,.25), (.047,.004,.004),'#f894cb',h,rot=rot,bevel=.002)
            rod((s*.163,1.964,.19),(s*.217,1.972,0), .009,.009,BRASS,h)
        bar((0,1.959,.24),(.027,.007,.006),GOLD,h)
        K.torus((.234,1.868,.02),(0,0,1),.037,.008,GOLD,h,'gold')
        K.hullp([(.14,2.02,.167),(.207,2.013,.082),(.215,2.042,.028),
                 (.162,2.134,.056),(.1,2.161,.091),(.092,2.113,.172)], '#52334c', h)
    else:
        # Citizen comm unit, set behind the left cheek.
        for x,r,c,m in [(.232,.067,INK,'steel'),(.249,.052,BRASS,'steel'),
                        (.261,.038,IRON,'steel'),(.271,.022,MINT,'glow')]:
            rod((x-.018,1.926,.014),(x,1.926,.014),r,r,c,h,m,segments=12)
        for x in (.122,.144):
            sweep([(x,1.912,.18-(x-.122)),(x+.011,1.891,.16-(x-.122))],
                  [.006,.003], '#873d3a', h, 'cloth')


def hair(style):
    h, mat = 'head', 'dye_hairColor'

    def lock(a,b,c,r, shade=WHITE):
        sweep([a,mix(a,b,.58),b,mix(b,c,.52),c],
              [r*.75,r,r*.85,r*.46,0], shade, h, mat, segments=9, squash=.82)

    if style == 'mohawk':
        for i in range(7):
            a = -.94 + i*.465
            def at(t, radius):
                return (0,1.986 + radius*math.cos(t),-.012-radius*math.sin(t))
            lock(at(a,.17), at(a+.08,.273), at(a+.25,.394-.013*abs(i-2)), .088)
        return
    # The hairline rises above the eyebrows and follows the nape down at the back.
    rings = []
    for i in range(9):
        ring = []
        for j in range(24):
            a = j*math.tau/24
            t = (.95 + .76*(1-math.cos(a)))*(1-i/8.4)
            ring.append((.242*math.sin(t)*math.sin(a),1.99+.249*math.cos(t),
                         -.015+.265*math.sin(t)*math.cos(a)))
        rings.append(ring)
    K.solid(rings,['#efe7ea'],h,mat,smooth=True)
    for s in (-1,1):
        lock((s*.15,2.1,.098),(s*.188,2.041,.104),(s*.194,1.932,.085),.053,'#dfd4df')
        lock((s*.161,2.032,-.107),(s*.194,1.952,-.126),(s*.146,1.826,-.151),.071,'#c5bbcb')
    if style == 'spiky':
        lock((-.073,2.114,.1),(.01,2.224,.125),(.142,2.34,.057),.127)
        lock((-.083,2.08,.119),(-.065,2.11,.205),(.018,2.039,.231),.069)
        for s in (-1,1):
            lock((s*.083,2.097,.04),(s*.172,2.189,.035),(s*.293,2.257,-.049),.103)
            lock((s*.06,2.13,-.068),(s*.084,2.21,-.129),(s*.153,2.296,-.257),.113)
            lock((s*.141,2.039,-.067),(s*.205,2.081,-.133),(s*.296,2.09,-.262),.098,'#e8dfe8')
            lock((s*.12,1.99,-.128),(s*.149,1.986,-.198),(s*.23,1.896,-.293),.08,'#d4c2c9')
        lock((0,2.12,-.15),(0,2.14,-.234),(.025,2.129,-.361),.113)
    else:
        lock((-.14,2.092,.104),(-.011,2.155,.187),(.175,2.054,.174),.09)
        lock((-.162,2.112,.046),(-.07,2.205,.109),(.197,2.148,.08),.095)
        if style == 'sweep':
            lock((-.113,2.136,.09),(.103,2.209,.066),(.228,2.17,-.066),.085)
            lock((-.106,2.07,.155),(.029,2.089,.214),(.13,2.024,.187),.05)
        else:
            rod((0,2.102,-.187),(0,2.127,-.304),.09,.077,BRASS,h,'gold')
            lock((0,2.135,-.275),(.02,2.068,-.404),(.026,1.729,-.36),.119)
            lock((0,2.106,-.28),(-.054,1.935,-.36),(-.079,1.608,-.29),.089,'#dfd3db')


def arms():
    # Leave room for the sleeves on the existing Citizen exports.
    for key,j in J.items():
        sh,el,hand = j['sh'],j['el'],j['hand']
        upper, lower = 'arm'+key, 'elbow'+key
        R.organic([
            R.blob(sh,(.106,.111,.104), WHITE,upper,'dye_skin'),
            R.limb(sh,el,.093,.071,WHITE,upper,'dye_skin'),
            R.limb(el,mix(el,hand,.4),.074,.08,'#fff2ec',lower,'dye_skin'),
            R.limb(mix(el,hand,.4),hand,.08,.06,WHITE,lower,'dye_skin'),
        ],voxel=.015,smooth=3,keep=.15)


def gauntlets():
    for key,j in J.items():
        s,el,hand = j['sx'],j['el'],j['hand']
        lower = 'elbow'+key
        # Wide cuffs, leather gussets and a reader on the outside of the wrist.
        rod(mix(el,hand,.43),hand,.118,.082,WHITE,lower,'dye_gloves',segments=14,bevel=.009)
        band(el,hand,.43,.052,.126,IRON,lower,STEEL)
        band(el,hand,.49,.014,.124,GOLD,lower)
        band(el,hand,.89,.045,.1,INK,lower,BRASS)
        c = mix(el,hand,.68)
        bar(c+V((s*.072,.016,.064)),(.057,.062,.024),IRON,lower,
            edge=STEEL,bevel=.012,rot=(0,s*.74,s*.19))
        for i in (-1,0,1):
            bar(c+V((s*.092,.021+i*.028,.083)),(.031,.007,.006),MINT,lower,
                'glow' if i != -1 else 'steel',rot=(0,s*.74,s*.19))
        palm = hand + V((s*.011,-.059,.013))
        oval(palm,(.081,.097,.092),WHITE,lower,'dye_gloves',boxy=.77)
        # Fingers wrap around the same socket as the swords and guns.
        for i in range(4):
            z = .071-i*.043
            p = palm + V((s*.013,-.06,z))
            sweep([p+V((s*.04,.052,0)),p,p+V((-s*.048,.004,0)),p+V((-s*.075,.038,0))],
                  [.024,.026,.024,.017],'#dbc4bc',lower,'dye_gloves',segments=7)
        oval(palm+V((-s*.069,.005,.056)),(.037,.065,.039),'#fff0d3',lower,
             'dye_gloves',rot=(.6,0,s*.24))
        oval(palm+V((s*.066,.006,0)),(.024,.054,.066),HIDE,lower,'leather',boxy=.69)


def breeches():
    m = 'dye_pants'
    lathe([(.856,.162,.104,0,0),(.91,.228,.131,0,0),(.995,.224,.146,0,0),
           (1.032,.191,.139,0,0)], '#efe6eb','hips',m,power=.77)
    for key,j in J.items():
        s,hip,knee,ankle = j['sx'],j['hip'],j['knee'],j['ankle']
        thigh, shin = 'leg'+key, 'knee'+key
        R.organic([
            R.limb(hip,mix(hip,knee,.47),.119,.129,WHITE,thigh,m),
            R.limb(mix(hip,knee,.47),knee,.129,.1,'#ece2f6',thigh,m),
            R.limb(knee,ankle,.103,.089,'#e3ddec',shin,m),
            R.blob(mix(knee,ankle,.21),(.12,.095,.121), WHITE,shin,m),
        ],voxel=.016,smooth=3,keep=.16)
        band(hip,knee,.55,.051,.135,INK,thigh,IRON)
        oval((knee.x,.543,.101),(.093,.091,.037),IRON,shin,'steel',boxy=.76)
        oval((knee.x,.547,.113),(.072,.07,.036),'#65728a',shin,'steel',boxy=.76)


def pockets():
    for key,j in J.items():
        s,thigh = j['sx'],'leg'+key
        bar((s*.269,.766,0),(.036,.094,.09),IRON,thigh,bevel=.018)
        bar((s*.29,.811,0),(.026,.041,.099),STEEL,thigh,bevel=.012)
        bar((s*.316,.785,0),(.008,.031,.017),BRASS,thigh,bevel=.005)


def boots():
    for key,j in J.items():
        s,x = j['sx'],j['ankle'].x
        lower = 'knee'+key
        def part(rows, color, mat='steel'):
            lathe([(y,w,d,z,x+s*z*.13) for y,w,d,z in rows], color, lower, mat, power=.68)
        part([(0,.13,.222,.074),(.018,.144,.239,.074),(.061,.143,.24,.074),
              (.079,.137,.234,.074)],INK)
        part([(.055,.144,.238,.074),(.078,.142,.237,.074)],EDGE)
        part([(.072,.136,.231,.074),(.123,.137,.229,.074),(.165,.125,.195,.054),
              (.199,.114,.128,.012),(.247,.115,.115,0),(.37,.137,.133,0),
              (.419,.125,.119,0)],WHITE,'dye_boots')
        part([(.348,.143,.143,0),(.399,.158,.151,0),(.437,.15,.147,0)],'#dcc6d6','dye_boots')
        part([(.399,.16,.153,0),(.423,.157,.15,0)],'#fff0df','dye_outfit')
        part([(.2,.123,.141,.012),(.248,.126,.126,0)],INK)
        bar((x,.228,.14),(.051,.031,.013), BRASS, lower,'gold',bevel=.008,edge=GOLD)
        bar((x,.228,.153),(.029,.012,.006), HIDE, lower)
        oval((x+s*.026,.126,.233),(.128,.058,.089),IRON,lower,'steel',boxy=.61)
        for dx in [-.071,.071]:
            oval((x+s*.026+dx,.163,.297),.013,GOLD,lower,'gold')


def tunic():
    t, m = 'torso', 'dye_outfit'
    lathe([(1.017,.206,.158,0,0),(1.163,.21,.154,0,0),(1.282,.234,.167,0,0),
           (1.421,.311,.205,0,0),(1.541,.346,.178,-.01,0),(1.599,.286,.149,-.02,0),
           (1.642,.149,.116,-.02,0)], WHITE,t,m, power=.88)
    for key,j in J.items():
        sh,el = j['sh'],j['el']
        oval(sh,(.144,.128,.139),WHITE,'arm'+key,m)
        rod(sh,mix(sh,el,.64),.131,.117,WHITE,'arm'+key,m,bevel=.015)
        band(sh,el,.63,.045,.122,IRON,'arm'+key,BRASS)


def harness():
    t = 'torso'
    # Two overlapping plates on the sword shoulder.
    for y,x,r,c,trim in [(1.457,-.358,.155,IRON,STEEL),(1.532,-.33,.18,'#3f5577',BRASS)]:
        R.cap((x,y,-.009),r,(-.4,1,0),96,c,'armR',trim,thick=.021,squash=(1,.74,1))
    for x,y in [(-.27,1.54),(-.351,1.546),(-.421,1.561)]:
        oval((x,y,.184-abs(x+.33)*.21),.016,GOLD,'armR','gold')
    # Leather cross-belt front and back. Split it at the sides to tuck under the belt.
    for side in [1,-1]:
        path = [(.18,1.078,.107),(.117,1.191,.147),(.036,1.307,.183),
                (-.057,1.426,.21),(-.16,1.542,.162),(-.2,1.604,.11),(-.205,1.615,0)]
        path = [(x,y,side*z) for x,y,z in path]
        R.tube(path,.049,.017,HIDE,t,'leather',segments=8,hint=(0,0,1))
        R.tube([(x,y,z+side*.011) for x,y,z in path],.036,.013,SADDLE,t,'leather',
               segments=8,hint=(0,0,1))
    # A high rolled scarf, with a swallowtail tucked over the back.
    for i,(y,r,c) in enumerate([(1.604,.197,WINE),(1.638,.195,RED),(1.677,.169,'#ed5344')]):
        R.tube([(math.sin(a)*r,y-.044*math.cos(a)+.018*math.sin(2*a+i),
                 .91*r*math.cos(a)-.014) for a in [k*math.tau/24 for k in range(24)]],
               .038,.045,c,t,'cloth',closed=True)
    for x,length in [(.12,.41),(.04,.30)]:
        sweep([(.108,1.65,-.165),(x,1.537,-.225),(x+.056,1.44,-.239),
               (x+.115,1.66-length,-.259)],[(.055,.026),(.086,.025),(.066,.023),0],
              RED,t,'cloth',hint=(0,0,1))
    # Brass bezel and a luminous square core on both sides of the harness.
    for side in (-1,1):
        for z,r,c,mat in [(.222,.069,BRASS,'gold'),(.24,.052,INK,'steel'),(.25,.032,MINT,'glow')]:
            bar((-.055,1.419,z*side),(r,r,.012),c,t,mat,bevel=.007,rot=(0,0,math.pi/4))


def belt():
    # Padded waist and a satchel on the off hand side.
    lathe([(.96,.257,.185,0,0),(1.07,.229,.172,0,0),(1.116,.221,.168,0,0)],HIDE,'hips','leather')
    for y,w,d in [(.96,.258,.19),(1.096,.228,.175)]:
        lathe([(y,w,d,0,0),(y+.02,w,d,0,0)],EDGE,'hips','leather')
    bar((.01,1.033,.183),(.09,.058,.021),BRASS,'hips','gold',edge=GOLD,bevel=.012)
    bar((.01,1.033,.205),(.063,.034,.009),INK,'hips')
    for i in [-1,0,1]:
        bar((.01+i*.034,1.033,.218),(.01,.021,.006),GOLD,'hips','gold',bevel=.003)
    bar((.226,.979,.119),(.079,.099,.063),SADDLE,'hips','leather',bevel=.024)
    bar((.225,1.018,.151),(.083,.053,.046),HIDE,'hips','leather',bevel=.012,edge=EDGE)
    oval((.227,1.002,.2),.019,GOLD,'hips','gold')


def export_character(scene):
    """Build in the active empty scene. Export before posing the preview."""
    rig = R.armature('Citizen rig', 1)
    parts = []
    R.PIECES.clear()

    def layer(slot, choice='on'):
        obj = R.assemble(slot + ' ' + choice, R.take(), rig)
        obj['slot'], obj['choice'] = slot, choice
        parts.append(obj)

    lathe([(1.56,.112,.104,-.017,0),(1.725,.09,.087,-.012,0),
           (1.846,.09,.09,0,0)], WHITE,'torso','dye_skin')
    arms()
    gauntlets()
    boots()
    layer('base')
    breeches()
    layer('legs')
    pockets()
    layer('pockets')
    head()
    layer('face')
    for kind in ('citizen','angie','fence'):
        implant(kind)
        layer('implant',kind)
    for style in ('spiky','mohawk','sweep','ponytail'):
        hair(style)
        layer('hair', style)
    tunic()
    belt()
    layer('tunic')
    harness()
    layer('harness')
    # The Gem Sash replaces the legs, leaving the chest visible.
    R.organic([
        R.limb((0,1.035,0),(0,1.258,0),.152,.174,WHITE,'torso','dye_skin',flat=.8),
        R.blob((0,1.398,0),(.274,.192,.167),WHITE,'torso','dye_skin'),
        R.limb((-.196,1.532,-.012),(.196,1.532,-.012),.113,.113,WHITE,'torso','dye_skin'),
        *[R.blob((s*.115,1.445,.087),(.134,.102,.093),WHITE,'torso','dye_skin') for s in (-1,1)],
    ], voxel=.014, smooth=5, keep=.18)
    layer('chest')
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(R.MODELS,'body-citizen.glb'),
                              export_format='GLB', use_active_scene=True,
                              export_animations=False, export_extras=True)

    # In the editable source, preview the same dyes as the character creator.
    # Use copies so the next GLB export still has untinted vertex colours.
    preview = {}
    for key, default in DYES.items():
        mat = R.material('dye_' + key)
        tinted = mat.copy()
        preview[mat] = tinted
        nodes, links = tinted.node_tree.nodes, tinted.node_tree.links
        base = nodes['Principled BSDF'].inputs['Base Color']
        vertex = base.links[0].from_socket
        node = nodes.new('ShaderNodeMixRGB')
        node.blend_type = 'MULTIPLY'
        node.inputs[0].default_value = 1
        links.new(vertex, node.inputs[1])
        node.inputs[2].default_value = (*R.lin(default),1)
        links.new(node.outputs[0], base)
        node.location = (-240, 260)
        vertex.node.location = (-500, 260)
    for obj in parts:
        for slot in obj.material_slots:
            if slot.material in preview:
                slot.material = preview[slot.material]
        hidden = obj['choice'] not in ('on','citizen','spiky') or obj['slot'] == 'chest'
        obj.hide_viewport = obj.hide_render = hidden
        obj.select_set(False)
    rig.show_in_front = False
    rig.select_set(False)
    rig.pose.bones['head'].location.y = -.075
    rig.pose.bones['head'].scale = (1.22,)*3
    # A self-contained .blend without the user's other scenes.
    scene.world = bpy.data.worlds.new('Twilight')
    scene.world.color = (.041,.029,.08)
    for name, color, power, angle in [('Sunset','#ffe4cc',3.5,(48,0,36)),
                                      ('Sky','#adcaff',2.1,(72,0,-63)),
                                      ('Rim','#9efff6',3,(65,0,156))]:
        light = bpy.data.lights.new(name,'SUN')
        light.color, light.energy = tuple(R.lin(color)), power
        obj = bpy.data.objects.new(name,light)
        obj.rotation_euler = tuple(math.radians(a) for a in angle)
        scene.collection.objects.link(obj)
    cam = bpy.data.objects.new('Portrait',bpy.data.cameras.new('Portrait'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    R.aim(cam,-22,2.54,(0,1.2,0),5.6)
    scene.render.resolution_x, scene.render.resolution_y = 720,960
    scene.view_settings.view_transform = 'Standard'
    bpy.context.view_layer.update()
    return {o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in parts}


if __name__ == '__main__':
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError('Run in a clean background process with --factory-startup')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.name = 'Citizen'
    export_character(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'citizen.blend'), compress=True)
