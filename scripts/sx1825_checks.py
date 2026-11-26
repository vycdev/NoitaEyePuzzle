"""Calibrate on the pinned books and check self-extension on tiny planted decks."""

from itertools import permutations
from math import fsum
from random import Random
import subprocess
from unittest.mock import patch

import numpy as np

from ft1578_runtime import ROOT, free_disk, pin, read
from sx1825_inputs import LANGUAGE, OUT, WORK, begin, check_clock, checked, checkpoint
from sx1825_loop import (BASE_CPU, DECK_CPU, FIRST_CPU, LATER_CPU, MARGIN, PERCENTILE,
                         RETRY_CPU, ROOT_CPU, ROUNDS, WINDOW, add, halves, offer, score_edges)


def calibrate():
    model_pins = read(OUT / "MODELS.json")
    thresholds = {}
    for language, sources in model_pins["source_tokens"].items():
        table = np.fromfile(checked(model_pins["models"][language]["table"]), dtype="<f8")
        groups = []
        for source in sources:
            sequence = np.fromfile(checked(source), dtype=np.uint8).astype(np.intc)
            size = len(sequence) - 3
            indices = (((sequence[:size] * 27 + sequence[1:size + 1]) * 27
                        + sequence[2:size + 2]) * 27 + sequence[3:])
            means = np.lib.stride_tricks.sliding_window_view(table[indices], WINDOW).mean(axis=1)
            groups.append(means)
        combined = np.concatenate(groups)
        thresholds[language] = dict(bits_per_letter=float(np.quantile(combined, PERCENTILE)),
                                    windows=[len(x) for x in groups])
    return thresholds


def exhaustive_prefix(packet, legal_rows):
    """Enumerate move rows and test injective reset naming on known observations."""
    n = packet["n"]
    identity = tuple(range(n))
    for row in legal_rows:
        rows = (identity, row)
        slots, glyphs = {}, {}
        compatible = True
        for line, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
            deck = identity
            for letter, glyph in zip(line, cipher, strict=True):
                if letter is None:
                    break
                reset_slot = deck[packet["sites"][letter]]
                if slots.get(reset_slot, glyph) != glyph or glyphs.get(glyph, reset_slot) != reset_slot:
                    compatible = False
                    break
                slots[reset_slot], glyphs[glyph] = glyph, reset_slot
                deck = tuple(deck[(old + 1) % n] for old in rows[letter])
            if not compatible:
                break
        if compatible:
            return True
    return False


def tiny_checks(end, asset):
    import ch1704_native
    from cl1466_engine import LayoutCase
    from fm1577_common import decrypt, encrypt
    from lr1821_rank import reference_decode
    from wr1784_rule import request

    rng = Random(18250071)
    rows = [row for row in permutations(range(5)) if sum(i != v for i, v in enumerate(row)) <= 4]
    good, caught, retried, checks = 0, 0, 0, []
    with patch.multiple(ch1704_native, NATIVE_LIBRARY=asset, prefix_packet=request):
        native = ch1704_native.NativeRoot(WORK / "toy.native")

        def result(packet):
            case = LayoutCase(**(packet | {"moves": dict(packet["moves"]), "names": {}}))
            root = native.propagate(case, [], (), cap=3)
            assert root is not None and root["root_complete"]
            possible = exhaustive_prefix(packet, rows)
            assert not possible or root["root_consistent"]
            return root["root_consistent"], possible

        for index in range(12):
            check_clock(end)
            text = [[rng.randrange(2) for _ in range(18)] for _ in range(9)]
            q = rng.sample(range(5), 5)
            t = [list(range(5)), list(rng.choice(rows))]
            sites = [0, 2]
            cipher = encrypt(text, q, t, sites)
            assert decrypt(cipher, q, t, sites) == text
            packet = dict(n=5, a=2, sites=sites, lm="-", source_model="-", names=[],
                          moves=[[0, t[0]]], crib=[line[:8] + [None] * 10 for line in text],
                          ciphertext=cipher)
            projected, corrections = reference_decode(packet, q, t)
            assert projected == tuple(tuple(line[8:]) for line in text) and not corrections
            extension = offer(packet, projected, None, None, "B")
            assert all(len(line) == 7 for line in extension)
            good_root, good_exact = result(add(packet, extension))
            good += good_root and good_exact
            message = rng.randrange(9)
            position = rng.randrange(3, 7)
            wrong = list(extension)
            line = wrong[message]
            wrong[message] = (*line[:position], 1 - line[position], *line[position + 1:])
            wrong_root, wrong_exact = result(add(packet, wrong))
            if not wrong_root:
                caught += 1
                retry_root, retry_exact = result(add(packet, halves(wrong)))
                retried += retry_root and retry_exact
            else:
                retry_root, retry_exact = None, None
            checks.append(dict(deck=index, wrong_message=message, wrong_index=8 + position,
                               correct_root=good_root, correct_exact=good_exact,
                               wrong_root=wrong_root, wrong_exact=wrong_exact,
                               half_retry_root=retry_root, half_retry_exact=retry_exact))
    assert good == 12 and caught >= 11 and retried == caught, checks
    return dict(seed=18250071, decks=12, correct_extensions_without_conflict=good,
                wrong_caught_by_frozen_root=caught, half_retry_consistent=retried, cases=checks)


def replay_projection(end):
    from lr1821_rank import Decoder, Quality, reference_decode, vector

    target = WORK / "decode.dylib"
    free_disk()
    subprocess.run(["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                    str(ROOT / "scripts/lr1821_decode.cpp"), "-o", str(target)],
                   check=True, timeout=min(60, end - __import__("ft1578_runtime").awake()))
    tables = {lang: np.fromfile(checked(spec["table"]), dtype="<f8") for lang, spec in
              read(OUT / "MODELS.json")["models"].items()}
    checks, letters = 0, 0
    for tag, spec in read(OUT / "PINS.json")["cases"].items():
        check_clock(end)
        packet = read(checked(spec["packet"]))
        guess = read(checked(spec["archived_guess"]))
        decoder = Decoder(packet, target)
        projection, corrections = reference_decode(packet, guess["q"], guess["T"])
        assert (projection, corrections) == decoder.decode(vector(guess["q"]), vector(guess["T"]))
        table = tables["fi" if tag.startswith("fi") else "en"]
        scorer = Quality(decoder, table, tag)
        for history, crib, line in zip(decoder.history, packet["crib"], projection, strict=True):
            known = [x for x in crib if x is not None]
            assert fsum(score_edges(known, line, table)) == scorer.line_score(history, line)
            checks += 1
            letters += len(line)
    return dict(message_projections=checks, letters_scored=letters, compiled_decoder=pin(target))


def stage1():
    end = begin(1)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if not (OUT / "RULE.json").exists():
        thresholds = calibrate()
        checkpoint("RULE", status="FROZEN_BEFORE_DEVELOPMENT_READER",
                   language=dict(window=WINDOW, percentile=PERCENTILE, thresholds=thresholds,
                                 rule="All trailing conditional log2 means must meet the book threshold, "
                                      "starting with the first complete window. Subtract the margin."),
                   model_receipt=pin(LANGUAGE / "MODELS.json"), margin=MARGIN,
                   projection="At each supplied read, put its glyph on its reader by a swap if needed. "
                              "From that projected prefix state, use candidate moves without corrections "
                              "until the first glyph off the supplied reader sites.",
                   partial="Certificate first. Otherwise use the first reader proposal or SAT candidate "
                           "with the greatest count of physical supplied matches from reset.",
                   arm_b="Use all projected letters up to the first off-site glyph, minus the same margin.",
                   arm_c="Use the true text for the number of letters the A rule allows at C's current state.",
                   stop="A full legal key, a proved conflict after one half retry, no offered letters, "
                        "no new candidate, or four extension rounds. A cap with a partial key leaves "
                        "added letters provisional and can continue. Only a full physical key qualifies.",
                   conflict="A global proof has no message attribution. Halve each newly extended "
                            "message independently and retry the joint packet once.",
                   budgets_cpu=dict(initial=BASE_CPU, first_extension=FIRST_CPU, later_extension=LATER_CPU,
                                    half_retry=RETRY_CPU, root_within_call=ROOT_CPU, shared_deck=DECK_CPU),
                   rounds=ROUNDS,
                   gate="A requires at least 2/3 English misses, both Finnish regressions, both "
                        "shuffles proved keyless with zero extensions. A read requires at least "
                        "1007/1027 and every residual and ciphertext certified by legal replay. "
                        "Compare A directly with length-only B.",
                   declared_code=[pin(p) for p in sorted((ROOT / "scripts").glob("sx1825_*.py"))])
    asset = checked(read(OUT / "PINS.json")["reader_assets"]["sound-root.dylib"])
    tiny = tiny_checks(end, asset)
    projections = replay_projection(end)
    check_clock(end)
    checkpoint("STAGE1", status="PASS", rule=pin(OUT / "RULE.json"), toys=tiny, compatibility=projections)
