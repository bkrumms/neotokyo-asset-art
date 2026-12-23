"""No.69. Side 467:316, front 245:302. Raked tangerine wedge slants
into rear brim, with team numbers and paired reflective slashes. Split
turquoise blade with lemon welt. Dark petrol jaw pivots and a lilac mic.
Neck sections height / half x / forward / rear, mm:
480 220 168 -184   354 270 260 -456   240 262 336 -252    83 183 297 140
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

    gold='#e79437'
    orange='#be4918'
    rust='#742815'
    ink='#191e35'
    teal='#164055'
    lemon='#ffd231'
    rows=[(-283,164,383,276),(-204,210,465,302),(-118,229,533,332),(-31,241,557,349),
          (75,235,550,360),(152,210,514,362),(220,169,459,354),(256,89,377,339)]
    cap=[]
    for z,x,t,b in rows:
        band=[V(x*i,h,z) for i,h in [(0,t),(.45,t-5),(.54,t-17),(.83,t-34),(.95,t-63),(1,b)]]
        cap.append([V(-p.x*1000,p.y*1000,p.z*1000) for p in band[:0:-1]]+band)
    shell(cap,gold,lambda p:(-.11*p.x,-.024,-.11*p.z),mat='armor',smooth=False)
    for j in (3,7):
        K.sweep([r[j] for r in cap],.008,ink,mat='rubber',segments=7)
    part('Two-channel tangerine racing crown')

    # Wrap the brow and carry the body of the rear bill out past both sides.
    mask([
        [(0,428,247),(85,431,244),(167,445,203),(220,455,129)],
        [(0,392,273),(79,397,266),(179,418,225),(236,431,139)],
        [(0,329,296),(62,329,292),(188,365,239),(246,375,141)]
    ],orange,55)
    mask([
        [(0,406,282),(63,409,277),(116,423,254)],
        [(0,365,290),(51,365,285),(113,389,264)]
    ],ink,18)
    mask([
        [(0,513,162),(83,500,165),(147,470,159)],
        [(0,473,214),(75,473,213),(158,456,194)],
        [(0,416,260),(55,418,254),(118,444,231)]
    ],gold,26)
    for s in (-1,1):
        plate(lambda x,y,d:V(s*x,y,279+d-(y-414)*.74-x*.145),
              [(45,425),(65,413),(126,432),(117,461),(94,459)],ink,10,36)
    part('Recessed vents over the forward rim')

    K.solid([[V(x*w,y,z) for x,y in [(-1,t-9),(-.95,t),(.95,t),(1,t-9),(1,b+12),(.92,b),(-.92,b),(-1,b+12)]]
        for z,w,b,t in [(-475,248,379,409),(-423,242,283,412),(-374,247,253,414),(-265,231,266,421),(-197,207,301,447)]],
        ['#de662b',orange,'#de662b',orange,rust,rust,rust,orange],mat='armor')
    for s in (-1,1):
        face=lambda z,y,d:V(s*d,y,z)
        side=[(-474,404),(-373,255),(-293,255),(-92,333),(106,349),(211,413),(154,483),
              (65,517),(-60,512),(-193,430),(-269,416)]
        plate(face,side,rust,254,55,6)
        plate(face,A.shrink(side,.964),orange,264,34,6)
        for dz in (0,49):
            plate(face,[(-414+dz,406),(-391+dz,406),(-300+dz,279+dz*.21),(-323+dz,270+dz*.21)],'#f3976a',267,7,1)
        # Open counters for the race numerals, mirrored board but readable from either side.
        for sign in (1,-1):
            def mark(x,y,d):
                u=x*sign-49*sign
                return V((264+d)*s,427+y*.90*sign+(u*-s)*.092,-s*u+12)
            plate(mark,[(-43,-26),(-42,9),(6,61),(40,61),(-6,11),(22,10),(41,-7),(41,-39),(20,-56),(-21,-56),(-43,-38),(-43,-27),(-15,-27),(-14,-31),
                        (11,-31),(16,-24),(11,-12),(-12,-12),(-16,-20)],'#ffbc86',3,6,0)
    part('Rear deflector with race number 69')

    A.loft([(.169,.158,.103,0,-.159),(.191,.188,.131,0,-.138),(.291,.238,.165,0,-.118),
            (.35,.216,.169,0,-.096)],ink,'','armor',p=.64,smooth=False)
    for s in (-1,1):
        side=lambda z,y,d:V(s*d,y,z)
        cup=[(-174,316),(-104,368),(76,364),(155,304),(147,187),(48,131),(-43,131),(-123,182)]
        plate(side,cup,'#112538',252,64,8,'rubber')
        plate(side,A.shrink(cup,.923),teal,274,44,6)
        plate(side,[(-133,285),(-51,326),(64,340),(109,311),(81,277),(-12,285),(-123,253)],'#286283',279,18,5)
        plate(side,[(-46,209),(15,255),(83,232),(75,169),(5,147)],'#112d41',277,19,5)
        plate(side,[(116,202),(112,312),(160,346),(201,274),(176,224)],'#255879',257,49,4)
    part('Sapphire neck insert and vented ear pivots')

    lens=[
        [(0,351,288),(48,347,285),(107,359,273),(182,367,239),(220,342,183),(228,311,126)],
        [(0,282,334),(43,294,331),(113,316,303),(181,319,261),(218,296,213),(237,272,158)],
        [(0,214,358),(46,240,347),(109,273,319),(188,268,262),(222,256,208),(233,226,175)],
        [(0,165,346),(41,191,342),(111,226,315),(181,234,268),(214,219,219),(226,209,181)]]
    glass=mask(lens,'#56bed6',21,'glass')
    K.sweep(glass[0],.012,'#113649',mat='rubber')
    K.sweep(glass[-1],.007,'#11475b',mat='armor')
    for s in (-1,1):
        K.sweep([V(s*x,y,z) for x,y,z in [(41,192,342),(54,244,343),(83,278,323),(142,297,294),(195,291,251),(221,269,212),(231,212,184)]],.0045,lemon,mat='armor')
    part('Twin yellow sweeps framing the dropped blade')

    p=[V(245,187,45),V(242,121,90),V(218,99,154),V(163,77,206),V(128,68,259),V(49,64,282)]
    K.sweep(p,.021,teal,mat='armor')
    K.rod(V(225,188,83),V(275,188,83),.032,.031,ink,mat='armor')
    K.bar(V(9,66,282),(.066,.04,.037),ink,mat='rubber',bevel=.013)
    plate(lambda x,y,d:V(x,y,d),[(-52,80),(-29,35),(53,35),(72,67),(56,96),(-37,96)],'#9080bf',327,20,6)
    part('Petrol boom and lilac mic')
