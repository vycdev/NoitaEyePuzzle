"""Check oracle input access and audit the opened Finnish prefix obstructions."""

from collections import Counter
import errno
from stat import S_IMODE
from unittest.mock import patch

from fr1930_grade import planted_letter_sets
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from pr1936_intake import FR, LANE2, OUT, SJ, begin, checkpoint, folder


CASES = ("S1", "S2", "S3", "S4")


def oracle_access(lift):
    """Inspect read access to the exact previously opened synthetic evaluator."""
    path = LANE2 / lift["vault"]["path"]
    expected = lift["vault"]
    try:
        with path.open("rb"):
            pass
    except OSError as error:
        exists = error.errno != errno.ENOENT
        mode = oct(S_IMODE(path.stat().st_mode)) if exists else None
        return dict(status="UNAVAILABLE", errno=error.errno, error=error.strerror,
                    path=str(path), mode=mode, expected_digest=expected["sha256"],
                    historical_lift_status=lift["status"])
    return dict(status="READABLE", input=verify(expected, path),
                historical_lift_status=lift["status"])


def archived(spec):
    return verify(spec, LANE2 / spec["path"])


def obstruction(tag, case, source, old_grade, historical):
    packet_pin = archived(case["packet"])
    menu_pin = archived(case["menu"])
    raw_pin = archived(source["raw"])
    packet, menus = (read(ROOT / item["path"]) for item in (packet_pin, menu_pin))
    with patch("fr1930_grade.verify", archived):
        letters, details = planted_letter_sets(packet, source)
    old = read(ROOT / FR / f"FROZEN_{tag}.json")["result"]
    lengths = tuple(map(len, packet["ciphertext"]))
    withheld = [[m, t, sorted(options)] for m, (crib, options_by_cell) in
                enumerate(zip(packet["crib"], letters, strict=True))
                for t, (known, options) in enumerate(zip(crib, options_by_cell, strict=True))
                if known is None]
    rungs = []
    for rung, prior in zip(old["rungs"], historical["rungs"], strict=True):
        assert tuple(rung["prefix_lengths"]) == lengths
        dropped = set(rung["dropped"])
        forced = [[m, t, options] for m, t, options in withheld if dropped.issuperset(options)]
        possible = sum(not dropped.isdisjoint(options) for _, _, options in withheld)
        assert [cell[:2] for cell in forced] == prior["forced_hidden_dropped_cells"]
        assert possible == prior["possible_hidden_dropped_cells_count"]
        rungs.append(dict(d=rung["d"], dropped=sorted(dropped), prefix_lengths=list(lengths),
                          forced_dropped=forced, possible_dropped=possible))
    return dict(packet=packet_pin, unchanged_arm_A_menu=menu_pin, source=raw_pin,
                arm_A_size_by_row=list(map(len, menus)),
                arm_A_exact_text_blocked_row=old_grade["membership"]["A"].get("blocked_row"),
                raw_planted_rows_absent_from_1902_union=old_grade["planted_rows_missing_from_union"],
                replay_critical_rows_absent_from_1902_union=old_grade["missing_union_without_one_row_replay"],
                wrong_held_rows=old_grade["unflagged_wrong_rows"],
                supplied_letters=sum(map(len, packet["crib"])) - len(withheld),
                withheld_cells_by_message=dict(sorted(Counter(cell[0] for cell in withheld).items())),
                withheld_cells=len(withheld), source_ambiguous_cells=details["ambiguous_cells"],
                rungs=rungs, withheld_positions_and_source_consistent_rows=withheld,
                oracle_frontier_cpu_seconds=0, oracle_finish_cpu_seconds=0,
                oracle_stage_status="NOT_RUN")


def main():
    environment(folder("tmp"))
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1")
    lift = read(ROOT / SJ / "LIFT_FINNISH.json")
    access = oracle_access(lift)
    freeze = read(ROOT / FR / "FREEZE.json")
    sources = read(ROOT / SJ / "SOURCES.json")["selected"]
    old_grades = read(ROOT / SJ / "STAGE2.json")["decks"]
    history = read(ROOT / FR / "PREFIX_REPLAY_OBSTRUCTIONS.json")["cases"]
    cases = {}
    for tag in CASES:
        if awake() >= end:
            raise TimeoutError("Stage 1 awake limit")
        audit = obstruction(tag, freeze["cases"][tag], sources[tag], old_grades[tag]["diagnostic"], history[tag])
        withheld = audit.pop("withheld_positions_and_source_consistent_rows")
        detail = folder("withheld") / f"{tag}.json"
        write(detail, withheld)
        summary = audit | {"withheld_positions": pin(detail)}
        checkpoint("PREFIX_" + tag, status="AUDITED", **summary)
        cases[tag] = summary | {"receipt": pin(OUT / f"PREFIX_{tag}.json")}
    checkpoint("STAGE1", status="BLOCKED" if access["status"] == "UNAVAILABLE" else "INPUTS_READY",
               oracle=access, cases=cases,
               oracle_reads=None, oracle_runs=0, oracle_cpu_cap_per_case=300, oracle_read_gate=2,
               coordinate_base=0, prefix_scope="Every historical d=2, 4, 6 cutoff spans all nine bodies",
               unavailable_state="Exact planted reset, move rows and prefix-end states for each of the four cases",
               regeneration="The 1902 receipt records independent 160-bit draws. Their seed values are stored "
                            "in the same evaluator file, and the public recipe only encloses plaintext letters.")


if __name__ == "__main__":
    main()
