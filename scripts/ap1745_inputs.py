"""Pinned copy windows and the public-prose 83-card practice generator."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/arrowprior_1745"
OUT = WORK / "replay" if os.environ.get("AP1745_REPLAY") == "1" else ROOT / "results/arrowprior_1745_20261124"
CARDS = tuple(range(83))
BOOKS = {
    "en_train": "results/near_class_replication_20261025/generated/sources/pg1400.txt",
    "fi_train": "results/near_class_replication_20261025/generated/sources/pg11940.txt",
    "en_test": "results/near_class_recovery_gate_20261025/generated/sources/pg1342.txt",
    "fi_test": "results/near_class_recovery_gate_20261025/generated/sources/pg13920.txt",
}
DM = ROOT / "results/digitmap_1740_20261124"
SN = ROOT / "results/sharedname_1741_20261124"
START = ROOT / "results/arrowprior_1745_20261124/START.json"


def canonical(data):
    return (json.dumps(data, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def digest(data):
    return hashlib.sha256(canonical(data)).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, value, *, compact=False):
    tmp = WORK / "tmp" / path.name
    content = canonical(value) if compact else (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    tmp.write_bytes(content)
    tmp.replace(path)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def clock(event, **details):
    start = read(OUT / "START.json")
    elapsed = awake() - start["awake_anchor"]
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
               awake_seconds=round(elapsed, 3), **details)
    with (OUT / "CLOCK.jsonl").open("ab") as stream:
        stream.write(canonical(row))
    print(canonical(row).decode().strip(), flush=True)
    if elapsed >= start["awake_limit_seconds"]:
        raise TimeoutError("ARROWPRIOR1745 awake limit reached")
    return elapsed


def window_coordinates():
    """Scoring stages need coordinates alone, which were checked at replay."""
    return read(OUT / "STAGE0.json")["coordinates"]


def paired_cells(w):
    return [((w["i"], w["s"] + k), (w["j"], w["t"] + k)) for k in range(w["n"])]


def sequences(cipher, windows):
    return [[(cipher[i][s], cipher[j][t]) for (i, s), (j, t) in paired_cells(w)] for w in windows]


def replay_eyes():
    import da1743_inputs as replay
    from digitmap_1740_run import window_data

    receipts = {}
    original_write, original_clock = replay.write, replay.clock
    replay.write = lambda name, value: receipts.update({name: value})
    replay.clock = lambda *_args, **_details: awake()
    try:
        replay.stage0()
    finally:
        replay.write, replay.clock = original_write, original_clock
    evidence = receipts["STAGE0"]
    cipher, windows, ordered, _, backbone, _ = window_data()
    repaired = read(SN / "EYE.json")["repaired_windows"]
    branches = dict(primary=windows, backbone=[w for w in windows if w["id"] in backbone],
                    repaired=[{name: w[name] for name in ("i", "j", "s", "t", "n", "parent_window",
                                                         "parent_offset")} for w in repaired])
    assert json.loads(canonical(sequences(cipher, windows))) == json.loads(canonical(ordered))
    distinct = {b: sum(len(set(arrows)) for arrows in sequences(cipher, ws))
                for b, ws in branches.items()}
    return cipher, branches, dict(evidence, cell_pairs={b: sum(w["n"] for w in ws) for b, ws in branches.items()},
                                  distinct_window_arrows=distinct,
                                  ordered_arrow_sha256={b: digest(sequences(cipher, ws)) for b, ws in branches.items()})


def biased_rows(seed, key, share):
    """Bias support of the extra move to physical sources that are reader sites."""
    from fm1577_common import legal
    from sd1716_packets import READERS

    rng = random.Random(seed)
    near = [(site - 1) % 83 for site in READERS]
    rows = [row[:] for row in key["T"]]
    for letter in rng.sample(range(1, len(rows)), share):
        sites = rng.sample(near, 4)
        row = list(CARDS)
        for a, b in (sites[:2], sites[2:]):
            row[a], row[b] = row[b], row[a]
        assert legal(row, letter, READERS, "L1249", 83)
        rows[letter] = row
    return rows


def plant(case_id, book, source_seed, key_seed, windows, *, bias=0):
    from ds1484_packets import decrypt, encrypt
    from nj1606_common import replay
    from sd1716_packets import READERS, plant as committed_plant

    packet, key = committed_plant(case_id, ROOT / BOOKS[book], source_seed, key_seed)
    # The committed generator projects all 18 copies, then changes two cells.
    # Restore their pre-edit values to obtain the requested literal practice copies.
    for change in key["draw"]["changes"]:
        key["plaintext"][change["body"]][change["position"]] = change["before"]
    if bias:
        key["T"] = biased_rows(key_seed + 1_000_000_000_000, key, bias)
    text = key["plaintext"]
    cipher = encrypt(text, key["q"], key["T"], READERS)
    assert decrypt(cipher, key["q"], key["T"], READERS, [[None] * len(body) for body in text]) == text
    assert all(a != b for body in cipher for a, b in zip(body, body[1:]))
    packet.update(ciphertext=cipher, crib=[[None] * len(body) for body in text])
    physical = replay(packet, key, "L1249")
    pairs, counts = check_arrows(cipher, text, key, READERS, windows)
    reads = set(READERS)
    source_counts = [sum((p in reads) and row[(p - 1) % 83] != (p - 1) % 83 for p in CARDS)
                     for row in key["T"]]
    support = sum(sum(p != q for p, q in enumerate(row)) for row in key["T"])
    truth = [key["q"].index(card) for card in CARDS]
    proof = dict(roundtrip=physical, checks=pairs, distinct=counts, bias_rows=bias,
                 near_support=sum(source_counts), total_support=support, source_seed_used=key["source_seed"],
                 ciphertext_sha256=digest(cipher), arrows_sha256=digest(sequences(cipher, windows)),
                 reset_truth_sha256=digest(truth))
    return cipher, truth, proof


def check_arrows(cipher, text, key, readers, windows):
    """Follow physical card positions and check the constant entrance chart."""
    pushes = [[0] * 83 for _ in key["T"]]
    for row, push in zip(key["T"], pushes, strict=True):
        for new, old in enumerate(row):
            push[(old + 1) % 83] = new
    charts = []
    for body in text:
        pos = [key["q"].index(card) for card in CARDS]
        timeline = []
        for letter in body:
            timeline.append(tuple(pos.index(site) for site in CARDS))
            pos = [pushes[letter][p] for p in pos]
        charts.append(timeline)
    observations = sequences(cipher, windows)
    for w, observed in zip(windows, observations, strict=True):
        left, right = charts[w["i"]][w["s"]], charts[w["j"]][w["t"]]
        transport = dict(zip(left, right, strict=True))
        for ((i, s), (j, t)), (a, b) in zip(paired_cells(w), observed, strict=True):
            assert text[i][s] == text[j][t]
            site = readers[text[i][s]]
            assert (charts[i][s][site], charts[j][t][site]) == (a, b)
            assert transport[a] == b
    return sum(map(len, observations)), [len(set(arrows)) for arrows in observations]


def stage0():
    clock("stage0_begin")
    _, branches, replay = replay_eyes()
    _, _, proof = plant("roundtrip", "en_train", 17450001, 17450002, branches["primary"])
    replay["duplicate_check"] = {
        "1251": "Conditional copy-chart consistency, minimum releases and shifted ties.",
        "1279": "Practice source windows, opening distributions and copy-finder calibration.",
        "1413": "Known-letter propagation over tied copy cells on 29-card decks.",
        "1485": "Hidden-letter branching and supplied-reader support.",
        "P1/P2": "Physical glyph transforms and adjacent Hamming distance.",
        "1561": "Deck-level frequency and practice readability ranking.",
        "1740–1743": "Visible-digit groups, shared common naming constraints and relabelled digit similarity.",
        "verdict": "No exact reset-position prediction from label-free arrow graph features found in ledger or map.",
    }
    write(OUT / "STAGE0.json", dict(coordinates=branches, eye_replay=replay,
                                   known_key=proof, known_key_seeds=[17450001, 17450002]))
    clock("stage0_checkpoint", plant_arrows=proof["checks"], plant_letters=proof["roundtrip"]["letters"])
