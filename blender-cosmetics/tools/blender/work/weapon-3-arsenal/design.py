"""Brass Knuckles. The sheet gives four punched-through windows on a bowed
frame with raised striking studs. The small original also has a faceted
end weight and a downward barb. Keep the palm on the lower bridge.
   landmark           y         half span z      x depth
   golden studs      .269          .218             .076
   knuckle rail      .192          .251             .068
   windows           .091          .209             .057
   palm rail         .000          .235             .055
   end barb         -.137          .172             .038
"""
COVERS=None
AMBER,BRASS,GOLD,LIGHT,ROOT='#97511e','#c08232','#e4b148','#ffe19a','#75421e'

def model(K,A,shell,part,w):
    K.R.MATERIALS['alloy']=(.32,.55,None,0)
    def plate(poly,h,c,b=.005,rim=LIGHT):
        A.panel(lambda z,y,x:(x,y,z),poly,c,'',h,h*2,b,'alloy',rim)
    def facing(poly,h,deep,c,edge,b=.002):
        for s in (-1,1):
            A.panel(lambda z,y,x:(s*x,y,z),poly,c,'',h,deep,b,'alloy',edge)

    # A lower rail hand-ground to a shallow curve. Above it four separate
    # openings have splayed corners and narrow bevels on both faces.
    rail=[(-.244,.024),(-.242,-.002),(-.203,-.03),(-.110,-.046),
          (0,-.051),(.11,-.046),(.203,-.03),(.242,-.002),(.244,.024),
          (.151,.019),(0,.012),(-.151,.019)]
    plate(rail,.054,BRASS,.006,GOLD)
    for i in (-2,-1,0,1,2):
        z=.108*i
        h=.014+.002*i*i
        half=.012 if abs(i)<2 else .018
        p=[(z-half-.016,h-.007),(z-half-.016,h+.008),(z-half,h+.026),
           (z-half,.120),(z-half-.016,.138),(z-half-.016,.157)]
        poly=p+[(2*z-u,v) for u,v in p[::-1]]
        plate(poly,.051 if abs(i)<2 else .057,BRASS,.0047,GOLD)
    bar=[(-.246,.136),(-.25,.179),(-.233,.204),(-.136,.209),(0,.212),
         (.136,.209),(.233,.204),(.25,.179),(.246,.136),(.124,.139),
         (0,.141),(-.124,.139)]
    plate(bar,.065,GOLD,.007,LIGHT)
    facing([(-.228,.154),(-.229,.165),(0,.171),(.229,.165),(.228,.154),(0,.160)],
           .066,.009,BRASS,AMBER,.001)
    facing([(-.196,-.012),(0,-.036),(.196,-.012),(.17,-.021),(0,-.044),(-.17,-.021)],
           .055,.013,AMBER,GOLD,.001)
    part('Bowed bridge and four punched finger openings')['carryRoll']=1.34
    for i in range(4):
        z=(i-1.5)*.108
        rings=[]
        for y,a,b in [(.193,.051,.062),(.214,.051,.062),(.22,.047,.057),(.260,.035,.046),(.27,.028,.035)]:
            rings.append([(x,y-abs(z)*.025,z+u) for x,u in
                [(b,a*.59),(b*.56,a),(-b*.56,a),(-b,a*.59),(-b,-a*.59),(-b*.56,-a),(b*.56,-a),(b,-a*.59)]])
        K.solid(rings,[LIGHT,BRASS,GOLD,BRASS,LIGHT,GOLD,BRASS,GOLD],'','alloy',False)
        for s in (-1,1):
            # A slim dark crease separates each strike face from the rail.
            K.bar((.062*s,.213-abs(z)*.025,z),(.0016,.0026,.026),AMBER,mat='alloy',bevel=.0009,edge=GOLD)
    part('Four chamfered brass studs')
    heel=[(.215,.175),(.255,.185),(.27,.17),(.269,.013),(.237,-.019),(.211,-.018)]
    plate(heel,.069,BRASS,.008,LIGHT)
    facing([(.226,.154),(.25,.16),(.25,.033),(.228,.013)],.072,.014,GOLD,LIGHT)
    plate([(.192,-.019),(.17,-.074),(.114,-.137),(.133,-.054),(.071,-.037),(.119,-.019)],.034,BRASS,.006,LIGHT)
    plate([(-.23,.036),(-.252,.068),(-.252,.089),(-.225,.116),(-.215,.093),(-.215,.053)],.054,AMBER,.005,GOLD)
    part('Weighted outer cheek and swept gold heel')
