# Mint Visor Cap (helm/18)
# The front peak measures 524 x 315 px including its pointed crown, while
# the profile shows a 490 px run from the sharp fore crest to the aft taper.
#      Landmark         Y    half width   front Z    rear Z
#      sharp crest      .606    .024        +.171      +.115
#      shoulder         .437    .263        +.227      -.214
#      plum brim        .350    .240        +.330      -.269
#      blue lens        .275    .209        +.272      -.251
#      lower lens       .219    .150        +.247      -.246
# The source's screen is an actual blue optical shield. Carry its lower edge
# and narrow dark gasket under the burgundy brow, where the sheet draws cloth.
# The mint aft skirt and dark hem retain the reference's taper and pointed back.
import math

COVERS = 'hair'

MINT = '#648e71'
MINT_BRIGHT = '#71a78a'
MINT_DARK = '#4e755e'
THREAD = '#9fc3a6'
GRAPHITE = '#323c41'
STEEL = '#626b6e'
PLUM = '#694451'
BURGUNDY = '#4e2e37'
DARK = '#181d23'

# Longitudinal sections, as Z, half width, center height and edge height.
PEAK = [
    (.237, .171, .472, .379), (.207, .192, .541, .395),
    (.169, .225, .606, .409), (.128, .252, .586, .405),
    (.076, .266, .571, .385), (.016, .270, .560, .364),
    (-.048, .265, .543, .341), (-.103, .250, .533, .320),
    (-.157, .228, .502, .301), (-.211, .188, .458, .282),
    (-.247, .127, .401, .274), (-.267, .059, .351, .266),
    (-.278, .008, .310, .265),
]


def model(K, A, shell, part, w):
    def trace(path, radius, color, material='steel'):
        K.sweep(path, radius, color, '', material, segments=6)

    def plate(f, outline, color, depth=.018, edge=None, material='helm'):
        A.panel(f, outline, color, '', 0, depth, .003, material, edge)

    def mix(a, b, t):
        return tuple(p + (q - p) * t for p, q in zip(a, b))

    # Rounded cap folds over a stitched liner. The front tip and aft taper
    # use the same sections as the piped edge and side panel transitions.
    sections = []
    for a, b in zip(PEAK, PEAK[1:]):
        sections.extend((a, mix(a, b, .5)))
    sections.append(PEAK[-1])

    def crown(section, u, offset=0):
        z, width, center, edge = section
        rise = (1 - abs(u) ** 1.45) ** .78
        return (u * (width + .26 * offset), edge + (center - edge) * rise + offset, z)

    def inward(p):
        return (-p.x * .05, -.022, -.004 * (p.z + .018))

    for side in (-1, 1):
        for inner, outer, color in ((0, .535, MINT_BRIGHT), (.554, .855, MINT), (.873, 1, MINT_DARK)):
            cols = [side * (inner + (outer - inner) * i / 5) for i in range(6)]
            shell([[crown(section, u) for u in cols] for section in sections], color,
                  inward, mat='leather')
        for u in (.545, .863):
            trace([crown(section, side * u, -.001) for section in sections], .0022, MINT_DARK, 'leather')
            for a, b in zip(sections[::2], sections[1::2]):
                trace([crown(mix(a, b, t), side * (u + .018), .001) for t in (.22, .60)],
                      .0008, THREAD, 'leather')
    # The front face is the cap's angular fold, with a return under the brow.
    front = sections[0]
    cols = [i / 14 for i in range(-14, 15)]
    front_rows = [[mix((u * .182, .362 - .012 * abs(u), .226 - .020 * u * u), crown(front, u), t)
                   for u in cols] for t in (0, .08, .35, .70, 1)]
    shell(front_rows, MINT, (0, 0, -.014), mat='leather')
    part('Pointed mint crown and doubled cap folds')

    rim = ([crown(section, -1, -.006) for section in sections] +
           [crown(section, 1, -.006) for section in sections[::-1]])
    trace(rim, .0066, GRAPHITE)
    trace([crown(section, -1, -.002) for section in sections] +
          [crown(section, 1, -.002) for section in sections[::-1]], .0027, STEEL)
    front_seam = [crown(front, i / 12, -.003) for i in range(-12, 13)]
    trace(front_seam, .0021, MINT_DARK, 'leather')
    part('Swept metal piping and front crown seam')

    def hem(a, r):
        s, c = math.sin(a), math.cos(a)
        z = -.023 + (.204 + .014 * r) * c
        y = .345 - .020 * (1 - c) + .028 * r
        return ((.215 + .012 * r) * s, y, z)

    around = [i * math.tau / 48 for i in range(49)]
    shell([[hem(a, t) for a in around] for t in (0, .10, .34, .75, 1)],
          DARK, lambda p: (-p.x * .089, -.003, -(p.z + .023) * .088), mat='rubber')
    trace([hem(a, .19) for a in around], .0020, GRAPHITE)
    part('Interior sweatband and rear liner')

    def bill(a, t, depth=0):
        s, c = math.sin(a), max(0, math.cos(a))
        return ((.219 + .027 * t) * s, .364 + .019 * c - .022 * t - .018 * abs(s) + depth,
                .013 + (.218 + .100 * t) * c ** .82 - .020 * abs(s))

    brim_angles = [i * 1.40 / 20 for i in range(-20, 21)]
    shell([[bill(a, t) for a in brim_angles] for t in (0, .08, .24, .46, .73, .94, 1)],
          BURGUNDY, (0, -.015, -.004), mat='leather')
    trace([bill(a, .98, -.006) for a in brim_angles], .0051, PLUM, 'leather')
    trace([bill(a, .90, .0009) for a in brim_angles], .00165, '#9a6673', 'leather')
    part('Curved burgundy peak with plum binding')

    half = [
        ((0, .220, .259), (0, .346, .284)), ((.042, .218, .258), (.046, .347, .283)),
        ((.083, .212, .247), (.090, .346, .272)), ((.125, .211, .227), (.137, .342, .251)),
        ((.163, .221, .203), (.167, .333, .224)), ((.189, .239, .167), (.192, .321, .189)),
        ((.206, .260, .133), (.211, .310, .147)), ((.214, .270, .111), (.216, .296, .112)),
    ]
    cells = [tuple((-x, y, z) for x, y, z in pair) for pair in half[:0:-1]] + half

    def lens(i, t, offset=0):
        a, b = cells[i]
        x, y, z = mix(a, b, t)
        return (x + x * offset * 1.8, y, z + math.sin(math.pi * t) * .011 + offset * (1 - 2 * abs(x)))

    columns = list(range(len(cells)))
    rim = ([lens(i, 0, -.005) for i in columns] + [lens(columns[-1], .5, -.005)] +
           [lens(i, 1, -.005) for i in columns[::-1]] + [lens(0, .5, -.005), lens(0, 0, -.005)])
    trace(rim, .0078, DARK, 'rubber')
    shell([[lens(i, t) for i in columns] for t in (0, .07, .21, .45, .72, .89, 1)],
          '#3b7188', (0, 0, -.010), mat='glass')
    shell([[lens(i, t, .0012) for i in columns] for t in (.024, .067, .127)],
          '#548ca1', (0, 0, -.005), mat='glass')
    trace([lens(i, .116, .0017) for i in columns[1:-1]], .0016, '#7aaabd', 'glass')
    for i in (3, 5, 9, 11):
        trace([lens(i, t, .0014) for t in (.17, .35, .62, .84, .96)], .0017, '#7b9ba6', 'glass')
    part('Blue eye shield and compression gasket')

    for side in (-1, 1):
        def temple(z, y, d=0):
            return (side * (.231 - .76 * (z - .052) ** 2 + d), y, z)

        flange = [(.139, .288), (.132, .325), (.099, .347), (.043, .342),
                  (.023, .299), (.057, .268), (.102, .265)]
        plate(temple, flange, GRAPHITE, .027, STEEL)
        plate(lambda z, y, d: temple(z, y, .003 + d), A.shrink(flange, .64), MINT_DARK, .014, MINT)
    part('Flush optical hinges beneath the cap')

    aft = A.plane((0, .282, -.272), out=(0, -.16, -.987), up=(0, .987, -.16))
    plate(aft, [(-.047, .004), (-.027, .014), (.027, .014), (.047, .004),
                (.028, -.020), (-.028, -.020)], MINT_DARK, .020, GRAPHITE, 'leather')
    plate(lambda x, y, d: aft(x, y, .006 + d), A.rect(0, -.005, .053, .012),
          GRAPHITE, .010, STEEL)
    part('Low rear fitter tab')
