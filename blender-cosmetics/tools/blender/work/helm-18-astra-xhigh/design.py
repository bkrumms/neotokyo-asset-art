"""Mint Visor. Profile 512:283, front 347:267. Polygonal mint wedge
sweeps to a recurved tip behind a dark-edged coral bill. Mauve inset,
cyan slats, hooked glass corner. Neck heights / half x / z+ / z- in mm:
493 181 213 -150   366 251 432 -322   291 251 329 -343    173 191 295 -267
"""
from math import sin,cos,pi
COVERS='hair'

def model(K,A,shell,part,w):
    V=lambda x,y,z:K.V((x,y,z))*.001
    def plate(mapper,shape,c,top,thick,b=3,mat='armor',edge=None):
        A.panel(lambda a,b,d:mapper(a,b,d*1000),shape,c,'',top*.001,thick*.001,b*.001,mat,edge)

    def mask(rows,c,t=14,mat='armor',mirror=True):
        grid=[]
        for row in rows:
            other=[(-x,y,z) for x,y,z in row[:0:-1]] if mirror else []
            grid.append([V(*p) for p in other+row])
        shell(grid,c,lambda p:(-p.x*t*.0032,0,-p.z*t*.0035),mat=mat,smooth=False)
        return grid

    # Height-varying front edge and back sweep of the bill.
    def brim(curves,color):
        return K.solid([[V(s*x,y+h,z+d) for y,z,h,d in [(by,bz,0,0),(fy,fz,0,0),(fy,fz,4,7),(fy,fz,22,7),(fy,fz,27,0),(by,bz,27,0)]]
            for s,row in ((-1,curves[:0:-1]),(1,curves)) for x,by,bz,fy,fz in row],
            ['#49242a','#793434',color,'#e38e71','#994737','#55222c'],mat='armor')

    mint='#429f84'
    jade='#266c4d'
    aqua='#6cbfa8'
    def ridge(x,y,z):
        pts=[(0,y,z),(x*.49,y-4,z),(x*.91,max(y-53,320),z),(x,max(y-151,318),z)]
        return [V(-h,v,u) for h,v,u in pts[:0:-1]]+[V(*p) for p in pts]
    body=[ridge(x,y,z) for x,y,z in [(193,414,238),(228,501,194),(246,558,72),(246,548,-73),
        (216,493,-172),(139,419,-258),(78,357,-346)]]
    shell(body,mint,lambda p:(-.07*p.x,-.019,-.052*p.z),mat='armor',smooth=False)

    mask([
        [(0,507,206),(107,500,201),(201,455,196),(227,375,175)],
        [(0,402,258),(107,400,253),(191,385,232),(221,352,185)]
    ],aqua,30)
    for s in (-1,1):
        shell([[V(s*x,y,z) for x,y,z in row] for row in [
          [(220,444,190),(239,502,72),(235,489,-73),(203,443,-172),(145,388,-265),(81,323,-348)],
          [(231,357,191),(256,365,71),(253,340,-73),(221,324,-172),(160,323,-267),(82,295,-343)],
          [(232,344,188),(242,282,69),(239,290,-76),(209,296,-169),(155,288,-255),(79,279,-337)]]],
          jade,(-s*.022,-.006,0),mat='armor',smooth=False)
    K.solid([[V(dx*r,h,z+dz*d) for dx,dz in [(-1,0),(-.84,-.69),(0,-1),(.84,-.69),(1,0),(.81,.77),(-.81,.77)]]
        for r,h,z,d in [(78,339,-311,31),(80,294,-316,27),(61,241,-311,22),(40,192,-287,13),(6,147,-254,3)]],
        [jade,jade,mint,jade,jade,'#1d513c'],mat='armor')
    for s in (-1,1):
        K.sweep([V(x*s,y,z) for x,y,z in [(225,446,195),(227,401,192),(233,351,183)]],.004,'#214734',mat='armor')
        K.sweep([V(x*s,y,z) for x,y,z in [(243,285,69),(239,291,-76),(208,298,-168),(154,291,-254),(79,282,-337)]],
                .0045,'#193b30',mat='armor',segments=6)
    for s in (-1,1):
        K.sweep([V(s*x,y,z) for x,y,z in [(107,500,201),(121,554,72),(121,544,-73),(106,489,-172),(68,415,-258),(38,353,-346)]],
                .0037,'#235943',mat='armor',segments=6)
        K.sweep([V(s*x,y,z) for x,y,z in [(220,444,190),(239,502,72),(235,489,-73),(203,443,-172),(145,388,-265),(81,323,-348)]],
                .0048,'#1b503c',mat='armor',segments=6)
        K.sweep([V(s*x,y,z) for x,y,z in [(0,507,206),(107,500,201),(201,455,196),(227,375,175)]],.004,'#275844',mat='armor',segments=6)
        K.sweep([V(s*x,y,z) for x,y,z in [(231,357,191),(256,365,71),(253,340,-73),(221,324,-172),(160,323,-267),(82,295,-343)]],
                .0032,'#1e593d',mat='armor',segments=6)
    part('Polygon mint wedge with recurved rear point')

    brim([(0,371,197,412,430),(105,370,187,411,421),(195,352,159,395,392),
          (242,310,109,363,330),(269,275,48,330,248),(274,273,36,288,102)],'#c36556')
    mask([
        [(0,397,339),(156,391,313),(209,372,262),(239,339,191),(258,299,80)],
        [(0,379,347),(156,373,321),(211,355,272),(244,322,194),(260,292,75)],
        [(0,336,340),(156,334,312),(211,327,266),(246,302,190),(254,276,64)]
    ],'#854e80',38)
    lip=[(0,412,430),(105,411,421),(195,395,392),(242,363,330),(269,330,248),(274,288,102)]
    K.solid([[V(s*x,y+h,z+d) for h,d in [(6,2),(0,6),(-7,0),(-9,-16),(1,-20)]]
             for s,row in [(-1,lip[:0:-1]),(1,lip)] for x,y,z in row],
            ['#682830','#462232','#281a23','#301628','#56202d'],mat='armor')
    part('Coral copper peak and mauve lip')

    visor=[
        [(0,355,313),(157,353,303),(205,339,269),(229,318,225),(244,305,167),(246,290,69)],
        [(0,285,307),(147,285,299),(189,285,281),(221,275,239),(233,266,178),(238,261,74)],
        [(0,196,296),(143,195,290),(181,195,266),(207,218,221),(224,249,177),(232,251,83)],
        [(0,174,284),(146,174,276),(176,144,255),(204,203,217),(225,236,175),(232,239,88)]]
    mask(visor,'#194866',27,'glass')
    for row in visor[2:]:
        for i,(x,y,z) in enumerate(row):
            row[i]=(x+1 if x else 0,y,z+3)
    mask(visor[2:],'#0c293c',10)
    for offset,size in [(-147,10),(-84,30),(-13,24),(56,21)]:
        patch=[]
        for j,t in enumerate((0,.65,1)):
            a,b=[V(*p) for p in visor[2-j][:2]]
            row=[]
            for x in (offset+t*60,offset+t*60+size):
                row.append(a.lerp(b,abs(x)/(1000*b.x))+V(2*x if x<0 else 0,0,2))
            patch.append(row)
        shell(patch,'#4587a5',(0,0,-.004),mat='glass',smooth=False)
    part('Rectangular inset eye screen with four cyan slats')
    gold=('#241617','#402925','#50352c','#654637')
    def lock(path,width,depth,axis,palette=gold):
        a,b,c,d=[V(*p) for p in path]
        rings=[]
        for t,r in [(0,.52),(.15,.90),(.32,1),(.51,.94),(.69,.68),(.87,.34)]:
            h=1-t
            center=h**3*a+3*t*h*h*b+3*t*t*h*c+t**3*d
            u=(h*h*(b-a)+2*t*h*(c-b)+t*t*(d-c)).normalized()
            v=u.cross(K.V(axis)).normalized()
            n=v.cross(u)
            rings.append([center+.001*r*(v*x*width+n*y*depth) for x,y in
                [(-1,0),(-.77,.52),(-.31,.96),(-.08,.92),(.05,1),(.41,.76),(.84,.35),(1,0),(.3,-.56),(-.39,-.53)]])
        K.solid(rings,[palette[k] for k in [0,1,2,1,3,2,1,0,0,0]],mat='hair',smooth=True,tip=d)

    A.loft([(.208,.205,.201,0,-.022),(.285,.226,.212,0,-.033),(.351,.227,.22,0,-.03),
            (.413,.205,.213,0,-.021),(.47,.145,.153,0,-.022)],gold[0],'','hair',p=.86,n=28)
    for i in range(-5,6):
        a=i*.263
        def nape(x,y,r):
            return (x+r*sin(a),y,-14-r*cos(a))
        lock([nape(-11,344,198),nape(1,259,230),nape(14,186,217),nape(24,119+60*abs(sin(a))+11*cos(i*4),183)],45,27,(sin(a),0,-cos(a)))
    part('Short hair at the nape')
