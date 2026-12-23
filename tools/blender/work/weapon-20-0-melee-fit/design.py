"""One-handed Sword of Masters. The new centered counterweight echoes the
winged guard's cobalt feathers and gold lozenge. Keep the fitted grip and
blade, replacing the angled end from the original portrait.

Section                Y         half span Z   half depth X
Wrap ferrule         -.116          .047          .047
Flared shoulders     -.159          .075          .054
Faceted heel         -.199          .041          .037
Axial terminal       -.220          .012          .011
"""
import json
from pathlib import Path
from runpy import run_path

COVERS = None


def pommel(K, A, part):
    dark, blue, mid, rim = '#14294f', '#20457e', '#345e9b', '#668cc3'
    # The tang enters the socket below the last turn of the wrap. The
    # narrow gilt line sits between two rolled edges, clear of the hand.
    def collar(a, b, ra, rb, color, edge, mat='steel'):
        K.rod((0,a,0), (0,b,0), ra, rb, color, segments=16, mat=mat,
              bevel=.0014, edge=edge)
    collar(-.132,-.107,.044,.044,dark,mid)
    collar(-.117,-.109,.048,.046,blue,rim)
    collar(-.124,-.116,.047,.048,'#cf963f','#ffdc92','gold')
    collar(-.132,-.123,.050,.047,blue,rim)

    # Twelve planes, with broad seats on both faces for the central jewel.
    # The fluted shoulders turn inward to a short, chamfered end on axis.
    outline = [(1,-.46),(1,.46),(.72,.81),(.28,1),(-.28,1),(-.72,.81),
               (-1,.46),(-1,-.46),(-.72,-.81),(-.28,-1),(.28,-1),(.72,-.81)]
    sections = [(-.128,.043,.040),(-.138,.055,.045),(-.155,.073,.054),
                (-.164,.075,.054),(-.178,.065,.052),(-.199,.041,.037),
                (-.216,.018,.017),(-.220,.012,.011)]
    K.solid([[(u*x,y,v*z) for u,v in outline] for y,z,x in sections],
            [dark,blue,mid,blue,dark,mid]*2,mat='steel')
    part('Gilt ferrule and centered faceted counterweight')

    # Paired reliefs sweep up from the lower point like the blades of the
    # crossguard. Follow the changing slope of the cap on both axes.
    def surface(z,y):
        for (a,w,d),(b,v,e) in zip(sections,sections[1:]):
            if b <= y <= a:
                t = (y-a)/(b-a)
                u = abs(z)/(w+(v-w)*t)
                slope = max(0,(u-.46)*.28/.35,(u-.81)*.44/.19+.28)
                return (d+(e-d)*t)*(1-slope)
        raise ValueError(y)

    for s in (-1,1):
        def face(z,y,h):
            return (s*(surface(z,y)+h),y,z)

        for wing in (-1,1):
            for offset,width,color in [(0,.015,mid),(.019,.012,blue)]:
                rings=[]
                # Include the heel and shoulder breaks in the relief itself.
                # Otherwise the convex cap cuts through the tapered flutes.
                for y,z,k in [(-.206,.003,.065),(-.199,.008,.27),(-.191,.014,.52),
                              (-.178,.024,.87),(-.164,.0295,1),(-.155,.032,.95),
                              (-.152,.034,.88),(-.144,.043,.10)]:
                    z += offset*k
                    rings.append([face(wing*(z+width*k*u),y,h*k)
                                  for u,h in [(-.5,.001),(-.28,.006),(.36,.004),
                                              (.5,-.001),(.39,-.007),(-.45,-.007)]])
                K.solid(rings,[rim,color,blue,dark,dark,dark],mat='steel')

        kite=[(0,-.133),(.021,-.157),(0,-.193),(-.021,-.157)]
        A.panel(face,kite,blue,'',top=.006,thick=.014,b=.002,mat='steel',edge=rim)
        stone=[(0,-.140),(.014,-.157),(0,-.181),(-.014,-.157)]
        verts=[face(z,y,.006) for z,y in stone]+[face(0,-.157,.016),face(0,-.157,-.006)]
        triangles=[(i,(i+1)%4,j) for j in (4,5) for i in range(4)]
        K.R.closed_solid(verts,triangles,['#ffd68a','#db9438','#a45a20','#f0b751']*2,
                         'gold','none',False)
    part('Paired cobalt flutes and inset amber kites')


def model(K, A, shell, part, w):
    here = Path(__file__).resolve().parent
    job = json.loads((here/'job.json').read_text(encoding='utf8'))
    source = run_path(str(here.parent/job['geometrySource']/'design.py'))
    spec = job['melee']
    added = (spec['tip'] - spec['guard']) * (spec['factor'] - 1)
    fitted = []

    def assemble(label):
        if label == 'Blue spiral-wrapped grip and swept steel pommel':
            # Only the last solid in this assembly is the old bent tip.
            points = K.R.PIECES[-1][0]
            assert any(abs(p.y+.22)<1e-5 and abs(p.z+.067)<1e-5 for p in points)
            K.R.PIECES.pop()
            label = 'Spiral-wrapped one-hand grip and through tang'
        obj = part(label)
        # The bench maps game +Y to Blender +Z before returning each assembly.
        for vertex in obj.data.vertices:
            h = vertex.co.z
            u = max(0, min(1, (h - 0.81) / (1.52 - 0.81)))
            vertex.co.z = h + u * added - spec['shorten'] * max(0, min(1, (h + .10) / .44))
        obj.data.update()
        obj['meleeStyle'] = spec['style']
        fitted.append(obj)
        return obj

    source['model'](K, A, shell, assemble, w)
    # The original writes its grip hint after assemble returns.
    for obj in fitted:
        if 'supportGrip' in obj:
            del obj['supportGrip']
    pommel(K, A, part)
