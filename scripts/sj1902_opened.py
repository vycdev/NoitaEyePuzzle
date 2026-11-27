"""Resolve a capped opened membership diagnostic without changing blind decisions."""

from contextlib import ExitStack
import ctypes
from itertools import chain
from math import floor
import sys
from subprocess import run
from time import process_time
from unittest.mock import patch

from pysat.card import ITotalizer
from pysat.solvers import Cadical195
from jm1896_solver import Capped, filtered, inspect_candidate, propagate_prefix, solve
from rc1879_moves import equivalent_row
import sj1902_grade as grade
import sj1902_intake as intake
import sj1902_run as blind
from ft1578_runtime import Child, ROOT, environment, pin, read, verify, write
from se1731_panel import checked, confirm_pushed
from wr1784_rule import bans

receipt = intake.receipt


def find_replay(packet, menus, planted, allowance, initial_gaps=8):
    """Constrain the modeled unsupplied positions to the global edit allowance."""
    started = process_time()
    max_errors = floor(sum(map(len, planted)) * 2 / 100)
    attempts = 0

    def guard():
        if process_time() - started >= allowance or intake.remaining() <= blind.RESERVE:
            raise Capped

    try:
        choices = filtered(packet, menus)
        if any(not row for row in choices):
            return dict(status="NO_QUALIFYING_KEY", method="empty legal domain", attempts=attempts)
        choices, reset, _ = propagate_prefix(packet, choices, guard=guard)
        if choices is None:
            return dict(status="NO_QUALIFYING_KEY", method="prefix refutation", attempts=attempts)
        with Cadical195() as sat, ExitStack() as resources:
            circuit = grade.DistanceFrame(sat, packet, choices, reset, planted)
            total = None

            def extend(lengths):
                nonlocal total
                old = set(circuit.matches)
                for message, end in enumerate(lengths):
                    while circuit.lengths[message] < end:
                        guard()
                        circuit.extend(message, circuit.lengths[message] + 1)
                new = [lit for coord, lit in circuit.matches.items() if coord not in old]
                if new:
                    errors = [-lit for lit in new]
                    if total is None:
                        total = resources.enter_context(ITotalizer(lits=errors, ubound=max_errors,
                                                                   top_id=circuit.top))
                        clauses = total.cnf.clauses
                    else:
                        total.extend(errors, ubound=max_errors, top_id=circuit.top)
                        clauses = total.cnf.clauses[-total.nof_new:] if total.nof_new else []
                    circuit.top = max(circuit.top, total.top_id)
                    for clause in clauses:
                        circuit.add(clause)
                    if len(total.rhs) > max_errors:
                        circuit.add([-total.rhs[max_errors]])
                    sat.set_phases(new)

            initial = []
            for crib in packet["crib"]:
                gaps = [i for i, x in enumerate(crib) if x is None]
                initial.append(gaps[min(initial_gaps, len(gaps)) - 1] + 1 if gaps else len(crib))
            extend(initial)

            while True:
                guard()
                sat.conf_budget(1200)
                outcome = sat.solve_limited()
                if outcome is None:
                    continue
                if outcome is False:
                    return dict(status="NO_QUALIFYING_KEY", method="distance-bounded SAT refutation",
                                attempts=attempts, encoded_lengths=circuit.lengths)
                attempts += 1
                q, rows = circuit.candidate()
                text, failures = inspect_candidate(packet, q, rows)
                lengths = circuit.lengths.copy()
                if any(position is not None for position in failures):
                    for message, position in enumerate(failures):
                        if position is not None:
                            assert position >= lengths[message]
                            lengths[message] = min(len(planted[message]), position + 8)
                    extend(lengths)
                    continue
                differences = [(m, i) for m, line in enumerate(text)
                               for i, got in enumerate(line) if got != planted[m][i]]
                if len(differences) <= max_errors:
                    return dict(status="QUALIFYING_KEY", method="distance-bounded SAT replay",
                                attempts=attempts, key=dict(q=q, T=rows, plaintext=text))
                for m, i in differences[:max_errors + 1]:
                    lengths[m] = max(lengths[m], i + 1)
                assert lengths != circuit.lengths
                extend(lengths)
    except Capped:
        return dict(status="UNKNOWN_AT_OPENED_CAP", attempts=attempts,
                    method="distance-bounded SAT reached opened cap")


def opened_inputs(stage2):
    protocol = read(receipt("PROTOCOL"))
    lift = read(checked(stage2["lift"]))
    for case, digest in lift["decision_digests"].items():
        path = receipt(f"DECISION_{case}")
        assert confirm_pushed(path) == lift["decision_commit"] and pin(path)["sha256"] == digest
    vault_spec = protocol["vaults"]["finnish"]
    vault = ROOT / vault_spec["path"]
    blind.locked(vault)
    vault.chmod(0o400)
    try:
        verify(vault_spec)
        answers = read(vault)
    finally:
        vault.chmod(0)
    return protocol, answers


def fixed_reset_case(case):
    """Try a witness using one changed row and the opened reset deck."""
    intake.begin("STAGE2_FIXED_RESET", blind.RESERVE)
    started = intake.cpu()
    stage2 = read(receipt("STAGE2"))
    protocol, answers = opened_inputs(stage2)
    packet = read(checked(protocol["packets"][case]["packet"]))
    truth = answers[case]["key"]
    spec = read(receipt(f"MENU_{case}"))["choices"]["arms"]["A"]["input"]
    choices = read(checked(spec))
    rows, missing = truth["T"].copy(), []
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    for letter, options in enumerate(choices):
        if rows[letter] in options:
            continue
        substitute = next((row for row in options
                           if equivalent_row(packet, truth | {"T": rows}, letter, row, observed[letter])), None)
        if substitute is None:
            missing.append(letter)
        else:
            rows[letter] = substitute
    scanned, legal, best = 0, 0, None
    if len(missing) == 1:
        letter = missing[0]
        for row in choices[letter]:
            scanned += 1
            rows[letter] = row
            decoded, failed = inspect_candidate(packet, truth["q"], rows)
            if any(position is not None for position in failed):
                continue
            legal += 1
            correct = sum(x == y for actual, expected in zip(decoded, truth["plaintext"], strict=True)
                          for x, y in zip(actual, expected, strict=True))
            if best is None or correct > best[0]:
                best = correct, dict(q=truth["q"], T=rows.copy(), plaintext=decoded)
    result = dict(case=case, unfilled_rows=missing, trials=scanned, legal=legal,
                  best_correct=best[0] if best else None)
    if best and best[0] * 100 >= 98 * 1027:
        certificate = grade.check_a(packet, truth, best[1])
        assert certificate["read"]
        dest = intake.WORK / "witnesses" / f"{case}.fixed-reset.json"
        dest.parent.mkdir(exist_ok=True)
        write(dest, best[1])
        result.update(certificate=certificate, witness=pin(dest))
    intake.checkpoint("STAGE2_FIXED_RESET", "QUALIFYING_KEY" if "certificate" in result else
                      "NO_WITNESS_CONSTRUCTED", cpu_seconds=intake.cpu() - started, **result)


def neighborhood(packet, menus, truth, wrong_rows, allowance):
    """Look for a physically replayable two- or three-row repair after opening."""
    started = intake.elapsed()
    choices, reset, _ = propagate_prefix(packet, filtered(packet, menus))
    assert choices is not None and all(choices)
    if any(not (reset[glyph] & (1 << slot)) for slot, glyph in enumerate(truth["q"])):
        return dict(status="PLANTED_RESET_EXCLUDED", trials=0)
    base, mandatory = truth["T"].copy(), []
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    for x, options in enumerate(choices):
        if base[x] in options:
            continue
        substitute = next((row for row in options
                           if equivalent_row(packet, truth | {"T": base}, x, row, observed[x])), None)
        if substitute is None:
            mandatory.append(x)
        else:
            base[x] = substitute
    if len(mandatory) != 1:
        return dict(status="NO_ONE_ROW_BASE", mandatory=mandatory, trials=0)
    packet_lengths = list(map(len, packet["ciphertext"]))
    source = ROOT / "scripts/sj1902_sparse_replay.cpp"
    library = intake.WORK / "tmp/sparse-replay.dylib"
    run(["clang++", "-O3", "-std=c++17", "-dynamiclib", source, "-o", library], check=True, timeout=60)
    search = ctypes.CDLL(str(library)).sj1902_neighborhood
    word = ctypes.c_int
    ip = ctypes.POINTER(word)
    search.argtypes = [ip] * 6 + [word] + [ip] * 4 + [word, ctypes.c_double, ip,
                                                     ctypes.POINTER(ctypes.c_uint64)]
    search.restype = word

    def ints(values):
        values = list(values)
        return (word * len(values))(*values)

    calls = (
        ints(packet["sites"]), ints(truth["q"]), ints(chain.from_iterable(packet["ciphertext"])),
        ints(-1 if x is None else x for x in chain.from_iterable(packet["crib"])),
        ints(chain.from_iterable(truth["plaintext"])), ints(packet_lengths),
    )

    def trial(released, schedule, error_limit):
        left = max(0, allowance - (intake.elapsed() - started))
        selected = ints([0] * len(released))
        tried = ctypes.c_uint64(0)
        errors = search(
            *calls, error_limit, ints(chain.from_iterable(schedule)), ints(released),
            ints(len(choices[x]) for x in released),
            ints(value for x in released for row in choices[x] for value in row),
            len(released), left, selected, ctypes.byref(tried),
        )
        return errors, list(selected), tried.value

    assert trial([], truth["T"], 0) == (0, [], 1)
    missing, = mandatory
    releases = [x for x in range(len(choices)) if x != missing and len(choices[x]) > 1]
    wrong = [x for x in wrong_rows if x in releases]
    groups = [(missing,)] + [(missing, x) for x in releases]
    groups += [(missing, x, y) for x in wrong for y in releases if x != y]
    details = []
    for released in groups:
        errors, selection, trials = trial(released, base, 20)
        details.append(dict(rows=released, trials=trials, result=errors))
        if errors == -2:
            return dict(status="CAPPED", trials=sum(g["trials"] for g in details), groups=details)
        if errors >= 0:
            rows = base.copy()
            for x, pick in zip(released, selection, strict=True):
                rows[x] = choices[x][pick]
            assert all(row in options for row, options in zip(rows, menus, strict=True))
            decoded, failed = inspect_candidate(packet, truth["q"], rows)
            assert all(i is None for i in failed)
            assert sum(a != b for a, b in zip(chain.from_iterable(decoded),
                                              chain.from_iterable(truth["plaintext"]), strict=True)) == errors
            return dict(status="QUALIFYING_KEY", trials=sum(g["trials"] for g in details), groups=details,
                        key=dict(q=truth["q"], T=rows, plaintext=decoded))
    return dict(status="NO_WITNESS_IN_TESTED_NEIGHBORHOODS", trials=sum(g["trials"] for g in details),
                groups=details)


def final_check(case):
    intake.begin("OPENED_FINAL", 600)
    started = intake.cpu()
    stage2 = read(receipt("STAGE2"))
    protocol, answers = opened_inputs(stage2)
    packet = read(checked(protocol["packets"][case]["packet"]))
    truth = answers[case]["key"]
    menu = read(receipt(f"MENU_{case}"))["choices"]
    rows = read(checked(menu["arms"]["A"]["input"]))
    wrong = stage2["decks"][case]["diagnostic"]["selected_row_grade"]["wrong_letters"]
    neighborhood_run = neighborhood(packet, rows, truth, wrong, min(720, intake.remaining() - 600))
    key = neighborhood_run.pop("key", None)
    intake.checkpoint("OPENED_NEIGHBORHOOD", neighborhood_run["status"], case=case,
                      neighborhood=neighborhood_run, cpu_seconds=intake.cpu() - started)
    if key is None and intake.remaining() > 620:
        result = find_replay(packet, rows, truth["plaintext"], intake.remaining() - 600,
                             initial_gaps=20)
        key = result.pop("key", None)
    elif key is None:
        result = dict(status="UNKNOWN_AT_OPENED_CAP", method="awake time after opened neighborhood checks")
    else:
        result = dict(status="QUALIFYING_KEY", method="opened fixed-reset neighborhood replay")
    if key is not None:
        certificate = grade.check_a(packet, truth, key)
        assert certificate["read"]
        dest = intake.WORK / "witnesses" / f"{case}.final-opened.json"
        dest.parent.mkdir(exist_ok=True)
        write(dest, key)
        result.update(certificate=certificate, witness=pin(dest))
    intake.checkpoint("OPENED_FINAL", "COMPLETE", case=case, result=result,
                      neighborhood=neighborhood_run, cpu_seconds=intake.cpu() - started,
                      vault_relocked=True)


def supervised_final(case):
    """Protect the shared Mac and leave enough awake time for the final push."""
    child = Child("sj1902_opened.py", ("final-check", case),
                  intake.WORK / "logs/final-opened.log", intake.remaining() - 550)
    timing = child.wait()
    if timing["watchdog"]:
        progress = read(receipt("OPENED_NEIGHBORHOOD")) or {}
        method = f"opened work reached its {timing['watchdog']} limit"
        intake.checkpoint("OPENED_FINAL", "RESOURCE_LIMIT", case=case,
                          result=dict(status="UNKNOWN_AT_OPENED_CAP", method=method),
                          neighborhood=progress.get("neighborhood"), cpu_seconds=timing["cpu_seconds"],
                          timing=timing, vault_relocked=True)
        blind.locked(intake.VAULT)
    else:
        assert timing["returncode"] == 0 and receipt("OPENED_FINAL").exists(), timing


def grade_english():
    """Wrap the committed one-deck vault record in the grader's case mapping."""
    initial = receipt("LIFT_ENGLISH_INITIAL")
    write(initial, read(receipt("LIFT_ENGLISH")))
    lift = grade.lift

    def single_deck(panel):
        frozen, decisions, answer = lift(panel)
        assert panel == "english" and set(answer) == {"book", "draw", "key", "master", "shuffle_seed", "windows"}
        return frozen, decisions, {"EN": answer}

    with patch.object(grade, "lift", single_deck):
        grade.grade_panel("english")
    intake.checkpoint("ENGLISH_GRADE_WIRING", "SINGLE_DECK_MAPPING_REPLAYED",
                      first_lift=pin(initial), final_lift=pin(receipt("LIFT_ENGLISH")),
                      stage3=pin(receipt("STAGE3")),
                      correction="The English vault sealed one answer record. The common grader "
                                 "expects a mapping from a deck label to its answer record.")


def main():
    environment(intake.WORK / "tmp")
    if len(sys.argv) == 3 and sys.argv[1] == "fixed-reset":
        return fixed_reset_case(sys.argv[2])
    if len(sys.argv) == 3 and sys.argv[1] == "final-check":
        return final_check(sys.argv[2])
    if len(sys.argv) == 3 and sys.argv[1] == "supervised-final":
        return supervised_final(sys.argv[2])
    if sys.argv[1:] == ["grade-english"]:
        return grade_english()
    stage2 = read(receipt("STAGE2"))
    cases = [case for case, data in stage2["decks"].items() if data["diagnostic"]
             and isinstance(data["diagnostic"]["arm_A"], dict)
             and data["diagnostic"]["arm_A"]["status"] == "UNKNOWN_AT_OPENED_CAP"]
    if not cases:
        return
    intake.begin("STAGE2_OPENED", blind.RESERVE)
    started = intake.cpu()
    protocol, answers = opened_inputs(stage2)
    results = {}
    # Keep one completed conditional English run feasible when it still fits.
    reserve = blind.ENGLISH_MIN + 100 if intake.remaining() >= blind.ENGLISH_MIN + 400 else blind.RESERVE
    for case in cases:
        packet = read(checked(protocol["packets"][case]["packet"]))
        truth = answers[case]["key"]
        menu = read(receipt(f"MENU_{case}"))["choices"]
        rows = read(checked(menu["arms"]["A"]["input"]))
        opened_start = process_time()
        allowance = max(1, min(800, (intake.remaining() - reserve) / (len(cases) - len(results))))
        exact_packet = packet | {"crib": truth["plaintext"]}

        def exact_guard():
            if process_time() - opened_start >= min(60, allowance / 3):
                raise Capped

        with_exact = None
        try:
            with_exact = solve(exact_packet, rows, guard=exact_guard)
        except Capped:
            pass
        exact_status = with_exact["status"] if with_exact else "CAPPED"
        if exact_status == "LEGAL_KEY":
            result = dict(status="QUALIFYING_KEY", method="opened complete-text SAT replay",
                          key=with_exact["key"])
        else:
            result = find_replay(packet, rows, truth["plaintext"],
                                 max(1, allowance - (process_time() - opened_start)))
        key = result.pop("key", None)
        if key is not None:
            certificate = grade.check_a(packet, truth, key)
            assert certificate["read"]
            destination = intake.WORK / "witnesses" / f"{case}.supplemental.json"
            destination.parent.mkdir(exist_ok=True)
            write(destination, key)
            result.update(certificate=certificate, witness=pin(destination))
        results[case] = result | {"exact_text_status": exact_status, "allowance_cpu_seconds": allowance,
                                 "cpu_seconds": process_time() - opened_start}
    intake.checkpoint("STAGE2_OPENED", "COMPLETE", results=results,
                      cpu_seconds=intake.cpu() - started, vault_relocked=True)


if __name__ == "__main__":
    main()
