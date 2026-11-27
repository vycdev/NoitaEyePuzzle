"""Step 1912 checkpoints, exact input intake and independent row scoring."""

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from random import Random
import resource
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

WORK = ROOT / "generated/routeprop_1912"
OUT = ROOT / "results/routeprop_1912_20261127"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3"
WIDE = LANE3 / "results/wide360_1909_20261127"
JOINT = ROOT / "results/jointmenu_1896_20261127"
SEAL = ROOT / "results/sealjm_1902_20261127"
LADDER = ROOT / "results/finladder_1887_20261127"
COPY = ROOT / "results/copypilot_1876_20261126"
START_UTC = "2026-11-27T09:08:26+00:00"
AWAKE_LIMIT = 12600
CPU_LIMIT = 6500
RESERVE = 120
F360 = ("FA-360", "FB-360")
SEALED = ("S1", "S2", "S3", "S4")
SHUFFLES = ("FA-360-shuffle", "S1-shuffle")


def receipt(label):
    return OUT / f"rp1912_{label}.json"


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def elapsed():
    return awake() - read(receipt("START"))["start_awake"]


def total_cpu():
    previous = sum(read(receipt(label))["invocation_cpu_seconds"]
                   for label in ("STAGE0", "STAGE1", "STAGE2", "STAGE3_SEARCH", "STAGE3")
                   if receipt(label).exists())
    development = read(WORK / "rp1912_development.json") or {}
    return previous + development.get("invocation_cpu_seconds", 0) + cpu()


def guard():
    if elapsed() >= AWAKE_LIMIT - RESERVE or total_cpu() >= CPU_LIMIT - RESERVE:
        raise TimeoutError("Reached the stage resource limit")


def checkpoint(label, **fields):
    result = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                  measured_cpu_seconds=round(total_cpu(), 6),
                  invocation_cpu_seconds=round(cpu(), 6), **fields)
    write(receipt(label), result)
    print(label, fields.get("status"), result["awake_seconds"], result["measured_cpu_seconds"], flush=True)
    return result


def begin(stage):
    guard()
    if receipt(stage).exists():
        raise ValueError(f"Preserve the completed {stage} receipt")
    checkpoint(stage + "_START", status="RUNNING")


def setup():
    OUT.mkdir(parents=True, exist_ok=True)
    environment(WORK / "rp1912_tmp")
    if not receipt("START").exists():
        offset = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(receipt("START"), dict(utc=START_UTC, start_awake=awake() - offset,
                                     awake_limit=AWAKE_LIMIT, cpu_limit=CPU_LIMIT,
                                     clock="CLOCK_UPTIME_RAW anchored to initial UTC status check"))


def same_pin(left, right):
    for key in ("bytes", "sha256"):
        if left[key] != right[key]:
            raise ValueError(f"Pin mismatch for {left['path']} versus {right['path']}")


def source(spec, base=ROOT):
    return Path(verify(spec, base / spec["path"])["path"])


def require(condition, label):
    if not condition:
        raise ValueError(label)


def plant(n, sites, lengths, seed):
    rng = Random(seed)
    alphabet = len(sites)
    q = list(range(n))
    rng.shuffle(q)
    rows = [list(range(n)) for _ in sites]
    for row in rows[1:]:
        support = rng.sample(range(n), rng.choice((0, 2, 3, 4)))
        for dest, old in zip(support, support[1:] + support[:1], strict=True):
            row[dest] = old
    plaintext = [[rng.randrange(alphabet) for _ in range(length)] for length in lengths]
    return dict(q=q, T=rows, plaintext=plaintext)


def encrypt(n, sites, key):
    ciphertext = []
    for line in key["plaintext"]:
        frame = list(key["q"])
        emitted = []
        for letter in line:
            emitted.append(frame[sites[letter]])
            frame = [frame[(source + 1) % n] for source in key["T"][letter]]
        ciphertext.append(emitted)
    return ciphertext


def row_ranks(packet, truth, menus):
    """Replay replacements with planted text and reset, scoring each mask separately."""
    import numpy as np

    n, sites = packet["n"], packet["sites"]
    planted = (np.asarray(truth["T"], dtype=np.intp) + 1) % n
    reset = np.asarray(truth["q"], dtype=np.intp)
    for x, menu in enumerate(menus):
        if not menu:
            yield (None, None)
            continue
        routes = (np.asarray(menu, dtype=np.intp) + 1) % n
        live = np.arange(len(menu))
        full = np.ones(len(menu), dtype=bool)
        for letters, ciphertext, crib in zip(truth["plaintext"], packet["ciphertext"],
                                              packet["crib"], strict=True):
            frame = np.tile(reset, (len(live), 1))
            for letter, glyph, known in zip(letters, ciphertext, crib, strict=True):
                match = frame[:, sites[letter]] == glyph
                full[live[~match]] = False
                if known is not None:
                    live, frame = live[match], frame[match]
                if not len(live):
                    break
                if letter == x:
                    frame = np.take_along_axis(frame, routes[live], axis=1)
                else:
                    frame = frame[:, planted[letter]]
            if not len(live):
                break
        exact_ranks = np.flatnonzero(full)
        yield (int(live[0]) + 1 if len(live) else None,
               int(exact_ranks[0]) + 1 if len(exact_ranks) else None)


def shape_audit(packet, mask, quota):
    codes = mask["mask"]
    require(sum(code == 1 for row in codes for code in row) == quota, "original supply")
    require(all((x is not None) == (code in (1, 2))
                for line, row in zip(packet["crib"], codes, strict=True)
                for x, code in zip(line, row, strict=True)), "copy masks disagree with packet")
    return sum(code == 2 for row in codes for code in row)


def shuffle_audit(plant_packet, shuffled):
    require(all(value == shuffled[k] for k, value in plant_packet.items()
                if k != "ciphertext"), "shuffle altered packet metadata")
    count = 0
    for crib, real, null in zip(plant_packet["crib"], plant_packet["ciphertext"],
                                shuffled["ciphertext"], strict=True):
        require(Counter(real) == Counter(null), "shuffle altered per-message counts")
        require(all(x != y for x, y in zip(null, null[1:])), "shuffle has adjacent repeats")
        for letter, x, y in zip(crib, real, null, strict=True):
            require(letter is None or x == y, "shuffle altered supplied glyph")
            count += x != y
    require(count > 0, "shuffle is unchanged")
    return count


def intake():
    from lw1780_layout import physical
    from wr1784_rule import row_legal, bans

    begin("STAGE0")
    wide = read(WIDE / "wd1909_STAGE0.json")
    current = read(JOINT / "jm1896_INTAKE.json")
    solver = read(JOINT / "jm1896_FREEZE.json")
    sealed = read(SEAL / "PROTOCOL.json")
    copy_receipt = read(COPY / "cp1876_ALLOCATION_RULE.json")
    engine_pin = next(spec for spec in solver["code"] if spec["path"] == "scripts/jm1896_solver.py")
    verified = [pin(source(spec)) for spec in (engine_pin, copy_receipt["code"], sealed["allocation"])]
    same_pin(engine_pin, sealed["solver"])
    for tag in F360:
        ladder = read(LADDER / "fl1887_RUNG_480_INPUTS.json")["entries"]["fl1887_" + tag[:2] + "-480"]
        frozen = current["decks"][tag[:2]]["frozen"]["480"]
        same_pin(ladder["packet"], frozen["packet"])
        verified.extend(pin(source(frozen[k])) for k in ("packet", "mask"))
    decks = {}
    for tag in F360:
        archived, entry = wide["decks"][tag], current["decks"][tag[:2]]
        names = {k: source(archived[k], LANE3) for k in ("packet", "mask", "truth", "windows")}
        for k, current_spec in (("packet", entry["frozen"]["360"]["packet"]),
                                ("mask", entry["frozen"]["360"]["mask"]),
                                ("truth", entry["truth"]), ("windows", entry["windows"])):
            same_pin(archived[k], current_spec)
            verified.append(pin(source(current_spec)))
        source_menu = read(source(archived["source_receipt"]))
        same_pin(archived["menus"]["B"], source_menu["domains"]["arms"]["B"]["input"])
        old = source(archived["menus"]["B"], LANE3)
        packet, truth, menu = read(names["packet"]), read(names["truth"]), read(old)
        require(physical(packet, truth, frozen_law=False)["letters"] == 1027, f"{tag} known key")
        known = bans(packet["crib"], packet["ciphertext"], packet["a"])
        require(all(row_legal(row, x, packet["sites"], packet["n"], known[x])
                    for x, rows in enumerate(menu) for row in rows), f"{tag} archived menu legality")
        ranks = list(row_ranks(packet, truth, menu))
        old_recall = WIDE / f"wd1909_RECALL_{tag}.json"
        require([r[1] for r in ranks] == [r["first_equivalent_rank"] for r in read(old_recall)["rows"]],
                f"{tag} historical full-ciphertext ranks")
        count = sum(full is not None for _, full in ranks)
        require(count == {"FA-360": 12, "FB-360": 14}[tag], f"{tag} historical recall")
        decks[tag] = dict(**{k: pin(v) for k, v in names.items()}, old_menu=pin(old),
                          legacy_recall=pin(old_recall), historical_count=count,
                          baseline_supplied_count=sum(s is not None for s, _ in ranks),
                          baseline_ranks=ranks, copied=shape_audit(packet, read(names["mask"]), 360))
    seal_grade = read(SEAL / "STAGE2.json")["decks"]
    lift = read(SEAL / "LIFT_FINNISH.json")
    same_pin(lift["vault"], sealed["vaults"]["finnish"])
    vault = ROOT / lift["vault"]["path"]
    require(vault.stat().st_size == lift["vault"]["bytes"], "vault length mismatch")
    try:
        pinned_vault = dict(verification="CURRENT_SHA256_AND_BYTES", pin=pin(source(lift["vault"])))
    except PermissionError as exc:
        pinned_vault = dict(verification="PRIOR_LIFT_SHA256_AND_CURRENT_SIZE_ONLY",
                            mode=oct(vault.stat().st_mode & 0o777),
                            prior_lift=pin(SEAL / "LIFT_FINNISH.json"), pin=lift["vault"],
                            error=str(exc))
    for tag in (*SEALED, "S1-shuffle"):
        entry = sealed["packets"][tag]
        decks[tag] = {k: pin(source(entry[k])) for k in ("packet", "mask")}
        decks[tag]["copied"] = shape_audit(read(decks[tag]["packet"]["path"]),
                                          read(decks[tag]["mask"]["path"]), 480)
        if tag in SEALED:
            misses = seal_grade[tag]["diagnostic"]["missing_union_without_one_row_replay"]
            decks[tag]["historical_count"] = 27 - len(misses)
            decks[tag]["historical_full_misses"] = misses
    null = source(wide["shuffle"]["packet"], LANE3)
    decks["FA-360-shuffle"] = dict(packet=pin(null), mask=decks["FA-360"]["mask"])
    for tag, real in zip(SHUFFLES, ("FA-360", "S1"), strict=True):
        decks[tag]["changed_glyphs"] = shuffle_audit(read(decks[real]["packet"]["path"]),
                                                     read(decks[tag]["packet"]["path"]))
    packet = read(decks["FA-360"]["packet"]["path"])
    sizes = list(map(len, packet["ciphertext"]))
    key = plant(packet["n"], packet["sites"], sizes, 191200)
    toy = dict(packet, ciphertext=encrypt(packet["n"], packet["sites"], key),
               crib=[line.copy() for line in key["plaintext"]], names=list(enumerate(key["q"])))
    assert (roundtrip := physical(toy, key, frozen_law=False)) == dict(
        forward=True, reverse=True, decoded=True, messages=9, letters=1027)
    checkpoint("STAGE0", status="PASS_READABLE_INPUTS", decks=decks, sealed_truth=pinned_vault,
               known_key_roundtrip=roundtrip | {"lengths": sizes, "seed": 191200}, verified=verified,
               baseline_scope="1909 and 1902 scored every glyph. Step 1912 scores supplied and copied glyphs and also reports full replay where available.",
               receipts=[pin(p) for p in (WIDE / "wd1909_STAGE0.json", JOINT / "jm1896_FREEZE.json",
                                         SEAL / "PROTOCOL.json", SEAL / "STAGE2.json",
                                         SEAL / "DECISION_S2.json", COPY / "cp1876_ALLOCATION_RULE.json")])



def legal_rows(n):
    """Independent enumeration by support, with lexicographic permutations."""
    from itertools import combinations, permutations

    yield list(range(n))
    for width in (2, 3, 4):
        for support in combinations(range(n), width):
            for image in permutations(support):
                if all(d != s for d, s in zip(support, image, strict=True)):
                    row = list(range(n))
                    for d, s in zip(support, image, strict=True):
                        row[d] = s
                    yield row


def toy_audit(native):
    import numpy as np
    import rp1912_routes as routes

    cases = []
    for trial in range(14):
        guard()
        n = 6 + trial % 7
        rng = Random(191220 + trial)
        sites = rng.sample(range(n), 4)
        key = plant(n, sites, [16, 17, 18], 191250 + trial)
        text = key["plaintext"]
        cipher = encrypt(n, sites, key)
        crib = [line.copy() for line in text]
        # Give both reset-anchored routes and detached copied blocks.
        for m, (cut, length) in enumerate(((9, 16), (7, 17), (8, 18))):
            for t in range(cut, length):
                if t not in (cut + 2, cut + 3, cut + 4, cut + 5):
                    crib[m][t] = None
        pins = rng.sample(list(enumerate(key["q"])), trial % (n + 1))
        packet = dict(n=n, a=len(sites), sites=sites, names=pins, moves=[[0, list(range(n))]],
                      crib=crib, ciphertext=cipher)
        chain = list(routes.blocks(packet))
        initial, fixed = routes.local_arcs(packet, chain)
        arcs, _, rectangles, _, error = routes.hard_routes(packet, chain, initial)
        require(error is None, f"planted toy {trial} unexpectedly contradicted")
        all_rows = list(legal_rows(n))
        weights = np.random.default_rng(191200 + trial).normal(size=(n, n))
        consistent, legal_checked, eligible = 0, 0, 0
        for x in range(len(sites)):
            candidates = [fixed[x]] if x in fixed else all_rows
            legal_checked += len(candidates)
            wanted = [r for r in candidates if routes.accepts(r, arcs[x], rectangles[x])]
            actual = native.options(arcs[x], rectangles[x], weights,
                                    n, len(candidates), 0 if x in fixed else 4)
            require({tuple(r) for r in actual} == {tuple(r) for r in wanted},
                    f"native exhaustive support equality, toy {trial} row {x}")
            require(len(actual) == len(wanted), "duplicate native candidate")
            small = native.options(arcs[x], rectangles[x], weights, n, 5, 0 if x in fixed else 4)
            require(small == actual[:5], "cap must keep a stable prefix")
            allowed = {tuple(r) for r in actual}
            # Replay independently from the actual reset, changing only row x.
            for row in candidates:
                trial_rows = key["T"].copy()
                trial_rows[x] = row
                produced = encrypt(n, sites, dict(key, T=trial_rows))
                if all(known is None or g == h
                       for a, b, c in zip(produced, cipher, crib, strict=True)
                       for g, h, known in zip(a, b, c, strict=True)):
                    require(tuple(row) in allowed,
                            f"sound filter lost a compatible move, toy {trial} row {x}")
                    consistent += 1
            eligible += len(actual)
        menus, report = routes.propose(packet, native, cap=len(all_rows), guard=guard)
        require(not report["no_eligible_rows"] and report["necessary_relation_contradiction"] is None,
                "toy fallback activated")
        require(all(key["T"][x] in options for x, options in enumerate(menus)), "lost planted toy move")
        cases.append(dict(deck_cards=n, candidates_checked=legal_checked,
                          independent_replay_consistent=consistent,
                          eligible_in_relaxation=eligible, known_block_lengths=[
                              len(block.letters) for block in chain]))
    return cases


def freeze():
    import numpy
    import pysat
    import rp1912_routes as routes

    begin("STAGE1")
    require(read(receipt("STAGE0"))["status"] == "PASS_READABLE_INPUTS", "intake mismatch")
    native = routes.NativeRanking(WORK)
    cases = toy_audit(native)
    code = [pin(ROOT / "scripts" / name) for name in
            ("rp1912_run.py", "rp1912_routes.py", "rp1912_rank.cpp", "jm1896_solver.py",
             "sj1902_watchdog.py")]
    benchmark = SEAL / "DECISION_S2.json"
    check = read(benchmark)
    require(check["status"] == "PROVED_KEYLESS" and check["domain_product"] > 0, "S2 comparison")
    checkpoint("STAGE1", status="FROZEN_TOY_VALIDATED", code=code,
               intake=pin(receipt("STAGE0")), native=pin(native.library),
               development_decks=[],
               holdout_note="Historical 360 menus were replayed during mandatory intake. No target deck was proposed on or used for generator design or tuning.",
               proposer=dict(version="rp1912-v1", row_cap=routes.ROW_CAP, sweeps=routes.HARD_SWEEPS,
                             soft_sweeps=routes.SOFT_SWEEPS,
                             prior_move_probability=routes.MOVE_RATE,
                             pseudocount=routes.PSEUDOCOUNT, prior_blend=routes.PRIOR_BLEND,
                             penalty_per_changed_card=routes.MOVE_PENALTY,
                             legacy_seed=False,
                             ranking="Enumerate every sparse permutation, score summed smoothed path evidence on its edges minus 0.4 per displaced card, then break ties by support loop order.",
                             fallback="If the joint observation relaxation contradicts, use adjacent-only local arcs. If an individual hard row is empty, fall back just for that row. A contradictory local row may be empty.",
                             soundness="All supplied and copied letters and their sites must be correct, the reset must be common across message starts and a permutation, and every row must be one common W4 permutation. The untruncated enumerator is complete for the stated per-glyph relaxation. Each physical solution provides a witness path for every condition. The cap can discard consistent choices."),
               tests=cases, numpy=numpy.__version__, pysat=pysat.__version__,
               development_cpu_seconds=(read(WORK / "rp1912_development.json") or {}).get(
                   "invocation_cpu_seconds", 0),
               gate=dict(fb_recall_min=24, product_max=check["domain_product"],
                         product_source=pin(benchmark), newly_recalled_min=2,
                         previously_missing_rows={"S1": 3, "S2": 2, "S4": 6},
                         sealed_comparison="Score the three historically missing rows under the current supplied-and-copied rule and report full replay separately.",
                         missing_truth_rule="A comparison with unavailable truth cannot count as a newly recalled row. Report the failed or unverified clauses separately.",
                         recall_rule="Fix the planted reset, text and all other moves. Replay every supplied and copied glyph. Also report the historical all-glyph comparison where truth is readable.",
                         missed_row_split="Trace each supplied read backwards using the true wheels and full planted text. Class (i) has zero paths crossing a changed edge of the missed row; class (ii) has a crossing. Also test whether deleting the move changes any supplied read."),
               solve=dict(cpu_per_case=1500, cpu_total_limit=CPU_LIMIT,
                          solve_cases=["FB-360", "FA-360", "FA-360-shuffle", "FB-360-shuffle"],
                          shuffle_seed=1912360,
                          acceptance="At least 98 percent correct. A single legal key re-encrypts all nine messages and certifies all residual differences. Each shuffle must prove keyless or cap with no candidate. Push decisions before grading."))


def path_exposure(packet, truth):
    """Count distinct supplied reads whose true path uses each row's changed edges."""
    n = packet["n"]
    paths = [set() for _ in packet["sites"]]
    events = [0] * packet["a"]
    for m, (text, crib) in enumerate(zip(truth["plaintext"], packet["crib"], strict=True)):
        for t, letter in enumerate(crib):
            if letter is None:
                continue
            site = packet["sites"][letter]
            for prior in reversed(text[:t]):
                source = truth["T"][prior][site]
                if source != site:
                    paths[prior].add((m, t))
                    events[prior] += 1
                site = (source + 1) % n
    return paths, events


def observation_grade(packet, truth, menus, baseline_ranks=None):
    from lw1780_layout import physical

    physical(packet, truth, frozen_law=False)
    ranks = list(row_ranks(packet, truth, menus))
    paths, events = path_exposure(packet, truth)
    pure_advance = [[list(range(packet["n"]))] for _ in menus]
    if dict(packet["moves"]).get(0, list(range(packet["n"]))) != pure_advance[0][0]:
        raise ValueError("This campaign requires the pinned pure-advance row zero.")
    omitted_effect = list(row_ranks(packet, truth, pure_advance))
    observed = Counter(letter for line in packet["crib"] for letter in line if letter is not None)
    grades = []
    for x, ((rank, full_rank), options) in enumerate(zip(ranks, menus, strict=True)):
        grades.append(dict(row=x, recalled=rank is not None, first_replay_rank=rank,
                           full_replay_rank=full_rank, list_size=len(options),
                           supplied_uses=observed[x], changed_path_reads=len(paths[x]),
                           changed_path_events=events[x],
                           identity_preserves_observations=omitted_effect[x][0] is not None,
                           exact_planted_move_present=truth["T"][x] in options,
                           miss_class=None if rank is not None else "ii" if paths[x] else "i"))
        if not paths[x]:
            require(omitted_effect[x][0] is not None, "unexposed change affected a read")
        if baseline_ranks is not None:
            grades[-1]["old_first_replay_rank"], grades[-1]["old_full_replay_rank"] = baseline_ranks[x]
    return grades


def propagation(packet, menus):
    from math import prod
    from jm1896_solver import filtered, propagate_prefix

    choices = filtered(packet, menus)
    legal_sizes = list(map(len, choices))
    if not all(legal_sizes):
        remaining, reset, history = None, [], []
    else:
        remaining, reset, history = propagate_prefix(packet, choices, guard=guard)
    return dict(initial_legal_sizes=legal_sizes, remaining_sizes=None if remaining is None
                else list(map(len, remaining)), reset_slot_counts=[mask.bit_count() for mask in reset],
                domain_product=0 if remaining is None else prod(map(len, remaining)),
                prefix_refuted=remaining is None, history=history)


def menu_path(tag):
    return WORK / f"rp1912_{tag}.lists.json"


def generate(native, packet, tag):
    from rp1912_routes import propose

    started = cpu()
    menus, metadata = propose(packet, native, guard=guard)
    write(menu_path(tag), menus)
    return menus, dict(lists=pin(menu_path(tag)), sizes=list(map(len, menus)),
                       route_cpu_seconds=round(cpu() - started, 6), **metadata)


def recall_gate():
    from se1731_panel import confirm_pushed, git
    import rp1912_routes as routes

    begin("STAGE2")
    git("fetch", "origin", "main")
    freeze_commit = confirm_pushed(receipt("STAGE1"))
    frozen = read(receipt("STAGE1"))
    for path in frozen["code"]:
        path = source(path)
        confirm_pushed(ROOT / path)
    source(frozen["intake"])
    intake_record = read(receipt("STAGE0"))
    decks = intake_record["decks"]
    native = routes.NativeRanking(WORK)
    # Generate and propagate every list with solver inputs only.
    results = {}
    for tag in (*F360, *SEALED, *SHUFFLES):
        guard()
        entry = decks[tag]
        packet = read(source(entry["packet"]))
        menus, proposal = generate(native, packet, tag)
        result = results[tag] = dict(packet=entry["packet"], proposal=proposal,
                                     propagation=propagation(packet, menus))
        if "changed_glyphs" in entry:
            result["changed_glyphs"] = entry["changed_glyphs"]
        checkpoint("STAGE2_" + tag, status="PROPOSED", **result)
    checkpoint("STAGE2_LISTS", status="FROZEN_TARGET_LISTS", freeze_commit=freeze_commit,
               lists={tag: entry["proposal"]["lists"] for tag, entry in results.items()})
    # Opened synthetic answers participate only below this line.
    vault_spec = intake_record["sealed_truth"]["pin"]
    try:
        vault = read(source(vault_spec))
        vault_verification = "VERIFIED"
    except PermissionError:
        vault = {}
        vault_verification = "UNREADABLE_MODE_000"
    for tag in (*F360, *SEALED):
        guard()
        entry = decks[tag]
        result = results[tag]
        result["historical_full_recall"] = entry["historical_count"]
        result["old_supplied_recall"] = entry.get("baseline_supplied_count")
        result["historical_full_misses"] = entry.get("historical_full_misses")
        if tag in F360:
            truth = read(source(entry["truth"]))
        elif tag in vault:
            truth = vault[tag]["key"]
        else:
            result["recall_status"] = "UNVERIFIABLE_LOCKED_TRUTH"
            continue
        packet = read(source(entry["packet"]))
        menus = read(source(result["proposal"]["lists"]))
        rows = observation_grade(packet, truth, menus, entry.get("baseline_ranks"))
        result.update(recall_status="GRADED", grades=rows,
                      supplied_recall=sum(r["recalled"] for r in rows),
                      full_recall=sum(r["full_replay_rank"] is not None for r in rows),
                      missed_classes=dict(Counter(r["miss_class"] for r in rows if r["miss_class"])))
    gate = frozen["gate"]
    fb = results["FB-360"]
    reclaimed = {tag: results[tag]["grades"][row]["recalled"] if "grades" in results[tag]
                 else None for tag, row in gate["previously_missing_rows"].items()}
    reclaimed_full = {tag: results[tag]["grades"][row]["full_replay_rank"] is not None
                      if "grades" in results[tag] else None
                      for tag, row in gate["previously_missing_rows"].items()}
    restored = sum(value is True for value in reclaimed.values())
    ungraded = sum(value is None for value in reclaimed.values())
    minimum = gate["newly_recalled_min"]
    sealed_clause = True if restored >= minimum else False if restored + ungraded < minimum else None
    clauses = dict(fb_recall=fb["supplied_recall"] >= gate["fb_recall_min"],
                   fb_product=fb["propagation"]["domain_product"] <= gate["product_max"],
                   sealed_restorations=sealed_clause)
    status = "PASS" if all(clauses.values()) else "FAIL" if False in clauses.values() else "UNVERIFIED"
    checkpoint("STAGE2", status=status, freeze_commit=freeze_commit, cases=results, clauses=clauses,
               recovered_sealed_rows_supplied=reclaimed, recovered_sealed_rows_full=reclaimed_full,
               vault_verification=vault_verification)


def new_shuffle(seed):
    from unittest.mock import patch
    import cp1876_pilot as ties
    import cr1413_prepare
    import ctw1873_practice as geometry
    import fl1887_intake as ladder

    entry = read(receipt("STAGE0"))["decks"]["FB-360"]
    packet = read(source(entry["packet"]))
    windows = read(source(entry["windows"]))
    detector = source(read(JOINT / "jm1896_INTAKE.json")["detector"])
    with patch.object(geometry, "DETECTOR", detector), patch.object(
            cr1413_prepare, "matched_null", ladder.shuffle_with_fixed_messages):
        control, audit = ties.shuffle(packet, windows, seed)
    path = WORK / "rp1912_FB-360-shuffle.packet.json"
    write(path, control)
    return pin(path), audit | {"changed_glyphs": shuffle_audit(packet, control)}


def solve_one(tag, packet, menu, limit):
    from time import sleep
    from ft1578_runtime import Child
    from sj1902_watchdog import sampled_cpu

    out = WORK / "rp1912_solver" / f"rp1912_{tag}.json"
    out.parent.mkdir(exist_ok=True)
    deadline = awake() + AWAKE_LIMIT - elapsed() - RESERVE
    log = WORK / f"rp1912_{tag}.solver.log"
    child = Child("jm1896_solver.py", (source(packet), source(menu), out, deadline, limit - 1),
                  log, deadline - awake())
    try:
        while True:
            _, live_cpu, _ = sampled_cpu(child.proc.pid)
            stop = "cpu" if live_cpu is not None and live_cpu >= limit - 0.75 else None
            timing = child.poll(stop)
            if timing is not None:
                break
            sleep(0.2)
    finally:
        if child.result is None:
            child.poll("interrupted")
    raw = read(out)
    if raw is None and timing["watchdog"]:
        raw = (read(out.with_suffix(".progress.json")) or {}) | {
            "status": "CAPPED", "reason": timing["watchdog"]}
    require(raw is not None and raw["status"] in ("LEGAL_KEY", "CAPPED", "PROVED_KEYLESS"), "solver exit")
    require(timing["cpu_seconds"] <= limit, "solver CPU overshoot")
    return dict(decision={key: value for key, value in raw.items() if key != "key"},
                output=pin(out) if out.exists() else None, timing=timing)


def search():
    import rp1912_routes as routes

    begin("STAGE3_SEARCH")
    rated = read(receipt("STAGE2"))
    frozen = read(receipt("STAGE1"))["solve"]
    require(rated["status"] == "PASS", "stage 3 requires a recall pass")
    native = routes.NativeRanking(WORK)
    shuffle, audit = new_shuffle(frozen["shuffle_seed"])
    _, proposal = generate(native, read(source(shuffle)), "FB-360-shuffle")
    inputs = rated["cases"] | {"FB-360-shuffle": dict(packet=shuffle, proposal=proposal)}
    checkpoint("STAGE3_INPUTS", status="FROZEN_SOLVER_INPUTS", shuffle_audit=audit, inputs={
        tag: {"packet": inputs[tag]["packet"], "lists": inputs[tag]["proposal"]["lists"]}
        for tag in frozen["solve_cases"]})
    decisions = {}
    for tag in frozen["solve_cases"]:
        entry = inputs[tag]
        guard()
        if CPU_LIMIT - total_cpu() - RESERVE < frozen["cpu_per_case"]:
            raise TimeoutError("Remaining total CPU cannot fund another full solver allowance")
        decisions[tag] = solve_one(tag, entry["packet"], entry["proposal"]["lists"], frozen["cpu_per_case"])
        checkpoint("DECISION_" + tag, status=decisions[tag]["decision"]["status"], **decisions[tag])
    checkpoint("STAGE3_SEARCH", status="AWAITING_PUSH_BEFORE_GRADING", decisions=decisions)


def grade():
    from unittest.mock import patch
    import fl1887_intake as certifier
    from se1731_panel import confirm_pushed, git

    begin("STAGE3")
    frozen = read(receipt("STAGE1"))["solve"]
    git("fetch", "origin", "main")
    stage = read(receipt("STAGE3_SEARCH"))
    commit = confirm_pushed(receipt("STAGE3_SEARCH"))
    inputs = read(receipt("STAGE3_INPUTS"))["inputs"]
    intake_record = read(receipt("STAGE0"))
    grades = {}
    for tag in frozen["solve_cases"]:
        require(confirm_pushed(receipt("DECISION_" + tag)) == commit, "unpublished decision")
        decision = stage["decisions"][tag]
        status = decision["decision"]["status"]
        if tag.endswith("-shuffle"):
            grades[tag] = dict(status=status, control_pass=status in ("CAPPED", "PROVED_KEYLESS"))
        elif status == "LEGAL_KEY":
            packet = read(source(inputs[tag]["packet"]))
            truth = read(source(intake_record["decks"][tag]["truth"]))
            key = read(source(decision["output"]))["key"]
            with patch.object(certifier, "remaining", lambda: AWAKE_LIMIT - elapsed()):
                grades[tag] = dict(status=status, **certifier.certify(packet, truth, key))
        else:
            grades[tag] = dict(status=status, read=False)
    checkpoint("STAGE3", status="GRADED", commit=commit, grades=grades,
               solver_cpu_seconds=sum(d["timing"]["cpu_seconds"] for d in stage["decisions"].values()))


if __name__ == "__main__":
    setup()
    actions = dict(intake=intake, freeze=freeze, recall=recall_gate, search=search, grade=grade)
    actions[sys.argv[1]]()
