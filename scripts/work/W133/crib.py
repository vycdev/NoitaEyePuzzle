"""Census of exact one-action alternatives and misleading conditional forecasts."""

import argparse
import signal
from time import perf_counter

from packets import BOOKS, FIELD, GENERATED, LENGTH, PREFIX, RESULTS
from packets import digest, dump, load, make_plant, packet, read_book, rng_for
from phase import independent
from run import MODELS, assess_plant, check_witness, count_forecasts, packet_id
from run import seal, solve_packet, timer_expired, verify_seal


PUBLIC = GENERATED / "crib.public.json"
ANSWERS = GENERATED / "crib.answers.json"
FORECASTS = GENERATED / "crib.forecasts.json"
AUDIT = GENERATED / "crib.audit.json"


def later_sources(edition, arm, earlier):
    used = {(source["rune"], source["index"])
            for receipt in earlier for name, row in receipt["rows"].items()
            if name.startswith(edition) and name.endswith("/plant")
            for source in row["source"]}
    runes = read_book(edition)
    starts = [(rune, start) for rune, letters in runes.items()
              for start in range(len(letters) - LENGTH + 1)
              if all(rune != r or abs(start - s) >= LENGTH for r, s in used)]
    rng = rng_for(arm, edition, "source")
    for _ in range(16):
        rune, start = rng.choice(starts)
        region = runes[rune][start:start + LENGTH]
        yield {
            "rune": rune, "index": start, "line": region[0][1], "last_line": region[-1][1],
            "actions": [action for action, _ in region],
        }
        starts = [(r, s) for r, s in starts if r != rune or abs(s - start) >= LENGTH]


def generate():
    q = FIELD
    earlier = [load(RESULTS / f"{name}.json") for name in ("base", "phase")]
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(later_sources(edition, "crib", earlier))
        for case in range(8):
            name = f"{edition}{case}"
            rng = rng_for("crib", edition, case, "key")
            chart = rng.sample(range(q), q)
            slopes = rng.sample(range(1, q), 4)
            selectors = rng.sample(range(1, q), 4)
            resets = [rng.randrange(q) for _ in range(2)]
            sources_for_case = sources[2 * case:2 * case + 2]
            left, right = [source["actions"] for source in sources_for_case]
            plant = make_plant(q, slopes, chart, selectors, resets, (left, right))
            emissions = plant["emissions"]
            public.append(packet(name, "plant", q, slopes, [left, right], emissions, PREFIX))
            for t, action in enumerate(right[:PREFIX]):
                for replacement in range(4):
                    if replacement == action:
                        continue
                    alternate = list(right)
                    alternate[t] = replacement
                    public.append(packet(name, f"at{t:02d}-id{replacement}", q, slopes,
                                         [left, alternate], emissions, PREFIX))
            answers[name] = {**plant, "sources": sources_for_case}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {packet_id(packet): solve_packet(packet) for packet in load(PUBLIC)}
    dump(FORECASTS, {"rows": rows, "wall_seconds": perf_counter() - started})
    seal("crib", PUBLIC, FORECASTS)
    print(f"Sealed {len(rows)} crib alternatives and positives.", flush=True)


def audit_census(packets, solver):
    raw = independent("physical_census", packets)
    assert len(raw) == len(packets) * len(MODELS)
    witness_count, emission_count = 0, 0
    rows = {}
    for i, packet in enumerate(packets):
        ident = packet_id(packet)
        rows[ident] = {}
        for j, (side, indices) in enumerate(MODELS.items()):
            line = raw[len(MODELS) * i + j]
            status = solver[ident]["models"][side]
            if line == "CAP" or status["status"] == "CAP":
                rows[ident][side] = None
                continue
            models, *forecasts = map(int, line.split())
            assert (status["status"] == "SAT") == bool(models), (ident, side, line)
            expected = sum(status.get("forecasts", []), [])
            assert expected == [name if name >= 0 else None for name in forecasts], (ident, side, line)
            for witness in status.get("witnesses", []):
                emission_count += check_witness(packet, indices, witness)
                witness_count += 1
            rows[ident][side] = models
    return {"rows": rows, "witnesses": witness_count, "emissions": emission_count}


def audit():
    started = perf_counter()
    committed = verify_seal("crib", PUBLIC, FORECASTS)
    public, solved = load(PUBLIC), load(FORECASTS)
    audit_result = audit_census(public, solved["rows"])
    dump(AUDIT, {
        **audit_result, "seal": committed, "wall_seconds": perf_counter() - started,
    })
    print(f"Independently checked {len(public)} crib packets.", flush=True)


def grade():
    started = perf_counter()
    committed = verify_seal("crib", PUBLIC, FORECASTS)
    audit_result = load(AUDIT)
    assert audit_result["seal"] == committed
    public, solved = load(PUBLIC), load(FORECASTS)
    answers = load(ANSWERS)
    rows = {}
    survivors = []
    for entry in public:
        ident = packet_id(entry)
        models = solved["rows"][ident]["models"]
        counts = audit_result["rows"][ident]
        row = rows[ident] = {"assignments": [counts[side] for side in MODELS],
                              "cpu_seconds": solved["rows"][ident]["cpu_seconds"]}
        actual = answers[entry["case"]]
        if entry["arm"] == "plant":
            row["source"] = [{k: v for k, v in source.items() if k != "actions"}
                             for source in actual["sources"]]
            row["forecast_result"] = assess_plant(entry, actual, models)
            continue
        if counts["joint"] is None or counts["joint"] == 0:
            continue
        local = [set(window["seen"]) for window in entry["windows"]]
        expected = [labels[PREFIX:] for labels in actual["emissions"]]
        inferred = models["joint"]["forecasts"]
        row["forecast_result"] = count_forecasts(inferred, expected, local)
        row["forecasts"] = inferred
        row["mismatches"] = [
            [window, PREFIX + position, inferred_name, true_name]
            for window, (candidate, actual_window) in enumerate(zip(inferred, expected))
            for position, (inferred_name, true_name) in enumerate(zip(candidate, actual_window))
            if inferred_name is not None and inferred_name != true_name
        ]
        survivors.append(packet(entry["case"], entry["arm"], FIELD, entry["slopes"],
                                [window["actions"] for window in entry["windows"]],
                                actual["emissions"], LENGTH))

    signal.signal(signal.SIGPROF, timer_expired)
    full_solver = {packet_id(entry): solve_packet(entry) for entry in survivors}
    print(f"Scored sealed forecasts. Auditing the {len(survivors)} surviving edits on the full output.",
          flush=True)
    full_audit = audit_census(survivors, full_solver)
    for ident, data in full_audit["rows"].items():
        rows[ident]["full_output_assignments"] = data["joint"]
        if data["joint"]:
            rows[ident]["full_output_witness"] = full_solver[ident]["models"]["joint"]["witnesses"][0]
    dump(RESULTS / "crib.json", {
        **committed, "answers_sha256": digest(ANSWERS), "rows": rows,
        "assignment_columns": list(MODELS),
        "forecast_wall_seconds": solved["wall_seconds"], "audit_wall_seconds": audit_result["wall_seconds"],
        "graded_wall_seconds": perf_counter() - started, "witnesses": audit_result["witnesses"],
        "emissions": audit_result["emissions"], "full_witnesses": full_audit["witnesses"],
        "full_emissions": full_audit["emissions"],
    })
    print(f"Graded {len(public)} crib packets.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
