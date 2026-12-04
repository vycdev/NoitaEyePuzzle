"""W239 exact whole-word boundary masks at physical starts."""

import itertools
import json
import random
import time
from dataclasses import dataclass

from replay import equality_exact, physical_replay
from screen import Panel, bind, literal_words, load_csv, sites, source_controls, write_json


SEED = 239041


@dataclass(frozen=True)
class Layout:
    mask: tuple
    letters: str
    retained: tuple


def layouts(words):
    out = []
    for mask in itertools.product((0, 1), repeat=len(words) - 1):
        physical = "".join(token + (" " if keep else "") for token, keep in zip(words, (*mask, 0)))
        retained = tuple(i for i, current in enumerate(physical) if current != " ")
        assert "".join(physical[i] for i in retained) == "".join(words)
        out.append(Layout(mask, physical, retained))
    return out


def clips(panels, all_words):
    nominal = ([], [])
    for kind, words in enumerate(all_words):
        for layout in layouts(words):
            width = len(layout.letters)
            for panel_id, start in sites(panels, width):
                values = panels[panel_id].values[start:start + width]
                unframed = tuple(values[i] for i in layout.retained)
                reference = []
                pos = start
                for word, keep in zip(words, (*layout.mask, 0)):
                    reference.extend(panels[panel_id].values[pos:pos + len(word)])
                    pos += len(word) + keep
                assert tuple(reference) == unframed and pos == start + width
                nominal[kind].append(((panel_id, start, layout.mask), layout.letters, values, unframed))
    return nominal


def test_law(all_words, observed, opaque):
    accepted = ([], [])
    for kind, group in enumerate(observed):
        for where, layout_letters, values, unframed in group:
            letters, glyphs = ("".join(all_words[kind]), unframed) if opaque else (layout_letters, values)
            result = bind(letters, glyphs)
            assert (result is not None) == equality_exact(letters, glyphs)
            if result is not None:
                accepted[kind].append((where, letters, glyphs, result))
    pairs = []
    triples = []
    for (pos_a, a, x, chart), (pos_b, b, y, _) in itertools.product(*accepted):
        if pos_a[0] == pos_b[0]:
            continue
        joint = bind(b, y, chart)
        assert (joint is not None) == equality_exact(a + b, x + y)
        if joint is None:
            continue
        forced = [i for i, letter in enumerate(b) if letter != " " and letter in a]
        start = sum(map(len, all_words[1][:2]))
        stripped_to_retained = [i for i, char in enumerate(b) if char != " "]
        root_cells = stripped_to_retained[start:start + 4]
        assert len(forced) == 18 and all(i in forced for i in root_cells)
        assert "".join(b[i] for i in root_cells) == "SILM"
        assert all(chart[0][b[i]] == y[i] for i in forced)
        pairs.append((pos_a, pos_b))
        for kind, group in enumerate(accepted):
            for pos_c, c, z, _ in group:
                if len({pos_a[0], pos_b[0], pos_c[0]}) != 3:
                    continue
                triple = bind(c, z, joint)
                assert (triple is not None) == equality_exact(a + b + c, x + y + z)
                if triple is not None:
                    triples.append((pos_a, pos_b, kind, pos_c))
    return {
        "menu": [len(x) for x in observed], "solos": [[p for p, *_ in arm] for arm in accepted],
        "pairs": pairs, "triples": triples,
    }


def evaluate(panels, words):
    observed = clips(panels, words)
    fixed = test_law(words, observed, False)
    opaque = test_law(words, observed, True)
    for kind in ("pairs", "triples"):
        assert set(fixed[kind]) <= set(opaque[kind])
    return fixed, opaque


def arm_patches(words, enc, masks, insert_at, rng):
    flat = "".join(words)
    positions = [sum(map(len, words[:i+1])) for i, keep in enumerate(masks) if keep]
    position, = positions
    divided = tuple(enc[letter] for letter in flat)
    removed = {enc[flat[position - 1]], enc[flat[position]]}
    alias = rng.choice([glyph for letter, glyph in enc.items() if letter != " " and letter in flat and glyph not in removed])
    fixed = divided[:position] + (enc[" "],) + divided[position:]
    opaque = divided[:position] + (alias,) + divided[position:]
    moved = divided[:insert_at] + (enc[" "],) + divided[insert_at:]
    return fixed, opaque, moved


def plants(panels, words):
    rng = random.Random(SEED)
    alphabet = sorted(set(" ".join(itertools.chain.from_iterable(words))))
    results = []
    for case in range(24):
        chart = dict(zip(alphabet, rng.sample(range(83), len(alphabet))))
        a, b = words
        mask_a = (1,)
        mask_b = tuple(int(i == case % 3) for i in range(3))
        masks = (mask_a, mask_b)
        patches = (arm_patches(a, chart, mask_a, len(a[0]), rng), arm_patches(b, chart, mask_b, 1, rng))
        locations = []
        placed = {}
        third_kind = case % 2
        for k in (0, 1, third_kind):
            variants = patches[k]
            panel_id, start = rng.choice([site for site in sites(panels, len(variants[0])) if site[0] not in placed])
            locations.append((panel_id, start, masks[k]))
            placed[panel_id] = (start, variants)
        arms = ([], [], [])
        for panel_id, panel in enumerate(panels):
            start, variants = placed.get(panel_id, (-1, ((), (), ())))
            streams = ([], [], [])
            stop = start + len(variants[0])
            for i in range(len(panel.values)):
                if start <= i < stop:
                    for stream, variant in zip(streams, variants):
                        stream.append(variant[i - start])
                else:
                    excluded = {stream[-1] for stream in streams if stream}
                    if i == start - 1:
                        excluded.update(variant[0] for variant in variants)
                    common = rng.choice([glyph for glyph in range(83) if glyph not in excluded])
                    for stream in streams:
                        stream.append(common)
            for arm, stream in zip(arms, streams):
                assert all(x != y for x, y in zip(stream, stream[1:]))
                arm.append(Panel(tuple(stream), panel.starts))
        triple = (*locations[:2], third_kind, locations[2])
        fixed, opaque, moved = [evaluate(arm, words) for arm in arms]
        assert all(triple in law["triples"] for law in fixed)
        assert not opaque[0]["triples"] and triple in opaque[1]["triples"]
        assert not moved[0]["triples"] and not moved[1]["triples"]
        results.append({"triple": triple, "fixed": list(score(fixed)), "opaque": list(score(opaque))})
    return results


def score(responses):
    return tuple(len(responses[1][kind]) for kind in ("triples", "pairs"))


def main():
    start = time.perf_counter()
    words, _ = literal_words()
    panels, csv_rows = load_csv()
    physical_replay(panels, csv_rows)
    controls = plants(panels, words)
    observed = evaluate(panels, words)
    eye = score(observed)
    draws, proposals = source_controls(words)
    nulls = []
    for altered in draws:
        response = evaluate(panels, altered)
        nulls.append({"score": score(response), "solo_counts": [[len(x) for x in arm["solos"]] for arm in response]})
    tail = 1 + sum(row["score"] >= eye for row in nulls)
    report = {
        "eye": observed, "eye_score": eye, "tail": (tail, 400), "source_nulls": nulls,
        "controls": controls, "source_proposals": proposals, "elapsed_seconds": time.perf_counter() - start,
    }
    write_json("separators.json", report)
    print(json.dumps({
        "eye_score": eye, "tail": (tail, 400), "menus": [arm["menu"] for arm in observed],
        "solo_counts": [[len(x) for x in arm["solos"]] for arm in observed], "elapsed": report["elapsed_seconds"],
    }))


if __name__ == "__main__":
    main()
