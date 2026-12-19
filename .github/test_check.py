"""`check.py` refuses each kind of broken page: `python3 -m unittest discover .github`."""
import tempfile
import unittest
from pathlib import Path

from check import check


POLICY = "<meta http-equiv='Content-Security-Policy' content=\"default-src 'none'\">"


def page(lang: str, other: str, body: str = "<h2 id='a'>A</h2>") -> str:
    return (
        f"<!doctype html><html lang='{lang}'><head>{POLICY}<title>T</title></head>"
        f"<body><a href='{other}'>x</a>{body}</body></html>"
    )


class Check(unittest.TestCase):
    def problems(self, en: str | None = None, fr: str | None = "", css: str = "") -> str:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "fr").mkdir()
            (root / "index.html").write_text(en or page("en", "fr/"), encoding="utf-8")
            if fr is not None:
                (root / "fr/index.html").write_text(fr or page("fr", "../"), encoding="utf-8")
            (root / "icons.svg").write_text('<svg><symbol id="menu"/></svg>', encoding="utf-8")
            (root / "site.css").write_text(css, encoding="utf-8")
            return "\n".join(check(root))

    def test_two_sound_pages_pass(self):
        self.assertEqual(self.problems(), "")
        self.assertEqual(self.problems(page("en", "fr/?from=home#a")), "")

    def test_each_broken_page_is_refused(self):
        sound = "<h2 id='a'>A</h2>"
        for body, said in {
            sound + "<p><b>x</p>": "</p> closes <b>",
            sound + "<div>": "closes <div>",
            sound + "<i id='a'></i>": "`a` is there twice",
            sound + "<img src='/index.html'>": "no `alt`",
            sound + "<a href='guide/'>x</a>": "`guide/` leads to no file",
            sound + "<a href='fr/#b'>x</a>": "no `b` on that page",
            sound + "<a href='../../x'>x</a>": "leads to no file",
            sound + "<script src='https://example.com/x.js'></script>": "from another site",
            sound + "<svg><use href='/icons.svg#gone'></use></svg>": "no `gone` on that page",
            sound + "<script>alert()</script>": "a script inside the page",
            sound + "<p style='color:red'>x</p>": "of its own",
            sound + "<h2>B</h2>": "not as many sections",
        }.items():
            with self.subTest(said=said):
                self.assertIn(said, self.problems(page("en", "fr/", body)))

    def test_a_page_with_no_policy_is_refused(self):
        self.assertIn("no strict Content-Security-Policy", self.problems(page("en", "fr/").replace(POLICY, "")))

    def test_a_page_in_one_language_only_is_refused(self):
        self.assertIn("not there in the other language", self.problems(fr=None))

    def test_a_page_in_the_wrong_language_is_refused(self):
        self.assertIn("its language is `en`", self.problems(fr=page("en", "../")))

    def test_a_page_that_does_not_link_to_the_other_is_refused(self):
        self.assertIn("does not link to", self.problems(page("en", "#a")))

    def test_the_not_found_page_is_one_for_every_language(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "404.html").write_text(page("en", "/404.html"), encoding="utf-8")
            self.assertEqual(check(root), [])
            (root / "404.html").write_text(page("en", "/gone.html"), encoding="utf-8")
            self.assertIn("leads to no file", "\n".join(check(root)))

    def test_a_page_that_leads_to_another_needs_no_other_language(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            old = page("en", "/404.html").replace("<title>", "<meta http-equiv='refresh' content='0; url=/404.html'><title>")
            (root / "404.html").write_text(page("en", "/404.html"), encoding="utf-8")
            (root / "old.html").write_text(old, encoding="utf-8")
            self.assertEqual(check(root), [])
            (root / "old.html").write_text(old.replace("url=/404.html", "url=/gone.html"), encoding="utf-8")
            self.assertIn("leads to no file", "\n".join(check(root)))

    def test_a_page_missing_from_the_sitemap_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "fr").mkdir()
            (root / "index.html").write_text(page("en", "fr/"), encoding="utf-8")
            (root / "fr/index.html").write_text(page("fr", "../"), encoding="utf-8")
            (root / "sitemap.xml").write_text("<loc>https://folioneer.com/</loc>", encoding="utf-8")
            self.assertEqual(check(root), ["fr/index.html: `https://folioneer.com/fr/` is not in sitemap.xml"])

    def test_a_style_that_loads_from_another_site_is_refused(self):
        self.assertIn("from another site", self.problems(css="body { background: url(https://example.com/x.png) }"))


if __name__ == "__main__":
    unittest.main()
