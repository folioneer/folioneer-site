#!/usr/bin/env python3
"""Checks the site's pages: run by the `Pages` workflow on each pull request.

  python3 .github/check.py [folder]   (`site` by default)

Each page (`*.html`) is well formed (a doctype, every tag closed in its order, no id twice),
names its language, its title and its images, and lets the browser run and load only the site's files; every link, image, script and anchor inside the
site exists; nothing is loaded from another site; and each page is there in every language of
LANGUAGES, with as many sections, linked to the same page in the others, and in `sitemap.xml`
when there is one. `404.html` is an exception: GitHub serves that one page for every language. So is a page
that only leads to another one (`http-equiv="refresh"`), kept at an address the site once had.
Exit 1: the lines printed are what to fix.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag

ADDRESS = "https://folioneer.com/"
# Each language and its folder. Another one is a folder here, and its line in each page's language list.
LANGUAGES = {"en": "", "fr": "fr/"}
EVERY_LANGUAGE = "404.html"
VOID = set("area base br col embed hr img input link meta source track wbr".split())
LOADED = {("img", "src"), ("script", "src"), ("source", "src"), ("iframe", "src"), ("link", "href"), ("use", "href")}


class Page(HTMLParser):
    def __init__(self, text: str) -> None:
        super().__init__()
        self.problems: list[str] = []
        self.open: list[str] = []
        self.ids: set[str] = set()
        self.targets: list[tuple[str, str, dict]] = []
        self.lang = None
        self.policy = ""
        self.leads_on = False
        self.tags: list[str] = []
        self.title = ""
        if not text.lstrip().lower().startswith("<!doctype html>"):
            self.problems.append("no `<!doctype html>` at its start")
        self.feed(text)
        self.close()
        self.problems += [f"<{tag}> is never closed" for tag in self.open]

    def say(self, problem: str) -> None:
        self.problems.append(f"line {self.getpos()[0]}: {problem}")

    def handle_starttag(self, tag, attrs):
        found = dict(attrs)
        self.tags.append(tag)
        if tag == "html":
            self.lang = found.get("lang")
        if tag == "meta" and (found.get("http-equiv") or "").lower() == "content-security-policy":
            self.policy = found.get("content") or ""
        if tag == "meta" and (found.get("http-equiv") or "").lower() == "refresh":
            self.leads_on = True
            self.targets.append((tag, (found.get("content") or "").partition("url=")[2], found))
        if tag == "script" and "src" not in found and found.get("type") != "application/ld+json":
            self.say("a script inside the page: its policy refuses it")
        if "style" in found or any(name.startswith("on") for name in found):
            self.say(f"<{tag}> has a style or a script of its own: the page's policy refuses it")
        if tag == "img" and "alt" not in found:
            self.say("an image with no `alt`")
        if (name := found.get("id")) is not None:
            if name in self.ids:
                self.say(f"the id `{name}` is there twice")
            self.ids.add(name)
        for attribute in ("href", "src"):
            if attribute in found:
                self.targets.append((tag, found[attribute] or "", found))
                if (tag, attribute) in LOADED and found.get("rel") not in ("alternate", "canonical"):
                    if re.match(r"(https?:)?//", found[attribute] or ""):
                        self.say(f"loads {found[attribute]} from another site")
        if tag not in VOID:
            self.open.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if self.open and self.open[-1] == tag:
            self.open.pop()
        else:
            self.say(f"</{tag}> closes {'<' + self.open[-1] + '>' if self.open else 'nothing'}")
            if tag in self.open:
                while self.open.pop() != tag:
                    pass

    def handle_data(self, data):
        if self.open and self.open[-1] == "title":
            self.title += data


def split(name: str) -> tuple[str, str]:
    """The page's language, and its name there: `fr/guide.html` is `guide.html` in `fr`."""
    for language, folder in LANGUAGES.items():
        if folder and name.startswith(folder):
            return language, name.removeprefix(folder)
    return next(iter(LANGUAGES)), name


def file_of(root: Path, page: str, link: str) -> Path:
    target = root / link.lstrip("/") if link.startswith("/") else (root / page).parent / link
    return target / "index.html" if link == "" or link.endswith("/") or target.is_dir() else target


def check(root: Path) -> list[str]:
    root = root.resolve()
    pages = {
        path.relative_to(root).as_posix(): Page(path.read_text(encoding="utf-8"))
        for path in sorted(root.rglob("*.html"))
    }
    ids = {name: page.ids for name, page in pages.items()}
    for drawing in root.rglob("*.svg"):
        ids[drawing.relative_to(root).as_posix()] = set(re.findall(r'\bid="([^"]+)"', drawing.read_text(encoding="utf-8")))
    problems = [] if pages else ["no page found"]
    sitemap = root / "sitemap.xml"
    listed = re.findall(r"<loc>(.*?)</loc>", sitemap.read_text(encoding="utf-8")) if sitemap.is_file() else None
    for name, page in pages.items():
        found = list(page.problems)
        wanted, same = split(name)
        if page.lang != wanted:
            found.append(f"its language is `{page.lang}`, not `{wanted}`")
        if not page.title.strip():
            found.append("no title")
        if "default-src 'none'" not in page.policy or "unsafe" in page.policy:
            found.append("no strict Content-Security-Policy")
        reached = set()
        for _, link, _ in page.targets:
            if re.match(r"([a-z][a-z0-9+.-]*:|//)", link, re.I):
                continue
            path, anchor = urldefrag(unquote(link))
            path = path.partition("?")[0]
            file = (root / name) if not path else file_of(root, name, path).resolve()
            if not file.is_file() or root not in file.parents:
                found.append(f"`{link}` leads to no file of the site")
                continue
            there = file.relative_to(root).as_posix()
            reached.add(there)
            if anchor and there in ids and anchor not in ids[there]:
                found.append(f"`{link}`: no `{anchor}` on that page")
        if name == EVERY_LANGUAGE or page.leads_on:
            problems += [f"{name}: {problem}" for problem in found]
            continue
        address = ADDRESS + re.sub(r"(^|/)index\.html$", r"\1", name)
        if listed is not None and address not in listed:
            found.append(f"`{address}` is not in sitemap.xml")
        for language, folder in LANGUAGES.items():
            if language == wanted:
                continue
            other = folder + same
            if other not in pages:
                found.append(f"not there in the other language (`{other}`)")
                continue
            if other not in reached:
                found.append(f"does not link to `{other}`")
            if page.tags.count("h2") != pages[other].tags.count("h2"):
                found.append(f"has not as many sections as `{other}`")
        problems += [f"{name}: {problem}" for problem in found]
    for style in sorted(root.rglob("*.css")):
        for link in re.findall(r"(?:url\(|@import)\s*[\"']?((?:https?:)?//[^\s\"')]+)", style.read_text(encoding="utf-8")):
            problems.append(f"{style.relative_to(root)}: loads {link} from another site")
    return problems


if __name__ == "__main__":
    lines = check(Path(sys.argv[1] if len(sys.argv) > 1 else "site"))
    print("\n".join(lines) or "Every page is well formed, linked and there in every language.")
    sys.exit(1 if lines else 0)
