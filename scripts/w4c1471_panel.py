"""Reserve, seal, solve and grade the conditional fresh W4 practice panel."""
from collections import Counter
import copy
import csv
from dataclasses import replace
from hashlib import sha256
from io import StringIO
from pathlib import Path
from random import Random
import re
import subprocess
import unicodedata
from urllib.request import Request, urlopen

from cl1466_engine import load_case
from lb1394_common import LENGTHS, PREFIXES, READERS
from sc1409_replay_io import pin, read, text_hash, verify, write
from w4c1471_grade import grade_w4, w4_physical
from w4c1471_inputs import case_for, check_root, root_job, root_path, save_case, with_prefixes
from w4c1471_run import CAP, LANE1, LIMIT, commit_paths, ensure_committed, frozen, jobs, seal_runs, solve_job
from w4c1471_sampler import definitions, sampler
from w4c1471_watch import OUT, WORK, checkpoint, remaining

PLANTS = ("panel_en0", "panel_fi0", "panel_en1", "panel_fi1")
NULL = "panel_null"
SOURCE_SPECS = (
    "results/freshgate716c_1412_20261118/FRESH_CHOICE.json",
    "results/layoutdec_1460_20261119/PROTOCOL.json",
    "results/clauselean_1466_20261119/FREEZE.json",
    "results/styleen29_1468_20261119/SOURCE_RESERVATION.json",
    "results/structgate716_1470_20261119/SOURCES.json",
)
METADATA = re.compile(
    r"(?:[A-Z0-9_]*(?:RESERV|USED_WORKS|FRESH_(?:CHOICE|SOURCES)|SOURCE_(?:AUDIT|POOL|SCORES))"
    r"[A-Z0-9_]*|SOURCES[A-Z0-9_]*|BOOKS[A-Z0-9_]*|PLANT_FREEZE|SEALED_INPUTS)\.json\Z"
)
PG_ID = re.compile(r"(?i)(?:PG\s*:\s*|gutenberg\.org/(?:ebooks/|files/|cache/epub/))(\d+)")
HEX = re.compile(r"[0-9a-f]{64}\Z")
POOL_URL = "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv"


def norm(text):
    return " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", text.lower())
                               .encode("ascii", "ignore").decode()))


def hash_normalized(text):
    return sha256(text.encode()).hexdigest()


def source_history():
    """Inspect reservation metadata, including the four requested lineages."""
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", "results", "notes/pending"])
    paths = set(map(Path, SOURCE_SPECS))
    paths.update(Path(path) for path in raw.decode().split("\0") if path and
                 (METADATA.fullmatch(Path(path).name) or
                  (path.startswith("notes/pending/") and path.endswith("_IDEAS_ROWS.md"))))
    # Also pick up committed directions already present in adjacent lanes.
    # Read only named or classified reservation metadata.
    for clone in (LANE1, LANE1.with_name(LANE1.name + "-lane3")):
        live = subprocess.check_output(["git", "-C", str(clone), "ls-files", "-z", "--", "results"])
        for relative in live.decode().split("\0"):
            path = Path(relative)
            if not METADATA.fullmatch(path.name):
                continue
            if not path.exists() and (clone / path).is_file():
                paths.add(clone / path)
    ids, aliases, hashes, body_specs = set(), set(), set(), {}

    def visit(item, metadata_path, field=""):
        if isinstance(item, dict):
            for k, value in item.items():
                if k in {"plaintext", "ciphertext", "crib", "key", "witness"}:
                    continue
                if k == "body" and isinstance(value, dict):
                    body_path = Path(value.get("path", "."))
                    if ({"books", "sources"} & set(body_path.parts)
                            and not {"scratch", "answers", "packets"} & set(body_path.parts)
                            and body_path.suffix == ".txt" and value.get("sha256")):
                        root = Path.cwd() if not metadata_path.is_absolute() else metadata_path.parents[
                            len(metadata_path.parts) - metadata_path.parts.index("results") - 1]
                        source = root / body_path
                        if source.is_file():
                            body_specs[source] = value | {"path": str(source)}
                visit(value, metadata_path, k)
        elif isinstance(item, list):
            for value in item:
                visit(value, metadata_path, field)
        elif isinstance(item, str):
            ids.update(int(m) for m in PG_ID.findall(item))
            if field in {"title", "titles", "title_aliases"}:
                aliases.add(norm(item))
            if HEX.fullmatch(item):
                hashes.add(item)
        elif isinstance(item, int) and field in {"pg", "pg_id", "PG_aliases", "gutenberg_id"}:
            ids.add(item)

    for path in sorted(paths):
        if path.suffix == ".json":
            visit(read(path), path)
        else:
            ids.update(int(m) for m in PG_ID.findall(path.read_text()))
    return ids, aliases, hashes, body_specs, paths


def fetch(url, limit, timeout=20):
    assert remaining() > 1320
    req = Request(url, headers={"User-Agent": "Public prose for synthetic puzzle research"})
    with urlopen(req, timeout=timeout) as response:
        data = response.read(limit + 1)
    if not 0 < len(data) <= limit:
        raise ValueError("Unexpected public source length")
    return data


def public_pool():
    path = WORK / "sources/pg_catalog.csv"
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        path.write_bytes(fetch(POOL_URL, 65_000_000, 40))
    return list(csv.DictReader(StringIO(path.read_text(encoding="utf-8-sig")))), pin(path)


def fetch_book(pg, title, language):
    path = WORK / "sources" / f"pg{pg}.txt"
    catalog_url = f"https://www.gutenberg.org/ebooks/{pg}"
    digits = "/".join(str(pg)[:-1])
    urls = (
        f"https://gutenberg.pglaf.org/{digits}/{pg}/{pg}-0.txt",
        f"https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt",
        f"{catalog_url}.txt.utf-8",
    )
    for url in urls:
        try:
            raw = path.read_bytes() if path.exists() else fetch(url, 4_000_000, 12)
            edition = raw.decode("utf-8-sig")
            start, end = [re.search(r"^\*\*\*\s*" + marker + r" OF .*?\*\*\*\s*$", edition, re.I | re.M)
                          for marker in ("START", "END")]
            if not start or not end or start.end() >= end.start():
                raise ValueError("Missing public edition delimiters")
            marker = norm(start.group())
            if not (norm(title) in marker or marker.endswith(f"ebook {pg}")):
                raise ValueError("Public edition title mismatch")
            body = edition[start.end():end.start()]
            if len(norm(body)) < 10_000:
                raise ValueError("Public edition too short")
        except (OSError, ValueError):
            continue
        path.write_bytes(raw)
        dest = path.with_suffix(".body.txt")
        dest.write_text(body)
        return dict(id=f"PG:{pg}", title=title, language=language, url=catalog_url, download=url,
                    body=pin(dest), raw=pin(path))
    return None


def candidate_books(pool, language, excluded, titles):
    rows = []
    for row in pool:
        if row.get("Language") != language or row.get("Type") != "Text":
            continue
        pg = int(row["Text#"])
        title = row["Title"]
        if pg in excluded or norm(title) in titles or norm(title.split(":")[0]) in titles:
            continue
        if not row["Authors"] or ";" in row["Authors"] or re.search(r"\b(translator|editor)\b",
                                                                    row["Authors"], flags=re.I):
            continue
        subject = (row.get("Subjects", "") + " " + row.get("Bookshelves", "")).lower()
        if not re.search(r"fiction|romance|romaani|novel|literature", subject):
            continue
        if re.search(r"\b(short stories|poetry|drama|juvenile|anthology)\b", subject):
            continue
        rows.append((pg, title, row["Authors"]))
    Random(1471009000 + (language == "fi")).shuffle(rows)
    return rows


def reserve(ns):
    ids, titles, hashes, bodies, paths = source_history()
    pool, catalog = public_pool()
    chosen = {}
    for language in ("en", "fi"):
        roster = candidate_books(pool, language, ids, titles)
        for pg, title, author in roster[:30]:
            book = fetch_book(pg, title, language)
            if not book:
                continue
            normalized = ns["normalize"](Path(book["body"]["path"]).read_text())
            digest = hash_normalized(normalized)
            if digest in hashes or book["body"]["sha256"] in hashes or book["raw"]["sha256"] in hashes:
                continue
            chosen[f"panel_{language}{sum(k.startswith(f'panel_{language}') for k in chosen)}"] = dict(
                book, author=author, normalized_body_sha256=digest)
            ids.add(pg)
            titles.add(norm(title))
            hashes.add(digest)
            if f"panel_{language}1" in chosen:
                break
    assert set(chosen) == set(PLANTS), "Could not reserve two new books in each language"
    return chosen, dict(book_pool=catalog, pool_url=POOL_URL, metadata_files=len(paths),
                        metadata_paths_sha256=hash_normalized("\n".join(map(str, sorted(paths)))),
                        source_lineage=[pin(p) for p in SOURCE_SPECS],
                        catalog_ids_checked=len(ids) - len(chosen),
                        normalized_or_raw_digest_checks=len(hashes) - len(chosen),
                        available_prior_bodies=len(bodies), chosen=chosen), hashes, bodies


def validate_null(parent, null, seed, key, ns):
    """Independently invert each shuffled row, replay its key, then reshuffle."""
    rng = Random(seed)
    recovered = []
    for plain, before, after, known in zip(key["plaintext"], parent.ciphertext, null.ciphertext,
                                           PREFIXES, strict=True):
        tail = before[known:]
        order = list(range(len(tail)))
        for _ in range(100000):
            for i in range(len(order) - 1, 0, -1):
                j = rng.randrange(i + 1)
                order[i], order[j] = order[j], order[i]
            candidate = [tail[i] for i in order]
            if (candidate != tail and candidate[0] != before[known - 1] and
                    all(a != b for a, b in zip(candidate, candidate[1:]))):
                break
        else:
            raise ValueError("Matched null could not be replayed")
        assert before[:known] == after[:known] and Counter(candidate) == Counter(tail)
        assert candidate == after[known:]
        restored = [None] * len(tail)
        for i, original_index in enumerate(order):
            restored[original_index] = after[known + i]
        recovered.append(after[:known] + restored)
        assert recovered[-1] == before
        replay = ns["encrypt"]([plain], key, 29)[0]
        assert replay == before and replay[:known] + [replay[known + i] for i in order] == after
    assert ns["decrypt"](recovered, key, 29) == key["plaintext"]


def panel_generate(ns, books, hashes, bodies):
    seeds = ensure_committed(OUT / "PANEL_SEEDS.json")
    definitions("fg1389_run.py", ("match_null",), ns)
    ns["copy"] = copy
    old_bodies = []
    for path, spec in sorted(bodies.items()):
        if pin(path)["sha256"] == spec["sha256"]:
            old_bodies.append(ns["normalize"](path.read_text(encoding="utf-8", errors="replace")))
    manifests = {}
    for name in PLANTS:
        spec = seeds["plants"][name]
        book = books[name]
        verified_body = Path(verify(book["body"])["path"]).read_text()
        normalized = ns["normalize"](verified_body)
        assert hash_normalized(normalized) == book["normalized_body_sha256"]
        for source_seed in spec["source_seed_order"]:
            try:
                text, offsets = ns["source"](verified_body, source_seed)
            except AssertionError:
                continue  # Fixed source geometry rejected this draw.
            windows = [normalized[i:i + max(LENGTHS)] for i in offsets]
            digest = text_hash(text)
            if digest in hashes or any(hash_normalized(w) in hashes for w in windows):
                continue
            if any(w in old for w in windows for old in old_bodies):
                continue
            break
        else:
            raise RuntimeError(f"No fixed-geometry source draw passed the alias audit for {name}")
        hashes.add(digest)
        hashes.update(map(hash_normalized, windows))
        old_bodies.append(normalized)
        key_seed = source_seed + seeds["key_seed_offset"]
        key, rejections = ns["wkey"](key_seed)
        cipher = ns["encrypt"](text, key, 29)
        assert tuple(map(len, text)) == LENGTHS and len(cipher) == 9
        assert ns["decrypt"](cipher, key, 29) == text
        case = case_for(dict(n=29, a=27, readers=list(READERS), language=name[6:8],
                             ciphertext=cipher, crib=text))
        case = with_prefixes(case, text, PREFIXES)
        assert sum(PREFIXES) == 449 and all(a != b for row in cipher for a, b in zip(row, row[1:]))
        answer = dict(key, plaintext=text)
        w4_physical(case.packet(), answer, text, case.names, case.moves)
        answer_path = WORK / "answers" / f"{name}.json"
        write(answer_path, answer)
        answer_path.chmod(0o600)
        manifests[name] = dict(packet=pin(save_case(name, case)), answer_commitment=pin(answer_path),
                               source_id=book["id"], source_seed=source_seed,
                               key_seed=key_seed, key_draws=sum(rejections),
                               verified_prior_bodies=len(old_bodies) - 1, exact_messages=9)
        if name == PLANTS[0]:
            info, tries = ns["match_null"](case.packet(), seeds["null_seed"])
            null = replace(case, ciphertext=info["ciphertext"])
            validate_null(case, null, seeds["null_seed"], answer, ns)
            manifests[NULL] = dict(packet=pin(save_case(NULL, null)), parent=name,
                                   shuffle_draws=tries, exact_reverse_shuffle_key_replays=9)
    return manifests


def stage3():
    protocol = frozen()
    assert read(OUT / "STAGE2.json")["panel_authorized"]
    checkpoint("STAGE3_START", status="FRESH_PANEL", lengths=list(LENGTHS),
               prefix_lengths=list(PREFIXES), cap=CAP, limit=LIMIT)
    ns = sampler(read(OUT / "PINS.json")["sampler"])
    books, audit, hashes, bodies = reserve(ns)
    checkpoint("PANEL_SOURCES", status="RESERVED_BEFORE_DRAWS", **audit)
    checkpoint("PANEL_SEEDS", status="FROZEN_BEFORE_DRAWS",
               plants={name: dict(source_seed_order=[1471003000000 + i + 100 * j for j in range(20)])
                       for i, name in enumerate(PLANTS)},
               key_seed_offset=10**13, null_seed=1471005000, solver_seed=1409,
               budget=protocol["budget_seconds"], text_limit=protocol["limit"])
    commit_paths("Freeze fresh W4 sources and seed schedule", [OUT])
    manifest = panel_generate(ns, books, hashes, bodies)
    checkpoint("PANEL_INPUT_SEAL", status="ANSWERS_HASHED_BEFORE_ANY_SOLVER_OUTPUT",
               cases=manifest, known=449, planted_roundtrips=36, reversible_null_rows=9)
    seal_commit = commit_paths("Seal fresh W4 panel inputs and answer commitments", [OUT])
    ensure_committed(OUT / "PANEL_INPUT_SEAL.json")
    outputs, roots = {}, {}

    def batch(labels):
        prior = {name: load_case(verify(manifest[name]["packet"])["path"]) for name in labels}
        timing = jobs(*(root_job(name, case) for name, case in prior.items()))
        for name in labels:
            roots[name] = dict(root=pin(root_path(name)), timing=timing[f"root_{name}"])
        children = jobs(*(solve_job(name, manifest[name]["packet"]["path"], root_path(name))
                          for name in labels))
        outputs.update(seal_runs(f"PANEL_OUTPUT_SEAL_{labels[0]}", children))

    # Keep enough time for the null even when the two last plants must drop.
    batch(PLANTS[:2])
    if remaining() > CAP + 420:
        batch((NULL, PLANTS[2]) if remaining() > 2 * CAP + 500 else (NULL,))
    for name in PLANTS[2:]:
        if name not in outputs and remaining() > CAP + 420:
            batch((name,))
    checkpoint("PANEL_OUTPUTS", status="SEALED_BEFORE_ANSWER_REVEAL", outputs=outputs,
               roots=roots, input_seal_commit=seal_commit)
    grades = {}
    for name, row in outputs.items():
        case = load_case(manifest[name]["packet"]["path"])
        answer = None if name == NULL else read(verify(manifest[name]["answer_commitment"])["path"])
        if row["output"]:
            verify(row["output"])
        check_root(name, case, answer)
        grades[name] = grade_w4(case, WORK / "outputs" / f"{name}.json", row["child"], answer)
    passes = sum(row["pass_98"] for row in grades.values())
    clean = NULL in grades and not grades[NULL]["certificates"]
    checkpoint("STAGE3", status="COMPLETE" if len(grades) == 5 else "AWAKE_TIME_LIMIT",
               cases=grades, passes=passes, null_clean=clean, handoff=passes >= 3 and clean,
               skipped=sorted(set((*PLANTS, NULL)) - grades.keys()))
