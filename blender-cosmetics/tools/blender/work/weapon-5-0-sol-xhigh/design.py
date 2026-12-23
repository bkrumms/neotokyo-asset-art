# Street Sword (weapon/5-0)
# Sheet landmarks use the left hero view, normalized to the source's 252 px length.
# The two upper views repeat the same broad face. The insets establish depth and
# the angled facial armor, so the reverse repeats the face with a shared through-tang.
#
# Station            source v   u limits       half width   inset depth (each face)
# Tanto shoulder         16      16.4 to 31.2      7.4 px      1.55 px facet
# Spine insert          106      13.9 to 28.8      7.5 px      2.45 px cassette
# Oxide collar          159      11.4 to 31.0      9.8 px      3.7 px receiver
# Fork and mask         193       1.7 to 35.2     16.8 px      5.2 px / 7.9 px nose
# Palm                  228      grip center        5 px      4.7 px wrap
#
# The finished blade is 74% of the source length above the guard. The existing
# w.at transform fixes its scale, tip direction, cutting edge, and palm pivot.
# Cold satin titanium with dark diagonal face bands, graphite lower cassette,
# oxide-orange housing and olive sockets. Signature forms are the clipped tanto,
# the three inset windows and the slit-eyed mechanical skull in a forked guard.

COVERS = None

TITANIUM = '#b5b6b2'
BAND = '#555755'
SPINE = '#c9cac3'
BLADE_EDGE = '#8f9491'
DARK_STEEL = '#373c3b'
SEAM = '#222625'
RUBBER = '#252827'
OXIDE = '#9d4331'
ORANGE_EDGE = '#b86b51'
ORANGE_SHADOW = '#5c2e29'


def model(K, A, shell, part, w):
    def plate(shape, color, depth, back=0, bevel=.26, mat='steel', sides=(-1, 1)):
        for side in sides:
            plane = A.plane(w.at(0, 0), across=(0, 0, -1), up=(0, -1, 0), out=(side, 0, 0))
            A.panel(plane, [(w.d(u), w.d(v)) for u, v in shape], color, '',
                    top=w.d(depth), thick=w.d(depth - back), b=w.d(bevel), mat=mat)

    def edge_plate(u, shape, color, depth, thick, bevel=.15, mat='steel', direction=1):
        plane = A.plane(w.at(u, 0), across=(1, 0, 0), up=(0, -1, 0), out=(0, 0, -direction))
        A.panel(plane, [(w.d(x), w.d(v)) for x, v in shape], color, '',
                top=w.d(depth), thick=w.d(thick), b=w.d(bevel), mat=mat)

    def shaped(outline, crown, back, shoulder, top, metal, edge, mat='steel'):
        # A convex plate with a full sidewall and a separate inset crown.
        # The crown can move in depth at each corner to give the mask its planes.
        for side in (-1, 1):
            points = [w.at(u, v, side * depth)
                      for contour, depths in ((outline, [back] * len(outline)),
                                              (outline, [shoulder] * len(outline)),
                                              (crown, top))
                      for (u, v), depth in zip(contour, depths)]
            size = len(outline)
            faces = [list(reversed(range(size)))]
            colors = [metal]
            for row, color in enumerate((metal, edge)):
                for corner in range(size):
                    a = row * size + corner
                    b = row * size + (corner + 1) % size
                    faces.extend(([a, b, b + size], [a, b + size, a + size]))
                    colors.extend((color, color))
            top_face = list(range(2 * size, 3 * size))
            faces.extend([top_face[:1] + top_face[i:i+2] for i in range(1, size - 1)])
            colors.extend([metal] * (size - 2))
            K.R.closed_solid(points, faces, colors, mat, '', False)

    def pin(u, v, depth, radius=.39, seat='#282f35', head='#75818a'):
        for side in (-1, 1):
            K.rod(w.at(u, v, side * (depth - .18)), w.at(u, v, side * (depth + .08)),
                  w.d(radius), w.d(radius), seat, segments=8, bevel=0)
            K.rod(w.at(u, v, side * (depth + .02)), w.at(u, v, side * (depth + .17)),
                  w.d(radius * .58), w.d(radius * .58), head, segments=6, bevel=0)

    # Both face laminations belong to one blade mesh. The dark bands follow
    # tessellated diagonal seams and end at the continuous beveled margins.
    columns = (0, .08, .20, .79, .87, 1)
    facets = (1.02, 1.57, 1.61, 1.49, 1.22, .15)

    def blade_point(t, v, depth):
        left = 16.65 - .0245 * v
        right = 31.55 - .032 * v - .67 * min(1, max(0, (v - 93) / 15))
        if v > 164:
            right -= .035 * (v - 164)
        return w.at(left + (right - left) * t, v, depth)

    rows = [
        lambda t: .55 + 15.6 * (1 - t),
        lambda t: 3.1 + 15.6 * (1 - t),
        *[lambda t, v=v: v + 16.0 * (.82 - t) for v in (29.6, 40.5, 52.6, 63.65, 75.25, 87.0)],
        lambda t: 100.5 + 13.5 * (.82 - t),
        lambda t: 145.0,
        lambda t: 165.0,
        lambda t: 190.9,
    ]
    stride = len(columns)
    side_size = len(rows) * stride
    spine_nicks = [(23.2, .28, .24), (47.55, .36, .30), (61.38, .26, .18),
                   (80.15, .51, .34), (113.25, .29, .20), (130.85, .44, .26)]
    blade_vertices = []
    for side in (1, -1):
        for i, row in enumerate(rows):
            thickness = .18 if i == 0 else 1.0
            blade_vertices.extend(blade_point(t, row(t), side * x * thickness)
                                  for t, x in zip(columns, facets))
    scars = {}
    for side, offset in ((1, 0), (-1, side_size)):
        for row in range(len(rows) - 1):
            for v, length, indent in spine_nicks:
                if rows[row](0) < v - length and v + length < rows[row + 1](0):
                    vertices = scars.setdefault((offset, row), [])
                    for position, inset in ((v - length, 0), (v, indent), (v + length, 0)):
                        vertices.append(len(blade_vertices))
                        point = blade_point(0, position, side * facets[0])
                        point.z -= w.d(inset)
                        blade_vertices.append(point)
    blade_faces, blade_colors = [], []

    def blade_face(indices, color):
        blade_faces.append(indices)
        blade_colors.append(color)

    for offset in (0, side_size):
        for row in range(len(rows) - 1):
            dark = row in (2, 4, 6)
            colors = (SPINE, '#b6b9b4', BAND if dark else TITANIUM,
                      '#515653' if dark else '#989e9a', BLADE_EDGE)
            if row == 0:
                colors = ('#dfe1d9', '#d5d8d0', '#c7cbc3', '#a7ada8', '#9ca49f')
            elif row >= 9:
                colors = ('#838b88', '#747c7a', '#575f5d', '#515b59', '#626d69')
            for col, color in enumerate(colors):
                i = offset + row * stride + col
                marks = scars.get((offset, row), ()) if col == 0 else ()
                blade_face([i, i+1, i+1+stride, i+stride, *reversed(marks)], color)
    nick_colors = ('#707976', '#afb6b0', '#828985')
    for row in range(len(rows) - 1):
        i = row * stride
        near = [i, *scars.get((0, row), ()), i+stride]
        far = [i+side_size, *scars.get((side_size, row), ()), i+stride+side_size]
        for j, (a, b) in enumerate(zip(near, near[1:])):
            color = nick_colors[(j-1) % 3] if 0 < j < len(near)-2 else '#828985'
            blade_face([a, b, far[j+1], far[j]], color)
        i += stride - 1
        blade_face([i, i+stride, i+stride+side_size, i+side_size], '#606b67')
    for row, color in ((0, '#c8ccc4'), (len(rows)-1, DARK_STEEL)):
        for col in range(stride - 1):
            i = row * stride + col
            blade_face([i, i+1, i+1+side_size, i+side_size], color)
    K.R.closed_solid(blade_vertices, blade_faces, blade_colors, 'steel', '', False)

    # Short witness marks on the wide shoulder are shallow, interrupted etches.
    for v, across, length, color in ((20.4, 2.75, 1.53, '#969b95'), (38.5, 2.8, 1.23, '#777a76'),
                                     (47.8, 2.78, .88, '#939993'), (58.5, 2.78, 1.62, '#a0a49d'),
                                     (71.6, 2.76, 1.3, '#969b95'), (94.0, 2.8, 1.24, '#939993'),
                                     (102.2, 2.72, .87, '#8e978f')):
        u = 16.65 - .0245 * v + across
        plate([(u, v), (u + length, v - .28), (u + length - .16, v - .06),
               (u, v + .17)], color, 1.619, 1.57, bevel=0)
    part('Satin titanium blade and ground edge')

    def cassette_edge(v):
        return 31.23 - .0252 * v

    # Through-depth insert with a toothed outer return and sloped upper joint.
    outer = [(20.2, 107.8), (cassette_edge(93.3), 93.3)]
    for v in (105, 111, 117, 123, 129, 135, 141, 147):
        e = cassette_edge(v)
        outer.extend([(e, v), (e - .64, v + .55), (e - .67, v + 1.85), (e - .04, v + 2.35)])
    outer.extend([(cassette_edge(156), 156), (23.5, 164.1), (19.1, 157.9), (19.3, 111.0)])
    plate(outer, DARK_STEEL, 2.16, -.02, .18)
    cassette = [(20.55, 108.2), (27.45, 97.05), (27.19, 104.6), (26.32, 109.0),
                (25.48, 148.1), (24.7, 156.4), (20.0, 152.6), (20.08, 113.4)]
    plate(cassette, '#454b49', 2.54, 1.98, .22)
    plate([(19.7, 112.7), (20.1, 108.0), (27.67, 96.02), (27.59, 97.89),
           (20.73, 108.88), (20.31, 116.65), (20.0, 143.4), (19.5, 145.1)],
          '#6b736f', 2.65, 2.10, .10)
    plate([(21.2, 115.7), (25.4, 110.9), (25.39, 111.25), (21.55, 116.1),
           (21.24, 134.0), (20.9, 136.2)], '#3b423f', 2.61, 2.47, .06)
    plate([(22.4, 133.6), (24.22, 131.6), (24.14, 146.32), (22.3, 145.19)],
          '#48524d', 2.64, 2.48, .13)
    for u, v in ((25.9, 108), (21.8, 121.5), (24.8, 140.45)):
        pin(u, v, 2.54, .28, '#313936', '#606d67')
    part('Scalloped graphite spine cassette')

    # Exposed root rail remains under the orange receiver and winds into the guard.
    plate([(11.25, 157.2), (16.1, 158.8), (17.6, 170.3), (17.7, 190.5),
           (12.1, 195.6), (9.0, 189.1)], '#505956', 2.65, -.06, .43)
    for v in (162.1, 167.2, 172.3, 177.4, 182.5):
        u = 11.45 - .050 * (v - 162.1)
        plate([(u, v), (u+3.55, v+.51), (u+3.49, v+2.6), (u+.80, v+3.56),
               (u-.20, v+2.8)], '#636c68', 2.97, 2.50, .19)
    part('Stepped heel rail and through tang')

    # The backing seals the three sockets. Side rails and bridge pieces meet
    # around each window, leaving the olive tiles visibly below the oxide lips.
    receiver = [(11.15, 144.7), (30.9, 159.3), (31.6, 161.65), (31.27, 186.5),
                (27.85, 191.6), (17.35, 194.3), (17.18, 165.8), (11.05, 160.45)]
    plate(receiver, ORANGE_SHADOW, 2.48, -.07, .38, mat='armor')
    plate([(11.23, 145.04), (21.6, 152.55), (21.7, 187.95), (17.42, 192.65),
           (17.38, 165.76), (11.22, 160.18)], OXIDE, 3.62, 2.22, .38, mat='armor')
    plate([(26.8, 156.3), (30.86, 159.38), (31.85, 161.46), (31.42, 186.3),
           (28.0, 190.8), (26.59, 189.25)], '#913e30', 3.66, 2.24, .34, mat='armor')
    for va, vb in ((152.25, 154.34), (159.93, 162.64), (168.29, 170.95), (176.6, 188.4)):
        plate([(21.32, va), (27.06, va+4.2), (27.04, vb+4.05), (21.31, vb)],
              OXIDE, 3.60, 2.28, .22, mat='armor')
    for v in (154.48, 162.79, 171.1):
        plate([(21.62, v), (26.78, v+3.85), (26.76, v+9.45), (21.62, v+5.5)],
              '#313729', 3.12, 2.34, .15, mat='armor')
        shape = [(22.22, v+.74), (26.24, v+3.75), (26.19, v+8.24), (22.29, v+5.18)]
        plate(shape, '#849265', 3.24, 2.96, .23, mat='armor')
        plate([(22.56, v+1.33), (25.9, v+3.89), (25.88, v+4.22), (22.62, v+1.89)],
              '#a6ac78', 3.26, 3.15, .03, mat='armor')
    plate([(11.35, 145.1), (20.85, 151.94), (20.86, 152.61),
           (12.0, 146.4), (11.93, 158.24), (11.32, 159.45)],
          ORANGE_EDGE, 3.69, 3.02, .15, mat='armor')
    plate([(28.11, 157.5), (31.47, 159.96), (31.59, 161.11), (28.5, 159.42)],
          ORANGE_EDGE, 3.73, 3.08, .12, mat='armor')
    for v in (163.8, 170.3, 176.8, 183.25):
        plate([(30.56, v), (31.64, v+.84), (31.57, v+1.64), (30.48, v+.74)],
              ORANGE_SHADOW, 3.72, 3.57, .06, mat='armor')
    edge_plate(31.41, [(-1.25, 161.88), (1.25, 161.88), (1.57, 164.05),
                       (1.37, 181.25), (.77, 183.65), (-.77, 183.65),
                       (-1.37, 181.25), (-1.57, 164.05)],
               '#60342e', .24, .65, .20, 'armor')
    for v in (164.2, 170.55, 176.9):
        edge_plate(31.41, [(-1.6, v), (1.6, v), (1.87, v+.49), (1.55, v+1.23),
                           (-1.55, v+1.23), (-1.87, v+.49)],
                   '#98604c', .42, .24, .07, 'armor')
    for u, v in ((13.1, 150.98), (13.0, 157.85), (18.92, 174.75), (19.03, 184.0), (29.45, 169.36)):
        pin(u, v, 3.63, .34, '#5c342d', '#b86b51')
    part('Oxide receiver with three recessed olive sockets')

    # Guard wings are independently shaped forks, with a relief below the
    # long wing and a beveled wrap that extends across the side of the sword.
    plate([(2.15, 188.0), (15.65, 188.0), (19.5, 191.9), (22.3, 198.77),
           (17.1, 206.43), (13.91, 204.65), (14.14, 197.82), (11.6, 196.18),
           (9.85, 201.83), (6.45, 201.83), (1.7, 194.79), (1.7, 189.7)],
          DARK_STEEL, 4.34, -.05, .38)
    plate([(28.03, 189.74), (34.85, 188.0), (35.19, 190.1), (35.2, 194.69),
           (30.86, 201.66), (26.13, 206.79), (21.81, 208.65), (21.1, 204.38),
           (24.28, 198.21)], DARK_STEEL, 4.37, -.05, .38)
    plate([(14.24, 192.44), (21.33, 186.18), (28.45, 191.8), (28.81, 202.75),
           (23.25, 209.65), (17.97, 211.68), (13.25, 206.0), (13.05, 199.05)],
          SEAM, 4.48, -.04, .46)
    shaped([(2.05, 188.31), (15.43, 188.31), (19.65, 192.13), (21.08, 195.8),
            (16.69, 196.67), (12.47, 193.38), (2.05, 195.18)],
           [(2.73, 189.02), (15.1, 189.02), (18.88, 192.47), (19.79, 195.32),
            (16.92, 195.92), (12.57, 192.69), (2.73, 194.48)],
           3.71, 4.86, [5.35, 5.42, 5.43, 5.33, 5.25, 5.32, 5.33],
           '#535e61', '#707e81')
    shaped([(30.19, 189.6), (34.92, 188.44), (35.12, 194.64), (31.37, 200.65),
            (27.83, 198.33), (27.55, 194.77)],
           [(30.61, 190.24), (34.27, 189.41), (34.37, 194.44), (31.18, 199.85),
            (28.62, 197.91), (28.32, 194.8)],
           3.65, 4.78, [5.28, 5.16, 5.15, 5.29, 5.4, 5.34],
           '#505d61', '#818c91')
    plate([(2.7, 191.45), (14.65, 191.45), (17.01, 193.15),
           (16.92, 193.49), (14.53, 191.86), (2.7, 191.86)],
          '#3d484b', 5.43, 5.26, .055)
    plate([(3.74, 188.93), (5.42, 188.93), (5.42, 192.45), (4.76, 194.15),
           (4.02, 194.27), (4.23, 192.25)], '#374347', 5.44, 5.27, .10)
    plate([(4.96, 195.0), (7.97, 194.45), (9.44, 195.76), (8.33, 199.55),
           (7.19, 199.85)], '#465153', 4.8, 4.01, .26)
    plate([(9.05, 201.73), (11.58, 195.5), (13.69, 196.0), (14.2, 200.3),
           (16.02, 202.18), (14.84, 206.19), (11.62, 205.99)],
          '#3b4649', 4.42, 2.95, .34)
    for u in (11.72, 13.1):
        plate([(u, 196.55), (u+.57, 196.95), (u+.57, 200.47), (u+.24, 201.18), (u, 200.7)],
              '#747f82', 4.77, 4.15, .13)
    for u, v, depth in ((7.03, 190.35, 5.36), (33.05, 191.0, 5.22), (15.2, 201.79, 4.35)):
        pin(u, v, depth, .35)
    edge_plate(1.77, [(-3.62, 189.3), (3.62, 189.3), (4.48, 190.37), (4.5, 193.45),
                      (3.4, 194.75), (-3.4, 194.75), (-4.5, 193.45), (-4.48, 190.37)],
               '#545e63', .29, .46, .19, direction=-1)
    edge_plate(1.77, [(-2.77, 191.06), (2.77, 191.06), (3.18, 191.54),
                      (2.77, 192.1), (-2.77, 192.1), (-3.18, 191.54)],
               '#384245', .32, .16, .09, direction=-1)
    part('Forked guard with split shoulder armor')

    plate([(15.0, 189.94), (17.06, 183.4), (22.23, 176.3), (26.36, 180.05),
           (29.51, 183.64), (30.76, 190.15), (30.43, 198.2), (27.1, 203.56),
           (23.08, 208.2), (18.81, 204.85), (15.38, 199.76), (14.62, 195.26)],
          '#292f31', 5.10, 3.93, .44)
    shaped([(16.28, 187.14), (17.41, 183.53), (22.22, 176.77), (26.02, 180.19),
            (28.74, 184.1), (29.86, 188.72), (23.58, 192.68), (21.78, 192.34)],
           [(16.96, 187.01), (18.0, 183.46), (22.28, 177.95), (25.45, 180.89),
            (28.03, 184.41), (28.86, 188.40), (23.52, 191.69), (22.17, 191.36)],
           4.41, 5.8, [6.52, 6.68, 6.60, 7.12, 6.68, 6.60, 7.40, 7.40],
           '#647172', '#89989b')
    shaped([(18.4, 186.05), (21.79, 181.9), (24.97, 184.58), (21.8, 188.55)],
           [(18.86, 186.05), (21.81, 182.44), (24.53, 184.61), (21.76, 188.03)],
           6.27, 6.69, [6.81, 6.91, 7.03, 7.13], '#6e7d7d', '#a0abaa')
    # The dark recesses were left below the cap peak and above the cheek.
    plate([(16.15, 188.9), (22.0, 192.03), (22.83, 194.14), (21.63, 195.06),
           (17.1, 192.77)], '#1d2027', 6.18, 5.0, .16)
    plate([(29.42, 188.92), (23.62, 192.08), (22.98, 194.39), (24.32, 195.06),
           (28.77, 192.66)], '#1d2027', 6.18, 5.0, .16)
    plate([(17.46, 190.27), (21.72, 192.69), (21.99, 194.02), (20.86, 193.69),
           (18.07, 192.14)], '#bf3632', 6.32, 6.02, .12)
    plate([(28.16, 190.26), (24.13, 192.72), (23.88, 194.00), (24.95, 193.69),
           (27.65, 192.17)], '#bf3632', 6.32, 6.02, .12)
    plate([(17.98, 190.96), (21.41, 192.91), (21.55, 193.67), (18.48, 192.15)],
          '#ff3a4a', 6.35, 6.25, .06, mat='glow_red')
    plate([(27.68, 190.96), (24.44, 192.91), (24.3, 193.67), (27.25, 192.15)],
          '#ff3a4a', 6.35, 6.25, .06, mat='glow_red')

    shaped([(15.28, 191.46), (18.42, 193.05), (21.82, 197.12), (21.33, 203.36),
            (19.27, 205.15), (15.5, 200.08), (14.77, 195.57)],
           [(16.04, 192.61), (18.05, 193.77), (21.11, 197.49), (20.65, 203.0),
            (19.35, 204.13), (16.18, 199.81), (15.53, 195.57)],
           4.55, 5.35, [6.38, 6.47, 6.37, 6.22, 5.89, 5.98, 6.02],
           '#525f61', '#7c898b')
    shaped([(30.24, 191.64), (27.18, 193.15), (24.2, 197.38), (24.23, 203.29),
            (26.49, 204.61), (30.36, 199.46), (30.97, 194.87)],
           [(29.7, 192.69), (27.45, 193.82), (24.92, 197.62), (24.92, 202.92),
            (26.34, 203.62), (29.64, 199.24), (30.2, 194.93)],
           4.55, 5.33, [6.24, 6.43, 6.48, 6.25, 5.86, 5.99, 5.99],
           '#525f61', '#7c898b')
    shaped([(22.96, 191.64), (24.37, 194.77), (25.48, 197.4), (24.64, 203.84),
            (23.06, 207.48), (21.39, 203.88), (20.25, 197.48), (21.3, 194.94)],
           [(22.96, 192.6), (23.87, 195.22), (24.65, 197.6), (24.04, 203.6),
            (23.06, 206.27), (22.02, 203.6), (21.0, 197.65), (21.89, 195.31)],
           4.92, 5.91, [7.56, 7.78, 7.42, 7.15, 6.66, 7.15, 7.44, 7.77],
           '#566769', '#8d9c9e')
    for u, v, depth in ((18.0, 199.15, 6.22), (28.36, 198.4, 6.22)):
        pin(u, v, depth, .33)
    part('Mechanized skull with recessed red optics')

    # Faceted poly-carbon lamellae turn completely around the compressed palm
    # profile. Their dark seams expose the rubber beneath, all the way round.
    ring_profile = ((-.77, 1), (.72, 1), (1, .54), (1, -.54),
                    (.72, -1), (-.77, -1), (-1, -.74), (-1, .74))

    def grip_at(v, u, x, skew=.47):
        axis = w.art.gx + .019 * (v - w.art.gy)
        return w.at(axis + u, v + u * skew, x)

    def grip_ring(v, width, depth, skew=.47):
        return [grip_at(v, u * width, x * depth, skew) for u, x in ring_profile]

    def grip_rib(v, width, depth, face_color, edge):
        stations = ((v, width-.32, depth-.27), (v+.39, width, depth),
                    (v+3.88, width, depth), (v+4.45, width-.36, depth-.21))
        vertices = [point for station in stations for point in grip_ring(*station)]
        span = len(ring_profile)
        faces, colors = [], []

        def face(indices, color):
            faces.append(indices)
            colors.append(color)

        for row in range(len(stations) - 1):
            for col in range(span):
                if row == 1 and col in (0, 4):
                    continue
                a = row * span + col
                b = row * span + (col + 1) % span
                color = (edge, face_color, '#363c3a')[row] if col in (0, 4) else '#494e4b'
                face([a, b, b+span, a+span], color)

        pocket = ((-.57, .24), (.04, .25), (.30, .67), (-.46, .77))
        floor = ((-.50, .32), (0, .33), (.17, .61), (-.40, .67))
        for side, left, right in ((1, 0, 1), (-1, 5, 4)):
            surround = [span+left, span+right, 2*span+right, 2*span+left]
            lip, recess = [], []
            for coords, x, indices in ((pocket, depth, lip), (floor, depth-.28, recess)):
                for u, h in coords:
                    indices.append(len(vertices))
                    vertices.append(grip_at(v + .39 + 3.49 * h, width * u, side * x))
            for k in range(4):
                j = (k + 1) % 4
                face([surround[k], surround[j], lip[j], lip[k]], face_color)
                face([lip[k], lip[j], recess[j], recess[k]],
                     ('#282e2c', '#333936', '#5a615d', '#4a534e')[k])
            face(recess, '#282d2b')
        face(list(range(span))[::-1], RUBBER)
        face(list(range(3 * span, 4 * span)), RUBBER)
        K.R.closed_solid(vertices, faces, colors, 'armor', '', False)

    core_sections = [(204.0, 4.85, 3.4), (209.0, 4.69, 4.35), (215.6, 3.84, 4.01),
                     (224.0, 4.68, 4.3), (237.9, 4.59, 4.39), (244.5, 4.39, 4.22)]
    K.solid([grip_ring(*section) for section in core_sections], [RUBBER], mat='rubber')
    K.solid([grip_ring(206.8, 4.9, 4.35), grip_ring(208.15, 4.94, 4.5),
             grip_ring(212.5, 4.23, 4.46), grip_ring(213.4, 4.08, 4.22)],
            ['#474c48', '#5f6460', '#3b4240', '#5f6460'], mat='steel')
    for i, (v, width, depth) in enumerate(((213.5, 4.23, 4.42), (218.45, 4.56, 4.64),
                                           (223.4, 5.12, 4.76), (228.35, 5.2, 4.78),
                                           (233.3, 5.14, 4.78), (238.25, 5.01, 4.65))):
        face_color = ('#404643', '#484e4b')[i % 2]
        edge = ('#626962', '#5a625c', '#6e736c')[i % 3]
        grip_rib(v, width, depth, face_color, edge)
        h = v + 1.76
        lateral = .49 * width
        u = w.art.gx + .019 * (h - w.art.gy) + lateral
        pin(u, h + .47 * lateral, depth, .44, '#262d2a', '#737970')
    heel = w.art.gx - 4.89
    edge_plate(heel, [(-2.4, 219.52), (-1.42, 218.65), (1.42, 218.65), (2.4, 219.52),
                      (3.0, 224.15), (3.0, 239.33), (1.86, 242.81), (-1.86, 242.81),
                      (-3.0, 239.33), (-3.0, 224.15)],
               '#3a413e', .74, 1.97, .26, 'armor', direction=-1)
    for v in (222.8, 229.25, 235.7):
        edge_plate(heel, [(-1.85, v), (1.85, v), (2.13, v+.41),
                          (1.74, v+.91), (-1.74, v+.91), (-2.13, v+.41)],
                   '#5a645d', .84, .25, .10, 'armor', direction=-1)
    part('Diagonally segmented poly-carbon grip')

    pommel = [grip_ring(242.73, 4.69, 4.44), grip_ring(243.54, 5.13, 4.68, .43),
              grip_ring(246.65, 4.89, 4.56, .64), grip_ring(247.55, 4.16, 3.89, .68)]
    K.solid(pommel, ['#444b47', '#646c65', '#3b423e', '#646c65'], mat='steel')
    axis = w.art.gx + .019 * (247 - w.art.gy)
    plate([(axis-3.61, 244.06), (axis-.82, 245.04), (axis+2.68, 247.4), (axis+2.77, 248.6),
           (axis+.15, 247.32), (axis-3.46, 245.11)], '#28322e', 4.68, 4.18, .16)
    u = axis + 1.36
    pin(u, 246.0, 4.63, .47, '#29322d', '#747c74')
    part('Slant-cut impact pommel')
