"""Resume the frozen prefix puzzle search after blocking a replay class."""

from collections import defaultdict
from functools import partial
import json
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
import sys
from time import process_time
from unittest.mock import patch

import ff1926_run as reader
import pf1937_release as release
from cd1917_intake import audit
from cd1917_run import wire
from ft1578_runtime import ROOT, awake, free_disk, pin, read, verify
from jm1896_solver import Capped, inspect_candidate, filtered
from mh1945_intake import ARCHIVE, LANE, OUT, PILOT, begin, checkpoint, deadline_guard, folder, inputs, scope

CLASS_CAP = 64
CASE_CPU = 540
PROFILE_CPU = 20


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_stime + children.ru_utime


class ReplayCircuit(release.ReleaseCircuit):
    """Remember the existing selectors for withheld letters in the frozen circuit."""

    keep_reset = True

    def __init__(self, *args):
        self.letters = {}
        super().__init__(*args)

    def extend(self, message, length):
        for tick in range(self.lengths[message], length):
            super().extend(message, tick + 1)
            selector, known = self.previous[message]
            if known is None:
                self.letters[message, tick] = selector

    def block_replay(self, key, guard):
        # Step 1878 compares move schedules at the same reset and decoded text.
        # Include each withheld letter so that changes to unobserved moves do
        # not consume a rank. The new clauses leave the first solve untouched.
        choices = []
        for m, line in enumerate(self.packet["crib"]):
            hidden = [t for t, letter in enumerate(line) if letter is None]
            if hidden:
                guard()
                self.extend(m, hidden[-1] + 1)
                choices.extend(-self.letters[m, t][key["plaintext"][m][t]] for t in hidden)
        if self.keep_reset:
            for slot, values in enumerate(self.reset_selectors):
                choices.append(-next(lit for glyph, lit in values if glyph == key["q"][slot]))
        self.add(choices)


class TextCircuit(ReplayCircuit):
    """Collapse clipped plaintext even when there are several reset states."""

    keep_reset = False


def replay_classes(circuit, first, guard):
    """Keep the exact SAT state and the frozen lazy replay-refinement order."""
    packet = circuit.packet
    key = first
    while True:
        yield key
        circuit.block_replay(key, guard)
        while True:
            if not release.limited(circuit.solver, list(circuit.observations), guard):
                return
            q, moves = circuit.candidate()
            text, failed = inspect_candidate(packet, q, moves)
            if all(t is None for t in failed):
                key = dict(q=q, T=moves, plaintext=text)
                audit(packet, key)
                break
            for m, tick in enumerate(failed):
                if tick is not None:
                    guard()
                    assert circuit.lengths[m] <= tick
                    circuit.extend(m, min(len(packet["crib"][m]), tick + release.EXTENSION))


def propagate_full(packet, key, fixed, label, end):
    """Run the unchanged profile with the certified rows and this reset."""
    free_disk()
    with scope():
        result, _ = reader.native("profile", packet, key["q"], reader.modes(packet, fixed),
                                  label, PROFILE_CPU, end)
    # Only the row counts are needed for this experiment.
    for row in result["rows"]:
        if "set" in row:
            (ROOT / row["set"]["path"]).unlink()
    first = result["status"]
    if any(row["count"] == 0 and row["anchors"] for row in result["rows"]):
        # With a cap on a row, an empty partial file is not a refutation.
        first = "EMPTY_ROW" if first == "COMPLETE" else first
    return dict(status=first, cpu_seconds=result["cpu_seconds"], wire=result["wire"],
                empty_rows=[row["row"] for row in result["rows"] if row["count"] == 0])


def archived(tag):
    label = "DEV_D4" if tag == "D4" else f"HELD_{tag}"
    old = read(ARCHIVE / f"{label}.json")
    trace = old["trace"]
    verify(trace, LANE / trace["path"])
    trace = read(LANE / trace["path"])
    rung, = old["rungs"]
    assert rung["released"] == [] and rung["prefix_lengths"] == [PILOT[tag]] * 9
    assert trace["backbone"]["status"] == "COMPLETE"
    return trace["backbone"]["rows"], trace["profile"]["wire"]


def enumerate_case(tag, end, circuit_type=ReplayCircuit, work="pilot", cap=CASE_CPU):
    deadline_guard(end)
    free_disk()
    start = cpu()
    path = folder(work) / f"{tag}.jsonl"
    fixed_rows, expected_wire = archived(tag)
    packet, menu = inputs(tag)
    seen = set()
    profiles = {}
    row_values = defaultdict(set)
    slot_values = defaultdict(set)
    native_cpu = 0.0
    state = "EXHAUSTED"

    def guard():
        deadline_guard(end)
        if cpu() - start >= cap:
            raise Capped("Case CPU limit")

    try:
        with patch.object(release, "ReleaseCircuit", circuit_type), path.open("w") as stream:
            clipped = release.clipped(packet, PILOT[tag])

            choices = filtered(clipped, menu)
            for x, row in [(0, list(range(clipped["n"]))), *clipped["moves"]]:
                assert row in choices[x], x
                choices[x] = [row]
            with release.exact_prefix(clipped, choices, set(), guard) as (key, circuit, stats):
                assert key is not None, stats
                first_prefix_cpu = cpu() - start
                for index, key in enumerate(replay_classes(circuit, key, guard), 1):
                    reset = tuple(key["q"])
                    text = tuple(map(tuple, key["plaintext"]))
                    signature = (reset, text) if circuit_type.keep_reset else text
                    assert signature not in seen
                    seen.add(signature)
                    for x, row in enumerate(key["T"]):
                        row_values[x].add(tuple(row))
                    for p, glyph in enumerate(reset):
                        slot_values[p].add(glyph)
                    fixed = {x: key["T"][x] for x in fixed_rows}
                    handoff = reset, tuple((x, tuple(move)) for x, move in fixed.items())
                    if index == 1:
                        first_wire = path.with_suffix(".first.txt")
                        wire(first_wire, packet, key["q"], reader.modes(packet, fixed))
                        verify(expected_wire, first_wire)
                    if handoff not in profiles:
                        result = propagate_full(packet, key, fixed, f"{work}_{tag}_{index}_profile", end)
                        profiles[handoff] = result
                        native_cpu += result["cpu_seconds"]
                    result = profiles[handoff]
                    stream.write(json.dumps(dict(rank=index, **key, fixed_rows=fixed_rows,
                                                 first_propagation=result)) + "\n")
                    stream.flush()
                    if index == CLASS_CAP:
                        state = "CLASS_CAP"
                        break
                    guard()
    except (Capped, subprocess.TimeoutExpired) as error:
        state = f"CAPPED: {error}"
    distinct_texts = len({replay for _, replay in seen}) if circuit_type.keep_reset else len(seen)
    return dict(status=state, count=sum(1 for _ in path.open()), handoffs=len(profiles),
                distinct_prefix_texts=distinct_texts, fixed_rows=fixed_rows,
                varying_move_rows={x: len(rows) for x, rows in row_values.items() if len(rows) > 1},
                varying_reset_slots=[p for p, glyphs in sorted(slot_values.items()) if len(glyphs) > 1],
                first_prefix_cpu_seconds=round(first_prefix_cpu, 6) if seen else None,
                solver_cpu_seconds=round(cpu() - start, 6),
                native_profile_cpu_seconds=round(native_cpu, 6), choices=pin(path))


def main():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin(1)
    checkpoint("STAGE1_RULE", "PINNED", depth=PILOT, max_classes=CLASS_CAP,
               per_deck_solver_cpu_seconds=CASE_CPU, per_handoff_profile_cpu_seconds=PROFILE_CPU,
               class_rule="Same reset and same decoded text in all nine clipped messages. "
                          "Changing unused or replay-equivalent moves alone does not advance rank.",
               gate="Planted replay class in ranks 1 through 16 on at least two of T1, T3, T4.",
               order="Use pr1937-v1 at the archived depth and release scope. After each replay-valid "
                     "representative, block its class and continue in the same CaDiCaL session.",
               handoff="Use the complete archived backbone. Check that each first wire reproduces the "
                       "archived digest. Semantically identical frontier wires share one frozen profile.")
    cases = {}
    for tag in PILOT:
        cases[tag] = enumerate_case(tag, end)
        checkpoint(f"PILOT_{tag}_SEALED", "SEALED", **{k: v for k, v in cases[tag].items() if k != "status"},
                   terminal=cases[tag]["status"])
    checkpoint("STAGE1_SEALED", "SEALED", cases=cases)
    subprocess.run([sys.executable, "-B", ROOT / "scripts/mh1945_grade.py", "pilot"], check=True,
                   timeout=max(1, end - awake()))


def text_only():
    assert read(OUT / "STAGE1_SEALED.json")["status"] == "SEALED"
    end = begin(1)
    checkpoint("STAGE1_TEXT_RULE", "PINNED", cap=CLASS_CAP,
               class_rule="Same decoded text in all nine clipped messages, including across reset states.",
               purpose="Measure the coarser text quotient independently of physical handoff rank.")
    cases = {}
    for index, tag in enumerate(PILOT):
        cpu_limit = min(CASE_CPU, max(1, (end - awake() - 20) / (len(PILOT) - index)))
        cases[tag] = enumerate_case(tag, end, TextCircuit, "text", cpu_limit)
        checkpoint(f"TEXT_{tag}_SEALED", "SEALED", **{k: v for k, v in cases[tag].items() if k != "status"},
                   terminal=cases[tag]["status"])
    checkpoint("STAGE1_TEXT_SEALED", "SEALED", cases=cases)
    subprocess.run([sys.executable, "-B", ROOT / "scripts/mh1945_grade.py", "pilot"], check=True,
                   timeout=max(1, end - awake()))


if __name__ == "__main__":
    from ft1578_runtime import environment

    environment(folder("tmp"))
    if sys.argv[1:] == ["text"]:
        text_only()
    else:
        main()
