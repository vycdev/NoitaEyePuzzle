"""Measure residual endpoint ambiguity even with the true synthetic source."""

from collections import Counter
import json
import sys
import time

from carrier import CASES as CARRIER_CASES, PREDICTIONS as CARRIER_PREDICTIONS, test
from carrier_audit import replay_background
from common import CASES, GENERATED, LABELS, LETTERS, OUTPUT, case_directory, dump, load
from fit import removed_blocks
from offset_audit import predecessor_distances
from replay import RUN, mask_parser
from unregistered import PREDICTIONS as UNREGISTERED_PREDICTIONS


EXPERIMENTS = {"carrier": (CARRIER_CASES, CARRIER_PREDICTIONS),
               "unregistered": (CASES, UNREGISTERED_PREDICTIONS)}


def contract(body, pool, positions):
    glyphs = body["glyphs"]
    blocks = removed_blocks(glyphs, set(pool), "linked")
    if blocks is None:
        return False
    first, last = positions[0], positions[-1]
    left = [(start, stop) for start, stop in blocks if stop <= first]
    right = [(start, stop) for start, stop in blocks if start > last]
    left_clean = first - sum(end - start for start, end in left)
    right_clean = len(glyphs) - last - 1 - sum(end - start for start, end in right)
    return len(left) == len(right) == 1 and left_clean >= 12 and right_clean >= 12


def check_contract(body, pool, positions):
    glyphs = body["glyphs"]
    dead = mask_parser(glyphs, set(pool), "linked", None)
    if dead is None:
        return False
    kept = [i for i in range(len(glyphs)) if i not in dead]
    first, last = kept.index(positions[0]), kept.index(positions[-1])
    starts = [match.start() for match in RUN.finditer(bytes(glyph in set(pool) for glyph in glyphs))]
    return (first >= 12 and len(kept) - 1 - last >= 12
            and sum(i < positions[0] for i in starts) == 1
            and sum(i > positions[-1] for i in starts) == 1)


def filter_contract(panel, pool, candidates):
    filtered = []
    for pair in candidates:
        result = all(contract(body, pool, positions) for body, positions in zip(panel, pair))
        assert result == all(check_contract(body, pool, positions) for body, positions in zip(panel, pair))
        if result:
            filtered.append(pair)
    return filtered


def compatible_source(body, positions, source):
    glyphs = [body["glyphs"][pos] for pos in positions]
    mapping = set(zip(source, glyphs))
    exact = len(mapping) == len(set(source)) == len(set(glyphs))
    assert exact == (predecessor_distances(source) == predecessor_distances(glyphs))
    return exact


def reencode_source(body, positions, source, pool, alias_letters):
    # This proves existence with free carrier letters and legal aliases.
    original = body["glyphs"]
    dead = mask_parser(original, set(pool), "linked", None)
    keep = [i for i in range(len(original)) if i not in dead]
    chart = {letter: original[pos] for letter, pos in zip(source, positions)}
    unused = iter(sorted(set(LABELS) - set(pool) - set(chart.values())))
    for letter in LETTERS:
        if letter not in chart:
            chart[letter] = next(unused)
    aliases = {letter: [chart[letter], next(unused)] for letter in LETTERS}
    for letter in alias_letters:
        aliases[letter].append(next(unused))
    inverse = {glyph: (letter, alias) for letter, glyphs in aliases.items() for alias, glyph in enumerate(glyphs)}
    clean = [inverse[original[pos]] for pos in keep]
    first = keep.index(positions[0])
    assert clean[first:first + len(source)] == [(letter, 0) for letter in source]
    tail_glyphs = sorted(inverse)
    for i in range(len(dead)):
        last_glyph = aliases[clean[-1][0]][clean[-1][1]]
        glyph = tail_glyphs[1] if last_glyph == tail_glyphs[0] else tail_glyphs[0]
        clean.append(inverse[glyph])
    clear = [aliases[letter][alias] for letter, alias in clean]
    del clear[-len(dead):]
    bursts = []
    for match in RUN.finditer(bytes(glyph in set(pool) for glyph in original)):
        start, stop = match.span()
        glyphs = original[start:stop + (stop - start)]
        at = sum(pos < start for pos in keep)
        bursts.append([at, glyphs])
    for at, glyphs in reversed(bursts):
        clear[at:at] = glyphs
    assert clear == original
    return {"copy_offset": first, "primary_and_alternate_charts": aliases,
            "untrimmed_source": "".join(letter for letter, _ in clean),
            "alias_indices": [alias for _, alias in clean], "bursts": bursts, "trim": len(dead)}


def evaluate(experiment):
    start = time.monotonic()
    size, path = EXPERIMENTS[experiment]
    predictions = load(path)
    manifest = load(GENERATED / experiment / "manifest.json")
    counts = Counter()
    witnesses = []
    detail = []
    for case in range(size):
        truth = load(case_directory(experiment, "truth", case) / "key.json")
        true_pool = truth["pool"]
        source = truth["fragments"][-1]["source"]
        row = {}
        for arm in ("linked", "permuted"):
            panel = load(case_directory(experiment, "withheld", case) / f"{arm}.json")
            expected = []
            for latent in truth["bodies"][-2:]:
                _, positions = replay_background(latent["base"][arm], latent["background"],
                                                  latent["trimmed"], true_pool)
                expected.append([positions[pos] for pos in latent["key"][arm]["copy_positions"]])
            prediction = predictions["cases"][case][arm]["linked"]
            pool = prediction["pool"]
            filtered = {
                name: filter_contract(panel, pool, prediction[name])
                for name in ("matches", "with_reference")
            }
            row[arm] = {"unique_source_free": len(filtered["matches"]) == 1,
                        "unique_ref": len(filtered["with_reference"]) == 1,
                        "exact_source_free": pool == true_pool and filtered["matches"] == [expected],
                        "exact_ref": pool == true_pool and filtered["with_reference"] == [expected],
                        "old_ref_exact": pool == true_pool and prediction["with_reference"] == [expected]}
            counts.update({f"{arm}:{key}": result for key, result in row[arm].items()})
            if arm == "linked":
                oracle = test(panel, true_pool, "linked", {}, None)
                legal = filter_contract(panel, true_pool, oracle["matches"])
                compatible = [pair for pair in legal if all(
                    compatible_source(body, pos, source) for body, pos in zip(panel, pair)
                )]
                assert expected in compatible
                counts["oracle_unique"] += len(compatible) == 1
                counts["oracle_ambiguous"] += len(compatible) > 1
                row["exact_source_legal_pairs"] = len(compatible)
                for pair in compatible:
                    if pair == expected:
                        continue
                    proofs = [reencode_source(body, pos, source, true_pool, manifest["alias_letters"])
                              for body, pos in zip(panel, pair)]
                    if not witnesses:
                        witnesses.append({"case": case, "source": source, "original": expected,
                                          "alternate": pair, "physical_replay": proofs})
                    counts["alternate_pairs_reencrypted"] += 1
        detail.append(row)
    result = {"counts": counts, "rows": detail, "witnesses": witnesses, "seconds": time.monotonic() - start}
    dump(OUTPUT / f"endpoints_{experiment}.json", result)
    print(json.dumps({**counts, "seconds": result["seconds"]}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in EXPERIMENTS:
        raise SystemExit("usage: endpoint.py carrier|unregistered")
    evaluate(sys.argv[1])
