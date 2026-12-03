"""Replay distinct authentic verse controls through the whole W200 placement driver."""

import json
import random
from itertools import product
from time import perf_counter

from scripts import corpus
from scripts.work.W200 import protocol as p
from scripts.work.W200.replay import direct_grade
from scripts.work.W200.screen import plant_chart, screen, utc_now


def other_tracts(rng):
    shapes = {"before_jaw": ((21, 22), 6), "jaw_after": ((22, 22), 6), "jaw": ((22,), 5)}
    source = p.SOURCE.read_text(encoding="utf-8-sig").splitlines()
    stop = next(i for i, line in enumerate(source) if line.startswith("*** END OF"))
    selected = {}
    for kind, (lengths, forecasts) in shapes.items():
        candidates = {}
        for i in range(446, stop - len(lengths) + 1):
            origins = range(i + 1, i + len(lengths) + 1)
            if any(line in (18644, 18645, 18646) for line in origins):
                continue
            physical_lines = source[i:i + len(lengths)]
            if any(not line.startswith("  ") or line.startswith("   ") for line in physical_lines):
                continue
            quote = list(map(p.letters, physical_lines))
            if tuple(map(len, quote)) != lengths:
                continue
            text = "".join(quote)
            train = len(quote[0]) if len(quote) == 2 else len(text) - 6
            tract = p.Tract(kind, text, train)
            if len(tract.forecast_offsets) == forecasts:
                candidates.setdefault(text, (list(origins), tract))
        chosen = rng.sample(list(candidates.values()), k=8)
        selected[kind] = {"candidate_count": len(candidates), "draws": chosen}
    return selected


def no_doubles(rng, length):
    ranks = [rng.randrange(83)]
    for _ in range(length - 1):
        compressed = rng.randrange(82)
        ranks.append(compressed + (compressed >= ranks[-1]))
    return ranks


def pupil_rows(raw):
    triples = [tuple(map(int, _base_five(value))) for value in raw]
    top, bottom = [], []
    for offset in range(0, len(triples), 2):
        a, b, c = triples[offset]
        top.extend((a, b))
        bottom.append(c)
        if offset + 1 < len(triples):
            a, b, c = triples[offset + 1]
            top.append(c)
            bottom.extend((b, a))
    return [top, bottom]


def _base_five(value):
    first, rest = divmod(value, 25)
    second, third = divmod(rest, 5)
    return f"{first}{second}{third}"


def placements(tract, passages, body_lengths):
    for passage, legs in passages.items():
        for offsets in product(range(4), repeat=2):
            boundaries = [leg.end if tract.name == "jaw" else body_lengths[leg.panel] for leg in legs]
            if all(leg.start + off + len(tract.text) <= end
                   for leg, off, end in zip(legs, offsets, boundaries)):
                yield passage, legs, offsets


def target_passes(tract, placements, passage, offsets, framing):
    assessments = [leg[off] for leg, off in zip(placements[tract.name][passage], offsets)]
    return all(score is not None and score[framing][0] == len(tract.text)
               and score[framing][2] >= 3 for score in assessments)


def replay_physical(whole, tract, chart, planted, start, rate):
    raw = [50] + whole
    recovered = [t["value"] for t in corpus.triangles(pupil_rows(raw))]
    if recovered != raw:
        raise ValueError("Synthetic physical panel round trip changed its ranks")
    target = recovered[start + 1:start + 1 + len(tract.text)]
    if target != planted:
        raise ValueError("Synthetic plant offset differs after marker stripping")
    inverse = {rank: letter for letter, rank in chart.items()}
    decoded_ranks = [(glyph - (start + i) * rate) % 83 for i, glyph in enumerate(target)]
    if direct_grade(tract.text, tract.train, decoded_ranks) != [
        len(tract.text), None, len(tract.forecast_offsets)
    ]:
        raise ValueError("Independent practice forecast check disagrees")
    decoded = "".join(inverse[rank] for rank in decoded_ranks)
    replayed = [(chart[letter] + (start + i) * rate) % 83 for i, letter in enumerate(decoded)]
    if decoded != tract.text or replayed != target:
        raise ValueError("Independent synthetic physical re-encryption failed")


def practice(rng, tracts, passages, body_lengths):
    outcomes = []
    for kind, group in tracts.items():
        for lines, tract in group["draws"]:
            passage, legs, offsets = rng.choice(list(placements(tract, passages, body_lengths)))
            starts = [leg.start + offset for leg, offset in zip(legs, offsets)]
            for rate in (0, 1):
                input_bodies = {name: no_doubles(rng, size) for name, size in body_lengths.items()}
                final = len(tract.text)
                for leg, start in zip(legs, starts):
                    chart, raw, _ = plant_chart(rng, tract, start, rate)
                    input_bodies[leg.panel][start:start + final] = raw
                    replay_physical(input_bodies[leg.panel], tract, chart, raw, start, rate)
                summary, scores = screen({kind: tract}, passages, input_bodies, retain_scores=True)
                if not target_passes(tract, scores, passage, offsets, rate):
                    raise ValueError(f"Specified practice placement fails at {passage} {offsets}")
                right_leg = legs[1]
                holdout = tract.forecast_offsets[0]
                body_index = starts[1] + holdout
                corrected = next(rank for rank in range(83) if rank not in chart.values())
                corrupt_body = list(input_bodies[right_leg.panel])
                corrupt_body[body_index] = (corrected + rate * body_index) % 83
                corrupted = dict(input_bodies, **{right_leg.panel: corrupt_body})
                _, bad_scores = screen({kind: tract}, passages, corrupted, retain_scores=True)
                if target_passes(tract, bad_scores, passage, offsets, rate):
                    raise ValueError("Practice holdout corruption passed")
                changed_atlas = passages.copy()
                clipped = input_bodies.copy()
                boundary = starts[1] + final - 1
                if kind == "jaw":
                    changed_atlas[passage] = legs[0], p.Leg(right_leg.panel, right_leg.start, boundary)
                else:
                    clipped[right_leg.panel] = input_bodies[right_leg.panel][:boundary]
                _, clipped_scores = screen({kind: tract}, changed_atlas, clipped, retain_scores=True)
                if clipped_scores[kind][passage][1][offsets[1]] is not None:
                    raise ValueError("Practice boundary clipping did not remove the placement")
                outcomes.append({
                    "kind": kind, "physical_lines": lines, "passage": passage, "offsets": offsets,
                    "rate": rate, "positive": True, "holdout_rejected": True, "clipped": True,
                    "other_qualified_at_same_rate": summary[kind]["all"][str(rate)]["qualified"] - 1,
                })
    return outcomes


def main():
    started, wall = utc_now(), perf_counter()
    rng = random.Random(200102)
    tracts = other_tracts(rng)
    initial = json.loads((p.RESULTS / "SCREEN.json").read_text(encoding="utf-8"))
    results = practice(rng, tracts, p.passages_from_atlas(), initial["body_lengths"])
    result = {
        "started_utc": started, "finished_utc": utc_now(), "seconds": perf_counter() - wall,
        "source_pool": {name: data["candidate_count"] for name, data in tracts.items()},
        "results": results,
    }
    with (p.RESULTS / "PRACTICE.json").open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "results"}, indent=2))


if __name__ == "__main__":
    main()
