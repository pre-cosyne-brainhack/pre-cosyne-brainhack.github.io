"""Checks the live site: the page answers, and every image, stylesheet and link on it still answers.

A host that refuses automated visitors (401, 403, 429 or 999) is given the benefit of the doubt.
Exits non-zero, listing what failed, if anything did.
"""

import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin

SITE = sys.argv[1] if len(sys.argv) > 1 else "https://pre-cosyne-brainhack.github.io/"
TOLERATED = {401, 403, 429, 999}
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; site-check)"}


class Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.urls: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if value and (name == "src" or (name == "href" and tag in {"a", "link"})):
                if not value.startswith(("mailto:", "tel:", "#", "javascript:")):
                    self.urls.add(urldefrag(urljoin(SITE, value))[0])


def status(url: str) -> int:
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers=HEADERS)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.status
        except urllib.error.HTTPError as error:
            if method == "GET" or error.code not in {403, 404, 405, 501}:
                return error.code
    return 0


def check(url: str) -> str | None:
    for attempt in range(3):
        try:
            code = status(url)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            problem = str(error)
        else:
            if code < 400 or code in TOLERATED:
                return None
            problem = f"HTTP {code}"
        time.sleep(5 * (attempt + 1))
    return f"{url}: {problem}"


def main() -> int:
    request = urllib.request.Request(SITE, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        page = response.read().decode("utf-8")
    collector = Collector()
    collector.feed(page)
    failures = [f for f in (check(url) for url in sorted(collector.urls)) if f]
    print(f"Checked {SITE} and {len(collector.urls)} URLs on it.")
    for failure in failures:
        print(f"FAILED {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
