"""Restore the exact public prose editions used in the generator replays."""

from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

from ft1578_runtime import ROOT, read
from nj1775_run import parse_body

OUT = ROOT / "results/recoverafter_1941_20261127"
WORK = OUT / "generated"
ARCHIVES = {
    1774: ROOT / "results/eyelike_1774_20261125/PROTOCOL.json",
    1775: ROOT / "results/noadj_1775_20261125/PROTOCOL.json",
}
REPLICATION = ROOT / "results/near_class_replication_20261025/generated"


def public_book(spec):
    """Reuse only exact pinned bytes and write only this run's source cache."""
    book = spec["id"]
    destination = WORK / f"pg{book}.txt"
    pinned = spec["raw"]
    filenames = (f"pg{book}.txt", f"{book}-0.txt", f"{book}.txt")
    historical = [ROOT / pinned["path"]]
    if "source_pin" in spec:
        historical.append(ROOT / spec["source_pin"]["path"])
    historical.extend(REPLICATION / filename for filename in filenames)
    for lane in (1, *range(3, 16)):
        clone = ROOT.with_name("NoitaEyePuzzle" if lane == 1 else f"NoitaEyePuzzle-lane{lane}")
        historical.append(clone / pinned["path"])
    urls = (
        spec["fetch_url"],
        f"https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt",
        f"https://www.gutenberg.org/files/{book}/{book}-0.txt",
    )

    def correct(raw):
        return len(raw) == pinned["bytes"] and sha256(raw).hexdigest() == pinned["sha256"]

    for candidate in (destination, *historical):
        if candidate.is_file() and candidate.stat().st_size == pinned["bytes"]:
            raw = candidate.read_bytes()
            if correct(raw):
                break
    else:
        for url in dict.fromkeys(urls):
            try:
                with urlopen(Request(url, headers={"User-Agent": "Noita puzzle prose research"}),
                             timeout=20) as response:
                    raw = response.read(4_000_001)
            except OSError as error:
                print(f"PG{book} {url}: {error}", flush=True)
                continue
            if correct(raw):
                break
            print(f"PG{book} {url}: different public edition bytes", flush=True)
        else:
            raise OSError(f"No exact public edition found for PG{book}")
    if not destination.is_file():
        destination.write_bytes(raw)
    plain = parse_body(raw.decode("utf-8-sig").replace("\r\n", "\n"))[1]
    assert len(plain) == spec["normalized_chars"]
    assert sha256(plain.encode()).hexdigest() == spec["normalized_sha256"]
    return plain


def books(step):
    return read(ARCHIVES[step])["books"]


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True)
    for spec in [*books(1774).values(), books(1775)["en0"]]:
        print(f"PG{spec['id']}: {len(public_book(spec))} normalized characters", flush=True)
