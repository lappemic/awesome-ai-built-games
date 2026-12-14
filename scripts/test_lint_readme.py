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


if __name__ == "__main__":
    unittest.main()
