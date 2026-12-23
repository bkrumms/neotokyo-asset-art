"""Gameplay fitting of the approved weapon. See the source for sheet measurements.
Extend the luminous green field inside the jaws preserving the bevel at the last .057.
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

    def assemble(label):
        obj = part(label)
        # The bench maps game +Y to Blender +Z before returning each assembly.
        for vertex in obj.data.vertices:
            h = vertex.co.z
            u = max(0, min(1, (h - 0.3) / (1.23 - 0.3)))
            vertex.co.z = h + u * added
        obj.data.update()
        obj['meleeStyle'] = spec['style']
        return obj

    source['model'](K, A, shell, assemble, w)
