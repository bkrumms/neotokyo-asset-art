"""Dragon fin. Front 336/330 including fins. Profile 312/345.
 Y    half X   forward  rear
.694   .046    .054    .137     articulated amethyst dorsal blades
.544   .162    .221    .204     angular brow carapace
.284   .252    .357    .255     layered emerald orbital scales
.161   .215    .308    .231     flared fins extend to X .417
.014   .146    .307    open     ventral lip below folded iron snout
Rear has a narrow hollow neck, black plates and a hooked crest tail.
"""
from mathutils import Vector as V
from math import sin,cos,pi
COVERS='head'
ink='#162332'
gun='#364758'
steel='#657688'
teal='#18545b'
deep='#10363f'
jade='#0e9a78'
grass='#30b692'
purple='#332978'
lilac='#7669b7'

def model(K,A,shell,part,w):
    # Segmented crown cut open at the nape and undercut below the brow.
    rows=[]
    for y,x,z,d in [(.243,.22,.211,.224),(.312,.245,.249,.266),
                    (.398,.231,.249,.243),(.491,.202,.224,.211),
                    (.546,.147,.178,.168),(.563,.087,.127,.11)]:
        rows.append([(x*sin(i*pi/10),y,(z if i<6 or i>14 else d)*cos(i*pi/10)) for i in range(20)])
    K.solid(rows,[teal],mat='armor')
    for n in [0,1,3,5]:
        K.sweep(rows[n]+[rows[n][0]],.004,deep,mat='rubber',segments=5)
    for i in [6,8,12,14]:
        K.sweep([row[i] for row in rows],.0055,deep,segments=6)
    rear=[[(x*sin(i*pi/12),y,z*cos(i*pi/12)) for i in range(5,20)] for y,x,z in
          [(.137,.181,.177),(.188,.222,.223),(.25,.223,.229),(.284,.227,.239)]]
    shell(rear,ink,lambda p:(-.174*p.x,.01,-.196*p.z),mat='rubber',smooth=False)
    for i in range(6,19,2):
        K.sweep([r[i-5] for r in rear],.007,gun,segments=5)
    part('Cut teal crown and ribbed nape')
    for s in (-1,1):
        def section(row):
            return [V((s*x,y,z)) for x,y,z in row]
        # Folded nasal ridge, flaring steel mandibles and chin.
        upper=section([(0,.267,.343),(.036,.279,.326),(.08,.278,.304),(.113,.279,.266),(.16,.281,.223),(.208,.293,.138)])
        mid=section([(0,.173,.313),(.038,.174,.285),(.072,.178,.265),(.108,.18,.234),(.163,.175,.199),(.196,.198,.132)])
        low=section([(0,.061,.285),(.048,.066,.258),(.062,.101,.235),(.105,.112,.216),(.149,.115,.171),(.192,.158,.126)])
        for a,b,c in [(0,1,steel),(1,3,gun),(3,5,'#536575')]:
            shell([r[a:b+1] for r in [upper,mid,low]],c,lambda p:(-.102*p.x,0,-.068),mat='steel',smooth=False)
        for i in [1,3,5]:
            K.sweep([r[i] for r in (upper,mid,low)],.005,ink,segments=6)
        cheek=section([(0,-.013,.301),(.035,.006,.277),(.075,.055,.247),(.135,.049,.208),(.168,.03,.174),(.216,.107,.106)])
        shell([low,cheek],teal,lambda p:(-.14*p.x,0,-.091),mat='armor',smooth=False)
        K.sweep(low,.008,deep,segments=6)
        def metal(x,y,d):
            return V((s*x,y,.314-.62*x-1.52*x*x+d))
        # A dark aperture separates the bright brow from the inset eye tooth.
        A.panel(metal,[(.067,.267),(.193,.27),(.174,.235),(.123,.193),(.09,.215)],ink,
                top=.054,thick=.117,b=.004,mat='rubber')
        A.panel(metal,[(.089,.258),(.163,.271),(.158,.244),(.118,.217),(.088,.231)],steel,
                top=.062,thick=.092,b=.005)
        uppermask=[(.018,.333),(.082,.425),(.114,.427),(.147,.4),(.184,.42),(.209,.394),
                   (.213,.344),(.164,.349),(.136,.319),(.057,.322)]
        A.panel(metal,uppermask,jade,top=.058,thick=.106,b=.008,edge=grass)
        A.panel(metal,[(.031,.314),(.14,.312),(.166,.342),(.211,.336),(.201,.282),(.143,.274),(.021,.27)],
                '#16896e',top=.057,thick=.109,b=.007,edge=grass)
        side=lambda z,y,d:V((s*(.219-.47*z*z+d),y,z))
        A.panel(side,[(-.102,.278),(.039,.343),(.152,.28),(.128,.154),(.188,.108),(.165,.03),
                      (.047,.041),(-.128,.095)],teal,top=.015,thick=.071,b=.008,edge='#2a7475')
        part(('L' if s>0 else 'R')+' layered orbit and folded snout')
        # Flat flared teeth have a change of direction and a violet cutting edge.
        for coords in [
            [(.205,.279,.012,.074,.063),(.272,.316,-.073,.061,.062),(.304,.422,-.19,.008,.012)],
            [(.216,.231,.101,.093,.095),(.291,.235,.004,.073,.079),(.411,.349,-.228,.006,.009)],
            [(.204,.207,-.082,.069,.089),(.267,.15,-.188,.047,.071),(.393,.095,-.358,.009,.008)]]:
            rings=[]
            for x,y,z,h,b in coords:
                rings.append([(s*(x+u*b),y+v*h,z+u*b*.45) for u,v in
                            [(-.66,.44),(0,1),(.62,.72),(1,.04),(.56,-.82),(-.41,-.57)]])
            K.solid(rings,[purple,lilac,'#338280','#286a71',teal,deep],mat='armor')
        part(('L' if s>0 else 'R')+' three swept fins')
    # Octahedral ridges share an inset keystone at each step.
    for stations in [
        [(.246,.354,.022,.049),(.304,.323,.061,.078),(.393,.266,.021,.047)],
        [(.381,.265,.038,.055),(.451,.245,.071,.078),(.568,.157,.041,.056)],
        [(.495,.226,.038,.066),(.59,.152,.077,.091),(.675,.033,.041,.049)],
        [(.583,.111,.04,.069),(.65,.043,.052,.082),(.722,-.061,.009,.015)]]:
        K.solid([[(x*r,y,z+v*d) for x,v in [(-1,.3),(-.19,1),(0,1.023),(.19,1),(1,.3),(.75,-1),(-.75,-1)]]
                 for y,z,r,d in stations],[purple,lilac,lilac,'#473e92',purple,'#251e59',purple],mat='armor')
    # Interleaved rear plates step down to the free point above the nape.
    for stations in [
        [(.314,-.27,.008,.031),(.432,-.216,.051,.071),(.494,-.171,.037,.058)],
        [(.416,-.234,.025,.058),(.514,-.168,.063,.088),(.566,-.124,.046,.068)],
        [(.496,-.188,.037,.065),(.57,-.131,.067,.092),(.627,-.05,.052,.075)],
        [(.55,-.149,.041,.047),(.642,-.083,.055,.052),(.716,-.056,.009,.017)]]:
        K.solid([[(x*r,y,z-v*d) for x,v in [(-1,.25),(-.15,.98),(0,1.02),(.15,.98),(1,.25),(.73,-1),(-.73,-1)]]
                 for y,z,r,d in stations],[purple,lilac,lilac,'#463991',purple,'#221b4f',purple],mat='armor')
    part('Interlocking dorsal and rear crystal crest')
