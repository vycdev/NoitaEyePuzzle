"""Freeze and run the Noita used-alphabet pilot, with a gated single CSV read."""

import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import os
import sys

from as1834_clock import OUT, ROOT, STAGE_BOUNDS, WORK, begin, checkpoint, git, read, tick

for env_key in ("TMPDIR", "TMP", "TEMP", "PYTHONPYCACHEPREFIX", "XDG_CACHE_HOME"):
    os.environ[env_key] = str(WORK / "tmp")
sys.dont_write_bytecode = True

from as1834_estimator import ALPHA, POOLED_DEPTHS, RIDGE, VARIANTS, self_check, vectors
from as1834_model import (DEPTHS, GAPS, KEY_DRAW_CAP, LANGUAGES, LAWS, N, NAMES, SIZES,
                          SOURCE_DRAW_CAP, cuts, doubles, frame, measure, prefix_lengths, relabel)
from as1834_pilot import CALIBRATION, PILOT, POOL, SOURCE_PAIRS, TRAIN, stage2
from as1834_precheck import pin

NULL_LABEL = "step1834-eye-per-message-relabel"
FIRST_GLYPHS = (50, 80, 36, 76, 63, 34, 27, 77, 33)
CODE = ("as1834_clock.py", "as1834_model.py", "as1834_sources.py", "as1834_precheck.py",
        "as1834_estimator.py", "as1834_pilot.py", "as1834_run.py")


def freeze():
    check = begin(1)
    stage0 = read("STAGE0")
    assert stage0["status"] == "PASS" and stage0["raw_eye_reads"] == 0
    lengths, pairs, tree, windows = frame()
    synthetic_checks = self_check()
    check()
    checkpoint(
        "PROTOCOL", "FROZEN_BEFORE_REFERENCE_OR_PILOT",
        one_worker=True, stage_awake_caps=STAGE_BOUNDS,
        script_pins=[pin(f"scripts/{name}") for name in CODE],
        dependency_pins=[*stage0["inherited_inputs"], *stage0["support"],
                         *({key: item[key] for key in ("path", "bytes", "sha256")}
                           for item in stage0["upstream_generators"])],
        stage0_pin=pin(OUT / "STAGE0.json"),
        sources=stage0["books"], mappings=stage0["mappings"],
        source_sampling={
            "books": "Two audited step 1810 books per language. Verify raw and prior normalized hashes.",
            "normalization": "Start from exact raw Gutenberg body. NFC lowercase, keep a-z in English and "
                             "a-z plus åäö in Finnish; fold other characters when their NFKD base is allowed.",
            "partition": "Raw prose split by character offsets in equal fifths. First ranks letters, "
                         "next four hold training, calibration, pilot and paired source checks respectively.",
            "mapping": "Rank usable letters by minimum within-letter fraction across the two books' design parts. "
                       "Keep at most K-1 with at least 0.0015 each, tie by name. Fold the rest by the fixed "
                       "table with most frequent kept letter as fallback. The residual K-letter slots label "
                       "word boundaries. With one slot use space; with more, use one punctuation boundary and "
                       "CRC32 of adjacent original words modulo the remaining slots for other boundaries.",
            "plant": "Original 1279 P tree and 1774 eighteen-copy window projection. Require exactly K used "
                     "source symbols before emitting. Report whole-body used counts and Shannon entropy in bits.",
            "conditional_zero": "Jointly draw fresh sources, nominal bank and raw move rows before each "
                                "zero test. Keep keys with zero actual adjacent equalities. No universal "
                                "no-double row restriction. Paired control requires zero in both books.",
            "pools": POOL, "text_attempt_cap": SOURCE_DRAW_CAP, "zero_attempt_cap": KEY_DRAW_CAP,
        },
        input=stage0["eye_csv"], prior_public_information=[
            "Facts 79–81 flatness/no doubles/empty domains, A27 practice and unused names",
            "Facts 100 and 102 frame/lengths/opening tree/all nine included, E2 terminal glyph 34",
            "Step 1761 published opening and source-copy coordinates; the 18 windows are a practice prior"
        ],
        unexamined="Alphabet-size feature likelihoods and compatibility of the nine framed Eye bodies",
        cards=N, sizes=SIZES, nominal_sites="Uniform K through min(K+8, 41) before zero conditioning",
        readers="Uniform cyclic non-adjacent bank from 1775. Used IDs occupy its first K "
                "randomly ordered positions. Motion and reset from 1774.",
        languages=LANGUAGES, laws=LAWS, lengths=lengths, opening_pairs=pairs,
        opening_tree=tree, source_copy_windows=windows, last_fork_cuts=cuts()[0],
        prefix_dedup_cuts=cuts()[1],
        features={
            "a": "Pool glyphs in the first d positions from each last fork (first diverging glyph included), "
                 "d=1..30. Record raw union for diagnostics. Score the pooled first-occurrence ranks, "
                 "assigned separately within each full body, for independent relabel invariance.",
            "b": "Per-message cumulative distinct glyph curves, partitioning shared prefix nodes to their "
                 "earliest archived message. Score means and population SDs of the nine curves at fixed depths.",
            "c": "Count returns at each gap 2..12 whose later cell represents its prefix node. Use same-body "
                 "pairs only and include a shared earlier cell when the later node is retained.",
            "pooled_score_depths": POOLED_DEPTHS, "local_score_depths": DEPTHS, "gaps": GAPS,
        },
        estimator={
            "variants": VARIANTS, "first": "All frozen scored features",
            "second_if_first_fails": "Returns only, same calibration algorithm, fresh seed labels",
            "point": "Equal size and nuisance weights. For each size average Gaussian kernels at "
                     "per-(language, law, book) means, shared within-group covariance. Highest score "
                     "wins with smaller size first in a tie.",
            "covariance": f"Within-stratum SD scaling, then correlation shrunk by {RIDGE} toward identity",
            "compatibility": "For each size compare max log score minus size log score with the size's "
                             "64 held-out scores independently in each nuisance stratum. P=(1+# >=)/(65). "
                             "Keep size if the maximum across nuisance strata is strictly above 0.10. "
                             "This nominal 90% set covers only the stated grid and source priors. Exact "
                             "finite-sample rank coverage assumes exchangeability within a stratum.",
            "alpha": ALPHA, "synthetic_estimator_checks": synthetic_checks,
        },
        sample={
            "training_per_size_language_law_book": TRAIN,
            "calibration_per_size_language_law_book": CALIBRATION,
            "pilot_per_size_language_law": PILOT, "pilot_books": "Five per book, alternating",
            "source_pairs_per_size_language_law": SOURCE_PAIRS,
            "paired_source_diagnostic": "Same nominal bank, reset and move key; distinct prose books. "
                                        "Report signed and absolute paired changes and median shifts.",
            "seeds": "First 8 SHA-256 bytes (big-endian) of slash-joined labels starting with 1834. "
                     "Partition, size, language, law, explicit book IDs, ordinal, proposal, purpose and "
                     "source attempt labels as in pinned code. Variants share reference and calibration.",
        },
        success_rule="Every cell must have at least 8/10 point estimates within ±3 of used count. "
                     "In each 27/language/law cell at least 8/10 sets exclude 20 and at least 8/10 "
                     "exclude 36. Both are required. One pre-frozen fallback if needed. No Eye data if both fail.",
        eye_rule="If and only if a frozen pilot passes, read the pinned CSV once, remove c0, retain cL "
                 "and require all published lengths/forks/zero doubles. Predict once and require identical "
                 "prediction and score features for the independent per-message relabel. Raw pooled count "
                 "is a diagnostic and can change. No puzzle key fitting or recovery.",
        eye_null_seed_label=NULL_LABEL, raw_eye_reads=0,
    )


def confirm_freeze(commit):
    check = lambda: tick(read("STAGE1_START")["deadline_awake_seconds"])
    check()
    assert git("rev-parse", f"{commit}^{{commit}}") == commit
    remote_head = git("rev-parse", "refs/remotes/origin/main")
    git("merge-base", "--is-ancestor", commit, remote_head)
    protocol_file = OUT / "PROTOCOL.json"
    assert git("rev-parse", f"{commit}:{protocol_file.relative_to(ROOT)}") == git(
        "hash-object", str(protocol_file))
    check()
    checkpoint("STAGE1", "PUSHED", freeze_commit=commit, origin_main=remote_head,
               protocol=pin(protocol_file), raw_eye_reads=0)


def verify_freeze():
    stage1 = read("STAGE1")
    assert stage1["status"] == "PUSHED" and stage1["protocol"] == pin(OUT / "PROTOCOL.json")
    protocol = read("PROTOCOL")
    for expected in [*protocol["script_pins"], *protocol["dependency_pins"], protocol["stage0_pin"]]:
        assert expected == pin(expected["path"]), f"Changed frozen dependency: {expected['path']}"
    assert git("rev-parse", "HEAD:" + protocol["input"]["path"]) == protocol["input"]["git_blob"]
    return protocol


def load_eye(source):
    payload = (ROOT / source["path"]).read_bytes()
    assert len(payload) == source["bytes"] and sha256(payload).hexdigest() == source["sha256"]
    lines = {name: [] for name in NAMES}
    records = csv.DictReader(StringIO(payload.decode("ascii")))
    assert records.fieldnames == ["message", "index", "row_pair", "type", "digits_base5", "value"]
    for row in records:
        line = lines[row["message"]]
        index, value = int(row["index"]), int(row["value"])
        digits = row["digits_base5"]
        assert index == len(line) and len(digits) == 3 and all(ch in "01234" for ch in digits)
        assert value == int(digits, 5) and 0 <= value < N
        assert row["type"] == ("down" if index % 2 else "up")
        line.append(value)
    assert tuple(line[0] for line in lines.values()) == FIRST_GLYPHS
    assert lines["east2"][-1] == 34
    body = [line[1:] for line in lines.values()]
    assert list(map(len, body)) == list(frame()[0])
    assert prefix_lengths(body) == frame()[1] and doubles(body) == 0
    return body


def stage3(estimator, protocol):
    check = begin(3)
    decision = read("STAGE2")
    if estimator is None:
        assert decision["status"] == "UNPOWERED"
        checkpoint("STAGE3", "SKIPPED_UNPOWERED", raw_eye_reads=0)
        return
    assert decision["status"] == "PASS" and decision["selected"] in VARIANTS
    assert decision["pilots"][decision["selected"]]["passed"]
    check()
    checkpoint("STAGE3_READ_START", "GATE_PASSED", selected=decision["selected"],
               input_pin=protocol["input"])
    body = load_eye(protocol["input"])
    observed = measure(body)
    null = measure(relabel(body, NULL_LABEL))
    for key in ("pooled", "returns", "local"):
        assert observed[key] == null[key]
    name = decision["selected"]
    estimate = estimator.predict(vectors(observed)[name])
    assert estimate == estimator.predict(vectors(null)[name])
    check()
    checkpoint("STAGE3", "MEASURED", raw_eye_reads=1, variant=name, eye=estimate,
               includes_27=27 in estimate["compatible"], per_message_relabel_unchanged=True,
               features=observed, raw_pooled_relabel=null["raw_pooled"])


def run():
    check = begin(2)
    protocol = verify_freeze()
    estimator = stage2(check)
    stage3(estimator, protocol)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["freeze"]:
        freeze()
    elif args[:1] == ["confirm-freeze"] and len(args) == 2:
        confirm_freeze(args[1])
    elif args == ["run"]:
        run()
    else:
        raise SystemExit("Usage: as1834_run.py freeze | confirm-freeze COMMIT | run")
