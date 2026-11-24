"""Run the frozen 83-card proposer and four-phase reader on opened 840-letter puzzles."""

from ctypes import byref, c_int
from pathlib import Path
import secrets
import stat
import sys
import time

from fp1737_checks import OUT, WORK, checkpoint, deadline, pre_read
from fp1737_propose import configure, start_args
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
from ji1728_run import V3_ORDER, choose, legacy_cap, proposal_row
from se1731_panel import PROTOCOL, checked, confirm_pushed, git, publish
import sh1723_run as frozen

CUTS = (78, 81, 96, 81, 114, 102, 97, 98, 93)
assert sum(CUTS) == 840
ORDER = ("en840", "fi840", "en840-shuffle")
STARTS = (16, 17, 18, *V3_ORDER)
SOURCES = {
    "en": ROOT / "results/near_class_recovery_gate_20261025/generated/sources/pg1342.txt",
    "fi": ROOT / "results/near_class_recovery_gate_20261025/generated/sources/pg13920.txt",
}
CLOSEOUT = 360


def opened_rule():
    from sd1716_packets import source_info

    path = OUT / "OPENED_RULE.json"
    if path.exists():
        previous = read(path)
        checked(previous["opened_runner"])
        return previous, confirm_pushed(path)
    stage1 = read(OUT / "STAGE1.json")
    assert stage1["status"] in {"PASS", "DID_NOT_PASS"}
    checkpoint("STAGE2_START", status="RUNNING", free_bytes=free_disk())
    rule = dict(status="FROZEN_BEFORE_DRAW", cases=ORDER, cipher="L1249", cards=83,
                cuts=CUTS, supplied=840, total=1027,
                shuffle="Protected hidden-cell shuffle of the English plant.",
                source_pins={tag: source_info(source)[1] for tag, source in SOURCES.items()},
                source_holdout="Both books differ from the 1728 training and practice books.",
                generator=pin(ROOT / "scripts/sd1716_packets.py"),
                geometry=read(PROTOCOL)["framing"]["geometry"],
                prior_protocol=pin(PROTOCOL),
                cutoff=pin(OUT / "PREREAD_CUTOFF.json"), stage1=pin(OUT / "STAGE1.json"),
                proposal_mode="fast" if stage1["status"] == "PASS" else "benchmark",
                start_order=STARTS, proposal_cpu=2242, read_cpu=1500, phase_caps=frozen.PHASE_CAPS,
                plant_minimum_correct=1007, required_messages=9, both_plants_required=True,
                required_shuffle_witnesses=0, cutoff_scope="report only",
                opened_runner=pin(Path(__file__).resolve()),
                proposal_runner=pin(ROOT / "scripts/fp1737_propose.py"))
    write(path, rule)
    paths = [path, OUT / "STAGE2_START.json", OUT / "STAGE1.json", Path(__file__).resolve(),
             ROOT / ".gitignore", *(ROOT / f"scripts/{name}" for name in
             ("fp1737_propose.py", "fp1737_compare.py", "fp1737_native.py", "fp1737_kernels.cpp",
              "fp1737_rank.cpp", "fp1737_unit.py"))]
    return rule, publish("Freeze the opened 83-card puzzle trial at 840 letters", paths)[path.name]


def make_case(tag, source, seeds):
    from nj1606_common import mask, replay
    from sd1716_packets import plant

    packet, answer = plant(tag, source, *seeds)
    packet = mask(packet, CUTS)
    assert [sum(x is not None for x in body) for body in packet["crib"]] == list(CUTS)
    replay(packet, answer, "L1249")
    return packet, answer


def make_shuffle(plant, seed):
    from h43_1607_packets import shuffle_checks
    from nj1606_common import protected_positions, shuffle

    protected = protected_positions()
    packet, evidence = shuffle(plant, CUTS, protected, seed)
    changed = shuffle_checks(plant, packet, CUTS, protected, evidence)
    assert changed > 0
    return packet, changed


def draw_opened(rule, freeze, regenerate=False):
    from ji1728_fresh import export
    from nj1606_common import check_packet

    ledger = OUT / "STAGE2_INPUTS.json"
    recorded = read(ledger)
    if recorded and not regenerate:
        return recorded
    directory = WORK / ("regenerated" if regenerate else "opened")
    solver, evaluator = (directory / part for part in ("solver", "evaluator"))
    solver.mkdir(parents=True, exist_ok=True)
    evaluator.mkdir(mode=0o700, parents=True, exist_ok=True)
    inputs, answers, seeds = {}, {}, {}
    for tag in ORDER[:2]:
        assert regenerate or awake() < deadline() - CLOSEOUT
        seeds[tag] = recorded["seeds"][tag] if regenerate else (secrets.randbits(63), secrets.randbits(64))
        packet, answer = make_case(tag, checked(rule["source_pins"][tag[:2]]["source"]), seeds[tag])
        check_packet(packet, 83)
        path, root = export(tag, packet, solver)
        inputs[tag] = dict(packet=pin(path), root=pin(root))
        answer_path = evaluator / f"{tag}.answer.json"
        write(answer_path, answer)
        answers[tag] = pin(answer_path)
        if tag == ORDER[0]:
            seeds[ORDER[2]] = recorded["seeds"][ORDER[2]] if regenerate else secrets.randbits(64)
            null, changed = make_shuffle(packet, seeds[ORDER[2]])
            check_packet(null, 83)
            path, root = export(ORDER[2], null, solver)
            inputs[ORDER[2]] = dict(packet=pin(path), root=pin(root))
    if regenerate:
        for actual, expected in ((inputs, recorded["inputs"]), (answers, recorded["opened_answers"])):
            for tag, value in actual.items():
                pairs = ((value, expected[tag]),) if "sha256" in value else (
                    (spec, expected[tag][name]) for name, spec in value.items())
                for candidate, original in pairs:
                    assert candidate["sha256"] == original["sha256"]
        return recorded
    checkpoint("STAGE2_INPUTS", status="GENERATED", rule_commit=freeze, inputs=inputs,
               opened_answers=answers, seeds=seeds, shuffled_cells=changed,
               regeneration="python -B scripts/fp1737_opened.py regenerate")
    return read(ledger)


def oracle(packet, guess, answer, soft):
    import numpy as np

    from ji1728_precheck import ARCHIVE
    from ss1686_moves import prefix_hits
    import wt1694_solver as original

    original.BINARY = ARCHIVE / "assets/rank.dylib"
    rank = original.NativeRanking().rank
    n, a = packet["n"], packet["a"]
    readers = np.asarray(packet["sites"], dtype=np.intc)
    used = sorted({x for body in answer["plaintext"] for x in body[:-1] if x})
    supplied = {x for body in packet["crib"] for x, following in zip(body, body[1:])
                if following is not None and x}
    wrong_names = [i for i, (x, y) in enumerate(zip(guess["q"], answer["q"], strict=True)) if x != y]
    wrong_rows = [x for x in used if guess["T"][x] != answer["T"][x]]
    detail = []
    with np.load(soft, allow_pickle=False) as archive:
        for x in wrong_rows:
            target = answer["T"][x]
            stored = guess["rankings"][x]
            count = c_int()
            score_rank = rank(n, x, readers, a, np.ascontiguousarray(archive["moves"][x]),
                              0, 2, 0, np.asarray(target, dtype=np.intc), np.empty(0, dtype=np.intc),
                              byref(count))
            assert 1 <= score_rank <= count.value == guess["menu_counts"][x]
            detail.append(dict(letter=x, supplied=x in supplied, in_menu=target in stored,
                               stored_rank=stored.index(target) + 1 if target in stored else None,
                               v4_rank=score_rank, native_menu_size=count.value))
    return dict(wrong_reset_slots=wrong_names, wrong_reset_names=len(wrong_names),
                wrong_used_rows=len(wrong_rows), total_used_rows=len(used),
                absent_planted_rows=sum(not row["in_menu"] for row in detail), rows=detail,
                supplied_replays=dict(proposal=prefix_hits(packet, guess),
                                      names_fixed=prefix_hits(packet, guess | {"q": answer["q"]}),
                                      rows_fixed=prefix_hits(packet, guess | {"T": answer["T"]}),
                                      both_fixed=prefix_hits(packet, answer)))


def partial_accuracy(packet, guess, answer, lengths):
    """Count correct guessed letters in the report-only pre-read."""
    n = packet["n"]
    readers = {site: x for x, site in enumerate(packet["sites"])}
    pulls = [[(old + 1) % n for old in row] for row in guess["T"]]
    correct, visited, longest = 0, 0, 0
    for expected, crib, cipher, limit in zip(answer["plaintext"], packet["crib"],
                                             packet["ciphertext"], lengths, strict=True):
        deck, reached, run = guess["q"].copy(), 0, 0
        for truth, known, glyph in zip(expected, crib, cipher, strict=True):
            if known is None:
                if reached == limit:
                    break
                x = readers[deck.index(glyph)]
                reached += 1
                correct += x == truth
                run = run + 1 if x == truth else 0
                longest = max(longest, run)
            else:
                x = known
            deck = [deck[i] for i in pulls[x]]
        assert reached == limit
        visited += reached
    return dict(correct_hidden_letters=correct, decoded_hidden_letters=visited,
                longest_consecutive_correct_hidden=longest)


class Opened:
    def __init__(self, rule, intake):
        self.rule = rule
        self.intake = intake
        self.directory = WORK / "opened" / "workers"
        configure(self.directory)
        self.end = deadline() - CLOSEOUT
        self.pairs = {tag: tuple(checked(intake["inputs"][tag][k]) for k in ("packet", "root"))
                      for tag in ORDER}
        self.states = {tag: read(self.directory / f"{tag}.progress.json") or dict(starts=[], cpu_seconds=0)
                       for tag in ORDER}
        self.active = {}
        self.front = 0
        frozen.wait = self.wait_reader

    def save(self, tag):
        write(self.directory / f"{tag}.progress.json", self.states[tag])

    def collect(self, tag, output, index, timing):
        state = self.states[tag]
        row = proposal_row(self.pairs[tag][0], output, index, timing)
        if timing["status"] == "ERROR":
            raise RuntimeError((ROOT / timing["log"]["path"]).read_text())
        if timing["status"] == "SESSION_LIMIT":
            return
        assert timing["status"] in {"FINISHED", "CPU_CAP", "MEMORY_CAP"}, timing
        trace = output.with_suffix(".trace.json")
        if trace.exists():
            row["trace"] = pin(trace)
        state["starts"].append(row)
        state["cpu_seconds"] += timing["cpu_seconds"]
        self.save(tag)
        print(tag, "start", index, timing["status"], timing["cpu_seconds"], row.get("hits"), flush=True)

    def select(self, tag):
        state = self.states[tag]
        state["selection"] = choose(state["starts"])
        packet, guess = read(self.pairs[tag][0]), read(checked(state["selection"]["proposal"]))
        state["pre_read"] = pre_read(packet, guess)
        self.save(tag)
        checkpoint("PROPOSALS_" + tag, status="SELECTED", **state)

    def pump(self, slots):
        for tag, (worker, output, index) in list(self.active.items()):
            done = worker.poll(awake() >= self.end)
            if done is not None:
                del self.active[tag]
                self.collect(tag, output, index, done)
        if awake() >= self.end:
            return
        for tag in ORDER[self.front:self.front + 2]:
            if len(self.active) >= slots:
                break
            if tag in self.active:
                continue
            state = self.states[tag]
            if "selection" in state:
                continue
            if len(state["starts"]) == len(STARTS):
                self.select(tag)
                continue
            index = STARTS[len(state["starts"])]
            cap = (95 if index < 18 else 125) if index >= 16 else legacy_cap(state["cpu_seconds"], index)
            if cap <= 0:
                self.select(tag)
                continue
            output = self.directory / f"{tag}-v4-start{index:02}.json"
            args = start_args(self.pairs[tag], state, output, index, cap)
            mode = self.rule["proposal_mode"]
            self.active[tag] = frozen.Worker(output.stem, mode, cap, args), output, index

    def wait_reader(self, worker, end):
        try:
            while True:
                result = worker.poll(awake() >= end)
                if result is not None:
                    return result
                self.pump(1)
                time.sleep(.5)
        finally:
            if worker.child.returncode is None:
                worker.poll(True)

    def run(self):
        from se1736_grade import assess

        decisions = {}
        try:
            for self.front, tag in enumerate(ORDER):
                path = OUT / f"DECISION_{tag}.json"
                if path.exists():
                    decisions[tag] = read(path)
                    continue
                state = self.states[tag]
                while "selection" not in state and awake() < self.end:
                    self.pump(2)
                    time.sleep(.5)
                if awake() >= self.end:
                    break
                selected = state["selection"]
                assert len(self.active) <= 1
                result = frozen.read_case(tag, 1, self.pairs[tag], selected)
                if result is None:
                    break
                result.update(supplied_replay=selected["hits"], pre_read=state["pre_read"],
                              proposal_cpu_seconds=round(state["cpu_seconds"], 6),
                              selected_start=selected["index"], selected_proposal=selected["proposal"],
                              selected_soft=selected["soft"])
                if tag.endswith("-shuffle"):
                    result.update(correct=None, keyless=result["witness"] is None)
                else:
                    answer = read(checked(self.intake["opened_answers"][tag]))
                    packet = read(self.pairs[tag][0])
                    if result["witness"] is None:
                        result.update(correct=None, qualifies=False)
                    else:
                        grade = assess(packet, answer, read(checked(result["witness"])))
                        result.update(grade=grade, correct=grade["correct"], qualifies=grade["qualifies"])
                    if not result["qualifies"]:
                        guess = read(checked(selected["proposal"]))
                        result["oracle"] = oracle(packet, guess, answer, checked(selected["soft"]))
                        result["partial_accuracy"] = partial_accuracy(
                            packet, guess, answer, state["pre_read"]["hidden_lengths"])
                checkpoint(path.stem, case=tag, **result)
                decisions[tag] = read(path)
        finally:
            for worker, _, _ in self.active.values():
                worker.poll(True)
        complete = len(decisions) == len(ORDER)
        passes = complete and all(decisions[t]["qualifies"] for t in ORDER[:2]) and decisions[ORDER[2]]["keyless"]
        checkpoint("STAGE2", status="PASS" if passes else "DID_NOT_PASS" if complete else "TIME_LIMIT",
                   cases={tag: pin(OUT / f"DECISION_{tag}.json") for tag in decisions},
                   pending=[tag for tag in ORDER if tag not in decisions])


def seal(rule, rule_commit):
    from ji1728_fresh import export
    from sh1723_run import lock_check

    stage1, stage2 = (read(OUT / f"STAGE{i}.json") for i in (1, 2))
    checkpoint("STAGE3_START", status="CHECKING", free_bytes=free_disk())
    if stage1["status"] != "PASS" or stage2["status"] != "PASS":
        checkpoint("STAGE3", status="NOT_ADMITTED", stage1=stage1["status"], stage2=stage2["status"])
        return
    inputs, answers = {}, {}
    plants = ("en0", "fi0", "en1", "fi1")
    order = ("en0", "fi-shuffle", "fi0", "en-shuffle", "en1", "fi1")
    solver, vault = (WORK / "sealed840" / part for part in ("solver", "evaluator"))
    solver.mkdir(parents=True, exist_ok=True)
    vault.mkdir(mode=0o700, parents=True, exist_ok=True)
    for tag in plants:
        assert awake() < deadline() - CLOSEOUT
        seeds = (secrets.randbits(63), secrets.randbits(64))
        packet, answer = make_case(tag, checked(rule["source_pins"][tag[:2]]["source"]), seeds)
        path, root = export(tag, packet, solver)
        inputs[tag] = dict(packet=pin(path), root=pin(root))
        target = vault / f"{tag}.answer.json"
        write(target, answer)
        answers[tag] = pin(target)
        target.chmod(0)
        if tag.endswith("0"):
            label = tag[:2] + "-shuffle"
            packet, _ = make_shuffle(packet, secrets.randbits(64))
            path, root = export(label, packet, solver)
            inputs[label] = dict(packet=pin(path), root=pin(root))
    lock_check(answers)
    assert set(order) == set(inputs)
    reads = [read(checked(spec)) for spec in stage2["cases"].values()]
    mean_proposal = sum(row["proposal_cpu_seconds"] for row in reads) / len(reads)
    checkpoint("SEALED_840", status="SEALED_BEFORE_SOLVER_RUN", rule_commit=rule_commit,
               inputs=inputs, answer_commitments=answers, order=order,
               proposal_budget=stage1["work_budget"], read_budget_cpu=1500, phase_caps=frozen.PHASE_CAPS,
               qualification=dict(plants=4, minimum_passing=3, correct_letters=1007,
                                  same_ciphertext=True, silent_shuffles=2),
               fast_panel_proposal_estimated_cpu_s=round(6 * mean_proposal, 2),
               approximate_one_session_awake_s=round(3 * mean_proposal + 9000, 2),
               solver_runs=0, answer_reopens=0, answer_mode=oct(stat.S_IMODE(target.stat().st_mode)))
    path = OUT / "SEALED_840.json"
    commit = publish("Commit the sealed 83-card 840-letter puzzle panel", [path])[path.name]
    checkpoint("STAGE3", status="PUSHED", commitment=pin(path), commit=commit)


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    git("fetch", "origin", "main")
    confirm_pushed(OUT / "PREREAD_CUTOFF.json")
    rule, commit = opened_rule()
    if sys.argv[1:] == ["regenerate"]:
        draw_opened(rule, commit, regenerate=True)
    else:
        assert not sys.argv[1:] and awake() < deadline()
        if not (OUT / "STAGE2.json").exists():
            Opened(rule, draw_opened(rule, commit)).run()
        seal(rule, commit)
