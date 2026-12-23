"""Glacier Shield Helm. Measurements in thousandths relative to the neck pivot +24.
Icon width/height 91/93. Three-quarter width/height 775/858, vent/height 149/858.
Front blueprint 222/279 with 154/222 shield width, back closure beneath swept crest.
Use the higher rise from the icon rather than the long pointed nose of the new side sheet.
 y    x    +z    -z
671   31  -253  -274   swept amethyst dorsal fin
611   38    49    23   green runner meets crest
431  194   316  -221   peaked green brow and indigo temples
331  266   340  -350   ice-blue refractor and trailing split blades
204  205   328  -214   graphite cartridge and split cheek rails
104  151   317  -142   seal at base of glass, nape protector
 -8   45   301   214   three recessed intake slots
"""

COVERS = 'head'


def model(K, A, shell, part, w):
    ink, gasket, charcoal = '#0c0c1a', '#161529', '#27283b'
    indigo, blue, lilac = '#384475', '#465387', '#7786bb'
    purple, amethyst, edge = '#372d53', '#584c7b', '#8479a2'
    midnight = '#20254c'
    mint, leaf, forest = '#a3d28b', '#5d9e53', '#355f3d'
    ice, frost, ocean = '#91e4f4', '#b9f4ff', '#205967'

    def pt(x, y, z):
        return (x*.001, (y-24)*.001, z*.001)

    def bolt(f, profile, c, top, depth, b=3, line=None, mat='armor'):
        A.panel(lambda x,y,d: pt(*f(x,y,d*1000)), profile, c, '', top*.001,
                depth*.001, b*.001, mat, line)

    def solid(rows, colors, mat='armor', smooth=False):
        K.solid([[pt(*p) for p in row] for row in rows], colors, '', mat, smooth)

    def seam(path, r, color, mat='helm'):
        K.sweep([pt(*p) for p in path], r*.001,color,'',mat,segments=4,end='flat')

    def both(half):
        return [(-x,y) for x,y in reversed(half)] + half

    def side(s):
        return lambda z,y,d:(s*d,y,z)

    def nape(x,y,d):
        return x,y,-d

    # Padding follows the cutaway behind the chin. The visible neck seat steps inward.
    A.loft([((h-24)*.001, a*.001, b*.001, 0, z*.001) for h,a,b,z in [
        (29,95,102,-4),(46,112,116,-8),(65,113,117,-10),
        (93,136,142,-11),(136,147,173,-4),(208,181,202,-5),(308,186,217,2),
        (396,180,222,11),(434,170,202,21),(501,136,165,22),(549,96,119,17)]],
        gasket,'','armor',p=.76,n=20)
    for h,a,b in [(47,114,121),(63,117,122),(85,132,136)]:
        A.loft([((h-24+d)*.001,(a-i)*.001,(b-i)*.001,0,-.011)
                for d,i in [(-7,7),(-4,0),(4,0),(7,4)]],
                charcoal if h!=63 else ink,'','armor',p=.78,n=20)
    # Rear has two independent clipped corner plates over a double-sided spine.
    bolt(nape,both([(58,118),(99,163),(112,339),(84,441),(58,458)]),midnight,213,127,10)
    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,-224+(x-39)*.19-d)
        bolt(f,[(35,144),(83,162),(156,214),(164,366),(109,413),(39,419)],
             indigo,1,78,6)
        bolt(f,[(45,177),(160,232),(167,270),(167,364),(104,392),(45,386)],
             midnight,6,30,4)
        bolt(f,[(49,214),(146,252),(155,273),(155,345),(49,365)],gasket,11,23)
        for y in (254,284,314):
            bolt(f,[(55,y-10),(141,296+(y-289)*.6-9),(141,296+(y-289)*.6+5),
                    (55,y+5)],charcoal,16,11,2,'#424664')
    bolt(nape,both([(25,118),(44,151),(44,430)]),ink,226,64,2)
    for y0,y1,deep in [(126,203,225),(201,290,228),(288,382,231),(380,461,235)]:
        bolt(nape,both([(21,y0),(35,y0+18),(35,y1-5),(32,y1)]),
             purple,deep+9,46,4,amethyst)
        bolt(nape,both([(13,y0+12),(24,y0+23),(24,y1-12)]),midnight,deep+11,20,3,amethyst)
    part('Shaped neck seat and four-piece rear latch')

    # Shoulder of each brow arch is cut high to house the green brace.
    # These sagittal sections wrap the temples and continue down into the rear shoulders.
    arch = [
        [(0,409,318),(58,411,301),(92,420,270),(132,441,235),(161,446,210),
         (183,435,189),(190,421,159),(197,394,115)],
        [(0,449,294),(54,448,284),(95,459,251),(134,486,214),(158,490,188),
         (184,465,166),(197,434,142),(204,401,107)],
        [(0,501,257),(52,500,251),(90,491,232),(130,509,191),(157,509,161),
         (183,487,137),(201,449,114),(207,407,83)],
        [(0,552,186),(50,548,182),(89,540,174),(128,530,150),(161,510,119),
         (188,480,87),(204,447,63),(208,408,39)],
        [(0,587,94),(52,581,92),(89,571,80),(127,554,59),(158,524,36),
         (186,488,14),(203,442,-3),(207,408,-17)],
        [(0,600,3),(49,594,0),(83,580,-26),(114,552,-48),(150,518,-65),
         (172,481,-90),(192,445,-108),(200,403,-130)],
        [(0,568,-99),(52,560,-109),(86,540,-119),(117,518,-133),(147,482,-151),
         (164,454,-162),(179,421,-175),(176,386,-188)],
        [(0,481,-216),(34,473,-211),(66,462,-206),(94,452,-198),(117,439,-194),
         (134,424,-189),(145,402,-185),(150,371,-187)]]
    for s in (-1,1):
        rows=[[pt((x-.6)*s,y,z) for x,y,z in row] for row in arch]
        shell(rows,indigo,lambda p:(-.17*p.x,-.057,-.20*p.z),'','armor',True)
        seam([(s*x,y,z) for x,y,z in arch[0]],5,ink)
        seam([(s*row[-1][0],row[-1][1],row[-1][2]) for row in arch],5,midnight)
    part('Arched indigo temples and brow shell')

    # The crest has its own airfoil section. The rising leading edge clears the
    # skull and the cut-back trailing edge overhangs the centre of the nape.
    # Station = depth, height of lip, shoulder width, root height, root width.
    dorsal=[
        (84,580,29,539,59),(47,605,34,532,74),(18,616,37,519,82),
        (-37,634,39,496,93),(-99,648,38,471,99),(-162,657,36,443,94),
        (-212,662,34,419,83),(-228,663,33,426,79),(-237,664,32,477,71),
        (-253,665,31,534,59),(-274,665,30,582,48),(-301,664,29,623,38),
        (-316,659,26,641,31),(-319,655,25,648,28)]
    rings=[]
    for z,y,r,f,w0 in dorsal:
        h=y-f
        b=min(6,h*.16)
        # Narrow bright bevel, main face, violet return, and dark underside.
        half=[(r-b,y),(r,y-b),(r+(w0-r)*.31,y-h*.31),
              (w0-2,f+h*.23),(w0,f+b),(w0-b,f)]
        rings.append([(x,t,z) for x,t in both(half)])
    solid(rings,[midnight,purple,'#473962',amethyst,edge,'#6f628f',
                 edge,amethyst,'#473962',purple,midnight,ink])
    # Faceted runners fitted along the crest with short breaks in the spine.
    for i,j in [(1,4),(4,6),(6,9),(9,11)]:
        strip=[]
        for k in range(i,j+1):
            z,y,r,_,_=dorsal[k]
            z+=-2 if k==i else 2 if k==j else 0
            u=r*.58
            strip.append([(x,t,z) for x,t in both([(u-4,y+6),(u,y+3),(u,y-6)])])
        solid(strip,[midnight,edge,'#584d80',edge,midnight,ink])
    for s in (-1,1):
        seam([(s*w0,f+4,z) for z,y,r,f,w0 in dorsal[1:-2]],3.4,midnight)
    part('Swept dorsal fin with recessed spine and cut-back tail')

    # Keep the green forehead insert from the first concept. It now seats
    # directly into the violet crest, leaving the fin tip clean.
    spine=[(296,462,32),(286,486,33),(248,532,35),(208,564,36),
           (137,596,40),(92,606,41),(49,611,38),(23,614,32)]
    def runner(section, shades, inset, height):
        bands=[]
        for i in section:
            z,y,r=spine[i]
            r+=inset
            dz,dy=((.75,.61) if i<3 else (.24,1) if i<5 else (0,1))
            profile=both([(r-6,height),(r,height-6),(r,height-28)])
            bands.append([(x,y+dy*t,z+dz*t) for x,t in profile])
        solid(bands,shades)
    runner(range(len(spine)),[ink]*6,5,-4)
    for i,j in [(0,2),(2,4),(4,7)]:
        runner(range(i,j+1),[forest,mint,leaf,mint,forest,forest],0,3)
        z,y,r=spine[j]
        seam([(-r+2,y+2,z),(r-2,y+2,z)],1.7,forest)
    # Power inlet cut into the green runner and stepped violet bridge over the lens.
    front=lambda x,y,d:(x,y,327-.53*(y-402)+d)
    shoe=both([(49,401),(79,418),(58,462),(42,472)])
    bolt(front,shoe,ink,1,65,0)
    bolt(front,A.shrink(shoe,.94),amethyst,8,50,5,edge)
    bolt(front,both([(44,409),(71,423),(62,436)]),'#6c5c90',11,12,2,edge)
    bolt(front,both([(31,448),(31,473)]),forest,13,43,4,leaf)
    bolt(front,both([(24,451),(24,467)]),ink,15,29,2,'#404452')
    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,367-.885*x-.52*(y-431)+d)
        inset=[(71,421),(87,437),(128,478),(146,487),(162,487),(184,470),
               (184,424),(166,441),(154,441),(151,436),(120,435),(117,431),
               (87,429)]
        bolt(f,inset,ink,10,51,2)
        bolt(f,A.shrink(inset,.942),forest,15,39,3,leaf)
        bolt(f,[(88,434),(133,475),(146,480),(161,480),(175,468),
                (151,452),(129,451),(125,446),(111,446),(107,442)],
             leaf,19,29,3,mint)
    part('Segmented green crown channel and peaked brow seals')

    # Each temple carries three actual wells formed between braces. The recessed
    # octagonal catches sit in shadow against the glass return.
    for s in (-1,1):
        f=side(s)
        bolt(f,[(-196,203),(-197,379),(-189,391),(-123,403),(80,409),(111,400),
                (115,186),(79,124),(-80,164)],ink,190,96,0)
        bolt(f,[(45,235),(45,372),(103,408),(117,406),(117,204),(98,204)],
             ink,210,57,0,'#333044')
        bolt(f,[(46,235),(46,370),(58,379),(59,234)],charcoal,220,43,3)
        bolt(f,[(102,207),(102,403),(116,411),(117,201)],
             charcoal,220,39,3,'#3d4254')
        for y,a in [(220,-.48),(275,0),(317,0),(368,.57)]:
            bolt(f,[(49,y),(111,y+a*62),(111,y+a*62+12),(49,y+12)],
                 charcoal,220,31,2,'#414251')
        for y,h in [(252,23),(302,22),(349,26)]:
            bolt(f,[(67,y-h/2+4),(71,y-h/2),(97,y-h/2),(97,y+h/2),
                    (71,y+h/2),(67,y+h/2-4)],'#34364a',214,32,2,'#525972','helm')

        # The turnaround shows blades that taper in plan AND in elevation.
        # Start by the temple locks, then project well beyond the nape. Carry
        # the black split all the way through the clipped point on each side.
        stations=[(55,193,222,378,301,224),(19,175,256,395,303,222),
                  (8,172,262,395,304,225),(-64,163,266,389,310,247),
                  (-136,159,265,382,316,270),(-209,162,261,372,321,293),
                  (-259,187,257,363,325,307),(-324,221,251,350,330,320),
                  (-346,234,248,345,331,324),(-350,237,245,342,331,326)]
        solid([[(s*i,split-8,z),(s*(o-3),split-7,z),(s*(o-3),split+7,z),
                (s*i,split+8,z)] for z,i,o,t,split,b in stations],[ink])
        for k in (1,-1):
            bands=[]
            for z,i,o,t,split,b in stations:
                hi=t if k==1 else b
                mid=split+min(3.1,abs(hi-split)*.28)*k
                r=min(6,abs(hi-mid)*.27,(o-i)*.17)
                bands.append([(s*x,y,z) for x,y in [
                    (i,mid),(o-2,mid),(o,mid+min(r,2)*k),(o-3,hi-r*k),
                    (o-3-r,hi),(i+min(11,(o-i)*.22),hi+r*k),(i,hi-r*k)]])
            solid(bands,[gasket,purple,amethyst if k==1 else purple,
                  edge if k==1 else amethyst,amethyst if k==1 else midnight,purple,ink])
        z,a,o,t,h,b=stations[2]
        seam([(s*(o-3),t-6,z),(s*(o-9),t,z),(s*(a+11),t+6,z)],2.1,purple)
        seam([(s*(o-3),t-6,z),(s*o,h+5,z)],1.8,purple)
        bolt(f,[(-212,210),(-206,333),(30,311),(55,241),(57,138)],ink,199,71,0)
        for a,b in [(-201,-141),(-136,-75),(-70,-1),(4,47)]:
            bolt(f,[(a,173-.32*a),(a,318),(b,301),(b,173-.32*b)],
                 charcoal,204,33,4,'#37364b')
        bolt(f,[(-193,192),(-193,260),(-180,271),(-177,225),(-3,164),
                (2,165),(2,203),(28,195),(28,172),(70,159),(79,114),(-176,183)],
             purple,210,56,5,amethyst)
        bolt(nape,[(s*x,y) for x,y in [(143,219),(163,208),(200,213),(200,302),(184,336),(144,338)]],
             midnight,219,40,4,indigo)
        seam([(s*188,201,-188),(s*194,138,-36),(s*199,106,65)],6,gasket)
    part('Split swept amethyst fins and recessed triple temple locks')

    # Chevron cheek rails project forward and down into a chamfered intake.
    for s in (-1,1):
        f=lambda x,y,d:(s*x,y,357-1.215*x+d)
        rail=[(39,1),(39,107),(80,148),(183,212),(202,214),(202,110),
              (170,89),(169,83),(82,18),(78,12),(53,-9),(44,-9)]
        bolt(f,rail,gasket,1,96,0,midnight)
        bolt(f,A.shrink(rail,.97),indigo,8,80,5,blue)
        bolt(f,[(46,5),(59,14),(59,60),(91,87),(168,141),
                (168,197),(101,150),(80,138),(46,104)],blue,13,41,4,lilac)
        rim=[(55,16),(61,60),(93,92),(169,143),(169,201),(193,212),
             (198,115),(171,96),(170,90),(75,19)]
        bolt(f,rim,ink,16,43,0)
        bolt(f,A.shrink(rim,.95),midnight,20,36,4,indigo)
        for x in (104,118,132,146):
            y=84+(x-96)*.67
            bolt(f,[(x,y-8),(x+9,y-1),(x+9,y+5),(x+6,y+6),(x,y+2)],
                 indigo,21,15,0,blue)
        bridge=[(7,166),(7,196),(38,225),(112,221),(135,186),
                (135,104),(102,92),(60,109),(60,141)]
        bolt(side(s),bridge,midnight,207,90,4,indigo)
        bolt(side(s),[(51,208),(60,213),(114,211),(132,188),
                (132,110),(107,98),(69,115),(69,151),(51,159)],indigo,214,60,3,blue)
    vent=lambda x,y,d:(x,y,307+.07*(y-58)+d)
    lip=both([(38,-8),(48,8),(48,99),(42,109)])
    bolt(vent,lip,ink,0,118,6,'#303344')
    for s in (-1,1):
        bolt(vent,[(s*x,y) for x,y in [(34,6),(45,6),(45,94),(34,94)]],
             '#393c4d',12,49,2,'#555762','helm')
    for y0,y1,c in [(0,28,'#424550'),(38,50,'#545764'),
                    (61,73,'#545764'),(84,101,'#545764')]:
        bolt(vent,both([(33,y0),(42,y0+4),(42,y1-4),(33,y1)]),
             c,14,31,2.8,'#777e90','helm')
    part('Forward plated mandibular rails with recessed chin grille')

    # Crystal is cut on a shallow central spine and two kicked-back side planes,
    # with a second break in slope at eye height. Its reflector lives 10 mm in.
    def joint(y):
        return 28+.08*(y-104)

    def lens(x,y,d=0):
        return (x,y,317+.11*(y-104)-.21*max(0,y-309)
                -.9*max(0,abs(x)-joint(y))+d)

    rim=[(42,104),(100,175),(104,189),(129,216),(131,226),(169,267),
         (171,273),(200,309),(200,337),(195,337),(195,365),(190,365),
         (190,389),(185,389),(185,411),(180,411),(180,434),(154,434),
         (150,430),(119,430),(115,426),(83,423),(78,419),(52,400)]
    for s in (-1,1):
        # Deep teal under-planes wrap from each stepped corner into its lock.
        lower=[(42,104),(100,175),(131,226),(171,273),(200,309)]
        sidewall=[(57,118,278),(133,173,189),(183,198,126),(195,201,112),(210,212,109)]
        rows=[[pt(*lens(s*x,y,-5)),pt(s*(x+10),y,lens(x,y,-21)[2]),pt(s*a,b,c)]
              for (x,y),(a,b,c) in zip(lower,sidewall)]
        shell(rows,'#205a70',lambda p:(-.16*p.x,-.013,-.034),'','helm',False)
        rows=[[pt(*lens(s*x,y,-5)),pt(s*(x+10),y,lens(x,y,-21)[2]),pt(s*a,b,c)] for (x,y),(a,b,c) in zip(
                [(200,309),(200,342),(196,368),(192,394),(183,434)],
                [sidewall[-1],(212,327,111),(212,351,112),(211,376,112),(209,400,113)])]
        shell(rows,'#347e92',lambda p:(-.17*p.x,0,-.047),'','helm',False)
        seam([(s*x,y,z) for x,y,z in sidewall],5,'#122939')
        seam([(s*207,211,110),(s*212,345,111),(s*209,400,112),
              lens(s*180,434,-4)],3,'#5db8c8','helm')
        seam([lens(s*x,y,-12) for x,y in [(180,434),(190,388),(201,334),(201,309)]],9.3,ocean)
        # Close off the upper bevel at the raised corners.
        rows=[[pt(*lens(s*x,y,-6)),pt(s*a,b,c)] for (x,y),(a,b,c) in zip(
                [(52,400),(116,426),(183,434)],
                [(50,416,274),(121,451,212),(181,442,155)])]
        shell(rows,ocean,(0,-.031,0),'','helm',False)
    part('Stepped return edges and deep teal shield mounts')

    def clip(shape, fn):
        points=[]
        for a,b in zip(shape[-1:]+shape[:-1],shape):
            p,q=fn(*a),fn(*b)
            if p*q<0:
                points.append(tuple(x+(y-x)*p/(p-q) for x,y in zip(a,b)))
            if q>=0:
                points.append(b)
        return points

    glass=K.R.material('glass')
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.37
    glass.surface_render_method='BLENDED'
    face=both(rim)
    for j in (1,-1):
        for k in (0,1,-1):
            def cut(outline):
                polygon=clip(outline,lambda x,y:j*(y-309))
                if k:
                    return clip(polygon,lambda x,y:k*x-joint(y))
                return clip(clip(polygon,lambda x,y:joint(y)-x),
                            lambda x,y:joint(y)+x)
            # Black gasket, outer light trap, interference edge and luminous return.
            for scale,c,z,depth in [(1.043,'#185060',-9,17),(1.033,'#559aac',-6,13),
                 (1.019,'#174152',-4,13),(1.0,ice,-2,18),
                 (.971,'#3e8599' if k else '#488fa4',-1,12)]:
                bolt(lens,cut(A.shrink(face,scale)),c,z,depth,0,mat='helm')
            for lo,hi,t1,t2,c in [(-358,-339,.47,.49,'#a8e5ed'),
                  (-293,-288,.45,.46,'#87c9da'),(-234,-203,.44,.46,'#a8e1ec'),
                  (-124,-89,.38,.41,'#b7eeef'),(-52,-46,.41,.41,'#a1d9e5'),
                  (-17,5,.40,.43,'#9cdbe9'),(29,33,.42,.43,'#8dcfe6')]:
                band=cut(A.shrink(face,.956))
                band=clip(band,lambda x,y: x-y*t1-lo)
                band=clip(band,lambda x,y: hi+y*t2-x)
                if len(band)>2:
                    bolt(lens,band,c,.6,9,0,mat='helm')
            coat=cut(A.shrink(face,1.002))
            bolt(lens,coat,'#65c2db' if k else '#7ad7ea',6,8,0,mat='glass')
    for s in (-1,1):
        seam([lens(s*joint(y),y,5) for y in [104,309,400]],1.55,'#acdde8','helm')
        seam([lens(s*x,y,4) for x,y in rim],1.95,frost,'helm')
    for y,x in [(104,42),(400,52)]:
        seam([lens(s*x,y,4) for s in [-1,1]],1.95,frost,'helm')
    part('Six optical facets, recessed reflector and tapering frost streaks')

