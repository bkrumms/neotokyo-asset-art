"""Bitzball Guard. 289/322 front, 402/335 side. Dimensions from the sheet
  y     x/2   +z    -z
 .585  .113  .124  .064   peaked vermilion stripe
 .471  .248  .346  .315   folded teal and mirrored purple
 .249  .261  .281  .224   hinge cutout, violet jaw
 .124  .272  .424  .157   green ratchet and silver cage
Rear rectangular neck cutaway. Keep crown and cheeks in separate planes.
"""
from mathutils import Vector as V
COVERS='hair'
blue='#185a85'
deep='#123860'
sky='#287da1'
red='#cb4128'
dark='#151931'
violet='#80528d'
leaf='#42712d'
pale='#98b7c7'

def model(K,A,shell,part,w):
    # Ridged U section, solid through the forehead, cut high at the nape.
    spine=[(-.315,.089,.475,.336),(-.292,.091,.498,.308),
           (-.108,.105,.565,.312),(-.04,.108,.594,.338),
           (.07,.112,.591,.381),(.161,.113,.572,.429),(.291,.116,.481,.438)]
    stripe=[]
    for z,x,y,t in spine:
        stripe.append([(-x,y-.014,z),(-x+.012,y,z),(0,y+.003,z),(x-.012,y,z),(x,y-.014,z)])
    shell(stripe,red,lambda p:(0,-.04,-.09*p.z),mat='helm',smooth=False)
    for s in [-1,1]:
        rows=[]
        outside=[(-.302,.196,.46),(-.282,.211,.479),(-.124,.237,.448),
                 (-.059,.245,.44),(.069,.248,.42),(.135,.241,.409),(.222,.191,.43)]
        for (z,x,y,t),(end,edge,h) in zip(spine,outside):
            rows.append([(s*(x-.007),y-.016,z),(s*(x+.043),y-.029,z),
                         (s*(edge-.008),h+.006,end),(s*edge,h,end)])
        shell(rows,sky,lambda p:(-.041*p.x,-.038,-.088*p.z),mat='helm',smooth=False)
        rim=A.plane((s*.243,0,0),(0,0,1),out=(s,0,0))
        outline=[(-.311,.461),(-.282,.482),(.15,.416),(.167,.209),(.051,.225),(-.018,.303),
                 (-.15,.339),(-.178,.328),(-.178,.252),(-.226,.251),(-.317,.428)]
        A.panel(rim,outline,deep,top=.004,thick=.06,b=.008,edge='#24567a')
        A.panel(rim,[(-.168,.458),(.153,.411),(.163,.223),(.058,.24),(-.009,.317),(-.141,.349)],
                blue,top=.011,thick=.039,b=.004,edge='#2c7698')
        A.panel(rim,[(-.012,.368),(.015,.4),(.133,.379),(.133,.291),(.04,.309),(-.012,.34)],
                '#627f94',top=.026,thick=.045,b=.006,mat='steel')
        for radius,x,c in [(.036,.281,dark),(.026,.284,'#365368')]:
            K.rod((s*.247,.359,.042),(s*x,.359,.042),radius,radius,c,segments=8)
        part(('L' if s>0 else 'R')+' angled temple with shield bearing')
    for x,y,c in [(0,.477,red),(.147,.45,deep),(-.147,.45,deep)]:
        half=.09 if not x else .06
        A.panel(A.plane((x,0,-.308),out=(0,0,-1)),[(-half,.318),(half,.318),(half,y),(-half,y)],
                c,top=.009,thick=.089,b=.006,mat='helm')
    A.loft([(.247,.172,.169,0,-.082),(.271,.183,.183,0,-.067),(.31,.201,.191,0,-.067),(.413,.204,.238,0,-.033),
            (.474,.184,.192,0,-.013),(.532,.12,.132,0,-.024)],dark,'','rubber')
    K.sweep([(-.205,.31,-.249),(-.183,.306,-.286),(-.09,.303,-.3),(0,.301,-.301),
             (.09,.303,-.3),(.183,.306,-.286),(.205,.31,-.249)],[(.024,.018)]*7,dark,mat='rubber',segments=9)
    part('Striped ridge, neck cutaway and interior')
    # The flat purple shield kicks out at the top and folds back sharply at each temple.
    f=lambda x,y,d=0:V((x,y,.279+.314*(y-.222)+d))
    lens=[(-.151,.221),(.151,.221),(.205,.474),(-.205,.474)]
    A.panel(f,lens,'#503798',top=.008,thick=.024,b=.006,mat='glass',edge='#9875d1')
    for a,b in [(-.12,-.107),(-.044,.048)]:
        A.panel(f,[(a,.231),(b,.231),(b+.088,.464),(a+.088,.464)],'#8564c6',
                top=.009,thick=.005,b=.001,mat='glass')
    for s in [-1,1]:
        shell([[f(.151*s,.221),(.237*s,.223,.117),(.236*s,.246,.08)],
               [f(.205*s,.474),(.237*s,.43,.127),(.236*s,.398,.088)]],
               '#382567',(-s*.018,0,-.008),mat='glass',smooth=False)
        K.sweep([f(s*.151,.221),f(s*.205,.474)],.005,'#9877db',mat='glass',segments=6)
    part('Raked amethyst face shield')
    for s in [-1,1]:
        def jaw(z,y,d=0):
            return V((s*(.253-.85*(z+.019)**2+d),y,z))
        A.panel(jaw,[(-.22,.304),(-.067,.373),(.156,.242),(.143,.042),(.053,.011),(-.171,.144)],
                dark,top=-.006,thick=.072,b=.008,mat='rubber')
        A.panel(jaw,[(-.243,.246),(-.165,.256),(-.153,.161),(.078,.094),(.153,.086),(.07,.023),
                     (-.034,.024),(-.21,.151)],leaf,top=.011,thick=.067,b=.008)
        A.panel(jaw,[(-.166,.343),(-.044,.309),(.042,.262),(.035,.207),(-.111,.167),(-.16,.184)],
                violet,top=.016,thick=.065,b=.006)
        A.panel(jaw,[(-.115,.247),(-.014,.285),(.081,.249),(.081,.098),(.014,.088),(-.113,.164)],
                violet,top=.021,thick=.077,b=.009)
        for r,x,c in [(.085,.239,dark),(.069,.259,leaf)]:
            K.rod((s*(x-.056),.142,.117),(s*x,.142,.117),r,r,c,segments=8,bevel=.006)
        part(('L' if s>0 else 'R')+' layered jaw and octagonal green ratchet')
    cage=[[(.268,.223,.114),(.226,.224,.227),(.168,.225,.341),(0,.225,.381)],
          [(.267,.17,.061),(.243,.17,.226),(.172,.17,.365),(0,.17,.414)],
          [(.259,.073,.061),(.217,.045,.222),(.128,.009,.355),(0,.001,.398)]]
    def rail(pts):
        K.sweep(pts,.012,pale,mat='steel',segments=9)
    for row in cage:
        rail([(-x,y,z) for x,y,z in row[:-1]]+row[::-1])
    for s in [-1,1]:
        for i in [0,1,2]:
            rail([(row[i][0]*s,*row[i][1:]) for row in cage])
    rail([row[-1] for row in cage])
    rail([(-.217,.045,.222),(-.052,.023,.309),(.052,.023,.309),(.217,.045,.222)])
    K.bar((0,.036,.313),(.068,.024,.031),'#637989',bevel=.014)
    part('Silver blue central cage and chin bar')
