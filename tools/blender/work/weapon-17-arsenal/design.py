# Golden Sock - the original is a floppy ochre fabric sock with a folded,
# ribbed cuff and broad and rounded toe. The sheet's curved silhouette and
# inset seam placement are useful but its armor-like material contradicts
# the source. Retain only the curved volume and seam layout.
# Original 125px high, 72px max width; toe width ~40 at v113; shaft ~20
# at v64; folded cuff ~41 at v24. Palm source (19.5,27.5).
# Orient the broad striking toe toward +Y. Y range -.19.. .70, grip at 0.
# Shaft half-width .06 and depth .04, folded cuff .095/.055, toe .10/.066.
import math

COVERS = None

def model(K, A, shell, part, w):
    ochre='#b59a5a'
    gold='#dac087'
    light='#dcd1a1'
    shadow='#96773e'
    lining='#8c703b'
    # Centerline runs from the rounded toe around the soft leg and the
    # folded-over cuff. Local cross sections are perpendicular to the cloth
    # path, and each follows a different wrinkle phase.
    stations=[
        ((0,.686,-.133),.023,.020,.05),
        ((0,.671,-.124),.047,.042,.1),
        ((0,.646,-.109),.082,.060,.4),
        ((0,.610,-.088),.102,.075,.5),
        ((0,.573,-.051),.100,.073,.8),
        ((0,.533,-.015),.092,.068,1.2),
        ((0,.478,.024),.072,.052,1.7),
        ((0,.418,.045),.069,.049,1.9),
        ((0,.370,.029),.060,.045,2.3),
        ((0,.323,.033),.055,.043,2.7),
        ((0,.291,.027),.060,.046,3.1),
        ((0,.258,.037),.052,.041,3.6),
        ((0,.222,.033),.058,.043,4.0),
        ((0,.193,.021),.052,.039,4.5),
        ((0,.159,.026),.055,.040,5.0),
        ((0,.125,.015),.050,.038,5.2),
        ((0,.092,.020),.046,.038,5.5),
        ((0,.060,.010),.044,.037,5.7),
        ((0,.025,.003),.042,.037,5.9),
        ((0,-.018,-.003),.040,.036,6.2),
        ((0,-.059,-.035),.039,.037,6.5),
        ((.002,-.101,-.074),.044,.043,6.9),
        ((.004,-.130,-.119),.052,.048,7.1),
        ((.006,-.129,-.165),.060,.052,7.4),
        ((.008,-.106,-.207),.071,.056,7.6),
        ((.010,-.071,-.238),.075,.059,7.8),
        ((.009,-.036,-.252),.078,.055,8.0),
        ((.006,.002,-.251),.079,.053,8.1),
        ((.004,.043,-.243),.075,.047,8.3),
        ((.003,.074,-.230),.070,.045,8.5),
        ((.002,.089,-.226),.069,.044,8.7)
    ]
    def section(i,scale=1,shift=0):
        (x,y,z),w,d,phase=stations[i]
        a=stations[max(0,i-1)][0]
        b=stations[min(len(stations)-1,i+1)][0]
        dy,dz=b[1]-a[1],b[2]-a[2]
        mag=math.hypot(dy,dz)
        ty,tz=dy/mag,dz/mag
        points=[]
        for k in range(28):
            angle=k*math.tau/28
            wr=1+.07*math.cos(3*angle+phase)+.035*math.sin(7*angle-phase*1.7)
            # Compression wrinkles are deepest in the narrow, twisted leg.
            if 8<=i<=18:
                wr+=.07*math.sin(2*angle+phase+i*.68)
            a=math.cos(angle)*d*scale*wr
            q=math.sin(angle)*w*scale*wr
            points.append((x+a,y-tz*q+ty*shift,z+ty*q+tz*shift))
        return points
    rings=[section(i) for i in range(len(stations))]
    # Hem lip rolls into a real short lining with a closed deep center.
    rings.extend([section(len(stations)-1,.96,.006),section(len(stations)-1,.79,.006),
                  section(len(stations)-1,.74,-.013),section(len(stations)-1,.60,-.055)])
    colors=['#c3a66a','#c6aa6f','#c5a96f','#c7aa73','#c0a268','#c4a76c','#c8af74']*4
    K.solid(rings,colors,mat='cloth',smooth=True)
    part('Continuous folded fabric sock with rounded toe and hollow cuff opening')

    # Knit ribbing wraps the cuff's actual loft. Raised edges remain attached
    # to the fabric, with varying thickness and warm ochre shadows.
    for i in (24,25,26,27,28,29,30):
        ring=section(i)
        K.sweep(ring+[ring[0]],.0029 if i<30 else .0045,
                '#c3a96c' if i%2 else '#b69854',mat='cloth',segments=6)
    # Stitched toe seam wraps all the way around the toe box.
    seam=section(4)
    K.sweep(seam+[seam[0]],.0025,'#a98c4f',mat='cloth',segments=6)
    # Short shallow fold seams spiral around the squeezed leg and drape.
    for s in (-1,1):
        for indices,k0,k1 in [((8,9,10,11),2,11),((10,11,12,13),7,14),((13,14,15,16),4,12),((6,7,8),10,18)]:
            points=[]
            for n,i in enumerate(indices):
                k=int(k0+(k1-k0)*n/(len(indices)-1))
                point=section(i)[k if s>0 else (14-k)%28]
                points.append(point)
            K.sweep(points,.0026,shadow,mat='cloth',segments=6)
    part('Rolled knit cuff bands, irregular fabric folds and toe stitching')

