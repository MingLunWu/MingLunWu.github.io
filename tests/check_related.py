"""Run with python3 tests/check_related.py [path-to-hugo]."""

import json
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.urls = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.urls.append(dict(attrs)["href"])


repo = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="blog-related-test-") as directory:
    site = Path(directory)
    partials = site / "layouts/partials"
    partials.mkdir(parents=True)
    shutil.copyfile(repo / "layouts/partials/post-related-notes.html",
                    partials / "post-related-notes.html")
    (partials / "related.html").write_text('<a href="{{ .RelPermalink }}">{{ .Title }}</a>')
    default = site / "layouts/_default"
    default.mkdir()
    (default / "single.html").write_text('{{ partial "post-related-notes.html" . }}')
    (site / "layouts/index.html").write_text("fixture")
    related_config = repo.joinpath("config.toml").read_text().split("[related]", 1)[1]
    (site / "config.toml").write_text('baseURL = "https://example.org/"\n[related]' + related_config)

    def page(name, tags, **extra):
        data = dict(title="Same title", date="2020-01-01", tags=tags, categories="")
        data.update(extra)
        path = site / "content" / (name + ".md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data) + "\nFixture body.\n")

    page("notes/source", ["Testing"])
    for number in range(4):
        page(f"notes/match-{number}", ["testing"], date=f"2021-01-0{number + 1}")
    page("notes/unrelated", ["Obsidian"])
    page("notes/untagged", [])
    page("notes/generic", ["Tool", "Thought", "career"])
    page("posts/other-section", ["Testing"], date="2022-01-01")
    subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "hugo", "--source", str(site),
                    "--minify", "--noBuildLock"], check=True, capture_output=True, text=True)
    source = (site / "public/notes/source/index.html").read_text()
    urls = Links(source).urls
    assert "See Also" in source
    assert len(urls) == 3 and len(set(urls)) == 3, urls
    assert set(urls) <= {f"/notes/match-{n}/" for n in range(4)}, urls
    assert "/notes/match-3/" in urls, "Include newer articles and normalize tag case"
    for name in ["unrelated", "untagged", "generic"]:
        html = (site / f"public/notes/{name}/index.html").read_text()
        assert "See Also" in html and Links(html).urls == ["/tags/"], html
print("PASS: related notes first, case normalization, newer articles, limit, no self/other-section matches; topic link remains without matches")
