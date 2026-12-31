#!/usr/bin/env python3
"""Look at, repair and check GLB models. Needs nothing installed.

  models.py list [SECTION]          name, width x height x depth in metres, triangles, size, clips
  models.py find WORD ...           the same, for every model whose name holds one of the words
  models.py fix SRC DEST [--srgb]   one GLB or a folder of them: pictures packed in, metal off where nothing
                                    needs it; --srgb: base colours were written as screen colours, make them linear
  models.py check [FOLDER]          silent and 0 when every GLB is whole, stands alone and is not bare metal
"""
import json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, '..', 'models')
MIME = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}


def read(path):
    with open(path, 'rb') as f: b = f.read()
    if len(b) < 20 or b[:4] != b'glTF': raise ValueError('not a GLB')
    version, total = struct.unpack('<II', b[4:12])
    if version != 2 or total != len(b): raise ValueError('cut off or not version 2')
    at, parts = 12, {}
    while at < total:
        size, kind = struct.unpack('<II', b[at:at + 8])
        parts[kind] = b[at + 8:at + 8 + size]
        at += 8 + size
    return json.loads(parts[0x4E4F534A]), parts.get(0x004E4942, b'')


def write(path, doc, data):
    text = json.dumps(doc, separators=(',', ':'), ensure_ascii=False).encode()
    text += b' ' * (-len(text) % 4)
    data += b'\0' * (-len(data) % 4)
    body = struct.pack('<II', len(text), 0x4E4F534A) + text
    if data: body += struct.pack('<II', len(data), 0x004E4942) + data
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 12 + len(body)) + body)


def times(a, b): return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]


def local(node):
    if 'matrix' in node: return node['matrix']
    x, y, z, w = node.get('rotation', (0, 0, 0, 1))
    s, t = node.get('scale', (1, 1, 1)), node.get('translation', (0, 0, 0))
    r = [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 2 * (x * y - z * w), 1 - 2 * (x * x + z * z),
         2 * (y * z + x * w), 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]
    return [r[0] * s[0], r[1] * s[0], r[2] * s[0], 0, r[3] * s[1], r[4] * s[1], r[5] * s[1], 0,
            r[6] * s[2], r[7] * s[2], r[8] * s[2], 0, *t, 1]


def measure(doc, data):
    """The box around the model in its rest pose, and its triangles."""
    nodes, acc, world = doc['nodes'], doc['accessors'], {}

    def walk(i, above):
        world[i] = times(above, local(nodes[i]))
        for child in nodes[i].get('children', ()): walk(child, world[i])
    unit = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    for root in doc['scenes'][doc.get('scene', 0)]['nodes']: walk(root, unit)
    low, high, triangles = [1e9] * 3, [-1e9] * 3, 0
    for i, m in world.items():
        node = nodes[i]
        if 'mesh' not in node: continue
        if 'skin' in node:  # a body on bones ignores its own place and follows the bones
            skin = doc['skins'][node['skin']]
            bind = acc[skin['inverseBindMatrices']]
            view = doc['bufferViews'][bind['bufferView']]
            start = view.get('byteOffset', 0) + bind.get('byteOffset', 0)
            m = times(world[skin['joints'][0]], struct.unpack('<16f', data[start:start + 64]))
        for part in doc['meshes'][node['mesh']]['primitives']:
            place = acc[part['attributes']['POSITION']]
            triangles += (acc[part['indices']] if 'indices' in part else place)['count'] // 3
            a, b = place['min'], place['max']
            for corner in range(8):
                p = [(b if corner >> k & 1 else a)[k] for k in range(3)] + [1]
                for k in range(3):
                    v = sum(m[c * 4 + k] * p[c] for c in range(4))
                    low[k], high[k] = min(low[k], v), max(high[k], v)
    return low, high, triangles


def fix(source, dest, srgb):
    doc, data = read(source)
    for image in doc.get('images', ()):
        if 'uri' not in image or image['uri'].startswith('data:'): continue
        path = os.path.normpath(os.path.join(os.path.dirname(source), image.pop('uri')))
        with open(path, 'rb') as f: picture = f.read()
        data += b'\0' * (-len(data) % 4)
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(picture)})
        image.update(bufferView=len(doc['bufferViews']) - 1, mimeType=MIME[os.path.splitext(path)[1].lower()])
        data += picture
    if data: doc['buffers'][0]['byteLength'] = len(data)
    used = {name for m in doc.get('materials', ()) for name in m.get('extensions', ())}
    for m in doc.get('materials', ()):
        look = m.setdefault('pbrMetallicRoughness', {})
        if 'metallicRoughnessTexture' not in look: look['metallicFactor'] = 0
        if srgb and 'baseColorFactor' in look:
            c = look['baseColorFactor']
            look['baseColorFactor'] = [round(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4, 5) for v in c[:3]] + c[3:]
    if 'KHR_materials_unlit' in doc.get('extensionsUsed', ()) and 'KHR_materials_unlit' not in used:
        doc['extensionsUsed'].remove('KHR_materials_unlit')
        if not doc['extensionsUsed']: del doc['extensionsUsed']
    write(dest, doc, data)


def faults(path):
    try: doc, data = read(path)
    except (ValueError, KeyError, struct.error) as e: return [str(e) or 'broken']
    said = []
    if any('uri' in i and not i['uri'].startswith('data:') for i in doc.get('images', []) + doc.get('buffers', [])):
        said.append('wants another file beside it')
    for m in doc.get('materials', ()):
        look = m.get('pbrMetallicRoughness', {})
        if look.get('metallicFactor', 1) > .5 and 'metallicRoughnessTexture' not in look and 'KHR_materials_unlit' not in m.get('extensions', ()):
            said.append(f'{m.get("name", "a material")} is bare metal: dark or black in three.js without an environment')
    needs = set(doc.get('extensionsRequired', ())) & {'KHR_draco_mesh_compression', 'EXT_meshopt_compression', 'KHR_texture_basisu'}
    if needs: said.append('needs a decoder: ' + ', '.join(sorted(needs)))
    low, high, _ = measure(doc, data)
    if not all(h > l for l, h in zip(low, high)) and max(h - l for l, h in zip(low, high)) <= 0: said.append('has no size')
    return said


def files(folder):
    return sorted(os.path.join(a, n) for a, _, names in os.walk(folder) for n in names if n.lower().endswith('.glb'))


def tell(paths):
    for path in paths:
        doc, data = read(path)
        low, high, triangles = measure(doc, data)
        clips = ' '.join(a.get('name', '?') for a in doc.get('animations', ()))
        size = ' x '.join(f'{h - l:.2f}' for l, h in zip(low, high))
        print(f'{os.path.relpath(path, MODELS)}  {size}  {triangles} tris  {os.path.getsize(path) / 1024:.0f} KB  {clips}'.rstrip())


def main(args):
    if args[:1] == ['list'] and len(args) < 3: tell(files(os.path.join(MODELS, *args[1:])))
    elif args[:1] == ['find'] and args[1:]:
        tell([p for p in files(MODELS) if any(w.lower() in os.path.relpath(p, MODELS).lower() for w in args[1:])])
    elif args[:1] == ['fix'] and len(args) in (3, 4) and args[3:] in ([], ['--srgb']):
        source, dest = args[1:3]
        many = os.path.isdir(source)
        if many: os.makedirs(dest, exist_ok=True)
        for path in files(source) if many else [source]:
            fix(path, os.path.join(dest, os.path.basename(path)) if many else dest, '--srgb' in args)
    elif args[:1] == ['check'] and len(args) < 3:
        said = [f'{p}: {f}' for p in files(args[1] if args[1:] else MODELS) for f in faults(p)]
        print('\n'.join(said), end='\n' if said else '')
        return bool(said)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
