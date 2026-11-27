"""Verify the frozen W4 reader and produce locally held synthetic Finnish inputs."""

import json
from hashlib import sha256
from pathlib import Path
import re
from secrets import randbits
from subprocess import PIPE, Popen
from tempfile import TemporaryFile
from unittest.mock import patch

import sj1902_intake as recipe
import sf1934_inputs as rehearsal
from cd1917_intake import audit
from ft1578_runtime import awake, pin, read, verify, write
from pf1937_common import (FR, FREEZE, JM, LANE1, LANE2, OUT, PREVIOUS, ROOT, WORK,
                           begin, checkpoint, folder, git, initialize)

TAGS = tuple(f"{arm}{index}" for arm in ("D", "T") for index in range(1, 5))
REHEARSAL = Path("results/sealff600_1934_20261127")
CATALOGUE = LANE1 / "generated/sealff600_1934/sources/GUTINDEX.ALL"
DETECTOR = LANE1 / "generated/sealff600_1934/assets/copy-detector.dylib"
DRAW_LIMIT = 64


def stage0():
    begin("STAGE0")
    frozen = json.loads(git("show", f"{FREEZE}:{FR}/FREEZE.json"))
    assert frozen["version"] == "ff1930-v2" and frozen == read(ROOT / FR / "FREEZE.json")
    for spec in frozen["code"]:
        verify(spec)
    binaries = {kind: verify(frozen[kind], PREVIOUS / Path(frozen[kind]["path"]).name)
                for kind in ("native", "inherited_binary")}
    import pysat

    jm = read(ROOT / JM / "jm1896_FREEZE.json")
    assert pysat.__version__ == jm["solver"]["pysat_version"]
    fa_packet = PREVIOUS / "jm1896_FA-480-frozen.packet.json"
    fa_key = PREVIOUS / "jm1896_FA.answer.json"
    legacy = read(ROOT / "results/frontierfirst_1926_20261127/ff1926_FREEZE.json")
    import ff1926_run

    verify(legacy["cases"]["FA-480"]["packet"], fa_packet)
    verify(ff1926_run.answer_spec("FA-480"), fa_key)
    replay = audit(read(fa_packet), read(fa_key))
    assert replay["forward"] and replay["reverse"] and (replay["messages"], replay["letters"]) == (9, 1027)
    checkpoint("STAGE0", "PASS", binaries=binaries, code=frozen["code"],
               known_key={k: replay[k] for k in ("messages", "letters", "forward", "reverse")},
               freeze=git("rev-parse", FREEZE).decode().strip(), pysat=pysat.__version__)


def compare(revision, paths, books, local_records):
    """Stream only public provenance in a single Git batch and check both hashes."""
    query_map = {}
    for number, book in books.items():
        terms = (book["title"], book["raw"]["sha256"], book["normalized_sha256"])
        for term in terms:
            query_map.setdefault(term.casefold(), set()).add(number)
    id_query = re.compile(
        r"(?:\bpg[\s_-]*|/(?:ebooks|epub|files)/|\bpg\s*\|\s*|"
        r'"(?:id|ebook|book|book_id|edition|gutenberg_id|work)"\s*:\s*"?|'
        r"(?<!\w)\(\s*)(\d{3,6})(?!\d)"
    )
    hits = {number: [] for number in books}

    def inspect(path, payload):
        body = payload.decode("utf-8", "replace").casefold()
        if "\\u" in body:
            body = re.sub(r"\\u([0-9a-f]{4})", lambda m: chr(int(m[1], 16)), body).casefold()
        found = {int(match) for match in id_query.findall(body)} & books.keys()
        for term, numbers in query_map.items():
            if term in body:
                found.update(numbers)
        for number in found:
            hits[number].append(path)

    with TemporaryFile(dir=folder("tmp")) as request:
        request.write("".join(f"{revision}:{path}\n" for path in paths).encode())
        request.seek(0)
        with Popen(["git", "-c", "pack.threads=1", "cat-file", "--batch"],
                   cwd=ROOT, stdin=request, stdout=PIPE) as child:
            try:
                for path in paths:
                    _, kind, size = child.stdout.readline().split()
                    assert kind == b"blob"
                    inspect(path, child.stdout.read(int(size)))
                    assert child.stdout.read(1) == b"\n"
            except BaseException:
                child.terminate()
                raise
            assert child.wait() == 0
    for path in local_records:
        inspect(f"lane1/{path.relative_to(LANE1)}", path.read_bytes())
    return hits


def candidate_books(used):
    index = CATALOGUE.read_text(encoding="utf-8-sig")
    candidates = {}
    for entry in index.split("\n\n"):
        if "[Language: Finnish]" not in entry or re.search(
                r"näytelmä|runous|runoelma|farssi|lyriikka", entry, re.I):
            continue
        match = re.fullmatch(r"(.+), by (.+?)\s{2,}(\d+)", entry.strip().splitlines()[0])
        if not match:
            continue
        title, author, number = match[1], match[2], int(match[3])
        if number in used or len(title) < 7 or re.search(r"\(\d+/\d+\)", title):
            continue
        candidates[number] = dict(id=number, title=title, author=author, language="Finnish",
                                  raw={"sha256": f"unfetched-raw-{number}"},
                                  normalized_sha256=f"unfetched-normalized-{number}")
    ordered = sorted(candidates, key=lambda n: sha256(f"1937/public-source/{n}".encode()).digest())
    return {number: candidates[number] for number in ordered[:100]}


def sources(end):
    existing = read(OUT / "SOURCES.json")
    if existing:
        return existing["selected"]
    revision = git("rev-parse", "origin/main").decode().strip()
    used = set(read(ROOT / recipe.panel.USAGE_1083)["used_ids"])
    paths = recipe.source_paths(revision)
    # Include every other eligible public result record for the lane 1 rehearsal.
    local_records = sorted(path for path in (LANE1 / REHEARSAL).glob("*.json")
                           if recipe.METADATA.search(path.name) and not recipe.FORBIDDEN.search(path.name))
    assert {"SOURCES.json", "SOURCES_INITIAL.json"} <= {path.name for path in local_records}
    assert any("/sealjm_1902_" in path for path in paths)
    catalogue = verify(read(LANE1 / REHEARSAL / "SOURCES.json")["public_catalogue"], CATALOGUE)
    allocated_1934 = {book["id"] for name in ("SOURCES.json", "SOURCES_INITIAL.json")
                      for book in read(LANE1 / REHEARSAL / name)["selected"].values()}
    candidates = candidate_books(used | allocated_1934)
    initial = compare(revision, paths, candidates, local_records)
    eligible = lambda matches: set(matches) <= {recipe.RESERVATION}
    downloadable = [book for number, book in candidates.items() if eligible(initial[number])]
    checkpoint("SOURCE_EDITION_SCREEN", "COMPLETE", candidates=len(candidates),
               no_prior_use=len(downloadable), excluded_lane1_editions=sorted(allocated_1934))
    downloaded, unavailable = {}, {}
    chosen = []
    while downloadable and len(chosen) < 8:
        for book in downloadable[:max(1, 9 - len(chosen))]:
            if awake() >= end:
                raise TimeoutError("Awake deadline during Finnish source audit")
            number = book["id"]
            with patch.object(recipe.sw1791_floor, "WORK", WORK):
                try:
                    downloaded[number] = recipe.sw1791_floor.fetch_book(
                        (number, book["title"], book["author"], "Finnish"))
                except (OSError, RuntimeError) as error:
                    unavailable[number] = str(error)
        downloadable = [book for book in downloadable if book["id"] not in downloaded
                        and book["id"] not in unavailable]
        if downloaded:
            hits = compare(revision, paths, downloaded, local_records)
            distinct = {}
            for number, book in downloaded.items():
                if eligible(hits[number]):
                    distinct.setdefault(book["normalized_sha256"], book)
            chosen = list(distinct.values())
    tags = TAGS if len(chosen) >= 8 else tuple(tag for tag in TAGS if tag != "D4")
    selected = dict(zip(tags, chosen))
    enough = len(chosen) >= 7
    checkpoint("SOURCES", "RESERVED" if enough else "INSUFFICIENT",
               selected=selected, downloaded=downloaded, unavailable=unavailable,
               initial_hits=initial,
               digest_hits=hits if downloaded else {}, origin_revision=revision, paths=len(paths),
               path_manifest_sha256=sha256("\n".join(paths).encode()).hexdigest(),
               lane1_records=[pin(path) for path in local_records], catalogue=catalogue,
               excluded_used_ids=len(used), compared=["edition ID", "title", "raw SHA-256",
                                                     "normalized SHA-256"])
    if not enough:
        raise RuntimeError(f"Only {len(chosen)} Finnish works passed the source audit")
    return selected


def draw_inputs(selected, end):
    existing = read(OUT / "DRAWS.json")
    if existing:
        return existing
    detector = verify(read(LANE1 / REHEARSAL / "ASSETS.json")["detector"], DETECTOR)
    packets, answers, rejects = {}, {}, {}
    invalid = rehearsal.InvalidCopySupply
    apply = recipe.allocation.apply

    def check_copy(*args):
        crib, tied, stats = apply(*args)
        if stats["wrong"] or stats["supplied_conflicts"]:
            raise invalid(stats)
        return crib, tied, stats

    # Each case gets its own private-in-this-run opened answer record. No
    # development command reads the T records or their generated solve traces.
    seeds = set()
    with patch.multiple(recipe, INPUTS=folder("packets"), DETECTOR=DETECTOR), patch.object(
            recipe.allocation, "apply", check_copy):
        for tag, book in selected.items():
            rejected = []
            for _ in range(DRAW_LIMIT):
                if awake() >= end:
                    raise TimeoutError("Awake deadline during W4 draws")
                master, shuffle = randbits(160), randbits(160)
                assert master != shuffle and master not in seeds and shuffle not in seeds
                seeds.update((master, shuffle))
                try:
                    with patch.object(recipe, "FINNISH", (tag,)):
                        cases, answer = recipe.generate({tag: book}, masters={tag: (master, shuffle)})
                except invalid as error:
                    rejected.append(dict(seed=master, counts=error.args[0]))
                    continue
                break
            else:
                raise RuntimeError(f"All draws failed the inherited copy-supply check for {tag}")
            rejects[tag] = len(rejected)
            answer_path = folder("answers") / f"{tag}.json"
            write(answer_path, answer[tag] | dict(rejected_draws=rejected))
            answer_path.chmod(0o600)
            answers[tag] = pin(answer_path)
            packets.update(cases)
    assert len({spec["packet"]["sha256"] for spec in packets.values()}) == len(packets)
    return checkpoint("DRAWS", "DRAWN", packets=packets, answers=answers, detector=detector,
                      rejects=rejects, recipe="1902 W4, 480 direct plus detected copies; "
                      "first valid copy supply per book, at most 64 independent draws")


if __name__ == "__main__":
    initialize()
    if not (OUT / "STAGE0.json").exists():
        try:
            stage0()
        except Exception as error:
            checkpoint("STAGE0", "STOP", error=repr(error))
            raise
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1_INPUTS")
    draw_inputs(sources(end), end)
