"""Pin the public Noita framing and audit books for step 1856."""
import csv
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from shutil import disk_usage
import subprocess
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
REL = Path("results/countfield_1856_20261126")
OUT = ROOT / REL
WORK = OUT / "generated"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PAIRS = tuple(combinations(range(9), 2))
TRIGRAMS = Path("data/derived/trigrams.csv")
PUBLIC_CSV = Path("data/raw/ngraham_trigrams.csv")
HEADERIN = Path("results/headerin_1827_20261126/STAGE0.json")
FRAME = Path("results/commtrim_1761_20261125/PROTOCOL.json")
LEDGERS = (Path("notes/IDEAS.md"), Path("data/research-map.json"))
PRIOR = tuple(Path("notes") / name for name in (
    "FRAMESUM_20261126.md", "FRAMESUM2_20261126.md", "HEADERIN_20261126.md",
    "ENDFIELD2_20261126.md", "FORM_TEMPLATES_20261102.md", "CRIBTREE_20261108.md",
    "KALEVALA_TREE_CRIBS_20261104.md",
))
START_UTC = "2026-11-26T16:18:17Z"
START_AWAKE = 1232810.00928875
LIMIT = 7200
CANDIDATES = {
    "en": ((35440, "A Little Book of Profitable Tales"),
           (77496, "Pretty creatures"), (77472, "Pan's garden"),
           (76499, "Hawaiian idylls of love and death"),
           (3635, "Mother: A Story"),
           (78481, "Miss Bracegirdle and others"),
           (79656, "The best short stories of 1916"),
           (20139, "Old Fogy")),
    "fi": ((77927, "Tuuli käy heidän ylitseen"), (77339, "Rajan lapset"),
           (53469, "Leeni: Kertomus"), (56194, "Suomalaisia sankareita II"),
           (13564, "Ensimmäiset novellit"), (13919, "Muistelmia ja matkakuvia")),
}
OWN_SCRIPTS = ("scripts/cf1856_setup.py", "scripts/cf1856_score.py", "scripts/cf1856_run.py")
OTHER_LANES = ("prefix6_1855", "pf1855_", "sitesw4_1853", "sw1853_")
PRIOR_SOURCE_REJECTIONS = {
    77927: "The initial read-only audit had a prior-use hit. Retain the exclusion after "
           "narrowing the audit to omit the reserved lane paths.",
}


def tick():
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - START_AWAKE
    if not 0 <= elapsed < LIMIT:
        raise TimeoutError(f"Step 1856 awake limit at {elapsed:.3f} seconds")
    return elapsed


def checkpoint(event, **payload):
    elapsed = tick()
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(elapsed, 3), **payload)
    with (OUT / "CLOCK.jsonl").open("a") as out:
        out.write(json.dumps(row) + "\n")
    print(row, flush=True)


def read(path):
    return json.loads((ROOT / path).read_text())


def save(name, payload):
    path = WORK / f"cf1856_{name}.tmp"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
    path.replace(OUT / name)


def digest(data):
    return sha256(data).hexdigest()


def pin(path):
    raw = (ROOT / path).read_bytes()
    return dict(path=str(path), sha256=digest(raw), bytes=len(raw))


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, timeout=60)


def prefix_lengths(bodies):
    return tuple(next((k for k, (a, b) in enumerate(zip(bodies[i], bodies[j])) if a != b),
                      min(len(bodies[i]), len(bodies[j]))) for i, j in PAIRS)


def extract():
    bodies = {name: [] for name in NAMES}
    with (ROOT / TRIGRAMS).open(newline="") as stream:
        for row in csv.DictReader(stream):
            values = bodies[row["message"]]
            index, glyph = int(row["index"]), int(row["value"])
            assert index == len(values) and glyph == int(row["digits_base5"], 5) and 0 <= glyph < 83
            values.append(glyph)
    ordered = [bodies[name] for name in NAMES]
    with (ROOT / PUBLIC_CSV).open(newline="", encoding="utf-8-sig") as stream:
        rows = csv.reader(stream)
        next(rows)
        raw = {int(row[0]): [int(glyph) for glyph in row[2:] if glyph] for row in rows}
    assert ordered == [raw[i] for i in range(9)]
    return ordered


def stage0():
    assert not (OUT / "STAGE0.json").exists()
    free = disk_usage(ROOT).free
    checkpoint("stage0_start", free_bytes=free)
    assert free >= 6 * 2**30
    start = process_time()
    revision = git("rev-parse", "HEAD").decode().strip()
    lines = extract()
    archive = read(HEADERIN)
    frame = read(FRAME)["framing"]
    assert archive["frame_pin"] == pin(FRAME)
    headers = [line[0] for line in lines]
    bodies = [line[1:] for line in lines]
    lengths = list(map(len, bodies))
    assert lengths == frame["lengths"] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    assert dict(zip(NAMES, headers, strict=True)) == archive["first_glyphs"]
    assert {line[0] for line in bodies} == {archive["common_next"]} == {66}
    pairs = [[i, j, d] for (i, j), d in zip(PAIRS, prefix_lengths(bodies), strict=True)]
    assert pairs == archive["pairs"] == frame["opening_pairs"]
    depths = sorted({row[2] for row in pairs})
    forks, fork_glyphs = [], []
    for depth in depths:
        prefixes = {}
        for i, body in enumerate(bodies):
            prefixes.setdefault(tuple(body[:depth]), {}).setdefault(body[depth], []).append(i)
        split, = (children for children in prefixes.values() if len(children) > 1)
        groups = sorted(split.values())
        glyphs = sorted([[group, glyph] for glyph, group in split.items()])
        expected = dict(archive["openings"])[depth]
        assert groups == sorted(expected) == sorted(dict(frame["opening_tree"])[depth])
        forks.append([depth, groups])
        fork_glyphs.append([depth, glyphs])
    assert depths == [2, 5, 9, 20, 24]
    assert {glyph for _, glyph in fork_glyphs[0][1]} == {48, 49}
    ledger = dict(
        dropped_classes=[],
        A="No Eye/null linear body-length test found for the three natural index orders.",
        B="Earlier header-length maximum rank correlation is a different statistic and predictor "
          "(IDEAS header-values row, p=.224609). No exact fork-depth or raw header-count test found.",
        C="FORM_TEMPLATES included number words as blanks in grammar-constrained full-key tests. "
          "CRIBTREE used solver feasibility, and KALEVALA_TREE used corpus continuations. "
          "None used a numbers-only prefix-distance score against the specified nulls.",
        D="FRAMESUM and FRAMESUM2 predict endpoint labels (including index labels) mod 83/125. "
          "No body-length-to-index or body-length-to-frame congruences mod 2..13 were found. "
          "The older END_CRT uses length residues to name deck sites and tests legality.",
        other="HEADERIN tests first-move survival. ENDFIELD2 tests closing alignments. "
              "No endpoint checksum, frame-index predictor, or closing test is included.",
    )
    save("STAGE0.json", dict(revision=revision, names=NAMES, lengths=lengths, frames=headers,
                             common_first_body_glyph=66, pair_lcp=pairs, forks=forks,
                             fork_glyphs=fork_glyphs, body_glyphs=sum(lengths),
                             body_hashes=[digest(bytes(line)) for line in bodies],
                             inputs=[pin(path) for path in (TRIGRAMS, PUBLIC_CSV, HEADERIN, FRAME,
                                                            *LEDGERS, *PRIOR)],
                             ledger=ledger, eye_scored=False))
    checkpoint("stage0_complete", pairs=len(pairs), forks=len(forks), drops=[],
               cpu_seconds=round(process_time() - start, 3))


def normalized(raw):
    source = raw.decode("utf-8-sig").replace("\r\n", "\n")
    start = re.search(r"(?im)^\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*\n", source)
    end = re.search(r"(?im)^\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK", source)
    assert start and end and start.end() < end.start()
    body = source[start.end():end.start()].lower()
    return " ".join(re.findall(r"[a-zåäö]+", body))


def audit_sources():
    """Read only tracked prose/code and named public provenance metadata."""
    start = process_time()
    checkpoint("stage1_source_audit_start")
    revision = read(REL / "STAGE0.json")["revision"]
    names = git("ls-tree", "-r", "--name-only", revision, "--", "notes", "scripts", "data",
                "results").decode().splitlines()
    eligible = []
    excluded_lane_paths = 0
    for path in names:
        if re.search(r"private|answer|truth|sealed|vault|(?:^|/)generated/", path, re.I):
            continue
        if ((path.startswith("notes/") and path.endswith(".md"))
                or (path.startswith("scripts/") and Path(path).suffix in (".py", ".cpp", ".js", ".md"))
                or path == "data/research-map.json"
                or (path.startswith("data/reference_texts/") and Path(path).suffix in (".md", ".json"))
                or (path.startswith("results/") and re.fullmatch(
                    r"(?:STAGE0|PROTOCOL|SOURCES?|SEEDS|BOOKS|CORPORA|.*SOURCE.*MANIFEST)"
                    r"[A-Z0-9_.-]*\.json", Path(path).name, re.I))):
            if any(lane in path.lower() for lane in OTHER_LANES):
                excluded_lane_paths += 1
            else:
                eligible.append(path)
    manifest = WORK / "cf1856_history_paths"
    manifest.write_text("".join(f"{revision}:{name}\n" for name in eligible))
    patterns = {}
    for books in CANDIDATES.values():
        for book, title in books:
            title_terms = re.findall(r"\w+", title.lower())
            words = r"\W+".join(map(re.escape, title_terms))
            if book == 53469:
                words = r"(?<!\w)leeni\W+kertomus"
            patterns[book] = (max(title_terms, key=len), re.compile(
                rf"(?:\b(?:pg|ebook|etext)[#:_ /-]*|/(?:ebooks|epub|files|etext)/|"
                rf"gutenberg.{{0,12}}|\bbook\s+){book}(?!\d)"
                rf'|"(?:id|pg|book|work|ebook|number|source_id|book_id|gutenberg|gutenberg_id)"'
                rf'\s*:\s*"?{book}(?!\d)'
                rf"|(?<!\w){words}(?!\w)", re.I))
    hits = {book: [] for book in patterns}
    with manifest.open("rb") as inputs, subprocess.Popen(
            ["git", "cat-file", "--batch"], cwd=ROOT, stdin=inputs, stdout=subprocess.PIPE) as proc:
        try:
            for path in eligible:
                tick()
                fields = proc.stdout.readline().split()
                assert len(fields) == 3 and fields[1] == b"blob", (path, fields)
                size = int(fields[2])
                raw = proc.stdout.read(size)
                assert len(raw) == size and proc.stdout.read(1) == b"\n"
                content = raw.decode("utf-8", errors="replace").lower()
                for book, (title_word, pattern) in patterns.items():
                    if (str(book) in content or title_word in content) and pattern.search(content):
                        hits[book].append(path)
        finally:
            proc.stdout.close()
        assert proc.wait(timeout=10) == 0
    save("SOURCE_AUDIT.json", dict(revision=revision, candidates=CANDIDATES,
                                    excluded_lane_paths=excluded_lane_paths,
                                    prior_source_rejections=PRIOR_SOURCE_REJECTIONS,
                                    eligible_paths=len(eligible), allowlist_pin=pin(manifest),
                                    hits=hits, selected_rule="First two source IDs per language with "
                                    "no prior public audit hit, a usable Gutenberg UTF-8 body, and "
                                    "at least 90,000 normalized characters."))
    checkpoint("stage1_source_audit_complete", paths=len(eligible),
               hit_counts={book: len(rows) for book, rows in hits.items()},
               cpu_seconds=round(process_time() - start, 3))


if __name__ == "__main__":
    import sys
    {"pins": stage0, "audit": audit_sources}[sys.argv[1]]()
