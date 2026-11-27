"""Apply the frozen Noita return rule once, then check each letter assertion."""

from itertools import takewhile
from unittest.mock import patch

import es1884_rebuild
from cc1886_chart import Chart, edge_of
from cr1768_geometry import opening_edges, partition, positions, window_edges
from es1884_load import load_eye
from ft1578_runtime import free_disk, pin, read, verify, write
from hi1827_model import NAMES
from ra1941_intake import TRIGRAMS, glyphs
from rh1951_runtime import ROOT, WORK, begin, checkpoint, receipt, remaining, setup
from rt1948_run import cells, matches, prefix_lengths, window_clocks
from rx1946_detector import alignment


REVISED = ROOT / "results/chartcheck_1886_20261127/EYE_SUPPLY_R.json"
TRIMMED = ROOT / "results/softties_1933_20261127/EYE.json"


def scan(bodies, forks, rule):
    windows = window_clocks(bodies)
    return [((i, cell.clock), (j, cell.clock))
            for cell in cells(bodies, forks, windows) if matches(cell.context, rule)
            for i, j in (cell.pair,)]


def shifted(bodies, forks, rule, offsets):
    result = {}
    for delta in offsets:
        counts, available = {}, 0
        for i, j, fork in forks:
            left, right = bodies[i], bodies[j]
            start, stop = alignment(fork, delta, len(left), len(right))
            if stop <= start:
                continue
            a, b = left[start:stop], right[start + delta:stop + delta]
            leading = sum(1 for _ in takewhile(lambda pair: pair[0] == pair[1], zip(a, b, strict=True)))
            available += len(a) - leading
            accepted = scan_pair(a, b, leading, rule)
            if accepted:
                counts[f"{NAMES[i]}/{NAMES[j]}"] = [start + clock for clock in accepted]
        result[delta] = dict(accepted=sum(map(len, counts.values())), eligible_pair_clocks=available,
                             left_clocks_by_pair=counts)
    return result


def scan_pair(left, right, first_difference, rule):
    # The frozen predicate uses only run length. Window context cannot change it.
    return [cell.clock for cell in cells([left, right], [(0, 1, first_difference)], {})
            if matches(cell.context, rule)]


def compatibility(lengths, forks, revised_edges, trimmed_edges, soft_edges, proposed, chart):
    slots = positions(lengths)
    index = {cell: i for i, cell in enumerate(slots)}
    hard_edges = opening_edges(forks)

    def fork_conflicts(edges):
        labels = partition(slots, hard_edges + list(edges))
        return [[i, j, t] for i, j, t in forks if labels[index[i, t]] == labels[index[j, t]]]

    union = sorted(set(revised_edges) | set(trimmed_edges))
    hypotheses = {"hard_forks": [], "revised_windows": revised_edges, "fact144_windows": trimmed_edges,
                  "window_union": union, "revised_with_soft": sorted(set(revised_edges) | set(soft_edges))}

    def check(edges):
        return dict(forks=fork_conflicts(edges), shared_chart=chart.passes(edges))

    baselines = {name: check(edges) for name, edges in hypotheses.items()}
    assert baselines["hard_forks"] == baselines["revised_windows"] == {"forks": [], "shared_chart": True}
    released, withheld = [], []
    for edge in sorted(proposed):
        remaining()
        conflicts = {}
        for name, edges in hypotheses.items():
            before = baselines[name]
            after = check(sorted(set(edges + released + [edge])))
            new_forks = [item for item in after["forks"] if item not in before["forks"]]
            new_chart_conflict = before["shared_chart"] and not after["shared_chart"]
            if new_forks or new_chart_conflict:
                conflicts[name] = dict(forks=new_forks, shared_chart=new_chart_conflict)
        if conflicts:
            withheld.append(dict(edge=edge, conflicts=conflicts))
        else:
            released.append(edge)
    return baselines, released, withheld


def run_eye():
    begin("STAGE3")
    assert read(receipt("STAGE2"))["status"] == "PASS"
    assert read(receipt("STAGE1"))["status"] == "PUSH_VERIFIED"
    assert not receipt("EYE_OPENED").exists() and not receipt("TIES").exists()
    protocol = read(receipt("PROTOCOL"))
    rule = protocol["rule_predicate"]
    assert rule == [["return_length", ">=", 5]]
    verify(read(receipt("PROTOCOL_SHA256")))
    expected = read(REVISED.with_name("RECIPE_R.json"))["repaired_bundle"]
    verify(expected, REVISED)
    revised = load_eye(REVISED)
    trimmed_receipt = read(TRIMMED)
    expected_glyphs = revised["header"]["receipts"]["glyphs"]
    assert expected_glyphs["path"] == str(TRIGRAMS) == protocol["eye"]["ciphertext_path"]
    assert trimmed_receipt["input"] == expected_glyphs
    revised_edges = [edge_of(row) for row in revised["constraints"] if row["class"] == "window"]
    soft_edges = [edge_of(row) for row in revised["constraints"] if row["class"] == "soft"]
    trimmed = sorted(set(window_edges([
        (i, s + 4, j, t + 4, width - 8) for i, s, j, t, width in trimmed_receipt["eye"]["windows"]
    ])))
    assert trimmed_receipt["trim"] == 4 and len(trimmed) == 269 and len(revised_edges) == 148
    free_disk()
    with patch.object(es1884_rebuild, "WORK", WORK):
        native = es1884_rebuild.Detectors()
    remaining()
    free_disk()
    with receipt("EYE_OPENED").open("x") as stream:
        stream.write('{"status":"ONE_APPLICATION_STARTED"}\n')
    bodies, glyph_pin = glyphs()
    assert glyph_pin == expected_glyphs
    all_forks = prefix_lengths(bodies)
    assert all_forks == [tuple(pair) for pair in revised["header"]["opening_pairs"]]
    hard_forks = {edge_of(row) for row in revised["constraints"] if row["class"] == "fork"}
    assert hard_forks == {((i, t), (j, t)) for i, j, t in all_forks}
    related = {tuple(pair) for pair in protocol["inherited"]["related_pairs"]}
    chosen = [(i, j, fork) for i, j, fork in all_forks if (i, j) in related]
    other = [(i, j, fork) for i, j, fork in all_forks if (i, j) not in related]
    assert (len(chosen), len(other)) == (9, 27)
    aligned = scan(bodies, all_forks, rule)
    accepted = [edge for edge in aligned if (edge[0][0], edge[1][0]) in related]
    unrelated = [edge for edge in aligned if (edge[0][0], edge[1][0]) not in related]
    shifted_counts = shifted(bodies, chosen, rule, protocol["eye"]["shifts"])
    other_shifts = shifted(bodies, other, rule, protocol["eye"]["shifts"])
    chart = Chart(bodies, native, all_forks)
    lengths = list(map(len, bodies))
    baselines, released, withheld = compatibility(lengths, all_forks, revised_edges, trimmed, soft_edges,
                                                 accepted, chart)
    write(receipt("TIES"), dict(status="FROZEN_APPLICATION", coordinate_system="Zero-based body clocks",
                               message_order=list(NAMES), lengths=lengths, forks=all_forks,
                               accepted=accepted, released=released, withheld=withheld,
                               unrelated=unrelated, revised_window_edges=revised_edges))
    checkpoint("STAGE3", "APPLICATION_COMPLETE", eye_glyph_reads=1, tie_list=pin(receipt("TIES")),
               inputs=dict(glyphs=glyph_pin, revised=expected, fact144=pin(TRIMMED)),
               related_ties=len(accepted), related_pair_clocks=sum(min(lengths[i], lengths[j]) - fork
                                                                  for i, j, fork in chosen),
               unrelated_ties=len(unrelated), unrelated_pair_clocks=sum(min(lengths[i], lengths[j]) - fork
                                                                     for i, j, fork in other),
               shifted_related=shifted_counts, shifted_unrelated=other_shifts, baselines=baselines,
               count_direct_overlap_with_fact144=len(set(accepted) & set(trimmed)),
               count_direct_overlap_with_revised=len(set(accepted) & set(revised_edges)),
               released=len(released), withheld=len(withheld))


if __name__ == "__main__":
    setup()
    run_eye()
