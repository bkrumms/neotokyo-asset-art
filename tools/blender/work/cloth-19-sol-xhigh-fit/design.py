"""Gold Panel Jacket, cloth/19. Section ratios from front and profile:
    open hem y .827, half width .268, Z +.201 / -.179
    fitted waist y 1.075, half width .205, Z +.161 / -.153
    color break y 1.360, half width .250, Z +.192 / -.174
    collar y 1.658, half width .119, Z +.110 / -.127
The shoulders and back have a dark denim yoke. A sewn diagonal joins the
tan canvas skirt below it. Signature parts are the color break, rounded
tan lapels and green bead collar.
"""

import math
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

COVERS='torso'
TORSO='torso'
INK='#252d36'
SEAL='#354856'
GRAPHITE='#586754'
INDIGO='#275774'
INDIGO_DARK='#20435b'
INDIGO_EDGE='#527c8e'
SAND='#a78a59'
SAND_SHADOW='#826d48'
JADE='#5d9d91'
JADE_EDGE='#8bbcaf'
ROWS=[(.818,.312,.218,.210),(.897,.292,.209,.199),(.984,.251,.182,.179),
      (1.084,.210,.159,.159),(1.161,.211,.165,.164),(1.244,.220,.175,.169),
      (1.333,.242,.183,.175),(1.426,.274,.195,.183),(1.500,.282,.187,.176),
      (1.562,.259,.162,.162),(1.612,.194,.135,.148),(1.663,.114,.108,.127)]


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


def seam(K, surf, points, offset, color, bone=TORSO, radius=.004):
    K.sweep([surf(x, y, offset) for x, y in points], radius,
            color, bone, 'rubber', segments=6, end='flat')


def fit_sleeve(K, side, j, color, stop=.78, roll=.007, mat='cloth'):
    """A continuous sleeve across the shoulder, elbow and existing glove cuff."""
    s = j['sx']
    sh, el, hand = j['sh'], j['el'], j['hand']
    axis = (hand-sh).normalized()
    forward = (Vector((0,0,1)) - axis*axis.z).normalized()
    outward = forward.cross(axis)*s
    sizes = [(-.37,.032),(-.28,.084),(-.13,.114),(.0,.121),(.20,.117),
             (.46,.108),(.72,.096),(.91,.093),(1.06,.097),(1.27,.100),
             (1.45,.113),(1.61,.120),(1.79,.124)]
    def surf(u,t,d=0):
        for a,b in zip(sizes,sizes[1:]):
            if t<=b[0]:
                k=(t-a[0])/(b[0]-a[0])
                break
        else:
            k=1
        radius=a[1]+(b[1]-a[1])*k
        folds = math.sin(34*t+2.2*math.sin(u)+.7*math.sin(3*u))
        amount=roll*(math.exp(-((t-.89)/.23)**2)+.34*math.exp(-((t-1.53)/.18)**2))
        # Retain the authored folds while stopping above the stock bracer.
        along_forearm=min(.303,.290*(t-1)/max(stop,.30))
        c=sh.lerp(el,t) if t<=1 else el.lerp(hand,along_forearm)
        return c+(radius+d+amount*folds)*(forward*math.cos(u)+outward*math.sin(u))
    n=24
    times=[-.37+(1+stop+.37)*i/30 for i in range(31)]
    positions=[surf(i*math.tau/n,t) for t in times for i in range(n)]
    faces=[list(range(n-1,-1,-1))]
    for k in range(len(times)-1):
        for i in range(n):
            base=k*n
            j=(i+1)%n
            faces.append((base+i,base+j,base+n+j,base+n+i))
    faces.append(list(range(len(positions)-n,len(positions))))
    weights=[]
    for t in times:
        w=max(0,min(1,(t-.82)/.35))
        w=w*w*(3-2*w)
        weights.extend([{'arm'+side:1-w,'elbow'+side:w}]*n)
    K.R.closed_solid(positions,faces,[color]*len(faces),mat,weights,True)
    return surf


def cloth_body(angle,y,d=0):
    at_waist = math.exp(-((y-1.145)/.139)**2)
    at_side = .32+.68*abs(math.sin(angle))
    folds = .008*math.sin(y*52 + 2*math.sin(3*angle)) + .005*math.cos(y*79+angle*4)
    return body(angle,y,d+at_waist*at_side*folds)


def cloth_face(x,y,d=0):
    width=body(math.pi/2,y).x
    a=math.copysign(math.asin(min(.995,abs(x/width)**(1/.84))),x)
    return cloth_body(a,y,d)


def opening(y):
    return .20+.59*max(0,min(1,(y-1.36)/.30))


def coat_point(y,t,d=0):
    u=opening(y)+(math.tau-2*opening(y))*t
    gather=.011*math.exp(-((y-1.105)/.20)**2)*math.sin(y*50+2.4*math.cos(u))
    return cloth_body(u,y,d+gather)


def coat(K,A,shell,part):
    undershirt=[1.008+(1.621-1.008)*i/17 for i in range(18)]
    K.solid([[body(i*math.tau/30,y,-.022) for i in range(30)] for y in undershirt],
            [INDIGO_DARK],TORSO,'cloth',smooth=True)
    def section(y0,y1,n,col):
        rows=[]
        for i in range(n):
            y=y0+(y1-y0)*i/(n-1)
            row=[]
            for j in range(41):
                t=j/40
                drift=.022*math.cos(t*math.tau)*max(0,1-abs(y-1.347)*7)
                row.append(coat_point(y+drift,t,.009))
            rows.append(row)
        shell(rows,col,lambda p:(-p.x*.028,0,-p.z*.029),TORSO,'cloth')
    section(.817,1.351,23,SAND)
    section(1.348,1.661,17,INDIGO)
    hem=[coat_point(.824,i/40,.012) for i in range(41)]
    K.sweep(hem,.004,SAND_SHADOW,TORSO,'cloth',segments=7)
    K.sweep([coat_point(1.349+.022*math.cos(t*math.tau),t,.012)
             for t in (i/40 for i in range(41))],.003,INDIGO_EDGE,TORSO,'cloth',segments=7)
    for t in (.0,1.0):
        K.sweep([coat_point(.817+(1.441-.817)*i/20,t,.013) for i in range(21)],
                [.010+.006*(i/20) for i in range(21)],INDIGO,TORSO,'cloth',segments=8,
                squash=.67)
    for t in (.245,.755):
        K.sweep([coat_point(.839+(1.373-.839)*i/19,t,.015) for i in range(20)],
                .0026,SAND_SHADOW,TORSO,'cloth',segments=6)
    part('Open denim and tan canvas shell with an overlapping waist seam')

    # This rounded shawl collar rises around the rear of the neck and descends into each placket.
    collar=[]
    for i in range(24):
        u=.68+(math.tau-1.36)*i/23
        collar.append(body(u,1.655+max(0,-math.cos(u))*.032,.022))
    K.sweep(collar,[(.026,.033)]*len(collar),SAND,TORSO,'cloth',segments=12)
    for s in (-1,1):
        route=[coat_point(y,0 if s>0 else 1,.012)
               for y in (1.348,1.397,1.450,1.502,1.552,1.609,1.652)]
        K.sweep(route,[(.013,.008),(.025,.013),(.035,.016),(.039,.020),
                       (.041,.025),(.039,.027),(.034,.026)],
                SAND,TORSO,'cloth',segments=12,hint=(0,0,1))
    necklace=[]
    for i in range(15):
        t=(i/14)*2-1
        x=.110*t
        y=1.504+.143*abs(t)**1.71
        p=cloth_face(x,y,-.008)+Vector((0,0,.020))
        necklace.append(p)
    K.sweep(necklace,.007,GRAPHITE,TORSO,'leather',segments=7)
    for i,p in enumerate(necklace):
        prev=necklace[max(0,i-1)]
        after=necklace[min(len(necklace)-1,i+1)]
        t=(after-prev).normalized()
        K.rod(p-t*.009,p+t*.009,.017 if i!=7 else .021,.014 if i!=7 else .017,
              JADE,TORSO,'steel',segments=7,bevel=.003,edge=JADE_EDGE)
    part('Shearling shawl collar and individual green beads')


def sleeves(K,A,part,side,j):
    cloth=fit_sleeve(K,side,j,INDIGO,stop=.50,roll=.009)
    arm,elbow='arm'+side,'elbow'+side
    seam(K,cloth,[(1.06,-.304),(1.14,-.072),(1.14,.150),(1.22,.386),(1.27,.649),(1.34,.829)],
         .004,INDIGO_DARK,arm,.0023)
    for t in (1.21,1.31,1.40):
        angles=[-.62+3.34*i/16 for i in range(17)]
        seam(K,cloth,[(u,t+.027*math.sin(u)) for u in angles],
             .0015,INDIGO_DARK,elbow,.0024)
    rolls=[[cloth(i*math.tau/28,t,d) for i in range(28)]
           for t,d in ((1.407,-.007),(1.424,.015),(1.472,.018),(1.515,.010))]
    K.solid(rolls,[SAND],elbow,'cloth',smooth=True)
    part(('Left' if side=='L' else 'Right')+' rolled denim sleeve and tan cuff')


def model(K,A,shell,part,w):
    coat(K,A,shell,part)
    for side,j in A.JOINTS.items():
        sleeves(K,A,part,side,j)

