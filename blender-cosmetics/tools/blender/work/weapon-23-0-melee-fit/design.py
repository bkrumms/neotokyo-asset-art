"""Gameplay fitting of the approved weapon. See the source for sheet measurements.
The scroll collar ends at .526 and plates at 1.124. Add .607 in the plain steel above the plates and move the point grind intact.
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
            u = max(0, min(1, (h - 1.13) / (1.5 - 1.13)))
            vertex.co.z = h + u * added
        obj.data.update()
        obj['meleeStyle'] = spec['style']
        return obj

    source['model'](K, A, shell, assemble, w)
