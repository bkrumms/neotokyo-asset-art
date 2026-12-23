"""Gameplay fitting of the approved weapon. See the source for sheet measurements.
Remove the second hand span in the wrap, bringing the winged guard and crest .20 closer to the palm. Extend the steel above the triangles.
"""
import json
from pathlib import Path
from runpy import run_path

COVERS = None


def model(K, A, shell, part, w):
    here = Path(__file__).resolve().parent
    job = json.loads((here/'job.json').read_text(encoding='utf8'))
    source = run_path(str(here.parent/job['geometrySource']/'design.py'))
    spec = job['melee']
    added = (spec['tip'] - spec['guard']) * (spec['factor'] - 1)
    fitted = []

    def assemble(label):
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
