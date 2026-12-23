"""Pocket Knife. Sheet left broadside x=140..270 and v=12..702.
Palm centered at (204,505). Depth from the narrow view at x=770.
   feature        v        width      depth
   ice tip        12          3         1
   recurve       138         87        24
   blade heel    302         87        34
   hinge         330        104        48
   open grip     488        105        51
   pommel        666        100        43
Two dark scales frame the open handle and stepped graphite spine.
"""
import math
COVERS=None
S=.73/690
INK,SLATE,GRAPE,EDGE='#100f1e','#302e40','#514963','#9992aa'
TEAL,ICE,SKY='#175472','#36b6dd','#a5f8ff'

def model(K,A,shell,part,w):
    R=K.R
    R.MATERIALS['tang']=(.39,.35,None,0)
    R.MATERIALS['crystal']=(.23,.18,'#14bcee',.16)
    def at(u,v,x):return (x*S,(505-v)*S,(204-u)*S)
    def body(poly,c,h,b=2.4,edge=EDGE,mat='tang'):
        A.panel(at,poly,c,'',h,h*2,S*b,mat,edge)
    def facets(poly,c,x,d,b=1.4,edge=EDGE,mat='tang'):
        for s in [-1,1]:
            A.panel(lambda u,v,k:at(u,v,s*k),poly,c,'',x,d,b*S,mat,edge)
    def screw(u,v,x,r):
        for s in [-1,1]:
            for h,a,z,c in [(x-4,r*1.28,4,INK),(x-.6,r,2.2,GRAPE)]:
                K.rod(at(u,v,s*h),at(u,v,s*(h+z)),a*S,(a-.28)*S,c,mat='tang',segments=8,bevel=.0004,edge=EDGE if c==GRAPE else SLATE)
    # A ground N-shaped section rolls into a narrow, hooked tip.
    rings=[]
    for v,l,r,h in [(357,211,246,13),(321,180,248,16),(288,168,241,16),(195,177,244,15),
                     (165,181,248,14),(148,184,257,13),(137,187,270,12),(76,201,258,10),
                     (42,218,253,6),(19,238,247,2)]:
        a=l+.31*(r-l); b=r-.226*(r-l)
        rings.append([at(u,v,x) for u,x in [(l,0),(l+3,h*.7),(a,h),(b,h*.88),(r,0),
                                             (b,-h*.88),(a,-h),(l+3,-h*.7)]])
    K.solid(rings,[TEAL,'#277ea1','#399ec2',SKY,SKY,'#399ec2','#277ea1',TEAL],
            '', 'crystal',False,tip=at(245,12,0))
    # Gem facets just above the main plane.
    facets([(202,175),(224,215),(216,264),(209,250)],'#56cbea',15.7,5,.25,ICE,'crystal')
    facets([(206,121),(240,80),(226,131),(210,161)],ICE,13,6,.32,SKY,'crystal')
    facets([(218,100),(237,42),(245,53)],SKY,9.4,6,.29,SKY,'crystal')
    outer=[(165,306),(168,250),(174,193),(179,150),(188,111),(199,80),(217,53),(236,23)]
    inner=[(185,313),(192,253),(196,195),(201,154),(208,115),(219,84),(230,57),(239,32)]
    body(outer+inner[::-1],INK,16,1.5,SLATE)
    for i in range(len(outer)-1):
        a,b,c,d=outer[i],outer[i+1],inner[i+1],inner[i]
        p=[(a[0],a[1]-1.3),b,c,(d[0],d[1]-4),(d[0]-4,d[1]-1.6)]
        facets(p,SLATE,19-i*.5,9,1.7,'#647383')
    part('Recurved cyan crystal with a segmented graphite spine')['carryRoll']=1.61
    body([(186,332),(211,323),(247,357),(235,382),(189,363)],INK,16,2.5,SLATE)
    body([(160,317),(192,297),(212,319),(212,345),(192,373),(153,365)],SLATE,20)
    facets([(158,322),(191,305),(207,321),(206,340),(192,354)],GRAPE,24,9)
    facets([(158,325),(188,348),(188,369),(151,361)],'#716685',25,11)
    screw(196,326,24.4,6.3)
    body([(157,361),(179,364),(175,395),(161,392)],INK,12)
    screw(168,381,13,6)
    part('Cam pivot and release')
    body([(196,341),(260,382),(260,673),(226,702),(193,680),(190,648),(169,647),
          (156,633),(153,519),(175,489),(187,467),(190,411),(203,387),(187,366)],INK,18,3,SLATE)
    facets([(203,346),(253,381),(253,653),(231,672),(202,636),(202,450),(219,428),
            (219,410),(196,389)],GRAPE,26,12,3.5,EDGE)
    facets([(238,382),(248,389),(248,622),(239,612)],SLATE,27.5,6,1.6,'#6a637b')
    facets([(143,523),(178,493),(196,503),(196,625),(176,655),(142,629)],SLATE,25,27,4.2,EDGE)
    facets([(153,530),(181,506),(186,508),(185,623),(178,638),(153,615)],GRAPE,27,7)
    body([(150,529),(182,492),(182,637),(161,643),(147,623)],SLATE,19)
    body([(152,479),(160,477),(161,504),(184,494),(184,509),(151,535)],GRAPE,11)
    for j in range(3):
        v=405+j*31
        body([(183,v),(200,v-6),(207,v+4),(198,v+11),(174,v+10),(177,v+2)],SLATE,18,1.6)
        screw(194,v+3,18,5)
    facets([(194,667),(212,656),(231,677),(255,661),(255,672),(226,700),(194,679)],SLATE,21,13,2,EDGE)
    for v in (419,459,505,554):
        facets(A.rect(257,v,5,22),SLATE,20,11,.7,'#70677a')
    screw(228,682,22,6)
    part('Twin chamfered scales and toothed lock')
