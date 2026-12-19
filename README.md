# folioneer-site

The download page of [Folioneer](https://github.com/folioneer/folioneer), published by GitHub Pages at <https://folioneer.com>. `site/` is what is published, and nothing else: the home page (`index.html`), the getting-started guide (`guide.html`, its screenshots in `guide/`) and the previous versions (`versions.html`), in English at its root and in French in `fr/`. The pages are written by hand, each with its menu: a link of the menu changes in all of them. A merge into `main` publishes it, once the check is green.

Its issues are filed in [folioneer/folioneer](https://github.com/folioneer/folioneer/issues), on the Folioneer board; a pull request here names its issue in full (`Refs folioneer/folioneer#1029`).

- A wording changes in both languages.
- Plain language: short sentences, one idea each, everyday words, the same word for the same thing, and the words the application shows. Each language reads as if written in it, not translated.
- A page at the root is in English, and `language.js` leads a browser in another language of the site to the same page there. The pages of the other languages never redirect. `en/` only leads to the root: the application opens these addresses.
- `downloads.js` reads the latest version and the ones before it from the releases; nothing here names a version.
- The legal notices follow article 1er-1 II of the French law n° 2004-575: the publisher is not professional and stays anonymous, the host is named.
- No sentence says the data never leaves the computer: an AI agent, when the user connects one, sends what it reads to its service.
- No cookie, no tracking, nothing loaded from elsewhere but GitHub's list of releases.
- Each page carries a Content-Security-Policy that holds to this: no script or style inside a page.
- A change goes through a branch and a pull request, merged by the agent once its check, `Pages`, is green. A change of the legal notices waits for the owner.
- `python3 .github/check.py` is that check: pages well formed, links and images that exist, each page in every language, nothing loaded from another site.
