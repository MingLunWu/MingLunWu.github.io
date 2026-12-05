"""Run with python3 tests/check_image_loading.py [path-to-hugo]."""

import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from html.parser import HTMLParser
from pathlib import Path


class Images(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.images = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.images.append(dict(attrs))


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


repo = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="blog-image-test-") as directory:
    site = Path(directory)
    hook = site / "layouts/_default/_markup/render-image.html"
    hook.parent.mkdir(parents=True)
    shutil.copyfile(repo / "layouts/_default/_markup/render-image.html", hook)
    (site / "config.toml").write_text('baseURL = "https://example.org/"\n')
    (site / "layouts/_default/single.html").write_text("{{ .Content }}{{ .Content }}")
    (site / "layouts/index.html").write_text("fixture")
    bundle = site / "content/post"
    bundle.mkdir(parents=True)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 2, 3, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(b"\x00" * 21)) + chunk(b"IEND", b"")
    for relative in ["content/post/local.png", "content/images/old.png", "static/img/shared.png"]:
        target = site / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(png)
    sources = ["./local.png", "https://example.org/images/old.png", "/img/shared.png",
               "https://external.example/image.png", "/images/missing.png"]
    markdown = '\n\n'.join(f'![Image {i}]({src} "Caption {i}")' for i, src in enumerate(sources))
    (bundle / "index.md").write_text('---\ntitle: Images\n---\n' + markdown)
    (site / "content/second.md").write_text('---\ntitle: Second\n---\n![First](/img/shared.png)')
    subprocess.run([sys.argv[1] if len(sys.argv) > 1 else "hugo", "--source", str(site),
                    "--minify", "--noBuildLock"], check=True, capture_output=True, text=True)
    html = (site / "public/post/index.html").read_text()
    images = Images(html).images
    assert len(images) == 10
    assert images[:5] == images[5:], "Repeated rendering must preserve the first-image policy"
    assert [img["src"] for img in images[:5]] == sources
    assert [img["loading"] for img in images[:5]] == ["eager"] + ["lazy"] * 4
    for i, img in enumerate(images[:5]):
        assert img["alt"] == f"Image {i}"
        assert f"<figcaption>Caption {i}</figcaption>" in html
        if i < 3:
            assert (img.get("width"), img.get("height")) == ("2", "3"), img
        else:
            assert "width" not in img and "height" not in img
    second = Images((site / "public/second/index.html").read_text()).images
    assert all(img["loading"] == "eager" for img in second)
print("PASS: loading order, repeat renders, per-page reset, local dimensions, remote/missing fallback, URLs, alt and captions")
