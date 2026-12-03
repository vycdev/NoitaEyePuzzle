"""Sealed follow-up with an unknown relative reset multiplier."""

import argparse
import signal
import subprocess
from time import perf_counter, process_time

from exact import Problem
from packets import (
    BOOKS, FIELD, GENERATED, LENGTH, PREFIX, RESULTS, digest, dump, encrypt, load,
    make_plant, mixed_selectors, packet, read_book, rng_for,
)
from run import (
    CAP_SECONDS, PacketTimeout, assess_plant, census_input, check_witness, packet_id,
    physical_replay, seal, timer_expired, verify_seal,
)


PUBLIC = GENERATED / "phase.public.json"
FORECASTS = GENERATED / "phase.forecasts.json"
ANSWERS = GENERATED / "phase.answers.json"
AUDIT = GENERATED / "phase.audit.json"


def new_sources(edition, base):
    used = [(source["rune"], source["index"])
            for name, row in base["rows"].items() if name.startswith(edition) and name.endswith("/plant")
            for source in row["source"]]
    runes = read_book(edition)
    starts = [(rune, start) for rune, letters in runes.items()
              for start in range(len(letters) - LENGTH + 1)
              if all(rune != r or abs(start - s) >= LENGTH for r, s in used)]
    rng = rng_for("phase", edition, "source")
    for _ in range(16):
        rune, start = rng.choice(starts)
        excerpt = runes[rune][start:start + LENGTH]
        yield {
            "rune": rune, "index": start, "line": excerpt[0][1], "last_line": excerpt[-1][1],
            "actions": [action for action, _ in excerpt],
        }
        starts = [(r, s) for r, s in starts if r != rune or abs(s - start) >= LENGTH]


def generate():
    base = load(RESULTS / "base.json")
    public = []
    answers = {}
    q = FIELD
    for edition in BOOKS:
        sources = list(new_sources(edition, base))
        for case in range(8):
            name = f"{edition}{case}"
            rng = rng_for("phase", edition, case, "key")
            chart = rng.sample(range(q), q)
            slopes = rng.sample(range(1, q), 4)
            selectors = rng.sample(range(1, q), 4)
            resets = [rng.randrange(q) for _ in range(2)]
            phase = rng.randrange(2, q)
            source = sources[2 * case:2 * case + 2]
            actions = [item["actions"] for item in source]
            actual = make_plant(q, slopes, chart, selectors, resets, actions, (1, phase))
            public.append(packet(name, "plant", q, slopes, actions, actual["emissions"], PREFIX))
            scalar = rng_for("phase", edition, case, "scalar").randrange(2, q)
            mixed = mixed_selectors(q, selectors, rng_for("phase", edition, case, "mixed"))
            controls = {}
            for arm, vector in (("mixed", mixed), ("proportional", [scalar * r % q for r in selectors])):
                right = encrypt(actions[1], slopes, vector, chart, q, resets[1], phase)
                emitted = [actual["emissions"][0], right]
                controls[arm] = {"selectors": vector, "emissions": emitted}
                public.append(packet(name, arm, q, slopes, actions, emitted, PREFIX))
            answers[name] = {**actual, "sources": source, "controls": controls, "scalar": scalar}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def solve_packet(packet):
    started = process_time()
    signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
    try:
        left, right = [Problem(packet, (i,)).solve() for i in range(2)]
        branches = {}
        fixed = None
        for phase in range(1, packet["q"]):
            problem = Problem(packet, (0, 1), (1, phase))
            verdict = problem.solve()
            if phase == 1:
                fixed = verdict
            if verdict["status"] != "SAT":
                continue
            count = sum(1 for _ in problem.space.points())
            branches[phase] = {**verdict, "assignments": count}
        forecasts = []
        if branches:
            flattened = [sum(branch["forecasts"], []) for branch in branches.values()]
            consensus = [names[0] if all(name == names[0] for name in names) else None
                         for names in zip(*flattened)]
            left_length = len(left["forecasts"][0])
            forecasts = [consensus[:left_length], consensus[left_length:]]
        return {
            "status": "SAT" if branches else "UNSAT", "branches": branches, "fixed": fixed,
            "left": left, "right": right, "forecasts": forecasts, "cpu_seconds": process_time() - started,
        }
    except PacketTimeout:
        return {"status": "CAP", "cpu_seconds": process_time() - started}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {packet_id(packet): solve_packet(packet) for packet in load(PUBLIC)}
    dump(FORECASTS, {"rows": rows, "wall_seconds": perf_counter() - started})
    seal("phase", PUBLIC, FORECASTS)
    print(f"Sealed {len(rows)} phase packets in {perf_counter() - started:.3f} wall seconds.")


def independent(program, packets):
    return subprocess.run([GENERATED / program], input=census_input(packets), capture_output=True,
                          text=True, check=True).stdout.splitlines()


def audit():
    started = perf_counter()
    fixed_seal = verify_seal("phase", PUBLIC, FORECASTS)
    packets = load(PUBLIC)
    forecasts = load(FORECASTS)["rows"]
    phase_rows = independent("phase_census", packets)
    fixed_rows = independent("physical_census", packets)
    assert len(phase_rows) == len(packets)
    assert len(fixed_rows) == len(packets) * 3
    witnesses, emissions = 0, 0
    rows = {}
    for i, (packet, phase_line) in enumerate(zip(packets, phase_rows)):
        ident = packet_id(packet)
        row = forecasts[ident]
        local_lines = fixed_rows[3 * i:3 * i + 3]
        if "CAP" in [phase_line, row["status"], *local_lines]:
            rows[ident] = {"status": "CAP"}
            continue
        count, hit_count, *data = map(int, phase_line.split())
        phase_counts = dict(zip(data[:2 * hit_count:2], data[1:2 * hit_count:2]))
        assert count == sum(phase_counts.values())
        assert phase_counts == {int(phase): branch["assignments"]
                                for phase, branch in row["branches"].items()}, (ident, phase_counts)
        assert sum(row["forecasts"], []) == [name if name >= 0 else None for name in data[2 * hit_count:]], ident
        for name, indices, line in zip(("left", "right", "fixed"), ((0,), (1,), (0, 1)), local_lines):
            models, *local = map(int, line.split())
            assert (row[name]["status"] == "SAT") == bool(models), (ident, name)
            model_result = row[name].get("forecasts", [])
            assert sum(model_result, []) == [value if value >= 0 else None for value in local], (ident, name)
            if name != "fixed":
                for witness in row[name].get("witnesses", []):
                    emissions += check_witness(packet, indices, witness)
                    witnesses += 1
        for branch in row["branches"].values():
            for witness in branch["witnesses"]:
                emissions += check_witness(packet, (0, 1), witness)
                witnesses += 1
        rows[ident] = {"status": row["status"], "assignments": count, "phases": phase_counts}
    dump(AUDIT, {
        "seal": fixed_seal, "rows": rows, "witnesses": witnesses, "emissions": emissions,
        "wall_seconds": perf_counter() - started,
    })
    print(f"Independently checked {len(rows)} phase packets and {witnesses} physical witnesses.")


def grade():
    commitment = verify_seal("phase", PUBLIC, FORECASTS)
    audited = load(AUDIT)
    assert audited["seal"] == commitment
    packets = load(PUBLIC)
    forecasts = load(FORECASTS)
    answers = load(ANSWERS)
    rows = {}
    for packet in packets:
        ident = packet_id(packet)
        arm = packet["arm"]
        row = forecasts["rows"][ident]
        result = rows[ident] = {**audited["rows"][ident], "cpu_seconds": row["cpu_seconds"]}
        if result["status"] == "CAP":
            continue
        answer = answers[packet["case"]]
        result["local_status"] = [row["left"]["status"], row["right"]["status"]]
        result["fixed_branch"] = row["fixed"]["status"]
        if arm == "plant" or arm == "proportional":
            grading_key = dict(answer)
            right_phase = answer["multipliers"][1]
            if arm == "proportional":
                control = answer["controls"][arm]
                right_window = packet["windows"][1]
                right = physical_replay(FIELD, packet["slopes"], control["selectors"], answer["chart"],
                                        right_window["actions"], answer["resets"][1], right_phase)
                assert right == control["emissions"][1]
                right_phase = right_phase * answer["scalar"] % FIELD
                grading_key.update(emissions=control["emissions"], multipliers=[1, right_phase])
            assert str(right_phase) in result["phases"], ident
            result["planted_phase_or_equivalent"] = right_phase
            result["source"] = [{k: v for k, v in source.items() if k != "actions"}
                                for source in answer["sources"]]
            result["forecast_result"] = assess_plant(packet, grading_key, {
                "left": row["left"], "right": row["right"],
                "joint": {"status": row["status"], "forecasts": row["forecasts"]},
            })
        else:
            control = answer["controls"][arm]
            right = physical_replay(FIELD, packet["slopes"], control["selectors"], answer["chart"],
                                    packet["windows"][1]["actions"], answer["resets"][1],
                                    answer["multipliers"][1])
            assert right == control["emissions"][1]
    dump(RESULTS / "phase.json", {
        **commitment, "answers_sha256": digest(ANSWERS), "rows": rows,
        "forecast_wall_seconds": forecasts["wall_seconds"], "audit_wall_seconds": audited["wall_seconds"],
        "witnesses": audited["witnesses"], "emissions": audited["emissions"],
    })
    print(f"Graded {len(packets)} phase packets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
