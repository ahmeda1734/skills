"""python3 test_models.py: what is shipped is whole, a repaired file is right, bad ones are named."""
import contextlib, io, os, struct, sys, tempfile, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models

CORNERS = struct.pack('<9f', 0, 0, 0, 1, 0, 0, 0, 2, 0)


def triangle(**more):
    return {'asset': {'version': '2.0'}, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'scale': [2, 1, 1], 'translation': [5, 0, 0]}],
            'meshes': [{'primitives': [{'attributes': {'POSITION': 0}, 'material': 0}]}], 'materials': [{'name': 'red', 'pbrMetallicRoughness': {'baseColorFactor': [.5, 0, 1, .25]}}],
            'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': 3, 'type': 'VEC3', 'min': [0, 0, 0], 'max': [1, 2, 0]}],
            'bufferViews': [{'buffer': 0, 'byteLength': 36}], 'buffers': [{'byteLength': 36}], **more}


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): code = models.main(list(args))
    return code, out.getvalue()


class Models(unittest.TestCase):
    def setUp(self):
        room = tempfile.TemporaryDirectory()
        self.addCleanup(room.cleanup)
        self.at = lambda name: os.path.join(room.name, name)

    def test_what_is_shipped(self):
        self.assertEqual(run('check'), (0, ''))
        everything = run('list')[1].splitlines()
        self.assertGreater(len(everything), 380)
        self.assertLess(sum(os.path.getsize(p) for p in models.files(models.MODELS)), 100e6)
        for section in os.listdir(models.MODELS):
            self.assertTrue(run('list', section)[1], section)
            self.assertTrue(os.path.exists(os.path.join(models.MODELS, '..', 'previews', section + '.jpg')), section)

    def test_animals_stand_and_move(self):
        for path in models.files(os.path.join(models.MODELS, 'animals')):
            doc, data = models.read(path)
            low, high, triangles = models.measure(doc, data)
            self.assertAlmostEqual(low[1], 0, delta=.01, msg=path)
            self.assertLess(triangles, 2000, path)
            self.assertGreaterEqual(len(doc['animations']), 2, path)
        self.assertIn('0.66 x 1.50 x 2.67', run('find', 'COW')[1])

    def test_measure_follows_place_and_scale(self):
        self.assertEqual(models.measure(triangle(), CORNERS), ([5, 0, 0], [7, 2, 0], 1))

    def test_repair(self):
        with open(self.at('red.png'), 'wb') as f: f.write(b'picture')
        models.write(self.at('a.glb'), triangle(images=[{'uri': 'red.png'}], extensionsUsed=['KHR_materials_unlit']), CORNERS)
        code, said = run('check', self.at(''))
        self.assertTrue(code)
        self.assertIn('another file', said)
        self.assertIn('red is bare metal', said)
        self.assertEqual(run('fix', self.at(''), self.at('new'), '--srgb')[0], 0)
        self.assertEqual(run('check', self.at('new')), (0, ''))
        doc, data = models.read(self.at('new/a.glb'))
        look, view = doc['materials'][0]['pbrMetallicRoughness'], doc['bufferViews'][doc['images'][0]['bufferView']]
        self.assertEqual(look, {'baseColorFactor': [.21404, 0, 1, .25], 'metallicFactor': 0})
        self.assertEqual(data[view['byteOffset']:view['byteOffset'] + view['byteLength']], b'picture')
        self.assertNotIn('extensionsUsed', doc)

    def test_broken(self):
        for name, content in (('short.glb', b'glTF'), ('other.glb', b'x' * 40), ('cut.glb', struct.pack('<4sII', b'glTF', 2, 999) + b'\0' * 20)):
            with open(self.at(name), 'wb') as f: f.write(content)
        code, said = run('check', self.at(''))
        self.assertTrue(code)
        self.assertEqual(len(said.splitlines()), 3)

    def test_wrong_words(self):
        for args in ([], ['fix', 'a'], ['fix', 'a', 'b', '--other'], ['find'], ['fly']): self.assertEqual(run(*args)[0], 2, args)


if __name__ == '__main__': unittest.main()
