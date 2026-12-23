"""NeoTokyo headgear, in the Citizen head bone's rest space (Y up, Z forward).
Run with blender --background --factory-startup --python tools/blender/helms.py
and optionally -- followed by specific art IDs. Rook's 20 lives in build_rook.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitx as K
from kitx import V, lighten

C = V((0, .285, -.012))
HR = (.238, .234, .248)
INK = '#191a30'
STEEL = '#7989a5'
ICE = '#b8efff'
GOLD = '#efb551'
SIDES = (-1, 1)


def shell(colour, k=1.0, low=-50, window=None, r=HR, mat='helm', squash=(1, 1, 1), rot=(0, 0, 0), segments=32, rings=24, centre=None, boxy=0.8, smooth=True):
    """The helmet body: the head's shape cut off below `low` degrees; `window` = (az, el0, el1) leaves a face opening."""
    def keep(p):
        az, el = math.degrees(math.atan2(p.x, p.z)), math.degrees(math.asin(max(-1, min(1, p.y / max(p.length, 1e-6)))))
        return not (window and p.z > 0 and abs(az) < window[0] and window[1] < el < window[2])
    K.ball(centre or C, tuple(r[i] * k * squash[i] for i in range(3)), colour, mat=mat, keep=keep if window else None, segments=segments, rings=rings, rot=rot, boxy=boxy, smooth=smooth, floor=low)


def pod(sx, y, z, r, width, colour, rim=None, mat='helm', x=0.22, segments=18):
    """A round pod on the side of the head (ear cup, vent, camera)."""
    K.R.cylinder(V((sx * (x + width / 2), y, z)), V((sx, 0, 0)), r, r, width, colour, 'none', mat, segments=segments, bevel=0.004, edge=rim)


def bar_(centre, half, colour, mat='helm', bevel=0.005, edge=None, rot=None):
    K.bar(centre, half, colour, mat=mat, bevel=bevel, edge=edge, rot=rot)


def line(points, radius, colour, mat='steel'):
    K.sweep(points, radius, colour, mat=mat, segments=7, hint=(0, 0, 1))


def panel(points, z, colour, depth=.014, mat='helm', rim=None):
    K.extrude([(x,y,z) for x,y in points], depth, colour, mat=mat, axis='z', rim=rim)


def paired(points, z, colour, depth=.014, mat='helm', rim=None):
    for s in SIDES:
        panel([(s*x,y) for x,y in points], z, colour, depth, mat, rim)


def pin(x,y,z,r,colour,mat='steel'):
    K.rod((x,y,z-.012),(x,y,z),r,r*.92,colour,mat=mat,segments=14,bevel=.002)


def port(x,y,z,r,metal,light='glow_blue'):
    pin(x,y,z,r,INK)
    K.torus((x,y,z),(0,0,1),r*.9,r*.13,metal,count=16)
    pin(x,y,z+.004,r*.55,ICE,light)


def optic(colour, frame=INK, y=.257, w=.225, h=.069, z=.287, notch=.022, drop=.0, curve=.125, split=False):
    """A wrapped shield, with a rubber gasket and a pair of reflected streaks.
    Build across the face, following the citizen's nose and both temples."""
    def point(t, v, out=0):
        return (t*w, y+v*h - drop*t*t + notch*max(0,1-abs(t)*4)*max(0,-v),
                z - curve*t*t + out)
    for layer, col in enumerate((frame, colour)):
        rings = []
        for i in range(-10,11):
            t = i/10
            a = 1.18 if not layer else 1
            b = (1-.38*max(0,(abs(t)-.76)/.24))*a
            u = t*(1 if layer else 1.065)
            d = .009 if layer else -.008
            rings.append([point(u,-b,d-.038),point(u,-b,d),point(u,-.36*b,d+.008),
                          point(u,.68*b,d+.006),point(u,b,d),point(u,b,d-.038)])
        K.solid(rings,[INK,lighten(col,-.18),col,lighten(col,.2),lighten(col,.38),INK],
                mat='glass' if layer else 'helm')
    for t,r in [(-.51,.009),(-.37,.0045),(.57,.006)]:
        line([point(t+.10*u,u,.018) for u in (-.67,0,.7)],r,lighten(colour,.63),'glass')
    if split:
        bar_((0,y,z+.02),(.009,h,.008),frame)
    for s in SIDES:
        line([point(s,.3,-.015),(s*.257,y+.026,.06),(s*.25,y+.015,-.08)],.016,frame)
        pin(s*w*.98,y+.004-drop,z-curve*.95+.012,.012,STEEL)


def cups(colour, trim=STEEL, r=.088, y=.26, x=.237):
    for s in SIDES:
        pod(s,y,0,r,.05,INK,x=x)
        pod(s,y,0,r*.85,.023,colour,rim=trim,x=x+.046)
        pod(s,y,0,r*.55,.012,trim,x=x+.066)
        pod(s,y,0,r*.36,.009,INK,x=x+.076)
        for j in (-1,1):
            K.rod((s*(x+.064),y+j*r*.68,0),(s*(x+.073),y+j*r*.68,0),.008,.008,ICE)


def mic():
    line([(-.282,.246,0),(-.29,.17,.085),(-.234,.113,.2),(-.105,.13,.25)],.011,INK)
    bar_((-.09,.13,.25),(.04,.019,.019),'#394965',edge=STEEL)
    pin(-.073,.13,.273,.008,ICE,'glow_blue')


def lock(points,r,c):
    K.sweep(points,[r*.67,r,r*.82,r*.48,0],c,mat='hair',hint=(1,0,0),segments=10,squash=.85)


def pomp():
    navy,teal,light = '#10354d','#126783','#48afbf'
    shell(navy,1.04,low=-45,window=(78,-90,26),mat='hair',boxy=.93)
    # A long backswept roll, ridges curling into the front, and curled side locks.
    rows = [(-.22,.356,.104,.075),(-.137,.423,.202,.109),(-.019,.472,.237,.117),
            (.124,.505,.229,.13),(.244,.521,.199,.139),(.322,.538,.176,.122),
            (.384,.554,.129,.093),(.411,.561,.067,.061),(.415,.554,.027,.031)]
    sections = []
    for z,y,w,h in rows:
        sections.append([(w*math.sin(a)+.11*z,y+h*math.cos(a),z)
                         for a in (k*math.tau/24 for k in range(24))])
    K.solid(sections,[teal if j<6 or j>17 else navy for j in range(24)],mat='hair',smooth=True)
    for n in (-1.18,-.73,-.32,.2,.64,1.07):
        path = []
        for z,y,w,h in rows[1:-1]:
            a=n+.56*z
            path.append((w*math.sin(a)+.11*z,y+h*math.cos(a),z))
        K.sweep(path,[.004,.012,.013,.014,.012,.008,0],light if n<0 else '#22819c',
                mat='hair',segments=7,hint=(1,0,0))
    for s in SIDES:
        for j in range(3):
            z = .093-.101*j
            lock([(s*.17,.436,z),(s*.217,.374,z),(s*.245,.241,z-.027),
                  (s*.256,.12-j*.019,z-.05),(s*(.224+.033*j),.041-j*.016,z+.035)],
                 .06,teal if j%2==0 else navy)
    optic('#cf406c','#52233f',w=.188,y=.253,h=.063,z=.28,notch=.049,drop=-.004,curve=.082)


def spikes(c,style):
    shell(lighten(c,-.28),1.04,low=-38,window=(81,-90,24),mat='hair',boxy=.97)
    if style == 2:
        for i in range(7):
            a = -.85 + i*.438
            def p(t,r):
                return (0,.29+r*math.cos(t),r*math.sin(-t))
            lock([p(a,.19),p(a,.259),p(a+.06,.31),p(a+.13,.37),p(a+.26,.412)],
                 .078,lighten(c,.12*(i%3)))
    else:
        for i in range(-3,4):
            x = i*.058
            side = -.26 if style in (7,8,51) else .055*i
            end = .12 if style == 51 else .36 if style in (7,8,30) else -.31
            dy = .017*i*i
            lock([(x,.42-dy,-.045),(x,.502-dy,.045),(x+.28*side,.552-dy,.14),
                  (x+.52*side,.584-dy,end*.76),(x+side,.62-dy*1.38,end)],
                 .089,lighten(c,.115*(i%3)))
        if style in (30,51):
            for s in SIDES:
                for i in range(3):
                    lock([(s*.136,.45,.04),(s*.17,.5,.13),(s*.206,.48,.166),
                          (s*.255,.423,.19),(s*(.285+.03*i),.232+.068*i,.188-.075*i)],
                         .064,lighten(c,.11*i))


def mouth(c,trim=STEEL, width=.112):
    panel([(-width,.191),(0,.219),(width,.191),(width*.77,.069),(0,.038),(-width*.77,.069)],.241,c,.043)
    panel([(-.064,.165),(0,.186),(.064,.165),(.045,.082),(-.045,.082)],.288,INK,.009)
    for i in range(4):
        bar_((0,.093+i*.021,.301),(.039+i*.005,.005,.006),trim,bevel=.002)


def street(i):
    if i==17:
        return pomp()
    if i==27:
        # Headband over the player's own hair. Keep the cable clear of the neck.
        line([(.286*math.cos(j*math.pi/18),.24+.366*math.sin(j*math.pi/18),-.046) for j in range(19)],.016,'#98d73d')
        cups('#da9f3e','#647aeb',.121,.248,.246)
        for s in SIDES:
            bar_((s*.311,.255,0),(.024,.084,.054),GOLD,edge='#f4e9ac')
            for j in (-1,0,1):
                bar_((s*.336,.253+j*.048,0),(.005,.017,.053),'#8061c7',rot=(.53,0,0))
        line([(-.295,.187,0),(-.294,.082,.02),(-.207,.018,.069),(-.137,.001,.087)],.008,'#99d046')
        return
    c = {0:'#299599',2:'#9a38c9',7:'#4b8355',8:'#8a4934',30:'#86b69b',51:'#e3af38'}[i]
    spikes(c,i)
    if i == 51:
        return
    if i==30:
        optic('#282841','#314357',w=.222,h=.078,notch=.042)
        paired([(.006,.217),(.188,.17),(.149,.05),(.0,.022)],.233,'#b6372e',.039)
        panel([(-.062,.171),(0,.224),(.062,.171),(0,.137)],.287,'#ed7454',.018)
        bar_((0,.112,.279),(.095,.022,.009),INK)
        paired([(.061,.137),(.099,.134),(.074,.075)],.296,'#ffe2ae',.008)
        return
    if i==2:
        optic('#8fc6e8','#ac5848',h=.088,y=.272)
        mouth('#679636','#ddea93')
        for s in SIDES:
            d = V((s*.56,-.12,.8))
            p = V((s*.157,.148,.208))
            K.rod(p-d*.08,p+d*.045,.079,.081,'#68aa42',edge='#91d353')
            K.rod(p+d*.043,p+d*.057,.068,.065,INK)
            K.torus(p+d*.054,d,.06,.008,'#ed78b1',mat='glow_pink')
        return
    optic({0:'#8caadc',7:'#d58ebe',8:'#8974dc'}[i],split=i==0)
    cups('#385880' if i!=7 else '#362d50','#80c5cc',.077)
    if i==7:
        bar_((0,.38,.215),(.069,.028,.025),INK)
        for s,mat in zip(SIDES,['glow_red','glow_green']):
            pin(s*.028,.38,.246,.013,ICE,mat)
    else:
        mic()


def h5():
    # Nyx's Crimson Helm has one continuous red faceplate with a raised spine.
    shell('#343047', k=1.04, low=-64, boxy=.72, squash=(1,.99,.83), centre=(0,.28,-.055))
    for side in (-1, 1):
        pod(side,.233,-.001,.133,.065,'#4a425f',x=.215)
        pod(side,.233,-.001,.092,.029,'#231f36',x=.278)
        pod(side,.233,-.001,.056,.014,'#998ab1',x=.304)
        for i in range(3):
            bar_((side*.289,.18+i*.047,.076),(.012,.011,.042),'#9b86b3')
    # Profile width and depth change sharply at the chin, rounding into the crown.
    rows = [(.108,.124,.202),(.157,.194,.247),(.263,.224,.28),
            (.39,.224,.268),(.493,.191,.207),(.547,.145,.107),(.563,.107,-.017)]
    rings = []
    for y,w,z in rows:
        rings.append([(w*x,y,z-d) for x,d in [
            (-1,.105),(-.79,.053),(-.38,.012),(0,0),(.38,.012),(.79,.053),
            (1,.105),(.89,.18),(-.89,.18)]])
    K.solid(rings,['#853250','#d33158','#f1536a','#d33158','#ae2448',
                   '#772449','#4a3e68','#302a43','#4a3e68'],mat='helm')
    K.sweep([(0,y,z) for y,w,z in rows],.014,'#ff8990',mat='helm',
            hint=(1,0,0),segments=6)
    K.sweep([(x*.197,.154,.249-.083*x*x) for x in (-1,-.6,0,.6,1)],
            .018,'#28233b',mat='steel')
    bar_((0,.148,.263),(.052,.007,.006),'#ff6794','glow_pink')
    for s in SIDES:
        line([(s*.162,.21,.221),(s*.179,.353,.235),(s*.158,.457,.196),(s*.117,.531,.121)],
             .006,'#ff8291')
        for y in (.192,.23,.268):
            bar_((s*.211,y,.151),(.016,.008,.031),INK,rot=(0,-s*.49,0))


def h12():
    # Kade's two-tone wedge, smoked visor, twin filters and lower grille.
    shell('#254463', k=1.03, low=-35, window=(84,-90,25), squash=(1,1,.93))
    K.hullp([(s*w,y,z) for s in (-1,1) for y,w,z in [
        (.304,.245,-.191),(.363,.281,.258),(.551,.184,.161),
        (.588,.207,-.148),(.468,.245,-.24)]], '#307295', mat='helm', bevel=.015)
    bar_((0,.568,.003),(.143,.014,.148),'#ea5539',rot=(.121,0,0))
    for s in (-1,1):
        pod(s,.269,-.005,.111,.063,'#443a68',x=.224)
        pod(s,.269,-.005,.069,.018,'#756296',x=.28)
        K.hullp([(s*x,y,z) for x,y,z in [
            (.015,.405,.297),(.248,.421,.23),(.204,.24,.23),(.015,.213,.298),
            (.017,.289,.19),(.198,.314,.14)]], '#7660aa',mat='glass',edge='#b89edf',bevel=.01)
        K.rod((s*.05,.239,.294),(s*.12,.406,.274),.009,.013,'#b7b3f4')
        bar_((s*.189,.151,.20),(.063,.068,.065),'#488683',edge='#94d0bc',bevel=.017)
        K.rod((s*.189,.151,.25),(s*.189,.151,.275),.046,.04,'#192d41')
        K.rod((s*.189,.151,.275),(s*.189,.151,.279),.024,.024,'#64e6ec',mat='glow')
        K.rod((s*.237,.31,.19),(s*.189,.16,.238),.02,.023,'#4d436a')
    bar_((0,.16,.233),(.142,.061,.045),'#242237',bevel=.012)
    for y in (.106,.137,.168,.199):
        bar_((0,y,.28),(.139,.008,.009),'#9cc2bd',mat='steel')
    for x in (-.096,0,.096):
        bar_((x,.153,.29),(.007,.056,.007),INK)
    for s in SIDES:
        pin(s*.216,.444,.225,.018,GOLD)


# Crown, piping, glass, half-height of lens.
CAPS = {
    6: ('#498399','#b8e0db','#7165af',.073), 13: ('#c68b4e','#ffd887','#7758ac',.113),
    14: ('#448555','#a4de85','#37a7ac',.062), 15: ('#f59c47','#b75187',None,0),
    18: ('#5dc9a0','#cf647c','#337985',.066), 19: ('#eab449','#db4f29','#7fbd5f',.084),
    21: ('#d95b31','#faad50','#53b8db',.05), 28: ('#494276','#3baf9f','#e565aa',.071),
    56: ('#c43b32','#ef7050',None,0),
}


def cap(i):
    c, trim, glass, h = CAPS[i]
    construction = i==19
    pilot = i in (6,15)
    # One continuous cloth dome, with a lower rear panel and sewn gores.
    shell(c,1.11,low=17,boxy=.95,mat='helm' if pilot or construction else 'cloth')
    shell(lighten(c,-.23),1.07,low=-39,window=(80,-90,24),boxy=.96,mat='cloth')
    K.torus((0,.369,-.012),(0,1,0),.255,.017,trim,mat='cloth',count=36)
    for a in (-2.5,-1.5,-.78,.78,1.5,2.5):
        line([(.266*math.sin(a)*math.sin(t),.285+.262*math.cos(t),-.012+.277*math.cos(a)*math.sin(t))
              for t in (.04,.24,.44,.64,.84,1,1.25)],.006,lighten(c,.24),'cloth')
    K.ball((0,.549,-.012),(.029,.016,.03),trim,segments=12,rings=7)
    if not pilot and i!=13:
        pts = [(.23*math.sin(t),.367+.01*math.sin(t)**2,.146+.261*math.cos(t)) for t in [j*math.pi/20 for j in range(-10,11)]]
        K.extrude(pts,.016,lighten(c,-.15),axis='y',mat='cloth',rim=trim)
        line(pts,.007,trim)
    if glass:
        optic(glass,INK,.253 if i!=13 else .237,.224,h,.306 if i==13 else .285,.018)
    if i in (13,14,21,56):
        if i==56:
            pin(0,.45,.237,.066,'#fff4d7')
            line([(-.038,.427,.243),(-.03,.475,.243),(0,.448,.243),(.03,.475,.243),(.038,.427,.243)],.009,INK)
            for s in SIDES:
                lock([(s*.012,.181,.22),(s*.031,.179,.221),(s*.066,.167,.203),(s*.096,.174,.179),(s*.114,.194,.153)],.028,'#532e27')
        elif i==21:
            for s in SIDES:
                K.torus((s*.035,.447-s*.01,.237),(0,0,1),.021,.007,'#fcbb79')
                line([(s*.014,.447-s*.01,.237),(s*.014,.447-s*.038,.237),(s*.045,.447-s*.049,.237)],.007,'#fcbb79')
        else:
            bar_((0,.437,.221),(.107,.038,.017),lighten(c,-.38),edge=trim)
            # Raised interlocking B's on the Bitzball caps.
            for x in (-.055,.008):
                for y in (.425,.449):
                    line([(x,y-.012,.243),(x+.028,y-.012,.243),(x+.039,y,.243),
                          (x+.032,y+.012,.243),(x,y+.012,.243),(x,y-.012,.243)],.005,'#fff7c4')
    elif i==15:
        for j,col in enumerate(('#eb76b7','#6adeda','#dae95c','#d971c5','#e6f2c9','#74e588','#ea6498')):
            a=(j-3)*.39
            K.ball((.232*math.sin(a),.324+.204*math.cos(a),.008),(.058,.049,.136),col,rot=(0,0,-a),boxy=.66)
        for s in SIDES:
            line([(s*.25,.363,.028),(s*.26,.24,.014),(s*.212,.053,.068)],[.036,.046,.012],trim)
    elif i in (6,19):
        line([(0,.478,.2),(0,.55,.092),(0,.55,-.081),(0,.433,-.209)],.031,'#ffce57' if construction else '#e58253')
    if i in (6,14,15,19,21,28):
        cups('#456583',trim,.074)
    if i in (14,21):
        mic()
    if i==28:
        for s in SIDES:
            bar_((s*.276,.235,0),(.056,.089,.062),'#253754',edge='#447b91')
            for k,col in enumerate(('#49afa4','#d556ba','#ded149')):
                bar_((s*.335,.195+.042*k,0),(.004,.013,.049),col,rot=(.3,0,0))


def crest(c, height=.16, thick=.027):
    K.extrude([(0,y,z) for y,z in [(.45,.106),(.539+height,.112),(.526+height,-.128),
                                     (.443+height,-.259),(.268,-.261),(.374,-.137)]],thick,c,mat='helm')


def aerials(c, length=.25):
    for s in SIDES:
        a = (s*.244,.326,-.076)
        b = (s*.341,.485+length,-.168)
        K.rod(a,b,.029,.009,c,edge=ICE)
        K.rod(a,(s*.286,.484,-.118),.044,.03,INK)


def flanges(c,trim,w=.24):
    for s in SIDES:
        # Flared side armour, with bevelled edges framing the lower face.
        K.hullp([(s*x,y,z) for x,y,z in [(w,.27,.047),(w+.022,.18,.029),
                 (w-.05,.089,.194),(.094,.052,.221),(.109,.175,.26),(w-.026,.235,.182),
                 (.086,.114,.158)]],c,mat='helm',bevel=.009,edge=trim)
        line([(s*.105,.094,.246),(s*.153,.15,.229),(s*.188,.195,.201)],.009,INK)
        pin(s*.172,.143,.227,.013,trim)


# Shell, accent, visor, height, width. The lower edge of each optic clears its chin guard.
SHELLS = {
 1:('#257347','#acdc52','#e352c7',.075,.22), 3:('#ae8547','#504978','#9d92e3',.043,.225),
 4:('#458b88','#304867','#a9e1d7',.133,.218), 9:('#63798a','#b3c6c4',INK,.021,.193),
 10:('#1e7898','#58bccc','#227c95',.089,.17), 11:('#963342','#edcf7e','#85bd6f',.068,.215),
 22:('#4d538e','#7393cc','#76dce4',.127,.209), 23:('#a0b2c2','#f9ecd7','#43c9ea',.023,.191),
 24:('#284844','#8cbba0','#9fd6e5',.084,.222),25:('#38564d','#f3ce52','#97cfd6',.078,.222),
 26:('#324d47','#9fbed2','#a397de',.11,.221),29:('#b54228','#5984b3','#345977',.076,.21),
 31:('#bc4124','#70b1c5','#625084',.047,.216),32:('#5087dd','#a0daff','#45245e',.043,.212),
 33:('#278584','#a8d344','#7463b6',.113,.193),34:('#217778','#715bb9','#40efa7',.071,.217),
 37:('#413f69','#b2c8da','#434361',.127,.194),42:('#ae4230','#ffc04c','#60d6de',.039,.2),
 45:('#7a6d8e','#e4daaa','#461e45',.029,.206),50:('#30263d','#625775','#ab231e',.05,.165),
 52:('#65843a','#c5c966','#eebe57',.082,.216),53:('#699b4d','#8dd8d0','#51dbc9',.095,.211),
 55:('#c04027','#f08c43','#c5ea4a',.115,.195)
}


def combat(i):
    c,trim,glass,h,w = SHELLS[i]
    if i==9:
        K.band((0,.309,0),(0,1,0),.268,.238,.494,c,bevel=.018,edge=trim)
        for y,r in ((.094,.265),(.548,.235)):
            K.torus((0,y,0),(0,1,0),r,.014,trim)
        for j in range(12):
            a = math.pi*j/6
            d = V((math.sin(a),0,math.cos(a)))
            line([d*.274+V((0,.081,0)),d*.243+V((0,.535,0))],.01,lighten(c,-.27))
            for y,r in ((.134,.267),(.487,.247)):
                K.ball(d*r+V((0,y,0)),.013,trim,segments=8,rings=6)
        bar_((0,.287,.269),(.174,.024,.017),INK,edge='#384154')
        return
    shell(c,1.083,low=-65,boxy=.71)
    # Spine and rear louvres are visible from the dungeon camera.
    for s in SIDES:
        line([(s*.118,.46,.13),(s*.132,.526,.063),(s*.121,.53,-.119),
              (s*.108,.441,-.244),(s*.114,.286,-.273)],.012,lighten(c,.21))
    bar_((0,.263,-.277),(.104,.067,.014),INK,edge=trim)
    for j in range(3):
        bar_((0,.226+j*.036,-.295),(.083,.008,.006),trim)
    cups(c,trim,.119 if i in (1,10,11,26) else .089,.246,.247)
    if i==37:
        shell(INK,1.106,low=-42,boxy=.77,squash=(.84,1,1))
    optic(glass,trim if i in (1,3,4,10,11,22,32,53) else INK,
          .319 if i!=4 else .365,w,h,.305,.018 if i!=22 else -.036,.02,.119,i in (4,24,25,45))
    if i in (1,3,10,22,24,25,26,29,31,33,34,45,52,53,55):
        flanges(c,trim)
        mouth(lighten(c,-.28),trim)
    if i in (1,52,53,55):
        # Ridged brow leading down to a pair of intake vents.
        panel([(-.17,.456),(-.084,.52),(.084,.52),(.17,.456),(.112,.4),(0,.414),(-.112,.4)],
              .235,c,.028,rim=lighten(c,.35))
        for s in SIDES:
            line([(s*.11,.44,.235),(s*.226,.422,.148),(s*.234,.373,.04)],.022,trim)
        if i in (1,52):
            K.hullp([(x,y,z) for x in (-.238,.238) for y,z in ((.4,.15),(.48,.117),(.464,.346),(.429,.349))],
                    '#214856' if i==1 else c,mat='helm',bevel=.013,edge=trim)
        if i==53:
            port(0,.127,.315,.062,STEEL)
    elif i==4:
        flanges(trim,ICE)
        for j in range(3):
            bar_((0,.137+j*.023,.251),(.085,.006,.009),'#b4c9d8')
    elif i in (10,24,25,29):
        if i==29:
            port(0,.317,.344,.085,trim,'glow_green')
        else:
            for s in SIDES:
                bar_((s*.23,.386,.124),(.048,.047,.049),INK,edge=c)
                port(s*.228,.384,.179,.036,trim)
        if i in (10,25,29):
            aerials(trim,.17)
        if i==25:
            bar_((0,.561,.018),(.08,.065,.055),INK,edge=trim)
            for s in SIDES:
                port(s*.036,.557,.079,.025,trim,'glow_red' if s>0 else 'glow_green')
        if i==24:
            crest('#ba4550',.038,.048)
    elif i==11:
        for y in (.092,.156,.217):
            line([(.232*math.sin(t),y,.342*math.cos(t)) for t in (j*.22 for j in range(-6,7))],.009,'#79a1b6')
        for t in (-1.2,-.8,-.27,.27,.8,1.2):
            line([(.232*math.sin(t),y,.342*math.cos(t)) for y in (.083,.233)],.011,INK)
        line([(0,.39,.244),(0,.535,.113),(0,.536,-.124),(0,.411,-.251)],.025,trim)
    elif i==22:
        crest('#383961',.074,.035)
        paired([(.17,.302),(.33,.409),(.235,.21)],.137,trim)
    elif i==23:
        crest('#c64832',.186,.035)
        paired([(.02,.274),(.204,.249),(.16,.091),(.031,.039)],.228,c,.039,rim=trim)
        bar_((0,.156,.266),(.014,.126,.011),INK)
        bar_((0,.177,.28),(.005,.094,.004),'#62cbd2')
    elif i in (26,37):
        if i==26:
            for y in (.278,.353):
                line([(w*t,y,.335-.121*t*t) for t in (-1,-.75,-.5,-.25,0,.25,.5,.75,1)],.01,INK)
            for s in SIDES:
                for j in range(2):
                    K.rod((s*.187,.349+j*.09,-.086),(s*.243,.392+j*.11,-.296),.074,.048,STEEL,edge=INK)
        else:
            for x in (-.091,.091):
                bar_((x,.31,.33),(.026,.1,.009),ICE,'glow_blue',bevel=.009)
            mouth(STEEL)
    elif i==31:
        for j in range(-3,4):
            x=.061*j
            bar_((x,.478,.107),(.028,.049,.071),trim)
            line([(x,.473,.111),(x,.579,.12),(x+.026,.655-.019*abs(j),.132),(x-.014,.782-.054*abs(j),.128)],
                 [.034,.058,.03,0],'#ff7931')
            line([(x,.484,.164),(x,.57,.164),(x+.012,.639-.029*abs(j),.174)],[.016,.029,0],GOLD,'glow_yellow')
    elif i in (32,33,34,45):
        for s in SIDES:
            if i==32:
                panel([(s*x,y) for x,y in [(.097,.495),(.135,.674),(.178,.702),(.18,.343),(.114,.297)]],.267,c,.033,rim=trim)
                panel([(s*x,y) for x,y in [(.014,.26),(.157,.297),(.136,.131),(.02,.049)]],.254,trim,.036)
                bar_((0,.359,.328),(.016,.277,.021),'#385198')
            elif i==45:
                for d in (.16,.42):
                    line([(0,.4,.262),(s*d*.56,.553,.219),(s*d,.72 if d<.3 else .653,.184)],[.046,.03,0],GOLD)
                panel([(-.046,.56),(.046,.56),(.035,.414),(0,.368),(-.035,.414)],.275,'#ac2641')
            else:
                line([(s*.169,.419,.074),(s*.196,.554,.106),(s*.247,.684,.1)],[.041,.029,0],trim)
            K.hullp([(s*x,y,z) for x,y,z in [(.208,.228,.053),(.282,.397,-.098),(.353,.489,-.187),
                       (.28,.184,-.087),(.229,.113,.04)]],trim,bevel=.008,edge=ICE)
        if i==34:
            crest('#684eae',.154,.046)
    elif i in (42,50):
        for s in SIDES:
            for j in range(3):
                bar_((s*(.237+.021*j),.253-.076*j,-.055),(.041,.059,.19),lighten(c,-.09*j),
                     edge=lighten(c,.26),rot=(.18,0,s*.37))
        if i==42:
            for s in SIDES:
                line([(0,.399,.246),(s*.142,.49,.23),(s*.21,.658,.204),(s*.272,.754,.169)],[.031,.046,.036,0],GOLD)
            port(0,.464,.25,.043,GOLD,'glow_green')
            flanges('#559d96',trim)
            mouth('#51b294',ICE)
        else:
            panel([(0,.227),(.141,.047),(-.141,.047)],.272,INK,.04,rim=STEEL)
            for j in range(3):
                bar_((0,.087+j*.035,.316),(.078-.023*j,.006,.008),STEEL)
            line([(-.252,.257,.116),(-.207,.383,.197),(0,.434,.25),(.207,.383,.197),(.252,.257,.116)],.03,trim)


MASKS = {16,35,36,38,39,40,41,43,46,47,54}


def mask(i):
    if i in (16,38,47):
        if i==16:
            bar_((0,.295,0),(.248,.248,.214),'#293054',edge='#4f6795',bevel=.04)
            bar_((0,.299,.208),(.231,.22,.047),'#a33661',edge='#f1869a',bevel=.029)
            bar_((0,.297,.26),(.21,.199,.013),INK)
            for j,c in enumerate(('#43cccf','#97d64d','#f8d749','#d35c86','#5bb9b5','#67dd8c')):
                x = -.192+.064*j
                bar_((x+.032,.558,0),(.027,.029,.061),c)
                rings=[]
                for k in range(11):
                    dx = .009*math.sin(.99*k)
                    y = .119+k*.036
                    rings.append([(x+u+dx,y,z) for u,z in [(0,.27),(.064,.27),(.064,.282),(0,.282)]])
                K.solid(rings,[c],mat='glass')
            cups('#34658a','#75c7cf',.097,.27,.244)
        elif i==47:
            bar_((0,.282,0),(.218,.213,.177),'#ca855b',bevel=.004)
            for k in range(9):
                for j in range(3):
                    bar_(((k-4)*.05,.44+j*.056,-.05-j*.043),(.025,.039,.236-j*.039),
                         ['#65283b','#904155','#421f36'][(k+j*j)%3],bevel=0)
            bar_((0,.279,.175),(.241,.071,.035),INK)
            for j in range(12):
                bar_(((j-5.5)*.032,.278,.214),(.016,.038,.008),['#6931ab','#dc54d1','#fda4eb'][j%3],bevel=0)
            bar_((0,.162,.181),(.075,.013,.01),'#703544')
        else:
            bar_((0,.291,0),(.197,.26,.186),'#904628',edge='#dd9660',bevel=.031)
            for j in range(-2,3):
                bar_((j*.075,.516,.046),(.035,.16-.039*abs(j),.097),'#ba743b',edge=GOLD)
                bar_((j*.075,.552,.145),(.008,.084-.038*abs(j),.007),'#572e24')
            for s in SIDES:
                bar_((s*.195,.257,-.011),(.032,.159,.154),'#ac6735',edge='#eab564')
                port(s*.09,.31,.207,.058,'#d8984d','glow_green')
                line([(s*.14,.219,.194),(s*.06,.168,.209),(s*.113,.092,.204)],.015,GOLD)
            panel([(-.042,.37),(.042,.37),(0,.137)],.223,'#d18a4a',.026)
        return
    if i==46:
        shell('#8c4529',1.07,low=-48,boxy=.91)
        for s in SIDES:
            for z,r,c in [(-.01,.109,'#d7893a'),(.043,.079,'#83432b'),(.063,.048,'#fcba71')]:
                K.ball((s*.254,.305,z),(r,r,.044),c)
            K.ball((s*.093,.304,.195),(.117,.111,.065),'#eca55b')
            K.ball((s*.097,.296,.244),(.061,.032,.021),INK)
            bar_((s*.095,.339,.251),(.07,.024,.022),'#804026',rot=(0,0,s*.25))
        K.ball((0,.169,.236),(.165,.137,.115),'#dc9854',boxy=.78)
        K.ball((0,.236,.312),(.082,.053,.037),'#804026')
        for s in SIDES:
            K.ball((s*.033,.238,.345),(.017,.014,.009),INK)
        line([(-.119,.135,.319),(0,.123,.352),(.116,.124,.321)],.008,'#563029')
        return
    c = {35:'#ae663e',36:'#8e5f60',39:'#89acb8',40:'#e0ad38',41:'#df9342',43:'#b32047',54:'#e7e0da'}[i]
    dark,light = lighten(c,-.48),lighten(c,.29)
    jaw = '#dfb28b' if i==35 else '#53618b' if i==36 else c
    shell(c,1.055,low=-27,boxy=.83,squash=(1,1,.89))
    bar_((0,.142,.121),(.161,.103,.106),dark,bevel=.043)
    panel([(-.144,.118),(.144,.118),(.112,.041),(0,.026),(-.112,.041)],.229,jaw,.028)
    for s in SIDES:
        K.ball((s*.094,.281,.195),(.089,.065,.045),INK,rot=(0,0,s*.18))
        if i==41:
            port(s*.108,.283,.263,.073,light)
        elif i!=54:
            pin(s*.095,.275,.244,.028,'#e64d21','glow_red')
        if i!=41:
            bar_((s*.097,.344,.218),(.107,.03,.037),c,edge=light,rot=(0,0,s*(.32 if i in (43,54) else .19)))
        panel([(s*.059,.223),(s*.166,.252),(s*.192,.181),(s*.112,.127),(s*.068,.152)],.213,jaw,.029)
        line([(s*.144,.403,.145),(s*.206,.392,.101),(s*.238,.294,.032),(s*.201,.163,.104),(s*.124,.088,.152)],.023,dark)
    panel([(-.034,.166),(0,.25),(.034,.166)],.247,INK,.01)
    if i in (35,41):
        bar_((0,.136,.236),(.13,.013,.013),INK)
        if i==41:
            cups(c,STEEL,.078,.235)
            bar_((0,.147,.244),(.036,.08,.018),light)
    else:
        bar_((0,.135,.242),(.106,.037,.012),INK)
        for j in range(-3,4):
            for y in (.12,.15):
                bar_((j*.026,y,.258),(.011,.013,.007),light if i!=43 else GOLD,bevel=.003)
    if i in (43,54):
        for s in SIDES:
            if i==43:
                line([(s*.103,.422,.129),(s*.131,.52,.18),(s*.179,.621,.219),(s*.168,.735,.239)],[.058,.041,.023,0],c)
                K.ball((s*.027,.52,-.175),(.151,.152,.138),'#342a40')
            else:
                line([(s*.174,.348,.034),(s*.34,.517,.036),(s*.438,.383,.102),(s*.302,.224,.18),(s*.448,.054,.2)],
                     [.049,.046,.045,.027,0],light)
                line([(s*.054,.529,.078),(s*.063,.483,.166),(s*.024,.391,.221),(s*.036,.32,.26)],
                     [.024,.029,.024,.009],'#b22639')
            panel([(s*.065,.114),(s*.107,.114),(s*.101,.184)],.267,'#ffe7c9',.01)
    elif i==36:
        cups('#594973',STEEL)
        mouth('#444576')
        for s in SIDES:
            port(s*.198,.297,.157,.042,STEEL,'glow_green')
    elif i in (39,40):
        for s in SIDES:
            line([(s*.03,.525,-.01),(s*.129,.5,.086),(s*.176,.421,.115),(s*.17,.394,.164)],.014,light)
            pin(s*.177,.391,.174,.014,dark)


def build(art_id, clear=True):
    if clear:
        K.clear_scene_objects()
    K.R.PIECES.clear()
    i = int(art_id)
    covers = 'head'
    if i in (0,2,7,8,17,27,30,51):
        street(i)
        covers = None if i == 27 else 'hair'
    elif i in CAPS:
        cap(i)
        covers = 'hair'
    elif i in MASKS:
        mask(i)
    elif i == 5:
        h5()
    elif i == 12:
        h12()
    else:
        combat(i)
    obj = K.make_object('helm ' + art_id, K.R.take())
    if covers:
        obj['covers'] = covers
    return obj


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    review = '--review' in argv
    ids = [a for a in argv if not a.startswith('--')] or [str(i) for i in range(57) if i not in (20,44,48,49)]
    K.reset()
    K.R.GAME_LIFT = 1.3  # the game's light is dimmer than the studio's
    os.makedirs(K.MODELS, exist_ok=True)
    os.makedirs(K.REVIEW, exist_ok=True)
    if review:
        K.R.studio()
    for art_id in ids:
        obj = build(art_id)
        K.export_object('helm-' + art_id, [obj])
        if review:
            K.render_views([obj], os.path.join(K.REVIEW, 'h%s_%%d.png' % art_id), [(-62, 10), (-118, 10)], size=(360, 360), look=(0, 0.3, 0.02), ortho=0.9, cam_dist=6)


if __name__ == '__main__':
    main()
