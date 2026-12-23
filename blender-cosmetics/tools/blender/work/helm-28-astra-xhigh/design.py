"""Orchid Cyber Cap. 376:289 front, 514:281 profile.
The one broad violet brim extends back. Front strap under a cut-through
arch, magenta notched screen and mint cassette earpieces. Neck sections
y, half x, z+, z- in mm: 518 177 162 -183  /  336 253 233 -289  /
252 294 295 -508  /  169 293 285 -75.
"""
from math import sin,cos,pi,sqrt
COVERS='hair'

def model(K,A,shell,part,w):
    V=lambda x,y,z:K.V((x,y,z))*.001
    def plate(mapper,shape,c,top,thick,b=3,mat='armor',edge=None):
        A.panel(lambda a,b,d:mapper(a,b,d*1000),shape,c,'',top*.001,thick*.001,b*.001,mat,edge)
    def pane(name,alpha):
        K.R.MATERIALS[name]=(.18,.27,None,0)
        material=K.R.material(name)
        material.surface_render_method='BLENDED'
        material.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=alpha
        return name

    def mask(rows,c,t=14,mat='armor',mirror=True):
        grid=[]
        for row in rows:
            other=[(-x,y,z) for x,y,z in row[:0:-1]] if mirror else []
            grid.append([V(*p) for p in other+row])
        shell(grid,c,lambda p:(-p.x*t*.0032,0,-p.z*t*.0035),mat=mat,smooth=False)
        return grid

    violet='#533779'
    grape='#322249'
    pink='#c53289'
    mint='#339975'
    ink='#1b1728'
    sections=[(322,250,258),(348,250,258),(393,244,254),(438,235,245),
              (478,219,227),(515,191,201),(544,154,167),(567,108,118),
              (581,67,76),(587,20,23)]
    def cap(a,t,d=0):
        j=min(int(t),len(sections)-2)
        y,x,z=[p+(q-p)*(t-j) for p,q in zip(sections[j],sections[j+1])]
        notch=0
        if abs(a)<.43:
            notch=(47+80*sqrt(1-(a/.43)**2))*max(0,1-t/5)
        return V((x+d)*sin(a),y+notch+14*cos(a)*(1-t/9)+d*t/10,-16+(z+d)*cos(a))
    angles=[-pi+i*pi/24 for i in range(21)]+[-.43,-.428,-.395,-.31,-.17,0,.17,.31,.395,.428,.43]+[i*pi/24 for i in range(4,25)]
    shell([[cap(a,t) for a in angles] for t in range(10)],violet,
          lambda p:(-p.x*.073,-(p.y-.31)*.066,-(p.z+.016)*.073),mat='cloth')
    K.ball(V(0,585,-16),(.03,.006,.033),violet,mat='cloth',segments=12,rings=4)
    K.sweep([cap(a,0) for a in angles],.006,grape,mat='cloth',segments=6)
    for s in (-1,1):
        K.sweep([cap(s*1.79,j) for j in range(10)],.003,grape,mat='cloth',segments=6)
        arc=[]
        for k in range(23):
            t=pi*k/22
            arc.append([cap(s*(1.71+r*cos(t)),h*sin(t),5) for r,h in [(.91,6.2),(.77,5.64),(.64,5.07)]])
        shell(arc,'#3d8b49',lambda p:(-.04*p.x,-.038*(p.y-.31),-.04*(p.z+.016)),mat='cloth')
    part('Panelled crown and sweeping green stripes')
    # Dark hair behind the arched opening
    A.loft([(.211,.211,.18,0,-.045),(.323,.224,.217,0,-.01),(.406,.2,.214,0,-.016),
            (.449,.171,.177,0,-.016),(.492,.124,.136,0,-.018)],'#23171e','','hair',p=.84,n=24)
    mask([[(0,384,240),(76,383,235),(116,381,214)],[(0,334,246),(76,335,237),(116,335,206)]],grape,20)
    for x in range(-69,43,24):
        z=244-x*x/440
        K.rod(V(x,359,z-8),V(x,359,z+3),.006,.006,ink,mat='rubber',segments=8,bevel=.001)
    K.bar(V(69,359,232),(.013,.029,.013),violet,mat='rubber',bevel=.004)
    part('Short hair and adjustable strap at forehead')
    bill=[(-232,-122),(-247,-404),(-233,-466),(-187,-501),(-97,-518),(0,-524),
          (97,-518),(187,-501),(233,-466),(247,-404),(232,-122),(0,-184)]
    peak=lambda x,z,d:V(x,342+(z+152)*.229-x*x*.00042+d,z)
    plate(peak,bill,grape,0,35,5)
    plate(peak,A.shrink(bill,.995),violet,3,25,5)
    # Interior facing captures the leading edge on the back of the cap.
    mask([[(0,337,-254),(154,339,-207),(218,337,-137)],[(0,295,-260),(154,298,-207),(218,300,-137)]],grape,32)
    part('Single broad bill extending behind nape')

    for s in (-1,1):
        side=lambda z,y,d:V(s*d,y,z)
        plate(side,[(-105,327),(59,338),(87,307),(87,153),(63,131),(-82,131),(-105,160)],grape,286,73,7)
        plate(side,[(-98,259),(85,259),(85,158),(62,133),(-81,133),(-98,158)],mint,308,68,7)
        plate(side,A.rect(-7,293,171,74),pink,303,67,8)
        plate(side,A.rect(-7,182,137,59),'#823571',313,21,5)
        plate(side,[(48,297),(192,287),(192,217),(48,222)],ink,254,53,4)
        plate(side,A.rect(178,253,31,80),grape,258,47,4)
    part('Stacked mint and fuchsia radio blocks')

    glass=pane('Neon rose optical shield',.61)
    rows=[
        [(0,318,297),(20,318,297),(66,318,296),(158,317,287),(209,308,236),(233,287,173)],
        [(0,237,293),(22,235,293),(66,167,290),(158,167,279),(209,193,232),(233,216,175)]]
    lens=mask(rows,'#b83280',13,glass)
    path=lens[0]+lens[-1][::-1]+[lens[0][0]]
    K.sweep(path,.010,pink,mat='armor',hint=(0,0,1))
    for x,t in [(-143,24),(-111,8),(72,20)]:
        def refl(f,j):
            u=x+f*58+j*t
            return V(u,176+134*f,297+7*f-.092*abs(u))
        shell([[refl(f,j) for j in (0,1)] for f in (0,.25,.5,.75,1)],'#ff97d6',(0,0,-.005),mat=glass)
    part('Angular hot pink goggles')
