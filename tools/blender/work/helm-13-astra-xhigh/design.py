"""Bitzball Sunshield. Sheet profile 532:324, front 193:315.
Burnt orange team rail and brown swept lip close at the flared square tail,
fully enclosed level crown, flat apricot forehead, blue-rimmed purple shield down to chin.
Matched heights mm / half width / forward / rear
530 165 196 -179    425 254 306 -137   331 254 355 -575   223 235 354 -513   66 164 293 153
"""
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

    copper='#bd5e22'
    rust='#783610'
    brown='#482612'
    steel='#255776'
    deep='#192f3c'
    for s in (-1,1):
        side=lambda z,y,d:V(s*d,y,z)
        board=[(-258,193),(154,305),(180,347),(139,459),(98,464),(-96,408),(-258,384)]
        plate(side,board,rust,254,53,6)
        plate(side,[(-256,225),(164,335),(135,458),(98,463),(-86,413),(-256,383)],copper,263,29,5)
        brand(lambda x,y,d:V((263+d)*s,298+(x*-s)*.257+y,-s*x-51),337,90,'#fff2df')
        # Cutout below the near straight rail.
        lip=[(-298,204),(-277,174),(-193,160),(-124,135),(-79,102),(-107,173),(-98,199),(-63,241)]
        plate(side,lip,brown,248,43,5)
        plate(side,A.shrink(lip,.86),'#6b3617',251,13,4)
    part('Team side rails with BITZBALL relief and cutaway fins')

    tail=[]
    for z,x,b,t in [(-241,253,200,384),(-300,214,186,381),(-432,163,172,379),
                    (-491,157,173,386),(-534,166,222,394),(-578,182,347,401)]:
        tail.append([V(a,h,z) for a,h in [(-x+14,t),(x-14,t),(x,t-10),(x,b+34),
            (x-32,b),(0,b-10),(-x+32,b),(-x,b+34),(-x,t-10)]])
    K.solid(tail,[copper,'#dc813e',copper,rust,brown,brown,rust,copper,'#dc813e'],mat='armor')
    part('Flared square tail and tucked keel')

    mask([
        [(0,463,272),(108,462,257),(184,460,220),(223,458,170),(255,453,127)],
        [(0,445,297),(113,445,278),(195,442,235),(236,441,175),(258,429,122)],
        [(0,371,341),(129,370,328),(210,360,274),(249,336,201),(262,310,114)]
    ],copper,36)
    mask([
        [(0,463,279),(103,461,268),(110,453,264)],
        [(0,445,306),(105,446,291),(114,443,286)],
        [(0,370,348),(118,369,335),(128,375,332)]
    ],'#efb172',16)
    mask([
        [(0,382,351),(129,379,338),(210,368,283),(253,347,211),(267,315,107)],
        [(0,374,363),(131,372,346),(216,360,293),(263,341,214),(269,309,103)],
        [(0,348,363),(131,346,346),(216,334,293),(263,315,214),(269,283,103)],
        [(0,342,351),(129,340,338),(210,328,283),(253,307,211),(267,275,107)]
    ],steel,34)
    part('Apricot brow inset and stepped blue gasket')

    rows=[
        [(0,361,353),(85,359,346),(145,354,328),(202,340,295),(244,319,223),(252,306,124)],
        [(0,281,361),(83,280,352),(146,277,328),(205,266,289),(238,258,219),(245,253,132)],
        [(0,158,343),(77,158,337),(140,154,314),(188,142,278),(218,134,217),(227,128,143)],
        [(0,69,308),(69,68,305),(111,55,281),(148,62,253),(174,72,207),(184,77,159)],
        [(0,19,263),(60,21,255),(92,24,238),(114,29,216),(139,37,187),(148,46,169)]]
    mask(rows,'#302061',18,'glass')
    # Fitted facets follow two panes and the rim.
    for s in (-1,1):
        for start,size,c in [(.86,.11,'#49308b'),(1.03,.55,'#6748ac'),(1.61,.06,'#9271c8'),(3.1,.37,'#382680')]:
            patch=[]
            for row in rows:
                j=int(start)
                a,b=[V(s*x,y,z) for x,y,z in row[j:j+2]]
                patch.append([a.lerp(b,f-j)+V(s*.9,0,1.4) for f in (start,start+size)])
            shell(patch,c,(0,0,-.004),mat='glass',smooth=False)
        K.solid([[V((x+d)*s,y,z+u) for d,u in [(-29,-31),(-29,12),(8,12),(15,5),(15,-23),(7,-31)]]
             for x,y,z in [row[-1] for row in rows]+[(79,14,219)]],[deep,steel,steel,deep,deep,deep],mat='armor')
    mask([
        [(0,84,314),(74,82,312),(102,64,306)],
        [(0,69,325),(74,69,321),(105,57,312)],
        [(0,23,293),(67,23,283),(91,29,271)],
        [(0,5,246),(65,6,237),(85,15,232)]
    ],steel,41)
    part('Tapered violet visor with blue chin return')

    # The apricot brow climbs to a horizontal roof. The long tail
    # retains its independent rake below the folded copper shoulders.
    levels=[
      [(0,421,259),(105,419,250),(181,417,214),(219,410,154),(223,412,112),
       (222,344,-140),(221,310,-235),(156,326,-251),(0,325,-259)],
      [(0,461,276),(110,459,263),(184,458,226),(227,459,169),(241,463,105),
       (242,411,-126),(237,393,-238),(186,387,-264),(0,386,-282)],
      [(0,518,214),(108,518,205),(162,518,177),(182,518,145),(190,518,102),
       (190,518,-113),(181,518,-177),(146,518,-205),(0,518,-211)],
      [(0,530,197),(106,530,190),(151,530,166),(171,530,138),(177,530,99),
       (177,530,-110),(168,530,-171),(141,530,-191),(0,530,-197)]]
    def loop(section):
        return [V(*p) for p in section]+[V(-x,y,z) for x,y,z in section[-2:0:-1]]
    K.solid([loop(s) for s in levels],['#c96a29'],mat='armor')
    for s in (-1,1):
        K.sweep([V(x*s,y,z) for x,y,z in levels[2][1:]],.0035,rust,mat='armor',segments=6)
    # Central painted stripe returns to the brow and the back slope.
    def line(w,y,z,e):
        return [V(-w,y,z+e),V(0,y,z),V(w,y,z+e)]
    shell([line(104,460,280,-12),line(104,520,218,-8),line(103,534,197,-7),
           line(101,534,-195,5),line(101,520,-214,4),line(99,391,-283,10)],
           '#df914a',lambda p:(0,-.013,-.048*p.z),mat='armor',smooth=False)
    part('Level roof with apricot center panel and copper chamfers')
    mask([[(0,363,-249),(124,356,-212),(196,350,-138),(221,335,-60)],
          [(0,216,-241),(122,218,-203),(191,226,-133),(217,229,-43)],
          [(0,164,-199),(113,164,-165),(169,167,-111),(189,184,-62)]],brown,28,'rubber')
    part('Padded closure at rear cutaway')

