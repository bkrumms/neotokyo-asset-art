"""Gameplay fitting of the approved weapon. See the source for sheet measurements.
Keep the mechanical skull, fork and three sockets. Space the diagonal bands above the cassette while preserving the clipped point.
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
    w.s = 1.30 / 247.8

    def assemble(label):
        obj = part(label)
        # The bench maps game +Y to Blender +Z before returning each assembly.
        for vertex in obj.data.vertices:
            h = vertex.co.z
            u = max(0, min(1, (h - 0.46) / (1.06 - 0.46)))
            vertex.co.z = h + u * added
        obj.data.update()
        obj['meleeStyle'] = spec['style']
        obj['carryRoll'] = 1.65
        return obj

    source['model'](K, A, shell, assemble, w)
