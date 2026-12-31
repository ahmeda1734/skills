"""Blender files of a low-poly pack become GLB: real metres, feet on the ground, nose towards +Z, every clip kept.

  python blend_to_glb.py SRC DEST Cow=1.5 Cat=0.3:-90 ...

SRC: a folder that is searched for .blend files. NAME=HEIGHT[:TURN]: the file name, its standing height in metres, and by
how many degrees to turn it when its nose looks elsewhere. Files without a height are named and left out. Wants `bpy`
(pip install bpy). Scripts inside the .blend files are not run. For files with one mesh, on bones or not, and plain colours.
"""
import glob, math, os, sys

COLOURED = ('BSDF_DIFFUSE', 'BSDF_GLOSSY', 'BSDF_PRINCIPLED')


def plain(material):
    """The same colour in a material that glTF knows."""
    colour = list(material.diffuse_color)
    if material.node_tree:
        for node in material.node_tree.nodes:
            if node.type in COLOURED: colour = list(node.inputs[0].default_value)
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    end, body = tree.nodes.new('ShaderNodeOutputMaterial'), tree.nodes.new('ShaderNodeBsdfPrincipled')
    tree.links.new(body.outputs[0], end.inputs[0])
    for name, value in (('Base Color', colour), ('Roughness', .9), ('Metallic', 0)): body.inputs[name].default_value = value


def convert(bpy, source, dest, height, turn):
    bpy.ops.wm.open_mainfile(filepath=source, use_scripts=False)
    name = os.path.splitext(os.path.basename(source))[0]
    for material in bpy.data.materials: plain(material)
    mesh = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    bones = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    mesh.name = mesh.data.name = name
    for modifier in list(mesh.modifiers):
        if modifier.type == 'SUBSURF': mesh.modifiers.remove(modifier)   # it would lose the low-poly look and cost triangles
    for o in list(bpy.data.objects):
        if o not in (mesh, bones): bpy.data.objects.remove(o)
    if bones:
        bones.name = name + 'Rig'
        if bones.animation_data:
            bones.animation_data.action = None
            for track in list(bones.animation_data.nla_tracks): bones.animation_data.nla_tracks.remove(track)
        for bone in bones.pose.bones: bone.matrix_basis.identity()
    bpy.context.view_layer.update()
    shown = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    points = [shown.matrix_world @ v.co for v in shown.to_mesh().vertices]
    low, high = ([edge(p[i] for p in points) for i in range(3)] for edge in (min, max))
    k, angle = height / (high[2] - low[2]), math.radians(turn)
    root = bpy.data.objects.new(name + 'Root', None)
    bpy.context.scene.collection.objects.link(root)
    (bones or mesh).parent = root
    x, y = -(low[0] + high[0]) / 2 * k, -(low[1] + high[1]) / 2 * k
    root.scale, root.rotation_euler = (k, k, k), (0, 0, angle)
    root.location = (x * math.cos(angle) - y * math.sin(angle), x * math.sin(angle) + y * math.cos(angle), -low[2] * k)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.join(dest, name.lower() + '.glb'), export_format='GLB', export_animation_mode='ACTIONS',
                              export_force_sampling=True, export_optimize_animation_size=True, export_extras=False, export_cameras=False, export_lights=False)
    print(name, 'x'.join(f'{(h - l) * k:.2f}' for l, h in zip(low, high)), ' '.join(a.name for a in bpy.data.actions))


def main(args):
    if len(args) < 3 or not all('=' in a for a in args[2:]): print(__doc__); return 2
    import bpy
    source, dest = args[:2]
    wanted = {name: (value.split(':') + ['0'])[:2] for name, value in (a.split('=') for a in args[2:])}
    os.makedirs(dest, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(glob.escape(source), '**', '*.blend'), recursive=True)):
        name = os.path.splitext(os.path.basename(path))[0]
        if name in wanted: convert(bpy, path, dest, *map(float, wanted[name]))
        else: print(f'{name}: left out, no height given')
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
