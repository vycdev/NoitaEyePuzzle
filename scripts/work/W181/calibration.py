"""Fresh calibration of W181 with one-repeat and natural Finnish controls."""

import json
import random
import time
from collections import Counter
from itertools import groupby

from audit import independent_score, kernel, no_double
from controls import (LENGTHS, RUNE, SHARED, SHARED_WIDTH, WORD, assemble, chart, check_packet,
                      crop, normalized_runes)
from run import KALEVALA, ROOT, read_atlas
from scan import HOLD, NAMES, WIDTH, score

OUTPUT = ROOT / "results/work/W181/calibration.json"
COUNT = 96
ARMS = {
    "unlink_inner": ((4,), 1813041, 1813042),
    "unlink_outer": ((5,), 1813051, 1813052),
}
PLAIN_SEED = 1813000


def chart_diagnostic(plant, result, atlas):
    p06 = next(row for row in atlas if row[0] == "P06")
    _, source, left_at, target, right_at, size = p06
    core = plant[source][left_at:left_at + size]
    assert source == "E3"
    excess = size - len(set(core))
    unseen = Counter()
    oracle_hits = 0
    witnesses = 0
    for at, row in result.hits[source].items():
        offset = at - left_at
        if row[1:5] not in result.nominated or not 0 <= offset <= size - WIDTH:
            continue
        retained = set(core[:offset] + core[offset + WIDTH:])
        missing = tuple(role for role, value in zip("XTIV", row) if value not in retained)
        unseen["".join(missing) or "all_known"] += 1
        witnesses += not missing
        # The complete chart can be read from the supplied synthetic tract,
        # including the positions withheld from the blinded prediction.
        for pid, a, lo, b, hi, width in atlas:
            if pid not in ("P06", "P07", "P08"):
                continue
            assert a == source and lo == left_at and width == size
            dst = plant[b][hi:hi + size]
            forward = dict(zip(core, dst))
            real = result.hits[b][hi + offset]
            assert tuple(forward[value] for value in row) == real
            oracle_hits += 1
    assert len(result.cross_cut) == 3 * witnesses
    return excess, unseen, oracle_hits


def paired_arm(runes, atlas, edits, seed, decoy_seed):
    rng = random.Random(seed)
    decoy_rng = random.Random(decoy_seed)
    counts = Counter()
    chart_excess = Counter()
    roles = Counter()
    rows = []
    for case in range(COUNT):
        plant, decoy, planted, origins, _ = assemble(runes, rng, decoy_rng, edits)
        a, b, _, _, checks = check_packet(plant, decoy, planted, atlas, edits)
        preserved_role = (0, 5) if edits == (4,) else (2, 4)
        preserved = sum(
            decoy[name][start + preserved_role[0]] == decoy[name][start + preserved_role[1]]
            for name in NAMES for start in planted[name]
        )
        excess, unseen, oracle_hits = chart_diagnostic(plant, a, atlas)
        chart_excess[excess] += 1
        roles.update(unseen)
        counts["plant_passes"] += bool(a.passing)
        counts["decoy_passes"] += bool(b.passing)
        counts["true_occurrences"] += checks["body_motifs"]
        counts["unbroken_pair_preserved"] += preserved
        counts["plant_postcut_motifs"] += sum(map(len, a.hits.values()))
        counts["decoy_postcut_motifs"] += sum(map(len, b.hits.values()))
        counts["exact_cross_cut_hits"] += len(a.cross_cut)
        counts["oracle_cross_cut_hits"] += oracle_hits
        counts["packets_with_oracle_cross_cut"] += oracle_hits > 0
        counts["packets_with_masked_cross_cut"] += bool(a.cross_cut)
        rows.append({
            "case": case + 1, "plant_score": a.statistic, "decoy_score": b.statistic,
            "nominations": len(a.nominated), "missing_roles": unseen, "core_excess": excess,
            "oracle_cross_cut": oracle_hits, "observed_cross_cut": len(a.cross_cut),
            "common_excerpt": origins["E3"][1],
        })
    return {
        "seeds": [seed, decoy_seed], "counts": counts, "rows": rows,
        "masked_role_histogram": roles, "repeat_excess_histogram": chart_excess,
        "passes_rate_bars": counts["plant_passes"] >= 72 and counts["decoy_passes"] <= 8,
    }


def plain_runes():
    content = KALEVALA.read_text(encoding="utf-8-sig")
    content = content[:content.index("*** END OF THE PROJECT GUTENBERG EBOOK")]
    texts = RUNE.split(content)[1:]
    assert len(texts) == 50
    result = []
    for rune in texts:
        verses = [line for line in rune.splitlines()
                  if line.startswith("  ") and not line.startswith("   ")]
        words = WORD.findall(" ".join(verses).lower())
        wire = "".join(words).replace("'", "").replace("’", "")
        result.append(("".join(char for char, _ in groupby(wire)), ()))
    return result


def plain_packet(runes, rng):
    shared = crop(runes, SHARED_WIDTH, rng)
    master = chart(rng)
    encoded = {}
    for name in NAMES:
        size = LENGTHS[name]
        local = chart(rng) if name in HOLD else master
        inverse = {value: char for char, value in local.items()}
        for _ in range(10_000):
            if name in SHARED:
                at = SHARED[name]
                before = crop(runes, at, rng)
                after = crop(runes, size - at - SHARED_WIDTH, rng)
                body = before.plant + shared.plant + after.plant
            else:
                body = crop(runes, size, rng).plant
            if no_double(body):
                break
        else:
            raise RuntimeError("uninserted crop join cap")
        encoded[name] = [local[char] for char in body]
        assert "".join(inverse[value] for value in encoded[name]) == body
    return encoded, shared.origin


def plain_arm(atlas):
    rng = random.Random(PLAIN_SEED)
    runes = plain_runes()
    counts = Counter()
    rows = []
    for case in range(COUNT):
        encoded, origin = plain_packet(runes, rng)
        for pid, a, lo, b, hi, size in atlas:
            if 6 <= int(pid[1:]) <= 17:
                assert kernel(encoded[a][lo:lo + size]) == kernel(encoded[b][hi:hi + size])
        a = score(encoded, atlas)
        assert a == independent_score(encoded, atlas)
        hits = sum(map(len, a.hits.values()))
        counts["packet_passes"] += bool(a.passing)
        counts["packets_with_any_motif"] += hits > 0
        counts["packets_with_nominated_middle"] += bool(a.nominated)
        counts["motifs"] += hits
        rows.append({"case": case + 1, "origin": origin, "motifs": hits,
                     "nominations": len(a.nominated), "statistic": a.statistic})
    return {"seed": PLAIN_SEED, "counts": counts, "rows": rows,
            "passes_rate_bar": counts["packet_passes"] <= 8}


def main():
    start = time.perf_counter()
    atlas = read_atlas()
    runes = normalized_runes(KALEVALA)
    controls = {name: paired_arm(runes, atlas, *arm) for name, arm in ARMS.items()}
    plain = plain_arm(atlas)
    report = {
        "per_arm": COUNT, "paired": controls, "uninserted": plain,
        "wall_seconds": time.perf_counter() - start,
    }
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "paired": {name: arm["counts"] for name, arm in controls.items()},
        "paired_excess": {name: arm["repeat_excess_histogram"] for name, arm in controls.items()},
        "plain": plain["counts"], "wall_seconds": report["wall_seconds"],
    }))


if __name__ == "__main__":
    main()
