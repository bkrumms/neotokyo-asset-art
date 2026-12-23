"""Buster Sword. The original icon's end runs from (16,64) to (66,0).
The long corner is on the dark spine. Preserve the steel facets, oxblood
wrap, gold collar at .526 and twin stones from the first fitting.
"""
import json
from pathlib import Path
from runpy import run_path

COVERS = None


def diagonal_grind(K, height):
    # Keep the original blade up to its last nine-sided section. Strip only
    # the fan of triangles that used to converge at the center of the blade.
    [(points, faces, colors, _, _, _)] = K.R.take()
    apex = max(range(len(points)), key=lambda i: points[i].y)
    assert apex == len(points)-1 and abs(points[apex].y-1.74) < .00001
    verts = list(points[:-1])
    sides, finish = map(list, zip(*((f,c) for f,c in zip(faces,colors) if apex not in f)))
    shoulder = [i for i,p in enumerate(verts) if abs(p.y-1.50) < .00001]
    assert len(shoulder) == 9
    spine = max(verts[i].z for i in shoulder)
    # Cut one plane across the full width. Continue the ridges into a
    # polished bevel, then bring both sides together at a narrow silver edge.
    edge = {}
    strips = []
    for i in shoulder:
        x, _, z = verts[i]
        end = height - (spine-z) * 64/50
        verts[i] = (x, end - .103, z)
        hone = len(verts)
        verts.append((x*.18, end-.016, z))
        if z not in edge:
            edge[z] = len(verts)
            verts.append((0, end, z))
        strips.append((i, hone, edge[z]))
    assert len(edge) == 5
    for a,b in zip(strips, strips[1:]+strips[:1]):
        for band, color in enumerate(('#aabdc7','#e7f1f4')):
            face = [a[band],b[band],b[band+1],a[band+1]]
            sides.append(list(dict.fromkeys(face)))
            finish.append(color)
    K.R.closed_solid(verts, sides, finish, 'steel', 'none', False)


def model(K, A, shell, part, w):
    here = Path(__file__).resolve().parent
    job = json.loads((here/'job.json').read_text(encoding='utf8'))
    source = run_path(str(here.parent/job['geometrySource']/'design.py'))
    spec = job['melee']
    added = (spec['tip'] - spec['guard']) * (spec['factor'] - 1)

    def assemble(label):
        if label == 'Continuous angled steel blade and ground cutting edge':
            diagonal_grind(K, spec['tip'] + added)
            label = 'Angled steel blade with a double-beveled diagonal end'
        obj = part(label)
        obj['meleeStyle'] = spec['style']
        return obj

    source['model'](K, A, shell, assemble, w)
