"""Pin exact task artifacts and independently check all RNG key namespaces."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess


SOURCE = Path("scripts/work/W369")
BULK = Path("generated/work_W369")
RESULTS = Path("results/work/W369")

BULK_NAMES = (
    "primary.bin", "replay.tsv", "equal_parents.bin", "equal_refs.bin", "count_scores.tsv",
    "occupancy.tsv", "specificity.tsv", "specificity_selected.bin", "independent_coverage.tsv",
    "fiber_likelihood.tsv", "fiber_replay.bin", "heterogeneity_norms.tsv", "heterogeneity.tsv",
    "bundle_selected.bin", "bound_intervals.tsv", "motif_parents.bin", "motif_selected.bin",
    "conditional_mcmc.tsv", "mcmc_selected.bin", "annealing.tsv", "annealing_trace.tsv",
)


def fixture(path):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {"size": path.stat().st_size, "sha256": digest.hexdigest()}


def seed_names():
    primary = [(a, p, n) for a in range(3) for p, n in [(0, 32), (1, 64)]]
    depth = [(1, 0, 1024)] + [(a, 1, 512) for a in range(3)]
    broad = [(a, 0, 2048) for a in range(1, 4)] + [(a, 1, 1024) for a in range(4)]
    fiber = [(1, 0, 1024), (0, 1, 512), (1, 1, 512)]
    mcmc = [(1, 0, 1024), (0, 1, 256), (1, 1, 256)]
    menu = [
        ((503, 504), primary),
        ((505,), [(0, 0, 1)]),
        (range(511, 515), depth),
        ((521, 522), depth),
        ((531, 532), broad),
        ((541, 543), fiber),
        ((542,), [(a, p * 9 + j, n) for a, p, n in fiber for j in range(9)]),
        ((551,), [(a, 0, 1024 * 16) for a in range(8)]),
        (range(561, 566), [(0, 0, 64)]),
        ((571, 573, 574), mcmc),
        ((572,), [(a, b, 256) for a in range(2) for b in range(200)]),
        ((581, 582), fiber),
        ((591,), [(a, 0, 48) for a in range(2)]),
        ((592,), [(a, p, 48) for a in range(2) for p in range(9)]),
        ((593,), [(a, p, 48) for a in range(2) for p in range(27)]),
    ]
    for namespaces, groups in menu:
        for suffix in namespaces:
            for arm, phase, size in groups:
                for index in range(size):
                    yield 369120000 + suffix, arm, phase, index


def fixed_key(master, arm, phase, index):
    return int.from_bytes(master.to_bytes(4, "big") + bytes((arm, phase)) + index.to_bytes(2, "big"), "big")


def original_key(master, arm, phase, index):
    return master + 100000 * arm + 10000 * phase + index


def seed_report():
    seeds = list(seed_names())
    keys = [fixed_key(*case) for case in seeds]
    assert len(set(keys)) == len(keys)
    prototype = [case for case in seeds if case[0] <= 369120532]
    old = {original_key(*case) for case in prototype}
    first = {original_key(*case) for case in prototype if case[0] == 369120511}
    second = {original_key(*case) for case in prototype if case[0] == 369120521}
    assert len(first & second) == 2520
    digest = sha256()
    for key in sorted(keys):
        digest.update(key.to_bytes(8, "big"))
    return {
        "distinct_packed_rng_keys": len(keys),
        "packed_key_sha256": digest.hexdigest(),
        "old_formula_source_collisions_between_equal_and_class_count_stages": len(first & second),
        "old_formula_source_collision_cohort_size": len(first),
        "colliding_prototype_keys_across_audited_namespaces": len(prototype) - len(old),
    }


def main():
    output = RESULTS / "MANIFEST.json"
    files = sorted(path for path in SOURCE.iterdir() if path.is_file())
    files.append(Path("scripts/near_class_cycle_screen_20261026.cpp"))
    files.extend(BULK / name for name in BULK_NAMES)
    results = sorted(path for path in RESULTS.iterdir() if path.is_file() and path != output)
    compact = {str(path): fixture(path) for path in results}
    assert all(value["size"] < 1024 * 1024 for value in compact.values())
    assert sum(value["size"] for value in compact.values()) < 5 * 1024 * 1024
    payload = {
        "regenerate": "bash scripts/work/W369/reproduce.sh",
        "python": subprocess.check_output(["python3", "--version"], text=True).strip(),
        "compiler": subprocess.check_output(["clang++", "--version"], text=True).splitlines()[:2],
        "randomness": seed_report(),
        "sources_and_bulk": {str(path): fixture(path) for path in files},
        "compact_results": compact,
    }
    output.write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
