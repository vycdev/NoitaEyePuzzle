"""Schedule the opened bracket with the frozen per-case searches."""

from concurrent.futures import ThreadPoolExecutor
import json
import sys

import bk1726_runtime as rt
import ld1719_oracle as oracle
import ld1719_packets as packets
import ld1719_pipeline as pipeline
import ld1719_runtime as frozen
import ld1719_sources as sources
from fl1714_develop import cpu_seconds
from ld1719_run import classify, pair
from s4_1724_run import solve_plant, summarize

LABELS = ("en0", "fi0")
TIERS = ("TIME_CAP", "PROVED_KEYLESS", "EXHAUSTED")
RERANK = 60


def in_languages(job):
    # Two independent cases. The supervising threads sleep while each frozen
    # case runs at most one single-threaded worker.
    with ThreadPoolExecutor(max_workers=2) as pool:
        return dict(zip(LABELS, pool.map(job, LABELS), strict=True))


def measurements(selection, packet, truth):
    from ss1686_moves import prefix_hits

    proposal = rt.read(frozen.at(selection["proposal"]))
    used = sorted({x for text in truth["plaintext"] for x in text[:-1]})
    wrong = [x for x in used if truth["T"][x] != proposal["T"][x]]
    missing = [x for x in used if truth["T"][x] not in proposal["rankings"][x]]
    names = [i for i, (x, y) in enumerate(zip(truth["q"], proposal["q"], strict=True)) if x != y]
    covered = set()
    for row in selection["scores"]:
        start = rt.output(f"{selection['tag']}.start-{row['index']:02d}")
        if "prefix_hits" in row:
            ranking = rt.read(start)["rankings"]
            covered.update(x for x in used if truth["T"][x] in ranking[x])
    supplied = sum(x is not None for body in packet["crib"] for x in body)
    replayed = prefix_hits(packet, proposal)
    assert replayed == selection["prefix_hits"]
    return dict(supplied=supplied, proposal_hits=replayed, proposal_fraction=replayed / supplied,
                wrong_used_rows=wrong, wrong_reset_names=names, missing_planted_rows=missing,
                missing_from_all_completed_starts=sorted(set(used) - covered), used_rows=used,
                with_planted_rows=prefix_hits(packet, dict(q=proposal["q"], T=truth["T"])),
                with_planted_names=prefix_hits(packet, dict(q=truth["q"], T=proposal["T"])))


def opened_case(tag, entry, checks, truth, answer, caps, end):
    target = rt.OUT / f"{tag}.json"
    if target.exists():
        return rt.read(target)
    inputs = pair(entry)
    progress = rt.WORK / f"{tag}.progress.json"
    state = rt.read(progress) or {}
    blocked = None
    try:
        solve_plant(tag, inputs, state, lambda: rt.write(progress, state), pipeline, caps, RERANK, end)
    except TimeoutError as exc:
        blocked = str(exc)
        if state.get("selection", {}).get("handoff", {}).get("status") == "IMPROVED" and not state.get("v2"):
            blocked = f"{tag} needs {caps['primary_plant_cap']} s for the reranked engine before the stage deadline"
    packet = rt.read(inputs[0])
    grade = pipeline.grade(state, packet, truth, tag)
    first = state.get("original_selection", state.get("selection"))
    metrics = measurements(first | {"tag": tag}, packet, truth) if first else None
    decision = summarize(tag, state, packet) if "primary" in state else {}
    ready = grade["qualifying"]
    status = "READ" if ready else "TIME_LIMIT" if blocked else "NO_QUALIFYING_READ"
    row = dict(input=entry, generation=checks, answer=answer, case=state, grade=grade,
               metrics=metrics, status=status, blocker=blocked, route=decision.get("route"),
               cpu_seconds=cpu_seconds(state))
    rt.write(target, row)
    return row


def plant_input(full, truth, tag, rung, lang, end):
    packet, root = packets.pair(tag)
    if not packet.exists() or not root.exists():
        return packets.build_plant(full, truth, tag, rung, lang, end)
    from cl1466_engine import load_case
    from dt1568_prepare import audit_root
    from nj1606_common import mask, replay
    from nj1606_prepare import cuts_for
    from sp1665_search import prefix_case

    data = rt.read(packet)
    assert json.dumps(data, sort_keys=True) == json.dumps(mask(full, cuts_for(rung)), sort_keys=True), packet
    checks = audit_root(rt.read(root), prefix_case(load_case(packet)), truth)
    [timing] = rt.TMP.glob(f"export-ld1719_{tag}-*.timing.json")
    return dict(packet=rt.pin(packet), root=rt.pin(root), language=lang, supplied=rung), dict(
        replay=replay(data, truth, "L1249"), domains=checks, export_timing=rt.read(timing))


def opened(resume=False):
    rt.setup()
    # This frozen import registers a signal handler. Load it on the main
    # thread before the two case supervisors can enter fallback.
    import hf1715_rerank

    frozen.interruptible()
    assert rt.read(rt.OUT / "STAGE0.json")["status"] == "PASS"
    caps = rt.bind()
    if resume:
        end = rt.read(rt.OUT / "STAGE1_START.json")["deadline_awake"]
        previous = rt.read(rt.OUT / "STAGE1.json")
        resume_receipt = rt.read(rt.OUT / "STAGE1_RESUME.json") or {}
        rt.checkpoint("STAGE1_RESUME", status="RESUMED_SAVED_ALLOCATIONS", deadline_awake=end,
                      previous_error=resume_receipt.get("previous_error", []) + previous["blockers"])
    else:
        end = rt.begin(1, 8100)
    rungs, controls, diagnoses, passed = {}, {}, {}, []
    blockers = []
    lowest, break_rung = None, None

    def save(status):
        return rt.checkpoint("STAGE1", status=status, rungs=rungs, shuffles=controls,
                             oracle=diagnoses, break_rung=break_rung, lowest_joint_read=min(passed, default=None),
                             lowest_eligible=lowest, blockers=blockers, shuffle_counts=classify(controls),
                             source_commitment=(rt.pin(sources.source_receipt("opened"))
                                                if sources.source_receipt("opened").exists() else None),
                             cpu_seconds=cpu_seconds([list(controls.values()), list(diagnoses.values()),
                                                      [r for rows in rungs.values() for r in rows.values()]]))

    try:
        works = packets.choose_sources("opened", end)
        plants = {label: packets.generate("opened", label, works[label]) for label in LABELS}
        for rung in (720, 600, 480, 780):
            if rung == 780 and (break_rung != 720 or passed or
                                not all(row["status"] == "NO_QUALIFYING_READ"
                                        for row in rungs[720].values())):
                break
            if rung in (600, 480) and break_rung is not None:
                continue
            if end - rt.awake() < caps["proposal_cap"] + 485 + 10:
                blockers.append(f"Stage 1 awake limit bars another full proposal at {rung}")
                break
            if not (rt.OUT / f"RUNG{rung}_START.json").exists():
                rt.checkpoint(f"RUNG{rung}_START", status="RUNNING", supplied=rung)
            inputs = {}
            for label in LABELS:
                tag = packets.tag_for("opened", label, rung)
                full, truth, answer = plants[label]
                entry, checks = plant_input(full, truth, tag, rung, label[:2], end)
                inputs[label] = (tag, entry, checks, truth, answer)
            # Hold the two concurrent full shuffles and time for component checks.
            plant_end = end - (caps["shuffle_cap"] + 225) if passed or rung in (720, 780) else end - 225
            rows = in_languages(lambda label: opened_case(*inputs[label], caps, plant_end))
            rungs[rung] = rows
            misses = [label for label, row in rows.items() if not row["grade"]["qualifying"]]
            if not misses:
                passed.append(rung)
                save("RUNNING")
                if rung == 780:
                    break
                continue
            if any(rows[label]["status"] == "NO_QUALIFYING_READ" for label in misses):
                break_rung = rung if break_rung is None else break_rung
            for label in misses:
                if rows[label]["blocker"]:
                    blockers.append(rows[label]["blocker"])
            save("RUNNING")

            def diagnose(label):
                row = rows[label]
                if label not in misses or not row["case"].get("selection"):
                    return None
                tag, entry, _, _, answer = inputs[label]
                ceiling = end - (caps["shuffle_cap"] + 7 if passed else 0)
                # A diagnostic timeout cannot change a search decision.
                try:
                    return oracle.run(tag, pair(entry), frozen.at(answer), row["case"],
                                      min(rt.awake() + 425, ceiling))
                except TimeoutError as exc:
                    return dict(status="TIME_LIMIT", reason=str(exc))

            for label, result in in_languages(diagnose).items():
                if result is not None:
                    diagnoses[inputs[label][0]] = result
            save("RUNNING")
            if rung == 780 or rung != 720 or not all(row["status"] == "NO_QUALIFYING_READ" for row in rows.values()):
                break

        for rung in sorted(passed):
            if end - rt.awake() < caps["shuffle_cap"] + 7:
                blockers.append(f"Stage 1 awake limit bars the full matched shuffles at {rung}")
                break
            def control(label):
                tag = packets.tag_for("opened", label, rung)
                case = rungs[rung][label]["case"]
                original = case.get("original_selection", case["selection"])
                truth = plants[label][1]
                entry = packets.build_shuffle(tag, rung, label[:2], truth["draw"]["seeds"]["shuffle"])
                result = pipeline.solve_shuffle(tag, pair(entry), original, caps,
                                                pair(rungs[rung][label]["input"]), end)
                return result | dict(input=entry)
            results = in_languages(control)
            controls.update({row["tag"]: row for row in results.values()})
            if all(row["status"] in TIERS for row in results.values()):
                lowest = rung
                break
    except TimeoutError as exc:
        blockers.append(str(exc))
    except Exception as exc:
        blockers.append(repr(exc))
        save("ERROR")
        raise
    return save("COMPLETE" if not blockers else "AWAKE_LIMIT")


if __name__ == "__main__":
    opened(resume="resume" in sys.argv[1:])
