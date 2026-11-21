"""Seal frozen C1 choices from replay-valid practice certificates, then grade."""
from pathlib import Path

from ds1484_packets import replay
from kn25_1493_grade import FLOOR, c1, Model
from sc1409_replay_io import parse, pin, read, text_hash, verify, write
from sd1540_inputs import EN391, EN400, P1, P3, P4, SHUFFLE, frozen_plan
from sd1540_watch import OUT, WORK, awake, checkpoint, configure, start_clock

MINIMUM = 1007


def pool_from_seal(spec, sealed):
    packet = Path(verify(spec["packet"])["path"])
    case = parse(packet)
    c1.ASSETS = WORK / "assets"
    cache = {}
    arm_entries = {row["seed"]: [] for row in sealed}
    events = []
    scorer = Model(case) if any(row["certificates"] for row in sealed) else None
    root_launch = min(row["timing"]["launch_awake"] for row in sealed)
    for seal in sealed:
        if not seal["raw"]:
            assert not seal["certificates"]
            continue
        raw = read(verify(seal["raw"])["path"])
        seed = seal["seed"]
        for record in seal["valid"]:
            key = raw["certificates"][record["index"]]["witness"]
            flat = c1.verify_key(case, key)
            assert text_hash(key["plaintext"]) == record["sha256"]
            if flat not in cache:
                cache[flat] = dict(flat=flat, text_sha256=record["sha256"],
                                   old4=scorer.score(key["plaintext"], 4),
                                   S=scorer.score(key["plaintext"], 5))
            entry = dict(cache[flat], witness=key, rank=len(arm_entries[seed]) + 1)
            arm_entries[seed].append(entry)
            offset = seal["timing"]["launch_awake"] - root_launch
            events.append((offset + record["seconds"], seed, entry["rank"], entry))
    return c1.Pool(packet, case, [], {}), arm_entries, sorted(events)


def pick_details(row, rule, *, output=None):
    if row is None:
        return dict(rule=rule, pick=None)
    details = dict(text_sha256=row["text_sha256"], fourgram=row["old4"], S=row["S"],
                   worst_message=row["worst"], exact_messages=9)
    if output:
        write(output, row["witness"])
        details["witness"] = pin(output)
    return dict(rule=rule, pick=details)


def choose(label, spec, seal):
    rows = read(verify(seal)["path"])
    base, per_seed, events = pool_from_seal(spec, rows)
    decisions = {}
    for seed, entries in per_seed.items():
        subset = base.subset(entries)
        pick, rule = c1.choose_c1(subset, c1.ranked(subset))
        decisions[seed] = pick_details(pick, rule, output=WORK / "outputs" / f"{label}-{seed}-C1.json")

    union, transitions = {}, []
    last_top, previous = (), (None, "abstain")
    for stamp, seed, _, entry in events:
        if entry["flat"] in union:
            continue
        ranked_entry = dict(entry, rank=len(union) + 1)
        union[entry["flat"]] = ranked_entry
        subset = base.subset(list(union.values()))
        top = c1.ranked(subset)[:20]
        top_hashes = tuple(row["text_sha256"] for row in top)
        if top_hashes == last_top:
            continue
        last_top = top_hashes
        choice, rule = c1.choose_c1(subset, top)
        state = (choice["text_sha256"] if choice else None, rule)
        if state != previous:
            transitions.append(dict(seconds=round(stamp, 6), triggering_seed=seed,
                                    distinct=len(union), sha256=state[0], rule=rule))
            previous = state
    pool = base.subset(list(union.values()))
    choice, rule = c1.choose_c1(pool, c1.ranked(pool))
    assert previous == (choice["text_sha256"] if choice else None, rule)
    ultimate = pick_details(choice, rule, output=WORK / "outputs" / f"{label}-union-C1.json")
    first_pick = next((row["seconds"] for row in transitions if row["sha256"]), None)
    first_final = next((row["seconds"] for row in transitions
                        if choice and choice["text_sha256"] == row["sha256"]), None)
    inputs = dict(arms=decisions, union=ultimate, transitions=transitions, distinct=len(union),
                  earliest_any_pick_seconds=first_pick, earliest_final_pick_seconds=first_final,
                  readable_floor_hits=sum(row["old4"] >= FLOOR for row in pool.entries))
    return base.case, per_seed, pool.entries, rows, inputs


def grade_pick(case, choice, reference):
    selected = choice["pick"]
    if selected is None:
        return dict(rule=choice["rule"], pick=None, wrong=False)
    key = read(verify(selected["witness"])["path"])
    flat = replay(case.packet(), key)
    assert c1.verify_key(case, key) == flat
    assert text_hash(key["plaintext"]) == selected["text_sha256"]
    residual = [index for index, (a, b) in enumerate(zip(flat, reference, strict=True))
                if a != b] if reference else None
    correct = 1027 - len(residual) if reference else None
    return dict(rule=choice["rule"], pick=dict(selected, correct=correct, residual_positions=residual),
                wrong=correct is None or correct < MINIMUM)


def grade_root(spec, case, per_seed, union, rows, inputs):
    reference = replay(case.packet(), read(verify(spec["answer"])["path"])) if "answer" in spec else None

    def best(entries):
        if not reference:
            return None
        return max((sum(a == b for a, b in zip(row["flat"], reference, strict=True))
                    for row in entries), default=None)

    arms = []
    for row in rows:
        seed = row["seed"]
        seeds = per_seed[seed]
        assert len(seeds) == row["certificates"]
        arms.append(dict(seed=seed, cap_seconds=row["timing"]["cap_seconds"],
                         evaluable=row["evaluable"], status=row["status"], conflicts=row["conflicts"],
                         decisions=row["decisions"], sat_snapshot_seconds=row["sat_snapshot_seconds"],
                         certificates=len(seeds), first_certificate_seconds=row["first_certificate_seconds"],
                         pool_best=best(seeds), readable_floor_hits=sum(r["old4"] >= FLOOR for r in seeds),
                         C1=grade_pick(case, inputs["arms"][seed], reference)))
    final = grade_pick(case, inputs["union"], reference)
    wrong = sum(arm["C1"]["wrong"] for arm in arms) + final["wrong"]
    clean = all(arm["evaluable"] for arm in arms)
    return dict(arms=arms, union_distinct=len(union), union_pool_best=best(union), union_C1=final,
                earliest_any_pick_seconds=inputs["earliest_any_pick_seconds"],
                earliest_final_pick_seconds=inputs["earliest_final_pick_seconds"],
                readable_floor_hits=inputs["readable_floor_hits"], wrong_picks=wrong,
                evaluable=clean, reads_before_joint_controls=bool(reference and final["pick"] and not wrong and clean),
                shuffle_silent=(clean and not wrong) if reference is None else None)


def grade():
    assert awake() < start_clock() + 12600 - 120, "No awake time left for grading and closeout"
    plan = frozen_plan()
    stages = [read(OUT / f"STAGE{i}.json") for i in (1, 2)]
    roots = [label for stage in stages for label in stage["roots"]]
    specs = read(WORK / "manifest.json")
    evaluations, decisions = {}, {}
    for label in roots:
        seal = read(OUT / f"{label.upper()}_SEAL.json")["seal"]
        evaluations[label] = choose(label, specs[label], seal)
        decisions[label] = evaluations[label][-1]
        print(label, "C1 decisions sealed in memory", flush=True)
    checkpoint("DECISIONS", status="SEALED_BEFORE_GRADING", plan=plan, cases=decisions)
    graded = {label: grade_root(specs[label], *args) for label, args in evaluations.items()}
    silent = graded.get(SHUFFLE, {}).get("shuffle_silent")
    wrong = sum(row["wrong_picks"] for row in graded.values())
    for label in graded:
        graded[label]["reads"] = bool(graded[label]["reads_before_joint_controls"] and silent and not wrong)
    english = sum(graded.get(label, {}).get("reads", False) for label in (EN400, EN391))
    finnish = sum(graded.get(label, {}).get("reads", False) for label in (P3, P4))
    checkpoint("VERDICT", status="GRADED" if graded else "NO_PORTFOLIO_RUN", cases=graded,
               english_reads=english if any(label in graded for label in (EN400, EN391)) else None,
               finnish_rescues=finnish if any(label in graded for label in (P3, P4)) else None,
               opened_finnish_reads=2 + finnish if silent and not wrong else None,
               wrong_picks=wrong, shuffle_silent=silent,
               no_loss_read=graded.get(P1, {}).get("reads_before_joint_controls"),
               stage1=stages[0]["status"], stage2=stages[1]["status"])


if __name__ == "__main__":
    configure()
    grade()
