"""Trace and compare scoring on the pinned step 1638 practice pools."""

from collections import defaultdict
from hashlib import sha256
from time import process_time
import sys

from fm1577_common import ROOT, awake, read, replay, utc, write
import ore1638_checks as oracle
import ore1638_run as recipe
from ore1638_search import (choose, constraints, model_for, native_records, native_sweep,
                            pool_receipt, score, witness)

WORK = ROOT / "generated/cachedrowrepair1642"
OUT = ROOT / "results/cachedrowrepair_1642_20261122"
PRIOR = ROOT / "results/onerowending840_1638_20261122"
LABELS = ("en-plant", "fi-control", "fi-plant")
TRACE_SIZE = 128
BENCH_SIZE = 4096
EN_SPACED = 256


def stamp(stage):
    clock = read(WORK / "clock.json")
    elapsed = awake() - clock["start_awake"]
    assert elapsed < clock["cap_seconds"]
    entry = dict(stage=stage, utc=utc(), elapsed_awake_s=elapsed,
                 remaining_awake_s=clock["cap_seconds"] - elapsed)
    print(entry, flush=True)
    return entry


def spaced(records, size):
    return [records[i * len(records) // size] for i in range(size)]


def trace():
    events = [stamp("historical trace started")]
    cpu_start = process_time()
    previous = read(PRIOR / "FREEZE.json")
    for spec in [*previous["code"], previous["guards"], *previous["sources"].values()]:
        recipe.checked(spec, spec["path"])
    for spec in previous["language_assets"]:
        recipe.checked(spec, spec["path"], recipe.LANE1)
    historical = {r["label"]: r for r in read(PRIOR / "PILOT_INPUTS.json")}
    sweeps = {}
    for language in ("en", "fi"):
        packet, seed, _, weak, construction = recipe.pilot_plant(language, awake()+120)
        assert construction == historical[language]["construction"]
        fixed = constraints(packet, seed["plaintext"], weak)
        for label in [x for x in LABELS if x.startswith(language)]:
            role = label.split("-")[1]
            target = packet if role == "plant" else recipe.make_control(packet, weak, language)[0]
            data = dict(packet=target, key=recipe.key_only(seed), fixed=fixed, weak=weak, language=language)
            request = WORK / f"bench-{label}.json"
            write(request, data)
            original = historical[language]["inputs"][role]
            assert (request.stat().st_size, recipe.digest(request)) == (
                original["packet"]["bytes"], original["packet"]["sha256"])
            start, cpu = awake(), process_time()
            hits, counts = WORK / f"bench-{label}.hits", WORK / f"bench-{label}.counts"
            sweep = native_sweep(target, data["key"], fixed, weak, WORK / "sweep.dylib",
                                 hits, counts, start+60)
            sweeps[label] = dict(sweep, awake_s=awake()-start, cpu_s=process_time()-cpu,
                                 request=recipe.pin(request), stream=recipe.pin(hits))
            old = read(PRIOR / f"SEAL_{language}_{role}.json")["sweep"]
            assert sweep == old and sweep["complete"]

    data = read(WORK / "bench-fi-plant.json")
    packet, key, fixed, weak = (data[k] for k in ("packet", "key", "fixed", "weak"))
    _, model = model_for(packet, data["language"], recipe.ASSETS)
    records = spaced(list(native_records(WORK / "bench-fi-plant.hits", packet["n"])), TRACE_SIZE)
    phase = defaultdict(float)
    entries = []
    for x, row, line in records:
        start, cpu = awake(), process_time()
        cert = witness(key, fixed, weak, x, row, line)
        assert replay(packet, cert, "W4") == 9
        phase["replay_awake_s"] += awake()-start
        phase["replay_cpu_s"] += process_time()-cpu
        start, cpu = awake(), process_time()
        entries.append(score(model, cert))
        phase["scoring_awake_s"] += awake()-start
        phase["scoring_cpu_s"] += process_time()-cpu
    sunk = recipe.json_sha([[row["text_sha256"], row["old4"], row["S"]] for row in entries])
    events.append(stamp("historical trace checkpointed"))
    write(OUT / "TRACE.json", dict(records=TRACE_SIZE, rule="ordinals floor(i * N / 128), zero-based",
                                  score_digest=sunk, stages=events, sweeps=sweeps,
                                  trace=dict(phase), cpu_s=process_time()-cpu_start))


def score_pool(data, records, *, cached):
    from cr1642_worker import CachedScores, final_selection, rank

    packet, key, fixed, weak = (data[k] for k in ("packet", "key", "fixed", "weak"))
    case, model = model_for(packet, data["language"], recipe.ASSETS)
    start, cpu = awake(), process_time()
    if cached:
        scores = CachedScores(model, fixed, weak)
        entries = [scores.entry(native) for native in records]
        ordered = rank(entries)
        selection, rule = final_selection(case, packet, key, fixed, weak, ordered)
    else:
        entries = []
        for x, row, line in records:
            cert = witness(key, fixed, weak, x, row, line)
            assert replay(packet, cert, "W4") == 9
            entries.append(score(model, cert) | dict(changed_row=x if x >= 0 else None))
        selection, rule = choose(case, entries)
        ordered = sorted(entries, key=lambda row: row["rank"])
    return ordered, selection, rule, dict(awake_s=awake()-start, cpu_s=process_time()-cpu)


def compare(data, records, *, cached_first=False):
    if cached_first:
        new, new_pick, new_rule, new_time = score_pool(data, records, cached=True)
        old, old_pick, old_rule, old_time = score_pool(data, records, cached=False)
    else:
        old, old_pick, old_rule, old_time = score_pool(data, records, cached=False)
        new, new_pick, new_rule, new_time = score_pool(data, records, cached=True)
    fields = ("flat", "text_sha256", "rank", "changed_row")
    ties = 0
    for i, (a, b) in enumerate(zip(old, new, strict=True)):
        assert all(a[k] == b[k] for k in fields)
        for k in ("old4", "S"):
            assert a[k].hex() == b[k].hex()
        if i and a["S"] == old[i-1]["S"]:
            assert old[i-1]["flat"] < a["flat"]
            ties += 1
    assert old_rule == new_rule
    for a, b in zip(old[:20], new[:20], strict=True):
        assert a["witness"] == b["witness"] and a["worst"].hex() == b["worst"].hex()
    assert (old_pick is None) == (new_pick is None)
    if old_pick:
        assert new_pick["witness"] == old_pick["witness"]
        assert new_pick["rank"] == old_pick["rank"]
    score_digest = recipe.json_sha([[r["text_sha256"], r["old4"].hex(), r["S"].hex(), r["rank"]]
                                    for r in new])
    return dict(records=len(records), exact_float_scores=2*len(records), exact_ranks=len(records),
                score_digest=score_digest, tied_adjacent_ranks=ties, finalist_witnesses=min(20, len(new)),
                rule=new_rule, selected=new_pick["text_sha256"] if new_pick else None,
                selected_rank=new_pick["rank"] if new_pick else None,
                selected_changed_row=new_pick["changed_row"] if new_pick else None,
                stock=old_time, cached=new_time), pool_receipt(old[:20])


def load_records(label):
    sweep = read(OUT / "TRACE.json")["sweeps"][label]
    request = recipe.checked(sweep["request"], f"generated/cachedrowrepair1642/bench-{label}.json")
    stream = recipe.checked(sweep["stream"], f"generated/cachedrowrepair1642/bench-{label}.hits")
    data = read(request)
    records = list(native_records(stream, data["packet"]["n"]))
    assert len(records) == sweep["distinct_texts"]
    return data, records


def benchmark():
    events = [stamp("literal and stock parity started")]
    cpu_start = process_time()
    clock = read(WORK / "clock.json")
    oracle.WORK = WORK
    toys = oracle.run_toys(min(awake()+45, clock["start_awake"]+clock["cap_seconds"]))
    write(OUT / "TOYS.json", dict(fixtures=toys, keys_tested=sum(t["keys_tested"] for t in toys),
                                 legal_witnesses=sum(t["matches"] for t in toys)))
    parity, definitions = {}, {}
    for label in ("en-plant", "fi-control"):
        data, records = load_records(label)
        language, role = label.split("-")
        historical = read(PRIOR / f"SEAL_{language}_{role}.json")
        if label == "en-plant":
            wanted = {r["text_sha256"] for r in historical["pool"]}
            fixed, weak = data["fixed"], data["weak"]
            before = b"".join(bytes(line) for line in fixed[:weak])
            after = b"".join(bytes(line) for line in fixed[weak+1:])
            leaders = {i for i, (_, _, line) in enumerate(records)
                       if sha256(before + bytes(line) + after).hexdigest() in wanted}
            assert len(leaders) == 20
            spaced_ordinals = {i * len(records) // EN_SPACED for i in range(EN_SPACED)}
            ordinals = sorted(leaders | spaced_ordinals)
            definitions[label] = dict(rule="published top 20 union 256 equally spaced ordinals",
                                      published_top20=sorted(wanted), ordinal_digest=recipe.json_sha(ordinals))
            records = [records[i] for i in ordinals]
        else:
            definitions[label] = dict(rule="all distinct native records")
        parity[label], pool = compare(data, records)
        assert pool == historical["pool"]
        assert parity[label]["selected"] == historical["selected_text_sha256"]
        assert parity[label]["rule"] == historical["rule"]
    assert parity["en-plant"]["selected_changed_row"] is not None
    assert parity["fi-control"]["rule"] == "abstain"
    assert any(row["tied_adjacent_ranks"] for row in parity.values()), "No score tie in frozen parity pools"
    events.append(stamp("literal and stock parity checkpointed"))
    write(OUT / "PARITY.json", dict(definitions=definitions, pools=parity, stages=events.copy()))

    events.append(stamp("equal-work throughput started"))
    start = awake()
    data, records = load_records("fi-plant")
    full_stream_parse_and_pin = awake() - start
    trace = read(OUT / "TRACE.json")
    from cr1642_worker import CachedScores
    _, model = model_for(data["packet"], data["language"], recipe.ASSETS)
    scores = CachedScores(model, data["fixed"], data["weak"])
    trace_entries = [scores.entry(native) for native in spaced(records, TRACE_SIZE)]
    assert recipe.json_sha([[r["text_sha256"], r["old4"], r["S"]] for r in trace_entries]) == trace["score_digest"]
    bench, _ = compare(data, spaced(records, BENCH_SIZE), cached_first=True)
    stock, cached = (bench[k]["awake_s"] for k in ("stock", "cached"))
    measured_sweep = trace["sweeps"]["fi-plant"]["awake_s"]
    startup_and_publication_allowance = 5
    inclusive = (cached / BENCH_SIZE * len(records) + measured_sweep
                 + full_stream_parse_and_pin + startup_and_publication_allowance)
    speedup = stock / cached
    events.append(stamp("equal-work throughput checkpointed"))
    passed = speedup >= 2 and inclusive < 240
    write(OUT / "BENCH.json", dict(passed=passed, benchmark=bench, stock_texts_per_s=BENCH_SIZE/stock,
                                  cached_texts_per_s=BENCH_SIZE/cached, speedup=speedup,
                                  projected_full_texts=len(records), measured_sweep_s=measured_sweep,
                                  full_stream_parse_and_pin_s=full_stream_parse_and_pin,
                                  startup_and_publication_allowance_s=startup_and_publication_allowance,
                                  inclusive_estimate_s=inclusive, stages=events,
                                  cpu_s=process_time()-cpu_start))
    assert passed, "Throughput or inclusive-estimate threshold failed"


if __name__ == "__main__":
    if sys.argv[1:] == ["trace"]:
        trace()
    elif sys.argv[1:] == ["benchmark"]:
        benchmark()
    else:
        raise SystemExit("usage: cr1642_bench.py trace|benchmark")
