"""Resume optional step 1421 draws when the original public download routes fail."""
from io import BytesIO
import shutil
from unittest.mock import patch
from urllib.request import Request, urlopen

import ro1421_sources as sources
from lb1394_common import ROOT, load, pin, verify_pin
from ro1421_run import BINARY, OUT, WORK, before, checkpoint, committed_freeze, grade_sealed, indexed, main_wave, run

EDITIONS = {
    "en2": ("en", "1/7/7/8/17784/17784.txt",
            "1106bf7c5864e0f486fb94a7f6249a18832b3dcdfe9678a0c03fdffed32716d3"),
    "fi2": ("fi", "7/9/1/8/79187/79187-0.txt",
            "7412c69b1a7c93a9b3caed656fe1ccaec89e46ec11b9d0bbf42d8a2ac4ea6663"),
}
HOSTS = ("https://gutenberg.pglaf.org/", "https://mirrors.xmission.com/gutenberg/")
LABELS = ("mirror", "xmission")


def edition_transport():
    records = {}
    for case, (language, path, expected) in EDITIONS.items():
        records[case] = []
        for host, label in zip(HOSTS, LABELS, strict=True):
            url = host + path
            local = WORK / "tmp" / f"{language}_{label}.txt"
            if not local.exists():
                req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urlopen(req, timeout=25) as response:
                    local.write_bytes(response.read(4_000_001))
            spec = pin(local)
            assert spec["sha256"] == expected
            records[case].append(dict(url=url, local=spec))
    return records


def resume():
    before("OPTIONAL_RECOVERY_START", 3700, indexed.HARD - indexed.CLOSEOUT)
    freeze = committed_freeze()
    final = OUT / "STAGE4.json"
    first = load(final)
    assert first["optional_status"] == "BLOCKED" and first["optional"] == {}
    assert "HTTP Error 503" in first["optional_detail"]
    preserved = OUT / "OPTIONAL_FIRST_ATTEMPT.json"
    if not preserved.exists():
        shutil.copyfile(final, preserved)
    transport = edition_transport()
    original_fetch = sources.fetch_book

    def frozen_fetch_with_mirror(work, case, book):
        mirror = transport[case][0]
        original_url = f"https://www.gutenberg.org/cache/epub/{book[0]}/pg{book[0]}.txt"
        raw_path = ROOT / verify_pin(mirror["local"])["path"]

        def local_response(request, *, timeout):
            if request.full_url != original_url:
                raise ValueError(f"Frozen edition validation requested an unexpected route: {request.full_url}")
            return BytesIO(raw_path.read_bytes())

        with patch.object(sources.urllib.request, "urlopen", local_response):
            edition = original_fetch(work, case, book)
        edition["fetch"] = mirror["url"]
        edition["mirrors"] = transport[case]
        return edition

    checkpoint("OPTIONAL_TRANSPORT", previous=pin(preserved), sources=transport,
               scheduling="Run serially within the same case caps to leave room for lossless queue spill.",
               unchanged="Frozen decoder, controls, scoring, works, input generation and per-case budgets.")
    with patch.object(sources, "fetch_book", frozen_fetch_with_mirror):
        sources.generate(WORK, BINARY, freeze["optional_source_policy"], checkpoint, run)
    seals = {}
    for case, cap in freeze["main"]["optional"]:
        seals.update(main_wave([(case, cap)], optional=True))
        checkpoint(f"OPTIONAL_SEALED_{case}", **seals[case])
    checkpoint("OPTIONAL_SEALED", cases=seals)
    result = grade_sealed(seals)
    core = {key: first[key] for key in ("status", "rows", "null_clean", "passing", "success")}
    checkpoint("STAGE4", **core, optional_status="COMPLETE", optional_detail=None,
               optional_transport=pin(OUT / "OPTIONAL_TRANSPORT.json"), optional=result)


if __name__ == "__main__":
    indexed.initialize()
    resume()
