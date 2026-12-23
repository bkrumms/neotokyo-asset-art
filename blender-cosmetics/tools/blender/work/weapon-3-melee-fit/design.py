"""Brass Knuckles, fitted to the Citizen and Ranger right gloves.

Front sheet in pixels: 531 across, 250 high, 118 pitch, 92 x 105 openings.
Profile: 78 across at the return, 94 at the crown, 49 high studs. The rear
repeats the same chamfers and closes over the bowed palm rail. Keep the
arsenal's gold tapered studs, punched brass windows and weighted amber heel.
The short spur on the original turns in toward the palm.

The socket is between the curled fingers. Local +Y is the punch, +X the
back of the hand and +Z the thumb. Game sections at the middle knuckle:
                          Y       Z half span       X back    X palm
    stud face           .143        .079             .040     -.001
    crown               .120        .103             .053     -.020
    finger bands        .058        .101             .079     -.041
    palm bridge         .013        .097             .039     -.023
The wider X sections follow the molded glove as the fingers curl inward.
"""

COVERS = None
AMBER, BRASS, GOLD, LIGHT = '#97511e', '#c08232', '#e4b148', '#ffe19a'


def model(K, A, shell, part, w):
    K.R.MATERIALS['alloy'] = (.32, .55, None, 0)

    def crown(z):
        # Smaller outer fingers recede from the middle knuckle.
        return .120 - .014 * ((z - .011) / .11) ** 2

    def bridge(z):
        return .013 + .009 * (z / .10) ** 2

    def rail(z, x0, x1, y0, y1, b):
        # A ground step below the two broad faces catches the edge light.
        return [(x, y, z) for x, y in (
            (x0+b, y1), (x1-b, y1), (x1, y1-b),
            (x1, y0+2*b), (x1-.002, y0+1.6*b), (x1-.002, y0+b),
            (x1-b-.002, y0), (x0+b+.002, y0), (x0+.002, y0+b),
            (x0+.002, y0+1.6*b), (x0, y0+2*b), (x0, y1-b))]

    upper, lower = [], []
    for z in (-.103, -.096, -.080, -.063, -.041, -.019, .003, .024,
              .046, .068, .086, .098, .105):
        tip = abs(z) > .100
        y = crown(z)
        upper.append(rail(z, -.020, .053, y-.027, y-(.006 if tip else 0), .004))
        y = bridge(z)
        lower.append(rail(z, -.023, .039, y+(.007 if tip else 0), y+.021, .003))
    K.solid(upper, [GOLD, LIGHT, GOLD, AMBER, BRASS, LIGHT,
                    BRASS, GOLD, BRASS, AMBER, GOLD, LIGHT], mat='alloy')
    K.solid(lower, [BRASS, GOLD, BRASS, AMBER, BRASS, GOLD,
                    BRASS, GOLD, BRASS, AMBER, BRASS, GOLD], mat='alloy')

    # Flared roots round the corners of each finger hole on both sides.
    # At mid-height the outside of each web arcs back over the knuckles.
    for i, z in enumerate((-.094, -.041, .003, .046, .098)):
        outside = i in (0, 4)
        width = .010 if outside else .0037
        start, end = bridge(z)+.021, crown(z)-.027
        bands = []
        for t, flare, inner, outer in (
                (-.11, .008, -.020, .036), (0, .008, -.023, .040),
                (.08, .003, -.031, .053), (.20, 0, -.037, .067),
                (.43, 0, -.041, .079), (.66, 0, -.038, .074),
                (.83, 0, -.031, .063), (.95, .003, -.023, .054),
                (1, .008, -.018, .051), (1.12, .008, -.017, .050)):
            y = start + (end-start)*t
            # Outer cheeks have a straight edge and flare only on the inside.
            lo = z - width - (0 if i == 0 else flare)
            hi = z + width + (0 if i == 4 else flare)
            b = .003 if outside else .0016
            bands.append([(x, y, u) for x, u in (
                (inner+b, lo), (outer-b, lo), (outer, lo+b), (outer, hi-b),
                (outer-b, hi), (inner+b, hi), (inner, hi-b), (inner, lo+b))])
        K.solid(bands, [BRASS, LIGHT, GOLD, LIGHT, BRASS, GOLD, BRASS, GOLD],
                mat='alloy')
    part('Bowed palm bridge and four curved finger loops')['fistGrip'] = True

    # Stepped collars, tapered shoulders and a ground, octagonal strike face.
    for z in (-.064, -.019, .0245, .0685):
        rings = []
        for rise, a, b in ((-.005, .021, .032), (.001, .021, .032),
                           (.004, .019, .029), (.020, .014, .023),
                           (.023, .011, .020)):
            rings.append([(.019+x*b, crown(z+u*a)+rise, z+u*a) for x,u in (
                (1,.59), (.56,1), (-.56,1), (-1,.59),
                (-1,-.59), (-.56,-1), (.56,-1), (1,-.59))])
        K.solid(rings, [LIGHT, BRASS, GOLD, BRASS, LIGHT, GOLD, BRASS, GOLD],
                mat='alloy')
    part('Four chamfered brass studs')

    # Source end weight and heel, tucked beneath the base of the thumb.
    def cheek(poly, x, thick, b, color, edge):
        A.panel(lambda z,y,d: (d,y,z), poly, color, '', x, thick, b, 'alloy', edge)

    cheek([(.094,.097), (.108,.099), (.115,.089), (.114,.038),
           (.101,.024), (.090,.026), (.095,.042)],
          .058, .084, .004, BRASS, LIGHT)
    for x in (.060, -.021):
        cheek([(.098,.086), (.107,.090), (.107,.044), (.098,.037)],
              x, .007, .0014, GOLD, LIGHT)
    cheek([(.091,.030), (.078,.009), (.054,-.004), (.062,.013),
           (.038,.018), (.072,.031)], .036, .040, .002, BRASS, LIGHT)
    cheek([(-.101,.044), (-.110,.050), (-.110,.062), (-.101,.070),
           (-.097,.061), (-.097,.050)], .061, .081, .002, AMBER, GOLD)
    part('Weighted outer cheek and swept brass heel')
