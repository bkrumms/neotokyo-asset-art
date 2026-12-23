"""A separate background Blender process per job. Keep all writes inside the job directory."""
import json
import math
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import bpy
from mathutils import Vector

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import kitx as K
from kitx import R
import weapons

# The Ranger library provides beveled polygon panels, contoured lofts and Citizen joints.
A = SimpleNamespace(**runpy.run_path(str(TOOLS / 'concepts/cloth-52/build.py')))


def shell(rows, color, thickness, bone='', mat='helm', smooth=True):
    """A curved patch, closed around the perimeter. Thickness is a game-space offset or function."""
    nr, nc = len(rows), len(rows[0])
    assert nr > 1 and nc > 1 and all(len(row) == nc for row in rows)
    outer = [Vector(p) for row in rows for p in row]
    n = len(outer)
    inner = [p + Vector(thickness(p) if callable(thickness) else thickness) for p in outer]
    faces = []
    for r in range(nr-1):
        for c in range(nc-1):
            k = r*nc+c
            face = [k,k+1,k+1+nc,k+nc]
            faces.extend([face, [i+n for i in reversed(face)]])
    rim = list(range(nc)) + list(range(2*nc-1,n,nc)) + list(range(n-2,n-nc-1,-1)) + list(range(n-2*nc,0,-nc))
    for i, j in zip(rim, rim[1:]+rim[:1]):
        faces.append([i,j,j+n,i+n])
    # Consistent outward normals even for a mirrored side.
    import bmesh
    bm = bmesh.new()
    verts = [bm.verts.new(p) for p in outer+inner]
    for f in faces:
        bm.faces.new([verts[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    v, f, _ = R.from_bmesh(bm)
    bm.free()
    R.piece(v,f,color,mat,bone,smooth)


def review_lighting(scene, pieces, kind):
    # Reuse the approved suit lights. Reframe to each object without changing its scale.
    A.studio(scene)
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(v) for o in pieces for v in o.bound_box]
    low, high = [Vector([op(v[k] for v in corners) for k in range(3)]) for op in (min,max)]
    center = (low+high)/2
    for ob in scene.objects:
        if ob.type == 'LIGHT':
            ob.location += center-Vector((0,0,.88))
    width, depth, height = high-low
    cam = scene.camera
    cam.data.ortho_scale = max(height*1.22, math.hypot(width,depth)*1.09)
    scene.render.resolution_x = scene.render.resolution_y = 900
    if kind == 'cloth':
        scene.render.resolution_x, scene.render.resolution_y = 840, 1060
        cam.data.ortho_scale = max(height*1.15, math.hypot(width,depth)*1.37)

    def aim(yaw, pitch):
        a, p = math.radians(yaw + (90 if kind == 'weapon' else 0)), math.radians(pitch)
        delta = Vector((math.sin(a)*math.cos(p),-math.cos(a)*math.cos(p),math.sin(p)))*5
        cam.location = center+delta
        cam.rotation_euler = (-delta).to_track_quat('-Z','Y').to_euler()
        for area in bpy.context.screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location, view.view_rotation = center, cam.rotation_euler.to_quaternion()
                view.view_distance = cam.data.ortho_scale*1.25
    aim(30,8)
    return aim


def run(folder, draft):
    spec = json.loads((folder/'job.json').read_text(encoding='utf8'))
    key, name = spec['key'], spec['name']
    kind, index = key.split('/')
    K.reset()
    R.GAME_LIFT = 1.14
    scene = bpy.context.scene
    scene.name = name
    rig = R.armature('Citizen',1) if kind == 'cloth' else None
    pieces = []
    def part(label, morph=None):
        batch = R.take()
        assert batch, 'Empty part '+label
        if rig:
            for _, _, _, _, weights, _ in batch:
                for w in weights:
                    assert w and all(b in rig.data.bones for b in w) and abs(sum(w.values())-1)<.001, (label,w)
        obj = K.make_object(label,batch,rig)
        if morph is not None:
            obj['morph'] = json.dumps(morph)
        pieces.append(obj)
        return obj

    design = runpy.run_path(str(folder/'design.py'))
    covers = design['COVERS']
    assert covers in {'helm':('head','hair',None), 'cloth':('suit','torso','legs'), 'weapon':(None,)}[kind]
    w = weapons.make(index) if kind=='weapon' and index in weapons.CLASS else None
    design['model'](K, A, shell, part, w)
    assert not R.PIECES, 'Call part(label) after the last assembly'
    assert pieces, 'Design emitted no geometry'
    if covers:
        (rig or pieces[0])['covers'] = covers
    if rig:
        rig['bare'] = True
        rig.show_in_front = False
    bpy.context.view_layer.update()
    if not draft:
        bpy.ops.object.select_all(action='DESELECT')
        # Join copies for a low draw count. Preserve the separated editable assemblies.
        copies = []
        for obj in pieces:
            if 'morph' in obj:
                obj.select_set(True)
                continue
            copy = obj.copy()
            copy.data = obj.data.copy()
            scene.collection.objects.link(copy)
            copies.append(copy)
        if copies:
            for obj in pieces:
                obj.select_set(False)
            for obj in copies:
                obj.select_set(True)
            bpy.context.view_layer.objects.active = copies[0]
            if len(copies)>1:
                bpy.ops.object.join()
            copies[0].name = name
        for obj in pieces:
            if 'morph' in obj:
                obj.select_set(True)
        if rig:
            rig.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(folder/'candidate.glb'), export_format='GLB',
            use_selection=True, use_active_scene=True, export_extras=True, export_animations=False)
        if copies:
            bpy.data.objects.remove(copies[0],do_unlink=True)
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = rig or pieces[0]
    aim = review_lighting(scene,pieces,kind)
    scene.render.filepath = '//hero.png'
    if draft:
        scene.cycles.samples = 3
        scene.render.resolution_percentage = 50
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/'candidate.blend'),compress=True)
    for file,yaw,pitch in [('front',0,0),('profile',90,0),('rear',180,0),('hero',30,8)]:
        aim(yaw,pitch)
        scene.render.filepath = str(folder/(('draft-' if draft else '')+file+'.png'))
        bpy.ops.render.render(write_still=True)
    print('WORKSHOP', key, len(pieces), 'assemblies', covers)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    run(Path(args[0]), '--draft' in args)
