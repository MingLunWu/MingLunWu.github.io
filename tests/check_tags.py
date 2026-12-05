"""Check a clean production build: python3 tests/check_tags.py /path/to/public."""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


class RelatedLinks(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.depth = 0
        self.urls = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div":
            if self.depth or attrs.get("class") == "post-related-notes":
                self.depth += 1
        if self.depth and tag == "a":
            self.urls.append(urlparse(attrs["href"]).path)

    def handle_endtag(self, tag):
        if tag == "div" and self.depth:
            self.depth -= 1


repo = Path(__file__).resolve().parents[1]
root = Path(sys.argv[1])
terms = sorted(repo.glob("content/tags/*/_index.md"))
allowed = {json.loads(re.search(r"(?m)^title: (.+)$", p.read_text())[1]) for p in terms}
assert len(allowed) == 16
index = json.loads((root / "algolia.json").read_text())
assert all(row["kind"] == "page" for row in index), "Taxonomy definitions must not enter search"
notes = {
    urlparse(row["relpermalink"]).path: row
    for row in index
    if row["type"] == "notes"
}
assert notes
used = set()
for url, row in notes.items():
    tags = row["tags"]
    assert isinstance(tags, list) and 1 <= len(tags) <= 3, (url, tags)
    assert len(tags) == len(set(tags)) and set(tags) <= allowed, (url, tags)
    used.update(tags)
    html = (root / url.lstrip("/") / "index.html").read_text()
    links = RelatedLinks(html).urls
    assert "See Also" in html and 1 <= len(links) <= 3, url
    assert len(links) == len(set(links)) and url not in links, (url, links)
    for other in links:
        assert other in notes, (url, other)
        assert set(tags) & set(notes[other]["tags"]), (url, other)
assert used == allowed, (used, allowed)
aliases = 0
for path in [repo / "content/tags/_index.md", *terms]:
    match = re.search(r"(?m)^aliases: (.+)$", path.read_text())
    for alias in json.loads(match[1]) if match else []:
        html = (root / alias.lstrip("/") / "index.html").read_text()
        target = urlparse(re.search(r'<link rel="canonical" href="([^"]+)"', html)[1]).path
        assert 'http-equiv="refresh"' in html and target != alias, alias
        assert (root / target.lstrip("/") / "index.html").is_file(), (alias, target)
        aliases += 1
print(f"PASS: {len(notes)} notes, 16 tags, 1–3 tags per note, shared-topic recommendations for every note, {aliases} legacy redirects")
