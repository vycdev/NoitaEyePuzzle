"""Freeze and sample natural and control opening trees for the Noita puzzle."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
import json
import platform
import random

import numpy as np
import scipy

from fl1881_clock import OUT, WORK, load, pin, stage, write
from fl1881_features import FEATURES, TAIL_KEYS, controls, depths, exact_tail, features, tail_flags
from fl1881_sources import (
    EDITION_PLAN, EXCLUSIONS, MIN_LETTERS, MODE_ALIASES, MODES, PASSAGE_MANIFEST,
    SET_SIZE, TREE_MANIFEST, WINDOW_SIZE, describe, editions, prior, roster,
)

DRAWS = 8192
SEED_PREFIX = "1881-opening-tree-v1"
PANELS = ("natural", "mixed", "shuffle")
SPLITS = ("train", "heldout")
STRATA = ("en_formulaic", "en_ordinary", "fi_formulaic", "fi_ordinary")
LABELS = {
    "en": ("en_formulaic", "en_ordinary"),
    "fi": ("fi_formulaic", "fi_ordinary"),
    "formulaic": ("en_formulaic", "fi_formulaic"),
    "ordinary": ("en_ordinary", "fi_ordinary"),
}
CONTRASTS = (("en", "fi"), ("formulaic", "ordinary"),
             ("en", "mixed"), ("fi", "mixed"),
             ("formulaic", "mixed"), ("ordinary", "mixed"))
BAR = 0.75
L2 = 0.1
MIN_SCALE = 0.05
SCALE = (36, 36, 36, 36, 36, 9, 30, 30)
JOB_FILES = (
    "scripts/fl1881_clock.py", "scripts/fl1881_geometry.py",
    "scripts/fl1881_sources.py", "scripts/fl1881_features.py",
    "scripts/fl1881_sample.py", "scripts/fl1881_model.py",
    "scripts/ts1875_sources.py", "scripts/ts1875_liturgy.py", "scripts/ts1875_stage0.py",
)


def protocol():
    return dict(
        question="Can a nine-unit opening tree distinguish language, text kind, or locality?",
        corpus_manifests=[pin(TREE_MANIFEST), pin(PASSAGE_MANIFEST)],
        code=[pin(path) for path in JOB_FILES],
        software=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__),
        edition_plan=EDITION_PLAN, exclusions=EXCLUSIONS,
        split="Hold out whole edition families. Alternate segmentations are omitted. Use "
              "distinct seed namespaces and no training edition in held-out inputs.",
        sampling=("Each draw picks an edition uniformly within its stratum, then uniformly "
                  "picks one eligible non-overlapping source window, then uniformly samples "
                  "nine distinct ordinal units. Windows use successive 200 source units, "
                  "bounded by Bible book and prayer section, before filtering for length. "
                  "A window qualifies at nine units. Sampling with replacement across draws."),
        window_units=WINDOW_SIZE, minimum_unit_letters=MIN_LETTERS, units_per_set=SET_SIZE,
        modes=MODES, normalization_aliases=MODE_ALIASES,
        normalization_weight="Choose either effective mode with equal probability per draw across a common set.",
        nulls={
            "mixed": "Same stratum and normalization. Represent each edition in the stratum as "
                     "evenly as possible across nine slots, randomizing remainder allocations. "
                     "Select one window per edition and sample allotted ordinals without replacement.",
            "shuffle": "Paired to natural on units and normalization. Uniformly permute each "
                       "normalized unit's letters independently, keeping length and composition. "
                       "Materialize only its first 30 letters, by sampling without replacement.",
        },
        draws_per_panel_split_stratum=DRAWS, strata=STRATA, panels=PANELS,
        seed_namespace=f"{SEED_PREFIX}/{{split}}/{{stratum}}/{{natural,mixed,shuffle}}",
        features=FEATURES, feature_caps=SCALE,
        tail_events=TAIL_KEYS,
        tail_reading="Primary is all nine share a first letter and any pair shares at least "
                     "20, independent of exact tree matching. Also give 24 and two-letter "
                     "root diagnostics. Exact natural rates average uniform combinations "
                     "within windows, equal windows per edition, equal editions per stratum, "
                     "equal effective modes, and equal relevant strata per class. Pooled "
                     "all-edition tail permits editions from both data splits.",
        contrasts=CONTRASTS, positive_classes=LABELS, balanced_accuracy_bar=BAR,
        model=dict(name="balanced ridge logistic regression", penalty=L2, minimum_scale=MIN_SCALE,
                   boundary="positive when score > 0", standardization="training only",
                   optimizer="L-BFGS-B, analytic gradient, gtol=1e-9, ftol=1e-13, maxiter=1000"),
        reading_rule=("One geometry scoring call after a remote-verified model freeze. "
                      "Evaluate only contrasts that meet the held-out bar. For each decision "
                      "report P(decision|positive)/P(decision|negative) using half-add "
                      "smoothed held-out confusion, equal prior odds, and raw hit/false-alarm "
                      "rates. Mark the decision as outside tail calibration when either "
                      "comparison class has zero held-out draws at least as extreme in "
                      "min pair depth (capped at two) and max depth together. "
                      "Outside tail calibration, report the nominal decision odds without "
                      "using them to recommend language or kind. Shuffled controls are "
                      "diagnostics. Never combine contrast odds."),
        owner_gate="Source-only exploratory tree test, with no puzzle key training or replay.",
    )


def stage_one():
    with stage(1):
        frozen = protocol()
        source_list = editions()
        roster(source_list)
        # The input corpus audit above already compares all distinct historical modes.
        probes = ("  \"Finland's\": Ääni, Öö! Å.", "JOEL: (A—B)", "ruu’on kaiku")
        for sample in probes:
            for mode, letters_mode in MODE_ALIASES.items():
                assert prior.normalize(sample, mode).replace(" ", "") == prior.normalize(sample, letters_mode)
        write(OUT / "DESIGN.json", frozen)
        write(OUT / "STAGE1.json", dict(
            source_count=len(source_list), sources=[describe(s) for s in source_list],
            feature_controls=controls(), normalization_alias_probes=len(probes) * len(MODE_ALIASES),
            sampling_calls=0, eye_scoring_calls=0,
        ))


@lru_cache(maxsize=192)
def drop_alias(word, mode):
    return word.translate(prior.FOLD) if mode == "folded_letters" else word


def draw_units(rng, source, size, mode):
    window = rng.choice(source.windows)
    return [drop_alias(word, mode) for word in rng.sample(window, size)]


def sample_group(split, stratum, sources, check):
    natural_rng, mixed_rng, shuffle_rng = (
        random.Random(f"{SEED_PREFIX}/{split}/{stratum}/{panel}") for panel in PANELS
    )
    arrays = {panel: np.empty((DRAWS, len(FEATURES)), dtype=np.uint8) for panel in PANELS}
    source_hits = {source.name: Counter({name: 0 for name in ("draws", *TAIL_KEYS)})
                   for source in sources}
    for ordinal in range(DRAWS):
        if ordinal % 512 == 0:
            check()
        anchor = natural_rng.choice(sources)
        mode = natural_rng.choice(MODES)
        units = draw_units(natural_rng, anchor, SET_SIZE, mode)
        order = mixed_rng.sample(sources, len(sources))
        quotient, extra = divmod(SET_SIZE, len(sources))
        mixed = [word for rank, source in enumerate(order)
                 for word in draw_units(mixed_rng, source, quotient + (rank < extra), mode)]
        shuffled = [shuffle_rng.sample(word, MIN_LETTERS) for word in units]
        natural = features(depths(units))
        source_hits[anchor.name]["draws"] += 1
        source_hits[anchor.name].update(key for key, hit in zip(TAIL_KEYS, tail_flags(natural)) if hit)
        arrays["natural"][ordinal] = natural
        arrays["mixed"][ordinal] = features(depths(mixed))
        arrays["shuffle"][ordinal] = features(depths(shuffled))
    return arrays, dict(source_hits)


def exact_source(source, check):
    modes = {}
    for mode in MODES:
        subsets = 0
        combinations_positive = Counter()
        rates = {name: Fraction(0) for name in TAIL_KEYS}
        for window in source.windows:
            check()
            n, counts = exact_tail([drop_alias(word, mode) for word in window])
            subsets += n
            for name, count in zip(TAIL_KEYS, counts):
                combinations_positive[name] += count
                rates[name] += Fraction(count, n)
        modes[mode] = dict(
            subsets=subsets, positive_subsets=dict(combinations_positive),
            window_average={name: float(rate / len(source.windows)) for name, rate in rates.items()},
        )
    return modes


def check_design():
    assert load(OUT / "DESIGN.json") == json.loads(json.dumps(protocol()))
