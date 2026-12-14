import unittest

from lint_readme import lint

GOOD = """## Games

### Action

- [Alpha](https://a.example/) - Shoot things. Built with Three.js.
- [beta](https://b.example/x) - Race cars.

## Tools & Frameworks

- [Kit](https://k.example) - A starter kit.

## Related Lists

- [zzz](https://z.example) - not checked
"""


def wrap(*lines):
    return "## Games\n\n### Action\n\n" + "\n".join(lines) + "\n"


class LintTest(unittest.TestCase):
    def test_good(self):
        self.assertEqual(lint(GOOD), [])

    def test_format(self):
        self.assertEqual(len(lint(wrap("- [A](https://a.example) Missing dash."))), 1)

    def test_capital_and_period(self):
        self.assertEqual(len(lint(wrap("- [A](https://a.example) - lower case and no period"))), 2)

    def test_order(self):
        errs = lint(wrap("- [B](https://b.example) - One.", "- [a](https://a.example) - Two."))
        self.assertEqual(len(errs), 1)
        self.assertIn("out of order", errs[0])

    def test_duplicate_url(self):
        errs = lint(wrap("- [A](https://a.example/) - One.", "- [B](https://a.example) - Two."))
        self.assertEqual(len(errs), 1)
        self.assertIn("duplicate", errs[0])

    def test_tracking(self):
        for q in ("utm_source=x", "ref=abc", "fbclid=1", "gclid=2", "aff=3"):
            errs = lint(wrap(f"- [A](https://a.example/?{q}) - One."))
            self.assertEqual(len(errs), 1, q)

    def test_accents_sort(self):
        self.assertEqual(lint(wrap("- [\u00c9lan](https://a.example) - One.", "- [Zed](https://z.example) - Two.")), [])
        self.assertEqual(len(lint(wrap("- [Zed](https://z.example) - One.", "- [\u00c9lan](https://a.example) - Two."))), 1)

    def test_affinity_ok(self):
        self.assertEqual(lint(wrap("- [A](https://a.example/?affinity=1) - One.")), [])
        self.assertEqual(len(lint(wrap("- [A](https://a.example/?x=1&affiliate=1) - One."))), 1)

    def test_url_normalizing(self):
        dup = lint(wrap("- [A](http://www.A.example/p) - One.", "- [B](https://a.example/p/) - Two."))
        self.assertEqual(len(dup), 1)
        self.assertEqual(lint(wrap("- [A](https://a.example/Path) - One.", "- [B](https://a.example/path) - Two.")), [])

    def test_parens_and_quotes(self):
        self.assertEqual(lint(wrap('- [X [beta]](https://en.wikipedia.org/wiki/X_(game)) - "Quoted" start.')), [])
        self.assertEqual(lint(wrap("- [X](https://a.example) - 2D platformer.")), [])


if __name__ == "__main__":
    unittest.main()
