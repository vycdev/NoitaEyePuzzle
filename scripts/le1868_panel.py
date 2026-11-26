"""Checks, frozen pilot execution, and post-decision grading for step 1868."""

from hashlib import sha256
from itertools import permutations
import os
from pathlib import Path
from random import Random
from time import process_time

import numpy as np

from ft1578_runtime import ROOT, pin, read, verify, write
from le1868_run import (LANE1, OUT, PLANTS, READER, REGRESSIONS, SHUFFLES, TOTAL_CPU, VERSION, WORK,
                        begin, checkpoint, configure_reader, copied, git, remaining)
from le1868_infer import (AVOIDANCE, SETTINGS, SPEC, bigrams, bridges, fit, hard_weights, infer,
                          prefix_data, weighted_bridge_step)

TRAIN = "results/near_class_replication_20261025/SOURCES.json"
CONTROL = ROOT / "results/siteprop_1862_20261126"
CASE_DECISIONS = dict(zip((*PLANTS, *REGRESSIONS), (
    "w4low_1796_20261125/DECISION_opened-en0",
    "sealw4na2_1791_20261125/DECISION_floor-en0",
    "sealw4na720_1801_20261126/DECISION_pilot-en",
    "w4low_1796_20261125/DECISION_opened-fi0",
    "sealw4na720_1801_20261126/DECISION_pilot-fi",
), strict=True))
HIDE_SEED = 186820
READER_CAP = SETTINGS["reader_cpu"]


def record(name):
    return OUT / f"le1868_{name}.json"


def output(tag, suffix):
    return WORK / "solve" / f"le1868_{tag}.{suffix}"


def checked(spec):
    return ROOT / verify(spec)["path"]


def checked_read(spec):
    return read(checked(spec))


def model():
    from nj1775_run import parse_body

    prior = read(ROOT / TRAIN)["corpora"]
    sources, tables = {}, {}
    for lang, meta in prior.items():
        source = {k: meta[k] for k in ("path", "bytes", "sha256")}
        path = checked(source)
        _, body = parse_body(path.read_text(encoding="utf-8-sig"))
        assert set(body) <= set("abcdefghijklmnopqrstuvwxyz ")
        tables[lang] = bigrams(([0 if c == " " else ord(c) - 96 for c in body],), 27)
        sources[lang] = dict(book=meta["book"], raw=source, catalogue=meta["catalog"],
                             normalized_sha256=sha256(body.encode()).hexdigest(),
                             normalized_letters=len(body))
    target = WORK / "inputs" / "le1868_bigrams.json"
    write(target, {lang: table.tolist() for lang, table in tables.items()})
    return sources, pin(target), tables


def toy_check():
    from fm1577_common import encrypt

    n, a, sites = 5, 2, [0, 2]
    identity = list(range(n))
    plain = [[(i // 2 + i) % a for i in range(12)], [1, 1, 0, 1, 0, 0, 1, 0, 1]]
    withheld = [[None] * len(row) for row in plain]
    language = bigrams(([0, 1, 0, 1, 0, 0, 1],), a)
    positions = violations = offsite = 0
    all_rows = [p for p in permutations(range(n)) if sum(i != x for i, x in enumerate(p)) <= 4]
    for reset in permutations(range(n)):
        row = all_rows[positions // sum(map(len, plain)) % len(all_rows)]
        two = [identity, list(row)]
        packet = dict(n=n, a=a, sites=sites, crib=withheld,
                      ciphertext=encrypt(plain, list(reset), two, sites))
        observed, _ = infer(packet, reset, [(bytes(x),) for x in two], language)
        for weights, text in zip(observed, plain, strict=True):
            for weights_at_t, expected in zip(weights, text, strict=True):
                positions += 1
                violations += weights_at_t[expected] <= 0 or np.count_nonzero(weights_at_t) != 1
        # Mutate the initial emission to another card outside all reader sites.
        invalid = {**packet, "ciphertext": [line.copy() for line in packet["ciphertext"]]}
        invalid["ciphertext"][0][0] = reset[1]
        masked, _ = infer(invalid, reset, [(bytes(x),) for x in two], language)
        offsite += not np.any(masked[0][0])
    assert violations == 0 and positions >= 1000 and offsite == 120
    return dict(reset_permutations=120, candidate_move_rows=len(all_rows),
                positions=positions, violations=int(violations), offsite_zero=int(offsite))


def weight_check(packet):
    from ms1705_moves import bridge_layout, bridge_step

    n, a = packet["n"], packet["a"]
    prefix = prefix_data(packet)
    paths, groups = bridge_layout(prefix, packet["sites"], SPEC["bridge"])
    paths2, groups2, mass = bridges(packet, hard_weights(packet), SPEC["bridge"])
    assert len(paths) == len(paths2) and np.all(mass == 1.)
    assert all(all(np.array_equal(x, y) for x, y in zip(b, c, strict=True))
               for b, c in zip(paths, paths2, strict=True))
    probabilities = np.full((a, n, n), 1 / n)
    before, l0 = bridge_step(n, probabilities, paths, groups, AVOIDANCE)
    after, l1 = weighted_bridge_step(n, probabilities, paths2, groups2, AVOIDANCE, mass)
    fractional, lf = weighted_bridge_step(n, probabilities, paths2, groups2,
                                          AVOIDANCE, .25 * mass)
    assert np.array_equal(before, after) and l0 == l1
    assert np.array_equal(after * .25, fractional) and l1 == lf
    return dict(whole_text_paths=len(paths), unweighted_counts_identical=True,
                unweighted_loss_identical=True, quarter_mass_linear=True)


def full_control(tables):
    from ji1728_run import proposal_row
    from s83_1739_calibrate import check_work

    intake = checked_read(read(record("STAGE0"))["known_key"]["packet"])
    answer = checked_read(read(record("STAGE0"))["known_key"]["key"])
    rng = Random(HIDE_SEED)
    shapes = [(m, i) for m, line in enumerate(intake["crib"]) for i in range(len(line))]
    hidden = rng.sample(shapes, round(.20 * len(shapes)))
    packet = intake | {"crib": [line.copy() for line in intake["crib"]]}
    for m, i in hidden:
        packet["crib"][m][i] = None
    weights, repairs = infer(packet, answer["q"], [(bytes(row),) for row in answer["T"]],
                             tables["en"])
    correct = sum(weights[m][i].sum() > 0 and weights[m][i].argmax() == intake["crib"][m][i]
                  for m, i in hidden)
    assert correct >= .98 * len(hidden) and not repairs

    memo = read(CONTROL / "STAGE1_PROPOSALS.json")
    starts = checked_read(memo["state"])["sp1862_pilot-en"]
    assert len(starts) == 19
    identical = []
    for index, row in starts.items():
        original = checked_read(row["proposal"])
        result, trace, _, _ = fit(intake, original, None, None, None, None)
        assert result == original and not trace
        identical.append(int(index))

    runner, runtime = configure_reader()
    archived = read(CONTROL / "STAGE1_INPUTS.json")["inputs"]["sp1862_pilot-en"]
    repeated = output("full-control", "start16.json")
    job = runtime.worker("le1868-full-control", "proposal", None, (
        checked(archived["prefix"]), checked(archived["domains"]), repeated, 16), cpu_ceiling=180)
    timing = runtime.wait(job)
    replay = proposal_row(checked(archived["prefix"]), repeated, 16, timing)
    replay["trace"] = pin(repeated.with_suffix(".trace.json"))
    check_work(replay, read(runtime.stock.frozen.SCHEDULE)["starts"])
    prior = checked_read(starts["16"]["proposal"])
    repeat, trace, _, _ = fit(intake, read(repeated), None, None, None, None)
    fields = ("q", "T", "rankings", "menu_counts", "prefix_hits")
    assert all(repeat[field] == prior[field] for field in fields) and not trace
    assert replay["hits"] == starts["16"]["hits"]
    return dict(hidden=len(hidden), named_correctly=int(correct), supplied_swap_count=repairs,
                seed=HIDE_SEED, priors_used=["en"], replay_starts=sorted(identical),
                reproduced_start=16, reproduced_fields=fields, reproduced_cpu=timing["cpu_seconds"],
                frozen_control=starts["16"]["proposal"], replayed_control=pin(repeated))


def prepare_archives():
    cases = read(record("STAGE0"))["cases"]
    inputs = {}
    for tag in (*PLANTS, *REGRESSIONS):
        case = cases[tag]
        decision = ROOT / "results" / f"{CASE_DECISIONS[tag]}.json"
        selection = read(decision)["selection"]
        proposal = copied(selection["proposal"], output(tag, "baseline.json"))
        archived_guess = checked_read(case["guess"])
        assert all(archived_guess[k] == checked_read(proposal)[k] for k in ("T", "q")), tag
        soft = copied(selection["soft"], output(tag, "baseline.npz"))
        menus = [copied(spec, output(tag, f"archive{index:02}.json"))
                 for index, spec in enumerate(case["archived_menus"])]
        inputs[tag] = {k: case[k] for k in ("packet", "root", "known_letters")} | dict(
            baseline=proposal, soft=soft, archived_menus=menus, archived_decision=pin(decision))
    for tag, match in SHUFFLES.items():
        inputs[tag] = inputs[match] | {k: cases[tag][k] for k in ("packet", "root", "known_letters")}
    return inputs


def wrapper_check(bigram):
    """Exercise the complete partial-input wrapper on the prior control deck."""
    item = read(CONTROL / "STAGE1_INPUTS.json")["inputs"]["sp1862_pilot-en"]
    packet = checked_read(item["packet"])
    cuts = [4 * len(row) // 5 for row in packet["crib"]]
    packet["crib"] = [row[:cut] + [None] * (len(row) - cut)
                      for cut, row in zip(cuts, packet["crib"], strict=True)]
    target = WORK / "inputs" / "le1868_wrapper-control.packet.json"
    write(target, packet)
    baseline = output("full-control", "start16.json")
    proposal_job("wrapper-control",
                 dict(packet=pin(target), root=item["domains"], baseline=pin(baseline),
                      soft=pin(baseline.with_suffix(".npz"))),
                 "en", dict(bigram=bigram), True)
    receipt = read(output("wrapper-control", "proposal-receipt.json"))
    assert len(receipt["rounds"]) == len(receipt["supplied_only"]["rounds"]) == SETTINGS["rounds"]
    assert all(0 <= row["prefix_hits"] <= sum(cuts) for row in receipt["rounds"])
    weights = checked(receipt["weights"])
    with np.load(weights, allow_pickle=False) as data:
        assert data["final"].shape == (1027, 27)
        assert np.all(data["final"].sum(axis=1) <= 1. + 1e-12)
    return dict(supplied=sum(cuts), rounds=len(receipt["rounds"]),
                prefix_hits=receipt["selected_hits"], companion_rounds=len(receipt["rounds"]),
                output=receipt["selected"], cpu_seconds=receipt["cpu_seconds"],
                root_scope="Previously opened full-text control root; harness check only.")


def stage1():
    from resource import RUSAGE_CHILDREN, getrusage

    started = process_time()
    assert read(record("STAGE0"))["status"] == "PASS"
    begin("STAGE1_RECHECK")
    sources, language, tables = model()
    toy = toy_check()
    full = full_control(tables)
    weighted = weight_check(checked_read(read(record("STAGE0"))["known_key"]["packet"]))
    wrapped = wrapper_check(language)
    inputs = prepare_archives()
    child = getrusage(RUSAGE_CHILDREN)
    # Charge the first control's whole allowance, the first completed Stage 1,
    # and the brief pilot launches that stopped at the missing card count.
    prior_reserve = 230
    charged = process_time() - started + child.ru_utime + child.ru_stime + prior_reserve
    checkpoint("STAGE1_RECHECK", status="PASS", toy=toy, full=full, weighted=weighted, wrapper=wrapped,
               cpu_seconds=round(charged, 6), earlier_control_cpu_upper_bound=prior_reserve,
               sources=sources, bigram=language)
    checkpoint("PROTOCOL_RECHECK", status="FROZEN", version=VERSION, reader_commit=READER,
               settings=SETTINGS, original_bridge=SPEC, avoidance=AVOIDANCE,
               code=[pin(ROOT / "scripts" / f"le1868_{name}.py") for name in
                     ("run", "infer", "panel")],
               stage0=pin(record("STAGE0")), stage1=pin(record("STAGE1_RECHECK")),
               correction=pin(record("WRAPPER_CORRECTION")),
               pilot_inputs=inputs, bigram=language,
               budget=dict(worker_limit=2, awake_seconds=12600, total_cpu=TOTAL_CPU,
                           pilot_reader_cpu_per_case=READER_CAP, closeout_awake_reserve=180),
               rules=dict(
                   start="Pinned 1791 selected soft weights, rounded rows and reset; retain 19 menus.",
                   control="On the plants, repeat only the proposal fitting with hidden weights zero.",
                   beam="A state locates the glyph before the emission. A supplied mismatch transposes "
                        "two slots with a penalty. An off-site unsupplied glyph advances by one "
                        "without assigning letter mass. The two alternate moves are local state "
                        "hypotheses at each occurrence. Combine identical decks and previous letters.",
                   fit="Six start-16 bridge updates per outer round; the original path counts and "
                       "negative log probability use fractional path mass. Multiply marginal letter "
                       "masses on a path. Keep the top eight label assignments to a bridge. "
                       "Round W4 via the frozen ranker and fit reset against supplied letters only.",
                   choose="Choose the highest supplied-prefix hit count among six proposals. "
                          "Keep the earliest round on a tie. Send its menu and the 19 archived "
                          "menus to unmodified 5abe84da8.",
                   wrong_rows="Count all 27 mismatched move rows; also report common-row subsets. "
                              "Read evaluator keys only after all pilot decisions are recorded.",
                   pass_rule="At least 2/3 plants reduce wrong rows from the 1791 selection, "
                             "at least 2/3 have independently certified keys, all 3 shuffles keyless.",
                   fresh="Only after a pilot pass with 80 awake minutes left. Two English and two "
                         "Finnish fresh Eye-like W4 decks on floor sites; 600 known letters; "
                         "two matched within-message glyph shuffles. Pass at 3/4 certified keys "
                         "within 4000 CPU s per case, both shuffles keyless. If budget remains "
                         "after a pass, test one 480-letter floor deck.",
                   global_budget="Schedule plants first; reserve 600 CPU s for each unstarted "
                                 "case, then split remaining CPU across the current pair up to cap. A "
                                 "partial-budget cap remains a recorded miss."))


def proposal_job(tag, item, lang, protocol, companion):
    import wr1784_rule as rule
    import wt1694_solver
    from sp1710_run import make_first

    started = process_time()
    packet, root, baseline = [checked_read(item[k]) for k in ("packet", "root", "baseline")]
    with np.load(checked(item["soft"]), allow_pickle=False) as archived:
        soft = archived["moves"]
    language = np.asarray(checked_read(protocol["bigram"])[lang])
    rule.ASSETS = WORK / "assets"
    wt1694_solver.BINARY = rule.ASSETS / "rank.dylib"
    rule.ranking(packet)
    proposal, rounds, (final, seen), extra = fit(packet, baseline, root, baseline["rankings"],
                                                language, soft)
    chosen, matrix, all_rounds = extra
    menu = output(tag, "selected.json")
    write(menu, proposal)
    trained = output(tag, "selected.npz")
    np.savez(trained, q=proposal["q"], moves=matrix)
    first = make_first(proposal, trained, output(tag, "first.json"))
    ledger = output(tag, "rounds.json")
    write(ledger, dict(rounds=rounds, proposals=[{k: row[k] for k in ("T", "q", "prefix_hits")}
                                                for row, _ in all_rounds]))
    weights = output(tag, "weights.npz")
    np.savez_compressed(weights, final=np.concatenate(final), seen=np.concatenate(seen))
    control = None
    if companion:
        sup, trace, _, meta = fit(packet, baseline, root, baseline["rankings"], language, soft,
                                  use_inferred=False)
        control_path = output(tag, "supplied-only.json")
        write(control_path, {k: sup[k] for k in ("T", "q", "prefix_hits")})
        control = dict(selected=pin(control_path), rounds=trace, chosen_round=meta[0])
    result = dict(chosen_round=chosen, rounds=rounds, archive_hits=baseline["prefix_hits"],
                  selected_hits=proposal["prefix_hits"], selected=pin(menu), soft=pin(trained),
                  first=pin(first), weights=pin(weights), ledger=pin(ledger),
                  supplied_only=control, cpu_seconds=round(process_time() - started, 6))
    write(output(tag, "proposal-receipt.json"), result)


def child_proposal(tag, manifest):
    data = read(manifest)
    proposal_job(tag, data["case"], data["language"], data, data["companion"])


def proposal_panel(items, protocol, tags, regression_companion=True):
    from subprocess import Popen, TimeoutExpired
    from sys import executable

    all_rows = {}
    for end in range(0, len(tags), 2):
        jobs = []
        try:
            for tag in tags[end:end + 2]:
                manifest = output(tag, "manifest.json")
                write(manifest, dict(case=items[tag], language="fi" if tag.startswith("fi") else "en",
                                     bigram=protocol["bigram"],
                                     companion=regression_companion and tag in PLANTS))
                log = WORK / "logs" / f"le1868_{tag}.proposal.log"
                with log.open("wb") as stream:
                    worker = Popen([executable, "-B", str(ROOT / "scripts/le1868_run.py"),
                                    "propose", tag, str(manifest)], cwd=ROOT,
                                   stdout=stream, stderr=stream)
                jobs.append((tag, worker, log))
            for tag, worker, log in jobs:
                try:
                    status = worker.wait(timeout=min(300, max(1, remaining() - 185)))
                except TimeoutExpired as exc:
                    raise TimeoutError(f"{tag} proposal reached its wall allowance") from exc
                if status:
                    raise RuntimeError(f"{tag} proposer exit {status}. See {log.relative_to(ROOT)}")
                data = read(output(tag, "proposal-receipt.json"))
                all_rows[tag] = data
                print(tag, "proposal", data["chosen_round"], data["archive_hits"],
                      data["selected_hits"], data["cpu_seconds"], flush=True)
        finally:
            for _, worker, _ in jobs:
                if worker.poll() is None:
                    worker.kill()
                    worker.wait()
    return all_rows


def run_reader(items, proposals, order, *, cap, cpu_balance, label):
    runner, runtime = configure_reader()
    spent, decisions = 0., {}
    for start in range(0, len(order), 2):
        group = order[start:start + 2]
        pending = len(order) - start - len(group)
        reserve = cpu_balance - spent - 30 - 600 * pending
        allowance = min(cap, int(reserve / len(group)))
        if allowance <= 30 or remaining() <= 180:
            for tag in order[start:]:
                decisions[tag] = dict(status="GLOBAL_BUDGET", reader_cpu_seconds=0, witness=None)
            break
        # The reader's frozen search parameters stay intact. The outer guard
        # enforces the smaller share if the full case budget is unavailable.
        def launch(tag):
            item, proposal = items[tag], proposals[tag]
            packet, root = checked(item["packet"]), checked(item["root"])
            first = checked(proposal["first"])
            manifest = output(tag, f"{label}-reader-input.json")
            menus = [checked(proposal["selected"]), *map(checked, item["archived_menus"])]
            write(manifest, dict(menus=list(map(str, menus)), reader_cpu=cap, pair_cpu=cap - 350))
            if allowance == cap:
                job, destination = runner.exact_job(f"le1868_{tag}", "reader", packet, root,
                                                    first, manifest, cap)
            else:
                from ft1578_runtime import awake

                destination = output(tag, "reader.json")
                args = (packet, root, first, manifest, destination,
                        awake() + min(2 * allowance, remaining() - 180), os.getpid())
                job = runtime.worker(f"le1868_{tag}", "reader", allowance - 9, args,
                                     cpu_ceiling=allowance)
            return job, destination, packet

        def collect(tag, job, args, timing):
            nonlocal spent
            destination, packet = args
            data = runner.result(job, destination, timing, packet)
            spent += data["reader_cpu_seconds"]
            row = dict(reader_status=data["status"], reader_cpu_seconds=data["reader_cpu_seconds"],
                       witness=data["witness"], replay=data["replay"], method=data["method"],
                       reader_budget=cap, actual_guard_budget=allowance, timing=data["timing"],
                       result=data["solver"], fallback=data["fallback"])
            row["status"] = "KEY" if row["witness"] else data["status"]
            decisions[tag] = row
            checkpoint(f"{label}_DECISION_{tag}", **row, answer_files_opened=0)

        runner.collect_parallel(group, launch, collect)
    return decisions, spent


def truth_for(tag):
    spec = read(record("STAGE0"))["cases"][tag]["answer_commitment"]
    path = LANE1 / spec["path"]
    before = path.stat().st_mode
    verify(spec, path)
    truth = read(path)
    assert path.stat().st_mode == before
    return truth


def grade(tag, item, result, proposal, truth):
    from lw1780_layout import physical

    packet = checked_read(item["packet"])
    assert physical(packet, truth, frozen_law=False)["reverse"]
    baseline, final = [checked_read(spec) for spec in (item["baseline"], proposal["selected"])]

    def wrong(rows):
        return [x for x, (before, wanted) in enumerate(zip(rows, truth["T"], strict=True))
                if before != wanted]

    before, after = wrong(baseline["T"]), wrong(final["T"])
    common = set(read(record("STAGE0"))["cases"].get(tag, {}).get("common", []))
    companion = proposal["supplied_only"]
    wrong_companion = wrong(checked_read(companion["selected"])["T"]) if companion else None
    crib = np.array([-1 if x is None else x for line in packet["crib"] for x in line])
    text = np.array([x for line in truth["plaintext"] for x in line])
    hidden = crib == -1
    with np.load(checked(proposal["weights"]), allow_pickle=False) as data:
        final_weights, seen = data["final"][hidden], data["seen"][hidden]
    labels = text[hidden]
    details = {}
    for letter in sorted(set(before + after)):
        true_at = labels == letter
        details[str(letter)] = dict(unsupplied_occurrences=int(true_at.sum()),
            any_roll_allowed=int(np.count_nonzero(seen[true_at, letter])),
            selected_roll_allowed=int(np.count_nonzero(final_weights[true_at, letter])),
            any_roll_allowed_all_positions=int(np.count_nonzero(seen[:, letter])))
    correct, read_key = None, bool(result["witness"])
    if read_key:
        key = checked_read(result["witness"])
        assert physical(packet, key, frozen_law=False)["reverse"]
        correct = sum(x == y for line, target in zip(key["plaintext"], truth["plaintext"], strict=True)
                      for x, y in zip(line, target, strict=True))
    return dict(wrong_before=before, wrong_after=after, wrong_supplied_only=wrong_companion,
                wrong_common_before=sorted(common.intersection(before)),
                wrong_common_after=sorted(common.intersection(after)), exposure=details,
                hidden_with_weight=int(np.count_nonzero(final_weights.sum(axis=1))),
                hidden_correct_top=int(np.count_nonzero((final_weights.sum(axis=1) > 0)
                                                       & (final_weights.argmax(axis=1) == labels))),
                exact_key=read_key, correct_letters=correct)


def stage2():
    started = process_time()
    begin("STAGE2_RESTART")
    protocol_path = record("PROTOCOL_RECHECK")
    protocol = read(protocol_path)
    relative = str(protocol_path.relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "origin/main", "--", relative).decode().strip()
    assert revision and git("show", f"{revision}:{relative}") == protocol_path.read_bytes()
    for spec in protocol["code"]:
        path = checked(spec)
        assert git("show", f"{revision}:{path.relative_to(ROOT)}") == path.read_bytes()
    items = protocol["pilot_inputs"]
    order = (*PLANTS, *SHUFFLES)
    proposals = proposal_panel(items, protocol, order)
    proposal_cpu = sum(p["cpu_seconds"] for p in proposals.values())
    checkpoint("STAGE2_PROPOSALS", status="SEALED", protocol_commit=revision,
               cases=proposals, cpu_seconds=round(proposal_cpu, 6), answer_files_opened=0)
    balance = TOTAL_CPU - read(record("STAGE1_RECHECK"))["cpu_seconds"] - proposal_cpu
    decisions, reader = run_reader(items, proposals, order, cap=READER_CAP,
                                   cpu_balance=balance, label="STAGE2")
    checkpoint("STAGE2_DECISIONS", status="SEALED_BEFORE_ANSWERS", cases=decisions,
               reader_cpu_seconds=round(reader, 6))
    grades = {tag: grade(tag, items[tag], decisions[tag], proposals[tag], truth_for(tag))
              for tag in PLANTS}
    improved = sum(len(g["wrong_before"]) > len(g["wrong_after"]) for g in grades.values())
    exact = sum(g["exact_key"] for g in grades.values())
    silent = sum(not decisions[tag]["witness"] and decisions[tag]["status"] != "GLOBAL_BUDGET"
                 for tag in SHUFFLES)
    passes = improved >= 2 and exact >= 2 and silent == len(SHUFFLES)
    total_cpu = TOTAL_CPU - balance + reader + process_time() - started
    checkpoint("STAGE2", status="PASS" if passes else "MISS", grades=grades, wrong_rows_fell=improved,
               plant_keys=exact, shuffle_keyless=silent, reader_cpu_seconds=round(reader, 6),
               total_cpu_charged=round(total_cpu, 6), decision_receipt=pin(record("STAGE2_DECISIONS")))
    if not passes or remaining() < 4800:
        checkpoint("STAGE3", status="GATED", reason="Pilot bar missed" if not passes
                   else "Fewer than 80 measured awake minutes remained", fresh_decks=0)


def dispatch(action, *args):
    return {"stage1": stage1, "propose": child_proposal, "stage2": stage2}[action](*args)
