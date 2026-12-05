"""Exact crib masks with word separators and one registered title contraction."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
from random import Random
from time import perf_counter

import homophones as homo
import replay
import run
import screen


SEED = 343226609
MOD = screen.SIZE
TITLE, PREAMBLE = (s.split() for s in screen.LITERALS)


@dataclass(frozen=True)
class Spacing:
    title: tuple
    preamble: tuple
    contract: bool = False


PREAMBLE_SPACINGS = tuple(product(range(3), repeat=3))
TITLE_SPACINGS = tuple(product(range(3), repeat=2))
MENU = tuple(Spacing((), p) for p in PREAMBLE_SPACINGS) + tuple(
    Spacing(i, p, mode)
    for i, p, mode in product(TITLE_SPACINGS, PREAMBLE_SPACINGS, (False, True))
    if not mode or i[0] == 0
)


def strip_word(words, gaps, contract=False):
    cursor = 0
    fields = []
    for index, word in enumerate(words):
        if index == 1 and contract:
            assert words[0][-1] == word[0] == "S"
            word = word[1:]
        fields.extend((cursor + at, letter) for at, letter in enumerate(word))
        cursor += len(word)
        if index < len(gaps):
            cursor += gaps[index]
    return tuple(fields), cursor


def render_literal(words, gaps, contract=False):
    copies = list(words)
    if contract:
        copies[1] = copies[1][1:]
    return "".join(word + ("." * gaps[k] if k < len(gaps) else "") for k, word in enumerate(copies))


def native_starts(panel):
    return tuple(r - 1 for r in range(2, len(panel)) if panel[r - 1].row_pair != panel[r].row_pair)


def replay_starts(panel):
    at = -1
    starts = []
    for _, group in groupby(panel, key=lambda x: x.row_pair):
        if at > 0:
            starts.append(at)
        at += sum(1 for _ in group)
    assert at == len(panel) - 1
    return tuple(starts)


def patterns(panel, spacing, native):
    clause, width = strip_word(PREAMBLE, spacing.preamble)
    title, issuer_end = (), 1
    if spacing.title:
        title, width_title = strip_word(TITLE, spacing.title, spacing.contract)
        issuer_end += width_title
    starts = {"immediate": issuer_end}
    if not title:
        starts["after-title-18"] = 18
    allowed = [t for t in native if t >= issuer_end and t + width <= len(panel) - 1]
    starts.update((f"seam-{k}", t) for k, t in enumerate(allowed, 1) if t not in starts.values())
    return {
        label: (
            tuple((t + 1, c, False) for t, c in title)
            + tuple((t + start, c, True) for t, c in clause)
        )
        for label, start in starts.items() if start + width <= len(panel) - 1
    }


def physical_patterns(panel, spacing):
    title = render_literal(TITLE, spacing.title, spacing.contract) if spacing.title else ""
    clause = render_literal(PREAMBLE, spacing.preamble)
    earliest = 1 + len(title)
    ends = len(panel) - 1 - len(clause)
    anchors = [("immediate", earliest)]
    if not title:
        anchors.append(("after-title-18", 18))
    eligible = [r for r in replay_starts(panel) if earliest <= r <= ends]
    for k, t in enumerate(eligible, 1):
        if all(r != t for _, r in anchors):
            anchors.append((f"seam-{k}", t))
    known_title = tuple((index, c, False) for index, c in enumerate(title, 1) if c != ".")
    return {
        label: known_title + tuple((index, c, True) for index, c in enumerate(clause, start) if c != ".")
        for label, start in anchors if start <= ends
    }


def evidence(panel, equations):
    return tuple((t, panel[t + 1].glyph, letter, preamble) for t, letter, preamble in equations)


def chart(rows, a, injective, initial=None):
    if not injective:
        return homo.fit(rows, a, initial)
    output = {} if initial is None else dict(initial)
    seen = {letter: rank for rank, letter in output.items()}
    predictions = 0
    for t, g, letter, preamble in rows:
        rank = (g - a * t) % MOD
        if initial is not None and preamble and rank in initial:
            predictions += 1
        if seen.setdefault(letter, rank) != rank or output.setdefault(rank, letter) != letter:
            return None, predictions
    return output, predictions


def replay_chart(rows, a, injective, rotations=None):
    axes = rotations if rotations is not None else replay.rotation_views(
        tuple(range(MOD)), max(t for t, *_ in rows) + 1, a,
    )
    ranks = homo.ranks_by_rotation(rows, axes)
    named = homo.replay_fit(rows, ranks, axes)
    if named is not None and injective and len(set(named.values())) != len(named):
        return None
    return named


def strict_mask(rows):
    seen = {}
    for t, g, letter, _ in rows:
        earlier = seen.setdefault(letter, (t, g))
        if earlier[0] != t and (delta := (t - earlier[0]) % MOD):
            a = (g - earlier[1]) * homo.INVERSES[delta] % MOD
            return 1 << a if replay_chart(rows, a, True) is not None else 0
    raise AssertionError("each W343 placement needs a repeat at distinct residues")


def mask(rows, injective, verify_all):
    algebraic = strict_mask(rows) if injective else homo.allowed(rows)
    if verify_all:
        direct = sum(1 << a for a in range(MOD) if chart(rows, a, injective)[0] is not None)
        assert algebraic == direct
    return algebraic


def repair_free_held(rows, subset, a, injective, training, locked, rotations):
    parts = [rows[n] for n in subset]
    joint = sum(parts, ())
    candidate, _ = chart(joint, a, injective, locked)
    null_check = replay_chart(training + joint, a, injective, rotations)
    assert candidate == null_check
    if candidate is None:
        return False
    oracle_train = set(homo.ranks_by_rotation(training, rotations))
    for one in parts:
        counts = sum(preamble and r in oracle_train
                     for (_, _, _, preamble), r in zip(one, homo.ranks_by_rotation(one, rotations)))
        truth = chart(one, a, injective, locked)
        assert truth[0] is not None and truth[1] == counts
        if counts < 6:
            return False
    return True


def shared_check(rows, local, injective):
    six = (1 << MOD) - 1
    for n in range(6):
        six &= local.get(n, 0)
    results, errors = [], []
    if not six:
        return results, errors
    training = sum((rows[n] for n in range(6)), ())
    for a in range(MOD):
        if not (six >> a) & 1:
            continue
        rotations = replay.rotation_views(tuple(range(MOD)), max(t for r in rows.values() for t, *_ in r) + 1, a)
        locked, _ = chart(training, a, injective)
        assert locked == replay_chart(training, a, injective, rotations)
        if locked is None:
            prefix = {}
            chart_anchor, rank_anchor = {}, {}
            for n in range(6):
                found = False
                for cell, glyph, letter, _ in rows[n]:
                    rank = (glyph - a * cell) % MOD
                    old = prefix.setdefault(rank, letter)
                    old_rank = chart_anchor.setdefault(letter, (rank, n, cell))
                    if old != letter or (injective and old_rank[0] != rank):
                        known = rank_anchor[rank] if old != letter else old_rank[1:]
                        errors.append((a, n, cell, *known))
                        found = True
                        break
                    rank_anchor.setdefault(rank, (n, cell))
                if found:
                    break
            continue
        subsets = [
            tuple(screen.SHORT_NAMES[n] for n in subset)
            for subset in homo.PAIR_MENU
            if all(local.get(n, 0) >> a & 1 for n in subset)
            and repair_free_held(rows, subset, a, injective, training, locked, rotations)
        ]
        results.append((a, subsets))
    return results, errors


def scan(packet, physical, laws, verify_all=False, cache=None, record_conflicts=False):
    starts = tuple(native_starts(panel) for panel in packet)
    pale = tuple(replay_starts(panel) for panel in physical)
    assert starts == pale
    counts, trained, conflicts = {injective: Counter() for injective in laws}, [], []
    for spacing in MENU:
        placements = [patterns(panel, spacing, native) for panel, native in zip(packet, starts)]
        assert placements == [physical_patterns(panel, spacing) for panel in physical]
        menu_names = sorted({key for panel in placements for key in panel})
        for name in menu_names:
            direct = {n: evidence(packet[n], panel[name]) for n, panel in enumerate(placements) if name in panel}
            assert direct == {n: evidence(physical[n], placements[n][name]) for n in direct}
            field = "linked" if spacing.title else "bare"
            kind = (field, name)
            for injective in laws:
                table = counts[injective]
                local = {}
                for n, rows in direct.items():
                    key = (injective, rows)
                    if cache is not None and key in cache:
                        code = cache[key]
                    else:
                        code = mask(rows, injective, verify_all)
                        if cache is not None:
                            cache[key] = code
                    table[(kind, "physical_placements")] += 1
                    table[(kind, "locally_legal_advances")] += bin(code).count("1")
                    local[n] = code
                if all(n in local for n in range(6)):
                    table[(kind, "training_advance_probes")] += MOD
                candidates, failures = shared_check(direct, local, injective)
                table[(kind, "shared_training_advances")] += len(candidates)
                for a, subsets in candidates:
                    trained.append((injective, spacing, name, a, subsets))
                if record_conflicts:
                    for failure in failures:
                        conflicts.append((injective, spacing, name, failure))
    return counts, trained, conflicts


def plant_settings(k):
    linked = k % 2 == 0
    preamble_gaps = tuple((k // 2 + j * (1 + k // 8)) % 3 for j in range(3))
    title_gaps = (k // 2 % 3, k // 6 % 3) if linked else ()
    contract = linked and title_gaps[0] == 0 and k % 4 == 0
    anchor = ("immediate", "seam-1", "seam-2", "seam-3")[(k // 2 + k % 2) % 4]
    return Spacing(title_gaps, preamble_gaps, contract), anchor, (31 * k + 7) % MOD


def make_controls(template, coordinates, shapes, rng, injective, k):
    spacing, anchor, advance = plant_settings(k)
    placements = [patterns(panel, spacing, native_starts(panel)) for panel in template]
    if not all(anchor in layout for layout in placements):
        assert anchor.startswith("seam-")
        # A longer separator pattern may overrun a short panel at the last seam.
        eligible = set.intersection(*(set(layout) for layout in placements))
        anchor = max(name for name in eligible if name.startswith("seam-"))
    cases = [layout[anchor] for layout in placements]
    names = sorted({c for _, c, _ in cases[0]})
    width = 1 if injective else 2
    aliases = rng.sample(range(MOD), width * len(names))
    aliases = {c: aliases[i * width:(i + 1) * width] for i, c in enumerate(names)}
    normal, split = [], []
    for n, panel in enumerate(template):
        for changed, output in ((False, normal), (True, split)):
            swapped = changed and n in (6, 7)
            choices = {**aliases, "Q": aliases["N"], "N": aliases["Q"]} if swapped else aliases
            scores = {t + 1: (choices[c][n % width] + t * advance) % MOD for t, c, _ in cases[n]}
            scores[1] = 66
            if not changed:
                filler = run.filler(rng, tuple(range(MOD)), len(panel), scores)
                glyphs = filler
            else:
                glyphs = list(filler)
                for t, glyph in scores.items():
                    glyphs[t] = glyph
            physical = replay.reconstitute(panel, glyphs, coordinates[n], shapes[n])
            rows = evidence(physical, cases[n])
            decoded = replay_chart(rows, advance, injective)
            assert decoded == {choices[c][n % width]: c for _, c, _ in cases[n]}
            output.append(physical)
    return spacing, anchor, advance, normal, split


def encode_placement(row):
    injective, spacing, name, advance, subsets = row
    return {"injective": injective, "spacing": spacing.__dict__, "anchor": name,
            "advance": advance, "qualified_subsets": subsets}


def controls(template, coordinates, shapes):
    rng = Random(SEED)
    recorded = []
    for injective in (True, False):
        for k in range(24):
            spacing, anchor, advance, normal, split = make_controls(template, coordinates, shapes, rng, injective, k)
            cache = {}
            _, positives, _ = scan(normal, normal, (injective,), cache=cache)
            _, negatives, _ = scan(split, split, (injective,), cache=cache)
            designated = (injective, spacing, anchor, advance)
            assert any(row[:4] == designated and ("E4", "W4", "E5") in row[4] for row in positives)
            assert all(len(s) < 2 for row in negatives if row[:4] == designated for s in row[4])
            intended = patterns(split[0], spacing, native_starts(split[0]))[anchor]
            for a_law, a_spacing, a_anchor, a, subsets in negatives:
                if a == advance:
                    alternative = patterns(split[0], a_spacing, native_starts(split[0]))[a_anchor]
                    if [row for row in intended if row[-1]] == [row for row in alternative if row[-1]]:
                        assert all(len(s) < 2 for s in subsets)
            recorded.append({
                "injective": injective, "spacing": spacing.__dict__, "anchor": anchor, "advance": advance,
                "other_negative_calls": [encode_placement(row) for row in negatives if any(len(s) >= 2 for s in row[4])],
            })
    return recorded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 4 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 4 outcome", 1)[0]
    packet = screen.load_csv()
    physical, coordinates, shapes = replay.load_physical()
    assert packet == physical
    control_result = controls(packet, coordinates, shapes)
    adverse = sum(bool(x["other_negative_calls"]) for x in control_result)
    print(json.dumps({"control_packets": len(control_result), "off_geometry_adverse_packets": adverse,
                      "control_seconds": perf_counter() - clock}), flush=True)
    counts, trained, conflicts = scan(packet, physical, (True, False), verify_all=True, record_conflicts=True)
    output = {
        "started_utc": args.started_utc, "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "seed": SEED, "spacing_hypotheses": len(MENU), "controls": control_result,
        "eye_counts": {
            "injective" if law else "homophonic": [
                {"placement": kind, "metric": metric, "count": n} for (kind, metric), n in sorted(rows.items())
            ]
            for law, rows in counts.items()
        },
        "trained": [encode_placement(row) for row in trained],
        "training_conflicts": [
            {"injective": law, "spacing": spacing.__dict__, "anchor": anchor,
             "advance": a, "panel": screen.SHORT_NAMES[n], "body_cell": t, "physical_eyes": coordinates[n][t+1],
             "first_panel": screen.SHORT_NAMES[m], "first_body_cell": b, "first_physical_eyes": coordinates[m][b+1]}
            for law, spacing, anchor, (a, n, t, m, b) in conflicts
        ],
    }
    run.write_receipt("separators.json", output)
    print(json.dumps({"spacing_hypotheses": len(MENU), "trained": output["trained"],
                      "unshared": len(conflicts), "seconds": output["elapsed_seconds"]}))


if __name__ == "__main__":
    main()
