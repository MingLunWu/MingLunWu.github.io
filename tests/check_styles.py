"""Run after a Hugo build: python3 tests/check_styles.py /path/to/public."""

import hashlib
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


class Styles(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.urls = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.urls.append(attrs["href"])


root = Path(sys.argv[1])
count = 0
for file in root.rglob("*.html"):
    if not file.is_file():
        continue
    urls = Styles(file.read_text()).urls
    if "/css/bootstrap.min.css" not in urls:
        continue
    assert "/css/zanshang.css" not in urls and "/css/custom.css" not in urls, file
    custom = [url for url in urls if re.fullmatch(r"/css/custom\.min\.[0-9a-f]{64}\.css", url)]
    assert len(custom) == 1, file
    css = (root / custom[0].lstrip("/")).read_bytes()
    assert hashlib.sha256(css).hexdigest() in custom[0], file
    assert b"@import" not in css and b"Tracks" not in css, file
    assert b".post-container" in css, file
    fonts = [url for url in urls if url.startswith("https://fonts.googleapis.com/css2?")]
    assert len(fonts) == 1, file
    assert urls.index("/css/font-awesome.all.min.css") < urls.index(fonts[0]) < urls.index(custom[0]), file
    count += 1
assert count > 0
print(f"PASS: {count} pages use minified, correctly fingerprinted local CSS; font link and stylesheet order preserved; no reward or legacy CSS links")
