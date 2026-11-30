"""Freeze, validate and run the single-worker step 2119 Noita pilot."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from importlib.metadata import version
from itertools import product
import json
from pathlib import Path
from random import Random
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

from fd2083_practice import ALPHABET, book_tokens
from sc2082k_counts import audit_basics, protected_ends, shuffle
from sp2119_model import fork_rows, paired_sheet, rng_seed, source_factory
from sp2119_score import (
    ARMS, DEPTHS, KINDS, OFFSETS, PRIMARY_K, THRESHOLD, WINDOWS, auc, counts,
    excess, eye_forks, measure, pool, value,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/sharedpost_2119_20261130"
GEN = OUT / "generated"
EYE = "data/derived/trigrams.csv"
EYE_PIN = "5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466"
GEOMETRY = (
    "results/windowimply_2013_20261128/FREEZE.json",
    "results/schedprice_2027_20261128/TIES.json",
    "results/windowlegal_2011_20261128/EYE_LAYOUT.json",
    "results/postdiv_1272_20261110/CURVE.csv",
)
BOOK_BASE = "generated/noadj_1775/sources"
BOOKS = {
    "en": ((79525, "6e12e71c660999f1293db72ef9ea3dc41e708efe504ada5da4b5fe0b4b03308d"),
           (79731, "9a8f85ace727f161cf212508567a63b30b4efe083bf6b0c8cde72bc84a385be4")),
    "fi": ((79898, "44cfd06883c8bdbfc6017580eba11319f335340d1e44ec1c3f660ae8265a86fb"),
           (79956, "54e7e168663c84bb15eed660f36126cdc3aec0a100bae3def1c8f20a0e7de2b2")),
}
CODE = tuple(f"scripts/{name}.py" for name in (
    "sp2119_run", "sp2119_score", "sp2119_model", "fd2083_practice", "wl2011_cases",
    "sc2082k_counts", "nj1775_model", "el1774_model", "wm2068_sheets",
    "cd1917_intake", "ra1941_model", "mk1961_practice", "jp1746_model", "cz1759_model",
))
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
DRAWS = 20
N_SHUFFLES = 20
MIN_AUC = {"independent": .90, "template": .80}
MAX_NULL_FLAGS = 2
LR_BINS = (-10, 0, 10, 20, 30)
START = OUT / "START.json"


def read(path):
    return json.loads(path.read_bytes())


def write(path, data, compact=False):
    tmp = path.with_suffix(path.suffix + ".tmp")
    style = dict(separators=(",", ":")) if compact else dict(indent=2)
    tmp.write_text(json.dumps(data, sort_keys=True, **style) + "\n")
    tmp.replace(path)


def sha(data):
    return sha256(data).hexdigest()


def pin(path):
    data = (ROOT / path).read_bytes()
    return dict(path=str(path), sha256=sha(data), bytes=len(data))


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW)


def now():
    return datetime.now(timezone.utc).isoformat()


def checkpoint(name, **data):
    start = read(START)
    write(OUT / f"{name}.json", dict(utc=now(), awake_s=awake() - start["start_awake"], **data))


def stage_clock(stage):
    start = read(START)
    deadline = start["start_awake"] + start["hard_awake_seconds"]
    stage_start = awake()
    reserve = 120
    if stage == 1:
        remaining = deadline - stage_start - reserve
        assert remaining >= 180, "Insufficient awake time for pilot and closeout"
        draws = DRAWS if remaining >= 480 else 10
    else:
        draws = 0
    checkpoint(f"STAGE{stage}_START", deadline_in_awake_s=deadline - stage_start,
               draws_per_cell=draws, eye_reads_before_stage=0)

    def tick():
        if awake() >= deadline - reserve:
            raise TimeoutError(f"Stage {stage} reached the awake-time closeout reserve")

    tick()
    return tick, process_time(), draws


def geometry():
    repaired = read(ROOT / GEOMETRY[0])["layout"]
    ties = read(ROOT / GEOMETRY[1])
    old = read(ROOT / GEOMETRY[2])
    layout = dict(n=83, lengths=LENGTHS, windows=ties["trim_windows"],
                  opening_tree=old["opening_tree"],
                  opening_pairs=fork_rows(old["opening_tree"], LENGTHS))
    assert old["lengths"] == LENGTHS and sum(LENGTHS) == 1027
    assert all(repaired[k] == layout[k] for k in ("n", "lengths", "windows", "opening_tree"))
    assert ties["opening_tree"] == layout["opening_tree"]
    assert repaired["opening_pairs"] == old["opening_pairs"] == ties["opening_pairs"] == [
        row[:3] for row in layout["opening_pairs"]
    ]
    forks = {(i, j): d for i, j, d, _ in layout["opening_pairs"]}
    assert Counter(forks.values()) == {2: 18, 5: 9, 9: 3, 20: 3, 24: 3}
    edges = set()
    for i, s, j, t, width in layout["windows"]:
        assert forks[i, j] < min(s, t) and s + width <= LENGTHS[i] and t + width <= LENGTHS[j]
        assert s != t
        edges.update(((i, s + d), (j, t + d)) for d in range(width))
    assert [[list(a), list(b)] for a, b in sorted(edges)] == ties["trim_edges"]
    assert len(layout["windows"]) == 18 and len(edges) == 246
    with (ROOT / GEOMETRY[3]).open(newline="") as file:
        first = list(csv.DictReader(file))[:16]
    historical = {}
    for label, depths in DEPTHS.items():
        historical[label] = [sum(int(row[f"L{d}_{field}"]) for row in first for d in depths)
                             for field in ("agreements", "opportunities")]
    assert historical == {"early": [12, 480], "late": [17, 96]}
    return layout, historical


def book_inputs():
    inputs = {}
    for language, rows in BOOKS.items():
        inputs[language] = []
        for book_id, expected in rows:
            file = f"{BOOK_BASE}/pg{book_id}.txt"
            spec = pin(file)
            assert spec["sha256"] == expected
            inputs[language].append(dict(book_id=book_id, **spec))
    return inputs


def load_books(freeze):
    return {lang: [(row["book_id"], book_tokens(
        (ROOT / row["path"]).read_text(encoding="utf-8-sig"))) for row in rows]
        for lang, rows in freeze["books"].items()}


def toy():
    # About ten labels, with two nested splits. At the late split, the null
    # independently changes B's unused label 3 to 8 and 7 to 9, fixing 0 and 1.
    shared = [[0, 1, 2, 3, 0, 4, 7], [0, 1, 5, 3, 0, 6, 7], [0, 7, 8, 3, 2, 4, 9]]
    separate = [shared[0], [0, 1, 5, 8, 0, 6, 9], shared[2]]
    forks = [[0, 1, 2, 7], [0, 2, 1, 7], [1, 2, 1, 7]]
    expected = {1: [[3, 6], [0, 4], [0, 4], [0, 2], [1, 4]],
                2: [[2, 3], [0, 1], [0, 1], [0, 1], [0, 1]]}
    masks = [set(), set(), set()]
    assert eye_forks(shared) == eye_forks(separate) == forks
    assert counts(shared, forks, 4, masks) == expected
    assert excess(expected[1]) == Fraction(875, 2) and excess(expected[2]) == Fraction(2000, 3)
    primary = counts(separate, forks, 4, masks)[2]
    all_labels = counts(separate, forks, 4, masks, prefix_filter=False)[2]
    assert primary == [[0, 3], [0, 1], [0, 1], [0, 1], [0, 1]]
    assert all_labels == [[1, 4], [0, 3], [0, 3], [0, 2], [0, 2]]
    masks[0].add(6)
    masked = counts(shared, forks, 4, masks)[2]
    assert masked == [[1, 2], [0, 0], [0, 1], [0, 1], [0, 1]]
    return dict(shared_counts=expected, late_h0_filtered=primary,
                late_h0_all_labels=all_labels, late_h1_masked=masked,
                exact_excess=["875/2", "2000/3"])


def freeze_config():
    path = OUT / "FREEZE.json"
    if path.exists():
        raise FileExistsError("Keep the sealed freeze; start at the next stage")
    layout, historical = geometry()
    initial = OUT.relative_to(ROOT) / "FREEZE_INITIAL.json"
    checkpoint("FREEZE", model="sp2119-v1", status="FROZEN_BEFORE_PILOT_DRAWS",
               initial_pin=pin(initial) if (ROOT / initial).exists() else None,
               initial_erratum="Archived prefix validators take three-field rows, while the new "
                               "counter precomputes a fourth field for pair length. Pass the "
                               "three-field projection to the validators. The first known-key "
                               "audit aborted at this adapter; hypotheses, seeds, statistics and "
                               "decision rule are unchanged. No pilot, shuffle or Eye input was opened.",
               layout=layout, historical=historical, metadata_inputs=[pin(p) for p in GEOMETRY],
               books=book_inputs(), code=[pin(p) for p in CODE], python=sys.version,
               python_sat=version("python-sat"), worker_count=1, alphabet=ALPHABET,
               families=ARMS, text_kinds=KINDS, seed_rule="SHA256(sp2119-v1/label) first 128 bits",
               primary_k=PRIMARY_K, windows=WINDOWS, offsets=OFFSETS, depth_bins=DEPTHS,
               statistic="Pool across all 36 cross-child leaf pairs at their first fork d. "
                         "Use d+1 through d+K in both bodies. Exclude either endpoint in a repaired "
                         "copy window or with a label seen in that pair's common prefix [0,d). "
                         "Count by signed offset and normalize each by its eligible cells. "
                         "Score 1000 times zero-offset rate minus average nonzero-offset rate. "
                         "Primary K32 masked, pooled. K16, early/late and unmasked are descriptive.",
               h1="Step 2034 one shared random 83-card reset, common unit advance, 28 separated "
                  "readers, identity except a universally no-double space move of size 8/12/16. "
                  "Step 2073 companion samples space size 8..16 plus a letter with at least "
                  "20 uses and a 4..12-card move. Same laws in both key arms.",
               h0="Independent uniform card-label completions for the outgoing children at every fork. "
                  "Fix the emitted prefix and any literal child prefix before the next split. "
                  "Reject a node draw if its children collide at the fork clock. "
                  "Use the same plaintext, reader bank, unit advance and move maps as H1.",
               source="Step 2083 P-model branches, four pinned public books (EN/FI, 10 of each "
                      "language per cell). Both project onto the exact opening tree, nonadjacent "
                      "spaces and max word length 12. Independent uses no copy ties. Template "
                      "also uses all 18 repaired shifted windows as exact token-copy ties.",
               sanity_shuffle="20 shuffles of the preselected pilot SEP12/template/en/00 H1 sheet. "
                              "Permute each suffix after its final fork mismatch, conditional on "
                              "zero doubles, preserving each body's glyph histogram.",
               n_per_cell=DRAWS, fallback_n=10, fallback_awake_remaining_at_stage1=480,
               gate=dict(min_auc=MIN_AUC, min_joint_size_passes=2, max_h0_flags=MAX_NULL_FLAGS,
                         threshold=THRESHOLD, threshold_rule=">=10 excess per thousand, fixed before "
                         "draws as a ~1 percentage-point positive margin; check all six Separator cells. "
                         "The 10-draw fallback permits at most one flag per cell.",
                         two_mover="descriptive, same sample sizes, excluded from gate",
                         auc="all H1-H0 pairs, half credit to exact ties, one pooled EN/FI cohort per cell"),
               eye=dict(path=EYE, historical_sha256=EYE_PIN, shuffles=N_SHUFFLES,
                        read_rule="Single byte read only on frozen gate pass; no fit",
                        ranks="midrank percentiles and inclusive plus-one tails, by cell and in the "
                              "equal-weight mixture of jointly qualifying sizes across both text kinds",
                        likelihood_ratio="Probability mass ratio for the observed fixed score bin. "
                                         "Jeffreys +0.5 to every bin in both arms. "
                                         "Also report the same smoothed ratio for the binary cutoff event.",
                        bin_edges=LR_BINS))
    return read(path)


def verified_freeze():
    freeze = read(OUT / "FREEZE.json")
    assert freeze["status"] == "FROZEN_BEFORE_PILOT_DRAWS"
    inputs = freeze["code"] + freeze["metadata_inputs"]
    inputs += [dict(path=spec["path"], bytes=spec["bytes"], sha256=spec["sha256"])
               for rows in freeze["books"].values() for spec in rows]
    assert all(pin(spec["path"]) == spec for spec in inputs)
    return freeze


def stage0():
    tick, cpu, _ = stage_clock(0)
    hand_check = toy()
    freeze = freeze_config()
    books = load_books(freeze)
    layout = freeze["layout"]
    checks = []
    for arm, kind in product(ARMS, KINDS):
        label = f"audit/{arm}/{kind}"
        book_id, corpus = books["en" if kind == "independent" else "fi"][0]
        plain, source = source_factory(layout, kind).draw(corpus, "sp2119-v1/" + label, "P")
        packet = paired_sheet(layout, plain, arm, label, tick)
        for hypothesis in ("shared", "separate"):
            result = measure(packet[hypothesis], layout)
            assert sum(map(len, packet[hypothesis])) == 1027
            assert all(value(result, k, group) is not None for k in WINDOWS for group in DEPTHS)
        checks.append(dict(label=label, source=source, book_id=book_id, h0_and_h1_cells=1027,
                           zero_doubles_both=True, fork_and_prefix_ok=True,
                           move_sizes=packet["key"]["sizes"]))
    checkpoint("STAGE0", status="PASS", cpu_s=process_time() - cpu, eye_reads=0, toy=hand_check,
               bodies=9, glyph_count_from_geometry=1027, forks=layout["opening_pairs"],
               aligned_copy_pairs=246, copy_windows=18, historical=freeze["historical"], checks=checks,
               freeze=pin(OUT.relative_to(ROOT) / "FREEZE.json"))


def shuffles(parent, layout, label, tick):
    forks = [row[:3] for row in layout["opening_pairs"]]
    ends = protected_ends(layout["lengths"], forks)
    for index in range(N_SHUFFLES):
        rng = Random(rng_seed(f"{label}/{index}"))
        rows, attempts = shuffle(parent, ends, rng, tick)
        audit_basics(rows, layout["lengths"], forks)
        yield dict(index=index, rows=rows, attempts=attempts, scores=measure(rows, layout))


def pilot_summary(records, n):
    summary = {}
    qualifying = {}
    for k in WINDOWS:
        for mask in ("masked", "unmasked"):
            view = f"K{k}/{mask}"
            summary[view] = {}
            for arm, kind in product(ARMS, KINDS):
                cell = f"{arm}/{kind}"
                pilot = records[cell]
                stats = {}
                for group in ("all", *DEPTHS):
                    h1 = [value(sheet["shared"], k, group, mask) for sheet in pilot]
                    h0 = [value(sheet["separate"], k, group, mask) for sheet in pilot]
                    stats[group] = dict(auc=auc(h1, h0),
                                        h0_flags=sum(x >= THRESHOLD for x in h0),
                                        h1_flags=sum(x >= THRESHOLD for x in h1),
                                        h1_paired_wins=sum(a > b for a, b in zip(h1, h0, strict=True)),
                                        h1_paired_ties=sum(a == b for a, b in zip(h1, h0, strict=True)),
                                        h1_mean=float(sum(h1) / n), h0_mean=float(sum(h0) / n))
                summary[view][cell] = stats
            qualifying[view] = [
                arm for arm in ARMS[:3]
                if all(summary[view][f"{arm}/{kind}"]["all"]["auc"] >= MIN_AUC[kind]
                       and summary[view][f"{arm}/{kind}"]["all"]["h0_flags"] <= MAX_NULL_FLAGS * n // 20
                       for kind in KINDS)
            ]
    primary = f"K{PRIMARY_K}/masked"
    null_qualified = all(summary[primary][f"{arm}/{kind}"]["all"]["h0_flags"] <= MAX_NULL_FLAGS * n // 20
                         for arm, kind in product(ARMS[:3], KINDS))
    return summary, qualifying, len(qualifying[primary]) >= 2 and null_qualified


def compact_record(packet, layout, **meta):
    return dict(**meta, **{arm: measure(packet[arm], layout) for arm in ("shared", "separate")})


def stage1():
    tick, cpu, n = stage_clock(1)
    precheck = read(OUT / "STAGE0.json")
    assert precheck["status"] == "PASS"
    freeze = verified_freeze()
    assert precheck["freeze"] == pin(OUT.relative_to(ROOT) / "FREEZE.json")
    layout = freeze["layout"]
    books = load_books(freeze)
    factories = {kind: source_factory(layout, kind) for kind in KINDS}
    records = {}
    floor = []
    source_hashes = set()
    GEN.mkdir(exist_ok=True)
    raw_path = GEN / "pilot_sheets.jsonl"
    with raw_path.open("x") as raw:
        for arm, kind in product(ARMS, KINDS):
            rows = records[f"{arm}/{kind}"] = []
            for i in range(n):
                tick()
                language = ("en", "fi")[i % 2]
                book_id, corpus = books[language][i // 2 % 2]
                label = f"pilot/{arm}/{kind}/{language}/{i:02}"
                plain, source = factories[kind].draw(corpus, "sp2119-v1/" + label, "P")
                plain_hash = sha(bytes(token for row in plain for token in row))
                assert plain_hash not in source_hashes
                source_hashes.add(plain_hash)
                packet = paired_sheet(layout, plain, arm, label, tick)
                meta = dict(label=label, book_id=book_id, language=language, plaintext_sha256=plain_hash,
                            move_sizes=packet["key"]["sizes"], source=source)
                rows.append(compact_record(packet, layout, **meta))
                raw.write(json.dumps(dict(meta=meta, **packet), separators=(",", ":")) + "\n")
                if label == "pilot/SEP12/template/en/00":
                    floor = list(shuffles(packet["shared"], layout, "pilot-shuffle", tick))
        assert len(floor) == N_SHUFFLES
        for row in floor:
            raw.write(json.dumps(dict(pilot_shuffle=row), separators=(",", ":")) + "\n")
    write(OUT / "PILOT_SCORES.json", dict(cells=records,
          pilot_shuffles=[{k: v for k, v in row.items() if k != "rows"} for row in floor]), compact=True)
    summary, qualifying, passed = pilot_summary(records, n)
    floor_values = [value(row["scores"]) for row in floor]
    checkpoint("STAGE1", status="PASS" if passed else "UNPOWERED", eye_reads=0,
               cpu_s=process_time() - cpu, n_per_hypothesis=n, paired_cells=len(records),
               paired_draws=len(records) * n, total_keyed_sheets=2 * len(records) * n,
               shuffle_floor=dict(n=len(floor), flagged=sum(x >= THRESHOLD for x in floor_values),
                                  min=float(min(floor_values)), max=float(max(floor_values))),
               summary=summary, qualifying_sizes=qualifying,
               freeze=precheck["freeze"], scores=pin(OUT.relative_to(ROOT) / "PILOT_SCORES.json"),
               retained=pin(raw_path.relative_to(ROOT)))


def parse_eye(raw, lengths):
    groups = {f"{side}{i}": [] for i in range(1, 6) for side in ("east", "west")
              if (side, i) != ("west", 5)}
    for row in csv.DictReader(raw.decode().splitlines()):
        body = groups[row["message"]]
        glyph = int(row["value"])
        assert len(body) == int(row["index"]) and glyph == int(row["digits_base5"], 5)
        body.append(glyph)
    assert [len(body) - 1 for body in groups.values()] == lengths
    return [body[1:] for body in groups.values()]


def audit_eye(bodies, layout, historical):
    partners = eye_forks(bodies)
    assert partners == layout["opening_pairs"]
    audit_basics(bodies, layout["lengths"], [row[:3] for row in partners])
    assert len({g for row in bodies for g in row}) == 83 and sum(map(len, bodies)) == 1027
    fork_hist = {}
    for group, depths in DEPTHS.items():
        clock_rows = [(bodies[i][t], bodies[j][t]) for i, j, d, stop in partners if d in depths
                      for t in range(d, min(d + 16, stop))]
        fork_hist[group] = [sum(a == b for a, b in clock_rows), len(clock_rows)]
    assert fork_hist == historical
    aligned = set()
    for i, s, j, t, width in layout["windows"]:
        aligned.update((i, s + k, j, t + k) for k in range(width))
        chart = {(bodies[i][s + k], bodies[j][t + k]) for k in range(width)}
        assert len(chart) == len({a for a, _ in chart}) == len({b for _, b in chart})
    assert len(aligned) == 246
    return dict(rebuilt_glyphs=1027, bodies=9, distinct=83, doubles=0, forks=partners,
                prior_mismatch_inclusive_k16=fork_hist, copy_windows=18, aligned_pairs=len(aligned))


def placement(reference, observed):
    n = len(reference)
    lt = sum(x < observed for x in reference)
    eq = sum(x == observed for x in reference)
    return dict(n=n, below=lt, equal=eq, percentile=100 * (lt + eq / 2) / n,
                lower=(1 + lt + eq) / (n + 1), upper=(1 + n - lt) / (n + 1))


def occupied_bin(x):
    return sum(x >= edge for edge in LR_BINS)


def compare(h1, h0, observed):
    assert len(h1) == len(h0)
    target_bin = occupied_bin(observed)
    bin_hits = [sum(occupied_bin(x) == target_bin for x in ref) for ref in (h1, h0)]
    passed = observed >= THRESHOLD
    side_hits = [sum((x >= THRESHOLD) == passed for x in ref) for ref in (h1, h0)]
    # Both arms have the same size, so the smoothed denominators cancel.
    return dict(shared=placement(h1, observed), separate=placement(h0, observed),
                bin_index=target_bin, observed_bin_counts=bin_hits,
                bin_lr=(bin_hits[0] + .5) / (bin_hits[1] + .5),
                cutoff_passed=passed, observed_cutoff_side_counts=side_hits,
                cutoff_lr=(side_hits[0] + .5) / (side_hits[1] + .5))


def category(placement):
    h1, h0 = placement["shared"], placement["separate"]
    if (placement["cutoff_passed"] and placement["bin_lr"] >= 3 and h0["upper"] <= .10
            and min(h1["lower"], h1["upper"]) > .05):
        return "SHARED FAVORABLE"
    if (not placement["cutoff_passed"] and placement["bin_lr"] <= 1 / 3 and h1["lower"] <= .10
            and min(h0["lower"], h0["upper"]) > .05):
        return "SEPARATE FAVORABLE"
    return "UNRESOLVED"


def stage2():
    tick, cpu, _ = stage_clock(2)
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] != "PASS":
        assert pilot["status"] == "UNPOWERED" and not (OUT / "EYE_ACCESS.json").exists()
        checkpoint("STAGE2", status="GATED_UNPOWERED", cpu_s=process_time() - cpu,
                   eye_reads=0, eye_shuffles=0, readable_text=False)
        return
    if (OUT / "EYE_ACCESS.json").exists():
        raise FileExistsError("The single Eye read has already been attempted")
    freeze = verified_freeze()
    assert pilot["freeze"] == pin(OUT.relative_to(ROOT) / "FREEZE.json")
    assert pilot["scores"] == pin(OUT.relative_to(ROOT) / "PILOT_SCORES.json")
    records = read(OUT / "PILOT_SCORES.json")["cells"]
    _, q, passed = pilot_summary(records, pilot["n_per_hypothesis"])
    qualifying = q[f"K{PRIMARY_K}/masked"]
    assert passed and q == pilot["qualifying_sizes"]
    layout = freeze["layout"]

    tick()
    checkpoint("EYE_ACCESS", raw_reads_authorized=1, path=EYE, gate=pilot["status"],
               pilot=pin(OUT.relative_to(ROOT) / "STAGE1.json"))
    raw = (ROOT / EYE).read_bytes()
    raw_sha = sha(raw)
    assert raw_sha == EYE_PIN
    bodies = parse_eye(raw, layout["lengths"])
    intake = audit_eye(bodies, layout, freeze["historical"])
    observed = measure(bodies, layout)
    floor = list(shuffles(bodies, layout, "eye-shuffle", tick))
    ratios = {}
    for k in WINDOWS:
        for mask in ("masked", "unmasked"):
            view = f"K{k}/{mask}"
            by_group = ratios[view] = {}
            for group in ("all", *DEPTHS):
                observed_value = value(observed, k, group, mask)
                cells = {}
                mixture = ([], [])
                for cell, sheets in records.items():
                    refs = tuple([value(row[h], k, group, mask) for row in sheets]
                                 for h in ("shared", "separate"))
                    cells[cell] = compare(*refs, observed_value)
                    if cell.split("/")[0] in qualifying:
                        for all_values, sampled in zip(mixture, refs, strict=True):
                            all_values.extend(sampled)
                by_group[group] = dict(cohorts=cells, mixture=compare(*mixture, observed_value),
                    shuffles=placement([value(row["scores"], k, group, mask) for row in floor],
                                       observed_value))
    primary = ratios[f"K{PRIMARY_K}/masked"]["all"]["mixture"]
    checkpoint("STAGE2", status="SCORED", verdict=category(primary), cpu_s=process_time() - cpu,
               eye_reads=1, eye_shuffles=len(floor), input_sha256=raw_sha, intake=intake,
               qualifying_sizes=qualifying, observed=observed, placement=ratios,
               shuffle_scores=[{k: v for k, v in row.items() if k != "rows"} for row in floor],
               readable_text=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "2"))
    args = parser.parse_args()
    (stage0, stage1, stage2)[int(args.stage)]()
