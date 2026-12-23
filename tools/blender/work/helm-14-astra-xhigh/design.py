"""Bitzball comms cap. Source 114x83, sheet profile 440:296 and front 290:293.
Raised white side letters on the raked green headband, a mint staircase
above a black flat peak, cyan notch lens and one plum microphone. Squared
solid level roof closes behind the head and drops narrow swept points at either side.
y/half x/forward/aft in millimetres:
531 171 162 -249   426 254 250 -71    333 278 450 -433    237 249 311 -411   107 222 302 149
"""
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

    def brand(mapper,width,height,c):
        # 39-unit block italic relief. Each counter is open through to the enamel.
        glyph={
            'B':(5,[[(0,0),(1.35,0),(1.35,7),(0,7)],
                 [(1.2,7),(4,7),(5,6),(5,4.3),(4.4,3.5),(5,2.9),(5,1),(4,0),(1.2,0),
                  (1.2,1.3),(3.5,1.3),(3.5,2.9),(1.2,2.9),(1.2,4.1),(3.5,4.1),(3.5,5.7),(1.2,5.7)]]),
            'I':(1.4,[[(0,0),(1.4,0),(1.4,7),(0,7)]]),
            'T':(5,[[(0,7),(5,7),(5,5.6),(3.2,5.6),(3.2,0),(1.8,0),(1.8,5.6),(0,5.6)]]),
            'Z':(5,[[(0,7),(5,7),(5,5.6),(1.8,1.4),(5,1.4),(5,0),(0,0),(0,1.4),(3.2,5.6),(0,5.6)]]),
            'A':(5,[[(0,0),(1.4,7),(3.6,7),(5,0),(3.5,0),(2.5,5.7),(1.5,0)],
                 [(1.5,1.6),(3.5,1.6),(3.5,2.9),(1.5,2.9)]]),
            'L':(4,[[(0,7),(1.4,7),(1.4,1.4),(4,1.4),(4,0),(0,0)]])}
        x=-19.8
        for ch in 'BITZBALL':
            advance,shapes=glyph[ch]
            for shape in shapes:
                plate(mapper,[((x+i+.135*j)*width/39.4,j*height/7) for i,j in shape],c,2,3,0)
            x+=advance+.7

    green='#355d30'
    dark='#1b381f'
    mint='#98b893'
    bill='#111421'
    for s in (-1,1):
        wall=lambda z,y,d:V(s*d,y,z)
        outline=[(-438,180),(-413,333),(109,478),(159,470),(197,445),(197,333),(-395,161)]
        plate(wall,outline,dark,254,46,6)
        plate(wall,[(-395,183),(-395,334),(113,475),(148,460),(167,445),(167,342)],green,261,27,5)
        brand(lambda x,y,d:V((261+d)*s,285+(-x*s)*.279+y,-x*s-120),455,95,'#e8ebd6')
        plate(wall,[(-390,171),(-78,258),(-102,177),(-52,103),(-179,138)],dark,241,39,5)
        plate(wall,[(-365,173),(-89,253),(-111,177),(-69,101),(-166,141)],'#284628',246,17,3)
    mask([
        [(0,342,-405),(172,342,-406),(236,330,-416)],
        [(0,186,-431),(167,180,-434),(241,175,-436)]],green,31)
    mask([
        [(0,222,-426),(156,222,-430),(226,218,-433)],
        [(0,186,-436),(155,183,-440),(226,180,-443)]],dark,17)
    K.bar(V(0,205,-435),(.052,.026,.01),bill,mat='rubber',bevel=.006)
    K.bar(V(0,205,-443),(.036,.017,.006),mint,mat='armor',bevel=.003)
    part('Chiselled team band and swept lower lips')

    mask([
        [(0,472,235),(133,470,225),(181,469,200),(234,459,158)],
        [(0,352,255),(142,350,248),(186,344,228),(241,342,170)]
    ],green,36)
    mask([
        [(0,474,246),(121,472,233),(170,468,213),(224,462,162)],
        [(0,414,259),(136,413,246),(177,410,226),(231,408,169)]
    ],mint,18)
    mask([
        [(0,488,235),(101,487,229),(137,463,224)],
        [(0,471,253),(105,469,246),(147,453,237)]
    ],'#c2d4aa',21)
    # The bill rises slightly toward the front.
    profile=[(0,456),(152,445),(230,413),(276,335),(270,127),(230,86),(173,187),(82,202),(0,207)]
    profile+= [(-x,z) for x,z in profile[-2:0:-1]]
    plate(lambda x,z,d:V(x,d+(z-180)*.028,z),profile,bill,353,27,5)
    part('Mint steps and broad black bill')

    glass=pane('Teal glass',.68)
    shield=[
        [(0,331,316),(37,331,315),(133,330,305),(196,327,273),(229,324,221),(241,321,133)],
        [(0,286,317),(37,282,316),(131,283,301),(192,282,274),(221,281,234),(229,275,144)],
        [(0,214,316),(38,195,315),(128,194,301),(182,194,280),(208,222,251),(219,256,166)]]
    lines=mask(shield,'#25969e',12,glass)
    for line in (lines[0],lines[2]):
        K.sweep(line,.005,'#175661',mat='armor',segments=6)
    mask([
        [(0,221,318),(36,202,317),(99,201,306)],
        [(0,204,319),(34,188,316),(99,194,305)],
        [(0,172,302),(23,184,310),(96,192,303)]],'#1d6575',9,glass)
    for s in (-1,1):
        for x,r in [(82,31),(131,9)]:
            shell([[V((x+t*s*70+s*j*r)*s,202+115*t,321-abs(x+t*s*70+s*j*r)*.127)
                    for j in (0,1)] for t in (0,.4,.8,1)],'#72ced4',(0,0,-.007),mat=glass)
        plate(lambda z,y,d:V(d*s,y,z),[(77,339),(218,353),(211,312),(172,268),(71,261)],bill,255,48,5)
    part('Chamfered cyan screen with pointed nose lip')

    plum='#4a2454'
    K.rod(V(234,278,103),V(275,278,103),.037,.036,bill,mat='armor',segments=10)
    K.rod(V(268,278,103),V(280,278,103),.023,.022,plum,mat='armor')
    path=[(250,286,107),(247,204,125),(237,161,144),(212,121,181),(155,87,237),(91,79,276),(38,81,291)]
    K.sweep([V(*p) for p in path],.016,plum,mat='armor')
    K.solid([[V(x,85+h*r,297+z*r) for h,z in [(-1,-.36),(-1,.42),(-.4,1),(.48,1),(1,.39),(1,-.39),(.46,-1),(-.46,-1)]]
        for x,r in [(-38,13),(-19,27),(39,30),(66,17)]],['#351636',plum,'#693467',plum],mat='armor')
    part('Single violet microphone on a bent arm')

    # The rear corners ease into the low team rails. The side rake and
    # horizontal roof meet at a chamfer instead of an inflated arc.
    levels=[
        [(0,435,220),(132,435,207),(218,425,166),(227,429,110),
         (227,345,-126),(227,293,-303),(219,280,-386),(173,279,-400),(0,280,-401)],
        [(0,472,235),(130,469,224),(202,465,191),(235,467,106),
         (238,415,-135),(231,361,-304),(222,318,-387),(172,335,-408),(0,343,-410)],
        [(0,520,179),(128,520,171),(174,520,141),(189,520,103),
         (189,520,-135),(185,520,-222),(165,520,-255),(121,520,-268),(0,520,-268)],
        [(0,531,164),(124,531,156),(162,531,130),(175,531,100),
         (175,531,-135),(171,531,-219),(153,531,-242),(116,531,-254),(0,531,-254)]]
    def loop(section):
        return [V(*p) for p in section]+[V(-x,y,z) for x,y,z in section[-2:0:-1]]
    K.solid([loop(s) for s in levels],['#466f3d'],mat='armor')
    # Recessed paint line and pale mint edge continue the stepped brow.
    for s in (-1,1):
        K.sweep([V(x*s,y,z) for x,y,z in levels[2]],.003,dark,mat='armor',segments=6)
    roof=lambda x,z,h:V(x,h,z)
    outline=[(-103,151),(103,151),(126,119),(126,-204),(98,-241),(-98,-241),(-126,-204),(-126,119)]
    plate(roof,outline,dark,532.8,8,1.5)
    plate(roof,A.shrink(outline,.979),'#487641',534,6,1.7)
    part('Level painted deck with bevelled shoulders')

    # Under the rear, a swept fitted liner meets the ear cutaways.
    mask([[(0,344,-243),(130,344,-210),(200,344,-140),(226,344,-35)],
          [(0,224,-239),(116,220,-210),(187,216,-135),(219,221,-47)],
          [(0,154,-194),(105,161,-173),(158,176,-108),(191,196,-59)]],dark,25,'rubber')
    part('Fitted rear neck return')

