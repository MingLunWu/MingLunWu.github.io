"""Check a Hugo build: python3 tests/check_post_about.py /path/to/public."""

import sys
from html.parser import HTMLParser
from pathlib import Path


class About(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.count = 0
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id") == "about-byte--ink":
            self.count += 1
        if tag == "a":
            self.links.append(attrs.get("href"))


root = Path(sys.argv[1])
count = 0
for path in root.rglob("*.html"):
    if not path.is_file():
        continue
    html = path.read_text()
    if 'class="post-heading"' not in html:
        continue
    about = About(html)
    is_note = path.relative_to(root).parts[0] == "notes"
    assert about.count == int(is_note), path
    if is_note:
        count += 1
        for link in ["/tags/career/", "/categories/reflection/", "/categories/obsidian/",
                     "https://minglunwu.substack.com/subscribe"]:
            assert link in about.links, (path, link)
        assert html.index('id="about-byte--ink"') < html.index('class="pager"'), path
assert count > 0
print(f"PASS: {count} notes have one shared About footer before navigation; other pages excluded")
