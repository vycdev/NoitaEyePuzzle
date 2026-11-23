"""Immutable inputs and run schedule for the multi-start practice panel."""

from pathlib import Path
import subprocess
import sys

from ft1578_runtime import ROOT, pin, read, verify
from ms1705_run import OLD_OUT, OUT, WORK, LABELS, opened, checkpoint

SCHEDULE = OUT / "FREEZE.json"
PLANT_CAP = 1800
SHUFFLE_CAP = 900
PROPOSAL_CAP = 210
MIN_CORRECT = 1007
MIN_SEALED_LEFT = 4200
LANE3 = ROOT.with_name(ROOT.name + "-lane3")


def git(*args, **kwargs):
    return subprocess.run(["git", *map(str, args)], cwd=ROOT, check=True, **kwargs)


def commit_push(paths, message):
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/check_artifact_budget.py")],
                   cwd=ROOT, check=True)
    git("commit", "-m", message)
    for attempt in range(5):
        pushed = subprocess.run(["git", "push", "origin", "main"], cwd=ROOT)
        if not pushed.returncode:
            return git("rev-parse", "HEAD", capture_output=True, text=True).stdout.strip()
        if attempt < 4:
            git("pull", "--rebase", "origin", "main")
    raise RuntimeError("Push failed after five attempts")


def schedule():
    starts = [dict(method="archive", seed=1283, root=False)]
    boot_profiles = [
        # horizon, weight, archived-boot exponent, noise, root domains
        (4, 3.5, 0, .22, True), (8, 4.5, 0, .12, False),
        (18, 4, 0, .32, True), (35, 5, 0, .45, False),
        (12, 0, .5, .3, True), (12, 0, 1.5, .45, False),
    ]
    bridge_profiles = [
        # gap, rounds, identity prior, avoidance, name weight, early weight, sparse mix, root
        (12, 20, .5, .03, 1.2, 1.0, 0, True),
        (20, 24, .4, .05, 1.0, 1.8, 0, True),
        (30, 24, .8, .10, .75, 1.5, 0, False),
        (43, 28, .35, .01, .85, .9, 0, True),
        (18, 24, 1.4, .12, 1.3, .6, .55, True),
        (32, 26, .40, .04, 1.0, 1.0, .75, False),
        (48, 26, .75, .06, .55, 1.8, .55, True),
        (22, 32, .20, .02, 1.2, .3, .85, True),
        (36, 30, .6, .06, .45, 3.0, .35, False),
    ]
    for horizon, weight, power, noise, root in boot_profiles:
        starts.append(dict(method="early", horizon=horizon, early_weight=weight,
                           archived_boot=power, jitter=noise, root=root, bridge=0))
    for gap, rounds, prior, avoid, reset, early, sparse, root in bridge_profiles:
        starts.append(dict(method="bridge", bridge=gap, bridge_steps=rounds, bridge_prior=prior,
                           avoidance=avoid, reset_weight=reset, early_weight=early,
                           horizon=10, jitter=.15, sparse_weight=sparse, root=root))
    for index, start in enumerate(starts[1:], 1):
        start.update(seed=17050000 + index, iterations=160)
    return starts


def freeze():
    import numpy
    import pysolvers
    import scipy

    from he1699_engine import ASSETS, LEVELS
    from wt1694_solver import PIN_COUNT, stock

    archive = read(OLD_OUT / "FREEZE.json")
    inputs = {}
    for label in LABELS:
        for shuffle in (False, True):
            tag = label + ("-shuffle" if shuffle else "")
            original = archive["inputs"][label + "-960" + ("-shuffle" if shuffle else "")]
            inputs[tag] = {field: verify(original[field], path)
                           for field, path in zip(("packet", "root"), opened(label, shuffle), strict=True)}
    scripts = ROOT / "scripts"
    owned = sorted(scripts.glob("ms1705_*.py"))
    source = {spec["path"]: verify(spec) for spec in archive["code"].values()}
    source.update({spec["path"]: spec for spec in map(pin, owned)})
    starts = schedule()
    checkpoint("FREEZE", status="FROZEN_BEFORE_MULTI_START_GRADING", cards=43, alphabet=27,
               framing="L1249, all nine messages reset, same 960-letter mask as step 1699",
               inputs=inputs, baseline=pin(OLD_OUT / "FREEZE.json"), starts=starts, code=source,
               native={name: pin(ASSETS / name) for name in ("rank.dylib", "deadline.dylib")},
               pysolvers=pin(Path(pysolvers.__file__)), python=sys.version.split()[0],
               numpy=numpy.__version__, scipy=scipy.__version__,
               selector="Maximize first-choice supplied-position matches, then minimize archived joint loss, "
                        "then prefer the earlier schedule index. For new starts, keep the better of "
                        "Hungarian-rounded soft names and maximum supplied agreement with the same top move rows.",
               prefix_cache="Reuse work only for identical full proposal inputs: names, fixed moves, readers, "
                            "given plaintext/ciphertext prefixes and root bytes. Recompute the replay and "
                            "selection on each packet, including shuffles.",
               engine=dict(name="Unchanged 1699 stock whole-text solver, earliest legal replay",
                           cuts=LEVELS, pins=PIN_COUNT, sat_seed=stock.SEED,
                           plant_search_s=PLANT_CAP, shuffle_search_s=SHUFFLE_CAP,
                           proposal_per_start_s=PROPOSAL_CAP),
               rules=dict(pilot=dict(min_hard_english_hits=600, max_other_drop=20),
                          read="At least 1007 of 1027 letters, independently re-encrypt and reverse "
                               "all nine messages and prove ciphertext equivalence to the planted key.",
                          opened="Three practice reads, all three shuffle runs completed to a result "
                                 "or the full cap, zero shuffle keys. Caps remain unresolved.",
                          sealed="Open only after the opened pass with at least 4200 awake seconds left. "
                                 "Require at least three practice reads and four proven keyless shuffles.",
                          isolation="Workers receive only packet, root, schedule and proposal or search assets. "
                                    "Push captures blind search decisions before evaluator files are read.",
                          min_correct=MIN_CORRECT, max_worker_rss_bytes=5 << 30, workers=2),
               regeneration="With the pinned baseline packet/root and binaries, run "
                            "scripts/ms1705_worker.py start PACKET ROOT results/multistart43_1705_20261123/"
                            "FREEZE.json OUTPUT.json INDEX using one BLAS thread.")
    return commit_push([*owned, WORK / ".gitignore", *sorted(OUT.glob("*.json"))],
                       "Freeze multi-start proposals for hidden-letter practice puzzles")


def verify_protocol():
    config = read(SCHEDULE)
    assert config["starts"] == schedule()
    for spec in (*config["code"].values(), *config["native"].values(), config["pysolvers"]):
        verify(spec)
    for row in config["inputs"].values():
        for spec in row.values():
            verify(spec)
    return config
