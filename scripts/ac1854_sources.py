"""Pin unseen public prose and audit prior Noita source records."""

from hashlib import sha256
import json
import re
import subprocess
from pathlib import Path

from ac1854_setup import EXCLUDES, LANGS, ROOT, WORK, book_text, corpus, fetch, git, pin, tick, write
from cz1759_sources import normalize

CANDIDATES = {
    "en": ((30689, "The Brass Bottle"), (11521, "A Beleaguered City"),
           (28459, "In Brief Authority"), (68496, "Dwala"),
           (59918, "The Story of a Governess"), (58462, "The Story of Valentine and His Brother")),
    "fi": ((74992, "Orjavallan perintö"), (21265, "Pohjavirtoja"),
           (47622, "Naiskohtalo"), (43836, "Oukkari"), (50711, "Salliman oikkuja"),
           (72358, "Palaavien parissa"), (47381, "Samasta kodista"),
           (78856, "Ensi aste"), (75647, "Kuin unta näkeväiset"),
           (45127, "Kappale kahden matkaa"), (52672, "Kaksikymmentä"),
           (24511, "Helenan perhe")),
}
CANDIDATE_MANIFESTS = (
    "results/starprop_1083_20261105/RESERVATIONS1083.json",
    "results/marathon85_1079_20261105/RESERVATIONS1079.json",
)
RESERVATION_INDICES = (
    "results/marathon113_1243_20261110/RESERVATION_AUDIT1243.json",
    "results/marathon113_1243_20261110/RESERVATION_AUDIT1243_LATEST.json",
)
SOURCE_STEMS = (
    "source", "book", "corpora", "seed", "freeze", "roster", "protocol", "commitment",
    "manifest", "freshness", "provenance", "reservation", "pin", "panel",
)


def allowlist(revision):
    selectors = ["notes/*.md", "scripts/*.py", "scripts/*.md", "data/research-map.json",
                 "data/reference_texts/*", "README.md"]
    selectors.extend(f"results/{prefix}/*{stem}*.{ext}"
                     for prefix in ("*", "*/*") for stem in SOURCE_STEMS
                     for ext in ("json", "jsonl", "md", "csv"))
    positives = [f":(top,glob,icase){value}" for value in selectors]
    negatives = [f":(top,glob,icase,exclude)**/*{term}*{suffix}"
                 for term in EXCLUDES for suffix in ("", "/**")]
    names = git("ls-tree", "-r", "-z", "--name-only", revision,
                "--", "notes", "scripts", "data/reference_texts", "data/research-map.json",
                "README.md").decode().split("\0")
    # Match metadata in tracked Git objects, via an explicit positive and
    # negative path menu. No raw, scratch, ignored, or arbitrary result files.
    tracked = git("ls-files", "-z", "--", *positives, ":(top,glob,icase,exclude)results/**/generated/**", *negatives).decode().split("\0")
    # The audited revision is HEAD before the task freeze. The tree check for
    # non-results paths rejects any new or locally staged additions.
    known = set(names)
    selected = sorted(path for path in set(tracked) if path and
                      (path.startswith("results/") or path in known) and
                      not any(term in path.lower() for term in EXCLUDES))
    assert all(not any(term in path.lower() for term in EXCLUDES) for path in selected)
    return selected


def audit(revision, specs):
    # These two older receipts are lists of eligible candidates made before
    # generating decks, and the indices aggregate those and other mentions.
    # Check actual-use receipts and every unclassified match separately.
    for path in CANDIDATE_MANIFESTS:
        prior = json.loads(git("show", f"{revision}:{path}"))
        assert prior["before_any_plant"] and prior["used_ids"] == []
    for path in RESERVATION_INDICES:
        prior = json.loads(git("show", f"{revision}:{path}"))
        assert "conservatively reserved" in prior["rule"]
    list_sources = set(CANDIDATE_MANIFESTS + RESERVATION_INDICES)
    hits = {number: set() for number in specs}
    patterns = {}
    pref = {}
    for number, spec in specs.items():
        num = str(number).encode()
        title = spec["title"].encode().lower()
        bare = normalize(spec["title"]).encode()
        hashes = [spec["raw"]["sha256"].encode(), spec["normalized_sha256"].encode()]
        identity = (rb"(?:\b(?:pg|gutenberg|ebook|etext)[#:_ /-]*|"
                    rb"/(?:epub|ebooks|files|etext)/|"
                    rb'"(?:id|pg|work|book|ebook|number|gutenberg_id|source_id|book_id)"\s*:\s*"?|'
                    rb'(?<![a-z0-9])(?:en|fi)[_ /-])' + num + rb"(?!\d)")
        spelling = rb"(?<![a-z0-9])(?:" + re.escape(title) + rb"|" + re.escape(bare) + rb")(?![a-z0-9])"
        patterns[number] = re.compile(rb"|".join((identity, spelling, *hashes)), re.I)
        pref[number] = (num, title, bare, *hashes)
    paths = allowlist(revision)
    manifest = WORK / "ac1854_source_audit_paths.txt"
    manifest.write_text("".join(f"{revision}:{name}\n" for name in paths))
    amount = 0
    with manifest.open("rb") as stream, subprocess.Popen(
            ["git", "-c", "pack.threads=1", "cat-file", "--batch"], cwd=ROOT,
            stdin=stream, stdout=subprocess.PIPE) as proc:
        assert proc.stdout is not None
        try:
            for name in paths:
                tick(reserve=90)
                header = proc.stdout.readline().split()
                assert len(header) == 3 and header[1] == b"blob", name
                size = int(header[2])
                data = proc.stdout.read(size).lower()
                assert len(data) == size and proc.stdout.read(1) == b"\n"
                amount += size
                for number, pattern in patterns.items():
                    if any(marker in data for marker in pref[number]) and pattern.search(data):
                        hits[number].add(name)
        finally:
            proc.stdout.close()
        assert proc.wait(timeout=10) == 0
    return dict(revision=revision, paths=len(paths), bytes_read=amount, allowlist=pin(manifest),
                match_paths={number: sorted(cells) for number, cells in hits.items()},
                usage_or_unclassified={number: sorted(cells - list_sources)
                                       for number, cells in hits.items()},
                candidate_or_index_only={number: sorted(cells & list_sources)
                                         for number, cells in hits.items()},
                scope="Named tracked public source metadata, books, notes, and code at the "
                      "pre-task revision; unpublished source provenance is unobservable.")


def prepare(revision):
    specs = {}
    unavailable = []
    for lang, candidates in CANDIDATES.items():
        for number, title in candidates:
            tick(reserve=120)
            try:
                path, url = fetch(number)
            except FileNotFoundError:
                unavailable.append(number)
                continue
            header, body = book_text(path.read_bytes())
            declared = re.search(r"^Language:\s*(\w+)", header, re.I | re.M)
            expected = {"en": "english", "fi": "finnish"}[lang]
            assert not declared or declared[1].lower() == expected, number
            title_pattern = r"\b" + re.escape(normalize(title)) + r"\b"
            assert re.search(title_pattern, normalize(header) + " " + body[:1200]), number
            middle = corpus(body)
            assert len(middle) >= 10_000, number
            specs[number] = dict(id=number, title=title, language=lang, url=url,
                                 catalog=f"https://www.gutenberg.org/ebooks/{number}",
                                 raw=pin(path), normalized_sha256=sha256(body.encode()).hexdigest(),
                                 middle_half_tokens=len(middle))
    audit_result = audit(revision, specs)
    picked = {lang: [number for number, _ in CANDIDATES[lang] if number in specs and
                     not audit_result["usage_or_unclassified"][number]][:2] for lang in LANGS}
    receipt = dict(books=specs, selected_ids=picked, unavailable=unavailable, audit=audit_result)
    write("SOURCES.json", receipt)
    assert all(len(ids) == 2 for ids in picked.values()), picked
    assert len({specs[number]["normalized_sha256"] for ids in picked.values()
                for number in ids}) == 4
    return receipt


def load_pilot(receipt):
    bodies, tokens = {}, {}
    for number in (number for ids in receipt["selected_ids"].values() for number in ids):
        spec = receipt["books"][str(number)]
        path = Path(spec["raw"]["path"])
        if not path.is_file():
            fetch(number)
        assert pin(path) == spec["raw"]
        _, body = book_text(path.read_bytes())
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        bodies[number], tokens[number] = body, corpus(body)
        assert len(tokens[number]) == spec["middle_half_tokens"]
    return bodies, tokens
