"""Motocross prototype. Run in Blender 5.3 with --background --python build.py.
Coordinates follow the concept's top row. X is distance from the median plane,
Y the side drawing's horizontal axis, H the height measured down from the sheet.
The production origin is the Citizen neck pivot, with forward along Blender -Y.
"""
from math import sin, cos, radians, pi
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
S = 1 / 610
SIDES = (-1, 1)
PREFIX = 'MX | '
groups = {}
materials = {}


def pos(pt):
    x,y,h = pt
    return Vector((x,y-708,402-h))*S


def span(a,b,n):
    return [a+(b-a)*j/n for j in range(n+1)]


def lerp(a,b,t):
    return a+(b-a)*t


def sample(rows,y):
    for a,b in zip(rows, rows[1:]):
        if y <= b[0]:
            return [lerp(x,z,(y-a[0])/(b[0]-a[0])) for x,z in zip(a[1:],b[1:])]
    return rows[-1][1:]


def rgba(hexstr):
    return tuple(((int(hexstr[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)


def finish(key,name,hue,rough,metal,grain=0,coat=0):
    mat = bpy.data.materials.new(name)
    materials[key] = mat
    mat.use_nodes = True
    mat.diffuse_color = rgba(hue)
    mat.roughness,mat.metallic = rough,metal
    tree=mat.node_tree
    bsdf=tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = mat.diffuse_color
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Coat Weight'].default_value = coat
    bsdf.inputs['Coat Roughness'].default_value = .075 if key=='lens' else .27
    if grain:
        xyz=tree.nodes.new('ShaderNodeTexCoord')
        tex=tree.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=grain
        tex.inputs['Detail'].default_value=3
        bump=tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.36 if key=='hide' else .18
        bump.inputs['Distance'].default_value=.00082 if key=='hide' else .00034
        xyz.location=(-860,0)
        tex.location=(-645,0)
        bump.location=(-350,0)
        tree.links.new(xyz.outputs['Object'],tex.inputs['Vector'])
        tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
    return mat


def palette():
    finish('sage','01 | Olive ceramic','42563e',.63,.23,265,.042)
    finish('moss','02 | Recess olive','253425',.64,.1,265)
    finish('rim','03 | Edge enamel','59694e',.52,.2,250)
    finish('seal','04 | EPDM gasket','16171c',.68,0,265)
    finish('foam','05 | Charcoal lining','282731',.9,0,143)
    finish('graphite','06 | Graphite shell','424248',.46,.36,260)
    finish('steel','07 | Satin gunmetal','666571',.38,.63,310)
    finish('edge','08 | Buckle chamfer','aaa9b2',.29,.76)
    finish('black','09 | Deep grille','08090f',.82,0)
    finish('hide','10 | Saddle leather','593324',.68,.02,188,.045)
    finish('edgehide','11 | Burnished edge','38201a',.61,.04,178)
    finish('thread','12 | Waxed linen','c49365',.86,0)
    finish('iris','13 | Polycarbonate edge','6f275e',.23,.3,0,.46)
    finish('etch','14 | Lens engraving','c67eb1',.34,.42)
    mat=finish('lens','15 | Rose mirror','902474',.215,.68,0,.38)
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=rgba('822060')
    p.inputs['Emission Strength'].default_value=.22
    p.inputs['Thin Film Thickness'].default_value=375


def mesh(name,vertices,faces,key,bevel=0,smooth=True):
    data=bpy.data.meshes.new(name)
    data.from_pydata([pos(v) for v in vertices],[],faces)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000001)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    for f in bm.faces:
        f.smooth=smooth
    bm.to_mesh(data)
    bm.free()
    data.update()
    data.set_sharp_from_angle(angle=radians(40))
    data.materials.append(materials[key])
    obj=bpy.data.objects.new(name,data)
    groups[part].objects.link(obj)
    obj.parent=roots[part]
    if bevel:
        m=obj.modifiers.new('Rolled edge','BEVEL')
        m.width=bevel*S
        m.segments=3 if bevel>=1.5 else 2
        m.angle_limit=radians(31)
        m.harden_normals=True
        m=obj.modifiers.new('Panel normals','WEIGHTED_NORMAL')
        m.keep_sharp=True
        m.weight=40
    return obj


def surface(name,grid,key,thick,bevel=0):
    """Regular outer skin with a corresponding inner skin and finished perimeter."""
    points=[p for row in grid for p in row]
    back=[tuple(Vector(p)+Vector(thick(p) if callable(thick) else thick)) for p in points]
    n=len(points)
    u,v=len(grid),len(grid[0])
    faces=[]
    for i in range(u-1):
        for j in range(v-1):
            a=i*v+j
            q=(a,a+1,a+v+1,a+v)
            faces.extend([q,tuple(k+n for k in reversed(q))])
    loop=list(range(v))+[v*i+v-1 for i in range(1,u)]+list(range(n-2,n-v-1,-1))+[v*i for i in range(u-2,0,-1)]
    for a,b in zip(loop,loop[1:]+loop[:1]):
        faces.append((a,b,b+n,a+n))
    return mesh(name,points+back,faces,key,bevel)


def solid(name,rows,key,bevel=0,smooth=True):
    n=len(rows[0])
    verts=[p for row in rows for p in row]
    faces=[]
    for j in range(len(rows)-1):
        for k in range(n):
            a,b=j*n+k,j*n+(k+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([tuple(range(n)),tuple(range(len(verts)-n,len(verts)))])
    return mesh(name,verts,faces,key,bevel,smooth)


def panel(name,points,delta,key,b=1):
    return solid(name,[points,[Vector(p)+Vector(delta) for p in points]],key,b,False)


def block(name,c,d,key,b=.8):
    x,y,z=c
    u,v,w=[a/2 for a in d]
    return panel(name,[(x+i*u,y+j*v,z-w) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],(0,0,w*2),key,b)


def tubes(name,paths,r,key,n=7):
    # One mesh per family of wires or stitches.
    verts,faces=[],[]
    for path in paths:
        pts=list(map(Vector,path))
        start=len(verts)
        guide=Vector((0,0,1))
        for j,p in enumerate(pts):
            t=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
            if abs(t.dot(guide))>.98:
                guide=Vector((1,0,0)) if abs(t.x)<.95 else Vector((0,1,0))
            u=guide.cross(t).normalized()
            guide=t.cross(u).normalized()
            base=len(verts)
            verts.extend([p+r*(u*cos(k*2*pi/n)+guide*sin(k*2*pi/n)) for k in range(n)])
            if j:
                for k in range(n):
                    a,b=base+k,base+(k+1)%n
                    faces.append((a,b,b-n,a-n))
        faces.extend([tuple(range(start,start+n)),tuple(range(base,base+n))])
    return mesh(name,verts,faces,key)


def wire(name,path,r,key,n=8):
    return tubes(name,[path],r,key,n)


def bolt(s,x,y,h,r=4.4):
    wire('Countersunk socket',[(s*(x-2),y,h),(s*(x+.3),y,h)],r,'seal',18)
    wire('Socket head',[(s*x,y,h),(s*(x+.85),y,h)],r*.69,'steel',16)
    wire('Hex recess',[(s*(x+.6),y,h),(s*(x+1.1),y,h)],r*.39,'black',6)


# Cross sections measured from the front and right elevations, from brim to occiput.
DOME=[(512,29,148),(527,69,129),(548,94,111),(571,113,94),(600,128,77),
      (632,137,62),(666,144,53),(702,148,48),(733,149,48),(768,147,51),
      (802,141,59),(830,132,70),(856,119,84),(877,101,102),(894,78,124),
      (908,50,146),(916,18,170)]


def dome(y,a,lift=0):
    width,top=sample(DOME,y)
    t=radians(a)
    # Broad shoulders in front. The ribs continue down the back of the
    # helmet at full width, instead of meeting at a point above the strap.
    lateral=abs(sin(t))**.865 * (-1 if a<0 else 1)
    if y>802:
        width=141
        y=802+(y-802)*max(.01,cos(t))**.92
    return ((width+lift)*lateral,y,185-(185-top+lift)*max(0,cos(t))**.86)


def crown():
    global part
    part='Crown'
    ys=[row[0] for row in DOME]
    def hood(name,ya,yb,a,b,col,lift):
        cuts=[ya]+[y for y in ys if ya<y<yb]+[yb]
        return surface(name,[[dome(y,t,lift) for t in span(a,b,max(5,int(abs(b-a)/5)))] for y in cuts],
                       col,lambda p:(-p[0]*.037,0,(185-p[2])*.06),1.15)
    hood('Continuous recessed bed',512,916,-91,91,'seal',-2.3)
    hood('Central spine',519,915,-11.1,11.1,'sage',1.7)
    for i,col in [(0,'seal'),(1.6,'moss'),(3,'sage')]:
        profile=[(33-i,104+i),(26-i,109+i),(22-i,122-i)]
        surface('Rear crown tab',[[(w*t,879+(h-104)*.8-2.8*t*t+i,h)
                for t in span(-1,1,10)] for w,h in profile],col,(0,-10,0),.86)
    for s in SIDES:
        hood('Longitudinal flange',521,914,s*12,s*35.4,'sage',4)
        hood('Temple plate',525,832,s*36.1,s*89,'sage',1.4)
        hood('Rear quadrant',833,914,s*36.1,s*89,'sage',1.4)
        wire('Spine channel',[dome(y,s*11.54,1) for y in ys[1:-1]],1.35,'seal')
        # Crown vent follows the same sections as the shell.
        for start,end,angle,w,l,col in [(574,656,49,6.2,3,'graphite'),(577,653,49,5,4,'seal'),(581,649,49,3.4,4.6,'black')]:
            surface('Crown air intake',[[dome(y,s*t,l) for t in span(angle-w,angle+w,4)] for y in span(start,end,9)],
                    col,(-s*1.8,0,1.4),.48)
        tubes('Intake baffles',[[dome(y,s*46,5),dome(y-1,s*52,5)] for y in span(586,644,8)],.68,'graphite')
        # Broad circular recess underneath the elastic.
        for rad,x,tint in [(94,156,'seal'),(90,158,'graphite'),(70,159,'seal'),(68,160,'graphite')]:
            grid=[]
            for a in span(-1.37,1.37,30):
                y=744+rad*sin(a)
                grid.append([(s*(x-.00131*(y-731)**2-.00226*(192-h)**2-8*min(1,max(0,(h-140)/42))),y,h)
                             for h in span(208-rad*cos(a),208,7)])
            surface('Goggle pivot',grid,tint,(-s*7,0,0),1)
        bolt(s,149,752,131,3.6)
    # Projecting sun peak is split into keyed panels that overlap the brow.
    def peak(t,u,lift=0):
        x=145*t
        k=abs(t)
        y=lerp(481+61*k*k+9*k**6,559+128*k*k,u)
        h=lerp(149+7*k*k,102+56*k*k,u)+4*u*(1-u)
        return (x,y,h-lift)
    def peakskin(a,b,key,lift,depth):
        grid=[[peak(t,u,lift) for t in span(a,b,10)] for u in span(0,1,7)]
        surface('Peak',grid,key,(0,-2,depth),1.45)
    peakskin(-.974,.974,'seal',-5,19)
    peakskin(-.245,.245,'sage',1.6,19)
    for s in SIDES:
        peakskin(.257*s,.997*s,'sage',3,21)
        grid=[]
        for x,y,top,bottom in [(144,554,154,173),(146,586,149,175),(147,632,151,179),
                               (148,668,155,182),(149,687,158,183)]:
            grid.append([(s*(x+v*.55),y-7*v**3,lerp(top,bottom,v)) for v in (0,.4,1)])
        surface('Peak mounting wing',grid,'sage',(-s*13,0,0),1.6)
        bolt(s,148,651,166,5)
    # Recessed tab in the brow.
    for y,h,w,key in [(557,104,50,'seal'),(554,104,46,'moss')]:
        block('Peak tab',(0,y,h+4),(w,8,8),key,1.1)
    surface('Brow lip', [[(x,482+61*(x/146)**2+9*(x/146)**6+u,168+7*(x/146)**2+v)
                         for x in span(-144,144,40)] for u,v in [(0,1),(2,5),(8,6),(34,5)]],
            'seal',(0,0,-6),.9)


# Goggle coordinates give width, depth, upper edge and lower edge. The lower
# edge steps over the nose rather than cutting across the chin guard.
LENS=[(0,515,181,268),(26,517,181,268),(32,519,181,270),(49,524,182,293),
      (55,526,182,294),(77,537,183,286),(92,550,184,278),(102,565,185,260),
      (112,583,186,255),(121,605,188,248),(127,627,190,246),(131,646,192,239)]


def glass(t,v,offset=0):
    y,top,bottom=sample(LENS,abs(t))
    return (t+offset*t*.0054,y-offset*.89,lerp(top,bottom,v))


def goggles():
    global part
    part='Goggles'
    ts=[-p[0] for p in LENS[:0:-1]]+[p[0] for p in LENS]
    def layer(name,start,end,d,key):
        surface(name,[[glass(x,v,d) for x in ts] for v in span(start,end,6)],key,
                lambda p:(-.017*p[0],3,0),.68)
    layer('Interior backing',-.08,1.265,-12,'foam')
    layer('Recessed lens gasket',-.049,1.103,-5,'seal')
    layer('Bevelled purple rim',-.004,1.015,-1.2,'iris')
    layer('Rose panoramic shield',.019,.975,0,'lens')
    for v in (.038,.926):
        wire('Polished lens edge',[glass(x,v,.13) for x in ts],.85,'etch')
    wire('Upper registration line',[glass(x,.217,.42) for x in span(-62,62,20)],.34,'etch',5)
    for s in SIDES:
        wire('Visor etching',[glass(s*x,v,.49) for x,v in [(62,.217),(72,.349),(84,.482),
             (78,.55),(75,.574),(70,.806),(56,.891)]],.39,'etch',5)
        wire('Visor catchlight',[glass(s*x,v,.35) for x,v in [(95,.845),(106,.722),(114,.59),(118,.487)]],.48,'etch',5)
    harness()


# The strap wraps around the shell. Arc length drives the spacing of the stitches.
def strap(t,off=0,v=0):
    # Straight run at each temple flowing into an elliptical back.
    if t < 0:
        x,y=128+27*(1-(t/110)**2),628+.8*(t+110)
    elif t<60:
        x,y=155+.045*t,716+t
    else:
        a=(t-60)/151
        x,y=157.7*cos(a),776+146*sin(a)
    a=max(0,(t-60)/151)
    return (x+off*cos(a),y+off*sin(a),212-.117*(y-628)+22*v)


def harness():
    end=60+151*pi*.5
    def p(s,t,u,v):
        x,y,h=strap(t,u,v)
        return (s*x,y,h)
    for s in SIDES:
        surface('Lens retainer',[[p(s,t,off,v) for v in (-1.16,0,1.16)]
                for t,off in [(-117,2),(-111,6),(-104,4),(-89,1)]],'seal',(-s*11,4,0),1.6)
        for off,key,vv in [(3,'edgehide',1.05),(5.1,'hide',.943)]:
            surface('Wraparound leather strap',[[p(s,t,off,v) for v in (-vv,0,vv)] for t in span(-110,end,56)],
                    key,lambda q:(-s*5*max(.05,abs(q[0])/160),-5*max(0,(q[1]-776)/146),0),1)
        for side in SIDES:
            segments=[[p(s,t,5.83,side*.782),p(s,t+3.55,5.83,side*.782)] for t in span(-101,end-5,67)]
            tubes('Saddle stitch',segments,.62,'thread',5)
            wire('Piped leather edge',[p(s,t,4.5,side*.93) for t in span(-108,end,54)],.98,'edgehide',6)
        for t in (-107,-99,157,165):
            wire('Return seam',[p(s,t,5.8,v) for v in (-.86,.86)],.64,'thread')
        # Lift the buckle off the belt. Two metal loops with open slots and
        # a raised catch over the central tongue.
        def buckle(name,x,u,v,w,h,d,key,bevel=1.4):
            points=[(s*x,y,199-(y-735)*.12+v+b*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)] for y in (735+u+a*w/2,)]
            panel(name,points,(-s*d,0,0),key,bevel)
        buckle('Buckle backing',164,0,0,58,57,9,'seal',3)
        for k in SIDES:
            for u in (9,29):
                buckle('Buckle stile',172,k*u,0,6,60,10,'steel',2.3)
            for v in (-29,29):
                buckle('Buckle return',172,k*19,v,24,7,10,'edge',2.3)
            buckle('Folded leather',168,k*44,0,20,43,9,'hide',2)
            for j in (-1,1):
                tubes('Fold stitch',[[(s*168.2,y,199-(y-735)*.12+j*17)
                                      for y in (start,start+3.4)]
                                      for start in (735+44*k+dx for dx in (-8,-3,2))],.54,'thread',6)
            buckle('Keeper loop',157,92+k*5,0,3,46,8,'edgehide',1)
        buckle('Release catch',175,0,0,24,38,9,'steel',2.5)
        buckle('Latch pin',176,0,0,2,25,2,'edge',.4)
    # Offset keeper on the rear.
    def keeper(t,v):
        x,y,h=strap(t,7,v)
        return (-x,y,h)
    for t in (144,173):
        wire('Rear keeper',[keeper(t,-1.1),keeper(t,1.1)],3.1,'steel')
    for v in (-1.05,1.05):
        wire('Rear keeper rail',[keeper(t,v) for t in (144,159,173)],3,'edge')


# Chin, rising cheek line and rear band share a continuous sweep.
JAW=[(0,508,285,429),(23,510,285,429),(27,511,286,427),(47,519,307,417),
     (62,526,305,405),(79,539,299,391),(98,557,290,380),(114,581,279,371),
     (128,612,267,363),(140,650,254,357),(144,669,248,353)]
SIDE=[(669,144,246,354),(685,155,239,370),(719,161,231,366),
      (763,161,223,357),(794,158,218,349),(815,155,215,329),(849,147,210,313),
      (878,128,212,293),(900,102,208,279),(911,80,207,275),(918,47,206,261),(921,0,206,260)]


def cheek(x,v,offset=0):
    y,hi,lo=sample(JAW,abs(x))
    # Slope back under the chin. Raised rail breaks the upper bevel.
    t=x/144
    k=abs(t)
    bump=sample([(0,0),(.15,5),(.52,4),(.89,-3),(1,-9)],v)[0]
    d=bump+offset
    return (x+t*d,y-(1-k**2)*d+18*v**3*(1-k),lerp(hi,lo,v))


def jaw():
    global part
    part='Guard'
    xx=[-p[0] for p in JAW[:0:-1]]+[p[0] for p in JAW]
    for vs,offset,key in [([0,.15,.52,.89,1],0,'sage'),([-.168,-.047,.025],-3,'seal'),
                          ([-.008,.08,.123],1.3,'rim'),([.9,.958,1.008],-.8,'moss')]:
        surface('Cheek bridge',[[cheek(x,v,offset) for x in xx] for v in vs],key,
                lambda p:(-p[0]*.057,7,0),1.1)
    for s in SIDES:
        # Raised contours follow the arch of the jaw.
        for x in (48,78):
            wire('Jaw panel split',[cheek(s*x,v,.36) for v in (0,.15,.52,.89,1)],.78,'moss')
        for v,key,r in [(.139,'moss',1.2),(.16,'rim',.49)]:
            wire('Upper chamfer',[cheek(s*x,v,.68) for x,_,_,_ in JAW],r,key)
        # Grill follows the curving side wall, with actual cells between vanes.
        def vent(u,v,l):
            x=lerp(96+7*(1-v),135,u)
            return cheek(x*s,lerp(.425+.023*u,.748-.034*u,v),l)
        for key,off,inset in [('moss',2,-.069),('seal',3.5,0),('black',4.1,.078)]:
            surface('Cheek vent',[[vent(u,v,off) for u in span(inset,1-inset,9)] for v in span(inset,1-inset,3)],
                    key,(-2.1*s,1.5,0),.47)
        tubes('Vent divider',[[vent(u,v,4.55) for v in (.069,.93)] for u in span(.124,.88,6)],.86,'graphite',6)
        tubes('Vent louvre',[[vent(u,v,4.86) for u in span(.07,.93,9)] for v in (.29,.5,.71)],.89,'graphite',6)
        # The wide side box is separate from the tapering rear cheek ring.
        for start,stop,off,material in [(669,921,-4,'seal'),(669,802,4,'sage'),(804,869,1,'sage'),(871,921,0,'sage')]:
            vals=[start]+[y for y,x,h,b in SIDE if start<y<stop]+[stop]
            rows=[]
            for y in vals:
                w,hi,lo=sample(SIDE,y)
                arc=max(0,min(1,(y-790)/132))
                rows.append([(s*(w+(1-arc)*dx),y+arc*dx,z) for dx,z in
                             [(off-10,hi),(off,hi+13),(off,lo-21),(off-12,lo)]])
            surface('Temple fairing',rows,material,lambda p:(-s*8*min(1,abs(p[0])/115),-8*max(.05,(p[1]-800)/118),0),1.75)
        # Deep front ports with six parallel blades.
        def louvre(y,outline,key,d):
            panel('Forward intake',[(s*x,y,z) for x,z in outline],(0,d,0),key,1)
        louvre(662,[(137,242),(152,242),(170,258),(170,331),(149,354),(137,348)],'sage',22)
        louvre(659,[(140,253),(153,253),(165,264),(165,326),(146,344),(140,340)],'seal',6)
        louvre(657,[(143,262),(152,262),(161,270),(161,325),(145,337)],'black',6)
        for k in range(6):
            block('Intake vane',(s*152,656,272+10*k),(16,5,5.4),'graphite',1.5)
        bolt(s,165,719,310,3)
        # Shallow moulded step at the hinge and a rebated lower edge.
        def fairing(y,v,d):
            w,hi,lo=sample(SIDE,y)
            return (s*(w+4+d),y,lerp(hi+13,lo-21,v))
        for seam in (692,781):
            wire('Side panel reveal',[fairing(seam+6*v,v,.12) for v in (0,.4,1)],.73,'moss')
        surface('Temporal rail',[[fairing(y,v,d) for y in [688,719,763,794,799]]
                for v,d in [(.12,.2),(.15,1.7),(.19,.3)]],'sage',(-s*3,0,0),.45)
        # Rear air return and padded neck roll.
        for width,off,key in [(9,0,'moss'),(6,1.1,'seal'),(3.5,1.7,'black')]:
            surface('Nape slot',[[(s*(110+x),894-.85*x+off,h) for x in (-width,0,width)]
                    for h in (232,265)],key,(-s*4,-6,0),1.3)
        pad=[]
        for y,w,hi,lo in SIDE:
            rise=max(0,(y-799)/122)
            pad.append([(s*(w+dx*(1-rise)),y+dx*rise,z) for dx,z in [
                (-23,hi+10),(-8,lo-17),(-17,lo+3),(-35,lo+14),(-47,lo+13),(-41,lo-15)]])
        surface('Impact liner',pad,'foam',lambda p:(-s*5,-5,0),1.65)
        for i in (0,1):
            line=[(s*(w-11-i*5),y-8,lo-6+7*i) for y,w,hi,lo in SIDE[3:-1]]
            wire('Rear piping',line,2.9,'seal')
        for k in range(3):
            block('Nape rib',(s*(43+12*k),904-k*3,288),(7,23,30),'graphite',2)
    # Curved collar connects the neck support to the lower rim.
    for d,z,mat in [(0,0,'seal'),(-1,10,'foam'),(-7,19,'seal')]:
        surface('Nape collar',[[(x,914+d-.0057*x*x+v,h+z+.001*x*x)
                for x in span(-118,118,32)] for v,h in [(-6,253),(0,264),(-2,280),(-15,287)]],
                mat,(0,-26,0),1.2)
    block('Nape insert',(0,920,236),(58,9,25),'moss',2.6)
    block('Nape rail',(0,925,234),(52,4,19),'sage',1.9)
    block('Rear neck support',(0,905,294),(77,26,57),'seal',7)
    block('Rear pad',(0,917,295),(55,8,44),'graphite',3)
    block('Rear inset',(0,920,294),(46,6,37),'foam',3)
    for x in (-18,18):
        block('Rear inset groove',(x,923,296),(2,2,30),'seal',.55)
    for h in (282,305):
        block('Rear inset lip',(0,923,h),(45,2,2),'graphite',.5)
    mouth()


def mouth():
    # Each row is a change of section through the breathing valve.
    def p(x,h,d):
        return (x,494+.0047*x*x+max(0,336-h)*.47+max(0,h-385)*.36+d,h)
    for s in SIDES:
        for d,col,scale in [(3,'seal',1.05),(0,'graphite',1)]:
            # Use a fan with an intermediate ridge to match the actual curvature.
            grid=[]
            for h,w in [(308,22),(326,36),(336,46),(356,45),(376,44),(402,41),(426,24)]:
                grid.append([p(s*w*t*scale,h,d) for t in span(0,1,5)])
            surface('Chin armour',grid,col,(0,16,0),1.1)
            outline=[(31,336),(69,331),(67,355),(42,375),(31,364)]
            panel('Valve cheek', [p(s*x*scale,h,d+.9) for x,h in outline],(0,14,0),col,1.3)
        wire('Mouth inlet',[p(s*28,326,-1),p(s*33,335,-1)],1.55,'black')
        wire('Locking pin',[p(s*43,357,0),p(s*43,357,-1.8)],2,'steel',10)
    for d,col,w in [(-3,'seal',33),(-5,'steel',30),(-7,'black',27)]:
        surface('Breather bezel',[[p(k*width,h,d) for k in span(-1,1,8)]
                                  for h,width in [(334,18),(355,w),(395,w),(419,17)]],col,(0,6,0),1.4)
    for h,w in [(345,20),(361,26),(378,26),(395,25),(410,19)]:
        surface('Breather fin',[[p(k*w,z,-13+off) for k in span(-1,1,8)]
                for z,off in [(h-6,4),(h-3,1.5),(h+4,1.5),(h+6,4)]],'steel' if h==345 else 'graphite',(0,7,0),.83)
    surface('Nose cap',[[p(t*w,h,-2.5) for t in span(-1,1,6)] for w,h in [(22,309),(16,329)]],
            'steel',(0,6,0),.92)


def lining():
    global part
    part='Crown'
    for s in SIDES:
        # Interior cheek pads and rolled brow seal leave the neck socket open.
        surface('Temple liner',[[(s*x,y,z) for x,z in [(w-6,152),(w-2,223),(w-9,257),(w-19,268)]]
                for w,y in [(97,612),(117,636),(134,672),(143,728),(138,797),(116,854),(74,894),(0,909)]],
                'foam',(-s*14,-3,0),2.8)
        for j in range(3):
            wire('Ear cushion',[(s*x,y,190+j*18) for x,y in [(81,628),(106,659),(121,720),(123,790),(101,850)]],8,'seal')
    surface('Brow seal',[[glass(t,v,-11) for t in span(-130,130,26)] for v in (-.24,-.1,.005)],'seal',(0,16,0),2)
    surface('Brow rubber',[[(x,y,h+d) for t in span(-125,125,32)
            for x,y,h in [glass(t,0,7)]] for d in (-11,1)],'seal',(0,18,0),1.45)
    part='Guard'
    xlist=[-p[0] for p in JAW[:0:-1]]+[p[0] for p in JAW]
    surface('Jaw padding',[[cheek(x,v,-13) for x in xlist] for v in (-.088,.05,.47,.81,.99)],
            'foam',lambda p:(-p[0]*.079,9,0),2.1)


def build():
    global scene,roots
    scene=bpy.data.scenes.new(PREFIX+'Helmet')
    bpy.context.window.scene=scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.length_unit='CENTIMETERS'
    roots={}
    for name in ('Crown','Goggles','Guard','Studio'):
        col=bpy.data.collections.new(PREFIX+name)
        groups[name]=col
        scene.collection.children.link(col)
        if name!='Studio':
            root=bpy.data.objects.new('MX '+name,None)
            root.empty_display_size=.035
            col.objects.link(root)
            roots[name]=root
    roots['Crown']['covers']='head'
    palette()
    crown()
    goggles()
    jaw()
    lining()
    studio()
    bpy.context.view_layer.update()
    return scene


def studio():
    global camera
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=4
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Warm porcelain')
    scene.world.use_nodes=True
    nodes=scene.world.node_tree.nodes
    links=scene.world.node_tree.links
    bg=nodes.get('Background')
    bg.inputs[0].default_value=(.52,.56,.64,1)
    bg.inputs[1].default_value=.36
    mix=nodes.new('ShaderNodeMixShader')
    camera_ray=nodes.new('ShaderNodeLightPath')
    wall=nodes.new('ShaderNodeBackground')
    wall.inputs[0].default_value=(1,.99,.98,1)
    wall.inputs[1].default_value=7
    links.new(camera_ray.outputs['Is Camera Ray'],mix.inputs[0])
    links.new(bg.outputs[0],mix.inputs[1])
    links.new(wall.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],nodes.get('World Output').inputs[0])
    target=Vector((0,-.02,.28))
    def aim(o,p):
        o.location=p
        o.rotation_euler=(target-Vector(p)).to_track_quat('-Z','Y').to_euler()
        groups['Studio'].objects.link(o)
    def softbox(name,p,size,watts,color):
        light=bpy.data.lights.new(name,'AREA')
        light.energy=watts
        light.color=color
        light.shape='RECTANGLE'
        light.size,light.size_y=size
        aim(bpy.data.objects.new(name,light),p)
    softbox('Warm key',(-.97,-1.6,1.9),(1.16,1.3),71,(1,.94,.85))
    softbox('Cold rim',(.55,1.48,1.4),(1.65,.64),51,(.78,.9,1))
    softbox('Soft fill',(1.35,-1.1,.68),(.43,1.1),15,(.82,.87,1))
    softbox('Visor strip',(-1.04,-1.2,.43),(.22,1.15),16,(1,.8,.97))
    softbox('Visor strip R',(.5,-1.6,.51),(.23,1.32),19,(1,.89,1))
    softbox('Liner bounce',(0,1.22,-.44),(.64,.36),7,(.76,.83,1))
    softbox('Top kicker',(-.6,.4,1.62),(.94,.34),18,(1,1,1))
    camera=bpy.data.objects.new('Orthographic camera',bpy.data.cameras.new('Orthographic camera'))
    camera.data.type='ORTHO'
    aim(camera,(0,-2,.27))
    scene.camera=camera
    pose(37,9,960)


def pose(yaw,pitch,size):
    a,p=radians(yaw),radians(pitch)
    target=Vector((0,-.012,.27))
    delta=Vector((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))*2
    camera.location=target+delta
    camera.rotation_euler=(-delta).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=.9
    scene.render.resolution_x=scene.render.resolution_y=size


def render(file,yaw=35,pitch=7,size=1200,samples=22):
    pose(yaw,pitch,size)
    scene.cycles.samples=samples
    scene.render.filepath=str(HERE/(file+'.png'))
    if file=='assembly':
        camera.data.ortho_scale=1.346
        roots['Crown'].location.z=.255
        roots['Guard'].location.z=-.23
        roots['Goggles'].location.y=-.065
    try:
        bpy.ops.render.render(write_still=True,scene=scene.name)
    finally:
        for r in roots.values():
            r.location=(0,0,0)


VIEWS = [('front',0,0), ('profile',90,0), ('rear',180,0), ('hero',35,7),
         ('assembly',33,16), ('under',-44,-27)]


def save():
    pose(37,9,1200)
    scene.cycles.samples=36
    bpy.ops.object.select_all(action='DESELECT')
    for coll in ('Crown','Goggles','Guard'):
        for obj in groups[coll].objects:
            obj.select_set(True)
    bpy.context.view_layer.objects.active=roots['Crown']
    bpy.ops.export_scene.gltf(filepath=str(HERE/'motocross.glb'),export_format='GLB',use_selection=True,
                              use_active_scene=True,export_apply=True,export_extras=True,export_animations=False)
    bpy.ops.object.select_all(action='DESELECT')
    if len(bpy.data.scenes)>1:
        # During MCP iterations, isolate the prototype from the active document.
        bpy.data.libraries.write(str(HERE/'motocross.blend'),{scene},fake_user=True,compress=True)
        return
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_distance=1.09
            space.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
            space.region_3d.view_location=(0,-.012,.27)
            space.region_3d.view_perspective='ORTHO'
            space.overlay.show_overlays=False
            space.shading.type='MATERIAL'
    scene.render.filepath='//hero.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'motocross.blend'),compress=True,copy=True)


if __name__=='__main__':
    import sys
    if bpy.app.background and not bpy.data.filepath:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        startup=bpy.context.scene
        build()
        bpy.data.scenes.remove(startup)
    else:
        build()
    save()
    if '--render-views' in sys.argv:
        for name,yaw,pitch in VIEWS:
            render(name,yaw,pitch)
