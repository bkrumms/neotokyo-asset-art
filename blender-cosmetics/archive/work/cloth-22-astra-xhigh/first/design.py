"""Amethyst waist wrap. Sheet front width/height 272/338, profile 127/338.
Mapped to a shorter rise at the Citizen hip joint
 height   half X   +Z   -Z
 1.168     .223   .176 .164   pale overlapping bias sash
 1.000     .252   .236 .178   stepped stone and segmented belt
  .855     .275   .143 .151   two trouser legs with pressed creases
  .391     .309   .145 .132   gathered above the boot
Plain rear keeper, matching blue rectangular inlays around to the buckle.
"""
from math import sin,cos,tau
COVERS='legs'
H='hips'
dark='#1e1c24'
grey='#39363a'
slate='#484448'

def model(K,A,shell,part,w):
    # A short, shaped gusset between the inside seams.
    A.loft([(.801,.039,.038,0,0),(.84,.131,.079,0,-.004),(.91,.205,.127,0,-.005),
            (.979,.229,.15,0,0),(1.017,.206,.14,0,0)],grey,H,'cloth',n=24)
    for side,j in A.JOINTS.items():
        s=j['sx']
        # Pressed ridges move outward down the thigh, collapsing into the cuff.
        rows=[]
        for y,x,z,r,d,pleat,fold in [
            (1.009,.113,0,.108,.121,.004,0),(.949,.121,0,.123,.136,.013,0),
            (.854,.127,-.004,.144,.144,.019,-.016),(.746,.146,.002,.129,.143,.018,-.027),
            (.62,.156,.008,.128,.141,.013,.006),(.54,.157,.012,.129,.143,.015,.014),
            (.477,.158,.011,.136,.131,.012,-.013),(.423,.16,.005,.147,.138,.023,.014),
            (.387,.161,.003,.137,.131,.017,-.017),(.361,.162,.002,.109,.096,.005,0),
            (.327,.162,.001,.096,.091,0,0)]:
            row=[]
            for i in range(24):
                u=tau*i/24
                tuck={0:-.27,1:1,2:-.46,5:-.32,6:.12,8:-.3,11:1,12:-.23,15:-.4,21:-.32}.get(i,0)
                row.append((s*(x+(r+tuck*pleat)*sin(u)),y+fold*cos(3*u+.4),z+(d+pleat*tuck)*cos(u)))
            rows.append(row)
        K.solid(rows,[slate if i in (0,10) else '#302e33' if i in (1,11,15,20) else grey
                      for i in range(24)],'leg'+side,'cloth',smooth=True)
        v,f,c,m,_,sm=K.R.PIECES.pop()
        weights=[]
        for p in v:
            low=min(1,max(0,(.64-p.y)/.19))
            high=min(.90,max(0,(p.y-.826)/.167))
            weights.append({H:high,'leg'+side:1-low-high,'knee'+side:low})
        K.R.piece(v,f,c,m,weights,sm)
        K.sweep([rows[i][1] for i in range(1,6)],[.001,.002,.002,.002,.001],
                '#554e52','leg'+side,'cloth',5)
        A.loft([(.306,.109,.107,.163*s,0),(.311,.113,.11,.163*s,0),
                (.36,.117,.114,.161*s,.002),(.369,.114,.109,.161*s,.002)],
               '#302d32','knee'+side,'cloth',p=.89,n=18)
        part(side+' folded trouser and gathered cuff')

    def belt(a,y,d=0):
        return ((.241+d-.12*(y-1))*sin(a),y,(.166+d-.031*(y-1))*cos(a)+.005)
    def lining(p):
        return (-.138*p.x,0,-.18*p.z)
    arc=[tau*i/44 for i in range(45)]
    for i,color in enumerate(['#657fae','#8598c4','#9bacd3']):
        def turn(a):
            return 1.061+i*.042+.014*sin(a-.9*i)+.009*cos(2*a+.8*i)
        rows=[[belt(a,turn(a)+dy,d) for a in arc] for dy,d in
            [(-.038,-.003),(-.025,.009),(.014,.014),(.023,.011),(.026,.003)]]
        shell(rows,color,lining,H,'cloth')
        K.sweep(rows[-2],.0026,'#b3c8ea',H,'cloth',5)
    part('Three overlapping lilac folds')
    shell([[belt(a,y,d) for a in arc] for y,d in [(.942,.001),(.948,.01),(1.031,.01),(1.039,.002)]],
          dark,lining,H,'leather')
    pitch=tau/16
    for i in range(1,16):
        a=i*pitch+.075
        def plane(x,y,d):
            return belt(a+x,y,d)
        A.panel(plane,A.rect(0,.987,.295,.049),'#4467a7',H,.019,.021,.003,'armor','#6889c1')
        if i>1:
            A.panel(plane,A.rect(-pitch/2,.988,.108,.095),grey,H,.023,.028,.004,'leather','#61595a')
    part('Leather strap, keepers and blue insets')
    face=A.plane((.019,.986,.19))
    border=[(-.096,-.032),(-.096,.046),(-.068,.077),(.064,.074),(.096,.041),
            (.096,-.033),(.065,-.068),(-.06,-.068)]
    A.panel(face,border,dark,H,.023,.054,.006,'leather','#43374a')
    top=[(-.087,.008),(-.087,.04),(-.063,.066),(-.023,.066),(-.018,.061),(.062,.061),
         (.086,.04),(.086,.008),(.062,.008),(.034,-.019),(-.031,-.019),(-.057,.008)]
    lower=[(-.085,-.002),(-.062,-.002),(-.035,-.029),(.039,-.029),(.065,-.002),
           (.085,-.002),(.085,-.029),(.057,-.058),(-.058,-.058),(-.085,-.033)]
    for pts,c in [(top,'#8b65b7'),(lower,'#7757a7')]:
        A.panel(face,pts,c,H,.043,.027,.009,'armor','#c4a7df')
    for pts in [[(-.051,.018),(-.02,.051),(-.009,.051),(-.046,.013)],
                [(-.021,-.007),(.032,.051),(.057,.051),(.068,.041),(.022,-.008)],
                [(-.032,-.048),(-.021,-.037),(.017,-.037),(.006,-.048)]]:
        A.panel(face,pts,'#ddc6f6',H,.044,.005,.0005,'armor')
    part('Offset two piece amethyst and diagonal highlights')
