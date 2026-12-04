"""Exact repeated-page selector and independent field-by-field agreement check."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import accumulate, chain
from math import prod

from physical import LAYOUTS, paint, replay_fields, replay_payload


def digits_text(digits):
    return "".join(map(str, digits))


def layout_name(layout):
    reverse, back = layout
    return ("reversed" if reverse else "native") + "_" + ("back" if back else "front")


@dataclass(frozen=True)
class Placement:
    phase: int
    prefix: tuple[int, ...]
    tail: tuple[int, ...]
    tags: tuple[tuple[int, int], ...]
    legal_cuts: tuple[int, ...]
    constant: bool
    changes: tuple[int, ...]

    @property
    def compatible(self):
        return self.constant or bool(self.changes)


def stream_for(pairs, reverse):
    trigrams = chain.from_iterable(pairs)
    return tuple(chain.from_iterable(trigram[::-1] if reverse else trigram for trigram in trigrams))


def test_placement(stream, seams, back, phase):
    starts = range(phase, len(stream) - 4, 5)
    start_slot = 3 if back else 0
    tags = tuple(stream[start + start_slot:start + start_slot + 2] for start in starts)
    legal_cuts = tuple((seam - phase) // 5 for seam in seams
                       if (seam - phase) % 5 == 0 and 2 <= (seam - phase) // 5 <= len(tags) - 2)
    constant = bool(tags) and all(tag == tags[0] for tag in tags[1:])
    changes = tuple(cut for cut in legal_cuts if tags[0] != tags[cut]
                    and all(tag == tags[0] for tag in tags[1:cut])
                    and all(tag == tags[cut] for tag in tags[cut + 1:]))
    return Placement(phase, stream[:phase], stream[phase + 5 * len(tags):], tags, legal_cuts, constant, changes)


def scan_panel(panel):
    seams = tuple(accumulate(3 * len(pair) for pair in panel.pairs))[:-1]
    assert seams == panel.geometry.seams
    streams = {reverse: stream_for(panel.pairs, reverse) for reverse in (False, True)}
    return {layout: tuple(test_placement(streams[layout[0]], seams, layout[1], phase)
                          for phase in range(5))
            for layout in LAYOUTS}


def replay_panel(panel, placements, keep_details=False):
    details = {}
    for layout, settings in placements.items():
        records = []
        for placed in settings:
            tags, fields, cuts, constant, changed, trim_ends = replay_fields(panel, layout, placed.phase)
            assert (placed.tags, placed.legal_cuts, placed.constant, placed.changes) == (
                tags, cuts, constant, () if changed is None else (changed,)
            )
            if not keep_details:
                continue
            coord_prefix, coord_tail = trim_ends
            assert tuple(panel.rows[row][column] for row, column in coord_prefix) == placed.prefix
            assert tuple(panel.rows[row][column] for row, column in coord_tail) == placed.tail
            record = {
                "phase": placed.phase,
                "ignored_prefix": digits_text(placed.prefix), "prefix_coordinates": coord_prefix,
                "ignored_tail": digits_text(placed.tail), "tail_coordinates": coord_tail,
                "tags": [digits_text(tag) for tag in tags], "group_count": len(tags),
                "legal_cuts_groups": cuts, "constant": constant, "changed_cut_groups": changed,
            }
            if not constant and tags:
                dissent = next(index for index, tag in enumerate(tags) if tag != tags[0])
                changes = tuple(index for index in range(1, len(tags)) if tags[index] != tags[index - 1])
                record["first_dissent"] = {
                    "group": dissent, "expected": digits_text(tags[0]), "observed": digits_text(tags[dissent]),
                    "reference_coordinates": fields[0], "dissent_coordinates": fields[dissent],
                }
                if len(changes) > 1:
                    record["next_change"] = {"group": changes[1], "coordinates": fields[changes[1]],
                                             "tag": digits_text(tags[changes[1]])}
                elif changed is None:
                    record["sole_change_off_legal_cut"] = changes[0]
            records.append(record)
        if keep_details:
            details[layout_name(layout)] = records
    return details


def payload_and_reencode(panel, layout, placed):
    """Return triples only after both physical extraction and exact repaint agree."""
    reverse, back = layout
    assert placed.compatible
    tags, _, _, constant, changed, _ = replay_fields(panel, layout, placed.phase)
    assert tags == placed.tags and (constant or changed is not None)
    stream = stream_for(panel.pairs, reverse)
    starts = range(placed.phase, len(stream) - 4, 5)
    offset = 0 if back else 2
    payload = tuple(stream[start + offset:start + offset + 3] for start in starts)
    assert payload == replay_payload(panel, layout, placed.phase)

    group_tags = [tags[0]] * len(tags)
    if changed is not None:
        group_tags[changed:] = [tags[changed]] * (len(tags) - changed)
    groups = (triple + tag if back else tag + triple for tag, triple in zip(group_tags, payload))
    rebuilt = placed.prefix + tuple(chain.from_iterable(groups)) + placed.tail
    assert rebuilt == stream
    canonical = tuple(rebuilt[start:start + 3][::-1] if reverse else rebuilt[start:start + 3]
                      for start in range(0, len(rebuilt), 3))
    ends = (0,) + tuple(accumulate(panel.geometry.pair_sizes))
    row_pairs = tuple(canonical[start:end] for start, end in zip(ends, ends[1:]))
    assert paint(panel.geometry, row_pairs, panel.frame_digits) == panel.rows
    return payload


def assess_sheet(panels, keep_details=False):
    scanned = tuple(scan_panel(panel) for panel in panels)
    details = tuple(replay_panel(panel, row, keep_details) for panel, row in zip(panels, scanned))
    layouts = {}
    for layout in LAYOUTS:
        constant = [sum(placed.constant for placed in row[layout]) for row in scanned]
        changed = [sum(len(placed.changes) for placed in row[layout]) for row in scanned]
        inclusive = [one + two for one, two in zip(constant, changed)]
        assert inclusive == [sum(placed.compatible for placed in row[layout]) for row in scanned]
        layouts[layout_name(layout)] = {
            "panels_constant": sum(count > 0 for count in constant),
            "panels_changed": sum(count > 0 for count in changed),
            "panels_either": sum(count > 0 for count in inclusive),
            "policies_constant": prod(constant), "policies_changed": prod(changed),
            "policies_either": prod(inclusive),
            "local_candidates": sum(inclusive),
            "legal_cuts": sum(len(placed.legal_cuts) for row in scanned for placed in row[layout]),
        }
    statistic = max(layout["panels_either"] for layout in layouts.values())
    return statistic, layouts, scanned, details
