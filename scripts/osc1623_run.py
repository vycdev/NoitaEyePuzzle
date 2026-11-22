"""Staged, single-worker calibration of the pinned S3 one-update Eye chart."""

import argparse
from collections import defaultdict
import datetime as dt
import hashlib
import json
from pathlib import Path
from random import Random
import re
import resource
import shutil
import signal
import time
import unicodedata

from osc1623_cycles import (
    PATTERNS, complete, cycle_type, cycles, inverse, lift_completion, make_site_row,
    tiny, verify_certificate,
)
from osc1623_footprint import EDITS, LENGTHS, TARGET, chart, geometry, replay_chart
from cc1618_cycles import Branch


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/onestepcycle83_1623_20261122"
WORK = ROOT / "generated/osc1623"
COORDS = "results/overlap_1251_20261110/WINDOWS.json"
CORPORA = dict(EN="data/reference_texts/kalevala_english_pg5186.txt",
               FI="data/reference_texts/kalevala_finnish_pg7000.txt")
PUBLIC = "data/derived/messages.json"
PUBLIC_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
REPAIR = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
REPAIR_SHA = "40637857e0ba0f0c993775e1c2281f36d467213c249d463c885368b3bb12ea79"
STAGE_CAPS = dict(preflight=180, pilot=120, confirmation=120, audit=180, decision=30, public=60,
                  closeout=30)
SEEDS = dict(pilot=(1623001000, 1623001001, 1623001002, 1623001003,
                    1623001100, 1623001101, 1623001102, 1623001103),
             confirmation=(1623002000, 1623002001, 1623002002, 1623002003,
                           1623002100, 1623002101, 1623002102, 1623002103))
N = 83
READERS = tuple(3 * a for a in range(27))
ADVANCE = tuple((p + 1) % N for p in range(N))
IDENTITY = tuple(range(N))
ATTEMPTS = 2048
AWAKE_LIMIT = 7200
MIN_FREE = 6 * 2**30
AS_LIMIT = 4 * 2**30
RSS_GUARD = 512 * 2**20
START = None
ADDRESS_CAP_APPLIED = None


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def serialize(obj):
    return json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n"


def load(path, sha=None):
    with path.open("rb") as source:
        raw = source.read(2**20 + 1)
    assert len(raw) <= 2**20, path
    assert sha is None or digest(raw) == sha, path
    return json.loads(raw)


def write(name, obj):
    data = serialize(obj).encode()
    assert len(data) <= 2**20
    target = WORK / "tmp" / (name + ".tmp")
    target.write_bytes(data)
    target.replace(OUT / (name + ".json"))


def receipt(name):
    return load(OUT / (name + ".json"))


def awake():
    return (START["conservative_initial_seconds"]
            + time.clock_gettime(time.CLOCK_UPTIME_RAW) - START["anchor_uptime"])


def checkpoint(stage, **extra):
    elapsed = awake()
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    disk = shutil.disk_usage(ROOT).free
    entry = dict(stage=stage, utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                 awake_seconds=round(elapsed, 3), cpu_seconds=round(time.process_time(), 6),
                 peak_rss_bytes=rss, free_bytes=disk, enforced_address_limit=ADDRESS_CAP_APPLIED,
                 **extra)
    with (OUT / "CLOCK.jsonl").open("a") as out:
        out.write(json.dumps(entry, sort_keys=True) + "\n")
    print(json.dumps(entry, sort_keys=True), flush=True)
    if elapsed >= AWAKE_LIMIT or rss > RSS_GUARD or disk < MIN_FREE:
        raise RuntimeError("awake, memory, or disk limit")


def file_pins():
    paths = [
        COORDS, *CORPORA.values(), "scripts/osc1623_run.py", "scripts/osc1623_cycles.py",
        "scripts/osc1623_footprint.py", "scripts/cc1618_cycles.py", "scripts/ccc1621_charts.py",
        "scripts/ccc1621_verify.py",
    ]
    return {p: digest((ROOT / p).read_bytes()) for p in paths}


def data_from_plan():
    plan = receipt("FREEZE")
    assert plan["sha256"] == file_pins()
    assert plan["seeds"] == json.loads(serialize(SEEDS))
    data = geometry(load(ROOT / COORDS, plan["sha256"][COORDS]))
    assert receipt("FOOTPRINT") == json.loads(serialize(data[0]))
    return plan, data


def allowed(row, letter):
    return inverse(row)[READERS[letter]] not in READERS


def draw_w4(seed):
    rng = Random(seed)
    perturbations, moves, draws = [IDENTITY], [ADVANCE], [1]
    for letter in range(1, 27):
        for attempt in range(1, ATTEMPTS + 1):
            sites = sorted(rng.sample(range(N), 4))
            images = sites[:]
            rng.shuffle(images)
            if any(a == b for a, b in zip(sites, images)):
                continue
            t = list(IDENTITY)
            for a, b in zip(sites, images):
                t[a] = b
            row = tuple(ADVANCE[i] for i in t)
            if allowed(row, letter):
                perturbations.append(tuple(t))
                moves.append(row)
                draws.append(attempt)
                break
        else:
            raise ValueError("W4 row draw cap")
    return perturbations, moves, draws


def draw_free(seed, letter):
    rng = Random(seed)
    for k in range(1, ATTEMPTS + 1):
        row = list(IDENTITY)
        rng.shuffle(row)
        if allowed(row, letter):
            return tuple(row), k
    raise ValueError("free row draw cap")


def reset_deck(seed):
    deck = list(IDENTITY)
    Random(seed).shuffle(deck)
    return tuple(deck)


def normalize(path):
    source = path.read_text(encoding="utf-8")
    text = re.search(r"(?s)\*\*\* START OF THE PROJECT GUTENBERG EBOOK[^\n]*\n(.*?)"
                     r"\*\*\* END OF THE PROJECT GUTENBERG EBOOK", source).group(1)
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub("[^a-z]+", " ", text).strip()


def packet(text, seed, parent_full, fixed, retained):
    rng = Random(seed)
    offsets = []
    for n in LENGTHS:
        offsets.append(rng.randrange(len(text) - n + 1))
    raw = [text[off:off + n] for off, n in zip(offsets, LENGTHS)]
    representatives = [[parent_full.root((b, k)) for k in range(n)]
                       for b, n in enumerate(LENGTHS)]
    bodies = [[26 if raw[b][k] == " " else ord(raw[b][k]) - ord("a")
               for b, k in row] for row in representatives]
    for b, k in EDITS:
        assert all((b, k) not in edge for edge in fixed)
        a = rng.randrange(26)
        bodies[b][k] = a + (a >= bodies[b][k])
    assert all(bodies[b][p] == bodies[c][q] for (b, p), (c, q) in fixed + retained)
    return bodies, offsets


def trace(bodies, deck, moves):
    glyphs, states = [], []
    for body in bodies:
        before, emitted = [deck], []
        for a in body:
            current = before[-1]
            emitted.append(current[READERS[a]])
            before.append(tuple(current[site] for site in moves[a]))
        glyphs.append(emitted)
        states.append(before)
    return glyphs, states


def physical_replay(bodies, reset, moves, perturbations, replaced, glyphs, states):
    assert sorted(reset) == list(IDENTITY)
    pushes = []
    for a, (row, t) in enumerate(zip(moves, perturbations, strict=True)):
        assert sorted(row) == list(IDENTITY)
        assert all(row[r] != READERS[a] for r in READERS)
        if a == replaced:
            push = inverse(row)
        else:
            assert tuple(ADVANCE[v] for v in t) == row and sorted(t) == list(IDENTITY)
            assert sum(i != v for i, v in enumerate(t)) == (4 if a else 0)
            undo = inverse(t)
            push = tuple(undo[(k - 1) % N] for k in range(N))
        assert all(row[p] == k for k, p in enumerate(push))
        pushes.append(push)
    tracks = []
    for body, output, snapshots in zip(bodies, glyphs, states, strict=True):
        loc = inverse(reset)
        positions = [loc]
        previous = None
        for i, (name, a) in enumerate(zip(output, body, strict=True)):
            observed = loc.index(READERS[a])
            assert observed == name and observed != previous
            assert all(snapshots[i][site] == glyph for glyph, site in enumerate(loc))
            previous = observed
            loc = tuple(pushes[a][site] for site in loc)
            positions.append(loc)
        assert all(snapshots[-1][site] == glyph for glyph, site in enumerate(loc))
        tracks.append(positions)
    return tracks


def score(bodies, reset, moves, perturbations, replaced, audit, runs):
    glyphs, states = trace(bodies, reset, moves)
    positions = physical_replay(bodies, reset, moves, perturbations, replaced, glyphs, states)
    proofs = chart(glyphs, runs)
    replay = replay_chart(glyphs, runs, audit, proofs, positions, bodies)
    cert = complete(N, proofs)
    verify_certificate(N, tuple(proofs), cert)

    (b, p), (_, q) = TARGET
    a = bodies[b][p]
    next_at_site = {site: glyph for glyph, site in enumerate(positions[b][q])}
    actual = tuple(next_at_site[site] for site in positions[b][p])
    expected = tuple(states[b][p][moves[a][site]] for site in inverse(states[b][p]))
    assert actual == expected
    assert all(actual[x] == y for x, y in proofs)
    assert cert["min_cycles"] <= len(cycles(actual))
    assert cert["feasible"] or len(cycles(actual)) > 4
    if replaced is None:
        assert cert["feasible"]
    return dict(arrows=list(proofs.items()), replay=replay, completion=cert,
                actual_type_after_scoring=cycle_type(actual),
                physical_characters=sum(LENGTHS), observed_glyph_sha256=digest(serialize(glyphs).encode()))


def footprint_witness(data):
    """Exhibit five forced loops with only the selected row free."""
    footprint, _, audit, runs, base, edges, _ = data
    bodies = [[1] * n for n in LENGTHS]
    bodies[7][66] = 0
    for b, k in EDITS:
        bodies[b][k] = 2
    assert all(bodies[b][p] == bodies[c][q] for (b, p), (c, q) in base + edges)
    t_short, _ = make_site_row((5, 78))
    for shift in range(N):
        candidate = tuple((t_short[(i - shift) % N] + shift) % N for i in IDENTITY)
        row = tuple(ADVANCE[i] for i in candidate)
        orbit = cycles(row)[0]
        if 3 in orbit and 0 not in orbit and allowed(row, 1):
            break
    else:
        raise AssertionError("could not construct the footprint witness")
    spare = next(i for i in IDENTITY if i not in orbit and i not in READERS)
    free = list(IDENTITY)
    free[0], free[spare] = spare, 0
    assert allowed(free, 0)
    t = [IDENTITY, candidate] + [make_site_row((83,), r)[0] for r in READERS[2:]]
    rows = [tuple(ADVANCE[i] for i in row) for row in t]
    plant = score(bodies, IDENTITY, rows, t, None, audit, runs)
    rows[0] = tuple(free)
    control = score(bodies, IDENTITY, rows, t, 0, audit, runs)
    cert = control["completion"]
    assert cert["min_cycles"] == 6 and len(cert["closed_cycles"]) == 5
    assert all(len(c) == 1 for c in cert["closed_cycles"])
    assert footprint["candidate_offset_pairs"] == [48, 528]
    return dict(source="All letter 1, except letter 0 at the target and letter 2 at each repair.",
                shares_reset_and_all_other_rows=True, five_cycle_sites=orbit, swap_sites=(0, spare),
                perturbations=t, plant=plant, control=control)


def preflight():
    assert not (OUT / "FREEZE.json").exists()
    sha256 = file_pins()
    data = geometry(load(ROOT / COORDS, sha256[COORDS]))
    write("FOOTPRINT", data[0])
    write("TINY", tiny())
    write("POSSIBLE", footprint_witness(data))
    plan = dict(start_utc=START["start_utc"], sha256=sha256, seeds=SEEDS, target=TARGET,
                stage_caps_seconds=STAGE_CAPS, awake_cap_seconds=AWAKE_LIMIT,
                worker_count=1, memory_cap_bytes=AS_LIMIT, rss_guard_bytes=RSS_GUARD,
                minimum_free_bytes=MIN_FREE, attempts=ATTEMPTS, cards=N, readers=READERS,
                guard=("Fixed S3 repair with the named equality incidences and full literal-copy "
                       "paths in FOOTPRINT. Common 83-card reset, shared A27 readers, "
                       "before-emission states, fixed right-action row per symbol. "
                       "No reset at a repair, no endpoint glyph overhang."),
                source=("Local EN/FI Kalevala public snapshots. Per body sample one uniform offset "
                        "from the normalized text, copy earliest coordinate of each original S3 "
                        "source class, then mutate exactly the two released physical cells."),
                paired_rows=("Both arms share source, reset, all observations and every row except "
                             "the selected symbol's row. W4 T0 identity, other T support exactly four. "
                             "The matched arm replaces the selected row globally by a uniform "
                             "permutation. Reject draws only on row-generation and all-reader "
                             "no-double legality, never on cycle type, glyphs or chart."),
                seed_offsets=dict(source=0, reset=10000, w4=20000, free=30000),
                admission=("All eight fixed slots run in each reached panel, first four EN and "
                           "last four FI. Empty/sparse charts are valid. Bad copy, malformed chart, "
                           "failed replays/completions, or any cap fails the panel. No replacement."),
                gate=("Each panel needs all 8 W4 feasible, at least 6 of 8 free-row charts excluded "
                      "with at least 3 of 4 in each language. Confirmation only after a pilot pass. "
                      "Public glyphs only after both panels and independent certificate replay."),
                cut_patterns={str(k): sorted(p) for k, p in PATTERNS.items()},
                known_public_pin=dict(path=PUBLIC, expected_sha256=PUBLIC_SHA),
                known_repair_pin=dict(path=REPAIR, expected_sha256=REPAIR_SHA))
    write("FREEZE", plan)


def panel(stage, data):
    _, _, audit, runs, base, edges, all_copy_edges = data
    corpora = {lang: normalize(ROOT / path) for lang, path in CORPORA.items()}
    full = Branch(LENGTHS, base + all_copy_edges)
    rows = []
    for index, seed in enumerate(SEEDS[stage]):
        lang = "EN" if index < 4 else "FI"
        row = dict(slot=index, lang=lang, seed=seed)
        try:
            bodies, offsets = packet(corpora[lang], seed, full, base, edges)
            reset = reset_deck(seed + 10000)
            ts, moves, draws = draw_w4(seed + 20000)
            letter = bodies[7][66]
            free, attempt = draw_free(seed + 30000, letter)
            altered = moves[:]
            altered[letter] = free
            plant = score(bodies, reset, moves, ts, None, audit, runs)
            control = score(bodies, reset, altered, ts, letter, audit, runs)
            row.update(source_offsets=offsets, selected_symbol=letter,
                       source_sha256=digest(serialize(bodies).encode()),
                       reset_sha256=digest(serialize(reset).encode()),
                       w4_draws=draws, free_draws=attempt,
                       plant=plant, control=control)
        except (AssertionError, ValueError) as exc:
            row["failed_control"] = repr(exc)
        rows.append(row)

    summary = {}
    for lang in CORPORA:
        subset = [r for r in rows if r["lang"] == lang and "failed_control" not in r]
        summary[lang] = dict(accepted=len(subset),
                             w4_feasible=sum(r["plant"]["completion"]["feasible"] for r in subset),
                             free_excluded=sum(not r["control"]["completion"]["feasible"] for r in subset))
    passed = (all(s["accepted"] == s["w4_feasible"] == 4 and s["free_excluded"] >= 3
                  for s in summary.values()) and sum(s["free_excluded"] for s in summary.values()) >= 6)
    return dict(stage=stage, rows=rows, summary=summary, gate_passed=passed)


def audit_panels(data):
    verified = {}
    for stage in SEEDS:
        if stage == "confirmation" and not verified["pilot"]["gate_passed"]:
            break
        saved = receipt(stage.upper())
        regenerated = panel(stage, data)
        assert json.loads(serialize(regenerated)) == saved
        arms = [row[arm] for row in saved["rows"] if "failed_control" not in row
                for arm in ("plant", "control")]
        for arm in arms:
            arrows = [pair for pair, _ in arm["arrows"]]
            verify_certificate(N, arrows, arm["completion"])
        verified[stage] = dict(receipt_sha256=digest(serialize(regenerated).encode()),
                               gate_passed=saved["gate_passed"], arms=len(arms),
                               physical_characters=sum(a["physical_characters"] for a in arms),
                               carried_links=sum(a["replay"]["carried_links"] for a in arms),
                               two_link_proofs=sum(a["replay"]["two_link_proofs"] for a in arms),
                               arrows=sum(len(a["arrows"]) for a in arms))
    write("AUDIT", verified)


def decision():
    pilot = receipt("PILOT")
    audit = receipt("AUDIT")
    assert audit["pilot"]["gate_passed"] == pilot["gate_passed"]
    if not pilot["gate_passed"]:
        state = "PILOT_POWER_MISS"
        authorized = False
    else:
        confirmation = receipt("CONFIRMATION")
        assert audit["confirmation"]["gate_passed"] == confirmation["gate_passed"]
        authorized = confirmation["gate_passed"]
        state = "PUBLIC_AUTHORIZED" if authorized else "CONFIRMATION_POWER_MISS"
    write("GATE", dict(status=state, confirmation_run=pilot["gate_passed"],
                       public_authorized=authorized, public_glyph_file_opened_at_decision=False,
                       archived_glyph_contract_opened_at_decision=False))


def public(plan, data):
    assert receipt("GATE")["public_authorized"]
    assert all(receipt(s.upper())["gate_passed"] for s in SEEDS)
    assert all(v["gate_passed"] for v in receipt("AUDIT").values())
    assert not (OUT / "PUBLIC_STARTED.json").exists(), "public evaluation is single-shot"
    footprint, _, audit, runs, base, edges, _ = data
    write("PUBLIC_STARTED", dict(target=TARGET, path=PUBLIC, fit=False))
    # No reference glyph bundle is read from the archived repair before the gate.
    repair = load(ROOT / REPAIR, plan["known_repair_pin"]["expected_sha256"])["selections"]["S3"]
    assert tuple(tuple(c) for c in repair["best_edit_cells"]) == EDITS
    assert {(tuple(a), tuple(b)) for a, b in repair["source_equalities"]} == set(edges)
    assert [(tuple(a), tuple(b)) for a, b in repair["background"]] == list(base)
    messages = load(ROOT / PUBLIC, plan["known_public_pin"]["expected_sha256"])["messages"]
    order = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
    glyphs = [messages[key]["values"][1:] for key in order]
    assert tuple(map(len, glyphs)) == LENGTHS
    assert all(0 <= x < N for row in glyphs for x in row)
    proofs = chart(glyphs, runs)
    observations = replay_chart(glyphs, runs, audit, proofs)
    entry = dict(status="CHART_CONFLICT", observations=observations, arrows=list(proofs.items()))
    try:
        cert = complete(N, proofs)
    except ValueError as exc:
        entry["chart_error"] = str(exc)
    else:
        verify_certificate(N, tuple(proofs), cert)
        entry.update(completion=cert, status="COMPATIBLE" if cert["feasible"] else "EXCLUDED")
        if cert["feasible"]:
            entry["local_lift"] = lift_completion(cert["witness"], reader=3)
        else:
            entry["conditional_encoding"] = (
                "Forbid the conjunction of the named copy-guard equalities supporting the "
                "forced cycles, the common deck and per-letter reader/action premises, "
                "and W4 for the action at body 7 before-emission index 66."
            )
            entry["guard_runs"] = footprint["runs"]
    write("PUBLIC", entry)


def main():
    global START, ADDRESS_CAP_APPLIED
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGE_CAPS)
    args = parser.parse_args()
    START = load(WORK / "start.json")
    try:
        resource.setrlimit(resource.RLIMIT_AS, (AS_LIMIT, AS_LIMIT))
        ADDRESS_CAP_APPLIED = True
    except (OSError, ValueError):
        ADDRESS_CAP_APPLIED = False
    stage = args.stage
    cap = STAGE_CAPS[stage]
    checkpoint(stage + "_before", stage_alarm_seconds=cap)
    assert awake() + cap < AWAKE_LIMIT
    def timed_out(_signum, _frame):
        raise TimeoutError(f"{stage} reached its {cap}s stage cap")

    signal.signal(signal.SIGALRM, timed_out)
    signal.alarm(cap)
    status = "OK"
    try:
        if stage == "preflight":
            preflight()
        elif stage == "closeout":
            pass
        else:
            plan, data = data_from_plan()
            if stage in SEEDS:
                if stage == "confirmation":
                    assert receipt("PILOT")["gate_passed"], "pilot did not release confirmation"
                write(stage.upper(), panel(stage, data))
            elif stage == "audit":
                audit_panels(data)
            elif stage == "decision":
                decision()
            elif stage == "public":
                public(plan, data)
    except BaseException:
        status = "FAILED"
        raise
    finally:
        signal.alarm(0)
        checkpoint(stage + "_after", status=status)


if __name__ == "__main__":
    main()
