from engine import Preview
import unittest


class LatinTests(unittest.TestCase):
    def test_formatting(self):
        html = '<b title="amo">Amo</b> [sound:amo.mp3] &amp; {{c1::amicus}} https://amo.org'
        self.assertEqual(Preview(html).result(), html.replace(">Amo", ">Amō").replace("amicus", "amīcus"))

    def test_case(self):
        self.assertEqual(Preview("AMO, Amīcus! xyzzy").result(), "AMŌ, Amīcus! xyzzy")

    def test_ambiguity(self):
        p = Preview("Roma Roma")
        self.assertEqual(p.result(), "Rōma Rōma")
        index, _, options = p.choices[1]
        self.assertIn("Rōmā", options)
        p.parts[index] = "Rōmā"
        self.assertEqual(p.result(), "Rōma Rōmā")

    def test_shared_macrons(self):
        for word, expected in [("divina", "dīvīna"), ("divine", "dīvīne"),
                               ("DIVINA", "DĪVĪNA"), ("divina\u0304", "dīvīnā")]:
            p = Preview(word)
            self.assertEqual(p.result(), expected)
            self.assertEqual(set(p.ambiguous), {(1, 5)})
        self.assertEqual(Preview("divina").ambiguous[1, 5], "dīvīna / dīvīnā")
        self.assertEqual(set(Preview("Mala").ambiguous), {(1, 1), (1, 3)})
        self.assertFalse(Preview("divinus").ambiguous)

    def test_remove(self):
        self.assertEqual(Preview("ĀĒĪŌŪȲ āēīōūȳ Vj", True).result(), "AEIOUY aeiouy Vj")

    def test_combining(self):
        self.assertEqual(Preview("a\u0304 ē\u0301 ǖ α\u0304", True).result(), "a é ü α\u0304")

    def test_remove_protected(self):
        text = '<b title="ā">amō</b> [sound:ā.mp3] {{c1::Rōma}} https://ā.org'
        self.assertEqual(Preview(text, True).result(), text.replace("amō", "amo").replace("Rōma", "Roma"))

    def test_toggle(self):
        from engine import toggle_vowel
        for a,b in zip("aeiouyAEIOUY", "āēīōūȳĀĒĪŌŪȲ"):
            self.assertEqual(toggle_vowel(a), b)
            self.assertEqual(toggle_vowel(b), a)
        self.assertEqual(toggle_vowel("a\u0304"), "a")
        self.assertEqual(toggle_vowel("ǖ"), "ü")
        self.assertEqual(toggle_vowel("v"), "v")
