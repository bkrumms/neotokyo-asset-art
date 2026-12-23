# Obsidian Breather. Front skirt 320/329, profile 442/329, eyes 57/329 each.
# y | half width, front, rear: 570 | 89,103,-140 ; 377 | 196,226,-218
# 305 | 213,238,-245 ; 90 | 269,289,-315 ; -22 | 302,236,-350.
# Segmented obsidian hood with wide bell skirt closing across the nape.
# Recessed ember glass under a turned brow. Short intake between planar cheeks.

import math

COVERS = 'head'


def model(K, A, shell, part, w):
    # Section coordinates in thousandths of one game unit, neck pivot at zero.
    def xyz(x,y,z):
        return x*.001,y*.001,z*.001

    def plate(frame, outline, color, top, depth, bevel=4, mat='armor', edge=None):
        A.panel(lambda a,b,d: xyz(*frame(a,b,d*1000)), outline, color, '',
                top*.001, depth*.001, bevel*.001, mat, edge)

    def front(x,y,d):
        return x,y,d

    def back(x,y,d):
        return x,y,-d

    def side(s):
        return lambda z,y,d: (s*d,y,z)

    def solid(rows, colors, mat='armor', smooth=False):
        K.solid([[xyz(*p) for p in row] for row in rows],
                [colors] if isinstance(colors,str) else colors, '', mat, smooth)

    def pin(a,b,r1,r2,color,mat='steel',n=12):
        K.rod(xyz(*a),xyz(*b),r1*.001,r2*.001,color,'',mat,segments=n,bevel=.002)

    def line(points,r,color,mat='steel'):
        K.sweep([xyz(*p) for p in points],r*.001,color,'',mat,segments=6)

    def mirror(half):
        return [(-x,y) for x,y in reversed(half)]+half

    def ring(y,half):
        return [(x,y,z) for x,z in mirror(half)]

    wine='#39293d'
    black='#130f1b'
    dark='#251c2c'
    lip='#503951'
    edge='#5e4965'
    iron='#45505d'
    # Crown and continuous duct spine coupled at every station.
    crown=[(255,193,192,211),(312,198,196,217),(392,192,188,209),(460,179,174,203),
           (508,158,152,182),(556,116,110,148),(583,62,55,93),(589,21,14,50)]
    def cap(y,x,z,b):
        return [(x*math.sin(a*math.pi/12),y,(z+b)*.5*math.cos(a*math.pi/12)+(z-b)*.5)
                for a in range(24)]
    solid([cap(*p) for p in crown],dark,'helm',True)
    path=[(363,214),(393,201),(464,185),(516,161),(565,115),(591,57),(598,12),
          (598,-50),(593,-92),(567,-154),(515,-189),(463,-212),(390,-217),(258,-216)]
    solid([[ (x,y+(d if y>=565 else 0),z+(d if z>0 else -d))
            for x,d in [(-30,-21),(-30,2),(-24,8),(24,8),(30,2),(30,-21)]]
               for y,z in path],[black,dark,wine,dark,black,black])
    part('Seamed high crown')
    # Skirt is hollow underneath. Brow and skirt share a turned inner lip.
    contour=[(0,403,211,0,345,277),(34,403,210,35,348,274),
        (79,404,194,83,357,260),(119,396,174,124,354,237),
        (144,380,153,160,315,202),(162,365,132,198,257,160),
        (182,351,98,234,161,134),(198,342,51,258,49,104),
        (202,336,-7,295,-12,5),(189,332,-95,304,-23,-111),
        (151,323,-168,262,-24,-227),(88,318,-211,169,-23,-321),
        (0,316,-228,0,-21,-351)]
    def track(t,inset=0):
        out=[]
        for x,y,z,u,v,b in contour:
            a=x+(u-x)*t
            c=z+(b-z)*t
            out.append((a*(1+inset/260),y+t*(v-y),c*(1+inset/274)))
        return [(-x,y,z) for x,y,z in out[-2:0:-1]]+out
    for k,c in enumerate([black,dark,black]):
        a,b=[(0,.067),(.062,.976),(.967,1)][k]
        def section(t):
            pts=track(t,4 if k==1 else 0)
            return [xyz(*p) for p in pts+[pts[0]]]
        shell([section(a),section((a+b)*.5),section(b)],c,
              lambda p:(-p.x*.108,0,-p.z*.112),'','helm',True)
    for t,r,c,m in [(1,6,black,'rubber'),(.94,2.4,'#453449','helm')]:
        rim=track(t)
        line(rim[-1:]+rim,r,c,m)
    part('Bell skirt and stepped brow return')
    # Inner mask extends behind the open temples to the neck.
    solid([ring(y,points) for y,points in [
        (23,[(55,219),(109,149),(157,45),(145,-99),(70,-148)]),
        (148,[(67,211),(148,157),(189,63),(171,-120),(72,-194)]),
        (297,[(60,193),(170,152),(195,65),(167,-119),(76,-193)]),
        (372,[(54,188),(139,157),(175,68),(158,-116),(73,-184)])]],black,'rubber')
    for s in (-1,1):
        eye=lambda x,y,d:(s*x,y,224-.24*x+d)
        lens=[(21,279),(42,257),(114,261),(151,289),(146,319),(109,354),(48,355),(21,339)]
        plate(eye,A.shrink(lens,1.24),wine,16,81,9)
        plate(eye,A.shrink(lens,1.11),black,24,54,8,'rubber')
        plate(eye,A.shrink(lens,.90),'#460911',28,31,9,'glass','#290713')
        plate(eye,A.shrink(lens,.71),'#90100c',31,22,7,'glass','#610706')
        plate(eye,A.rect(73,300,31,6),'#ff5422',33,9,1.5,'glow_red')
        plate(eye,A.rect(77,311,15,3),'#ff6b34',33,9,1,'glow_red')
        frame=[(6,339),(63,350),(117,348),(171,304),(177,317),(123,372),(67,372),(6,356)]
        plate(eye,frame,'#221e2b',33,51,5,'steel','#383444')
    part('Deep ember eye wells')
    # Sloped nose with a narrow center facet running into the mouth surround.
    solid([ring(y,p) for y,p in [
        (194,[(19,269),(34,260),(30,204)]),(219,[(15,269),(29,253),(28,205)]),
        (259,[(8,256),(17,247),(21,211)]),(344,[(9,252),(18,241),(24,206)]),
        (359,[(10,249),(21,239),(25,204)])]], [dark,lip,wine,lip,dark,black])
    for s in (-1,1):
        # The cheekbone folds inward to the grille. Bring the broad planes
        # out under the eyes and cut back the two lateral hollow faces.
        cheek=lambda x,y,d:(s*x,y,251-.34*x+d)
        poly=[(21,222),(36,250),(115,253),(154,276),(174,239),(147,109),(111,85)]
        plate(cheek,poly,black,8,69,6)
        plate(cheek,A.shrink(poly,.94),wine,15,47,6,'armor','#4d4056')
        plate(cheek,[(43,231),(122,236),(118,128)],black,18,31,4)
        plate(cheek,[(55,222),(116,228),(114,145)],'#2e2235',21,29,3)
        plate(cheek,[(129,235),(158,255),(157,189),(131,130)],'#35273c',18,38,4)
        solid([[(s*x,y,z) for x,y,z in pts] for pts in [
            [(162,178,69),(177,150,68),(155,66,68),(126,70,65)],
            [(166,138,156),(173,104,157),(140,48,153),(98,46,139)],
            [(145,98,212),(154,70,208),(114,36,205),(72,41,205)],
            [(99,68,257),(111,46,254),(91,27,246),(65,42,238)]]],
            ['#403148',wine,dark,black])
        rail=lambda x,y,d:(s*x,y,279-.31*x+d)
        plate(rail,[(23,200),(39,219),(132,117),(115,67),(101,59)],
              dark,8,79,6,'armor','#45364b')
        plate(rail,[(34,197),(40,204),(116,116),(106,92)],wine,12,31,3)
        # A dark return links each lower edge to the mask underneath.
        line([(s*161,111,137),(s*141,76,203),(s*103,51,249)],5,black,'rubber')
    part('Nasal bridge, folded cheek recesses and cut-back jaw rails')

    # Breather fits between the cheek rails. The lower edge is only a few
    # millimetres ahead of the brow, and the chin turns back underneath.
    f=lambda x,y,d:(x,y,275-.081*y+d)
    outer=mirror([(90,40),(109,56),(109,69),(29,203),(16,211)])
    plate(f,outer,black,1,103,6)
    plate(f,A.shrink(outer,.969),wine,9,36,5,'armor','#514058')
    opening=mirror([(83,60),(90,72),(17,182),(10,184)])
    plate(f,opening,black,11,35,5,'rubber','#161321')
    for x in range(-60,61,12):
        y=166-abs(x)*1.44
        plate(f,[(x-1.6,69),(x+1.6,69),(x+1.6,y),(x-1.6,y)],'#302c3c',12.5,8,0)
    for i in range(5):
        y=74+20*i
        width=78-i*13.4
        plate(f,mirror([(width,y-5),(width-6,y+5)]),'#343744',15,12,2,'steel','#627180')
    for s in (-1,1):
        # Flush end caps finish the two side struts at the mouth corners.
        pin((s*103,58,246),(s*103,58,284),14,14,black,'armor')
        pin((s*103,58,280),(s*103,58,288),10,10,iron)
        pin((s*103,58,286),(s*103,58,289),5,5,dark)
    solid([ring(y,p) for y,p in [(-20,[(41,212),(54,188),(40,110)]),
          (-8,[(45,236),(71,212),(52,106)]),(33,[(80,270),(106,244),(83,105)]),
          (60,[(86,265),(115,232),(108,108)])]],[dark,wine,dark,black,black,wine])
    chin=lambda x,y,d:(x,y,247+.81*y+d)
    plate(chin,mirror([(39,-6),(70,31),(67,37)]),black,0,21,3)
    for x in range(-30,31,10):
        plate(chin,[(x-2,1),(x+2,1),(x+2,27),(x-2,27)],'#373444',2,9,0)
    part('Recessed triangle grille, corner fasteners and short under-chin vent')

