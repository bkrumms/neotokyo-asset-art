"""Render the archived and current editable helmets looking in the direction of their icons."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def portrait(folder, yaw, pitch, stem="icon-angle"):
    master = folder / "candidate.blend"
    image = folder / (stem + ".png")
    stamp = folder / (stem + ".json")
    inputs = dict(blend=digest(master), yaw=yaw, pitch=pitch, script=digest(Path(__file__)))
    if stamp.exists() and image.exists() and json.loads(stamp.read_text()) == dict(inputs, image=digest(image)):
        return
    bpy.ops.wm.open_mainfile(filepath=str(master), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    camera = scene.camera
    corners = [o.matrix_world @ Vector(p) for o in scene.objects if o.type == 'MESH' for p in o.bound_box]
    lo, hi = [Vector([op(v[k] for v in corners) for k in range(3)]) for op in (min, max)]
    a, b = map(math.radians, (yaw, pitch))
    direction = Vector((math.sin(a)*math.cos(b), -math.cos(a)*math.cos(b), math.sin(b)))
    camera.location = (lo+hi)/2 + direction*5
    # A vertical camera needs an explicit roll to keep the plan facing left.
    camera.rotation_euler = (0, 0, a) if pitch == 90 else (-direction).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    transform = camera.matrix_world.inverted()
    points = [transform @ o.matrix_world @ v.co for o in scene.objects if o.type == 'MESH' for v in o.data.vertices]
    extents = [(min(v[k] for v in points), max(v[k] for v in points)) for k in range(2)]
    camera.data.ortho_scale = 1.11 * max(y-x for x, y in extents)
    camera.location += camera.matrix_world.to_quaternion() @ Vector((*[(x+y)/2 for x,y in extents], 0))
    scene.render.filepath = str(image)
    bpy.ops.render.render(write_still=True)
    assert digest(master) == inputs["blend"]
    stamp.write_text(json.dumps(dict(inputs, image=digest(image))))


root = Path(__file__).resolve().parents[1] / 'work'
plan_only = '--plan-only' in sys.argv
selected = {arg for arg in sys.argv[sys.argv.index('--')+1:] if arg.startswith('helm-')} if '--' in sys.argv else set()
for name, yaw, pitch in [('helm-22', -34, 6), ('helm-6', -38, 9), ('helm-50', -43, 3),
                         ('helm-13', -53, 7), ('helm-14', -52, 6), ('helm-31', -38, 1),
                         ('helm-10', -45, 3), ('helm-37', -43, 2),
                         ('helm-46', -26, 3), ('helm-39', -38, 3), ('helm-54', -35, 4),
                         ('helm-19', -43, -21), ('helm-53', -43, 4), ('helm-38', -39, 3)]:
    if selected and name not in selected:
        continue
    if plan_only and name != 'helm-22':
        continue
    job = root / (name + '-astra-xhigh')
    archive = job / {'helm-6': 'before-cover', 'helm-22': 'before-fins',
                     'helm-50': 'before-grille'}.get(name, 'first')
    has_archive = (archive / 'candidate.blend').exists()
    if not plan_only and has_archive:
        portrait(archive, yaw, pitch)
    if '--first' not in sys.argv:
        if (job/'busy').exists() or not (job/'result.json').exists():
            print("Still rendering", name)
            continue
        current = json.loads((job/'result.json').read_text())['signature']['inputs']
        if current['design.py'] != digest(job/'design.py') or current['candidate.blend'] != digest(job/'candidate.blend'):
            print("Waiting for an updated build", name)
            continue
        if has_archive and current['candidate.blend'] == digest(archive/'candidate.blend'):
            print("No new master yet", name)
            continue
        if not plan_only:
            portrait(job, yaw, pitch)
        if name == 'helm-22':
            portrait(job, 90, 90, 'fin-plan')
