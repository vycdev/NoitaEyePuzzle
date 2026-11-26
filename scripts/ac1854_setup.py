"""Rebuild the step 1854 geometry and supply known-key Noita practice decks."""

from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import re
import subprocess
import time

from cz1759_model import prefix_lengths
from el1774_model import Practice, paired_moves, verify_archive_predicates
from en1840_measure import CSV, CORPUS, REPAIRS, SKELETON, WINDOWS, bijective, rebuild, s3_windows
from fm1577_common import decrypt, encrypt
from nj1775_model import bank, separated
from vd1852_setup import inverse_physical
from vd1852_sources import book_text, corpus

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("results/advcycle_1854_20261126")
WORK = OUT / "generated"
PARENT = Path("results/editneigh_1840_20261126/PROTOCOL.json")
PARENT2 = Path("results/editneigh2_1842_20261126/PROTOCOL.json")
FRAME1852 = Path("results/valuedeck_1852_20261126/STAGE0.json")
FRAME1850 = Path("results/forkdrift3_1850_20261126/STAGE0.json")
N = 83
LAWS = ("L1249", "free", "W4", "W6")
LANGS = ("en", "fi")
LEDGER_QUERY = (
    r"copycycles83|orbits1337|commutebb|commtrim|sharedname1741|digitmap1740|lag83|"
    r"pmg-powers|passage.map.group.structure|same.{0,22}cycle.{0,22}power|"
    r"cycle.consisten|difference potential|gain graph|voltage graph|"
    r"synchroni[sz].{0,80}(relabell|cycle|offset)|"
    r"(relabell|passage.map|window).{0,80}(powers of|common.{0,12}83.cycle)"
)
NEARBY = {
    "LAG83_AND_PROGRESSIVE_FORM_20261027": "Same-glyph lag and adjacent agreement, not offset-tagged window edges.",
    "COPYCYCLES83_20261122": "Conditional conjugate chart cycle-type compatibility; pilot kept Eye scoring closed.",
    "ORBITS_20261116": "Unweighted connectivity and orbit evidence from window arrows.",
    "COMMUTEBB_20261110": "1252 tests exact commutation and a common cyclic subgroup on whole retained maps.",
    "DIGITMAP_20261124": "Fact 67 tests exact maps in digit and affine groups using raw glyph names.",
    "SHAREDNAME_20261124": "Fact 68 tests exact common naming for three restricted groups.",
    "COMMTRIM_20261125": "Fact 71 tests exact commutative squares after 9/9 trim, rejecting some full-power premises.",
    "PASSAGE_MAP_GROUP_STRUCTURE_20261029": "PMG-powers uses actual W1/E2 offsets in an exact composition conflict. "
        "It has no mixed short-cycle closure count, injective best-edge fit, or matched pilot for either.",
    "VALUEDECK_20261126": "1852 tests within-message collisions under a fixed menu of 720 orders.",
}
EXCLUDES = ("private", "answer", "truth", "peel6_1851", "pl1851_", "sitesw4_1853", "sw1853_")


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, timeout=45)


def read(path):
    return json.loads(Path(path).read_bytes())


def write(name, value):
    path = OUT / name
    if path.exists():
        raise FileExistsError(path)
    tmp = WORK / f"ac1854_{name}.tmp"
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def pin(path):
    raw = Path(path).read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=sha256(raw).hexdigest())


def digest(value):
    text = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return sha256(text.encode()).hexdigest()


@cache
def start_anchor():
    return read(OUT / "START.json")["awake_anchor"]


def awake():
    return round(time.clock_gettime(time.CLOCK_UPTIME_RAW) - start_anchor(), 6)


def tick(reserve=0):
    if awake() + reserve >= 10800:
        raise TimeoutError("Step 1854 measured awake limit")


def clock(event, **details):
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(), awake_seconds=awake(), **details)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(row) + "\n")
    print(event, details, flush=True)
    tick()


def seed(label):
    return int.from_bytes(sha256(f"ADVCYCLE1854/{label}".encode()).digest()[:8], "big")


def fetch(number):
    path = WORK / f"ac1854_pg{number}.txt"
    parts = "/".join(str(number)[:-1])
    urls = [f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt",
            f"https://mirror.csclub.uwaterloo.ca/gutenberg/{parts}/{number}/{number}-0.txt",
            f"https://www.gutenberg.org/ebooks/{number}.txt.utf-8",
            f"https://mirrors.xmission.com/gutenberg/{parts}/{number}/{number}-0.txt",
            f"https://mirror.csclub.uwaterloo.ca/gutenberg/{parts}/{number}/{number}.txt"]
    for url in urls:
        if not path.exists():
            env = dict(os.environ, TMPDIR=str(WORK.resolve()), XDG_CACHE_HOME=str(WORK.resolve()))
            proc = subprocess.run(["curl", "-fLsS", "--connect-timeout", "8", "--max-time", "22",
                                   "-o", str(path), url], env=env, cwd=ROOT)
            if proc.returncode:
                path.unlink(missing_ok=True)
                continue
            path.with_suffix(".url").write_text(url + "\n")
        return path, path.with_suffix(".url").read_text().strip()
    raise FileNotFoundError(f"Public Gutenberg text {number}")


def development_books():
    plain, specs = {}, {}
    for slot, spec in read(PARENT)["pilot"]["books"].items():
        number = spec["id"]
        raw = next((Path(x["path"]) for x in (spec["raw"], spec["source_pin"])
                    if Path(x["path"]).is_file() and pin(x["path"]) == x), None)
        if raw is None:
            raw, url = fetch(number)
        else:
            url = None
        _, body = book_text(raw.read_bytes())
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        plain[number] = body
        specs[slot] = dict(id=number, title=spec["title"], raw=pin(raw), url=url,
                           normalized_sha256=spec["normalized_sha256"])
    return plain, specs


def practice_model(frame, windows, bodies):
    return Practice(dict(frame, planted_windows=windows), bodies)


def practice(case, law, book, model):
    text_seed, bank_seed, key_seed, m_seed = [seed(f"{case}/{purpose}")
                                               for purpose in ("text", "bank", "key", "advance")]
    text, offsets = model.source({"id": book}, text_seed)
    readers = bank("no-adjacent", bank_seed)
    assert separated(readers, N)
    reset, _, moves, _, rejected = paired_moves("C0nd" if law == "free" else law, readers,
                                               readers, key_seed, tick)
    verify_archive_predicates("C0nd" if law == "free" else law, reset, moves, readers)
    advance = Random(m_seed).randrange(1, N)
    to_physical = [(advance * i) % N for i in range(N)]
    from_physical = [to_physical.index(i) for i in range(N)]
    physical_bank = [to_physical[i] for i in readers]
    physical_moves = [[to_physical[row[from_physical[i]]] for i in range(N)] for row in moves]
    normal_reset = [reset[i] for i in to_physical]
    cipher = model.replay(text, normal_reset, moves, readers)
    assert cipher == encrypt(text, normal_reset, moves, readers)
    assert decrypt(cipher, normal_reset, moves, readers) == text
    assert inverse_physical(cipher, reset, physical_moves, physical_bank, advance) == text
    truth = [normal_reset.index(g) for g in range(N)]
    # A corresponding pair of cards clean at the two entrances stays
    # related by the same transport throughout a literal copy.
    clean_entries = {}
    starts = {(i, s) for i, s, _, _, _ in model.windows} | {(j, t) for _, _, j, t, _ in model.windows}
    for i, (letters, glyphs) in enumerate(zip(text, cipher, strict=True)):
        deck = list(normal_reset)
        touched = set()
        for t, (letter, glyph) in enumerate(zip(letters, glyphs, strict=True)):
            if (i, t) in starts:
                clean_entries[i, t] = set(deck) - touched
            assert deck[readers[letter]] == glyph
            if glyph not in touched:
                assert (truth[glyph] - t) % N == readers[letter]
            advanced = deck[1:] + deck[:1]
            row = moves[letter]
            touched.update(advanced[p] for p, old in enumerate(row) if p != old)
            deck = [advanced[old] for old in row]
    clean_pairs = 0
    for i, s, j, t, width in model.windows:
        left, right = cipher[i][s:s + width], cipher[j][t:t + width]
        assert bijective(zip(left, right, strict=True))
        for a, b in zip(left, right, strict=True):
            if a in clean_entries[i, s] and b in clean_entries[j, t]:
                assert (truth[b] - truth[a] - (t - s)) % N == 0
                clean_pairs += 1
    return cipher, truth, dict(case=case, law=law, book=book, source_offsets=offsets,
                              plaintext_sha256=digest(text), ciphertext_sha256=digest(cipher),
                              key_sha256=digest([reset, physical_bank, physical_moves, advance]),
                              advance=advance, row_rejects=rejected, cells=sum(map(len, cipher)),
                              both_clean_aligned_occurrences=clean_pairs)


def stage0():
    tick()
    base = git("rev-parse", "HEAD").decode().strip()
    from vd1852_stat import opening_geometry
    packet, names, headers, directions = rebuild()
    windows = s3_windows()
    tuples = [tuple(w[k] for k in "isjtn") for w in windows]
    parent = read(PARENT)["frame"]
    other = read(PARENT2)["pilot"]["frame"]
    assert [list(w) for w in tuples] == parent["planted_windows"] == other["planted_windows"]
    assert [w["id"] for w in windows] == list(range(18))
    frame = {k: parent[k] for k in ("opening_pairs", "opening_tree", "lengths")}
    assert prefix_lengths(packet) == list(map(tuple, frame["opening_pairs"]))
    assert opening_geometry(packet) == (frame["opening_pairs"], frame["opening_tree"])
    assert digest(packet) == read(FRAME1850)["geometry"]["body_sha256"]
    assert digest(packet) == read(FRAME1852)["framing"]["body_sha256"]
    records = []
    for w, (i, s, j, t, width) in zip(windows, tuples, strict=True):
        assert 0 <= s <= len(packet[i]) - width and 0 <= t <= len(packet[j]) - width
        assert bijective(zip(packet[i][s:s + width], packet[j][t:t + width], strict=True))
        records.append(dict(w, a=names[i], b=names[j], delta=t - s, delta_mod_83=(t - s) % N))
    assert sum(map(len, packet)) == 1027 and all(row["delta_mod_83"] for row in records)

    matches = {}
    for path in ("notes/IDEAS.md", "data/research-map.json"):
        raw = git("show", f"{base}:{path}")
        lines = [line for line, value in enumerate(raw.decode().splitlines(), 1)
                 if re.search(LEDGER_QUERY, value, re.I)]
        matches[path] = dict(pin(path), matching_lines=lines)
    nearby = {title: dict(pin(f"notes/{title}.md"), relation=relation)
              for title, relation in NEARBY.items()}
    public_corpus, specs = development_books()
    model = practice_model(frame, tuples, public_corpus)
    checks = [practice(f"stage0/{law}", law, specs["en0"]["id"], model)[2] for law in LAWS]
    assert all(row["cells"] == 1027 for row in checks)
    write("STAGE0.json", dict(
        ledger_revision=base, ledger=matches, query=LEDGER_QUERY, related_work=nearby,
        exact_duplicate=False, fact_67_68_71_pin=pin("notes/EYE_FACTS.md"),
        inputs=[pin(p) for p in (CSV, CORPUS, REPAIRS, SKELETON, WINDOWS, PARENT, PARENT2, FRAME1850, FRAME1852)],
        geometry=dict(frame, names=names, headers=headers, physical_directions=directions,
                      body_sha256=digest(packet), windows=records,
                      literal_copy_occurrences=sum(w["n"] for w in records)),
        known_key_roundtrips=checks, development_books=specs, eye_scores_opened=0,
    ))
    clock("stage0_complete", windows=18, body_glyphs=1027, roundtrips=4, duplicate=False)


if __name__ == "__main__":
    stage0()
