"""Candy Stripe. Front 313:347, profile 325:351. Segmented saturated arch
closes at the dark rear band. Gold fringe in six bevelled locks, purple
temple blades with charcoal chin strap. Matched millimetre sections
y/half x/forward/aft: 565 149 178 -164  / 350 263 293 -264 /
210 286 93 -258 / 60 172 246 124.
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

    grape='#62265f'
    ink='#241632'
    dark='#1b3241'
    plum='#983e88'
    melon='#08c83c'
    gum='#e10b75'
    turquoise='#00adbf'
    arch=[(240,308,239,117,53),(250,310,258,79,35),(258,306,284,27,0),
          (255,292,295,-22,-33),(243,276,276,-61,-89),(224,261,241,-84,-135),
          (216,250,197,-105,-148),(211,239,147,-117,-152),(207,229,74,-127,-158),
          (205,221,14,-132,-148)]
    def stripe(a,section,d):
        x,y,h,z,u=section
        return V((x+d)*sin(a),y+(h+d*(1+u/173))*cos(a),z+(u+d*u/148)*cos(a))

    shell([[stripe(a*pi/36,row,-3) for a in range(-18,19)] for row in arch],ink,
          lambda p:(-.08*p.x,-.078*(p.y-.26),-.075*p.z),mat='rubber')
    for i,c in enumerate([turquoise,gum,melon,turquoise,gum,turquoise]):
        a=(i-3)*pi/6
        outline=[(.015,-6),(.015,4),(.07,11),(.5,13),(.93,11),(.985,4),(.985,-6),(.5,-8)]
        K.solid([[stripe(a+f*pi/6,row,d) for f,d in outline] for row in arch],[c],mat='armor')
    K.sweep([stripe(a*pi/36,arch[-1],0) for a in range(-18,19)],.033,grape,mat='armor',
            hint=(0,1,0),squash=.97)
    part('Six candy stripes over purple nape rail')

    # Angular gold fringe rolls down over the brow. Scalloped ends follow the eye line.
    for i in range(-3,3):
        x=(i+.5)*72
        b=(254,308,321,320,301,254)[i+3]
        n=abs(x)/180
        rows=[(x*.84,516-93*n*n,112,39,39),(x*.9,535-91*n*n,145,40,46),
              (x*.98,483-76*n*n,217-44*n*n,43,47),(x,396-59*n*n,250-69*n*n,42,51),
              (x+(9 if i==0 else -9 if i==-1 else 0),b+15,260-88*n*n,36,51),(x+(9 if i==0 else -9 if i==-1 else 0),b,249-87*n*n,32,42)]
        rings=[]
        for center,y,z,rx,rz in rows:
            rings.append([V(center+rx*t,y-t*rx*x*.006*max(0,min(1,(y-b)/120)),z+rz*v-t*rx*x/216)
                for t,v in [(-1,-.7),(-1,.45),(-.78,.91),(-.6,.98),(.4,1),(.64,.97),(.92,.83),(1,.47),(.89,-.84)]])
        K.solid(rings,['#aa5116','#d77a1e','#ef9c32','#ed8d25','#ffcd67','#f4ad48','#d97d23','#ae5617','#78330d'],mat='armor')
    part('Six sculpted amber locks with cream highlights')

    for s in (-1,1):
        side=lambda z,y,d:V(d*s,y,z)
        box=[(-114,276),(-72,316),(84,322),(111,153),(55,102),(-69,101),(-114,141)]
        plate(side,box,grape,272,76,8)
        plate(side,A.shrink(box,.878),ink,285,45,7)
        plate(side,A.shrink(box,.77),'#304051',297,21,6)
        plate(side,[(-63,284),(65,150),(55,141),(-73,274)],'#152331',301,14,3)
        blade=[]
        for x,y,z,dx,dz in [(226,307,79,39,34),(226,166,86,39,32),(154,83,175,34,37),(142,10,193,21,22),(118,-47,213,3,5)]:
            blade.append([V(s*(x+dx*u),y,z+dz*v) for u,v in [(-1,-.8),(-1,.8),(-.52,1),(.69,1),(1,.6),(1,-1)]])
        K.solid(blade,[grape,'#b653a0',plum,'#b859ac',grape,ink],mat='armor')
    part('Angled purple temple blades and split ear blocks')
    mask([
        [(0,80,235),(68,82,228),(143,104,183)],
        [(0,31,226),(69,35,221),(136,57,187)]
    ],dark,27)
    plate(lambda x,y,d:V(x,y,d-abs(x)*.12),[(-65,72),(-47,84),(47,84),(65,72),(53,31),(38,24),(-48,24),(-65,43)],'#274554',246,37,5)
    part('Dark teal padded chin band')

    K.solid([[V(x*w,y,z+r*t) for x,t in [(-1,.32),(-.94,-.06),(-.61,-.58),(0,-.81),(.61,-.58),(.94,-.06),(1,.32)]]
        for w,y,z,r in [(143,139,-74,141),(197,197,-74,183),(208,237,-60,192)]],
        ['#552709'],mat='hair',smooth=True)
    for j in range(-3,4):
        a=.33*j
        def under(h,r,x):
            return V(x+r*sin(a),h,-17-r*cos(a))
        K.sweep([under(229,214,-9),under(180,209,0),under(128,184,11),under(111+23*abs(sin(a)),168,24)],
            [(.041,.026),(.051,.033),(.024,.021),0],'#bd6515',hint=(sin(a),0,-cos(a)),mat='hair',segments=8)
    part('Gold tips below the nape rail')

