"""Check and run the unchanged width-four practice puzzle stack at 840 letters."""

import json
import os
from pathlib import Path
from random import Random
from shutil import disk_usage
import subprocess
import sys
from unittest.mock import patch

from fm1577_common import GIB, LENGTHS, ROOT, awake, draw_row, encrypt, read, replay, utc, write

WORK = ROOT / "generated/sealed840_1669"
OUT = ROOT / "results/sealed840_1669_20261123"
HISTORICAL = ROOT / "results/singleton770_1652_20261123"
HISTORICAL_WORK = ROOT / "generated/singleton770_1652"
N_KNOWN = 840
SITES = [29 * x // 27 for x in range(27)]

# Set the thread limits before NumPy or a worker can initialize.
os.environ.update({name: "1" for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
    "PYTHONDONTWRITEBYTECODE")})

from br1619_prefix import independent_positions
from cf1583_worker import prefix_packet
from ore1638_checks import legal_witness
import s770_1650_panel as old_shape
import sr1652_panel as stack
import sr1652_runtime as runtime
from sr1652_develop import select_panel
from sr1652_runtime import checked, pin, stage


def cuts(total):
    """Apportion proportional body prefixes by largest remainder, ties by body order."""
    portions = [divmod(length * total, sum(LENGTHS)) for length in LENGTHS]
    sizes = [whole for whole, _ in portions]
    priority = sorted(range(len(sizes)), key=lambda b: (-portions[b][1], b))
    for b in priority[:total - sum(sizes)]:
        sizes[b] += 1
    return tuple(sizes)


CUTS = cuts(N_KNOWN)


def crop(packet):
    cropped = prefix_packet(packet)
    assert (packet["n"], packet["a"], packet["sites"]) == (29, 27, SITES)
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert tuple(map(len, cropped["crib"])) == CUTS
    return cropped


def configure():
    start = read(OUT / "START.json")
    runtime.WORK, runtime.OUT, runtime.START = WORK, OUT, start
    runtime.STOP = start["start_awake"] + start["cap_seconds"]
    runtime.ENV.update({key: str(WORK / "tmp") for key in ("TMPDIR", "TMP", "TEMP")})
    runtime.ENV.update(XDG_CACHE_HOME=str(WORK / "cache"),
                       PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"))
    os.environ.update(runtime.ENV)
    stack.WORK, stack.OUT, stack.crop = WORK, OUT, crop
    stack.worker = worker


def worker(label, script, cap, arguments):
    modes = {"sr1652_prefix": "prefix", "sr1652_pool": "pool"}
    return runtime.child(label, lambda stop, budget: [sys.executable, "-B",
        "scripts/se1669_worker.py", modes[script], *arguments(stop, budget)], cap,
        uses_deadline=True, allowed_cap=True)


def committed(path):
    recording = subprocess.check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"], cwd=ROOT)
    assert recording == path.read_bytes(), path
    return pin(path)


def pack(text):
    return old_shape.pack(text) | dict(crib=[body[:cut] + [None]*(len(body)-cut)
                                            for body, cut in zip(text, CUTS, strict=True)])


def reframe(packet, truth):
    assert replay(packet, truth, "W4") == 9
    return packet | {"crib": pack(truth["plaintext"])["crib"]}


def full_shuffle(packet, seed, body_cuts):
    details = []
    rng = Random(seed)
    with patch.object(old_shape, "CUTS", body_cuts), patch.object(old_shape, "check_crop", prefix_packet):
        for body in range(len(LENGTHS)):
            packet, evidence = old_shape.shuffle_body(packet, body, rng.getrandbits(64))
            details.append(evidence)
    return packet, details


def preflight():
    free = disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f"Only {free} bytes free; 6 GiB is required")
    historical_path = HISTORICAL / "FREEZE.json"
    historical_pin = committed(historical_path)
    checked(historical_pin, HISTORICAL_WORK / "FREEZE.json")
    frozen = read(historical_path)
    paths = [checked(spec) for section in ("files", "models", "native") for spec in frozen[section]]
    selector = read(runtime.HIST / "FREEZE.json")
    for spec in [*selector["code"], *(selector[key] for key in (
            "sources", "protocol", "stock_commitment", "development", "checks"))]:
        checked(spec)
    for spec in frozen["native"]:
        native = WORK / "tmp" / Path(spec["path"]).name
        native.write_bytes(checked(spec).read_bytes())
        checked(spec, native)
    assert old_shape.prefix_freeze() == frozen["prefix"]
    assert runtime.RULE == frozen["stock"]["rule"]
    assert cuts(770) == tuple(frozen["law"]["supplied_cuts"])
    assert CUTS == (80, 83, 96, 83, 111, 101, 97, 97, 92)
    assert sum(CUTS) == N_KNOWN and sum(LENGTHS) - N_KNOWN == 187

    rng = Random(1652007)
    text = [[rng.randrange(27) for _ in range(size)] for size in LENGTHS]
    key = dict(q=rng.sample(range(29), 29), T=[draw_row(rng, 29, "W4") for _ in SITES], plaintext=text)
    toy = pack(text) | dict(ciphertext=encrypt(text, key["q"], key["T"], SITES))
    cropped = crop(toy)
    assert legal_witness(toy, key) == replay(toy, key, "W4") == 9
    round_trip = independent_positions(cropped, key | dict(plaintext=cropped["crib"]))
    assert round_trip == dict(messages=9, letters=N_KNOWN, readable_boundaries=0)
    write(OUT / "PROTOCOL.json", dict(utc=utc(), step=1669, synthetic_only=True,
        start=pin(OUT / "START.json"), free_disk_bytes=free, disk_floor_bytes=6*GIB,
        prior_freeze=historical_pin, direct_pins_verified=len(paths),
        prefix=frozen["prefix"], stock=frozen["stock"], absolute=frozen["absolute"],
        row_pool=frozen["row_pool"], retained_libraries=frozen["native"], models=frozen["models"],
        scripts=[pin(ROOT / "scripts" / name) for name in ("se1669_run.py", "se1669_worker.py")],
        law=frozen["law"] | dict(supplied_cuts=CUTS, supplied_letters=N_KNOWN, hidden_letters=187),
        apportionment="Largest remainder on the body lengths; ties by body order; matches the 770 and prior 840 crops.",
        known_key_toy=dict(prefix=round_trip, full_bodies=9, full_letters=sum(LENGTHS)),
        budgets=frozen["trial"]["budgets"] | dict(hard_awake=runtime.START["cap_seconds"]),
        controls=dict(full_shuffle=frozen["trial"]["shuffle"],
            matched_references=frozen["trial"]["matched_references"],
            full_shuffle_seeds=frozen["trial"]["full_shuffle_seeds"],
            matched_null_seeds=frozen["trial"]["matched_null_seeds"]),
        pilot=dict(plant="Opened step 1652 trial-en0, with 840 planted letters supplied.",
            shuffle="Verify the retained 770 shuffle by seed, then rerun that exact recipe on the 840 suffixes, preserving the shared crop and the suffix counts.",
            pass_rule="EN0 must be selected with at least 1,007 correct letters, certified differences and nine exact re-encryptions; the full shuffle and four matched nulls must complete and stay silent."),
        panel=dict(order=frozen["trial"]["order"], plants=["trial-en0", "trial-fi0", "trial-en1", "trial-fi1"],
            source_rule="Four public works absent from prior source manifests and reservations and disjoint from step 1668; one seeded window per ninth with no model conditioning.",
            draw_seeds=dict(zip(frozen["trial"]["order"][:4], range(1669200, 1669204), strict=True)),
            wrong_row_check="A deterministic legal single-row replacement must contradict a supplied glyph.",
            pass_rule="At least 3 of 4 reads with at least 1,007 correct letters, every difference certified by a legal nine-body exact re-encryption, and all four full shuffles and 16 matched nulls complete and silent.",
            seal="Commit source, packet and answer hashes before search and all decisions before grading.")))


def run_case(label, packet, language, seeds, cutoff, keep_nulls=False):
    prefix, key = stack.prefix(label, packet)
    record = dict(prefix=prefix, pools=None)
    if key is None:
        return record
    names = ["null0", "null1"]
    with patch.object(old_shape, "CUTS", CUTS), patch.object(old_shape, "check_crop", crop):
        panel = stack.test_panel(label, packet, key, language, seeds, roles=names)
    output = {}
    for role, (candidate, reason, branch, refs) in select_panel(panel["results"], names, cutoff).items():
        result = panel["results"][role]
        request = read(checked(result["request"]))
        target = request["packet"]
        null_packet = None
        if keep_nulls and role != "query":
            path = WORK / "packets" / f"{label}-{role}.json"
            write(path, target)
            null_packet = pin(path)
        selection = None
        if candidate is not None:
            assert legal_witness(target, candidate) == replay(target, candidate, "W4") == 9
            path = WORK / "keys" / f"{label}-{role}-selection.json"
            write(path, candidate)
            selection = pin(path)
        output[role] = dict(stack.summary(result), null_packet=null_packet,
            decision=dict(selected=selection, reading_sha256=stack.reading_hash(candidate) if candidate else None,
                          reason=reason, branch=branch, references=refs))
    return record | dict(pools=output, weak_body=panel["weak_body"], shuffles=panel["shuffles"],
                         direct_suffix_scores=panel["scores"])


def grade_case(packet, truth, record):
    query = (record["pools"] or {}).get("query")
    selection = query["decision"]["selected"] if query else None
    candidate = read(checked(selection)) if selection else None
    return old_shape.grade(packet, truth, candidate)


def controls(records, plants):
    rows = [pool for label, record in records.items() for role, pool in (record["pools"] or {}).items()
            if label not in plants or role != "query"]
    return dict(attempted=len(rows), complete=sum(row["status"] == "COMPLETE" for row in rows),
                silent=sum(row["status"] == "COMPLETE" and not row["decision"]["selected"] for row in rows),
                picked=sum(bool(row["decision"]["selected"]) for row in rows))


def row_diagnostic(record, answer):
    spec = record["prefix"]["key"]
    if spec is None:
        return None
    key = read(checked(spec))
    rows = [x for x, (prior, planted) in enumerate(zip(key["T"], answer["T"], strict=True)) if prior != planted]
    all_used = {x for line in answer["plaintext"] for x in line[:-1]}
    later = {x for line, cut in zip(answer["plaintext"], CUTS, strict=True) for x in line[cut-1:-1]}
    return dict(reset_matches=key["q"] == answer["q"], transition_rows_differing=rows,
                used_rows_differing=[x for x in rows if x in all_used],
                rows_used_to_emit_the_suffix=[x for x in rows if x in later],
                indexing="A=0 through Z=25, space=26")


def pilot():
    protocol_path = OUT / "PROTOCOL.json"
    protocol = read(checked(committed(protocol_path)))
    for spec in protocol["scripts"]:
        checked(spec)
    committed(HISTORICAL / "TRIAL_INPUTS.json")
    manifest = read(HISTORICAL / "TRIAL_INPUTS.json")
    plants = {"trial-en0"}
    label = "trial-en0"
    shuffle_label = label + "-shuffle"
    item, control = manifest[label], manifest[shuffle_label]
    packet, truth, original = (read(checked(spec)) for spec in (item["packet"], item["answer"], control["packet"]))
    shuffle_seed = protocol["controls"]["full_shuffle_seeds"][label]
    assert shuffle_seed == control["seed"]
    historical, details = full_shuffle(packet, shuffle_seed, cuts(770))
    assert historical == original and json.loads(json.dumps(details)) == control["shuffles"]
    plant = reframe(packet, truth)
    shuffle, evidence = full_shuffle(plant, shuffle_seed, CUTS)
    assert crop(plant) == crop(shuffle)
    for tag, case in zip((label, shuffle_label), (plant, shuffle), strict=True):
        write(WORK / "packets" / f"pilot-{tag}.json", case)
    write(OUT / "PILOT_INPUTS.json", dict(raw_770_plant=item["packet"], raw_770_shuffle=control["packet"],
        original_shuffle_reproduced=True, opened_answer=item["answer"], shuffle_bodies=evidence,
        plant=pin(WORK / "packets/pilot-trial-en0.json"), shuffle=pin(WORK / "packets/pilot-trial-en0-shuffle.json")))
    records = {}
    cutoff = protocol["absolute"]["min_mean_log2_bits"]
    seeds = protocol["controls"]["matched_null_seeds"]
    with stage("Stage 1a opened EN0"):
        records[label] = run_case("pilot-" + label, plant, "en", seeds[label], cutoff, keep_nulls=True)
        grade = grade_case(plant, truth, records[label])
        diagnosis = row_diagnostic(records[label], truth)
        write(OUT / "PILOT_EN0.json", dict(outcome=records[label], grade=grade, row_diagnostic=diagnosis))
    if grade["qualified"]:
        with stage("Stage 1b opened EN0 full shuffle"):
            records[shuffle_label] = run_case("pilot-" + shuffle_label, shuffle, "en", seeds[shuffle_label],
                                             cutoff, keep_nulls=True)
    counts = controls(records, plants)
    passed = grade["qualified"] and counts["silent"] == 5
    write(OUT / "PILOT.json", dict(utc=utc(), passed=passed, grade=grade, row_diagnostic=diagnosis,
                                  controls=counts, outcomes=records))
    runtime.checkpoint("Stage 1 pilot gate", "PASS" if passed else "STOP")


if __name__ == "__main__":
    configure()
    task, = sys.argv[1:]
    if task == "preflight":
        with stage("Stage 0 protocol and known-key replay"):
            preflight()
    else:
        assert task == "pilot"
        pilot()
