"""Freeze and grade the recovery-after-differences simulation."""

from datetime import datetime
from hashlib import sha256
from itertools import product
from math import log2
from pathlib import Path
from random import Random
from resource import getrusage, RUSAGE_CHILDREN
import shutil
import subprocess
import sys

import numpy as np

from fm1577_common import encrypt
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from ra1941_intake import check_clock, checkpoint
from ra1941_model import A, CONFIGS, GRIDS, key, prices
from ra1941_sources import OUT, WORK, books, public_book

SIM = WORK / "simulator"
GEOMETRY = WORK / "side_geometry.txt"
REFERENCE = (49_152, 98_304)
COPIES = 8
CLUSTERS = 128
BOOTSTRAPS = 600
PLANTED_CASES = (0, 3, 5, 6, 11)
PILOT_LAW = "Separator83"
SUPPORT = np.array([492, 600, 600, 1409])
DEPENDENCIES = (
    "scripts/ra1941_model.py", "scripts/ra1941_intake.py", "scripts/ra1941_sources.py",
    "scripts/ra1941_sim.cpp", "scripts/ra1941_run.py", "scripts/el1774_model.py",
    "scripts/el1774_run.py", "scripts/nj1775_model.py", "scripts/nj1775_run.py",
    "scripts/fm1577_common.py", "scripts/cz1759_packets.py", "scripts/cz1760_packets.py",
    "scripts/eg1279_generator.py", "scripts/cz1759_sources.py", "scripts/ft1578_runtime.py",
    "results/eyelike_1774_20261125/PROTOCOL.json",
    "results/noadj_1775_20261125/PROTOCOL.json",
    "results/commtrim_1761_20261125/PROTOCOL.json",
    "results/recoverafter_1941_20261127/STAGE0.json",
)


def remaining():
    check_clock()
    start = read(OUT / "START.json")
    return int(start["hard_awake_seconds"] - (awake() - start["start_awake"]) - 120)


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args],
                                   cwd=ROOT, text=True, timeout=45).strip()


def seed(label):
    return int.from_bytes(sha256(f"RECOVERAFTER1941/{label}".encode()).digest()[:8], "big")


def sources():
    paths = []
    for spec in books(1774).values():
        plain = public_book(spec)
        data = bytes(26 if ch == " " else ord(ch) - 97 for ch in plain)
        data = data[len(data)//4:3*len(data)//4]
        path = WORK / f"pg{spec['id']}.tokens"
        if not path.is_file():
            path.write_bytes(data)
        assert path.read_bytes() == data
        paths.append(path)
    return paths


def coordinates():
    obs = read(OUT / "STAGE0.json")["observations"]
    coordinates = []
    for row in obs["survival"]["transitions"]:
        i, j, begin, end, offset = row["left"]
        x, y, resume, stop, delta = row["right"]
        assert (i, j, offset) == (x, y, delta)
        fork = next(case["fork"] for case in obs["pairs"] if case["pair"] == [i, j])
        coordinates.append((fork, begin, end, offset, resume, stop, delta))
    GEOMETRY.write_text("".join(" ".join(map(str, row)) + "\n" for row in coordinates))
    return obs


def build():
    subprocess.run(["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                    "scripts/ra1941_sim.cpp", "-o", str(SIM)], check=True, timeout=90)


def native_audit():
    fixtures, expected = [], []
    for name, k in product(CONFIGS, range(10)):
        rng = Random(seed(f"audit/{name}/{k}"))
        reset, rows, sites = key(name, rng.getrandbits(64), rng.getrandbits(64))
        text = [rng.randrange(A) for _ in range(53 + k)]
        fixtures.append(" ".join(map(str, [*sites, *reset, *(x for row in rows for x in row),
                                           len(text), *text])))
        expected.append(encrypt([text], reset, rows, sites)[0])
    payload = str(len(fixtures)) + "\n" + "\n".join(fixtures) + "\n"
    proc = subprocess.run([str(SIM), "audit"], input=payload, capture_output=True,
                          text=True, check=True, timeout=30)
    assert [list(map(int, line.split())) for line in proc.stdout.splitlines()] == expected
    return len(fixtures)


def freeze():
    checkpoint("STAGE1_START", status="FREEZING", free_bytes=shutil.disk_usage(ROOT).free)
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    build()
    token_pins = [pin(p) for p in sources()]
    native_checks = native_audit()
    observed = coordinates()
    assert np.array_equal(SUPPORT, np.array(observed["unrelated_post_opening"])[:, 1])
    write(OUT / "FREEZE.json", dict(
        status="FROZEN", utc=datetime.now().astimezone().isoformat(), python=sys.version.split()[0],
        native_compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
        dependencies=[pin(ROOT / f) for f in DEPENDENCIES],
        sources=list(books(1774).values()), token_pins=token_pins, side_geometry=pin(GEOMETRY),
        rng="SplitMix64 with rejections for modulo reduction; independent streams from first 64 bits of SHA-256(RECOVERAFTER1941/<label>) and the indexed draw.",
        cohorts=dict(pilot_refs="pilot/ref/0 or /1", pilot_plants="pilot/plant/0 or /1/<law>",
                     main="main/reference", bootstrap="main/bootstrap"),
        native_physical_checks=native_checks, configs=CONFIGS, grids=GRIDS,
        prices={name: prices(name) for name in CONFIGS}, profile_opportunities=SUPPORT.tolist(),
        q_values=[0.125, 0.25, 0.5], strata="All 4 source books crossed with 3 q values, uniform deterministic allocation.",
        source_geometry="Middle half of the exact normalized 1774 public editions. Independent fresh prose suffixes across unrelated opening-tree branches. In the two local triples use T(q) from the inherited convention (uniform other letter on a mutation, force distinct at fork). For recovery, condition on literal sharing and substitution at the listed S and D locations, with shared prefix, same common reset and key; the two gap letters before the E1 +2 copy use T(q). Model E4 +1 as a one-letter indel followed by literal copy for the separate side-chart simulation. A constant bijection on a literal copy follows exactly from permutation updates, so the E4 chart shape adds no likelihood factor. E1 additionally requires zero fixed glyphs in the copy.",
        law_prior="All keys have uniformly sampled labeled non-adjacent readers (1775 stars and bars). The common reset may be the identity because these summaries are invariant under global glyph renaming. Bounded baseline rows are uniform on the declared legal support menu, with the a row fixed to advance as in 1774. Other moves are raw. No filtering on doubles, glyphs or score. Separator=space, exact support widths 16/32/83. Shared rows have one fixed dominant advance row and distinct uniformly drawn nonidentity W4 minor rows; assignments conditioned all rows used. Anchored rows have exact width four with the reader and three draws ahead within 6 or 12.",
        recovery="Exact E1 mask and zero-fixed bit; exact 28-bit E4/E5, E4/W4, W4/E5 triple mask jointly. At a shared key/book/q draw, generate eight independent sources for each block; use cross-product of conditional hit fractions to estimate all-four recovery probability, with half key-equivalent smoothing (sum+0.5)/(n+1). Report both block and all four marginal match rates.",
        counts_likelihood="Independent calibration-panel component for the four unrelated post-opening exact totals. Multiply the four marginal predictive masses (composite across bins); each mass is empirical count frequency with Jeffreys half pseudocount per legal integer. Generate all 30 pairs together per deck with no independence assumption within a bin. Report prediction bands and condition on the known opening tree.",
        statistic="Product of exact all-four recovery probability and the four count masses; use log2 for arithmetic. Calibration score, not a Bayes factor for all raw glyphs.",
        stage1=dict(ref_keys=REFERENCE, copies_per_key=COPIES, case_indices=PLANTED_CASES,
                    plant_law=PILOT_LAW, lhs="Separator83/L1249 for both plant families",
                    pass_rule=">=4/5 separator plants above 20 and >=4/5 L1249 plants below 1. Retry once with doubled independent reference count and fresh plants, then stop if either rule fails."),
        stage2=dict(pass_rule="An alternative config scores >=20 times both comparator scores after dividing by the number of configs in its family, and each of four observed unrelated counts is inside its inclusive central 95% predictive band. Report the highest score per family and every grid cell. Proceed only when power passes.",
                    reference_keys="Use the reference count at the passing pilot attempt.",
                    bootstrap="600 paired multinomial resamplings of 128 contiguous equal balanced batches. Report 2.5th and 97.5th percentiles of log2 score and family-max penalized likelihood ratios. Zero-hit bins retain finite Monte Carlo resolution.",
                    predictive_bands="2.5th and 97.5th percentiles, inverted CDF, per bin. Fixed charts and seven distinct exclusive-span transitions are exploratory, sampled on one balanced set of 12 keys in eight. Disclose the unrecoverable original 12/25 coordinate selection.")))
    checkpoint("FREEZE_CHECKS", status="PASS", native_physical_checks=native_checks, sources=len(token_pins))


def pushed():
    commit = git("log", "-1", "--format=%H", "--", str(OUT / "FREEZE.json"))
    assert commit
    git("merge-base", "--is-ancestor", commit, "origin/main")
    protocol = read(OUT / "FREEZE.json")
    assert protocol["status"] == "FROZEN"
    assert protocol["python"] == sys.version.split()[0]
    for spec in protocol["dependencies"]:
        verify(spec)
    for path, spec in zip(sources(), protocol["token_pins"], strict=True):
        verify(spec, path)
    coordinates()
    verify(protocol["side_geometry"])
    if not SIM.is_file():
        build()
    return protocol, commit


def draw(name, label, n, with_sides=False):
    check_clock()
    obs = read(OUT / "STAGE0.json")["observations"]
    masks = [obs["patterns"][i]["mask"] for i in (0, 1)]
    kind, width, knob = CONFIGS[name]
    path = WORK / f"{label.replace('/', '_')}_{name}.bin"
    args = [str(SIM), "draw", str(n), str(seed(label)), kind, str(width), str(knob),
            *map(str, masks), *map(str, sources()), str(GEOMETRY) if with_sides else "-"]
    before = getrusage(RUSAGE_CHILDREN)
    with path.open("wb") as out:
        subprocess.run(args, stdout=out, check=True, timeout=max(1, remaining()))
    after = getrusage(RUSAGE_CHILDREN)
    cpu = (after.ru_utime - before.ru_utime) + (after.ru_stime - before.ru_stime)
    data = np.fromfile(path, dtype="<u4").reshape(n, 2 * COPIES + 8)
    assert np.all(data[:, 2 * COPIES:2 * COPIES + 4] <= SUPPORT)
    return data, dict(label=label, seed=seed(label), law=name, n=n,
                      cpu_seconds=round(cpu, 3), file=pin(path))


def target(observed):
    masks = [x["mask"] for x in observed["patterns"]]
    return np.array([masks[0], masks[1] | (masks[2] << 22) | (masks[3] << 26),
                     *(x[0] for x in observed["unrelated_post_opening"])])


def contributions(data, wanted):
    pair_counts = (data[:, :COPIES] == wanted[0]).sum(axis=1)
    triple_counts = (data[:, COPIES:2*COPIES] == wanted[1]).sum(axis=1)
    count_hits = data[:, 2*COPIES:2*COPIES + 4] == wanted[2:]
    return np.column_stack((pair_counts / COPIES * triple_counts / COPIES,
                            count_hits, pair_counts / COPIES, triple_counts / COPIES))


def log_score(sums, n):
    recovery = (sums[..., 0] + 0.5) / (n + 1)
    count_masses = (sums[..., 1:5] + 0.5) / (n + 0.5 * (SUPPORT + 1))
    total = np.log2(recovery) + np.log2(count_masses).sum(axis=-1)
    return total, recovery, count_masses


def pilot():
    _, commit = pushed()
    checkpoint("PILOT_START", status="RUNNING", pushed_freeze=commit)
    attempts = []
    for attempt, n in enumerate(REFERENCE):
        refs, calls = {}, []
        for law in ("L1249", PILOT_LAW):
            refs[law], info = draw(law, f"pilot/ref/{attempt}", n)
            calls.append(info)
        ratios = {}
        for law in ("L1249", PILOT_LAW):
            plants, info = draw(law, f"pilot/plant/{attempt}/{law}", 12)
            calls.append(info)
            scores = []
            for index in PLANTED_CASES:
                row = plants[index]
                wanted = np.r_[row[0], row[COPIES], row[2*COPIES:2*COPIES + 4]]
                sums = {name: contributions(samples, wanted).sum(axis=0)
                        for name, samples in refs.items()}
                log_ratio = log_score(sums[PILOT_LAW], n)[0] - log_score(sums["L1249"], n)[0]
                scores.append(dict(index=index, counts=wanted.tolist(), ratio=2**float(log_ratio),
                                   reference_sums={name: tally.tolist() for name, tally in sums.items()}))
            ratios[law] = scores
        power = dict(separator_above20=sum(x["ratio"] > 20 for x in ratios[PILOT_LAW]),
                     L1249_below1=sum(x["ratio"] < 1 for x in ratios["L1249"]))
        passed = min(power.values()) >= 4
        attempts.append(dict(reference_keys_per_law=n, result=power, replicates=ratios,
                             calls=calls, passed=passed, awake_seconds=check_clock()))
        checkpoint(f"PILOT_ATTEMPT{attempt + 1}", status="PASS" if passed else "FAILED",
                   result=attempts[-1], pushed_freeze=commit)
        if passed:
            break
    checkpoint("STAGE1", status="PASS" if passed else "UNPOWERED", attempts=attempts,
               reference_keys_per_law=n, pushed_freeze=commit)


def interval(values):
    return np.quantile(values, [0.025, 0.975], axis=0).tolist()


def inverted_band(values):
    return np.quantile(values, [0.025, 0.975], axis=0, method="inverted_cdf").T.tolist()


def side_report(data, obs):
    keep = (np.arange(len(data)) // 12) % 8 == 0
    side = data[keep, -4:]
    out = {}
    for i, name in ((0, "square"), (2, "survival")):
        defined, same = side[:, i], side[:, i+1]
        valid = defined > 0
        exact = (defined == obs[name]["defined"]) & valid
        fraction = same[valid] / defined[valid]
        observed_rate = obs[name]["same"] / obs[name]["defined"]
        out[name] = dict(panels=len(side), defined=int(defined.sum()), same=int(same.sum()),
                         nonempty_panels=int(valid.sum()), central95_rate=interval(fraction),
                         observed_rate_lower_tail=float(np.mean(fraction <= observed_rate)),
                         same_denominator_panels=int(exact.sum()),
                         same_denominator_observed_or_lower=int(np.sum(exact & (same <= obs[name]["same"]))))
        if name == "survival":
            out[name]["planner_12_over_25_lower_tail_on_proxy"] = float(np.mean(fraction <= 12 / 25))
    return out


def configuration(samples, wanted, weights, observed):
    n = len(samples)
    assert n % (CLUSTERS * 12) == 0
    raw = contributions(samples, wanted)
    grouped = raw.reshape(CLUSTERS, n // CLUSTERS, -1).sum(axis=1)
    sums = grouped.sum(axis=0)
    score, recovery, masses = log_score(sums, n)
    bootstrap_scores = log_score(weights @ grouped, n)[0]
    counts = samples[:, 2*COPIES:2*COPIES + 4]
    bands = inverted_band(counts)
    comparable = [(lo <= x <= hi) for (lo, hi), x in zip(bands, wanted[2:], strict=True)]
    triple = samples[:, COPIES:2*COPIES]
    pattern_masks = [x["mask"] for x in observed["patterns"]]
    marginals = [float(np.mean((samples[:, :COPIES] & ((1 << 31) - 1)) == pattern_masks[0]))]
    for mask, offset, width in zip(pattern_masks[1:], [0, 22, 26], [22, 4, 2], strict=True):
        marginals.append(float(np.mean(((triple >> offset) & ((1 << width) - 1)) == mask)))
    return dict(log2_score=float(score), log2_bootstrap95=interval(bootstrap_scores),
                joined_recovery=float(recovery), unsmoothed_joint_key_mass=float(sums[0] / n),
                joint_positive_keys=int(np.sum(raw[:, 0] > 0)), zero_key_hit_95_upper=1 - 0.05**(1 / n),
                first_pair_and_shift_rate=float(sums[5] / n), final_triple_rate=float(sums[6] / n),
                four_marginal_DS_rates=marginals, exact_bin_masses=masses.tolist(),
                profile_component=float(np.prod(masses)), exact_bin_hits=sums[1:5].tolist(),
                profile_mean=counts.mean(axis=0).tolist(), profile95=bands,
                profile_bins_compatible=[bool(x) for x in comparable],
                side=side_report(samples, observed)), bootstrap_scores


def main():
    _, commit = pushed()
    power = read(OUT / "STAGE1.json")
    assert power["status"] == "PASS" and power["pushed_freeze"] == commit
    n = power["reference_keys_per_law"]
    checkpoint("STAGE2_START", status="RUNNING", reference_keys_per_law=n, pushed_freeze=commit)
    observed = read(OUT / "STAGE0.json")["observations"]
    wanted = target(observed)
    rng = np.random.default_rng(seed("main/bootstrap"))
    weights = rng.multinomial(CLUSTERS, np.full(CLUSTERS, 1 / CLUSTERS), size=BOOTSTRAPS)
    results, reps = {}, {}
    for name, family in ((name, family) for family, names in GRIDS.items() for name in names):
        samples, call = draw(name, "main/reference", n, with_sides=True)
        row, reps[name] = configuration(samples, wanted, weights, observed)
        results[name] = dict(row, call=call, key_bits=prices(name), family=family,
                             grid_size=len(GRIDS[family]), grid_penalty_bits=log2(len(GRIDS[family])))
        write(OUT / "STAGE2_PROGRESS.json", results)
        print(name, row["log2_score"], row["profile_bins_compatible"], flush=True)
    l_score = results["L1249"]["log2_score"]
    w_score = results["W4"]["log2_score"]
    families = {}
    for family, names in GRIDS.items():
        penalty = log2(len(names))
        for name in names:
            row = results[name]
            score = row["log2_score"] - penalty
            row.update(ratio_L1249=2**(score - l_score), ratio_W4=2**(score - w_score),
                       passes=(score - max(l_score, w_score) >= log2(20)
                               and all(row["profile_bins_compatible"])))
        best = max(names, key=lambda name: results[name]["log2_score"])
        family_boot = np.max([reps[name] for name in names], axis=0) - penalty
        families[family] = dict(best=best, passes=[name for name in names if results[name]["passes"]],
                                ratio_L1249=results[best]["ratio_L1249"],
                                ratio_W4=results[best]["ratio_W4"],
                                ratio_L1249_bootstrap95=interval(2**(family_boot - reps["L1249"])),
                                ratio_W4_bootstrap95=interval(2**(family_boot - reps["W4"])))
    passers = [name for name, row in results.items() if row["passes"]]
    checkpoint("STAGE2", status="PASSER" if passers else "PRICED_NEGATIVE", configs=results,
               families=families, passing_settings=passers, reference_keys_per_config=n,
               target=wanted.tolist(), pushed_freeze=commit)
    (OUT / "STAGE2_PROGRESS.json").unlink()


if __name__ == "__main__":
    environment(WORK)
    {"freeze": freeze, "pilot": pilot, "main": main}[sys.argv[1]]()
