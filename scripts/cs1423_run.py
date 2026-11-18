"""Controlled exact solver checks and frozen CARDSCALE43 practice runs."""
import hashlib
import itertools
import math
import os
from pathlib import Path

from cs1423_build import compile_solver
from cs1423_packets import (CONTROL, ENGLISH, FINNISH, LENGTHS, NULL, PREFIX29, PREFIX43,
                            answer_path, build_null, case_path, convert, legal_row,
                            parse, render, sha_payload, verify, wrong_row)
from cs1423_runtime import (CLOSE_RESERVE, HARD, OUT, PRECHECK, ROOT, WORK, begin, checkpoint,
                            clock, event, load, pin, timed, verify_pin)

PILOT = 600
PANEL = 1800
AUX_CAP = 60
SUFFIXES = ("", ".observation.json", ".expansions.jsonl", ".letters.json", ".planted.json",
            ".first.json", ".certificates.jsonl", ".texts.jsonl", ".alltexts.jsonl")


def native_path(tag, suffix=""):
    return WORK / "runs" / f"{tag}.json{suffix}"


def json_lines(path):
    import json
    if path.exists():
        with path.open() as stream:
            for line in stream:
                yield json.loads(line)


def launch(tag, packet, seconds, *, deadline=HARD-CLOSE_RESERVE, flags=(),
           engine="fast43"):
    path = native_path(tag)
    assert not path.exists(), f"Preserve existing run {tag}"
    child = timed(tag, [WORK / engine, packet, path, *flags], seconds, deadline)
    files = [pin(p) for suffix in SUFFIXES if (p := native_path(tag, suffix)).exists()]
    checkpoint("SEAL_" + tag, input=pin(packet), child=child, outputs=files)
    return child


def toy():
    spec = next(s for s in load(ROOT / "results/engladder_1378_20261117/BULK_MANIFEST.json")["files"]
                if s["path"] == "generated/el1378/inputs/TOY.txt")
    checked = verify_pin(spec)
    packet, opts = parse(ROOT / spec["path"])
    n, a, readers = (packet[x] for x in ("n", "a", "readers"))
    assert (n, a) == (7, 3)
    deck_options = [q for q in itertools.permutations(range(n))
                    if all(s < 0 or s == v for s, v in zip(opts["q"], q, strict=True))]
    moves = []
    for x, partial in enumerate(opts["T"]):
        moves.append([list(row) for row in itertools.permutations(range(n))
                      if legal_row(list(row), x, readers, n)
                      and all(s < 0 or s == v for s, v in zip(partial, row, strict=True))])

    def decrypt(q, rows):
        text = []
        for ct, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
            deck = q
            for card, fixed in zip(ct, crib, strict=True):
                place = deck.index(card)
                if place not in readers:
                    return None
                x = readers.index(place)
                if fixed is not None and fixed != x:
                    return None
                text.append(x)
                deck = tuple(deck[(v+1) % n] for v in rows[x])
        return bytes(text)

    texts = {text for q in deck_options for rows in itertools.product(*moves)
             if (text := decrypt(q, rows)) is not None}
    keys = len(deck_options) * math.prod(map(len, moves))
    assert keys == 102966 and len(texts) == 1
    runs = {}
    for tag, flags in (("toy_best", ("--retain-all",)), ("toy_dfs", ("--dfs", "--retain-all"))):
        source = render(tag, packet, seconds=AUX_CAP, seed=opts["seed"], q=opts["q"],
                        moves=opts["T"], beam=0, order=opts["order"],
                        prefix_graph=opts["prefix_graph"])
        child = launch(tag, source, AUX_CAP, deadline=PRECHECK, flags=flags)
        data = load(native_path(tag))
        found = {verify(row["witness"], packet)
                 for row in json_lines(native_path(tag, ".texts.jsonl"))}
        assert child["returncode"] == 0 and data["status"] == "ALL" and found == texts
        runs[tag] = dict(certificates=data["certified_completions"], distinct_texts=len(found),
                         nodes=data["nodes"], input=pin(source))
    return dict(source=checked, brute_force_keys=keys, text_sha256=sorted(map(sha_payload, texts)),
                solver=runs)


def controls():
    begin("STAGE0_CONTROLS", PRECHECK)
    records = convert()
    source29 = WORK / "fast29.cpp"
    observer_patch = ROOT / "scripts/cs1423_observe29.patch"
    child = timed("patch29_observer", ["patch", "-s", "-o", source29,
                  WORK / "fast1393.cpp", "-i", observer_patch], 10, PRECHECK)
    assert child["returncode"] == 0
    observed29 = compile_solver("fast29", source29)
    audit = compile_solver("capacity_audit", ROOT / "scripts/cs1423_audit.cpp")
    child = timed("capacity_audit", [WORK / "capacity_audit"], 15, PRECHECK)
    assert child["returncode"] == 0 and child["watchdog"] is None
    audit_result = load(WORK / "runs/capacity_audit.log")
    tiny = toy()
    checks = {}
    for case in (*ENGLISH, FINNISH):
        p, truth = load(case_path(case)), load(answer_path(case))
        original = verify(truth, p)
        checks[case] = {}
        for prefix, q in (("key", truth["q"]), ("rows", None)):
            tag = f"{prefix}_{case}"
            source = render(tag, p, seconds=AUX_CAP, seed=int(case), q=q, moves=truth["T"], beam=0)
            result = launch(tag, source, AUX_CAP, deadline=PRECHECK)
            summary = load(native_path(tag))
            got = load(native_path(tag, ".first.json"))
            assert result["returncode"] == 0 and summary["status"] == "ALL"
            assert summary["expanded"] == summary["distinct_texts"] == 1
            assert summary["branch_nodes"] == 0 and verify(got, p) == original
            checks[case][prefix] = dict(input=pin(source), certificate=pin(native_path(tag, ".first.json")),
                                        messages=9, correct=1027, branch_nodes=0,
                                        root_consistent=summary["root_consistent"])
    p, truth = load(case_path(ENGLISH[0])), load(answer_path(ENGLISH[0]))
    letter, moves = wrong_row(p, truth)
    source = render("wrong_row", p, seconds=AUX_CAP, seed=int(ENGLISH[0]), moves=moves, beam=0)
    child = launch("wrong_row", source, AUX_CAP, deadline=PRECHECK)
    wrong = load(native_path("wrong_row"))
    assert child["returncode"] == 0 and wrong["status"] == "UNSAT"
    assert wrong["distinct_texts"] == 0 and wrong["branch_nodes"] == 0
    checkpoint("STAGE0", status="PASS", conversions=records, controls=checks, tiny=tiny,
               observed_29=dict(binary=observed29, source=pin(source29), patch=pin(observer_patch)),
               capacity_audit=dict(binary=audit, **audit_result),
               wrong_row=dict(letter=letter, status=wrong["status"], supplied_names=0,
                              input=pin(source), branch_nodes=0),
               original_pin=pin(OUT / "BUILD_1393.json"), resized_pin=pin(OUT / "RESIZE.json"))


def freeze():
    begin("STAGE1_FREEZE")
    stage0 = load(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS" and stage0["awake_seconds"] < PRECHECK
    papers = [ROOT / p for p in (
        "results/selectfi_1419_20261118/PROTOCOL.json",
        "results/select38_1403_20261118/SELECTION_FREEZE.json",
        "results/guard38_1404_20261118/GUARD_THRESHOLDS.json",
        "results/guard38_1404_20261118/GUARD_DESIGNS.json",
        "results/guard38_1404_20261118/SELECTION.json",
        "results/nodecost2_1393_20261117/GRADE_decode_fi1_1200.json",
        "scripts/sf1419_common.py", "scripts/lb1394_common.py",
        "scripts/gd1404_guard.py", "scripts/bp1400_run.py",
    )]
    assert not (OUT / "PROTOCOL.json").exists()
    checkpoint("PROTOCOL", status="FROZEN", step=1423, model="L1249",
               framing=dict(lengths=LENGTHS, initial_deck="unknown names, reset per message",
                            rows="identity for letter zero, other legal rows unknown",
                            readers="supplied standard bank, floor(n*letter/27)",
                            en_fi_43_prefixes=PREFIX43, en_fi_43_known=766,
                            fi_29_prefixes=PREFIX29, fi_29_known=449),
               provenance="Revealed synthetic practice inputs. Three historical EN search seeds share "
                          "one plant; FI is the second 43-card plant. No fresh gate credit.",
               decoder=dict(binary=load(OUT / "RESIZE.json")["binary"],
                            control_binary=stage0["observed_29"]["binary"], beam_width=20000,
                            branch_order="frequent", restarts=0, score="pinned 1393 S and LM",
                            timing="one native child at a time, 8 seconds reap grace",
                            seed="historical 1315 seed labels; flag-off best-first never draws RNG",
                            observer="true key feeds only root move counts and max visited/queued compatible depth",
                            watchdog_rss_bytes=4*(1 << 30), solver_disk_floor_bytes=6*(1 << 30)),
               pilot=dict(budget_seconds=PILOT, order=[CONTROL, ENGLISH[0]],
                          control="1389 Finnish fi1, 449/1027 at 29 cards. Step 1393 certified "
                                  "the exact text at 406.93s in its 1200s run.",
                          continue_if="43-card R2 certifies >=1007/1027, or max expanded planted "
                                      "depth at 43 cards is at least half the observed 29-card depth "
                                      "and both depths are available"),
               panel=dict(plant_budget_seconds=PANEL, null_budget_seconds=PILOT,
                          order=[*ENGLISH[:2], NULL, ENGLISH[2], FINNISH],
                          drop_order=[FINNISH, ENGLISH[2]],
                          close_reserve_seconds=CLOSE_RESERVE,
                          null=dict(template=ENGLISH[0], seed=1423099,
                                    rule="Shuffle pooled 261 hidden symbols with Python Random, "
                                         "preserve prefix, redistribute by original lengths, take "
                                         "first draw without adjacent equalities including the seam",
                                    maximum_draws=100000)),
               grading=dict(primary="Frozen 1419 R2, descending five-gram, encounter order on ties, "
                                    "top 20 consensus and <=2% spread with four-gram floor -2.46.",
                            report_only="Frozen 1419 C1: R2 or guarded R0 using frozen language floors.",
                            correct_required=1007,
                            equivalence="Independent legal all-nine re-encryption for the selected "
                                        "key and the planted key; report disagreement positions.",
                            first="First distinct certificate, independently replayed.",
                            pass_rule="3 of 4 plant runs at >=1007 under R2 and null abstention "
                                      "under both rules. Count distinct plant inputs separately."),
               stage0=pin(OUT / "STAGE0.json"), selection_replay=pin(OUT / "SELECTION_REPLAY.json"),
               inherited=[pin(p) for p in papers],
               code=[pin(p) for p in sorted((ROOT / "scripts").glob("cs1423_*"))
                     if p.suffix in (".py", ".h", ".patch", ".cpp")])


def use_rules():
    # The historical rules are reused verbatim. Redirect their read-only model
    # lookup to the verified copies, and cancel their task-local temp defaults.
    env = {key: os.environ.get(key) for key in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME")}
    import sf1419_common as rules
    for key, value in env.items():
        os.environ[key] = value
    rules.ASSETS = WORK / "assets"
    return rules


def grade(tag, p, truth):
    n = load(native_path(tag))
    metadata = list(json_lines(native_path(tag, ".certificates.jsonl")))
    retained = list(json_lines(native_path(tag, ".texts.jsonl")))
    count = n["distinct_texts"]
    assert len(retained) == min(1000, count) and len(metadata) == count
    assert [r["rank"] for r in metadata] == list(range(1, count+1))
    assert len({r["text_sha256"] for r in metadata}) == count
    ranked = sorted(metadata, key=lambda r: -r["S"])
    assert [r["rank"] for r in retained] == [r["rank"] for r in ranked[:1000]]
    original = verify(truth, p) if truth is not None else None

    def summary(witness, entry):
        verified = verify(witness, p)
        assert sha_payload(verified) == entry["text_sha256"]
        differences = (None if original is None else
                       [i for i, (a, b) in enumerate(zip(verified, original, strict=True)) if a != b])
        correct = None if differences is None else len(original)-len(differences)
        return dict(status="return", discovery_rank=entry["rank"], text_sha256=entry["text_sha256"],
                    score4=entry["old4"], score5=entry["S"], correct=correct,
                    equivalent_differences=differences, legal_reencrypted_messages=9,
                    passes=correct is not None and correct >= 1007)

    decision = dict.fromkeys(("R2", "C1"))
    first = None
    diagnose = None
    retained_correct = []
    if metadata:
        rules = use_rules()
        candidates = list(rules.with_meta(metadata, {r["rank"]: r for r in retained}))
        for record in retained:
            verified = verify(record["witness"], p)
            assert sha_payload(verified) == metadata[record["rank"]-1]["text_sha256"]
            if original is not None:
                retained_correct.append(sum(a == b for a, b in zip(verified, original, strict=True)))
        texts = rules.np.array([list(rules.flat(r["witness"])) for r in retained], dtype=rules.np.uint8)
        scoring = dict(p, S_path=WORK / "assets" / f"S_{p['language']}.bin",
                       lm_path=WORK / "assets" / f"lm_{p['language']}.bin")
        for order, key in ((4, "old4"), (5, "S")):
            recomputed = rules.bp_score(texts, scoring, order)
            assert all(math.isclose(float(value), row[key], rel_tol=0, abs_tol=1e-10)
                       for value, row in zip(recomputed, ranked[:1000], strict=True))
        choices, diagnose = rules.decide(candidates, p, first=False)
        for rule in decision:
            c = choices[rule]
            if c is not None:
                assert c != rules.UNAVAILABLE
                decision[rule] = summary(c.witness, metadata[c.rank-1])
        first = summary(load(native_path(tag, ".first.json")), metadata[0])
    else:
        assert not native_path(tag, ".first.json").exists()
    for rule, value in decision.items():
        if value is None:
            decision[rule] = dict(status="abstain", correct=None, passes=False)
    return dict(first=first, selected=decision, consensus=diagnose,
                best_retained_correct=max(retained_correct, default=None),
                retained_at_98=sum(correct >= 1007 for correct in retained_correct),
                readable_floor_certificates=sum(row["old4"] >= -2.46 for row in metadata))


def solve_case(tag, case, seconds):
    p = load(case_path(case))
    truth = None if case == NULL else load(answer_path(case))
    tracker = "-" if truth is None else WORK / "answers" / f"{case}.truth"
    if case == CONTROL:
        seed = load(OUT / "STAGE0.json")["conversions"][case]["original_search_seed"]
    else:
        seed = 1423099 if case == NULL else int(case)
    packet = render(tag, p, seconds=seconds, seed=seed, tracker=tracker)
    child = launch(tag, packet, seconds, engine="fast29" if case == CONTROL else "fast43")
    if child["watchdog"]:
        return checkpoint("RUN_" + tag, case=case, seconds=seconds, child=child,
                          status="WATCHDOG", graded=False)
    native = load(native_path(tag))
    assert native["status"] in {"CAPPED", "ALL", "BEAM_EXHAUSTED", "UNSAT"}
    planted = load(native_path(tag, ".planted.json")) if truth is not None else None
    letters = (load(native_path(tag, ".letters.json")) if
               native_path(tag, ".letters.json").is_file() else [])
    if truth is not None and native["root_complete"]:
        assert len(letters) == 27
    grades = grade(tag, p, truth)
    return checkpoint("RUN_" + tag, case=case, seconds=seconds, source=pin(case_path(case)),
                      status=native["status"], elapsed_seconds=native["elapsed_seconds"],
                      nodes=native["nodes"], nodes_per_second=native["nodes"]/native["elapsed_seconds"],
                      maximum_depth=native["maximum_depth"], planted=planted,
                      move_domains=letters, root_seconds=native["root_seconds"],
                      root_complete=native["root_complete"], beam_pruned=native["beam_pruned"],
                      frontier_peak=native["frontier_peak"], peak_rss_bytes=child["peak_rss_bytes"],
                      native_peak_rss_bytes=native["peak_rss_bytes"], graded=True,
                      certificates=native["certified_completions"],
                      distinct_certificates=native["distinct_texts"],
                      first_certificate_seconds=native["first_certificate_seconds"],
                      child=child, **grades)


def verify_frozen():
    from subprocess import check_output
    path = OUT / "PROTOCOL.json"
    rel = str(path.relative_to(ROOT))
    protocol = load(path)
    assert check_output(["git", "show", f"origin/main:{rel}"], cwd=ROOT) == path.read_bytes()
    for spec in (protocol["stage0"], protocol["selection_replay"], protocol["decoder"]["binary"],
                 protocol["decoder"]["control_binary"], *protocol["code"],
                 *protocol["inherited"]):
        verify_pin(spec)
    return protocol


def pilot():
    begin("STAGE1_PILOT")
    frozen = verify_frozen()
    assert frozen["pilot"]["budget_seconds"] == PILOT and frozen["pilot"]["order"] == [CONTROL, ENGLISH[0]]
    control = solve_case("pilot29", CONTROL, PILOT)
    plant = solve_case("pilot43", ENGLISH[0], PILOT)
    d29 = (control.get("planted") or {}).get("expanded_depth", -1)
    d43 = (plant.get("planted") or {}).get("expanded_depth", -1)
    certified = plant.get("selected", {}).get("R2", {}).get("passes", False)
    depth_rule = d29 >= 0 and d43 >= 0 and 2*d43 >= d29
    checkpoint("STAGE1", continue_to_panel=certified or depth_rule, certified=certified,
               depth_rule=depth_rule, expanded_planted_depth_29=d29, expanded_planted_depth_43=d43,
               control=pin(OUT / "RUN_pilot29.json"), plant=pin(OUT / "RUN_pilot43.json"))


def panel():
    begin("STAGE2")
    protocol = verify_frozen()
    pilot_receipt = load(OUT / "STAGE1.json")
    if not pilot_receipt["continue_to_panel"]:
        checkpoint("STAGE2", status="NOT_ADMITTED", reason="Frozen pilot continue rule failed",
                   ran={}, dropped=[])
        return
    null = build_null()
    specs = protocol["panel"]
    assert specs["plant_budget_seconds"] == PANEL and specs["null_budget_seconds"] == PILOT
    remaining = list(specs["order"])
    dropped = []
    results = {}
    for case in specs["order"]:
        available = HARD-CLOSE_RESERVE-clock("panel_admission")["awake_seconds"]
        planned = sum((PILOT if name == NULL else PANEL)+8 for name in remaining)
        for drop in specs["drop_order"]:
            if planned <= available:
                break
            if drop in remaining:
                planned -= PANEL+8
                remaining.remove(drop)
                dropped.append(drop)
        if case not in remaining:
            continue
        seconds = PILOT if case == NULL else PANEL
        if seconds+8 > available:
            dropped.append(case)
            remaining.remove(case)
            continue
        tag = f"main_{case}"
        solve_case(tag, case, seconds)
        results[case] = pin(OUT / f"RUN_{tag}.json")
        remaining.remove(case)
    checkpoint("STAGE2", status="COMPLETE" if not dropped else "TIME_LIMIT",
               ran=results, dropped=dropped, null_input=null)


if __name__ == "__main__":
    import sys
    {"controls": controls, "freeze": freeze, "pilot": pilot, "panel": panel}[sys.argv[1]]()
