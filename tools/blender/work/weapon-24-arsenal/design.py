# Hand Blaster (weapon/24), 1.20 m. Source 70 x 252, grip (26.53,122.22).
# The sheet invented a protruding pistol grip; the original is a single
# tilted teal barrel/body, which remains the silhouette here. Use the
# sheet's machined ring collars, amber indicator and circular rear panel.
# Register v, u extent, half depth: 0..27: 0..26, 12; 28..57: 0..36,15;
# 58..90: 0..46,17; 91..124: 2..52,16; 124..172: 0..62,13;
# 173..219: 8..69,16; 220..251: 28..69,14. The palette is dark
# turquoise enamel, blue-gray gunmetal, dark rubber and amber.
# Recognition: wide banded muzzle sleeve, inset gold information strip and
# round dark aft seal. Tapered closed rear cap matches the source.
import math

COVERS=None


def model(K,A,shell,part,w):
    w.s = 1.2 / w.art.h
    teal='#2f6d74'
    teal_light='#578f94'
    teal_dark='#214c54'
    slate='#596672'
    steel='#89959c'
    dark='#2b353e'
    rubber='#232e32'
    gold='#c9ae65'
    goldlight='#e9d88c'

    def p(u,v,x=0): return w.at(u,v,x)
    def d(v): return w.d(v)
    def section(rows,col,n=16,power=.84,mat='steel',pinch=False):
        rings=[]
        for v,u,ru,rx in rows:
            ring=[]
            for i in range(n):
                c=math.cos(i*math.tau/n)
                s=math.sin(i*math.tau/n)
                depth=rx
                if pinch and c<0:
                    taper=max(0.0,1.0-abs(v-127)/35)
                    depth*=1.0-.52*taper
                ring.append(p(u+ru*math.copysign(abs(c)**power,c),v,
                              depth*math.copysign(abs(s)**power,s)))
            rings.append(ring)
        K.solid(rings,[col],mat=mat)
    def rod(a,b,ra,rb,col,n=16,mat='steel'):
        K.rod(p(*a),p(*b),d(ra),d(rb),col,mat=mat,segments=n,bevel=.0015)
    def path(points,radii,col,mat='steel',n=12):
        radii=[d(r) for r in radii] if isinstance(radii,list) else d(radii)
        K.sweep([p(*q) for q in points],radii,col,mat=mat,segments=n)

    # The bore is a genuine dark cavity with a machined annular rim.
    n=20
    rows=[(.35,11.4),(2.5,12.5),(7.5,12.5),(9.0,11.6),(9.0,7.2),
          (2.2,7.2),(.35,8.0)]
    verts=[p(12.7+r*math.cos(i*math.tau/n),v,r*math.sin(i*math.tau/n))
           for v,r in rows for i in range(n)]
    faces=[]; cols=[]
    for i in range(len(rows)):
        j=(i+1)%len(rows)
        for k in range(n):
            faces.append([i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k])
            cols.append(dark if i in (4,5) else (slate if i==0 else teal))
    K.R.closed_solid(verts,faces,cols,'steel','none',False)
    rod((12.7,8.8,0),(12.7,10.1,0),7.3,7.3,rubber,mat='rubber')
    section([(8.3,13,12.6,12.6),(24,14.5,13.5,13.5),(28,15,14.0,14.0)],
            teal,n=16)
    section([(26.7,15,13.9,14),(29,16.2,16,15.8),(32,17,17,16.2),
             (57,20.8,20.3,17.4),(65,22.4,21.7,18.1)],teal,n=16)
    for side in (-1,1):
        w.plate([(31,40),(37,46),(39,53),(40,69),(36,73),(34,60)],
                4.8,teal_dark,x=side*6.9,bevel=.3,rim=teal_light)
    part('Bored teal muzzle and flared sleeve')

    # Three robust bent axial collars follow the widening source outline;
    # each gray ring is seated in a shallow dark groove floor.
    section([(58,21.8,20.8,16.8),(64,22.7,21.6,17.2),(71,23.9,21.5,17.3),
             (78,25,21.8,17.0),(88,27,21.5,16.5),(94,28,20.5,15.5)],
            teal_dark,n=20)
    for v,u,ru,rx in [(58.5,21.5,22.5,18.8),(69.2,23.6,22.9,19.0),(80,25.4,23.0,18.8)]:
        section([(v,u,ru-.9,rx-.8),(v+1,u,ru,rx),(v+6,u+.8,ru,rx),
                 (v+7.8,u+1.2,ru-.9,rx-.9)],slate,n=20)
    part('Three machined gray collars and dark recessed seats')

    # Rounded faceted main body gradually leans right exactly as the art,
    # supported by overlapping sides that form the actual solid.
    section([(89,28,20.5,15.6),(95,29,23,17),(115,34,24,16.4),
             (125,36,24.4,15),(137,38,24.4,13.8),(154,40,24.6,14),(171,42,25,14.8),(196,44,23.5,16.6),
             (213,45.5,21.5,15.9),(220,47,19,14.5)],teal,n=16,power=.69,pinch=True)
    for side in (-1,1):
        w.plate([(9,95),(25,91),(39,92),(46,99),(49,119),(57,164),
                 (64,195),(65,210),(58,218),(40,218),(21,197),
                 (28,170),(31,140),(28,120),(23,109)],3.4,teal,
                x=side*12.9,bevel=.34,rim=teal_light)
        w.plate([(26,95),(38,96),(46,103),(47,113),(54,152),
                 (58,175),(56,179),(40,174),(36,164),(32,130),(29,109)],
                3.1,dark,x=side*15,bevel=.32,rim=slate)
        w.plate([(30,99),(38,99),(43,104),(43,111),(49,147),(52,170),
                 (48,172),(42,167),(39,157),(33,125),(28,109)],
                1.9,slate,x=side*16.5,bevel=.3,rim=steel)
        w.plate([(32,101),(38,103),(40,112),(46,141),(46,144),
                 (41,142),(36,121),(31,108)],1.1,gold,
                x=side*17.6,bevel=.26,rim=goldlight)
        for v,u in [(148,43.4),(157,45.2),(164,46.8)]:
            w.plate([(u-2.0,v),(u+2.5,v+1.1),(u+3,v+5.2),(u-1.2,v+4)],
                    1.4,gold,x=side*17.6,bevel=.26,rim=goldlight)
        # Circular mechanical access plate follows the aft body thickness.
        rod((54,197,side*14.4),(54,197,side*16.5),11.1,10.0,dark,n=16)
        rod((54,197,side*16.3),(54,197,side*18.2),8.9,8.2,slate,n=16)
        w.plate([(52,190),(56,190),(57,194),(55,199),(58,203),
                 (57,205),(51,203),(50,198)],1.5,dark,
                x=side*18.1,bevel=.27,rim=steel)
    part('Tilted teal receiver, gold inset and circular access plates')

    # Integrated slim palm saddle and lower longitudinal teal rail, matching
    # the source left-hand plane. Avoid any extra external pistol handle.
    w.plate([(7,122),(20,119),(26,122),(34,144),(38,170),(39,205),
             (34,214),(20,213),(12,205),(5,177),(1,150),(1,136)],
            13,teal_dark,bevel=.35,rim=teal_light)
    for side in (-1,1):
        w.plate([(8,128),(18,124),(23,128),(28,150),(33,176),(33,204),
                 (29,209),(20,208),(14,201),(8,174),(4,146)],
                2.8,teal,x=side*6.4,bevel=.31,rim=teal_light)
        w.plate([(3,128),(13,124),(18,125),(17,135),(5,140),(2,137)],
                2.5,gold,x=side*6.8,bevel=.29,rim=goldlight)
        w.plate([(21,128),(27,131),(30,144),(29,153),(24,151),(20,139)],
                1.7,rubber,x=side*7.9,bevel=.26,mat='rubber')
    path([(24,120,0),(26.53,122.22,0),(28,129,0),(28.5,137,0)],
         [4.4,4.9,4.9,4.6],rubber,mat='rubber',n=10)
    part('Integrated palm saddle and long teal lower rail')

    # A full shaped rear cap closes the broad and narrow profiles.
    section([(214,47,18.8,14.7),(219,47.5,21,16),(225,48.5,20.2,15.8),
             (236,49.5,18.6,14.8),(245,50.5,13.5,11.6),(251.5,50.5,6.0,6.9)],
            dark,n=16,power=.75)
    section([(216,47.2,19.4,15.2),(219,47.5,21.8,16.8),
             (223,48,21.8,16.8),(226,48,20.2,15.8)],slate,n=16,power=.78)
    for side in (-1,1):
        w.plate([(39,225),(53,224),(59,229),(57,235),(51,241),
                 (45,238),(40,233)],3.8,slate,
                x=side*14.6,bevel=.3,rim=steel)
        w.plate([(43,228),(52,227),(55,230),(53,235),(50,237),
                 (46,235)],1.5,dark,x=side*16.5,bevel=.27)
    part('Closed stepped dark rear cap with fitted return panels')


