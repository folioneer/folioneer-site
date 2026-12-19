# folioneer-site

The download page of [Folioneer](https://github.com/folioneer/folioneer), published by GitHub Pages at <https://folioneer.com>. `site/` is what is published, and nothing else: the download page (`index.html`) and the getting-started guide (`guide.html`, its screenshots in `guide/`), in French at its root and in English in `en/`. A merge into `main` publishes it, once the check is green.

Its issues are filed in [folioneer/folioneer](https://github.com/folioneer/folioneer/issues), on the Folioneer board; a pull request here names its issue in full (`Refs folioneer/folioneer#1029`).

- A wording changes in both languages.
- `downloads.js` reads the latest version and the ones before it from the releases; nothing here names a version.
- The legal notices follow article 1er-1 II of the French law n° 2004-575: the publisher is not professional and stays anonymous, the host is named.
- No cookie, no tracking, nothing loaded from elsewhere but GitHub's list of releases.
- A change goes through a branch and a pull request, merged by the agent once its check, `Pages`, is green. A change of the legal notices waits for the owner.
- `python3 .github/check.py` is that check: pages well formed, links and images that exist, each page in both languages, nothing loaded from another site.
