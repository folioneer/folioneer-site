# folioneer-site

The download page of [Folioneer](https://github.com/folioneer/folioneer), published by GitHub Pages: `index.html` in French, `en/index.html` in English. A merge into `main` publishes it.

- A wording changes in both languages.
- `downloads.js` reads the latest version and the ones before it from the releases; nothing here names a version.
- The legal notices follow article 1er-1 II of the French law n° 2004-575: the publisher is not professional and stays anonymous, the host is named.
- No cookie, no tracking, nothing loaded from elsewhere but GitHub's list of releases.
- A change goes through a branch and a pull request, merged by the agent once its check, `Pages`, is green. A change of the legal notices waits for the owner.
- `python3 .github/check.py` is that check: pages well formed, links and images that exist, each page in both languages, nothing loaded from another site.
