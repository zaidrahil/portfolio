"""Check the generated site and optionally the corresponding public URLs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import urlopen

SITE = Path(__file__).resolve().parent.parent / "site"
IMAGE_SIGNATURES = {
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".jpg": (b"\xff\xd8\xff",),
    ".webp": (b"RIFF", b"WEBP"),
}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.references = []
        self.anchors = set()
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id" and value:
                self.anchors.add(value)
            if name in {"href", "src"} and value:
                self.references.append(value)


def check_image(path, header):
    signatures = IMAGE_SIGNATURES.get(path.suffix)
    if signatures and (
        not header.startswith(signatures[0])
        or (path.suffix == ".webp" and header[8:12] != signatures[1])
    ):
        raise ValueError(f"{path} does not contain a valid {path.suffix} image header")


def inspect_site():
    pages = {path: Page(path) for path in SITE.rglob("*.html")}
    if SITE / "index.html" not in pages or SITE / "journal.html" not in pages:
        raise ValueError("The generated homepage or journal is missing")
    targets = set(pages)
    references = [(path, page.references) for path, page in pages.items()]
    references.extend(
        (path, re.findall(r"url\(\s*['\"]?([^'\")\s]+)", path.read_text(encoding="utf-8")))
        for path in SITE.rglob("*.css")
    )
    for source, links in references:
        for reference in links:
            url = urlsplit(reference)
            if url.scheme or url.netloc:
                continue
            target = (source.parent / unquote(url.path)).resolve() if url.path else source
            if not target.is_relative_to(SITE) or not target.is_file():
                raise ValueError(f"{source.relative_to(SITE)} links to missing file {reference}")
            if url.fragment and target in pages and unquote(url.fragment) not in pages[target].anchors:
                raise ValueError(f"{source.relative_to(SITE)} links to missing anchor {reference}")
            targets.add(target)
    for path in targets:
        if path.suffix in IMAGE_SIGNATURES:
            with path.open("rb") as image:
                check_image(path, image.read(12))
    print(f"Checked {len(pages)} pages and {len(targets)} local files.")
    return targets


def check_public(base_url, targets):
    def check(path):
        url = urljoin(base_url.rstrip("/") + "/", path.relative_to(SITE).as_posix())
        with urlopen(url, timeout=15) as response:
            if response.status != 200:
                raise ValueError(f"{url} returned HTTP {response.status}")
            if path.suffix in IMAGE_SIGNATURES:
                check_image(path, response.read(12))
            elif path.suffix == ".html":
                if response.headers.get_content_type() != "text/html" or b"Zaid Rahil" not in response.read():
                    raise ValueError(f"{url} did not return the portfolio page")
            elif response.headers.get_content_type() == "text/html":
                raise ValueError(f"{url} returned HTML instead of a site asset")

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(check, targets))
    print(f"Checked {len(targets)} public pages and assets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-url", help="Also check files served at this GitHub Pages URL")
    args = parser.parse_args()
    local_targets = inspect_site()
    if args.public_url:
        check_public(args.public_url, local_targets)
