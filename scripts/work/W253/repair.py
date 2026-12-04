"""Exact bounded-erasure certificates for the extended W253 invocation placements."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import random
from time import perf_counter

import replay
from run import DECOYS, add_raw_header, file_hash, locations, shuffle_forms, write_json
from screen import FLOOR, FORM_IDS, FORMS, MARKER, PANELS, ROOT, STEM, bind, common_prefix, read_direct


CONTROL_SEED = 253226631
NULL_SEED = 253226632


@dataclass(frozen=True)
class Setting:
    start: int
    spaces: bool
    collapse: bool

    @property
    def reserved(self):
        return MARKER if self.start else None

    @property
    def name(self):
        return f"start{self.start}-{'spaced' if self.spaces else 'compact'}-{'collapse' if self.collapse else 'keep'}"


SETTINGS = tuple(Setting(*row) for row in product(range(3), (True, False), (False, True)))


def normalized(word, setting):
    if not setting.spaces:
        word = word.replace(" ", "")
    if setting.collapse:
        word = "".join(letter for letter, _ in groupby(word))
    return word


def oracle_normalized(word, setting):
    raw = "".join(c for c in word if setting.spaces or c != " ")
    return "".join(c for i, c in enumerate(raw) if not setting.collapse or i == 0 or c != raw[i - 1])


@dataclass(frozen=True)
class Probe:
    omissions: tuple
    disjoint: tuple

    @property
    def need(self):
        return 0 if None in self.omissions else 1 if self.omissions else 2


def graph_probe(word, observed, reserved):
    edges = []
    for j, (letter, glyph) in enumerate(zip(word, observed)):
        edges.extend((i, j) for i in range(j) if (word[i] == letter) != (observed[i] == glyph))
        if glyph == reserved:
            edges.append((j, j))
    if not edges:
        return Probe((None, *range(len(word))), ())
    options = set(edges[0])
    used = set()
    disjoint = []
    for edge in edges:
        options.intersection_update(edge)
        if used.isdisjoint(edge):
            used.update(edge)
            disjoint.append(edge)
    return Probe(tuple(sorted(options)), tuple(disjoint))


def retained(word, omitted):
    return tuple(value for i, value in enumerate(word) if i != omitted)


def oracle_omissions(word, observed, reserved):
    accepted = []
    for omitted in (None, *range(len(word))):
        source = retained(word, omitted)
        glyphs = retained(observed, omitted)
        if reserved not in glyphs and replay.signature(source) == replay.signature(glyphs):
            accepted.append(omitted)
    return tuple(accepted)


def check_span(word, glyphs, setting):
    result = graph_probe(word, glyphs, setting.reserved)
    assert result.omissions == oracle_omissions(word, glyphs, setting.reserved)
    assert len({i for edge in result.disjoint for i in edge}) == sum(len(set(edge)) for edge in result.disjoint)
    for i, j in result.disjoint:
        if i == j:
            assert glyphs[i] == setting.reserved
        else:
            assert (word[i] == word[j]) != (glyphs[i] == glyphs[j])
    return result


def joint(word_a, a, drop_a, word_b, b, drop_b, reserved):
    left = retained(word_a, drop_a)
    right = retained(word_b, drop_b)
    source = "".join(left + right)
    glyphs = retained(a, drop_a) + retained(b, drop_b)
    _, conflict, union = bind(source, glyphs, reserved)
    exact = not conflict
    signature = replay.signature(glyphs)
    independent = (reserved not in glyphs and signature == replay.signature(source))
    assert exact == independent
    if not exact:
        return None
    assert tuple(union[c] for c in source) == glyphs
    inverse = {g: c for c, g in union.items()}
    assert "".join(inverse[g] for g in glyphs) == source
    assert tuple(glyphs[i] for i in signature) == glyphs

    cut = 2 * len(word_a) // 3
    trained_word = retained(word_a[:cut], drop_a)
    trained_values = retained(a[:cut], drop_a)
    _, conflict, trained = bind(trained_word, trained_values, reserved)
    assert not conflict and all(union[c] == g for c, g in trained.items())
    common = common_prefix(word_a, word_b)
    predictions = {
        letter for i, (letter, glyph) in enumerate(zip(word_b, b))
        if i >= common and i != drop_b and letter != " " and trained.get(letter) == glyph
    }
    oracle = set()
    for i in range(common, len(word_b)):
        if i == drop_b or word_b[i] == " " or word_b[i] not in trained_word:
            continue
        j = trained_word.index(word_b[i])
        if trained_values[j] == b[i]:
            oracle.add(word_b[i])
    assert predictions == oracle
    return "".join(sorted(predictions))


def check_menu(bodies, raw, original_forms, setting):
    words = tuple(normalized(word, setting) for word in original_forms)
    assert words == tuple(oracle_normalized(word, setting) for word in original_forms)
    stem = normalized(STEM, setting)
    assert all(word.startswith(stem) for word in words)
    probes, windows, stem_probes = {}, {}, {}
    for panel, body in enumerate(bodies):
        assert body[0] == raw[panel][1] == MARKER
        for form, word in enumerate(words):
            observed = body[setting.start:setting.start + len(word)]
            coords = range(1 + setting.start, 1 + setting.start + len(word))
            assert observed == tuple(raw[panel][i] for i in coords)
            windows[panel, form] = observed
            probes[panel, form] = check_span(word, observed, setting)
            if form == 0:
                stem_probes[panel] = check_span(stem, observed[:len(stem)], setting)
    pairs = []
    tested_choices = 0
    for first, left, second, right in product(range(6), range(4), range(6, 9), range(4)):
        if left == right:
            continue
        for a, b in product(probes[first, left].omissions, probes[second, right].omissions):
            tested_choices += 1
            predictions = joint(words[left], windows[first, left], a, words[right],
                                windows[second, right], b, setting.reserved)
            if predictions is not None:
                pairs.append({
                    "first_panel": PANELS[first], "first_form": FORM_IDS[left], "first_text": words[left],
                    "second_panel": PANELS[second], "second_form": FORM_IDS[right], "second_text": words[right],
                    "omitted_first": a, "omitted_second": b, "predicted_letters": predictions,
                })
    return words, stem, probes, stem_probes, pairs, tested_choices


def plant(setting, rng):
    word_a, word_b = (normalized(FORMS[i], setting) for i in (1, 2))
    names = sorted((set(word_a + word_b)) - (set() if setting.start else {"I"}))
    labels = sorted(set(range(83)) - {MARKER})
    chart = dict(zip(names, rng.sample(labels, len(names))))
    if setting.start == 0:
        chart["I"] = MARKER
    fillers = sorted(set(labels).difference(chart.values()))[:4]
    cut = 2 * len(word_a) // 3
    drop_a = max(i for i in range(cut, len(word_a)) if word_a[i] in word_a[:i])
    common = common_prefix(word_a, word_b)
    drop_b = max(i for i in range(common, len(word_b))
                 if word_b[i] != " " and word_b[i] in word_a[:cut] and word_b[i] in word_b[:i])
    other = max(i for i, c in enumerate(word_b) if c != word_b[drop_b] and c in word_b[:i])
    header = ((MARKER, fillers[3]) if setting.start == 2 else (MARKER,)) if setting.start else ()
    clean = [tuple(header + tuple(chart[c] for c in word)) for word in (word_a, word_b)]
    first, second = map(list, clean)
    first[setting.start + drop_a] = fillers[0]
    second[setting.start + drop_b] = fillers[1]
    first_window, second_window = tuple(first[setting.start:]), tuple(second[setting.start:])
    first_probe = check_span(word_a, first_window, setting)
    second_probe = check_span(word_b, second_window, setting)
    assert first_probe.need == second_probe.need == 1
    assert drop_a in first_probe.omissions and drop_b in second_probe.omissions
    letters = joint(word_a, first_window, drop_a, word_b, second_window, drop_b, setting.reserved)
    assert letters is not None and len(letters) >= FLOOR

    bodies = tuple(tuple(first if panel == 0 else second if panel == 6 else (MARKER,)) +
                   (fillers[3],) * (64 - (len(first) if panel == 0 else len(second) if panel == 6 else 1))
                   for panel in range(9))
    _, _, _, _, pairs, _ = check_menu(bodies, add_raw_header(bodies), FORMS, setting)
    assert any(hit["first_panel"] == "E1" and hit["second_panel"] == "E4"
               and hit["first_form"] == "B" and hit["second_form"] == "C"
               and hit["omitted_first"] == drop_a and hit["omitted_second"] == drop_b
               and hit["predicted_letters"] == letters for hit in pairs)

    second[setting.start + other] = fillers[2]
    negative = check_span(word_b, tuple(second[setting.start:]), setting)
    assert not negative.omissions and len(negative.disjoint) >= 2
    return {
        "setting": setting.name, "first_omissions": first_probe.omissions,
        "second_omissions": second_probe.omissions, "corrupted_positions": (drop_a, drop_b, other),
        "predicted_letters": letters, "negative_disjoint_conflicts": negative.disjoint,
    }


def describe(case, physical, setting):
    words, stem, probes, stem_probes, pairs, tested_choices = case
    form_counts = {
        letter: dict(Counter(probes[panel, form].need for panel in range(9)))
        for form, letter in enumerate(FORM_IDS)
    }
    survivors = [{"panel": PANELS[panel], "form": FORM_IDS[form], "text": words[form],
                  "omissions": probe.omissions} for (panel, form), probe in probes.items() if probe.omissions]
    certificate = [{
        "panel": PANELS[panel], "stem": stem, "need": probe.need,
        "conflicts": [
            {"letters": [stem[i], stem[j]], "locations": locations(physical, panel, setting, (i, j))}
            for i, j in probe.disjoint
        ],
    } for panel, probe in stem_probes.items()]
    return {
        "form_counts": form_counts, "local_survivors": survivors, "joint_witnesses": pairs,
        "tested_pair_erasure_options": tested_choices,
        "stem_need": dict(Counter(probe.need for probe in stem_probes.values())),
        "stem_conflict_certificates": certificate,
        "local_disjoint_histogram": dict(Counter(len(probe.disjoint) for probe in probes.values())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    note = (ROOT / "notes/work/WORK_W253.md").read_text()
    protocol = note.split("### Follow-up 2 — Extra frame cell, repeat collapse and one uncertain cell\n", 1)[1]
    protocol = protocol.split("\nPending.\n", 1)[0].split("\n#### Outcome\n", 1)[0]
    rng = random.Random(CONTROL_SEED)
    controls = [plant(setting, rng) for setting in SETTINGS]
    print(f"Repair controls passed ({perf_counter() - clock:.3f}s)", flush=True)

    raw, bodies = read_direct()
    independent_raw, physical = replay.read_physical()
    assert raw == independent_raw
    eye = {setting.name: describe(check_menu(bodies, independent_raw, FORMS, setting), physical, setting)
           for setting in SETTINGS}
    witnesses = [hit for row in eye.values() for hit in row["joint_witnesses"]]
    observed = max((len(hit["predicted_letters"]) for hit in witnesses), default=0)
    null_scores = []
    if witnesses:
        null_rng = random.Random(NULL_SEED)
        for _ in range(DECOYS):
            decoys = shuffle_forms(null_rng)
            null_hits = (hit for setting in SETTINGS
                         for hit in check_menu(bodies, independent_raw, decoys, setting)[4])
            null_scores.append(max((len(row["predicted_letters"]) for row in null_hits), default=0))
    upper = 1 + sum(score >= observed for score in null_scores) if witnesses else None
    write_json("repair.json", {
        "started_utc": args.started_utc, "seconds": perf_counter() - clock,
        "script_sha256": file_hash(Path(__file__)), "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "control_seed": CONTROL_SEED, "controls": controls, "eye": eye,
        "observed_maximum": observed, "joint_witness_count": len(witnesses), "null_scores": null_scores,
        "tail_numerator": upper, "tail_denominator": len(null_scores) + 1 if witnesses else None,
    })
    for name, row in eye.items():
        print(name, "local", len(row["local_survivors"]), "joint", len(row["joint_witnesses"]),
              "stem need", row["stem_need"], "disjoint", row["local_disjoint_histogram"])
    print(f"Elapsed {perf_counter() - clock:.3f}s")


if __name__ == "__main__":
    main()
