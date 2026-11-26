"""Run the archived W4 panel before any answers enter the evaluator."""

from dataclasses import dataclass
from pathlib import Path
from time import process_time

from ft1578_runtime import pin, read, write
from hw1772_packets import matched_shuffle
from ls1812_checks import FLOOR, LIBRARY, NONADJ, OLD, former_missing, reach
from ls1812_rows import RowList
from ls1812_run import OUT, ROOT, WORK, begin, checkpoint, remaining
from rg1797_rows import observations
from se1731_panel import checked, confirm_pushed
from sp1710_run import make_first
from sw1777_integrity import good_worker
from wr1784_checks import grade

DEV_BUDGET = 1500
SEARCH_BUDGET = 1475
# Put the longest expected reads first. Short regressions can run after
# the fourth cap while the other worker starts the fifth.
MISSES = ("en600-floor", "en720-floor", "en720-nonadj")
CONTROLS = ("shuffle600-floor", "shuffle720-nonadj")
REGRESSIONS = ("fi600-floor", "fi720-nonadj")
ORDER = MISSES + CONTROLS + REGRESSIONS
SHUFFLE_SEEDS = dict(zip(CONTROLS, (1812096101, 1812100101), strict=True))


@dataclass(frozen=True)
class Archived:
    directory: Path
    tag: str
    inputs: str
    seal: str
    proposal_log: str
    answers: str

    def answer(self):
        return read(checked(read(self.directory / f"{self.seal}.json")[self.answers][self.tag]))

    def reader_files(self, runner):
        decision_path = self.directory / f"DECISION_{self.tag}.json"
        inputs_path = self.directory / f"{self.inputs}.json"
        assert confirm_pushed(decision_path) and confirm_pushed(inputs_path)
        selection = read(decision_path)["selection"]
        item = read(inputs_path)["inputs"][self.tag]
        assert item["packet"] == read(decision_path)["packet"]
        packet, root = map(checked, (item["packet"], item["domains"]))
        generated = ROOT / "generated" / self.directory.name.rsplit("_2026", 1)[0]
        rows = read(generated / "solve" / f"{self.proposal_log}.json")[self.tag]
        assert len(rows) == 19 and runner.choose(rows.values()) == selection
        paths = [checked(rows[str(x)]["proposal"]) for x in runner.STARTS]
        return packet, root, selection, paths


ARCHIVE = {
    "en600-floor": Archived(OLD, "opened-en0", "OPENED_INPUTS", "OPENED_PACKETS",
                            "proposals-opened", "answers"),
    "en720-floor": Archived(FLOOR, "floor-en0", "PANEL720_INPUTS", "FLOOR_SEALED",
                            "proposals-720", "answer_commitments"),
    "en720-nonadj": Archived(NONADJ, "pilot-en", "PILOT_INPUTS", "PILOT_PACKETS",
                             "proposals-pilot", "answer_commitments"),
    "fi600-floor": Archived(OLD, "opened-fi0", "OPENED_INPUTS", "OPENED_PACKETS",
                            "proposals-opened", "answers"),
    "fi720-nonadj": Archived(NONADJ, "pilot-fi", "PILOT_INPUTS", "PILOT_PACKETS",
                             "proposals-pilot", "answer_commitments"),
}


def shuffle_files(tag, seed, files):
    packet, root, selection, paths = files
    body = read(packet)
    cuts = [sum(x is not None for x in line) for line in body["crib"]]
    shuffled, meta = matched_shuffle(body, cuts, seed)
    assert all(old[:cut] == new[:cut] for old, new, cut in
               zip(body["ciphertext"], shuffled["ciphertext"], cuts, strict=True))
    packet = WORK / "inputs" / f"{tag}.packet.json"
    write(packet, shuffled)
    return (packet, root, selection, paths), meta


def launch(runner, tag, files, budget):
    packet, root, selection, paths = files
    first = WORK / "solve" / f"{tag}.first.json"
    make_first(read(checked(selection["proposal"])), checked(selection["soft"]), first)
    manifest = first.with_suffix(".manifest.json")
    write(manifest, dict(menus=list(map(str, paths)), reader_cpu=budget, concluded=[]))
    return runner.exact_job(tag, "lazy", packet, root, first, manifest, budget)


def decision(runner, tag, files, job, output, timing):
    packet = files[0]
    good_worker(timing)
    raw = read(output) or {}
    if timing["status"] == "SESSION_LIMIT":
        record = dict(status="AWAKE_CAP", witness=None, reader_cpu_seconds=timing["cpu_seconds"],
                      timing=timing, replay=None)
    else:
        record = runner.result(job, output, timing, packet)
    # Preserve physical certificates for terminals, and the progress seen at a cap.
    record.update(packet=pin(packet), windows=raw.get("suffix_windows", 0),
                  prefix_cuts=raw.get("prefix_failures", 0),
                  rows_released=raw.get("released", []), rare=raw.get("rare", []),
                  rare_arcs_in_windows=raw.get("rare_arcs_in_windows", []),
                  forced_hidden_rare=raw.get("forced_hidden_rare", {}),
                  windows_by_message=raw.get("windows_by_message", {}),
                  candidates=raw.get("candidates", 0), baseline=raw.get("baseline"),
                  evaluator_files_read_by_solver=0)
    candidate_path = output.with_suffix(".candidate.json")
    if candidate_path.exists():
        record["last_candidate"] = pin(candidate_path)
    checkpoint(f"DEV_{tag}", **record)
    return record


def qualify(record, answer=None):
    if record["witness"]:
        if answer is None:
            return dict(status="KEY_FOUND")
        cert = grade(read(checked(record["packet"])), read(checked(record["witness"])), answer)
        return dict(status="PASS" if cert["qualifies"] else "MISS", certificate=cert)
    if answer is None:
        return dict(status="KEYLESS" if record["status"] == "PROVED_KEYLESS" else "UNRESOLVED")
    return dict(status="MISS", certificate=None)


def oracle_split(native, spec, files, record, planted):
    start = process_time()
    packet = read(files[0])
    guess = read(checked(files[2]["proposal"]))["T"]
    found = read(checked(record["last_candidate"]))["T"] if record.get("last_candidate") else guess
    rare = set(record["rare"])
    common = set(range(packet["a"])) - rare
    targets = former_missing(spec.directory, spec.tag)
    # Only the common rows change between these two arms. All non-target
    # rare rows are ideal in both arms. Reset names are inferred independently.
    companions = [found[x] if x in common else row for x, row in enumerate(planted["T"])]
    frozen = lambda moves: observations(packet, {x: moves[x] for x in common})[3:]
    fixed_true, conflicts_true = frozen(planted["T"])
    fixed_found, conflicts_found = frozen(found)
    truth = reach(native, packet, planted, planted["T"], targets, .8)
    selected = reach(native, packet, planted, companions, targets, .8)
    return dict(oracle_common_wrong=[], found_common_wrong=sorted(x for x in common
                                                                 if found[x] != planted["T"][x]),
                true_common_held=truth, found_common_held=selected, rare_rows=sorted(rare),
                targets=targets, reset_names_supplied=0,
                common_only_prefix=dict(true_reads=fixed_true, true_conflicts=conflicts_true,
                                        found_reads=fixed_found, found_conflicts=conflicts_found),
                common_in_both_arms="The one target row is free, other rare rows are planted.",
                cpu_seconds=round(process_time() - start, 6))


def stage2(runner, runtime):
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    begin(2)
    files = {tag: spec.reader_files(runner) for tag, spec in ARCHIVE.items()}
    shuffles = {}
    for tag, source in zip(CONTROLS, (MISSES[0], MISSES[2]), strict=True):
        files[tag], shuffles[tag] = shuffle_files(tag, SHUFFLE_SEEDS[tag], files[source])
    checkpoint("DEV_PROTOCOL", status="FROZEN_BEFORE_SEARCH", method_changes=[],
               order=ORDER, budget_cpu_seconds=DEV_BUDGET, search_ceiling_cpu_seconds=SEARCH_BUDGET,
               rules=dict(misses_min=2, regressions_min=2, required_keyless_controls=2,
                          caps_are_unresolved=True, min_correct_letters=1007, exact_messages=9),
               shuffles=shuffles, rare="At most five supplied occurrences, plus the three least frequent",
               inputs={tag: dict(packet=pin(v[0]), root=pin(v[1]), proposal=v[2]["proposal"],
                                 all_menus=[pin(p) for p in v[3]]) for tag, v in sorted(files.items())},
               code=[pin(p) for p in sorted((ROOT / "scripts").glob("ls1812_*"))])
    decisions = {}

    def submit(tag):
        return launch(runner, tag, files[tag], SEARCH_BUDGET)

    def collect(tag, job, args, timing):
        decisions[tag] = decision(runner, tag, files[tag], job, args[0], timing)

    runner.collect_parallel(ORDER, submit, collect, workers=2)
    checkpoint("DEV_BLIND_DECISIONS_COMPLETE", status="COMPLETE",
               decisions={tag: pin(OUT / f"DEV_{tag}.json") for tag in ORDER})
    grade_completed(runner, files)


def grade_completed(runner, files=None):
    seal = read(OUT / "DEV_BLIND_DECISIONS_COMPLETE.json")
    assert seal and seal["status"] == "COMPLETE" and set(seal["decisions"]) == set(ORDER)
    decisions = {tag: read(checked(spec)) for tag, spec in seal["decisions"].items()}
    # Answer reads are confined to this post-decision evaluator.
    grades = {}
    native = RowList(LIBRARY)
    for tag in ORDER:
        archive = ARCHIVE.get(tag)
        answer = archive.answer() if archive else None
        grades[tag] = qualify(decisions[tag], answer)
        if tag in MISSES and grades[tag]["status"] != "PASS":
            existing = read(OUT / f"SPLIT_{tag}.json")
            if existing is not None and existing["status"] == "COMPLETE":
                continue
            if remaining() > 30:
                inputs = files[tag] if files is not None else archive.reader_files(runner)
                split = oracle_split(native, archive, inputs, decisions[tag], answer)
                assert decisions[tag]["reader_cpu_seconds"] + split["cpu_seconds"] <= DEV_BUDGET
                checkpoint(f"SPLIT_{tag}", status="COMPLETE", **split)
            else:
                checkpoint(f"SPLIT_{tag}", status="AWAKE_CAP",
                           blocker="Stage 2 remaining awake time under 30 seconds.")
    passed = sum(grades[tag]["status"] == "PASS" for tag in MISSES) >= 2
    regressions = all(grades[tag]["status"] == "PASS" for tag in REGRESSIONS)
    controls = all(grades[tag]["status"] == "KEYLESS" for tag in CONTROLS)
    checkpoint("STAGE2", status="PASS" if passed and regressions and controls else "FAIL",
               gates=dict(misses=passed, regressions=regressions, matched_shuffles=controls),
               grades=grades, cases={tag: dict(status=decisions[tag]["status"],
                                              cpu_seconds=decisions[tag]["reader_cpu_seconds"],
                                              windows=decisions[tag]["windows"],
                                              rows_released=decisions[tag]["rows_released"],
                                              rare_arcs_in_windows=decisions[tag]["rare_arcs_in_windows"],
                                              forced_hidden_rare=decisions[tag]["forced_hidden_rare"])
                                     for tag in ORDER})
    if not (passed and regressions and controls):
        checkpoint("STAGE3", status="GATED", pilot_draws=0, pilot_readers=0,
                   sealed_packets=0, blocker="Stage 2 recovery and control gate did not pass.")
