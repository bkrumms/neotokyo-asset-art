"""Flight goggles. Sheet front 285:316, profile 342:323. Blue cheeks hold
a shallow striped peak, violet glass with points, rust leather underchin cup.
Full hard roof returns into a strapped back. Stations y / half x / forward / aft, neck mm:
540 72 83 -80    441 165 308 100    337 274 365 -92    241 283 314 -244    87 225 257 112
"""
from math import sin,cos,pi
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

    ink='#172432'
    blue='#376d88'
    edge='#83bccb'
    tan='#a84d32'
    for s in (-1,1):
        side=lambda z,y,d:V(d*s,y,z)
        plate(side,[(-89,329),(111,326),(151,250),(115,132),(71,108),(-79,196)],ink,263,59,7,'rubber')
        plate(side,[(42,290),(150,292),(155,154),(115,104),(54,149)],'#195371',269,55,6)
        plate(side,[(-131,303),(-115,366),(-17,386),(50,382),(123,301),(64,271),(18,303)],blue,281,53,6)
        plate(side,[(-117,314),(-108,356),(32,362),(90,309),(63,297),(28,320)],'#274c67',285,16,5)
        plate(side,[(36,284),(111,284),(140,250),(118,116),(56,120),(13,214),(13,261)],'#6e3024',284,37,5,'leather')
        plate(side,[(34,280),(101,280),(124,250),(122,121),(71,119),(19,207),(19,262)],tan,291,30,5,'leather')
    def strap(a,h,d):
        return V((222+d)*sin(a),270+h,-25-(213+d)*cos(a))
    K.solid([[strap(a,h,d) for h,d in [(-28,-8),(28,-8),(28,6),(24,10),(-24,10),(-28,6)]]
             for a in (pi*i/24 for i in range(-12,13))],[ink],mat='rubber',smooth=True)
    part('Rear band and finned cheek frames')

    # A broad, shallow roll above the seam. Keep the brim and strap anchors fixed.
    levels=[
        [(0,392,306),(97,390,289),(180,361,244),(222,325,179),(249,296,107),
         (237,293,-30),(207,293,-131),(125,291,-212),(0,291,-241)],
        [(0,416,329),(105,410,314),(185,395,279),(236,365,208),(257,323,133),
         (244,325,-47),(207,316,-154),(120,309,-222),(0,307,-250)],
        [(0,441,306),(99,437,295),(185,417,251),(230,397,171),(239,380,78),
         (236,378,-76),(198,374,-172),(119,371,-222),(0,371,-249)],
        [(0,501,231),(96,501,222),(158,501,185),(184,501,130),(192,501,69),
         (191,501,-73),(172,501,-152),(117,501,-198),(0,501,-212)]]
    # Follow the same oval inward on each successive course to keep the
    # highlight continuous all the way around the shallow crown.
    for height,scale in [(513,.939),(524,.84),(532,.70),(537,.54),(540,.36)]:
        levels.append([(x*scale,height,z*scale) for x,_,z in levels[3]])
    def loop(section):
        return [V(*p) for p in section]+[V(-x,y,z) for x,y,z in section[-2:0:-1]]
    K.solid([loop(s) for s in levels],[blue],mat='armor')
    for s in (-1,1):
        K.sweep([V(57*s,501,226)]+[V(x*s,y,z) for x,y,z in levels[3][1:]],.003,'#1f495f',mat='armor',segments=6)
        K.sweep([V(238*s,379,32)]+[V(x*s,y,z) for x,y,z in levels[2][5:]],.0035,'#203f56',mat='armor',segments=6)
    stripe=[(64,416,334,-8),(62,445,310,-7),(59,505,235,-6),
            (58,518,217,-6),(58,529,194,-6),(58,537,162,-8),
            (58,542,125,-11),(58,545,83,-14),(58,546,0,0),
            (58,545,-76,15),(58,542,-115,11),(58,537,-148,9),
            (58,529,-178,8),(58,518,-199,7),(59,505,-216,7),(64,372,-253,13)]
    shell([[V(-r,y-2,z+e),V(0,y,z),V(r,y-2,z+e)] for r,y,z,e in stripe],
          '#c75229',lambda p:(0,-.013,-.045*p.z),mat='armor',smooth=False)
    mask([[(0,315,-235),(126,323,-205),(200,324,-137),(222,317,-29)],
          [(0,229,-229),(112,230,-204),(191,232,-127),(214,228,-42)],
          [(0,174,-206),(111,176,-181),(168,184,-112),(200,194,-53)]],
        ink,28,'rubber')
    part('Gently rounded blue shell, raised orange stripe and rear padding')

    peak=mask([
        [(0,424,332),(100,422,325),(175,407,311),(228,373,242),(266,315,141),(269,314,72)],
        [(0,396,379),(103,394,374),(182,378,330),(245,336,267),(282,280,151),(281,281,73)],
        [(0,386,375),(103,384,371),(182,368,329),(245,326,266),(282,270,150),(281,271,73)]],edge,24)
    K.sweep(peak[-1],.006,ink,mat='rubber')
    part('Flared ice blue peak')

    glass=pane('Deep violet polarized glass',.81)
    lens=mask([
        [(0,390,323),(100,389,316),(172,374,288),(195,362,265),(223,318,224),(245,304,156)],
        [(0,195,307),(103,194,302),(170,191,288),(195,189,273),(221,193,234),(242,208,156)]],
        '#383471',11,glass)
    K.sweep(lens[1],.005,'#252449',mat='armor')
    for s in [-1,1]:
        plate(lambda x,y,d:V(s*x,y,285+d-.73*(x-176)),
              [(174,194),(197,193),(188,157),(163,113),(177,160)],'#353170',3,14,2,glass)
        for x,t in [(52,23),(92,7)]:
            shell([[V(s*(x+h*58+j*t),206+h*153,309+h*14-.053*(x+h*58+j*t)) for j in (0,1)] for h in (0,.33,.66,1)],
                 '#968bd7',(0,0,-.005),mat=glass)
    K.sweep(lens[0],.014,ink,mat='rubber')
    part('Wide violet lens with downward swept points')

    rows=[
        [(0,90,250),(75,95,242),(142,107,220),(209,139,173),(259,182,127),(288,221,46)],
        [(0,40,234),(75,40,222),(149,54,201),(220,81,155),(263,112,101),(288,191,21)]]
    mask(rows,'#893423',25,'leather')
    mask([
        [(0,108,253),(77,108,246),(94,92,244)],
        [(0,99,263),(78,98,257),(99,88,249)],
        [(0,37,247),(72,37,241),(96,49,234)],
        [(0,28,228),(71,28,222),(87,46,219)]],tan,39,'leather')
    for s in (-1,1):
        K.sweep([V(s*x,y,z) for x,y,z in [(94,94,235),(142,102,218),(209,134,171),(259,177,125)]],.003,'#c96a46',mat='leather',segments=6)
    part('Curved leather chin harness and padded cup')
    for s in (-1,1):
        K.rod(V(283*s,244,64),V(301*s,244,64),.026,.026,ink,mat='armor',segments=12)
        K.rod(V(298*s,244,64),V(306*s,244,64),.019,.016,edge,mat='armor',segments=10)
        for k in range(5):
            y=148+15*k
            K.rod(V(291*s,y,101),V(291*s,y+8,101),.002,.002,'#d68b52',mat='leather',segments=5,bevel=.0005)
    K.bar(V(0,270,-243),(.055,.037,.012),blue,mat='armor',bevel=.005)
    K.bar(V(0,270,-253),(.04,.023,.006),ink,mat='rubber',bevel=.003)
    K.bar(V(0,270,-259),(.008,.027,.005),edge,mat='armor',bevel=.002)
    part('Chin strap hinge, edge stitching and rear clasp')

