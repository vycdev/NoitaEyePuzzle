"""Keep the development and frozen opened decisions in distinct receipts."""
from pathlib import Path

from ft1578_runtime import pin, read
from ps1792_run import (ASSETS, FIELDS, OLD, OUT, ROOT, WORK, WORKERS, archive, archived, begin,
                         checkpoint, end, launch, meter, replay_sound, sound)

BUDGET = 600
ALLOCATION = (115, 115, 370)
EVIDENCE = dict(mode="anchored", physical="best-single")
KERNEL_MARGIN = 1.5
KEYLESS = {"TIME_CAP", "RESTRICTED_UNSAT"}
ARMS = ("sound-S1", "sound-S2", "evidence")
RULE = dict(min_correct=1007, total_letters=1027, exact_reencryptions=9,
            certify_every_residual=True, development_plants=3, development_shuffles=2,
            null_key_is_failure=True, choice="First independently certified legal key per case.",
            cap="A time cap earns zero plant credit and is unresolved evidence about the model.")


def development_plan():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert sum(ALLOCATION) == BUDGET
    path = OUT / "DEVELOPMENT_PLAN.json"
    assert not path.exists()
    return checkpoint("DEVELOPMENT_PLAN", status="RECORDED_BEFORE_DEVELOPMENT", cpu_seconds=BUDGET,
                      order=ARMS, allocations=dict(zip(ARMS, ALLOCATION, strict=True)),
                      kernel_margin_seconds=KERNEL_MARGIN, evidence=EVIDENCE, rule=RULE,
                      ranking="Keep each menu multiset and rank by root arc support, conditional "
                      "supplied-prefix arc support, count of consistent supplied transitions, "
                      "then count of feasible hidden emissions in exact conditional replay. "
                      "Keep original order on ties. Fix other rows to the current companion "
                      "proposal and use a deterministic root-supported reset for scoring only.",
                      physical="Free the two selector rows. Use the best improved top row as a single "
                      "companion change, then give the unchanged full re-ordered menus to SAT. "
                      "At most 89% of the last leg goes to the physical search, with 24 CPU s reserved.",
                      cases=read(OLD / "PROTOCOL.json")["case_order"],
                      controls="zipped matches from step 1786, with their archived sound menus",
                      code=[pin(ROOT / "scripts" / f"ps1792_{k}.py")
                            for k in ("worker", "evidence")])


def controls():
    started = begin("EVIDENCE_CHECKS")
    assert read(OUT / "DEVELOPMENT_PLAN.json")["status"] == "RECORDED_BEFORE_DEVELOPMENT"
    out = WORKERS / "evidence-controls.json"
    timing = launch("evidence-controls", "audit-evidence", [WORKERS, out], 1250)
    audit = read(out)
    assert timing["status"] == "FINISHED" and audit["status"] == "PASS"
    assert audit["retained"] == 1080 and len(audit["controls"]) == 40
    checkpoint("EVIDENCE_CHECKS", **audit, timing=timing, cpu_seconds=meter() - started)


def evidence_read(tag, entry, pick, cap, config):
    output, ranks = (WORKERS / f"{tag}.{kind}.json" for kind in ("decision", "ranks"))
    timing = launch(tag, "evidence-read", [entry[k] for k in FIELDS[:3]]
                    + [pick, ranks, output, cap, end() - 180, config["mode"], config["physical"]], cap)
    data = read(output) or {}
    status = data.get("status", "ERROR") if timing["status"] == "FINISHED" else timing["status"]
    if status in {"ARM_CPU_CAP", "CPU_CAP"}:
        status = "TIME_CAP"
    elif status in {"ERROR", "SEARCHING"}:
        raise RuntimeError(f"Missing terminal decision for {tag}: {status}")
    return dict(status=status, cpu_seconds=timing["cpu_seconds"], timing=timing,
                output=pin(output) if output.exists() else None,
                rankings=pin(ranks) if ranks.exists() else None,
                attempts=data.get("attempts", []), selected=read(pick)["order"][:2])


def portfolio(tag, entry, pick, plan):
    legs, spent = {}, 0.
    for name in plan["order"]:
        allotted = plan["allocations"][name]
        cap = min(allotted, plan["cpu_seconds"] - spent) - plan["kernel_margin_seconds"]
        if cap <= .2:
            break
        if name == "evidence":
            trial = evidence_read(tag + "-C", entry, pick, cap, plan["evidence"])
        else:
            trial = replay_sound(tag, entry, pick, int(name[-1]), cap, prefix="portfolio")
        legs[name] = trial | {"allotted_cpu_seconds": allotted}
        spent += trial["cpu_seconds"]
        checkpoint(f"DECISION_{tag}_{name}", **legs[name])
        if trial["status"] == "LEGAL_KEY" or trial["status"] not in KEYLESS:
            break
    assert spent <= plan["cpu_seconds"]
    terminal = next(reversed(legs.values()))
    status = terminal["status"]
    if status in KEYLESS and len(legs) < len(plan["order"]):
        status = "TIME_CAP" if spent + plan["kernel_margin_seconds"] >= plan["cpu_seconds"] else "INCOMPLETE"
    if status == "RESTRICTED_UNSAT" and any(leg["status"] == "TIME_CAP" for leg in legs.values()):
        status = "TIME_CAP"
    return dict(status=status, cpu_seconds=spent, legs=legs, output=terminal["output"])


def case_ranks(tag, original, reranked, key, selector):
    from ft1578_runtime import verify

    menus = read(original)["rankings"]
    if reranked:
        verify(reranked)
        positions = read(ROOT / reranked["path"])["evidence"]
    else:
        positions = [None] * len(menus)
    archived_ranks = {d["row"]: d["sound_native_rank"] for d in read(OLD / "CAUSE_AUDIT.json")["cases"][tag]["rows"]}
    ranks = []
    for letter, (menu, row) in enumerate(zip(menus, key["T"], strict=True)):
        old = menu.index(row) + 1 if row in menu else None
        ranks.append(dict(row=letter, proposal_menu=old,
                          evidence_menu=(positions[letter]["old_ranks"].index(old) + 1 if old and positions[letter] else old)
                          if reranked else None,
                          native_rank=archived_ranks.get(letter, old),
                          symbolic_in=[name for name, count in zip(ARMS, (1, 2, 2), strict=True)
                                       if letter in selector[:count]]))
    return ranks


def develop(plan_path):
    started = begin("STAGE1")
    plan = read(plan_path)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert read(OUT / "EVIDENCE_CHECKS.json")["status"] == "PASS"
    cases = archived()
    trials = {}
    for tag in plan["cases"]:
        entry, pick = cases[tag]
        trial = portfolio("development-" + tag, entry, pick, plan)
        trials[tag] = trial
        if tag in sound.CONTROLS and trial["status"] == "LEGAL_KEY":
            break
    decisions = checkpoint("DEVELOPMENT_DECISIONS", status="SEALED_BEFORE_GRADING",
                           plan=pin(plan_path), cases={tag: {k: v[k] for k in ("status", "output", "cpu_seconds")}
                                                       for tag, v in trials.items()})
    plants, shuffles = 0, 0
    per_leg = dict.fromkeys(ARMS, 0)
    for tag, trial in trials.items():
        entry, pick = cases[tag]
        control = tag in sound.CONTROLS
        truth = None
        if not control:
            truth, _ = archive.get_truth(tag)
            ranked = trial["legs"].get("evidence", {}).get("rankings")
            trial["planted_ranks"] = case_ranks(tag, entry["proposal"], ranked, truth, read(pick)["order"])
        for name, leg in trial["legs"].items():
            leg["grade"] = sound.grade(entry, leg, "sound", truth=truth, control=control)
            per_leg[name] += leg["grade"].get("qualifies", 0)
        trial["grade"] = sound.grade(entry, trial, "sound", truth=truth, control=control)
        plants += trial["grade"].get("qualifies", 0)
        shuffles += trial["grade"].get("keyless", 0)
    status = ("FALSE_READ" if any(t["grade"].get("has_key") for t in trials.values())
              else "PASS" if plants >= RULE["development_plants"] and shuffles == RULE["development_shuffles"]
              else "DID_NOT_PASS")
    checkpoint("STAGE1", status=status, qualified=plants, shuffles_keyless=shuffles, per_leg=per_leg,
               cases=trials, decisions=pin(OUT / "DEVELOPMENT_DECISIONS.json"),
               decisions_sealed_at=decisions["utc"], plan=pin(plan_path), cpu_seconds=meter() - started)


def main(action, *args):
    if action == "plan":
        return development_plan()
    if action == "controls":
        return controls()
    if action == "develop":
        return develop(Path(args[0]) if args else OUT / "DEVELOPMENT_PLAN.json")
    from ps1792_opened import main as opened

    return opened(action, *args)
