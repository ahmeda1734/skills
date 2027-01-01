"""python3 -m unittest test_draw   (the half with a browser is skipped where there is none)"""
import copy, json, random, tempfile, unittest
from pathlib import Path

import draw

GOOD = json.loads((draw.ASSETS / 'example.json').read_text('utf8'))
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p: p.chromium.launch().close()
    BROWSER = True
except Exception: BROWSER = False


def spoil(change):
    s = copy.deepcopy(GOOD); change(s); return s


class Read(unittest.TestCase):
    def test_the_example_is_in_order(self): self.assertEqual(draw.read(GOOD), ([], []))

    def test_what_can_be_seen_without_drawing(self):
        first, second = list(GOOD['boxes'])[:2]
        asks = next(n for n, b in GOOD['boxes'].items() if b.get('is') == 'ask')
        for word, change in {
            'no title': lambda s: s.pop('title'), 'unknown word «colour»': lambda s: s['boxes'][first].update(colour='red'),
            'same place': lambda s: s['boxes'][first].update(at=s['boxes'][second]['at']), 'counted from 0': lambda s: s['boxes'][first].update(at=[1]),
            'no such box': lambda s: s['lines'].append([first, 'nowhere']), 'kind of line': lambda s: s['lines'][0].__setitem__(slice(2, None), ['', 'red']),
            'to itself': lambda s: s['lines'].append([first, first]), 'one lane for each column': lambda s: s['lanes'].pop(), '"phone" names': lambda s: s.update(phone={'nobody': [0, 0]}),
            'no «>»': lambda s: s['boxes'].update({'a>b': {'at': [9, 0], 'say': 'x'}}), 'without words': lambda s: s['boxes'][first].update(say=''), 'is no look': lambda s: s['boxes'][first].update({'is': 'star'}),
            'what happens otherwise': lambda s: s.update(lines=[l for i, l in enumerate(s['lines']) if l[0] != asks or i == next(k for k, m in enumerate(s['lines']) if m[0] == asks)]),
            'carries its answer': lambda s: next(l for l in s['lines'] if l[0] == asks).__setitem__(2, '')}.items():
            with self.subTest(word): self.assertIn(word, ' | '.join(draw.read(spoil(change))[0]))

    def test_what_is_probably_too_much(self):
        many = {'title': 'x', 'boxes': {str(i): {'at': [i, 0], 'say': 'a', 'key': True} for i in range(10)}, 'lines': [[str(i), str(i + 1)] for i in range(8)]}
        said = ' | '.join(draw.read(many)[1])
        for word in ('10 boxes', 'stands alone', 'none does'): self.assertIn(word, said)

    def test_words_cannot_break_out_of_the_page(self):
        page = draw.build(spoil(lambda s: s.update(title='</script><script>alert(1)</script>')))
        self.assertNotIn('alert(1)</script>', page); self.assertEqual(page.count('</script>'), 2)


@unittest.skipUnless(BROWSER, 'no browser here')
class Drawn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = sync_playwright().start(); cls.b = cls.p.chromium.launch(); cls.dir = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls): cls.b.close(); cls.p.stop(); cls.dir.cleanup()

    def page(self, spec, width=390):
        f = Path(self.dir.name) / 'x.html'; f.write_text(draw.build(spec), 'utf8')
        g = self.b.new_page(viewport={'width': width, 'height': 900}); self.addCleanup(g.close)
        g.goto(f.as_uri()); g.wait_for_function('document.documentElement.dataset.drawn'); return g

    def test_the_example_lies_well(self):
        for w in (360, 390, 1280): self.assertEqual(self.page(GOOD, w).evaluate(draw.MEASURE), [[], []], w)

    def test_arabic_begins_at_the_right(self):
        two = lambda say: {'title': say, 'boxes': {'a': {'at': [0, 0], 'say': say}, 'b': {'at': [0, 1], 'say': say}}, 'lines': [['a', 'b']]}
        x = '() => [...document.querySelectorAll(".box")].map(b => b.getBoundingClientRect().left)'
        for say, right in (('طلب', True), ('Order', False)):
            a, b = self.page(two(say)).evaluate(x); self.assertEqual(a > b, right, say)

    def test_planted_faults_are_noticed(self):
        for word, plant in {
            'touch': 'const [a, b] = document.querySelectorAll(".box"); a.style.left = b.style.left; a.style.top = b.style.top',
            'runs through': 'const b = document.querySelectorAll(".box")[2], p = document.querySelector("path[data-line]"); p.setAttribute("d", `M0,${b.offsetTop + 20}L380,${b.offsetTop + 20}`)',
            'does not reach': 'document.querySelector("path[data-line]").setAttribute("d", "M1,1L1,9")',
            'lie on each other': 'const [a, b] = document.querySelectorAll("path[data-line]"); b.setAttribute("d", a.getAttribute("d"))',
            'no way found': 'document.querySelector("path[data-line]").remove()',
            'stick out': 'document.querySelector(".box strong").style.width = "400px"',
            'away from their line': 'document.querySelector(".label").style.top = "-90px"',
            'letters of': 'document.querySelector(".box small, .box strong").style.fontSize = "9px"',
            'too pale': 'document.querySelector(".box strong").style.color = "#ccc"',
            'wider than the screen': 'document.getElementById("stage").style.width = "900px"'}.items():
            g = self.page(GOOD); g.evaluate('() => {' + plant + '}')
            with self.subTest(word): self.assertIn(word, ' | '.join(g.evaluate(draw.MEASURE)[0]))

    def test_random_drawings(self):
        """Within the limits of the page the program finds its own way: of these forty at most two may need a hand."""
        bad = []
        for seed in range(40):
            r = random.Random(seed); cells = [[a, b] for a in range(r.randint(3, 5)) for b in range(r.randint(1, 3))]; r.shuffle(cells)
            names = [f'b{i}' for i in range(min(9, len(cells)))]
            s = {'title': 'تجربة', 'boxes': {n: {'at': cells[i], 'say': r.choice(['الزبون يطلب', 'المخزن', 'نغلف القطعة', 'دفع'])} for i, n in enumerate(names)},
                 'lines': [[names[r.randrange(i)], names[i], r.choice(['', '', 'إي', 'بعد يومين']), ''] for i in range(1, len(names))]}
            if self.page(s, r.choice([390, 1280])).evaluate(draw.MEASURE)[0]: bad.append(seed)
        self.assertLessEqual(len(bad), 2, bad)


if __name__ == '__main__': unittest.main()
