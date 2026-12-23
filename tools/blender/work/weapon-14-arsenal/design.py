# Plasma Rifle (weapon/14), target 1.33 m.
# Source 70 x 161, original hand center (26.53,140.07). Sheet broad
# elevation agrees, except the heel-on view folds the main trigger guard.
# Section register (v, u range, depth half): 0-21: 20..67,9;
# 22-61: 19..69,13; 62-83: 25..60,11; 83-112: 29..58,10;
# 113-141: 0..68,10; 142-160: 39..61,7.
# The narrow top view shows twin square barrel bores and full-width shield.
# Rear is a closed stepped tail with steel tang. Materials gray-lilac
# machined housing, dark violet, maroon charges, brass conduit and yellow core.
# Signature triple maroon caps, blue-violet bright yellow power window,
# and angled silver brace around the ribbed magazine.
import math

COVERS = None


def model(K,A,shell,part,w):
    w.s = 1.33 / w.art.h
    steel='#696875'
    bright='#9c9bab'
    dark='#34353f'
    darksteel='#494955'
    burg='#813849'
    wine='#592a38'
    rededge='#a75060'
    indigo='#30315e'
    indigo_light='#4c4d84'
    gold='#ae7940'
    stock='#39535d'
    black='#252b31'

    def p(u,v,x=0): return w.at(u,v,x)
    def d(px): return w.d(px)
    def rod(a,b,ra,rb,col,n=10,mat='steel'):
        K.rod(p(*a),p(*b),d(ra),d(rb),col,mat=mat,segments=n,bevel=.0018)
    def pipe(points,radii,col,mat='steel',n=8):
        rr=[d(r) for r in radii] if isinstance(radii,list) else d(radii)
        K.sweep([p(*q) for q in points],rr,col,mat=mat,segments=n)
    def section(rows,col,n=8,power=.65):
        rings=[]
        for v,u,ru,rx in rows:
            rings.append([p(u+ru*math.copysign(abs(math.cos(i*math.tau/n+.3927))**power,math.cos(i*math.tau/n+.3927)),v,
                        rx*math.copysign(abs(math.sin(i*math.tau/n+.3927))**power,math.sin(i*math.tau/n+.3927)))
                        for i in range(n)])
        K.solid(rings,[col],mat='steel')

    # Twin machined structural channels, with stepped planes visible in
    # the end elevation. Bore wall segments leave genuine central apertures.
    section([(0.8,29,7.7,7.2),(3,29,9.2,8.6),(57,29,9.5,9),
             (65,30,8.8,8.4)],darksteel)
    section([(1.0,53,7.7,8.0),(3.8,53,9.3,9.3),(58,53,9.4,9.4),
             (72,50,10,8.7),(83,48,8.7,7.8)],steel)
    w.plate([(36,5),(46,8),(50,21),(48,58),(44,70),(36,75),(31,66),(34,49)],
            16,dark,bevel=.23,rim=steel)
    for u in (29,53):
        # Recessed bore floors and raised beveled aperture rim.
        w.rect(u-4.6,0.3,u+4.6,1.5,9,black,mat='rubber',bevel=.001)
        for q in (-1,1):
            w.rect(u+q*5.8-1.1,0.2,u+q*5.8+1.1,3.5,13.0,bright,
                   bevel=.002)
            w.rect(u-5.7,0.2,u+5.7,3.6,2,steel,x=q*5.8,bevel=.002)
    for side in (-1,1):
        w.plate([(47,4),(58,4),(60,8),(60,18),(57,21),(47,21)],
                2.9,steel,x=side*8.9,bevel=.3,rim=bright)
        w.rect(49,7,51,18,1.0,bright,x=side*10.4,bevel=.0015)
        w.plate([(62,9),(65,11),(66,18),(63,20),(60,17)],
                5.5,dark,x=side*3.4,bevel=.3)
        w.rect(39,9,42,59,1.4,'#666675',x=side*8.2,bevel=.0015)
    part('Twin closed rails and recessed square muzzle sockets')

    # Three flared charge blocks, each with angular trim on the visible
    # faces and a matching feed loop wrapping the spine.
    for v in (7.5,26.5,46):
        section([(v,28.5,8.7,9),(v+1.6,28.5,10,10.5),
                 (v+11.5,28.5,10,10.5),(v+14,28.5,8.6,9.2)],wine)
        for side in (-1,1):
            w.plate([(20,v+1.5),(36,v+1.5),(38,v+4),(37,v+12),
                     (33.5,v+11),(30,v+9.9),(26.5,v+11),(21,v+12),(19.5,v+10)],
                    2.8,burg,x=side*9.3,bevel=.28,rim=rededge)
            w.plate([(22,v+3),(34,v+3),(35,v+5),(35,v+8),
                     (28.7,v+7.7),(24,v+9.5),(22,v+9)],
                    1.1,'#944452',x=side*10.7,bevel=.21)
        pipe([(24,v+8,0),(20,v+10,0),(18.5,v+13,0),
              (19.4,v+18,0),(22,v+20,0),(25,v+20,0)],1.25,gold)
    part('Triple maroon charge latches and gold feed hoops')

    # The bright rectangular cell sits in a thick sculpted dark violet
    # block, with the window mirrored in its two broad faces.
    section([(20,58,8.3,10.7),(24,58,10.8,12.7),(27,58,11,13.2),
             (56,58,11,13.2),(60,58,10.4,12.4),(63,58,7.8,9.1)],
            indigo)
    for side in (-1,1):
        w.plate([(51,24),(65,24),(67,27),(67,56),(65,59),(51,59),
                 (48.5,56),(48.5,27)],3.3,indigo_light,x=side*12.4,
                bevel=.3,rim='#73739a')
        w.plate([(55,26),(63,26),(64,27),(64,56),(63,57),(55,57),
                 (54,56),(54,27)],1.9,'#22283f',x=side*14,bevel=.25)
        w.plate([(56,27),(62,27),(63,28),(63,55),(62,56),(56,56),
                 (55,55),(55,28)],1.35,'#e3df59',x=side*15,bevel=.2,
                rim='#f9ed84',mat='glow_yellow')
        pipe([(36,5.5,side*8.2),(47,6,side*9.3),(50,9,side*10),
              (47,13,side*10.6),(47,17,side*10.8),(51,23,side*11.1)],
             [1.4,1.4,1.5,1.3,1.3,1.35],gold)
        rod((46,11,side*10.6),(47,13,side*10.7),1.7,1.7,'#d3a85c')
    part('Dark violet energy shield, yellow cell and brass feed')

    # Slanted forged brace follows the image's stepped shoulder and is a
    # true structural return to the heel assembly, with ruby ribbed insert.
    w.plate([(25,59),(42,56),(49,61),(59,73),(59,77),(54,84),(54,112),
             (48,119),(42,112),(43,78),(25,78),(22,72)],
            19,steel,bevel=.3,rim=bright)
    for side in (-1,1):
        w.plate([(26,60),(40,59),(45,63),(54,75),(51,81),(51,110),(47,114),
                 (45,112),(45,77),(24,75),(24,67)],2.3,'#777684',
                x=side*10.1,bevel=.24,rim=bright)
        for off in (0,7,14):
            w.plate([(26+off,62),(29+off,61),(34+off,66),
                     (29+off,71),(26+off,70),(30+off,66)],
                    1.0,'#a2a0b0',x=side*11.3,bevel=.18)
        w.plate([(46,83),(49,81),(49,96),(46,99)],
                .9,bright,x=side*11.3,bevel=.18)
        rod((54,83,side*7.8),(54,108,side*7.8),1.25,1.25,gold)
    section([(70,34.5,6.5,7),(73,34.5,7.7,8.2),(96,34.5,7.7,8.4),
             (103,34.5,6.8,7.7),(109,38,4.6,6.4)],wine)
    for side in (-1,1):
        w.plate([(29,73),(39,73),(42,76),(42,98),(40,103),(35,106),
                 (29,102),(27,98),(27,76)],2.8,burg,
                x=side*7.9,bevel=.25,rim=rededge)
        for v in (77,81.5,86,90.5,95,99):
            w.rect(31,v,39,v+1.55,1.4,wine,x=side*9.4,bevel=.001)
    part('Forged angled brace and ribbed ruby magazine')

    # Heavy heel catch, fluted battery blocks, steel tail tang. Cross
    # sections narrow to the rear bevel and form a complete end closure.
    section([(109,50,7.5,7.4),(112,50,10,9.3),(135,50,10,9.2),
             (140,50,8.2,8)],darksteel)
    for side in (-1,1):
        w.plate([(46,113),(56,111),(62,116),(63,135),(59,139),(48,138),
                 (43,134),(43,117)],4.8,steel,x=side*8.4,bevel=.32,rim=bright)
        for v in (116,124,132):
            w.plate([(42,v),(46,v),(46,v+5.2),(42,v+5),(41,v+3)],2.7,
                    burg,x=side*9.7,bevel=.27,rim=rededge)
            w.plate([(62,v),(65,v),(67,v+2),(67,v+5),(62,v+5)],3.1,
                    burg,x=side*6.8,bevel=.27,rim=rededge)
    section([(138,50,7,6.7),(143,50,8.3,7.5),(151,48,7,6.7),
             (157,44.5,5.8,6.1),(160.5,47,6.3,5.6)],steel)
    w.plate([(41,153),(47,154),(52,160),(41,160.5),(38,158)],
            14,darksteel,bevel=.27,rim=steel)
    for side in (-1,1):
        w.plate([(44,140),(52,140),(53,143),(44,150),(41,149),
                 (46,145)],1.35,bright,x=side*7.3,bevel=.18)
    part('Armored heel latch and beveled rear steel tang')

    # Contoured pistol saddle in the original hand position. The upper
    # handle is rooted into the frame, with clear open space inside the loop.
    pipe([(39,108,0),(33,110,0),(28,115,0),(31,120,0),(33,132,0)],
         [4.8,5,4,3,3.1],darksteel,n=10)
    w.plate([(31,114),(39,115),(40,125),(36,133),(27,141),(18,149),
             (7,154),(3,150),(3,136),(9,131),(17,132),(26,130),
             (31,125)],14.5,stock,bevel=.33,rim='#66808a')
    w.plate([(3,130),(9,131),(13,134),(13,149),(9,155),(3,157),
             (0.7,153),(0.7,137)],15.0,black,bevel=.36,rim='#566569')
    for side in (-1,1):
        w.plate([(12,134),(20,135),(27,131),(34,124),(36,124),(35,131),
                 (27,140),(17,148),(13,146)],2.7,'#4a6b75',x=side*7.4,
                bevel=.3,rim='#85a3a9')
        w.plate([(21,135),(26,133),(29,135),(26,139),(22,140),(20,138)],
                1.7,'#263b46',x=side*9,bevel=.24)
    pipe([(14,140,0),(19,140.8,0),(26.5,140.1,0),(33,134,0)],
         [5,5.8,5.7,4.0],black,mat='rubber',n=10)
    part('Open contoured blue stock, palm saddle and heel pad')
