"""Checkpoint the nine-card power pilot and 83-card copy-boundary audit."""

from collections import Counter
import sys

from cz1760_packets import cohort
from cz1760_rule import RULE_PATH
from cz1760_runtime import (OUT, ROOT, build_guards, checkpoint, invoke, packet_file,
                            read, remaining, setup, worker)
from cz1760_sources import select
from zr1750_data import catalogues


def pushed_rule():
    path = RULE_PATH.relative_to(ROOT)
    commit = invoke(["git", "log", "-1", "--format=%H", "origin/main", "--", path],
                    capture_output=True, text=True).stdout.strip()
    assert commit, "Push the trimming rule before generating fresh practice packets"
    remote_rule = invoke(["git", "show", f"{commit}:{path}"], capture_output=True).stdout
    assert remote_rule == RULE_PATH.read_bytes()
    return commit


def stage1():
    remaining()
    checkpoint("STAGE1_START", status="RUNNING", rule_commit=pushed_rule(), supplied_letters=0)
    cases = cohort(9, select())
    checkpoint("PACKETS9", status="BUILT", cases=cases)
    rejected = [case["label"] for case in cases if case["kind"] == "plant"
                and case["trimmed_key_conflicts"]]
    if rejected:
        checkpoint("STAGE1", status="CORRECTNESS_STOP", rejected_plants=rejected,
                   bank_pilot="gated by generating-key rejection")
        return

    build_guards()
    receipts = []
    for case in cases:
        label = case["label"]
        paths = [packet_file(label, kind) for kind in ("packet", "trimmed", "key")]
        packet = read(paths[0])
        banks = catalogues(packet["n"], tuple(packet["sites"]))
        dominant = max(range(len(banks)), key=lambda x: len(banks[x]))
        membership = None
        if case["kind"] == "plant":
            membership, timing = worker(f"{label}-membership", "membership", *paths)
            assert membership and all(arm["admitted"] for arm in membership.values())
            membership["worker"] = timing
        root, timing = worker(f"{label}-root", "root", *paths[:2])
        assert root and timing["returncode"] == 0
        planted_rows_kept = None
        for arm in root.values():
            domains = arm.pop("domains")
            arm["contradiction"] = domains is None
            arm["bank_sizes"] = list(map(len, domains)) if domains is not None else [0] * len(banks)
            arm["dominant_rows"] = arm["bank_sizes"][dominant]
            if case["kind"] == "plant":
                key = read(paths[2])
                indices = [bank.index(tuple(row)) for bank, row in zip(banks, key["T"], strict=True)]
                assert domains is not None and all(index in bank for index, bank in
                                                   zip(indices, domains, strict=True))
                planted_rows_kept = True
        receipts.append(dict(label=label, kind=case["kind"], dominant_letter=dominant,
                             catalogue_rows=len(banks[dominant]), all_planted_rows_kept=planted_rows_kept,
                             root_worker=timing, membership=membership, **root))
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=receipts)
    qualifiers = [r["label"] for r in receipts if r["kind"] == "plant" and
                  r["without"]["dominant_rows"] >= 5 * r["with_windows"]["dominant_rows"]]
    checkpoint("STAGE1", status="PASS" if len(qualifiers) >= 2 else "POWER_STOP",
               fivefold_plants=qualifiers, cases=receipts,
               method="Full-prefix 1752 bit encoding with 1759 copy constraints; root unit propagation")


def ends(start, stop, covered, amount):
    """Count both ends against the union of aligned nominal copy intervals."""
    if not covered:
        return None
    low, high = min(covered), max(covered)
    return [sum(t < low for t in range(start + amount, stop - amount)),
            sum(t > high for t in range(start + amount, stop - amount))]


def overshoot(case, amount):
    label = case["label"]
    windows = read(packet_file(label, "windows"))
    nominal = windows["planted"]
    plaintext = read(packet_file(label, "key"))["plaintext"]
    hits = []
    for hit in windows["detected"]:
        i, s, j, t, width = hit
        stop = s + width
        aligned = [(k, start, start + n) for k, (a, start, b, other, n) in enumerate(nominal)
                   if (i, j, t - s) == (a, b, other - start)]
        matched = [(k, start, end) for k, start, end in aligned
                   if min(stop, end) - max(s, start) >= 24]
        # Record overlap with the nominal parents, then include any further aligned
        # nominal copies contiguous with those parents.
        covered = {cell for _, start, end in matched for cell in range(start, end)}
        if covered:
            old = set()
            while old != covered:
                old = covered.copy()
                for _, start, end in aligned:
                    if any(cell in covered for cell in range(start - 1, end + 1)):
                        covered.update(range(start, end))
        unequal = [k for k in range(width) if plaintext[i][s + k] != plaintext[j][t + k]]
        outside = [k for k in range(width) if s + k not in covered] if covered else None
        hits.append(dict(hit=hit,
                         parents=[dict(index=k, nominal_ends=[max(0, start - s), max(0, stop - end)])
                                  for k, start, end in matched],
                         nominal_overshoot=ends(s, stop, covered, 0),
                         trimmed_nominal_overshoot=ends(s, stop, covered, amount),
                         outside_nominal_offsets=outside,
                         trimmed_outside_nominal_offsets=([k for k in outside if amount <= k < width-amount]
                                                          if outside is not None else None),
                         unequal_offsets=unequal,
                         trimmed_unequal_offsets=[k for k in unequal if amount <= k < width-amount]))
    assert sum(bool(h["unequal_offsets"]) for h in hits) == len(case["detector_key_conflicts"])
    assert sum(bool(h["trimmed_unequal_offsets"]) for h in hits) == len(case["trimmed_key_conflicts"])
    return hits


def end_counts(hits, field):
    pairs = [hit[field] for hit in hits if hit[field] is not None]
    return [dict(sorted(Counter(column).items())) for column in zip(*pairs)] or [{}, {}]


def stage3():
    remaining()
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] != "PASS":
        checkpoint("STAGE2", status="SKIPPED", reason=pilot["status"],
                   solver_cpu_seconds_per_case=0, reads=0,
                   near_null_keylessness="unresolved", far_null_keylessness="unresolved")
    checkpoint("STAGE3_START", status="RUNNING", rule_commit=pushed_rule(), solver=False,
               previous_stage=read(OUT / "STAGE2.json")["status"])
    cases = cohort(83, select())
    amount = read(RULE_PATH)["trim_each_end"]
    rows = []
    for case in cases:
        hits = overshoot(case, amount)
        rows.append(dict(**case, hits=hits,
                         unmatched_hits=sum(not hit["parents"] for hit in hits),
                         maximal_end_histograms=end_counts(hits, "nominal_overshoot"),
                         trimmed_end_histograms=end_counts(hits, "trimmed_nominal_overshoot"),
                         all_trimmed_hits_exact=not case["trimmed_key_conflicts"]))
    checkpoint("STAGE3", status="COMPLETE", cases=rows, solver_cpu_seconds=0,
               definition="Overhang beyond the union of aligned nominal copies. A match uses the "
                          "same body pair and offset with at least 24 glyphs of overlap. Other "
                          "hits have no nominal end. Unequal hidden letters are counted separately.")


if __name__ == "__main__":
    setup()
    {"stage1": stage1, "stage3": stage3}[sys.argv[1]]()
