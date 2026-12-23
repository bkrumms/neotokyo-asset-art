# Neo Tokyo Metraid Hand Blaster, 1.50 from rear cap to muzzle.
# Sheet: 551 long, 102 deep through the barrel, end view 100 wide.
# The 70 x 252 icon cuts the barrel at a tilt. Keep the barrel straight
# along +y and set the high gold window on its long teal left cheek.
# The three dark machined rings at v=58..88 align to the barrel break.
# Key forms: banded teal bell, gold strip with pips, round keyed seal.
# Thousandths of game units. h = -z is measured above the trigger palm.
# Part              half-width    y rear..front    h lower..upper
# graphite cap            107      -260..-90           144..356
# round access seal       160      -144..-4            180..320
# amber display           159        34..435           185..315
# trigger grip             50      -121..94           -162..154
# barrel bands            159       448..703           97..403
# reconstructed muzzle    110       871..1240         140..360
import json
import math

COVERS = None


def model(K, A, shell, part, w):
    teal, light, deep = '#26696e', '#589599', '#154248'
    enamel, shadow = '#327d82', '#102f36'
    nickel, iron, slate = '#8998a4', '#55616d', '#34414e'
    black, rubber, ink = '#232c37', '#18222b', '#0b161c'
    amber, glint, tawny = '#dcb966', '#ffe29a', '#845d2e'

    def p(y, h, x=0):
        return (x*.001, y*.001, -h*.001)

    def plate(poly, start, end, c, b=6, rim=None, mat='steel'):
        # start/end along x. A negative end mirrors bevels as well as faces.
        f = A.plane((0, 0, 0), (0, 1, 0), (0, 0, -1), (1 if end>start else -1, 0, 0))
        A.panel(f, [(u*.001, v*.001) for u,v in poly], c, '',
                top=abs(end)*.001,
                thick=abs(end-start)*.001, b=b*.001, edge=rim or K.lighten(c, .16), mat=mat)

    def block(poly, half, c, b=6, rim=None, mat='steel'):
        plate(poly, -half, half, c, b, rim, mat)

    def pair(poly, lo, hi, c, b=6, rim=None, mat='steel'):
        for s in (-1, 1):
            plate(poly, s*lo, s*hi, c, b, rim, mat)

    def trim(poly, lo, hi, c, mat='steel'):
        for s in (-1, 1):
            K.extrude([p(y,h) for y,h in poly], (hi-lo)*.0005, c,
                      centre=s*(hi+lo)*.0005, bevel=0, mat=mat)

    def disc(s,y,h,r,a,b,c,edge,n=12):
        K.rod(p(y,h,s*a),p(y,h,s*b),r*.001,r*.001,c,segments=n,bevel=.003,edge=edge)

    def barrel(rows, colors, n=20):
        # The housing, barrel, collars and thermal rings share this section.
        K.solid([[p(y,250+r*math.sin((k+.5)*math.tau/n),r*math.cos((k+.5)*math.tau/n))
                  for k in range(n)] for y,r in rows],colors)

    def turn(rows,n=20,mat='steel'):
        verts = [p(y,250+r*math.sin((i+.5)*math.tau/n),
                   r*math.cos((i+.5)*math.tau/n)) for y,r,c in rows for i in range(n)]
        faces, colors = [], []
        for j,(_,_,c) in enumerate(rows):
            a,b = j*n,(j+1)%len(rows)*n
            for i in range(n):
                k = (i+1)%n
                faces.append([a+i,a+k,b+k,b+i])
                colors.append(c)
        K.R.closed_solid(verts,faces,colors,mat,'none',False)

    # Give the underside a broad machined cutaway for the grip neck. The
    # top edge of the grip rises inside this dovetail from below.
    barrel([(-158,99),(-96,126),(-42,132),(417,132),(454,138),
            (611,139),(730,133),(865,121)], [deep,teal,teal,enamel,light,
            light,enamel,teal,teal,deep,deep,shadow,deep,deep,deep,deep,deep,deep,shadow,deep])
    block([(-122,166),(-83,203),(437,205),(504,121),(396,90),
           (173,90),(110,61),(42,33),(-41,63),(-25,88),(-111,113)],
          76,slate,10,iron)
    block([(-64,132),(121,124),(92,59),(64,21),(30,-118),(-2,-159),
           (-100,-158),(-115,-126),(-49,44),(-59,86)],47,rubber,9,slate,'rubber')
    pair([(-48,113),(83,113),(48,33),(4,-124),(-86,-124),
          (-29,39)],33,54,slate,7,iron)
    block([(-116,-101),(-53,-83),(5,-94),(39,-128),(24,-160),
           (-109,-160),(-133,-134)],58,black,8,iron)
    pair([(-101,-101),(-62,-95),(-36,-119),(-43,-150),(-104,-150),
          (-117,-129)],50,64,iron,5,nickel)
    for s in (-1,1):
        disc(s,-79,-125,17,61,69,black,slate,8)
        disc(s,53,90,27,70,84,black,nickel)
    # Trigger bow leaves a true gap inside the angled guard.
    block([(39,-56),(176,-56),(209,-27),(209,123),(255,123),
           (255,-36),(195,-90),(31,-90)],31,slate,6,iron)
    block([(119,118),(159,114),(149,45),(127,12),(103,7),(122,38)],
          16,black,4,iron)
    obj = part('Undercut breech, raked trigger grip and guard')
    obj['gunPose'] = 'blaster'
    obj['supportPoint'] = json.dumps([.105,.326,-.029])

    # A short grip angled along the +X chine puts the support hand below
    # the instrument panel, in front of the trigger guard.
    plate([(254,185),(411,174),(410,118),(373,104),(279,104),(254,129)],
          31,143,deep,8,enamel)
    plate([(270,121),(383,121),(379,87),(280,87)],67,154,iron,5,nickel)
    K.sweep([p(326+(h-29)*.19,h,105) for h in (-61,-28,29,74,108)],
            [.044,.041,.039,.042,.046],rubber,mat='rubber',segments=10,smooth=False)
    plate([(249,-38),(362,-38),(362,-74),(342,-83),(256,-83),(245,-66)],
          56,154,deep,5,light)
    plate([(257,-62),(342,-62),(353,-50),(363,-75),(341,-91),(253,-91)],
          53,158,black,5,iron)
    part('Left chin grip and ferrules')

    # Conical graphite rear plug. A sunken vertical gold key on the rear
    # face repeats the end elevation and ties into the dark side sockets.
    barrel([(-247,58),(-244,75),(-188,99),(-134,102),(-109,117)], [black,slate,slate,iron,slate,black])
    barrel([(-180,97),(-171,112),(-141,112),(-128,104)], [slate,iron,slate,slate,slate])
    K.bar(p(-247,250),(.036,.008,.053),ink,edge=iron,bevel=.004)
    K.bar(p(-255,250),(.019,.005,.047),amber,edge=glint,bevel=.004)
    pair([(-151,282),(-63,379),(399,379),(424,355),(424,141),
          (-88,141),(-150,208)],51,123,teal,13,light)
    pair([(-117,168),(241,168),(280,135),(428,135),(428,111),
          (269,111),(232,132),(-85,132)],65,124,deep,6,enamel)
    for s in (-1,1):
        disc(s,-64,250,72,115,137,black,iron,16)
        disc(s,-64,250,61,134,151,iron,nickel,16)
        plate([(-120,263),(-92,263),(-77,240),(-51,240),(-35,263),
               (-9,263),(-10,246),(-29,245),(-43,224),(-85,224),(-100,245),(-118,245)],
              s*146,s*156,black,3,slate)
    part('Graphite rear cap and keyed round service plugs')

    # Long gold capsule on the +X face. On the access side the sheet has
    # a much shorter telltale behind the sliding black hatch.
    pair([(27,292),(52,319),(429,319),(446,299),(446,196),
          (425,180),(45,180),(27,202)],108,138,black,8,slate)
    pair([(40,287),(58,307),(415,307),(432,289),(432,210),
          (415,193),(57,193),(40,210)],130,146,slate,6,iron)
    plate([(56,285),(56,215),(416,215),(416,285)],140,150,ink,4,iron)
    for a,b in [(72,98),(116,142),(160,400)]:
        plate([(a,275),(b,275),(b,225),(a,225)],145,158,amber,4,glint,'gold')
    plate([(171,271),(390,271),(384,264),(179,264)],155,160,glint,1,glint,'gold')
    plate([(65,210),(186,210),(202,226),(202,286),(65,286)],
          -142,-153,black,4,iron)
    plate([(88,267),(151,267),(151,237),(88,237)],-149,-159,amber,3,glint,'gold')
    plate([(227,205),(405,205),(419,217),(419,290),(227,290)],
          -140,-154,iron,5,nickel)
    disc(-1,380,246,21,151,161,black,nickel,10)
    part('Gold charge gauge and access hatch')

    # Three machined band faces separated by deeply coloured enamel.
    # Lathe the bevels as part of the collar so no coplanar edges meet.
    barrel([(412,133),(434,145),(670,145),(705,149),
            (808,149),(832,143),(860,128)],[teal,enamel,enamel,teal,teal])
    for y in [446,534,622]:
        turn([(y-6,141,black),(y,155,slate),(y+5,159,nickel),
              (y+10,159,iron),(y+39,159,slate),(y+45,155,black),
              (y+52,141,shadow)])
    # Wrap the tops of the three bands with one raised dorsal protector.
    block([(230,357),(255,402),(670,402),(703,439),(334,439),
           (306,421),(228,421),(212,394)],52,black,7,iron)
    block([(319,389),(736,389),(792,403),(751,443),
           (337,443),(320,429)],59,teal,7,light)
    K.bar(p(540,440),(.028,.158,.009),deep,edge=light,bevel=.005)
    K.bar(p(555,448),(.011,.118,.005),shadow,edge=teal,bevel=.003)
    block([(280,154),(458,155),(827,128),(770,78),(510,78),
           (462,45),(397,45),(397,94),(275,96)],71,teal,9,enamel)
    pair([(453,109),(788,109),(758,84),(509,84),(461,52),
          (417,52),(417,74)],61,82,deep,5,teal)
    pair([(415,66),(448,66),(480,89),(443,89),(415,82)],77,87,amber,3,glint,'gold')
    part('Three barrel bands and paired teal ribs')

    # Continue past the clipped taper with a stepped muzzle. Coolant
    # fins and an underslung amber latch align to the faces of the taper.
    barrel([(815,129),(837,141),(877,137),(887,128),(900,121),
            (1138,105)], [teal,teal,enamel,enamel,enamel,teal,teal,teal,teal,teal,
                            deep,deep,deep,deep,deep,deep,deep,deep,deep,deep])
    barrel([(875,131),(881,133),(904,125),(905,117)], [shadow])
    barrel([(904,118),(912,126),(949,124),(956,116)], [teal,enamel,teal,teal,teal])
    for k in range(4):
        a = (.25+.5*k)*math.pi
        def facet(y,r,b):
            return p(y,250+r*math.sin(a)+b*math.cos(a),r*math.cos(a)-b*math.sin(a))
        rows = [(937,102,15),(963,102,28),(1088,94,25),(1123,91,9)]
        K.solid([[facet(y,r+dr,u*b) for dr,u in
                  [(0,-1),(0,1),(17,1),(24,.65),(24,-.65),(17,-1)]]
                 for y,r,b in rows], [shadow,deep,teal,enamel,teal,deep])
    block([(844,145),(1068,164),(1014,127),(914,116),(848,123)],
          41,slate,6,iron)
    block([(883,139),(987,139),(967,117),(906,117)],
          46,amber,4,glint,'gold')
    # Closed lathe cross sections around the hollow bore. Leave a shadowed
    # annular step between the brass inner lens and the outer graphite rim.
    turn([(1108,103,deep),(1120,114,teal),(1179,114,enamel),
          (1192,107,shadow),(1192,61,ink),(1108,61,deep)])
    turn([(1175,90,black),(1196,98,iron),(1217,98,slate),
          (1233,93,nickel),(1240,85,iron),(1240,70,slate),(1228,61,ink),
          (1175,61,black)])
    turn([(1199,64,amber),(1199,57,amber),(1216,57,glint),
          (1216,64,tawny)],mat='gold')
    K.rod(p(1132,250),p(1146,250),.063,.063,ink,mat='rubber',segments=16)
    K.rod(p(1144,250),p(1155,250),.032,.026,amber,mat='gold',segments=12)
    part('Tapered barrel and recessed gold emitter')
