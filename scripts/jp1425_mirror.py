"""Retry the frozen fresh-source recipe using Project Gutenberg's mirror."""
import re
import sys
import urllib.parse
import urllib.request

import jp1425_fresh as fresh
from jp1425_runtime import checkpoint, pin

MIRROR = "https://gutenberg.pglaf.org"
DOWNLOADS = {}


def fetch(_original_url, filename):
    number, kind = re.fullmatch(r"PG(\d+)\.(html|txt)", filename).groups()
    ext = "-images.html" if kind == "html" else ".txt"
    url = f"{MIRROR}/cache/epub/{number}/pg{number}{ext}"
    path = fresh.BOOKS / filename
    if not path.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "Noita puzzle public prose research"})
        with urllib.request.urlopen(request, timeout=12) as response:
            assert urllib.parse.urlparse(response.geturl()).hostname == "gutenberg.pglaf.org"
            data = response.read(4 * 1024 * 1024 + 1)
        assert len(data) <= 4 * 1024 * 1024
        path.write_bytes(data)
    DOWNLOADS[filename] = dict(url=url, file=pin(path))
    return path, path.read_text(encoding="utf-8-sig")


if __name__ == "__main__":
    fresh.fetch = fetch
    if sys.argv[1] == "make":
        fresh.make()
        checkpoint("MIRROR_DOWNLOADS", direct_source_status="HTTP 503",
                   downloads=list(DOWNLOADS.values()))
    else:
        # Spawn the same timed source-generation child through this adapter.
        fresh.__file__ = __file__
        fresh.measure(sys.argv[1])
