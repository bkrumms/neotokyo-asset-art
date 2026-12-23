"""Street Sword, second fitting. Retain the signed pilot's 252 px construction.
Guard v193, palm v228, edge shoulder v16. Uniform 1.30-unit art scale
keeps the diagonal blade stripes, three windows and skull guard in register.
The original and Grok detail views establish the shared cross section.
"""
import json
from pathlib import Path
from runpy import run_path

COVERS = None

def model(K, A, shell, part, w):
    here = Path(__file__).resolve().parent
    job = json.loads((here/'job.json').read_text(encoding='utf8'))
    pilot = run_path(str(here.parent/job['geometrySource']/'design.py'))
    w.s = job['length']/247.8

    def assemble(name):
        obj = part(name)
        obj['carryRoll'] = 1.65
        return obj

    pilot['model'](K, A, shell, assemble, w)
