"""Blind one-action crib repair after a fixed six-glyph disclosure."""

import argparse
import signal
from time import perf_counter

from crib import later_sources
from exact import Problem
from inverse_alias import source_history
from packets import BOOKS, FIELD, GENERATED, PREFIX, RESULTS
from packets import digest, dump, load, make_plant, packet, rng_for
from phase import independent
from run import CAP_SECONDS, PacketTimeout, check_witness, packet_id, physical_replay, seal
from run import timer_expired, verify_seal


PUBLIC = GENERATED / "repair.public.json"
ANSWERS = GENERATED / "repair.answers.json"
FORECASTS = GENERATED / "repair.forecasts.json"
AUDIT = GENERATED / "repair.audit.json"


def generate():
    q = FIELD
    earlier = [*source_history(), *(load(RESULTS / f"{name}.json")
                                    for name in ("inverse_alias", "slopes", "full_slopes"))]
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(later_sources(edition, "repair", earlier))
        for i in range(4):
            name = f"{edition}{i}"
            rng = rng_for("repair", edition, i, "key")
            chart = rng.sample(range(q), q)
            slopes = rng.sample(range(1, q), 4)
            selectors = rng.sample(range(1, q), 4)
            resets = [rng.randrange(q) for _ in range(2)]
            origins = sources[2 * i:2 * i + 2]
            left, right = [source["actions"] for source in origins]
            actual = make_plant(q, slopes, chart, selectors, resets, (left, right))
            emissions = actual["emissions"]
            errors = {}
            for arm, count in (("clean", 0), ("one", 1), ("two", 2)):
                claimed = list(right)
                if count:
                    damage = rng_for("repair", edition, i, arm)
                    for t in damage.sample(range(14, 20), count):
                        claimed[t] = damage.choice([k for k in range(4) if k != right[t]])
                proposal = packet(name, arm, q, slopes, [left, claimed], emissions, PREFIX)
                proposal["windows"][1]["seen"] = emissions[1][:PREFIX + 6]
                public.append(proposal)
                errors[arm] = [[t, a, b] for t, (a, b) in enumerate(zip(right, claimed)) if a != b]
            answers[name] = {**actual, "sources": origins, "errors": errors}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def variants(entry):
    observed = entry["windows"][1]
    given = observed["actions"]
    menu = [("as_given", given)]
    for t, current in enumerate(given[:PREFIX]):
        for replacement in range(4):
            if replacement == current:
                continue
            changed = list(given)
            changed[t] = replacement
            menu.append((f"at{t:02d}-id{replacement}", changed))
    for length in (PREFIX, PREFIX + 6):
        for name, actions in menu:
            yield {
                **entry, "arm": f"{entry['arm']}.{length}.{name}",
                "windows": [entry["windows"][0], {"actions": actions, "seen": observed["seen"][:length]}],
            }


def existence(entry):
    signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
    try:
        problem = Problem(entry, (0, 1))
        if problem.parameters is None:
            return {"status": "UNSAT"}
        first = next(problem.space.points(), None)
        if first is None:
            return {"status": "UNSAT"}
        return {"status": "SAT", "witness": problem.witness(first)}
    except PacketTimeout:
        return {"status": "CAP"}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {packet_id(variant): existence(variant) for entry in load(PUBLIC) for variant in variants(entry)}
    dump(FORECASTS, {"rows": rows, "wall_seconds": perf_counter() - started})
    seal("repair", PUBLIC, FORECASTS)
    print(f"Sealed {len(rows)} repair candidates.", flush=True)


def audit():
    started = perf_counter()
    verified = verify_seal("repair", PUBLIC, FORECASTS)
    public = load(PUBLIC)
    forecasts = load(FORECASTS)["rows"]
    entries = [variant for entry in public for variant in variants(entry)]
    lines = independent("phase_census", entries)
    assert len(lines) == len(entries)
    rows = {}
    witnesses, emissions = 0, 0
    for entry, line in zip(entries, lines):
        ident = packet_id(entry)
        row = forecasts[ident]
        if line == "CAP" or row["status"] == "CAP":
            rows[ident] = "CAP"
            continue
        _, n, *support = map(int, line.split())
        phase = dict(zip(support[:2 * n:2], support[1:2 * n:2]))
        exists = bool(phase.get(1))
        assert exists == (row["status"] == "SAT"), (ident, line)
        rows[ident] = row["status"]
        if exists:
            emissions += check_witness(entry, (0, 1), row["witness"])
            witnesses += 1
    dump(AUDIT, {
        "seal": verified, "rows": rows, "wall_seconds": perf_counter() - started,
        "witnesses": witnesses, "emissions": emissions,
    })
    print(f"Independently checked {len(rows)} repair candidates.", flush=True)


def grade():
    commitment = verify_seal("repair", PUBLIC, FORECASTS)
    audited = load(AUDIT)
    assert audited["seal"] == commitment
    forecasts = load(FORECASTS)
    answers = load(ANSWERS)
    rows = {}
    for entry in load(PUBLIC):
        ident = packet_id(entry)
        actual = answers[entry["case"]]
        truth = [window["actions"] for window in actual["sources"]]
        arm = entry["arm"]
        for i, sequence in enumerate(truth):
            assert actual["emissions"][i] == physical_replay(
                FIELD, entry["slopes"], actual["selectors"], actual["chart"], sequence, actual["resets"][i],
            )
        errors = actual["errors"][arm]
        expected = "as_given" if not errors else (
            f"at{errors[0][0]:02d}-id{errors[0][1]}" if len(errors) == 1 else None
        )
        row = rows[ident] = {"true_candidate": expected, "errors": errors, "rounds": {}}
        if arm == "clean":
            row["source"] = [{k: v for k, v in source.items() if k != "actions"}
                             for source in actual["sources"]]
        for length in (PREFIX, PREFIX + 6):
            stem = f"{ident}.{length}."
            menu = {name[len(stem):]: verdict for name, verdict in audited["rows"].items()
                    if name.startswith(stem)}
            assert len(menu) == 61
            caps = sum(verdict == "CAP" for verdict in menu.values())
            legal = [variant for variant, verdict in menu.items() if verdict == "SAT"]
            unique = legal[0] if len(legal) == 1 and not caps else None
            row["rounds"][length] = {
                "caps": caps, "legal": legal, "unique": unique,
                "correct_unique": unique is not None and unique == expected,
                "wrong_unique": unique is not None and unique != expected,
                "true_retained": expected in legal if expected is not None else None,
            }
    dump(RESULTS / "repair.json", {
        **commitment, "answers_sha256": digest(ANSWERS), "rows": rows,
        "forecast_wall_seconds": forecasts["wall_seconds"], "audit_wall_seconds": audited["wall_seconds"],
        "witnesses": audited["witnesses"], "emissions": audited["emissions"],
    })
    print(f"Graded {len(rows)} noisy crib packets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
