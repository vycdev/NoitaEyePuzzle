"""Generate the frozen small wrong-opening perturbations and time their rejection."""

from collections import Counter
from itertools import combinations
from random import Random
from statistics import median

from sf1965_run import (
    DEV, NEAR_CPU, OUT, WORK, begin, check_freeze, checkpoint, clock, crib_case,
    environment, frozen_prior, hard_end, load_case, read, run_batch, write,
)


COUNTS = {"boundary": 3, "letter": 3, "two-edit": 2, "fork-swap": 2}
REDUCED = {"boundary": 1, "letter": 1, "two-edit": 2, "fork-swap": 1}


def apply(rows, changes):
    variant = [row.copy() for row in rows]
    for m, t, new in changes:
        variant[m][t] = new
    return variant


def tree_conflicts(cipher, cribs):
    """Compare the equality partitions of all supplied ciphertext and crib prefixes."""
    conflicts = 0
    for t in range(1, len(cribs[0]) + 1):
        names, glyphs = {}, {}
        for cipher_row, crib_row in zip(cipher, cribs, strict=True):
            x, y = tuple(cipher_row[:t]), tuple(crib_row[:t])
            conflicts += (names.setdefault(x, y) != y or glyphs.setdefault(y, x) != x)
    return conflicts


def variants(cipher, plaintext, k, label):
    """Prefer opening-tree-compatible edits, with a fixed tie order."""
    rows = [row[:k] for row in plaintext]
    space = 26
    frequency = Counter(x for row in rows for x in row)
    pools = {kind: [] for kind in COUNTS}
    for m, line in enumerate(plaintext):
        for t, old in enumerate(line[:k]):
            if old == space:
                if t == 0 or line[t - 1] == space or line[t + 1] == space:
                    continue
                for neighbor in (t - 1, t + 1):
                    if not (0 < neighbor < k and line[neighbor] != space):
                        continue
                    changes = ((m, t, line[neighbor]), (m, neighbor, space))
                    moved = apply(rows, changes)[m]
                    # Disallow making an empty word, including across the crib edge.
                    before, after = moved[neighbor - 1], line[k] if neighbor == k - 1 else moved[neighbor + 1]
                    if before != space and after != space:
                        pools["boundary"].append(changes)
            else:
                for replacement in range(space):
                    if replacement != old and (frequency[old] > 1 or frequency[replacement] > 0):
                        pools["letter"].append(((m, t, replacement),))
    # Limit the double-edit pool to a seeded sample across message pairs.
    # Both edits can change letters, or one can move a nearby word boundary.
    rng = Random(f"SPACEFREE1965/{label}/{k}")
    edits = pools["boundary"] + pools["letter"]
    rng.shuffle(edits)
    coherent = [edit for edit in edits if not tree_conflicts(cipher, apply(rows, edit))]
    double_pool = coherent[:96] + edits[:48]
    for left, right in combinations(double_pool, 2):
        if left[0][0] != right[0][0]:
            pools["two-edit"].append(tuple(sorted(left + right)))
    for m, other in combinations(range(len(rows)), 2):
        fork = next((p for p, (x, y) in enumerate(zip(rows[m], rows[other])) if x != y), k)
        if 0 < fork < k:
            pools["fork-swap"].append(tuple(
                (i, t, rows[j][t]) for i, j in ((m, other), (other, m))
                for t in range(fork, k) if rows[i][t] != rows[j][t]))
    picked = {}
    used = set()
    for kind, count in COUNTS.items():
        candidates = sorted(set(pools[kind]))
        rng.shuffle(candidates)
        candidates.sort(key=lambda changes: tree_conflicts(cipher, apply(rows, changes)))
        picked[kind] = []
        for changes in candidates:
            result = apply(rows, changes)
            distinct = tuple(map(tuple, result))
            if distinct in used:
                continue
            used.add(distinct)
            details = [[m, t, rows[m][t], x] for m, t, x in changes]
            picked[kind].append((result, details, tree_conflicts(cipher, result)))
            if len(picked[kind]) == count:
                break
        assert len(picked[kind]) == count, (label, k, kind, len(picked[kind]))
    return picked


def prepare_variants(k, counts):
    cases, descriptions = {}, {}
    for label in DEV:
        plant, answer = load_case(frozen_prior(), label, "plant")
        pool = variants(plant["ciphertext"], answer["plaintext"], k, label)
        for kind, limit in counts.items():
            for i, (opening, edits, conflicts) in enumerate(pool[kind][:limit], 1):
                tag = f"{label}-{kind}-{i}"
                cases[tag] = tag, crib_case(plant, answer, opening, k), answer
                descriptions[tag] = dict(category=kind, edits=[dict(message=m + 1, position=t + 1,
                    planted=old, guessed=x) for m, t, old, x in edits],
                    opening_tree_conflicts=conflicts)
    # Round-robin across decks and edit kinds, starting with one of each.
    order = [f"{label}-{kind}-{i}" for i in range(1, max(counts.values()) + 1)
             for kind, limit in counts.items() if i <= limit for label in DEV]
    return [cases[tag] for tag in order], descriptions


def summarize(rows, planned):
    keyed = [tag for tag, row in rows.items() if row["solver"]["mechanical_keys"]]
    capped = [tag for tag, row in rows.items() if row["solver"]["status"] == "CAPPED"]
    exhausted = [row["solver"]["cpu_seconds"] for row in rows.values()
                 if row["solver"]["status"] == "KEYLESS"]
    middle = median(exhausted) if exhausted else None
    total = sum(row["solver"]["cpu_seconds"] for row in rows.values())
    return dict(planned=planned, completed=len(rows), exhausted_keyless=len(exhausted),
                share_exhausted=len(exhausted) / len(rows) if rows else None,
                median_exhaustion_cpu_seconds=middle, false_reads=keyed, capped=capped,
                implied_exhaustions_per_cpu_hour_at_median=3600 / middle if middle else None,
                observed_exhaustions_per_cpu_hour=3600 * len(exhausted) / total if total else None,
                total_cpu_seconds=total)


def run():
    environment(WORK / "tmp")
    plan_path = OUT / "NEAR_PLAN.json"
    end = begin("STAGE5")
    start = read(OUT / "STAGE5_START.json")
    k = read(OUT / "STAGE2.json")["lowest_reading_k"]
    if k is None:
        checkpoint("STAGE5", status="GATED", reason="Neither K24 pilot read")
        return
    commit = check_freeze()
    remaining = hard_end() - start["awake_clock"]
    reduced = remaining < 3000
    counts = REDUCED if reduced else COUNTS
    tasks, variants_by_tag = prepare_variants(k, counts)
    write(plan_path, dict(k=k, reduced=reduced, awake_seconds_remaining_at_start=remaining,
                          counts_per_deck=counts, variants=variants_by_tag, checkpoint=clock()))
    batch = run_batch("NEAR", tasks, k, end, commit, NEAR_CPU, near=True)
    rows = batch["cases"]
    summaries = {label: summarize({tag: row for tag, row in rows.items() if tag.startswith(label + "-")},
                                  sum(counts.values())) for label in DEV}
    checkpoint("STAGE5", status=batch["status"], k=k, reduced=reduced,
               overall=summarize(rows, len(tasks)), per_deck=summaries, unstarted=batch["unstarted"])


if __name__ == "__main__":
    run()
