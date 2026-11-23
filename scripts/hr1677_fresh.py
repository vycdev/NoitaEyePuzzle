"""Build and independently round-trip one fresh English packet by the 1668 recipe."""

from dataclasses import asdict
from hashlib import sha256
from random import Random
import re
import shutil
from urllib.request import urlopen

from cl1466_engine import LayoutCase, load_case
from cr1413_common import opening, recipe
from cr1558_rules import direct_supports
from cs1464_engine import prefix_packet
from dt1568_prepare import CONTRACT, GEOMETRY, audit_root, make_context, source_corpus
from fg1389_sources import norm, normalized_body
from fm1577_common import encrypt
from ft1578_runtime import Child, ROOT, awake, pin, read, verify, write
from hr1677_common import ARCHIVE, LANE1, WORK, paths
from nj1606_common import CUTS_960, check_packet, mask, protected_positions, replay, shuffle
from sp1665_search import prefix_case

WORK_ID = 21583
TITLE = "Children of the Tenements"
CATALOG = f"https://www.gutenberg.org/ebooks/{WORK_ID}"
TEXT = f"https://www.gutenberg.org/cache/epub/{WORK_ID}/pg{WORK_ID}.txt"
SEEDS = dict(zip(("text", "key", "branch", "shuffle"), range(1677000000, 1677000004), strict=True))


def sources():
    # Keep novelty lookups to exact named tracked/source receipts, never packets or answers.
    allow = [ARCHIVE / "SOURCES.json", ROOT / "results/lift840_1672_20261123/SOURCES.json",
             ROOT / "results/prefixclass37_1675_20261123/STAGE0.json"]
    for clone in [LANE1, *(LANE1.with_name(f"NoitaEyePuzzle-lane{i}") for i in range(2, 16))]:
        if not clone.is_dir():
            continue
        import subprocess
        names = subprocess.check_output(["git", "-C", str(clone), "ls-tree", "--name-only", "HEAD:results"],
                                        text=True, timeout=15).splitlines()
        for name in (n for n in names if re.search(r"_1676_\d{8}$", n)):
            for filename in ("SOURCES.json", "PACKETS.json", "SOURCE_USAGE.json", "PROTOCOL.json", "STAGE0.json"):
                path = clone / "results" / name / filename
                if path.is_file():
                    allow.append(path)
    return allow


def build_source():
    directory = WORK / "sources"
    directory.mkdir(exist_ok=True)
    raw = directory / f"pg{WORK_ID}.txt"
    if not raw.exists():
        with urlopen(TEXT, timeout=30) as response:
            data = response.read(5_000_001)
        assert 10_000 < len(data) <= 5_000_000
        raw.write_bytes(data)
    data = raw.read_text(encoding="utf-8-sig")
    start = re.search(r"^\*\*\*\s*START OF [^\n]+", data, re.I | re.M)
    end = re.search(r"^\*\*\*\s*END OF [^\n]+", data, re.I | re.M)
    assert start and end and start.end() < end.start()
    assert norm(TITLE) in norm(data[:start.start()])
    assert re.search(r"^Language:\s*English\s*$", data[:start.start()], re.I | re.M)
    body = directory / "fresh-en.txt"
    body.write_text(data[start.end():end.start()], encoding="utf-8")
    normalized = sha256(normalized_body(body.read_text()).encode()).hexdigest()
    needles = (f"pg:{WORK_ID}", f"ebooks/{WORK_ID}", f"pg{WORK_ID}", normalized,
               pin(raw)["sha256"], pin(body)["sha256"])
    receipts = []
    for path in sources():
        record = path.read_text().lower()
        assert not any(needle in record for needle in needles) and norm(TITLE) not in norm(record), path
        receipts.append(pin(path))
    return dict(id=f"PG:{WORK_ID}", title=TITLE, catalog=CATALOG, url=TEXT, raw=pin(raw),
                body=pin(body), normalized_body_sha256=normalized, prior_receipts=receipts,
                prior_1676_receipts=sum("_1676_" in x["path"] for x in receipts))


def build(end):
    source = build_source()
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    branch = Random(SEEDS["branch"]).randrange(len(branches))
    edits = branches[branch]
    keep = [pair for pair in direct_supports(geometry["S3"]["windows"])
            if not set(map(tuple, edits)).intersection(pair)]
    env = recipe()
    env["geometry"] = lambda: dict(geometry, S3=dict(geometry["S3"], edit_cells=edits,
                                                     retained_copy_equalities=keep))
    text, provenance = env["source"](source_corpus(source), SEEDS["text"], "P")
    n, a = 37, 27
    readers = [n*x // a for x in range(a)]
    ring = make_context(readers)
    key, retries = ring["keygen"](SEEDS["key"], n)
    key["plaintext"] = text
    cipher = ring["encrypt"](text, key, n)
    assert cipher == encrypt(text, key["q"], key["T"], readers)
    assert opening(cipher, geometry["opening_pairs"], env["lcp"])
    assert all(a != b for body in cipher for a, b in zip(body, body[1:]))
    full = asdict(LayoutCase(n, a, {}, {0: list(range(n))}, cipher, text, "-", "-", readers))
    for field in ("moves", "names"):
        full[field] = list(full[field].items())
    check_packet(full, n)
    packet_path, root_path, answer_path = paths("fresh-en-960")
    packet = mask(full, CUTS_960)
    physical = replay(packet, key, "L1249")
    write(packet_path, packet)
    write(answer_path, key)
    answer_path.chmod(0o600)
    protected = protected_positions()
    assert len(protected) == 185
    null, evidence = shuffle(packet, CUTS_960, protected, SEEDS["shuffle"])
    assert all(sorted(x) == sorted(y) for x, y in zip(null["ciphertext"], cipher, strict=True))
    assert all(x[:count] == y[:count] for x, y, count in zip(null["ciphertext"], cipher, CUTS_960, strict=True))
    assert all(null["ciphertext"][m][i] == cipher[m][i] for m, i in protected)
    null_path, _, _ = paths("fresh-en-960-shuffle")
    write(null_path, null)
    dependencies = read(ARCHIVE / "PACKETS.json")["dependencies"]
    assets = LANE1 / "generated/sealed37_1668/assets"
    exporter_spec = dependencies["exporter"]
    exporter = WORK / "solver/root_export"
    verify(exporter_spec, assets / exporter.name)
    shutil.copy2(assets / exporter.name, exporter)
    exporter_pin = verify(exporter_spec, exporter)
    tables = {name: verify(next(p for p in dependencies["selector"] if p["path"].endswith("/" + name)),
                           assets / name) for name in ("lm_en.bin", "S_en.bin")}
    case = load_case(packet_path)
    case.lm, case.source_model = (tables[name]["path"] for name in ("lm_en.bin", "S_en.bin"))
    prefix = WORK / "tmp/fresh.prefix.txt"
    export = WORK / "tmp/fresh.export.json"
    prefix_packet(case, prefix, 90)
    cap = min(90, end-awake())
    assert cap > 0
    child = Child("nj1606_prepare.py", ("--export", exporter, prefix, export),
                  WORK / "solver/fresh-root.log", cap)
    timing = child.wait()
    assert timing["returncode"] == 0 and timing["watchdog"] is None, timing
    fields = ("status", "root_domains", "root_complete", "root_consistent")
    reduced = {field: read(export)[field] for field in fields}
    audited = audit_root(reduced, prefix_case(case), key)
    write(root_path, reduced)
    return dict(source=source, seeds=SEEDS, branch=branch, packet=pin(packet_path), root=pin(root_path),
                answer=pin(answer_path), matched_shuffle=pin(null_path), protected=len(protected),
                shuffle_construction=evidence, root_exporter=exporter_pin, root_export_timing=timing,
                root_audit=audited, forward_and_reverse=physical, cuts=CUTS_960,
                rejected_row_draws=sum(retries)-len(retries), recipe_provenance=provenance)
