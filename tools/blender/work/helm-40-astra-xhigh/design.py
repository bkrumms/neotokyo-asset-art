"""Gilded Skull. Use the Chrome Skull assembly with gold reflections on the metal."""
import json
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location

folder = Path(__file__).resolve().parent
source = json.loads((folder / 'job.json').read_text(encoding='utf8'))['geometrySource']
spec = spec_from_file_location('skull', folder.parent / source / 'design.py')
skull = module_from_spec(spec)
spec.loader.exec_module(skull)
COVERS = skull.COVERS

# Preserve the black socket liners, seals, enamel and ruby optics.
skull.SHADE, skull.GUN, skull.NAVY = '#493016', '#714315', '#955916'
skull.STEEL, skull.BLUE, skull.ICE = '#b57a21', '#d99f2b', '#efbc42'
skull.PALE, skull.GLINT, skull.WHITE = '#ffdb69', '#fff1a4', '#fffadf'
model = skull.model
