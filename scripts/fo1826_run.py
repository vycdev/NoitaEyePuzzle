"""Frozen practice power gates and the single gated Noita first-order measurement."""

import argparse
from fractions import Fraction
from itertools import combinations, product
import json
from math import log2
from pathlib import Path
from random import Random
import resource
import shutil
import subprocess
import sys
from time import process_time

from el1774_model import IDENTITY, N, SITES, Practice, proposal, verify_archive_predicates
from fm1577_common import LENGTHS, decrypt, encrypt
from cz1759_model import prefix_lengths
from fo1826_score import CUTOFF, MODES, estimate, label_null, opening_cuts, ranks, scalar_oracle, score, verify
from fo1826_sources import BASELINE, digest, fetch, parse, select
from ft1578_runtime import ROOT, awake, pin, read, utc, write
from nj1775_model import bank, separated

OUT = ROOT / "results/firstorder_1826_20261126"
WORK = OUT / "generated"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
EYE = "data/derived/messages.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LAWS = ("L1249", "W4")
LANGUAGES = ("en", "fi")
CELLS = tuple(product(LAWS, LANGUAGES))
COUNT = 10
NULL_DRAWS = 10_000
START = "2026-11-26T08:50:39Z"
START_UPTIME = 1205951.0
LIMIT = 9000
LEDGER = {
    "paths": ["notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md"],
    "search": ["first appearance/occurrence/use/arrival", "concordance, rank agreement, shared order",
               "Kendall, Spearman", "cross-message first"],
    "exact_repeat": False,
    "nearby": {
        "1745": "Uses first appearances as a synthetic slot predictor. Eye rank did not run.",
        "1769": "Cross-message equal-glyph return offsets in early windows, not first appearances.",
        "1770": "Early reset-slot domain intersections.",
        "1799": "Return-gap profiles for reader-bank ranking.",
        "1802": "Early clock residues for fixed natural deck orders.",
        "1803": "First-return hazard by gap.",
        "1824": "Physical row layout and opening forks, retaining the canonical order.",
    },
}
PINS = (
    FRAME, OUT / "STAGE0.json", OUT / "SOURCES.json", Path(__file__),
    ROOT / "scripts/fo1826_score.py", ROOT / "scripts/fo1826_sources.py",
    ROOT / "scripts/el1774_model.py", ROOT / "scripts/nj1775_model.py",
    ROOT / "scripts/fm1577_common.py", ROOT / "scripts/cz1759_model.py",
    ROOT / "scripts/cz1759_packets.py", ROOT / "scripts/cz1760_packets.py",
    ROOT / "scripts/eg1279_generator.py", ROOT / "scripts/ls1748_data.py",
    ROOT / "scripts/jp1746_model.py",
)


def tick():
    elapsed = awake() - START_UPTIME
    if not 0 <= elapsed < LIMIT:
        raise TimeoutError(f"Step 1826 awake cap reached at {elapsed:.3f} seconds")
    return elapsed


def stamp():
    return dict(utc=utc(), awake_seconds=round(tick(), 6), free_bytes=shutil.disk_usage(ROOT).free)


def cpu():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + child.ru_utime + child.ru_stime


def checkpoint(name, **data):
    target = OUT / f"{name}.json"
    if target.exists():
        raise FileExistsError(target)
    write(target, dict(**data, **stamp()))
    print(f"{name} {data.get('status', '')}", flush=True)


def begin(name):
    if (OUT / f"{name}.json").exists():
        raise FileExistsError(f"{name} already checkpointed")
    if shutil.disk_usage(ROOT).free < 6 * 1024**3:
        raise OSError("Less than 6 GiB free")
    checkpoint(f"{name}_START", status="STARTED")
    return cpu()


def seed(label):
    return int.from_bytes(bytes.fromhex(digest(f"FIRSTORDER1826/{label}".encode()))[:8], "big")


def frame():
    result = read(FRAME)["framing"]
    assert tuple(result["lengths"]) == LENGTHS
    return result


def packet(text, law, label, openings):
    """Pair the physical resets while keeping text, reader bank and moves common."""
    bank_seed, move_seed = seed(f"{label}/bank"), seed(f"{label}/moves")
    common_seed, independent_seed = seed(f"{label}/common"), seed(f"{label}/independent")
    readers = bank("no-adjacent", bank_seed)
    assert separated(readers, N) and len(readers) == 27
    rng = Random(move_seed)
    moves = [proposal(law, letter, rng) for letter in range(len(SITES))]
    common = Random(common_seed).sample(IDENTITY, N)
    rng = Random(independent_seed)
    independent = [rng.sample(IDENTITY, N) for _ in text]
    output = {}
    for arm, resets in (("COMMON", [common] * len(text)), ("INDEPENDENT", independent)):
        bodies = []
        for plain, reset in zip(text, resets, strict=True):
            cipher = encrypt([plain], reset, moves, readers)
            decoded = decrypt(cipher, reset, moves, readers)
            assert decoded == [plain] and encrypt(decoded, reset, moves, readers) == cipher
            bodies.append(cipher[0])
        output[arm] = bodies
    assert prefix_lengths(text) == prefix_lengths(output["COMMON"]) == list(map(tuple, openings))
    for i, j, depth in openings:
        # Independent physical labels change visible equality, while the reset slots
        # read on each shared hidden path still agree until the same hidden fork.
        left = {g: position for position, g in enumerate(independent[i])}
        right = {g: position for position, g in enumerate(independent[j])}
        a, b = output["INDEPENDENT"][i], output["INDEPENDENT"][j]
        assert [left[g] for g in a[:depth]] == [right[g] for g in b[:depth]]
        assert left[a[depth]] != right[b[depth]]
    metadata = dict(bank_seed=bank_seed, move_seed=move_seed, common_seed=common_seed,
                    independent_seed=independent_seed)
    return output, common, moves, readers, metadata


def stage0():
    start_cpu = begin("STAGE0")
    recipe = frame()
    rng = Random(seed("stage0/corpus"))
    practice = Practice(recipe, {0: "".join(rng.choices("abcdefghijklmnopqrstuvwxyz ", k=10_000))})
    checks = []
    for law in LAWS:
        text, _ = practice.source({"id": 0}, seed(f"stage0/{law}/text"))
        outputs, common, moves, readers, _ = packet(text, law, f"stage0/{law}",
                                                    recipe["opening_pairs"])
        assert outputs["COMMON"] == practice.replay(text, common, moves, readers)
        verify_archive_predicates(law, common, moves, readers)
        checks.append(dict(law=law, messages=9, glyphs=sum(map(len, text)), identical=True,
                           independent_roundtrip_messages=9))
    checkpoint("STAGE0", status="PASS", start_utc=START, start_uptime=START_UPTIME,
               hard_awake_seconds=LIMIT, first_disk_precheck_free_gib=117, ledger_commit=BASELINE,
               ledger=LEDGER, known_key=checks, score_oracle_cases=verify(), eye_reads=0,
               cpu_seconds=round(cpu() - start_cpu, 6))


def sources():
    start_cpu = begin("SOURCES")
    source_dir = WORK / "sources"
    source_dir.mkdir(parents=True, exist_ok=True)
    result = select(source_dir, tick)
    checkpoint("SOURCES", status="PASS", **result, cpu_seconds=round(cpu() - start_cpu, 6))


def freeze():
    start_cpu = begin("FREEZE")
    geometry = frame()
    import numpy
    checkpoint(
        "FREEZE", status="FROZEN", cpu_seconds=round(cpu() - start_cpu, 6),
        inputs=[pin(path) for path in PINS], python=sys.version, numpy=numpy.__version__,
        eye_allowlist=[EYE], eye_input_bound_to_commit=BASELINE,
        earlier_eye_information="Only published lengths, opening tree, 18 synthetic copy-window "
        "coordinates, 83-glyph alphabet size and standard orientation. No glyphs read before freeze.",
        question="Do glyphs first introduced after each last shared fork tend to debut in a shared order?",
        practice="Nine lengths, exact planted hidden opening tree and the 1761 set of 18 hidden "
        "copy windows. Same source, move rows and uniformly drawn cyclic non-adjacent 27-site "
        "bank for matched arms. Raw 1775 L1249/W4 proposal laws. Keep every draw, even doubles. "
        "COMMON one uniform random reset. INDEPENDENT fresh uniform random permutation per "
        "message with no ciphertext-prefix conditioning. The identical openings are of the "
        "hidden text in both arms. Prefix exclusion uses the planted clock cuts in both arms.",
        corpus="Two pinned public books per language, alternated by ordinal. "
        "Use the first, second and last third for primary, variant and handoff respectively, "
        "then the middle-half prose sampler of step 1774 within each third. Match text across laws.",
        statistic="Within a message omit all glyphs appearing through its latest shared "
        "fork position, inclusive. Rank remaining observed glyphs by debut, with never-seen "
        "glyphs tied last. Compare each eligible pair of glyphs within each pair of messages. "
        "Add +1 for same order, -1 for opposite, 0 for ties, and divide by all included "
        "comparisons, including ties. A glyph pair must be eligible in both messages.",
        variant="One predeclared variant on a separate fresh cohort, only after primary failure. "
        "Keep the first 20 ranks after the same exclusion and tie all later ranks with absent glyphs.",
        cutoff_basis="Fixed positive effect cutoffs, chosen before simulation. "
        "Whole uses 0.03, about two standard deviations for the average of 36 independent-label "
        "Kendall comparisons on roughly 60 glyphs. Early20 uses 0.02 to account for added ties. "
        "Power uses observed counts and assumes no normal approximation.",
        cutoffs={mode: str(CUTOFF[mode]) for mode in MODES},
        opening_cuts=opening_cuts(geometry["opening_pairs"]), count_per_arm_cell=COUNT,
        power="In each of four law-language cells at least 8/10 COMMON strictly above "
        "cutoff and at least 9/10 INDEPENDENT strictly below cutoff. Use first passing mode only.",
        eye_null="One canonical header-stripped Eye read on a pilot pass. In each message fix "
        "the labels seen through its last shared fork, including the unequal branch glyph. "
        "Independently apply a uniform bijection over its remaining labels, including absent "
        "ones, for each draw. The exact visible opening tree and all within-message equality "
        "patterns survive. Rank vector relabeling is equivalent. Report order statistics at "
        "zero-based indexes 249 and 9749 and upper-tail fraction inclusive of ties, "
        "both empirical B/10000 and exact finite randomization (B+1)/10001.",
        eye_gate="Finite randomization p <= 0.01 and score in at least one of the four "
        "closed COMMON ranges, including their endpoints. Report every cell range.",
        naming="On an Eye pass only, order glyphs by mean eligible fractional debut rank "
        "for the chosen mode. Glyphs never eligible go last, label order breaks output ties. "
        "Truth is minimum pure-advance steps from a starting slot to any supplied reader. "
        "Across unequal-truth glyphpairs score log2 of probability versus 1/2, "
        "using 0.60 concordant, 0.40 discordant, 0.50 estimate ties. Repeat with "
        "one independent uniform shuffle of truth per deck. Report mean bits per comparison, "
        "not joint key-space bits, on 10 fresh COMMON decks per language with five per law.",
        null_draws=NULL_DRAWS, seed_recipe="uint64 of first 8 SHA256 bytes of FIRSTORDER1826/<label>",
        rng="Python Random for plants, NumPy PCG64 for label permutations",
    )


def frozen():
    protocol = read(OUT / "FREEZE.json")
    assert protocol and protocol["status"] == "FROZEN"
    for expected in protocol["inputs"]:
        assert pin(ROOT / expected["path"]) == expected, expected["path"]
    return protocol


def source_data(phase):
    third = {"PILOT": 0, "VARIANT": 1, "NAMING": 2}[phase]
    sources = read(OUT / "SOURCES.json")["books"]
    bodies = {}
    for spec in sources.values():
        path = ROOT / spec["raw"]["path"]
        if not path.exists():
            fetch(spec["id"], path, tick)
        assert pin(path) == spec["raw"]
        _, clean, verified_by = parse(path.read_bytes(), spec["id"], spec["title"], spec["language"])
        assert verified_by == spec["language_verified_by"]
        assert digest(clean.encode()) == spec["normalized_sha256"]
        bodies[spec["id"]] = clean[len(clean) * third // 3:len(clean) * (third + 1) // 3]
    return sources, Practice(frame(), bodies)


def draw(sources, practice, phase, law, language, ordinal):
    book = sources[f"{language}{ordinal % 2}"]
    source_seed = seed(f"{phase}/{language}/{ordinal}/text")
    text, offsets = practice.source(book, source_seed)
    outputs, reset, _, readers, seeds = packet(
        text, law, f"{phase}/{law}/{language}/{ordinal}", practice.pairs
    )
    provenance = dict(law=law, language=language, ordinal=ordinal, book=book["id"],
                      source_seed=source_seed, prose_offsets=offsets, **seeds)
    return outputs, reset, readers, provenance


def fraction(result):
    return Fraction(result["numerator"], result["denominator"])


def bounds(values):
    return [float(min(values)), float(max(values))]


def pilot(phase):
    mode = {"PILOT": "whole", "VARIANT": "early20"}[phase]
    start_cpu = begin(phase)
    protocol = frozen()
    if phase == "VARIANT":
        assert read(OUT / "PILOT.json")["status"] == "POWER_FAIL"
    sources, practice = source_data(phase)
    rows, cells = [], []
    for law, language in CELLS:
        scores = {"COMMON": [], "INDEPENDENT": []}
        for ordinal in range(COUNT):
            tick()
            outputs, _, _, provenance = draw(sources, practice, phase, law, language, ordinal)
            for arm, cipher in outputs.items():
                ranked = ranks(cipher, protocol["opening_cuts"], N, MODES[mode])
                num, den = score(ranked)
                assert (num, den) == scalar_oracle(ranked)
                scores[arm].append(Fraction(num, den))
                rows.append(dict(arm=arm, **provenance, numerator=num, denominator=den,
                                 doubles=sum(a == b for bdy in cipher for a, b in zip(bdy, bdy[1:])),
                                 glyphs=len(set(g for body in cipher for g in body)),
                                 ciphertext_sha256=digest(bytes(g for body in cipher for g in body))))
        common = sum(value > CUTOFF[mode] for value in scores["COMMON"])
        independent = sum(value < CUTOFF[mode] for value in scores["INDEPENDENT"])
        cells.append(dict(law=law, language=language, common_above=common,
                          independent_below=independent, common_range=bounds(scores["COMMON"]),
                          independent_range=bounds(scores["INDEPENDENT"]),
                          paired_common_higher=sum(a > b for a, b in zip(*scores.values(), strict=True)),
                          passes=common >= 8 and independent >= 9))
    checkpoint(phase, status="POWER_PASS" if all(cell["passes"] for cell in cells) else "POWER_FAIL",
               mode=mode, cutoff=str(CUTOFF[mode]), cells=cells, rows=rows, eye_reads=0,
               freeze_sha256=pin(OUT / "FREEZE.json")["sha256"],
               replayed_bodies=len(rows) * 9, cpu_seconds=round(cpu() - start_cpu, 6))


def passing():
    for phase in ("PILOT", "VARIANT"):
        result = read(OUT / f"{phase}.json")
        if result and result["status"] == "POWER_PASS":
            return result
    assert read(OUT / "VARIANT.json")["status"] == "POWER_FAIL"
    return None


def eye_bodies():
    # The only Eye content read in this step. Take it from the baseline Git blob.
    payload = subprocess.check_output(["git", "show", f"{BASELINE}:{EYE}"], cwd=ROOT)
    canonical = json.loads(payload)["messages"]
    assert tuple(canonical) == NAMES
    return [canonical[name]["values"][1:] for name in NAMES]


def eye():
    start_cpu = begin("EYE")
    protocol = frozen()
    chosen = passing()
    if chosen is None:
        checkpoint("EYE", status="SKIPPED_POWER", eye_reads=0, cpu_seconds=round(cpu()-start_cpu, 6))
        return
    mode = chosen["mode"]
    cipher = eye_bodies()
    assert tuple(map(len, cipher)) == LENGTHS
    assert prefix_lengths(cipher) == list(map(tuple, frame()["opening_pairs"]))
    assert set(g for body in cipher for g in body) == set(IDENTITY)
    ranked = ranks(cipher, protocol["opening_cuts"], N, MODES[mode])
    num, den = score(ranked)
    assert (num, den) == scalar_oracle(ranked)
    null_seed = seed(f"eye/{mode}/labels")
    null, null_den = label_null(ranked, NULL_DRAWS, null_seed, tick)
    assert null_den == den
    null.sort()
    upper = sum(value >= num for value in null)
    p = Fraction(upper + 1, NULL_DRAWS + 1)
    by_cell = []
    for law, language in CELLS:
        cell = [row for row in chosen["rows"] if (row["law"], row["language"]) == (law, language)]
        distribution = {arm: sorted(fraction(row) for row in cell if row["arm"] == arm)
                        for arm in ("COMMON", "INDEPENDENT")}
        observed = Fraction(num, den)
        by_cell.append(dict(law=law, language=language,
                            inside_common=min(distribution["COMMON"]) <= observed <= max(distribution["COMMON"]),
                            common_range=bounds(distribution["COMMON"]),
                            independent_range=bounds(distribution["INDEPENDENT"])))
    status = "AGREEMENT" if p <= Fraction(1, 100) and any(r["inside_common"] for r in by_cell) else "NO_AGREEMENT"
    checkpoint("EYE", status=status, eye_reads=1, mode=mode, numerator=num, denominator=den,
               score=num / den, null_seed=null_seed, null_draws=NULL_DRAWS, null_at_least=upper,
               null_interval_95=[null[249] / den, null[9749] / den],
               null_numerators=null, exact_p=str(p), p=float(p), empirical_p=upper / NULL_DRAWS,
               practice=by_cell, cpu_seconds=round(cpu() - start_cpu, 6))
    if status == "AGREEMENT":
        order = estimate(ranked)
        glyphs = sorted(range(N), key=lambda g: (order[g], g))
        checkpoint("RANKING", status="FROZEN", mode=mode, order=glyphs,
                   average_fractional_ranks=[str(rank) for rank in order])


def bits(predicted, truth):
    scores = []
    for i, j in combinations(range(N), 2):
        if truth[i] == truth[j]:
            continue
        delta = (predicted[i] - predicted[j]) * (truth[i] - truth[j])
        probability = 0.6 if delta > 0 else 0.4 if delta < 0 else 0.5
        scores.append(log2(2 * probability))
    return sum(scores) / len(scores), len(scores)


def naming():
    start_cpu = begin("NAMING")
    protocol = frozen()
    result = read(OUT / "EYE.json")
    if result["status"] != "AGREEMENT":
        checkpoint("NAMING", status="SKIPPED_EYE_GATE", eye_reads=0,
                   cpu_seconds=round(cpu() - start_cpu, 6))
        return
    ranking = read(OUT / "RANKING.json")
    assert ranking["status"] == "FROZEN"
    mode = ranking["mode"]
    phase = "NAMING"
    sources, practice = source_data(phase)
    rows = []
    for language in LANGUAGES:
        for ordinal in range(COUNT):
            tick()
            law = LAWS[(ordinal + ordinal // 2) % len(LAWS)]
            outputs, reset, readers, provenance = draw(sources, practice, phase, law, language, ordinal)
            predicted = estimate(ranks(outputs["COMMON"], protocol["opening_cuts"], N, MODES[mode]))
            truth = [0] * N
            for site, glyph in enumerate(reset):
                truth[glyph] = min((site - reader) % N for reader in readers)
            shuffled = truth.copy()
            truth_seed = seed(f"{phase}/{language}/{ordinal}/shuffled-truth")
            Random(truth_seed).shuffle(shuffled)
            real, count = bits(predicted, truth)
            control, null_count = bits(predicted, shuffled)
            assert count == null_count
            rows.append(dict(**provenance, bits=real, shuffled_bits=control,
                             comparisons=count, shuffle_seed=truth_seed))
    means = {lang: {field: sum(r[field] for r in rows if r["language"] == lang) / COUNT
                    for field in ("bits", "shuffled_bits")} for lang in LANGUAGES}
    checkpoint("NAMING", status="COMPLETE", means=means, rows=rows, eye_reads=0,
               cpu_seconds=round(cpu() - start_cpu, 6))


def audit():
    start_cpu = begin("AUDIT")
    protocol = frozen()
    replays = 0
    gate_checks = 0
    for phase in ("PILOT", "VARIANT"):
        result = read(OUT / f"{phase}.json")
        if result is None:
            continue
        mode = result["mode"]
        sources, practice = source_data(phase)
        assert len(result["rows"]) == len(CELLS) * COUNT * 2
        for cell in result["cells"]:
            law, language = cell["law"], cell["language"]
            rows = [r for r in result["rows"] if (r["law"], r["language"]) == (law, language)]
            common = [fraction(r) for r in rows if r["arm"] == "COMMON"]
            independent = [fraction(r) for r in rows if r["arm"] == "INDEPENDENT"]
            assert len(common) == len(independent) == COUNT
            for values, name, passes in (
                (common, "common_above", lambda x: x > CUTOFF[mode]),
                (independent, "independent_below", lambda x: x < CUTOFF[mode]),
            ):
                assert sum(passes(value) for value in values) == cell[name]
            assert cell["passes"] == (cell["common_above"] >= 8 and cell["independent_below"] >= 9)
            gate_checks += 1
            for ordinal in (0, COUNT - 1):
                outputs, _, _, _ = draw(sources, practice, phase, law, language, ordinal)
                for row in (r for r in rows if r["ordinal"] == ordinal):
                    cipher = outputs[row["arm"]]
                    assert digest(bytes(g for body in cipher for g in body)) == row["ciphertext_sha256"]
                    ranked = ranks(cipher, protocol["opening_cuts"], N, MODES[mode])
                    assert scalar_oracle(ranked) == (row["numerator"], row["denominator"])
                    replays += 1
        assert (result["status"] == "POWER_PASS") == all(c["passes"] for c in result["cells"])
    measured = read(OUT / "EYE.json")
    assert measured["eye_reads"] == int(passing() is not None)
    if measured["eye_reads"]:
        null = measured["null_numerators"]
        assert null == sorted(null) and len(null) == NULL_DRAWS
        hits = sum(n >= measured["numerator"] for n in null)
        assert hits == measured["null_at_least"]
        assert Fraction(measured["exact_p"]) == Fraction(hits + 1, NULL_DRAWS + 1)
    grade = read(OUT / "NAMING.json")
    assert (grade["status"] == "COMPLETE") == (measured["status"] == "AGREEMENT")
    checkpoint("AUDIT", status="PASS", replayed_arm_decks=replays, gate_checks=gate_checks,
               eye_reads=0, cpu_seconds=round(cpu() - start_cpu, 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = dict(stage0=stage0, sources=sources, freeze=freeze, pilot=lambda: pilot("PILOT"),
                  variant=lambda: pilot("VARIANT"), eye=eye, naming=naming, audit=audit)
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    stages[args.stage]()


if __name__ == "__main__":
    main()
