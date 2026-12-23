"""Safety Shield. Match the gold safety cap and green wraparound glass.
Icon 91 x 73. Reference front 484 x 320, nose edge 92 forward of glass
in the side sketch. Shorten the back flange to follow the source icon.
Working units 1/1000. Height, half width, forward Z, rear Z at key sections:
  612   64    52  -19  raised hard-hat rib
  395  240   400   42  raised peak at front
  319  285   294 -263  ear saddles and lens
  204  269   232 -216  lower edge of shield
   86  247    74  -68  blue cheek guards
"""
import math
from math import pi, sin, cos
COVERS='hair'

def model(K,A,shell,part,w):
    gold='Amber impact shell'
    shade='Spruce reflector'
    seal='Shield rubber'
    steel='Anodized fittings'
    K.R.MATERIALS[gold]=(.33,.27,None,0)
    K.R.MATERIALS[steel]=(.29,.50,None,0)
    K.R.MATERIALS[seal]=(.64,.05,None,0)
    K.R.MATERIALS[shade]=(.19,.28,'#54965b',.034)
    ochre,honey,lit,bronze='#c78c36','#e2ae4f','#ffda80','#86511e'
    rust,shadow,black='#6c391c','#40251b','#171d26'
    cherry,red,rose='#992524','#bf3935','#f2735b'
    marine,blue,aqua='#102e4c','#235680','#5aadc6'

    def p(x,y,z):return (.001*x,.001*y,.001*z)
    def rib(rows,colors,material=gold,smooth=False):
        K.solid(rows,colors,'',material,smooth)
    def seam(points,r,c,mat=steel):
        K.sweep(points,r*.001,c,'',mat,segments=6,end='flat')
    def plate(f,poly,c,depth,thick,b=2,edge=None,mat=gold):
        A.panel(lambda a,h,d:p(*f(a,h,d*1000)),poly,c,'',depth*.001,
                thick*.001,b*.001,mat,edge)
    def both(pts):
        return [(-x,y) for x,y in reversed(pts)]+pts

    # One continuous hollow cap. A sloping seat lifts the front of the brim.
    angles=[j*pi/24 for j in range(-24,25)]
    def cap(a,t,d=0):
        z=(263+d)*sin(t)*cos(a)
        return p((253+d)*sin(t)*sin(a),326+(232+d)*cos(t)+.202*z,z-14)
    shell([[cap(a,t*pi/24) for a in angles] for t in range(1,13)],
          ochre,lambda v:(-.080*v.x,-.068*(v.y-.316),-.087*(v.z+.014)),mat=gold)
    # The raised rib follows the full front-back arc. Inset black channels
    # visually separate the bevel from the two slightly lower shoulder panels.
    def spine(t,x,d):
        z=(263+d)*sin(t)
        return p(x,326+(232+d)*cos(t)+.202*z,z-14)
    route=[i*pi/36 for i in range(-18,19)]
    # The roll is tallest on the crown. Ease the ends into the front bill and
    # the shorter back lip without losing the shoulders in profile.
    def ridge(t):
        lift=48-20*sin(t)**4-10*max(0,-sin(t))**8
        width=63-5*sin(t)**2
        return width,lift
    base=[]
    roll=[]
    for t in route:
        w0,h=ridge(t)
        foot=[(w0+6,-23),(w0+6,-3),(w0+2,1)]
        caprail=[(w0,-13),(w0,4),(w0-5,h-10),(w0-14,h-1),(w0-21,h)]
        base.append([spine(t,x,d) for x,d in both(foot)])
        roll.append([spine(t,x,d) for x,d in both(caprail)])
    rib(base,[bronze,rust,shadow,rust,bronze,shadow])
    rib(roll,[honey,'#f2c065','#aa6821',bronze,shadow,
              bronze,'#aa6821','#f2c065',honey,'#dfa535'])
    for s in (-1,1):
        seam([spine(t,s*(ridge(t)[0]-14),ridge(t)[1]-1) for t in route],1.4,lit,gold)
        seam([spine(t,s*(ridge(t)[0]+6),-4) for t in route],2.3,shadow,seal)
    part('Sloped amber hard shell and raised center rib')

    # A separate molded bill. Thickness varies from the rolled lip to the
    # dark undercut where the visor enters the brim. Short return at nape.
    def brim(a,k,h):
        z0=263*cos(a)-14
        ext=24+132*((1+cos(a))*.5)**3
        return p((247+49*k)*sin(a),321+.204*z0+(.112*ext*cos(a)-5)*k+h,
                 z0+ext*cos(a)*k)
    section=[(-.25,-14),(-.24,9),(.04,9),(.13,7),(.92,6),
             (1,1),(1,-10),(.96,-14),(.84,-15),(.79,-13),(.13,-13)]
    rib([[brim(a,k,h) for k,h in section] for a in angles],
        [shadow,bronze,honey,ochre,lit,honey,bronze,ochre,bronze,'#8d5622',rust])
    seam([brim(a,.92,5) for a in angles],1.4,lit,gold)
    seam([brim(a,.76,-12) for a in angles],1.7,rust)
    rim=[(234,320),(234,336),(240,340),(254,340),(259,336),(259,324)]
    rib([[p(r*sin(a),y+.203*r*cos(a),r*1.036*cos(a)-14) for r,y in rim]
         for a in angles],[rust,honey,ochre,honey,bronze,shadow])
    part('Rolled peak with a bronze underside and shoulder bead')

    # Single cylindrical reflective pane, rising slightly at the center.
    # Vertical parameters follow the sloping bill. Keep a continuous lower
    # edge and carry the diagonal mint reflection around the curved glass.
    def optic(a,v,d=0):
        x=(244+5*v+d)*sin(a)
        z=(267+11*v+d)*cos(a)+14
        bottom=177+.119*z
        top=315+.203*z
        return p(x,bottom+v*(top-bottom),z)
    sweep=[-1.21+2.42*i/36 for i in range(37)]
    glass=[(1.035,-17),(1.035,0),(.93,3),(.858,4),(.12,4),
           (.042,4),(.019,3),(.004,-2),(.004,-13),(.034,-17)]
    rib([[optic(a,v,d) for v,d in glass] for a in sweep],
        ['#15291d','#173e25','#2f6031','#4a9251','#4e9957',
         '#82c77b','#346937','#203a26','#25412a','#17301f'],shade,True)
    seam([optic(a,.022,3) for a in sweep],2.4,'#79c37b',shade)
    for lo,hi,c in [(-1.13,-1.085,'#6eb777'),(-.714,-.596,'#6fb977'),
                    (-.575,-.537,'#8ed598'),(-.09,.135,'#92d78d'),
                    (.29,.383,'#7fc780'),(.714,.83,'#6bb477')]:
        path=[]
        for v in [.034,.075,.31,.59,.81,.874]:
            a0=lo+.295*(v-.51)
            path.append([optic(a0+(hi-lo)*i/5,v,5.25) for i in range(6)])
        shell(path,c,lambda v:(-.017*v.x,0,-.017*v.z),mat=shade)
    rib([[optic(a,v,d) for v,d in [(1.08,-28),(1.08,9),(.96,9),
                 (.94,4),(.94,-28)]] for a in sweep],[black,shadow,bronze,black,black],seal)
    part('One-piece spring green shield with recessed upper mount')

    # Tall swept earpads sit on a narrow angle so the blue edges face the
    # player as well as showing in profile. The shield tucks into the pads.
    for s in (-1,1):
        def mount(z,y,d):
            return (s*(d-.11*(z-20)+.038*(y-200)),y,z)
        guard=[(-101,292),(-18,329),(123,354),(149,331),(142,139),
               (84,78),(55,74),(-79,119),(-99,148)]
        plate(mount,guard,black,234,54,9,marine,seal)
        collar=[(-109,282),(-61,298),(103,321),(95,287),(-72,251),
                (-72,141),(-31,109),(-65,113),(-104,144)]
        plate(mount,collar,cherry,257,40,5,red)
        panel=[(-65,278),(131,320),(133,145),(81,86),(-52,127)]
        plate(mount,panel,marine,258,47,7,blue,steel)
        pane=[(-50,271),(109,306),(112,148),(76,106),(-37,140)]
        plate(mount,pane,blue,263,19,4,'#377195',steel)
        plate(mount,[(85,301),(110,307),(112,148),(82,111)],'#397da2',265,14,2,aqua,steel)
        plate(mount,[(116,314),(141,319),(142,142),(122,135)],
              '#54a2bb',251,43,5,'#8edfea',steel)
        plate(mount,[(-52,265),(-35,269),(-23,143),(-38,137)],'#1c4767',264,18,2,blue,steel)
        # Raised cheek seam following the long lower bevel.
        seam([p(*mount(z,y,258)) for z,y in [(-50,131),(79,92),(127,146)]],
             2,marine,steel)
    part('Blue ear guards with turned cyan front edges')

    # A flush red saddle and two slightly proud curved pads hug each temple.
    for s in (-1,1):
        def sidewall(a,h,d):
            t=math.acos(min(.999,h/232))
            x,y,z=cap(a,t,d)
            return (s*x,y,z)
        for lo,hi,d,c in [(1.012,2.24,7,shadow),(1.032,1.43,16,red),
                          (1.447,1.875,16,'#ad2927'),(1.89,2.218,16,cherry)]:
            panels=[]
            for j in range(10):
                a=lo+(hi-lo)*j/9
                h=76-23*(a-1.032)
                panels.append([sidewall(a,b,e) for b,e in
                    [(1,-9),(1,d-4),(5,d),(h-5,d),(h,d-4),(h,-13)]])
            rib(panels,[shadow,cherry,c,rose if d>10 else shadow,cherry,shadow])
        # Fit the arrowhead to the curved gold shoulder.
        def flag(z,y,d):
            a=math.asin((z+14)/263)
            r=((y-326-.202*(z+14))/232)**2
            x=253*math.sqrt(max(.01,1-r-sin(a)**2))
            return s*(x+d),y,z
        flash=[(-6,399),(80,509),(87,463),(111,437),(76,434),(46,419)]
        plate(flag,flash,shadow,13,33,3,shadow,seal)
        plate(flag,A.shrink(flash,.91),red,18,27,3,rose)
        plate(flag,[(23,416),(71,483),(63,444),(89,434),(63,432)],cherry,20,15,1,red)
    part('Crimson saddle segments and raised arrow flashes')

    # Short padded rear seat below the folded back edge of the brim.
    back=[pi*.56+i*.88*pi/30 for i in range(31)]
    rib([[p(r*sin(a),h+.07*r*cos(a),r*cos(a)-18) for r,h in [
            (192,272),(198,200),(215,187),(228,194),(242,252),(234,310)]]
         for a in back],[black,black,'#38414b','#262835',black,black],seal,True)
    rib([[p(r*sin(a),h+.07*r*cos(a),r*cos(a)-18) for r,h in [
            (214,240),(234,236),(242,241),(246,267),(242,271),(217,271)]]
         for a in back],[black,bronze,'#775021',honey,bronze,shadow])
    latch=lambda x,y,d:(x,y,-d)
    plate(latch,both([(32,209),(38,215),(38,260),(31,265)]),marine,270,37,4,blue,steel)
    for h in (222,236,250):
        plate(latch,both([(26,h-3),(26,h+3)]),blue,273,14,2,'#5489a1',steel)
    part('Lined rear seat and recessed adjustment clasp')
