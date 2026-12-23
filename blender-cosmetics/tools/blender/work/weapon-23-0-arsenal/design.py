# Buster Sword. Sheet: broad width 150/700, profile width 66/700, blade
# shoulder width 124/700 and depth 47/700. Game stations (Y/Z/X radius)
# receiver .44/.207/.086, heel .53/.185/.065, shoulder 1.50/.166/.063.
# Triangular tip, two inset crimson stones, gold scroll collar and oxblood
# grip. Duplicate face and detail establish the closed rear construction.
# Longer two-hand hilt preserves a palm-sized radius.
import math

COVERS = None

def model(K, A, shell, part, w):
    steel = '#434e57'
    dark = '#27313a'
    edge = '#b6c0c5'
    brass = '#987440'
    gold = '#c8a36c'
    burgundy = '#4b1725'
    K.rod((0,-.162,0),(0,.45,0),.033,.033,dark,segments=12)
    A.loft([(-.124,.034,.034,0,0),(-.105,.041,.039,0,0),(.32,.041,.039,0,0),(.35,.034,.034,0,0)],burgundy,'',mat='leather',p=.84,n=16)
    for direction in (1,-1):
        pts=[]
        for i in range(169):
            t=i/168
            angle=direction*t*math.tau*7.25
            pts.append((.041*math.cos(angle),-.116+.461*t,.039*math.sin(angle)))
        K.sweep(pts,.0029,'#29131a' if direction==1 else '#703648','',mat='leather',segments=5)
    for y in (-.124,.354):
        K.band((0,y,0),(0,1,0),.043,.043,.014,brass,segments=16,edge=gold,bevel=.002)
        K.torus((0,y+.006,0),(0,1,0),.043,.0022,gold,count=16)
    sections=[]
    for y,major,minor in [(-.207,.028,.028),(-.190,.052,.046),(-.159,.060,.052),(-.132,.042,.035),(-.127,.038,.035)]:
        sections.append([(r*math.cos(i*math.tau/12),y,r*math.sin(i*math.tau/12))
                         for i in range(12) for r in [major if i%2==0 else minor]])
    K.solid(sections,['#5f6b73','#36424c','#76838d','#434e57']*3,mat='steel')
    part('Oxblood wrapped two-hand tang and fluted pommel')['supportGrip'] = .245

    def blade_ring(y, width, depth):
        return [(0,y,-width),(.64*depth,y,-.67*width),(depth,y,-.36*width),
                (.70*depth,y,.52*width),(.34*depth,y,width),(-.34*depth,y,width),
                (-.70*depth,y,.52*width),(-depth,y,-.36*width),(-.64*depth,y,-.67*width)]
    K.solid([blade_ring(y,w,d) for y,w,d in ((.415,.185,.064),(.83,.184,.063),(1.50,.166,.063))],
            [edge,'#9aa9b2','#71828e','#46545d','#343f49','#46545d','#71828e','#9aa9b2',edge],
            tip=(0,1.74,-.006))
    part('Continuous angled steel blade and ground cutting edge')

    def depth(z,y):
        width=.185-(max(0,y-.83)/.67)*.019
        ratio=z/width
        knots=[(-1,0),(-.67,.64),(-.36,1),(.52,.70),(1,.34)]
        for (a,da),(b,db) in zip(knots,knots[1:]):
            if ratio<=b:
                return .064*(da+(db-da)*max(0,(ratio-a)/(b-a)))
        return .022
    for s in (-1,1):
        def blade_surface(z,y,d):
            return (s*(depth(z,y)+d),y,z)
        polygons=[
            ([(.184,.88),(.130,.88),(.067,1.016),(.148,1.119),(.176,1.124)],'#303c46'),
            ([(-.072,.997),(.178,.803),(.178,.725),(.097,.793),(.062,.793),(-.085,.927)],'#47545e'),
            ([(-.087,.876),(.180,.657),(.180,.589),(.095,.657),(.056,.657),(-.088,.791)],'#3c4852'),
            ([(-.085,.766),(.112,.605),(.18,.552),(.18,.50),(.098,.552),(-.085,.681)],'#49545b')]
        def clip(poly, boundary, lower):
            out=[]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                keep_a = a[0]>=boundary if lower else a[0]<=boundary
                keep_b = b[0]>=boundary if lower else b[0]<=boundary
                if keep_a:
                    out.append(a)
                if keep_a != keep_b:
                    t=(boundary-a[0])/(b[0]-a[0])
                    out.append((boundary,a[1]+t*(b[1]-a[1])))
            return out
        def fitted(poly,col,top):
            for left,right in zip([-.2,-.067,.096],[ -.067,.096,.2]):
                outline=clip(clip(poly,left,True),right,False)
                if len(outline)<3:
                    continue
                n=len(outline)
                verts=[blade_surface(z,y,d) for d in (-.007,top) for z,y in outline]
                faces=[list(range(n))[::-1],list(range(n,2*n))]
                faces.extend([[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)])
                K.R.closed_solid(verts,faces,[col]*len(faces),'steel','none',False)
        for poly,col in polygons:
            fitted(poly,dark,.003)
            centre=tuple(sum(v[i] for v in poly)/len(poly) for i in (0,1))
            inset=[(centre[0]+.94*(z-centre[0]),centre[1]+.94*(y-centre[1])) for z,y in poly]
            fitted(inset,col,.0045)
    part('Fitted diagonal lower-breech plates')

    def octagon(y,x,z,c=.017):
        return [(xx,y,zz) for xx,zz in [(x-c,-z),(x,-z+c),(x,z-c),(x-c,z),(-x+c,z),(-x,z-c),(-x,-z+c),(-x+c,-z)]]
    K.solid([octagon(y,x,z) for y,x,z in [(.365,.050,.153),(.385,.082,.196),(.446,.084,.207),(.510,.078,.200),(.526,.064,.184)]],
            [steel,'#535f67',dark,steel,steel,'#535f67',dark,steel])
    for s in (-1,1):
        for wing in (-1,1):
            def face(z,y,d): return (s*(.081+d),y,wing*z)
            outline=[(.069,.396),(.192,.396),(.207,.419),(.207,.506),(.188,.524),(.065,.524)]
            A.panel(face,outline,brass,'',top=.009,thick=.025,b=.004,mat='gold')
            scroll=[]
            for i in range(24):
                t=i/23
                angle=math.tau*1.05*t-.42
                radius=.006+.028*t
                scroll.append(face(.10+radius*math.cos(angle),.463+radius*math.sin(angle),.009))
            for i in range(1,14):
                t=i/13
                scroll.append(face(.128+.076*t,.46+.020*math.sin(math.pi*t)-.015*t,.009))
            K.sweep(scroll,.004,'#513b25',mat='gold',segments=6)
            K.sweep([(x+s*.001,y+.007,z) for x,y,z in scroll],.0032,gold,mat='gold',segments=6)
            for y in (.414,.509):
                K.sweep([face(.072,y,.010),face(.174,y,.010),face(.196,y+(.007 if y>.46 else -.003),.008)],.0028,gold,mat='gold',segments=6)
    for wing in (-1,1):
        K.bar((0,.461,wing*.199),(.071,.049,.009),brass,'',mat='gold',bevel=.004,edge=gold)
        K.sweep([(-.067,.509,wing*.208),(0,.509,wing*.208),(.067,.509,wing*.208)],.003,gold,'',mat='gold',segments=6)
    part('Cast receiver and continuous bronze scrollwork collar')

    frame=[(-.061,.426),(.061,.426),(.066,.750),(.033,.789),(-.032,.789),(-.066,.750)]
    inlay=[(-.049,.442),(.049,.442),(.053,.746),(.026,.775),(-.026,.775),(-.053,.746)]
    for s in (-1,1):
        def keel(z,y,d): return (s*d,y,z)
        A.panel(keel,frame,brass,'',top=.085,thick=.048,b=.005,mat='gold')
        A.panel(keel,inlay,'#35414a','',top=.089,thick=.026,b=.004,mat='steel')
        K.sweep([keel(z,y,.087) for z,y in frame+[frame[0]]],.0032,gold,'',mat='gold',segments=6)
        for y in (.623,.713):
            K.rod((s*.086,y,0),(s*.100,y,0),.039,.034,'#292426',segments=16,bevel=.002)
            K.rod((s*.100,y,0),(s*.106,y,0),.035,.031,'#713144',segments=16,bevel=.002)
            K.ball((s*.107,y,0),(.020,.030,.030),'#962e48','',mat='helm',segments=16,rings=10)
        for ylo,yhi in [(.449,.586),(.662,.674),(.751,.768)]:
            for z in (-.020,.020):
                K.sweep([keel(z,ylo,.09),keel(z,ylo+.052 if yhi-ylo>.06 else ylo+.003,.09),keel(z*.67,yhi,.09)],.0018,'#75818a',segments=5)
    part('Arched gold keel and recessed pair of crimson gems')


