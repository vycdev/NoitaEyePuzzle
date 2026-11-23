"""Frozen synthetic gates and one gated public short-return comparison."""
from collections import Counter
from contextlib import contextmanager
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
import json
import os
import random
import re
import shutil
import signal
import time

import pysat

from ct1616_proof import canonical, digest, require
from fm1612_practice import encode_arm, material
from rp1644_checks import physical
from sr1646_bundles import BundleIndex, MAX_BUNDLES, MAX_EDGES, MAX_GLYPHS, SEED_MENU, SEED_RADIUS, contract
from sr1646_projection import ARMS, PROOF_BYTES, checked, verify
from tr1611_packets import (
    CUTOFF, GEOMETRY, LANGUAGES, L, N, NAMES, READERS, SHUFFLE_PREFIXES, SOURCE_RECEIPT,
    books, check_geometry,
)


OUT = Path("results/sharedreturnrow83_1646_20261123")
WORK = Path("generated/sharedreturnrow1646")
PUBLIC = Path("results/compacttouch83_1616_20261122/EYE_PROOF.json")
FACTS = Path("notes/EYE_FACTS.md")
PREVIOUS = Path("results/returnphase83_1644_20261122/FREEZE.json")
PACKETS = ("W4", "UNRESTRICTED", "SHUFFLE")
GROUPS = {"PILOT": 4, "CONFIRM": 8}
SUCCESS = {"PILOT": 3, "CONFIRM": 6}
NULL_MAX = {"PILOT": 1, "CONFIRM": 2}
SEEDS = {"PILOT": 1646000000, "CONFIRM": 1646100000}
PACKET_SECONDS = 12
PUBLIC_SECONDS = 120
SHUFFLE_TRIES = 4096
DISK_FLOOR = 6 * 2**30
FRAMING = dict(n=N, readers=list(READERS), cutoff=CUTOFF, order=list(NAMES), lengths=list(L))
DEPS = tuple(Path("scripts") / f"{mod}.py" for mod in (
    "sr1646_run", "sr1646_projection", "sr1646_checks", "sr1646_bundles",
    "rp1644_checks", "rp1644_windows", "rp1644_positions", "ct1616_proof",
    "etl1643_paths", "tb1614_bound", "tr1611_clauses", "tr1611_packets",
    "fm1612_practice", "fm1612_filter", "eg1279_priors", "eg1279_common", "eg1279_generator",
))


def now():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(Path(path).read_bytes())


def pin(path):
    body = Path(path).read_bytes()
    return dict(path=str(path), sha256=sha256(body).hexdigest(), bytes=len(body))


def stamp():
    origin = read(OUT / "START.json")["awake_origin_seconds"]
    return dict(utc=datetime.now(UTC).isoformat(), awake_seconds=round(now() - origin, 6),
                free_bytes=shutil.disk_usage(".").free)


def measure(tick, cpu):
    return dict(awake_seconds=round(now() - tick, 6), worker_cpu_seconds=round(time.process_time() - cpu, 6))


def write(name, row):
    out = OUT / (name + ".json")
    payload = canonical(row) + b"\n"
    require(len(payload) <= 2**20 and not out.exists(), f"Receipt budget or preservation error: {out}")
    temporary = WORK / (name + ".partial")
    temporary.write_bytes(payload)
    temporary.replace(out)


@contextmanager
def bounded(seconds, label):
    end = now() + seconds

    def check():
        if now() >= end:
            raise TimeoutError(label)

    def alarm(*_):
        raise TimeoutError(label)

    previous = signal.signal(signal.SIGALRM, alarm)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield check
        check()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def stage(label, reserve):
    before = stamp()
    require(before["free_bytes"] >= DISK_FLOOR, f"{label} has less than 6 GiB free")
    require(before["awake_seconds"] + reserve < 7200, f"{label} would exceed the hard awake cap")
    write(label + "_START", before)
    return before


def freeze():
    """Record the final protocol before reading prose or drawing a fresh group."""
    precheck = read(OUT / "PRECHECK.json")
    strict = precheck["strict"]["verdicts"]
    require([strict[k]["verdict"]["status"] for k in (*ARMS, "retracted")] ==
            ["SAT", "UNSAT", "SAT", "SAT"], "Strict test did not pass")
    require(sum(precheck["literal_packet_checks"]["counts"][k] for k in ("SAT", "UNSAT")) == 576,
            "Tiny parity stage is incomplete")
    theoretical = sum(GROUPS.values()) * len(LANGUAGES) * len(PACKETS) * PACKET_SECONDS + PUBLIC_SECONDS
    prior = sum(read(OUT / f"{name}.json")["worker_awake_seconds"] for name in (
        "PRECHECK", "ONE_ROW_DEVELOPMENT", "SPINE_DEVELOPMENT", "PRECHECK_DRIVER_SETUP"))
    require(prior + theoretical + 50 <= 1500, "Frozen stages do not fit the aggregate solve/replay limit")
    sources = read(SOURCE_RECEIPT)
    paths = {b["body"]["path"] for b in sources["books"]}
    require(paths == {f"generated/eg1279/books/{lang}{i}.txt" for lang in LANGUAGES for i in (0, 1)},
            "Pinned books do not match the task allowlist")
    write("FREEZE", dict(
        finish=stamp(), inputs=[pin(p) for p in (*DEPS, GEOMETRY, SOURCE_RECEIPT, PREVIOUS,
                                                 OUT / "PRECHECK.json")],
        books=[b["body"] for b in sources["books"]], pysat=pysat.__version__,
        framing=FRAMING, branch="Selected repaired S3 only, edit cells [6,70] and [7,83]",
        guards="Each selected parent window is one guard for its retained cell pairs. "
               "Each fixed-background pair is separately retractable. Only pairs whose distinct "
               "edges both occur in the bundle enter the graph. Unknown equalities stay free.",
        selector=dict(max_bundles=MAX_BUNDLES, edges=MAX_EDGES, glyphs=MAX_GLYPHS,
                      anchor_radius=SEED_RADIUS, anchor_menu=SEED_MENU, return_cutoff=CUTOFF,
                      scoring="Prefer jointly crossed paired edges, then new incompatible returns "
                              "and new returns. Expand along whole overlapping paths. "
                              "Include all tied emissions and observations of all tracked glyphs."),
        arms=ARMS, phases="old phase and new phase both subtract the child's depth before row mapping",
        verifier="Glucose4 bounded batches; literal full deck transport for SAT; reconstructed "
                 "formula and Minisat22 RUP for UNSAT. Width applies to common physical support.",
        packets=PACKETS, groups=GROUPS, seeds=SEEDS, unrestricted_min=SUCCESS, shuffle_max=NULL_MAX,
        gates="Each language separately. All packets need a selected bundle. All plants need "
              "full physical replay. All W4 selected bundles need checked SAT in every arm. "
              "All shuffles need resolved outcomes. Unrestricted and shuffle packets count "
              "only if fully resolved and at least one bundle is SAT/UNSAT/SAT.",
        generation="Pinned repaired S3 T(q=3/4) prose with common reset and established floor readers; "
                   "W4 and no-double unrestricted moves. Shuffle W4 bodies independently after "
                   "the opening prefixes, preserving all nominal copy-window and background glyphs, "
                   "complete per-body suffix glyph counts, opening tree and no adjacent doubles.",
        budget=dict(packet_seconds=PACKET_SECONDS, public_seconds=PUBLIC_SECONDS,
                    proof_bytes=PROOF_BYTES, aggregate_solving_and_verifying=1500,
                    aggregate_theoretical_after_precheck=theoretical, prior_worker_awake=prior, workers=1),
        public=dict(path=str(PUBLIC), field="ciphertext", attempts=1,
                    condition="Both synthetic gates passed. Only a checked SAT/UNSAT/SAT bundle "
                              "and a deletion-minimal, replayed guard core may be handed off."),
    ))


def frozen():
    protocol = read(OUT / "FREEZE.json")
    require(protocol["pysat"] == pysat.__version__, "SAT solver version changed")
    for entry in (*protocol["inputs"], *protocol["books"]):
        require(entry == pin(entry["path"]), f"Frozen pin changed: {entry['path']}")
    return protocol


def make_shuffle(cipher, seed, check):
    _, protected, _ = contract()
    rng = random.Random(seed + 40000)
    output, audit = [], []
    for b, (row, prefix) in enumerate(zip(cipher, SHUFFLE_PREFIXES, strict=True)):
        cells = [t for t in range(prefix, len(row)) if (b, t) not in protected]
        values = [row[t] for t in cells]
        candidate = row[:]
        for attempt in range(1, SHUFFLE_TRIES + 1):
            check()
            rng.shuffle(values)
            for t, g in zip(cells, values, strict=True):
                candidate[t] = g
            if candidate != row and all(a != v for a, v in zip(candidate, candidate[1:])):
                break
        else:
            raise TimeoutError("frozen suffix shuffle proposal cap")
        require(candidate[:prefix] == row[:prefix] and
                Counter(candidate[prefix:]) == Counter(row[prefix:]), "Shuffle changed opening or suffix counts")
        audit.append(dict(body=b, opening_length=prefix, movable_suffix_cells=len(cells), tries=attempt,
                          changed=sum(a != v for a, v in zip(row, candidate, strict=True)),
                          suffix_glyph_counts_sha256=digest(sorted(Counter(row[prefix:]).items()))))
        output.append(candidate)
    require(all(cipher[b][t] == output[b][t] for b, t in protected), "Shuffle changed copy geometry")
    check_geometry(output)
    return output, dict(bodies=audit, protected_cells=len(protected),
                        protected_glyphs_sha256=digest([(p, cipher[p[0]][p[1]]) for p in sorted(protected)]),
                        matched_w4_sha256=digest(cipher))


def evaluate(index, record, check, plant=None):
    selected, coverage = index.select(check)
    record.update(selected=selected, coverage=coverage)
    for bundle in selected:
        check()
        problem, prefixes = index.projection(bundle)
        active = {label for label, _ in problem.guards}
        row = dict(bundle=bundle, guards=sorted(active), arms={})
        record["bundles"].append(row)
        if plant is not None:
            states, kind = plant
            phases = [[(states[prefix].index(g) + len(prefix)) % problem.n for g in problem.glyphs]
                      for prefix in prefixes]
            arm = "shared_four" if kind == "W4" else "shared_uncapped"
            row["plant_projection"] = verify(problem, arm, active, dict(status="SAT", positions=phases), check)
        # Keep all available partial verdicts if a later solve hits the packet deadline.
        for arm in ("independent_four", "shared_uncapped", "shared_four"):
            row["arms"][arm] = checked(problem, arm, active, check)
            if plant is not None and (kind == "W4" or arm == "shared_uncapped"):
                require(row["arms"][arm]["status"] != "UNSAT", "Physical plant contradicts the model result")
        row["qualifies"] = tuple(row["arms"][k]["status"] for k in ARMS) == ("SAT", "UNSAT", "SAT")


def packet(kind, source, text, reset, w4):
    tick, cpu = now(), time.process_time()
    cipher = None
    record = dict(kind=kind, bundles=[], status="COMPLETE")
    try:
        with bounded(PACKET_SECONDS, "inclusive packet cap") as check:
            if kind == "SHUFFLE":
                require(w4 is not None, "Missing matched width-four ciphertext")
                cipher, record["shuffle"] = make_shuffle(w4, source["seed"], check)
                plant = None
            else:
                cipher, pulls, attempts = encode_arm(text, reset, source["seed"], "W4" if kind == "W4" else "C0nd")
                record["generator_attempts"] = attempts
                premises, _, _ = contract()
                require(all(text[a][s] == text[b][t] for g in premises.values()
                            for (a, s), (b, t) in g["pairs"]), "Synthetic source fails selected guards")
                states, info = physical(cipher, text, reset, pulls, READERS, check)
                require((info["peak_width"] == 4 if kind == "W4" else info["peak_width"] > 4)
                        and info["max_outdegree"] == 3, "Wrong physical width or opening tree")
                record["physical"] = info
                plant = states, kind
            record["ciphertext_sha256"] = digest(cipher)
            index = BundleIndex(cipher, N, READERS, check)
            evaluate(index, record, check, plant)
    except TimeoutError as exc:
        record.update(status="UNRESOLVED", reason=str(exc))
    else:
        if any(r["status"] == "UNKNOWN" for b in record["bundles"] for r in b["arms"].values()):
            record.update(status="UNRESOLVED", reason="proof size cap")
    record["qualifies"] = record["status"] == "COMPLETE" and any(
        b.get("qualifies", False) for b in record["bundles"])
    record["timing"] = measure(tick, cpu)
    return record, cipher


def panel(label, before):
    protocol = frozen()
    if label == "CONFIRM":
        pilot = read(OUT / "PILOT.json")
        require(pilot["gate"], "Pilot gate is closed")
        hashes = {g["text_sha256"] for g in pilot["groups"]}
    else:
        hashes = set()
    corpus = books()
    groups, summary = [], {}
    for language in LANGUAGES:
        records = {k: [] for k in PACKETS}
        for i in range(GROUPS[label]):
            require(stamp()["awake_seconds"] + 3 * PACKET_SECONDS < 7200, "Hard cap approaches")
            source, text, reset = material(corpus, language, i, SEEDS[label])
            text_sha = digest(text)
            require(text_sha not in hashes, "Repeated planted source")
            hashes.add(text_sha)
            groups.append(dict(**source, text_sha256=text_sha, reset_sha256=digest(reset)))
            w4 = None
            for kind in PACKETS:
                result, cipher = packet(kind, source, text, reset, w4)
                records[kind].append(dict(index=i, **result))
                if kind == "W4":
                    w4 = cipher
                print(label, language, i, kind, result["status"], result["qualifies"],
                      round(result["timing"]["awake_seconds"], 3), flush=True)
        summary[language] = {}
        for kind, rows in records.items():
            write(f"{label}_{language.upper()}_{kind}", rows)
            all_bundles = [b for p in rows for b in p["bundles"]]
            arms = [b["arms"] for b in all_bundles]
            summary[language][kind] = dict(
                packets=len(rows), covered=sum(bool(p.get("selected")) for p in rows),
                unresolved=sum(p["status"] == "UNRESOLVED" for p in rows),
                verified_plants=sum("physical" in p for p in rows),
                verified_shuffles=sum("shuffle" in p for p in rows),
                checked_emissions=sum(p.get("physical", {}).get("emissions", 0) for p in rows),
                selected=sum(len(p.get("selected", [])) for p in rows),
                per_arm={arm: dict(Counter(a[arm]["status"] if arm in a else "not run" for a in arms))
                         for arm in ARMS},
                covered_returns=sum(p.get("coverage", {}).get("covered_returns", 0) for p in rows),
                covered_incompatible=sum(p.get("coverage", {}).get("covered_incompatible", 0) for p in rows),
                crossed_tied_pairs=sum(b["bundle"]["return_crossed_tied_pairs"] for b in all_bundles),
                contradictions=sum(p["qualifies"] for p in rows),
                peak_seconds=max(p["timing"]["awake_seconds"] for p in rows),
            )
    gate = True
    tests = {}
    for language, counts in summary.items():
        w, u, s = (counts[k] for k in PACKETS)
        need = protocol["groups"][label]
        per_lang = dict(
            coverage=all(c["covered"] == need for c in counts.values()),
            physical=w["verified_plants"] == u["verified_plants"] == need,
            width_four=w["unresolved"] == 0 and all(w["per_arm"][arm].get("SAT", 0) == w["selected"] for arm in ARMS),
            unrestricted=u["contradictions"] >= protocol["unrestricted_min"][label],
            shuffle=s["verified_shuffles"] == need and s["unresolved"] == 0
                    and s["contradictions"] <= protocol["shuffle_max"][label],
        )
        tests[language] = per_lang
        gate &= all(per_lang.values())
    return dict(start=before, finish=stamp(), gate=gate, tests=tests, summary=summary, groups=groups)


def retracted_core(index, bundle, check):
    problem, _ = index.projection(bundle["bundle"])
    core = set(bundle["guards"])
    contradiction = bundle["arms"]["shared_four"]
    for label in sorted(core):
        verdict = checked(problem, "shared_four", core - {label}, check)
        if verdict["status"] == "UNKNOWN":
            return None
        if verdict["status"] == "UNSAT":
            core.remove(label)
            contradiction = verdict
    require(core, "Independent width-four witness conflicts with empty-core refutation")
    replayed = {}
    for arm in ARMS:
        result = contradiction if arm == "shared_four" else bundle["arms"][arm]
        replayed[arm] = dict(result, checked=verify(problem, arm, core, result, check))
    restored = {}
    for label in [*sorted(core), "all"]:
        verdict = checked(problem, "shared_four", set() if label == "all" else core - {label}, check)
        if verdict["status"] == "UNKNOWN":
            return None
        require(verdict["status"] == "SAT", "Claimed premise core failed retraction")
        restored[label] = verdict
    return dict(bundle=bundle["bundle"], core=sorted(core), premises=index.addresses(bundle["bundle"], core),
                arms=replayed, retractions=restored, framing=FRAMING)


def public():
    frozen()
    require(all(read(OUT / f"{label}.json")["gate"] for label in GROUPS), "Public gate is closed")
    record = dict(bundles=[], status="COMPLETE", handed_off=False)
    handoff = None
    write("PUBLIC_ACCESS", dict(**stamp(), path=str(PUBLIC)))
    try:
        with bounded(PUBLIC_SECONDS, "inclusive public cap") as check:
            packet = read(PUBLIC)
            cipher = packet["ciphertext"]
            require(packet["framing"] == FRAMING and digest(cipher) == packet["ciphertext_sha256"],
                    "Public geometry fingerprint disagrees")
            check_geometry(cipher)
            record["ciphertext_sha256"] = digest(cipher)
            index = BundleIndex(cipher, N, READERS, check)
            evaluate(index, record, check)
            for bundle in record["bundles"]:
                if bundle.get("qualifies"):
                    handoff = retracted_core(index, bundle, check)
                    if handoff is not None:
                        break
    except TimeoutError as exc:
        record.update(status="UNRESOLVED", reason=str(exc))
        handoff = None
    else:
        if any(v["status"] == "UNKNOWN" for b in record["bundles"] for v in b["arms"].values()):
            record.update(status="UNRESOLVED", reason="proof size cap")
        if handoff is None and any(b.get("qualifies") for b in record["bundles"]):
            record.update(status="UNRESOLVED", reason="core proof size cap")
    if handoff is not None:
        write("HANDOFF", handoff)
        record["handed_off"] = True
    return record


def append_fact():
    result = read(OUT / "HANDOFF.json")
    controls = read(OUT / "CONFIRM.json")["summary"]
    text = FACTS.read_text()
    number = max(map(int, re.findall(r"^([0-9]+)\. \*\*", text, re.MULTILINE))) + 1
    counts = ", ".join(f"{lang.upper()} {v['W4']['verified_plants']}/8 width-four replays, "
                       f"{v['UNRESTRICTED']['contradictions']}/8 unrestricted and "
                       f"{v['SHUFFLE']['contradictions']}/8 shuffle contradictions"
                       for lang, v in controls.items())
    addresses = ", ".join(result["core"])
    with FACTS.open("a") as handle:
        handle.write(
            f"\n{number}. **SHAREDRETURNROW83, step 1646.** Under the before-emission common reset, "
            f"fixed floor readers and +1 advance, the selected S3 premises {addresses} force a shared "
            f"physical update with support greater than four in a frozen short-return bundle. "
            f"Independent width four and shared uncapped both have replayed witnesses. The shared "
            f"width-four proof is replayed, and retracting any premise in the checked core restores "
            f"feasibility. Confirmation gave {counts}. "
            f"[Exact premises and edge clocks](../results/sharedreturnrow83_1646_20261123/HANDOFF.json) · "
            f"[Matched controls](SHAREDRETURNROW83_20261123.md)\n")
    return number


def main():
    # Point the proof solver's transient files and Python caches into owned scratch.
    require(Path(os.environ.get("TMPDIR", ".")).resolve() == WORK.resolve(),
            "Set TMPDIR to the owned ignored scratch before launch")
    tick, cpu = now(), time.process_time()
    where, status = "FREEZE", "ERROR"
    try:
        stage(where, 0)
        freeze()
        for where in GROUPS:
            reserve = GROUPS[where] * len(LANGUAGES) * len(PACKETS) * PACKET_SECONDS + 12
            before = stage(where, reserve)
            start, cpu_stage = now(), time.process_time()
            conclusion = panel(where, before)
            write(where, dict(**conclusion, timing=measure(start, cpu_stage)))
            print(where, "PASS" if conclusion["gate"] else "STOP", flush=True)
            if not conclusion["gate"]:
                status = "GATED_STOP"
                return

        where = "PUBLIC"
        before = stage(where, PUBLIC_SECONDS)
        start, cpu_stage = now(), time.process_time()
        result = public()
        write(where, dict(**result, start=before, finish=stamp(), timing=measure(start, cpu_stage)))
        if result["handed_off"]:
            number = append_fact()
            write("FACT", dict(**stamp(), number=number))
        status = result["status"]
    except Exception as exc:
        write("STOP", dict(**stamp(), stage=where, error=f"{type(exc).__name__}: {exc}"))
        raise
    finally:
        write("RUN", dict(**stamp(), terminal_stage=where, status=status, timing=measure(tick, cpu),
                          public_access=(OUT / "PUBLIC_ACCESS.json").exists()))


if __name__ == "__main__":
    main()
