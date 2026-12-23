# Golden Sock, weapon/17. Keep the soft folded cuff, pinched twisting leg
# and bulbous weighted toe of the 72x125 icon. Its shaft, toe and ribbed
# cuff span about 19, 39, 41 pixels. Grok's side silhouette is 323x643,
# its nearly end-on section 106x643. The section gives the boxy heel,
# scalloped shin edging and three inset pads on the back of the weight.
# Use gilt silk on the leg, raised metallic yarn, satin brass on the foot.
#
#                    game Y   half X    front (-Z)     rear (+Z)
# folded open cuff      .05    .076        -.371         -.141
# pinched palm          .00    .038        -.037          .037
# central crease        .49    .054        -.055          .085
# projecting heel       .87    .097        -.133          .165
# toe knuckle          1.10    .118        -.338         -.051
# rolled toe seam      1.19    .045        -.293         -.161
# The hollow cuff curls around the fist. The flexible length .11 through
# .86 is densely sectioned along +Y. The rigid toe follows the last bend.

from math import cos, sin, pi, tau, radians, copysign
from mathutils import Vector

COVERS = None


def model(K, A, shell, part, w):
    K.R.MATERIALS['gilt_yarn'] = (.52,.37,None,0)
    K.R.MATERIALS['hammered_gold'] = (.34,.63,None,0)
    silk, plate = 'gilt_yarn', 'hammered_gold'
    shade, umber, bronze = '#4b260c', '#6d3a13', '#a55d17'
    honey, gilt, light, flax = '#d88e24','#efb336','#ffde79','#ffe9a0'

    # Center (Y,Z), radii (X,depth), normal plane inclination in the YZ
    # plane. The toe and the cuff are formed from the same cloth surface.
    rows = [
        (.033,-.282,.077,.113,166), # 0 opening
        (.012,-.277,.081,.119,168),
        (-.013,-.271,.083,.118,167),
        (-.040,-.263,.081,.110,161),
        (-.069,-.249,.075,.103,149),
        (-.101,-.227,.069,.090,136),
        (-.131,-.194,.060,.077,121),
        (-.150,-.150,.052,.062,101),
        (-.151,-.108,.045,.050,75),
        (-.134,-.064,.041,.044,55),
        (-.110,-.028,.040,.040,31),
        (-.081,-.006,.038,.038,11),
        (-.044, 0,.038,.037,0),
        (0,0,.038,.037,0),           # 13 palm
        (.045,0,.038,.037,0),
        (.086,0,.039,.038,0),
        (.113,.002,.043,.049,0),
        (.137,.003,.055,.070,0),
        (.163,.003,.057,.079,0),
        (.184,.007,.048,.070,0),
        (.205,.012,.051,.074,0),
        (.231,.018,.054,.079,0),
        (.259,.020,.050,.071,0),
        (.293,.020,.054,.078,0),
        (.330,.017,.056,.081,0),
        (.354,.013,.048,.072,0),
        (.377,.012,.051,.078,0),
        (.409,.011,.054,.081,0),
        (.445,.010,.057,.084,0),
        (.479,.011,.054,.078,0),
        (.506,.014,.049,.069,0),    # 30
        (.531,.018,.060,.086,0),
        (.556,.025,.055,.081,0),
        (.585,.030,.054,.076,0),
        (.619,.032,.057,.083,0),
        (.656,.030,.061,.085,0),
        (.691,.026,.057,.078,0),
        (.719,.019,.054,.075,0),
        (.741,.014,.066,.088,0),
        (.763,.013,.062,.084,0),
        (.795,.012,.069,.094,0),    # 40 ankle
        (.823,.010,.077,.105,0),
        (.850,.011,.084,.119,0),
        (.877,.009,.090,.137,-3),
        (.903,.003,.094,.145,-8),
        (.931,-.014,.097,.148,-14),
        (.961,-.043,.099,.143,-23),
        (.993,-.081,.099,.136,-31),
        (1.027,-.117,.103,.134,-38),
        (1.058,-.152,.111,.137,-43),
        (1.085,-.184,.116,.134,-47), # 50 toe box
        (1.107,-.213,.113,.123,-49),
        (1.124,-.237,.104,.105,-50),
        (1.140,-.259,.085,.081,-51),
        (1.151,-.274,.059,.054,-52),
        (1.158,-.283,.032,.029,-52),
        (1.161,-.287,.010,.009,-53),
    ]

    def span(st):
        i=min(int(st),len(rows)-2)
        f=st-i
        return tuple(a+(b-a)*f for a,b in zip(rows[i],rows[i+1]))

    def power(x,p):
        return copysign(abs(x)**p,x)

    def normal(st,a):
        t=radians(span(st)[4])
        return Vector((cos(a),-sin(t)*sin(a),cos(t)*sin(a)))

    def point(st,a,raise_by=0):
        y,z,rx,rz,tilt=span(st)
        t=radians(tilt)
        cuff=max(0,min(1,(7.7-st)*.58))
        leg=max(0,min(1,(st-15)*.65,(41-st)*.6))
        foot=max(0,min(1,(st-39)*.4,(56-st)*.24))
        # Elastic cable ribs fade into a gathered neck. Irregular, oblique
        # tuck lines cross the broad faces and die at the compressed edge.
        wrinkle = 1+cuff*(.032*cos(18*a+.19*st)+.019*cos(4*a+.5*st))
        wrinkle += leg*(.055*sin(4*a-.54*st)+.046*cos(3*a+.36*st)
                        +.019*cos(11*a+.34*st))
        wrinkle += max(0,1-abs(st-12)/4)*.054*cos(5*a+.5*st)
        y += leg*(.027*sin(a+.52*st)+.010*cos(2*a+.37*st))
        y += cuff*.005*sin(3*a-.37*st)
        p=1-.24*foot-.18*cuff
        x=rx*power(cos(a),p)*wrinkle
        r=rz*power(sin(a),p)*wrinkle
        # Tip the open stocking toward the broad face. Keep it clear of
        # the pinched neck even on the underside of a closed fist.
        turn=max(0,1-st/5)
        y-=.38*turn*x
        x+=.028*turn
        return Vector((x,y-sin(t)*r,z+cos(t)*r))+normal(st,a)*raise_by

    # Color per section of the loft keeps the creases in the mesh and
    # leaves the animation independent of a texture or secondary armature.
    n=40
    def ring(st,h=0):
        return [point(st,tau*j/n,h) for j in range(n)]

    def loft(sections,paint,material,smooth=True,loop=False):
        count=len(sections[0])
        verts=[p for sec in sections for p in sec]
        faces,colors=[],[]
        for i in range(len(sections)-1):
            for j in range(count):
                a=i*count+j
                b=i*count+(j+1)%count
                faces.append((a,b,b+count,a+count))
                colors.append(paint(i,j))
        m=len(verts)
        if loop:
            for j in range(count):
                b=(j+1)%count
                faces.append((m-count+j,m-count+b,b,j))
                colors.append(umber)
        else:
            faces.extend([list(reversed(range(count))),list(range(m-count,m))])
            colors.extend([paint(0,0),paint(len(sections)-2,0)])
        K.R.closed_solid(verts,faces,colors,material,'',smooth)

    def shade_body(i,j):
        if i<=2: return shade
        st=i-4
        if st<0: return bronze
        if st<6: return [gilt,honey,'#eda52e','#ffcf5b'][j%4]
        if st<=15: return [bronze,'#bf7820',honey,'#e39327'][j%4]
        if st>39: return bronze if st<47 else honey
        base=['#d6972e','#d99a30','#dc9c32','#e6a737','#e2a638'][j%5]
        if st in (18,24,29,36):
            return '#ac6317'
        if st in (19,25,30,37):
            return '#ffcc55'
        return base

    # Lining returns over a flared edge into a 61 mm deep opening.
    inner=[ring(st,h) for st,h in [(2.14,-.027),(1.32,-.021),(.24,-.017),(.03,-.014)]]
    loft(inner+[ring(i) for i in range(len(rows))],shade_body,silk)
    body=part('Gold silk stocking, ribbed fold, pinched wrist and weighted foot')
    body['meleeStyle']='whip'

    def wrap(profile,colors,mat=plate,offset=None):
        # Angled edges can follow the heel or the contour of a folded cuff.
        rings=[]
        for st,h in profile:
            rings.append([point(st+(offset(tau*j/n) if offset else 0),tau*j/n,h)
                          for j in range(n)])
        loft(rings,lambda i,j:colors[i],mat,loop=True)

    # Raised knitted binding on the outside with a tucked inner return.
    wrap([(.00,-.013),(.00,-.008),(.03,.006),(.20,.010),(.36,.008),
          (.44,.002),(.47,-.006),(.47,-.014)],[bronze,gilt,flax,light,gilt,bronze,umber])
    for st in (1.00,1.53,4.91,5.45):
        wrap([(st,-.004),(st+.05,.003),(st+.28,.004),(st+.33,-.004)],
             [light,umber,bronze],silk)
    # Fine raised piping along each cable, parallel to the actual cuff ribs.
    for j in range(18):
        path=[point(st,tau*j/18-.19*st/18,.0015) for st in (1.84,2,3,4,4.98)]
        K.sweep(path,.0026,light,mat=silk,segments=6,hint=(1,0,0))
    part('Rolled cuff with doubled racing stripes and gold cord ribs')

    # Wrapped piping follows both longitudinal side seams through the folds.
    for side in (0,pi):
        for sign in (-1,1):
            path=[point(i,side+sign*1.03+.11*sin(.49*i),.001) for i in range(16,42)]
            K.sweep(path,.0028,light,mat=silk,segments=6,hint=(1,0,0))
        # Asymmetric ridges pulled diagonally into the four compression tucks.
        for index,slope in [(18,1),(24,-1),(29,-1),(36,1)]:
            path=[point(index+.67+.27*cos(j*pi/8),side+slope*(j-4)*.27,.001)
                  for j in range(9)]
            K.sweep(path,[.0008,.0024,.003,.0038,.004,.004,.003,.002,.0008],
                    '#ffe29c',mat=silk,segments=6)
        # Individual backstitches punched through the long piped seam.
        for j in range(22):
            st=17+.97*j
            cord=side+.87+.11*sin(.49*st)
            path=[point(st+.29*k,cord+.057*k,.002 if k==0 else -.003)
                  for k in (-1,0,1)]
            K.sweep(path,.0026,flax,mat=silk,segments=5,hint=(1,0,0))
    part('Bias-bound seams and gathered compression folds')

    # The ankle edging and grooved sole are fitted onto the same cross
    # sections as the flexible body. The dark joins are inset between rims.
    wrap([(39.83,-.007),(40,.006),(40.24,.008),(40.42,.007),(40.53,-.004)],
         [bronze,light,gilt,umber],offset=lambda a:.38*cos(2*a))
    wrap([(40.65,-.005),(40.78,.002),(40.97,.003),(41.09,-.004)],
         [bronze,umber,gilt],silk,offset=lambda a:.38*cos(2*a))
    part('V-shaped ankle binding and welt')

    # Curved, stepped panels. The first and last rows tuck into the body.
    def pad(st0,st1,mid,angle0,angle1,rows,cols,center,h=.009):
        layers=[]
        for u,depth in [(0,-.007),(.03,.002),(.09,h)] + [
                (i/rows,h+.002*sin(pi*i/rows)) for i in range(1,rows)] + [
                (.91,h),(.97,.002),(1,-.007)]:
            ringpts=[]
            for v in [-1,-.96,-.88]+[i/cols for i in range(1-cols,cols)]+[.88,.96,1]:
                bevel=max(0,(abs(v)-.88)/.12)
                a=mid+v*(angle0+u*(angle1-angle0))*(.88+.12*sin(pi*u))
                st=st0+(st1-st0)*u
                ringpts.append(point(st,a,depth-bevel*(h+.007)))
            layers.append(ringpts+[point(st,mid,-.028)])
        def paint(i,j):
            if j==0 or j>=len(layers[0])-3 or i in (0,len(layers)-2):
                return umber
            if j in (1,len(layers[0])-4) or i in (1,len(layers)-3):
                return light
            return center
        loft(layers,paint,plate,smooth=False)

    pad(41.45,46.25,pi/2,.91,.85,6,4,'#d18821')
    for st0,st1 in [(46.42,48.39),(48.54,50.08),(50.24,51.76)]:
        pad(st0,st1,pi/2,.81,.77,3,4,'#ae6517',.008)
    part('Scalloped heel seat and articulated sole pads')

    # Tailored upper broken into two chevrons and a central instep. A seam
    # circles the toe at the widest point of the weighted end.
    for side in (0,pi):
        pad(42.13,45.97,side,.56,.60,5,4,'#e79828')
        pad(46.18,51.69,side,.61,.67,6,4,'#e8a82f')
    pad(41.50,51.76,-pi/2,.84,.78,9,4,gilt)
    part('Gilt instep with polished facet borders and heel quarters')

    wrap([(51.76,-.004),(51.88,.005),(52,.007),(52.10,.005),(52.13,-.004)],
         [umber,bronze,light,gilt],offset=lambda a:.17*cos(2*a))
    toe=[ring(st,h) for st,h in [(52.39,-.005),(52.46,.005),(52.58,.010),
             (53,.011),(54,.011),(55,.010),(56,.009)]]
    toe[-1]=[q+Vector((0,.005,-.006)) for q in toe[-1]]
    loft(toe,lambda i,j: [umber,light,'#efac2e','#eda32b','#f6b83a','#ffcc54'][i],
         plate)
    part('Domed golden toe cap and stitched toe seam')

