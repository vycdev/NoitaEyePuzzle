"""Frozen step 1910 synthetic deck schedule, shuffle preparation, and evaluation."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
from time import process_time
from unittest.mock import patch

import wr1910_run as run
from ft1578_runtime import ROOT, environment, pin, read, verify, write
from se1731_panel import confirm_pushed
from wr1784_rule import bans, row_legal

VERSION = "wr1910-v1 / jm1896 / CaDiCaL195"
CONTROL_ORDER = ("FA-480", "FB-480", "shuffle-480", "shuffle-600")
EXTEND_AFTER = {"PROVED_KEYLESS", "WRONG_TEXT"}
TAG_EN = "EN1-600"
SELF = Path(__file__).resolve()
OLD_CP = ROOT / "results/copypilot_1876_20261126"
ARMS = {"W2": 2, "W4": 4, "W8": 8}


def arm_input(tag, packet, mask, domains):
    """Rank originally supplied observations, preserving the 1894 release flags."""
    from am1894_run import weak_rows

    pairs = defaultdict(set)
    uses = Counter()
    for crib, cipher, codes in zip(packet["crib"], packet["ciphertext"], mask, strict=True):
        for i, (x, glyph, code) in enumerate(zip(crib, cipher, codes, strict=True)):
            if code != 1:
                continue
            assert x is not None
            uses[x] += 1
            if i + 1 < len(crib) and codes[i + 1] == 1 and glyph != cipher[i + 1]:
                pairs[x].add((glyph, cipher[i + 1]))
    ordinary = weak_rows(packet, mask)
    positions = ordinary["adjacent_uses"]
    distinct = [len(pairs[x]) for x in range(packet["a"])]
    supplied = [uses[x] for x in range(packet["a"])]
    ranking = sorted(range(packet["a"]), key=lambda x: (distinct[x], supplied[x], x))
    old_ranking = sorted(range(packet["a"]), key=lambda x: (positions[x], supplied[x], x))
    path = run.local(tag, "widen")
    write(path, dict(ranking=ranking, domains=domains))
    return dict(input=pin(path), ranking=ranking, supplied_uses=supplied,
                distinct_unequal_glyph_pairs=distinct, positional_1894_counts=positions,
                same_bottom_eight_as_positional=ranking[:8] == old_ranking[:8],
                flagged=ordinary["flagged"], widened={k: ranking[:width] for k, width in ARMS.items()})


def known_arm(tag):
    data = read(run.local(tag, "packet")), read(run.local(tag, "mask"))["mask"], read(run.local(tag, "A"))
    return arm_input(tag, *data)


def freeze():
    from pysat import __version__
    from wr1784_runtime import STARTS, push
    from wr1910_solver import CONFLICT_BATCH, EXTENSION, PREFIX_SWEEPS, TIERS
    from wr1910_toys import SEED, checks

    run.begin("STAGE1")
    assert read(run.receipt("STAGE0"))["status"] == "PASS"
    toys = checks()
    run.checkpoint("TOYS", status="PASS", seed=SEED, **toys)
    ranking = {tag: known_arm(tag) for tag in run.DECKS}
    intake = read(run.receipt("INPUTS"))
    assert all(ranking[tag]["flagged"] == intake["decks"][tag]["archive_weak_rows"] for tag in run.DECKS)
    code = [run.ROOT / "scripts" / f for f in (
        "wr1910_solver.py", "wr1910_run.py", "wr1910_toys.py", "jm1896_solver.py", "jm1896_run.py",
        "jm1896_toys.py", "am1894_run.py", "fl1887_run.py", "fl1887_intake.py", "cp1876_pilot.py",
        "ctw1873_practice.py", "cr1413_prepare.py", "wr1784_rule.py", "wr1784_worker.py",
        "wr1784_run.py", "wr1784_runtime.py", "rc1879_moves.py", "lw1780_layout.py", "ft1578_runtime.py")]
    code.append(SELF)
    inherited = run.archived("FREEZE")["code"]
    for spec in inherited:
        verify(spec)
    addition = run.checkpoint(
        "FREEZE", status="FROZEN_BEFORE_FIRST_FULL_SIZE_NATIVE_SOLVE",
        scope="Opened synthetic practice decks, 83 cards, 27 supplied sites, W4. Zero owner-gate credit.",
        inputs=pin(run.receipt("INPUTS")), code=[pin(p) for p in code], inherited_code=inherited,
        solver=dict(version=VERSION, pysat=__version__, prefix_sweeps=PREFIX_SWEEPS,
                    tier_cpu=TIERS, extension=EXTENSION, conflicts_per_batch=CONFLICT_BATCH),
        rule="Rank by distinct ordered unequal-glyph pairs with both cells mask 1, then mask-1 uses, "
             "then row index. Apply bottom k to all rows. Preserve the original 1894 positional "
             "adjacent-use flags for every non-widened row. Keep proposer order as in arm A.",
        native="A shared identity, transposition, 3-cycle, or four-card derangement on sorted support "
               "slots, with no list of moves on deck positions. Letter zero and supplied move pins "
               "remain fixed. Zero supplied uses does not imply zero latent uses. Rows are constrained "
               "by all nine messages. Any unconstrained cards may take a legal assignment; full "
               "replay certifies equivalent keys.",
        ranking=ranking, singleton="Fresh seeded 83-card packet with two native row pins; run after push.",
        cases=dict(pilot=TAG_EN, controls=CONTROL_ORDER, optional=["EN0-600", "FA-360"]),
        arms=ARMS, expansion="W2 before W4. EN1 and EN0 W4 only after W2 proves keyless or "
                             "returns wrong text. Finnish positives W2. Both shuffles get both "
                             "full arms. Optional only after EN1 reads and four shuffle arms "
                             "prove keyless, subject to remaining CPU and awake budgets.",
        budgets=dict(step_awake=run.AWAKE_LIMIT, workers_with_controller=2, step_cpu=run.STEP_CPU,
                     solver_cpu_per_arm=run.ARM_CPU, new_proposal_cpu=run.PROPOSER_CPU,
                     disk_floor_bytes=6 * 2**30, closeout_awake_reserve=run.RESERVE),
        shuffle=dict(recipe="Step 1896 within-message glyph reorder outside the effective crib and "
                            "protected window/flank cells. Preserve adjacent inequality, per-message "
                            "multisets and detector windows. Step 1887 seed namespace EN1, purpose "
                            "shuffle. Run new unchanged step 1791 starts even if the proposal "
                            "inputs match another deck.",
                     starts=STARTS, expected_matched_FA_changes=356),
        grade="A legal key must physically re-encrypt every message exactly and certify each "
              "difference by replay. At least 98 percent of planted letters must match. A legal "
              "wrong-text key is a miss; a cap is unresolved. Any legal shuffle key fails.",
        diagnostic="After all decisions seal, test planted and independent single-row "
                   "replay-equivalent moves in each declared domain with the other planted rows and "
                   "reset held. Also compose found substitutes and physically test a joint witness.",
        tests=pin(run.receipt("TOYS")))
    files = [run.receipt("FREEZE"), SELF, *(p for p in code if p.name.startswith("wr1910_")),
             run.WORK / ".gitignore", *(run.receipt(x) for x in ("START", "INPUTS", "STAGE0_START",
                                                                 "STAGE0", "STAGE1_START", "TOYS"))]
    revision = push("Freeze the W4 native row widening trial for step 1910", list(dict.fromkeys(files)))
    assert confirm_pushed(run.receipt("FREEZE")) == revision
    return run.checkpoint("FREEZE_PUSHED", status="PUSHED", revision=revision,
                          frozen_awake_seconds=addition["awake_seconds"])


def proposer(tag, submitted, packet, mask):
    """Regenerate all 19 starts with the unchanged 1791 worker and 1876 evidence."""
    import am1894_run as prior
    import jm1896_run as old

    prior.WORK, prior.OUT, prior.SCRIPT = run.WORK, run.OUT, SELF
    prior.remaining, prior.RESERVE, prior.PROPOSAL = run.remaining, run.RESERVE, run.PROPOSER_CPU
    prior.configure()
    collect = prior.runner.collect_parallel

    def serial(tags, launch, accept):
        return collect(tags, launch, accept, workers=1)

    label = f"wr1910_{tag}"
    with patch.object(prior.runner, "collect_parallel", serial), patch.object(old, "WORK", run.WORK):
        entry = prior.prepare(label, submitted)
        menu = prior.paired.proposals({label: entry}, label)[label]
        if menu["status"] != "COMPLETE":
            return menu, None, entry
        assert len(menu["rows"]) == 19
        assembled = old.domains(label, packet, mask, menu)
    a = read(verify_path(assembled["arms"]["A"]["input"]))
    b = verify_path(assembled["arms"]["B"]["input"])
    verify(assembled["arms"]["B"]["input"])
    return menu, arm_input(tag, packet, mask, a), entry | dict(all_row_union=pin(b), original_arm=assembled["arms"]["A"]["input"])


def make_en_shuffle():
    import cp1876_pilot as ties
    import ctw1873_practice as geometry
    import fl1887_intake as ladder

    source = read(run.local(TAG_EN, "packet"))
    mask = read(run.local(TAG_EN, "mask"))["mask"]
    windows = read(run.local("EN1", "windows"))
    detector = run.WORK / "assets/ex1890_detect.dylib"
    with patch.object(geometry, "DETECTOR", detector), patch(
            "cr1413_prepare.matched_null", ladder.shuffle_with_fixed_messages):
        packet, audit = ties.shuffle(source, windows, ladder.seed("EN1", "shuffle"))
    assert all(a == b for m, (left, right) in enumerate(zip(source["ciphertext"], packet["ciphertext"], strict=True))
               for i, (a, b) in enumerate(zip(left, right, strict=True)) if mask[m][i])
    assert all(packet[k] == source[k] for k in source if k != "ciphertext")
    assert audit["changed"] > 0
    path = run.local("shuffle-600", "packet")
    write(path, packet)
    return packet, mask, audit, pin(path)


def verify_path(spec):
    return ROOT / verify(spec)["path"]


def result_status(raw, cert, shuffle):
    if raw["status"] == "LEGAL_KEY":
        assert cert is not None
        if shuffle:
            return "SHUFFLE_KEY"
        return "READ" if cert["read"] else "WRONG_TEXT"
    assert raw["status"] in ("CAPPED", "PROVED_KEYLESS")
    return raw["status"]


def run_arm(tag, arm, ranked, used_before, admission_limit=None):
    run.begin(f"{tag}_{arm}", arm=arm, widened=ranked["widened"][arm],
              packet=pin(run.local(tag, "packet")), puzzle_input=ranked["input"])
    total_remaining = run.STEP_CPU - used_before - run.cpu()
    ceiling = total_remaining if admission_limit is None else min(total_remaining, admission_limit)
    nominal_fits = ceiling >= run.ARM_CPU and run.remaining() > run.ARM_CPU + run.RESERVE
    if not nominal_fits:
        return run.checkpoint(f"{tag}_{arm}", status="SKIPPED_BUDGET", cpu_seconds=0.0,
                              remaining_step_cpu_seconds=ceiling, required=run.ARM_CPU,
                              reason="Full arm allowance does not fit the step cap and closeout reserve")
    output, timing = run.run_child(tag, arm, "wr1910_solver.py",
                                   (run.local(tag, "packet"), verify_path(ranked["input"]), ARMS[arm]),
                                   run.ARM_CPU)
    assert timing["cpu_seconds"] <= run.ARM_CPU + 1, timing
    key = output.pop("key", None)
    witness = cert = None
    if key is not None:
        from lw1780_layout import physical

        packet = read(run.local(tag, "packet"))
        rows = read(verify_path(ranked["input"]))["domains"]
        widened = set(ranked["widened"][arm])
        assert all(r in rows[x] for x, r in enumerate(key["T"]) if x not in widened)
        physical(packet, key, frozen_law=False)
        path = run.local(f"{tag}-{arm}", "witness")
        write(path, key)
        witness = pin(path)
        truth = None if tag.startswith("shuffle") else read(run.local(run.TAGS.get(tag, "EN0"), "truth"))
        cert = run.grade(packet, truth, key)
    status = result_status(output, cert, tag.startswith("shuffle"))
    sat_cpu = output.get("sat_cpu_seconds", 0)
    rate = output.get("conflicts", 0) / sat_cpu if sat_cpu else None
    projection = None
    if status == "CAPPED":
        projection = dict(conflicts_per_sat_cpu_second=rate,
                          cpu_seconds_per_million_more_conflicts=1e6 / rate if rate else None,
                          projected_exhaustion_cpu_seconds=None,
                          reason="The solver exposes conflict throughput but no count of remaining work. "
                                 "Symbolic move counts are upper bounds, and conflicts are not moves.")
    progress_log = run.WORK / "logs" / f"wr1910_{tag}.{arm}.log"
    return run.checkpoint(f"{tag}_{arm}", status=status, grade=cert, witness=witness,
                          cpu_seconds=timing["cpu_seconds"], timing=timing, search=output,
                          throughput_projection=projection, progress_log=pin(progress_log))


def membership(tag, arm, ranked):
    from lw1780_layout import physical
    from rc1879_moves import equivalent_row

    packet = read(run.local(tag, "packet"))
    truth = read(run.local(run.TAGS.get(tag, "EN0"), "truth"))
    widened = ranked["widened"].get(arm, [])
    domains = read(verify_path(ranked["input"]))["domains"]
    known = bans(packet["crib"], packet["ciphertext"], packet["a"])
    confirmed, joint = [], truth["T"].copy()
    for x, rows in enumerate(domains):
        kind = "widened" if x in widened else "union" if x in ranked["flagged"] else "held"
        planted = truth["T"][x]
        actual = planted in rows
        if x in widened:
            assert row_legal(planted, x, packet["sites"], packet["n"], known[x])
            resolved = "planted_move_native"
        elif actual:
            resolved = "planted_move_in_menu"
        else:
            replacement = next((r for r in rows if equivalent_row(packet, truth, x, r, known[x])), None)
            resolved = "individually_equivalent_move_in_menu" if replacement is not None else "absent"
            if replacement is not None:
                joint[x] = replacement
        confirmed.append(dict(row=x, domain=kind, post_decision_truth=resolved))
    missing = [row["row"] for row in confirmed if row["post_decision_truth"] == "absent"]
    joint_replay = None
    if not missing:
        try:
            joint_replay = physical(packet, truth | {"T": joint}, frozen_law=False)
        except AssertionError:
            pass
    return dict(rows=confirmed, missing_independent_replay_moves=missing,
                joint_exact_text_witness=joint_replay,
                scope="Relative to planted reset and schedule. Single-row absence does not rule out "
                      "compensating rows, a different reset, or an equivalent near text.")


def optional(used_before, rankings):
    from cp1876_pilot import book_body, cuts
    import cp1876_pilot as ties
    import ctw1873_practice as geometry
    import lw1780_data
    from el1774_model import Practice
    from lw1780_layout import physical
    from nj1775_model import bank

    outcomes = {}
    quotas = ("EN0-600", "FA-360")
    prior_cpu = 0
    for tag in quotas:
        reserve = run.ARM_CPU + 90
        if run.STEP_CPU - used_before - run.cpu() < reserve or run.remaining() < reserve + run.RESERVE:
            outcomes[tag] = {"status": "SKIPPED_BUDGET"}
            continue
        run.begin(tag + "_OPTIONAL_INTAKE")
        if tag == "FA-360":
            data = run.archived("FREEZE")["data"][tag]
            run.copy_input(data["packet"], run.local(tag, "packet"))
            run.copy_input(data["mask"], run.local(tag, "mask"))
            spec = run.archived(f"{tag}_MENUS")["domains"]["arms"]["A"]["input"]
            run.copy_input(spec, run.local(tag, "A"))
        else:
            packet_spec = read(OLD_CP / "cp1876_STAGE1_INPUTS.json")["inputs"]["en0-tied"]["packet"]
            run.copy_input(packet_spec, run.local(tag, "packet"))
            packet = read(run.local(tag, "packet"))
            prep = ties.PREVIOUS
            original = next(row for row in read(prep / "ctw1873_CLOSEOUT.json")["retained_files"]
                            if row["path"].endswith("/ctw1873_en0.untied.json"))
            ordinary = read(verify(original, run.LANE2 / original["path"])["path"])
            mask = [[1 if og is not None else 2 if x is not None else 0
                     for og, x in zip(old, crib, strict=True)]
                    for old, crib in zip(ordinary["crib"], packet["crib"], strict=True)]
            write(run.local(tag, "mask"), {"mask": mask})
            book = read(prep / "ctw1873_SOURCES.json")["books"]["en0"]
            source = book["raw"]
            verify(source, run.LANE2 / source["path"])
            with patch.object(ties, "checked", lambda spec: run.LANE2 / verify(spec, run.LANE2 / spec["path"])["path"]):
                model = Practice(read(geometry.FRAME)["framing"], {book["id"]: book_body(book)})
            with patch.object(lw1780_data, "bank", lambda _, seed: bank("floor", seed)):
                original_deck, answer, _ = lw1780_data.draw(
                    model, book, geometry.seed("en0", "deck"), cuts(ordinary["crib"]))
            assert original_deck == ordinary
            write(run.local("EN0", "truth"), answer)
            answer_pin = read(prep / "ctw1873_STAGE1.json")["cases"]["en0"]["files"]["key"]
            verify(answer_pin, run.local("EN0", "truth"))
            stored = read(OLD_CP / "cp1876_STAGE1_PROPOSALS.json")
            state_path = stored["proposal_state"]
            state = read(verify(state_path, run.LANE2 / state_path["path"])["path"])["cp1876_en0-tied"]
            starts = []
            for row in state.values():
                p = run.WORK / "inputs" / f"wr1910_en0_{row['index']:02}.proposal.json"
                starts.append(row | {"proposal": run.copy_input(row["proposal"], p)})
            assert len(starts) == 19
            import jm1896_run as old
            import wr1784_run
            menu = dict(rows=starts, selection=wr1784_run.choose(starts))
            with patch.object(old, "WORK", run.WORK):
                assembled = old.domains("wr1910_EN0-600", packet, mask, menu)
            run.local(tag, "A").write_bytes(verify_path(assembled["arms"]["A"]["input"]).read_bytes())
        rankings[tag] = known_arm(tag)
        packet = read(run.local(tag, "packet"))
        truth = read(run.local(run.TAGS.get(tag, "EN0"), "truth"))
        run.checkpoint(tag + "_OPTIONAL_INTAKE", status="PASS", ranking=rankings[tag],
                       replay=physical(packet, truth, frozen_law=False))
        arms = ("W8",) if tag == "FA-360" else ("W2", "W4")
        for arm in arms:
            outcomes[f"{tag}_{arm}"] = run_arm(tag, arm, rankings[tag], used_before)
            if arm == "W2" and outcomes[f"{tag}_{arm}"]["status"] not in EXTEND_AFTER:
                break
    return outcomes


def trials():
    from wr1910_toys import singleton

    frozen = read(run.receipt("FREEZE"))
    assert confirm_pushed(run.receipt("FREEZE")) == read(run.receipt("FREEZE_PUSHED"))["revision"]
    for spec in [*frozen["code"], *frozen["inherited_code"]]:
        verify(spec)
    used_before = sum(read(run.receipt(stage))["invocation_cpu_seconds"]
                      for stage in ("STAGE0", "FREEZE_PUSHED"))
    run.checkpoint("STAGE1", status="PASS", singleton=singleton(),
                   freeze_revision=confirm_pushed(run.receipt("FREEZE")))

    run.begin("STAGE2")
    rankings = frozen["ranking"]
    pilot = {"W2": run_arm(TAG_EN, "W2", rankings[TAG_EN], used_before)}
    if pilot["W2"]["status"] in EXTEND_AFTER:
        pilot["W4"] = run_arm(TAG_EN, "W4", rankings[TAG_EN], used_before)
    run.checkpoint("STAGE2", status="COMPLETE", decisions={k: v["status"] for k, v in pilot.items()},
                   w4_admitted="W4" in pilot)

    run.begin("STAGE3")
    controls = {}
    for tag in CONTROL_ORDER:
        arms = ("W2", "W4") if tag.startswith("shuffle") else ("W2",)
        if tag == "shuffle-600":
            run.begin("SHUFFLE_EN1_MENUS")
            packet, mask, audit, submitted = make_en_shuffle()
            if run.STEP_CPU - used_before - run.cpu() < run.PROPOSER_CPU + 20:
                run.checkpoint("SHUFFLE_EN1_MENUS", status="SKIPPED_BUDGET", starts_completed=0,
                               audit=audit, packet=submitted)
                controls[tag] = {arm: {"status": "MISSING_MENUS"} for arm in arms}
                continue
            menus, ranked, entry = proposer(tag, {"packet": submitted}, packet, mask)
            run.checkpoint("SHUFFLE_EN1_MENUS", status=menus["status"], audit=audit, packet=submitted,
                           starts_completed=len(menus["rows"]), proposals=menus, ranked=ranked, entry=entry)
            if ranked is None:
                controls[tag] = {arm: {"status": "MISSING_MENUS"} for arm in arms}
                continue
            rankings[tag] = ranked
        controls[tag] = {arm: run_arm(tag, arm, rankings[tag], used_before) for arm in arms}
    run.checkpoint("STAGE3", status="COMPLETE",
                   decisions={tag: {arm: x["status"] for arm, x in rows.items()} for tag, rows in controls.items()})

    run.begin("STAGE4")
    admitted = (any(x["status"] == "READ" for x in pilot.values()) and all(
        controls[tag][arm]["status"] == "PROVED_KEYLESS"
        for tag in ("shuffle-480", "shuffle-600") for arm in ("W2", "W4")))
    extra = optional(used_before, rankings) if admitted else {}
    run.checkpoint("DECISIONS", status="SEALED_BEFORE_ORACLE",
                   pilot={arm: row["status"] for arm, row in pilot.items()},
                   controls={tag: {arm: row["status"] for arm, row in arms.items()} for tag, arms in controls.items()},
                   optional=extra, optional_admitted=admitted)
    post = {TAG_EN: {arm: membership(TAG_EN, arm, rankings[TAG_EN]) for arm in ("A", *pilot)}}
    for tag in ("FA-480", "FB-480"):
        post[tag] = {arm: membership(tag, arm, rankings[tag]) for arm in ("A", *controls[tag])}
    for tag in ("EN0-600", "FA-360"):
        if tag in rankings:
            post[tag] = {arm: membership(tag, arm, rankings[tag]) for arm in ARMS if f"{tag}_{arm}" in extra}
    run.checkpoint("ORACLE", status="POST_DECISION", outcomes=post,
                   nulls="The shuffles have no planted key or answer.")
    run.checkpoint("STAGE4", status="COMPLETE", cumulative_cpu_seconds=used_before + run.cpu(),
                   optional_admitted=admitted, optional_results={k: x["status"] for k, x in extra.items()})


def main():
    environment(run.WORK / "tmp")
    if sys.argv[1] == "worker":
        import cp1876_pilot as ties

        ties.WORK = run.WORK
        return ties.worker(*sys.argv[2:])
    {"freeze": freeze, "trials": trials}[sys.argv[1]]()


if __name__ == "__main__":
    main()
