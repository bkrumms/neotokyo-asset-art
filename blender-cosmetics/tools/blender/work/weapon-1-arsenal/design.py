# Pea Shooter. Upright sheet broadside left, palm in curved teal grip (184,543).
# Matching stations: v30, u300..324, half-depth 11; v200, u285..339,
# half-depth 28; v280, u247..369, half-depth 51; v460, u265..369,
# half-depth 36; v525, u45..369, grip half-depth 29, receiver 29;
# v650, u296..375, half-depth 38. The narrow view shows a faceted chamber.
# Silver barrel and bell, four red spine buttons, curved dark teal grip.
# A capped steel counterweight closes the rear of the receiver.
import math

COVERS = None

def model(K, A, shell, part, w):
    s = .74 / 672
    dark = '#273338'
    steel = '#9ca9b9'
    edge = '#d6dce1'
    gun = '#53616b'
    teal = '#416c77'
    def p(u,v,x=0):
        return (x*s,(543-v)*s,(184-u)*s)
    def body(pts,d,c,b=4,mat='steel',rim=None):
        A.panel(p,pts,c,'',d,2*d,b*s,mat,rim)
    def plates(pts,x,d,c,b=2,mat='steel',rim=None):
        for side in (-1,1):
            A.panel(lambda u,v,t:p(u,v,side*t),pts,c,'',x,d,b*s,mat,rim)
    def rod(v0,v1,r0,r1,c,u=311,n=16,mat='steel'):
        K.rod(p(u,v0),p(u,v1),r0*s,r1*s,c,segments=n,bevel=.0012,mat=mat)
    def chamber(rows,colors):
        rings=[]
        for v,r,rx in rows:
            rings.append([p(311+r*math.cos(i*math.tau/12),v,rx*math.sin(i*math.tau/12))
                          for i in range(12)])
        K.solid(rings,colors,mat='steel')

    # Machined long needle and broad receiver shoulder.
    rod(9,29,2,6,steel,n=12)
    rod(22,41,7,11,gun)
    rod(30,201,11,12,steel)
    rod(30,37,12,12,edge)
    rod(47,51,12.3,12.3,gun)
    chamber([(193,13,13),(202,23,23),(219,37,35),
             (243,51,47),(258,57,51),(262,56,51)],
            [steel,edge,steel,'#7f8996',steel,'#bcc6d1'])
    rod(256,268,55,55,dark,n=12)
    chamber([(264,55,48),(270,61,52),(342,61,52),(352,57,49)],
            [steel,'#b8c2ce',steel,'#7f8796'])
    for side in (-1,1):
        A.panel(lambda u,v,t:p(u,v,side*t),[(258,279),(272,270),(278,340),(258,342)],
                gun,'',47,7,2*s)
    part('Long needle, bell shoulder and faceted silver chamber')

    # Continuous rear silver spine and black cast bracket.
    body([(315,343),(363,342),(367,574),(349,604),(324,595),(317,565)],31,steel,4,rim=edge)
    body([(321,571),(353,568),(368,587),(366,632),(344,664),(310,665),
          (294,652),(286,629),(305,603)],31,dark,4,rim=gun)
    chamber([(596,24,25),(607,31,32),(657,31,33),(671,22,23),(679,8,10)],
            [gun,steel,'#bac3cf',gun])
    plates([(327,610),(343,607),(356,620),(355,655),(343,670),(330,657)],
           34,11,steel,rim=edge)
    body([(308,339),(318,352),(318,527),(280,533),(265,520),(263,423),
          (241,406),(217,405),(218,389),(244,364),(273,355)],
         31,dark,4,rim=gun)
    plates([(217,396),(238,379),(263,362),(299,351),(307,355),(285,369),
            (264,388),(263,420),(253,428),(239,411),(217,406)],
           36,11,steel,3,rim=edge)
    plates([(271,418),(278,398),(306,377),(310,434),(292,458),(271,437)],
           33,6,'#35434b',3,rim=gun)
    plates([(317,472),(329,483),(283,530),(269,514)],36,10,gun,2,rim=steel)
    part('Silver rear spine, shaped undercut casting and capped heel')

    # Red lozenges wrap over the narrow edge in machined sockets.
    for v in (365,401,437,473):
        body([(331,v-13),(359,v-13),(368,v-6),(368,v+7),(358,v+14),
              (331,v+14),(325,v+5),(325,v-5)],34,'#3a272b',2)
        plates([(334,v-10),(357,v-10),(364,v-4),(364,v+6),(357,v+11),
                (334,v+11),(330,v+5),(330,v-5)],39,9,'#99434f',2,rim='#c4777f')
        K.bar(p(367,v),(29*s,9*s,4*s),'#99434f',bevel=.002,edge='#c4777f')
    part('Four red inset spine buttons')

    # The real curved grip uses a black heel cap and teal side shells.
    body([(60,475),(100,476),(124,491),(179,497),(224,489),(254,473),
          (265,450),(284,466),(317,486),(310,511),(271,542),(224,579),
          (174,616),(128,636),(96,645),(75,639),(50,616),(43,591),
          (43,495)],26,dark,6,'rubber',gun)
    body([(92,486),(140,498),(181,501),(224,491),(258,477),(278,478),
          (302,494),(280,517),(235,556),(204,579),(152,613),(117,629),
          (98,630)],28,gun,4,rim='#88989c')
    plates([(146,500),(177,504),(213,495),(241,482),(261,475),(279,482),
            (283,494),(254,520),(220,539),(190,563),(174,570),(161,558),
            (150,541),(142,520)],31,7,teal,3,rim='#75a0aa')
    body([(62,474),(95,474),(115,489),(125,512),(125,582),(116,619),
          (100,644),(71,650),(49,631),(41,610),(41,498)],29,'#333f46',6,'rubber',gun)
    plates([(66,484),(90,484),(107,497),(112,516),(112,587),(105,618),
            (94,638),(76,641),(58,622),(52,607),(52,500)],
           32,7,'#414b51',4,'rubber','#64727a')
    for side in (-1,1):
        K.rod(p(181,519,side*27),p(181,519,side*35),11*s,9*s,dark,segments=8,bevel=.001)
        K.rod(p(181,519,side*33),p(181,519,side*36),4*s,3*s,gun,segments=6,bevel=.0007)
    part('Curved petrol-blue grip and dark heel pad')
