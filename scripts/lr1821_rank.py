"""Rank one-row W4 refits by letter scores on projected practice suffixes."""

import ctypes
from hashlib import sha256
from itertools import accumulate, chain, permutations
from math import fsum
from random import Random
from statistics import median
from time import process_time

import numpy as np

from ft1578_runtime import ROOT, awake, pin, read, verify, write
from lr1821_run import OUT, PRIOR, TAGS, WORK, MISSES, REGRESSIONS, begin, checked, check_clock, checkpoint
from wr1784_rule import bans, row_legal

ALPHABET = 27
CARDS = 83
GAP_BITS = 8.0
MENU_LIMIT = 128
SHUFFLE_SEED = 18210001
IDENTITY = tuple(range(CARDS))


def vector(values, dtype=np.intc):
    return np.ascontiguousarray(values, dtype=dtype)


class Decoder:
    def __init__(self, packet, library):
        self.packet = packet
        self.call = ctypes.CDLL(str(library)).lr1821_decode
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        octets = np.ctypeslib.ndpointer(np.int8, flags="C_CONTIGUOUS")
        self.call.argtypes = [ints] * 7 + [octets, ints]
        self.call.restype = ctypes.c_int
        assert packet["n"] == CARDS and packet["a"] == ALPHABET
        starts = list(accumulate(map(len, packet["crib"]), initial=0))
        cuts = []
        self.history = []
        for start, line in zip(starts[:-1], packet["crib"], strict=True):
            cut = next((i for i, x in enumerate(line) if x is None), len(line))
            assert cut >= 3 and all(x is None for x in line[cut:])
            cuts.append(start + cut)
            d, e, f = line[cut-3:cut]
            self.history.append((d * ALPHABET + e) * ALPHABET + f)
        self.inputs = (vector(starts), vector(cuts), vector(packet["sites"]),
                       vector([x if x is not None else -1 for x in chain.from_iterable(packet["crib"])]),
                       vector(list(chain.from_iterable(packet["ciphertext"]))))
        self.hidden = sum(right - cut for cut, right in zip(cuts, starts[1:], strict=True))
        self.suffix = np.empty(starts[-1], dtype=np.int8)
        self.corrections = np.empty(len(cuts), dtype=np.intc)
        self.windows = list(zip(cuts, starts[1:], strict=True))

    def decode(self, q, rows):
        if self.call(*self.inputs, q, rows, self.suffix, self.corrections) != 0:
            raise ValueError("Candidate row exceeds width four")
        lines = []
        for cut, end in self.windows:
            line = self.suffix[cut:end]
            stops = np.flatnonzero(line == -1)
            lines.append(tuple(map(int, line[:stops[0]] if len(stops) else line)))
        return tuple(lines), int(self.corrections.sum())


class Quality:
    def __init__(self, decoder, model, tag):
        self.histories = decoder.history
        self.table = model
        self.hidden = decoder.hidden
        self.permutations = []
        for m, (cut, end) in enumerate(decoder.windows):
            orderings = []
            for size in range(end - cut + 1):
                indices = list(range(size))
                Random(f"{SHUFFLE_SEED}/{tag}/{m}/{size}").shuffle(indices)
                orderings.append(indices)
            self.permutations.append(orderings)

    def line_score(self, history, line):
        def edges():
            state = history
            for letter in line:
                index = state * ALPHABET + letter
                yield self.table[index]
                state = index % ALPHABET**3

        return fsum(edges())

    def evaluate(self, suffix, corrections):
        normal, control, lengths = [], [], []
        for line, history, orderings in zip(suffix, self.histories, self.permutations, strict=True):
            lengths.append(len(line))
            normal.append(self.line_score(history, line))
            indices = orderings[len(line)]
            control.append(self.line_score(history, (line[i] for i in indices)))
        seen = sum(lengths)
        gaps = self.hidden - seen
        normal_total, control_total = fsum(normal), fsum(control)
        return dict(language=normal_total - GAP_BITS * gaps,
                    shuffled=control_total - GAP_BITS * gaps, decoded=seen,
                    per_letter_bits=normal_total / seen if seen else None,
                    shuffled_per_letter_bits=control_total / seen if seen else None,
                    decoded_by_message=lengths, prefix_anchor_swaps=corrections)


def support_neighbors(row):
    support = tuple(i for i, x in enumerate(row) if i != x)
    spare = [site for site in IDENTITY if site not in support]
    for order in permutations(support):
        values = list(IDENTITY)
        for site, old in zip(support, order, strict=True):
            values[site] = old
        yield tuple(values)
    for old in support:
        for new in spare:
            values = list(IDENTITY)
            for dest in support:
                values[new if dest == old else dest] = new if row[dest] == old else row[dest]
            yield tuple(values)


def menu(row, alternatives, masks, banned_sites, forbidden):
    for option in sorted({*alternatives, *support_neighbors(row)} - {row}):
        if all(masks[i] & (1 << old) for i, old in enumerate(option)) and all(
                option[site] != forbidden for site in banned_sites):
            yield option


def models():
    return {lang: np.fromfile(checked(spec["table"]), dtype="<f8").tolist()
            for lang, spec in read(OUT / "MODELS.json")["models"].items()}


def reference_decode(packet, q, rows):
    """Independent pull-form replay, including the prefix projection."""
    suffixes, corrections = [], 0
    readers = {site: x for x, site in enumerate(packet["sites"])}
    for crib, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        deck = q.copy()
        suffix = []
        for letter, glyph in zip(crib, glyphs, strict=True):
            if letter is None:
                letter = readers.get(deck.index(glyph))
                if letter is None:
                    break
                suffix.append(letter)
            else:
                current, site = deck.index(glyph), packet["sites"][letter]
                if current != site:
                    deck[site], deck[current] = deck[current], deck[site]
                    corrections += 1
            deck = [deck[(old + 1) % len(deck)] for old in rows[letter]]
        suffixes.append(tuple(suffix))
    return tuple(suffixes), corrections


def make_known_controls(end, library):
    tables = models()
    inputs = read(PRIOR / "INPUTS.json")["cases"]
    controls = {}
    for tag in TAGS:
        check_clock(end)
        item = inputs[tag]
        packet, answer = [read(checked(item[k])) for k in ("packet", "answer")]
        decoder = Decoder(packet, library)
        quality = Quality(decoder, tables[tag[:2]], tag)
        q, moves = vector(answer["q"]), vector(answer["T"])
        expected = tuple(tuple(line[cut-start:]) for line, (cut, _), start
                         in zip(answer["plaintext"], decoder.windows, decoder.inputs[0][:-1], strict=True))
        actual, corrections = decoder.decode(q, moves)
        assert actual == expected and not corrections
        assert (actual, corrections) == reference_decode(packet, answer["q"], answer["T"])
        true_quality = quality.evaluate(actual, corrections)
        trials = []
        if tag in REGRESSIONS:
            guess = read(checked(item["guess"]))["T"]
            known_bans = bans(packet["crib"], packet["ciphertext"], ALPHABET)
            for row in range(1, ALPHABET):
                # Try both the identity intervention and the archived alternative, if different.
                options = {"identity": IDENTITY} if tuple(answer["T"][row]) != IDENTITY else {}
                if guess[row] != answer["T"][row] and tuple(guess[row]) != IDENTITY:
                    options["archived"] = tuple(guess[row])
                for label, option in options.items():
                    assert row_legal(option, row, packet["sites"], CARDS, known_bans[row])
                    assert list(option) != answer["T"][row]
                    moves[row] = option
                    actual, corrections = decoder.decode(q, moves)
                    reference_rows = answer["T"].copy()
                    reference_rows[row] = option
                    assert (actual, corrections) == reference_decode(packet, answer["q"], reference_rows)
                    found = quality.evaluate(actual, corrections)
                    trials.append(dict(row=row, corruption=label, same_suffix=actual == expected,
                                       gain_bits=true_quality["language"] - found["language"],
                                       decoded=found["decoded"],
                                       candidate_per_letter_bits=found["per_letter_bits"]))
                moves[row] = answer["T"][row]
        controls[tag] = dict(known_suffix=decoder.hidden, exact=True, messages=9,
                             known_scores=true_quality, single_row_trials=trials)
    distinct = [x for tag in REGRESSIONS for x in controls[tag]["single_row_trials"] if not x["same_suffix"]]
    tied = [x for tag in REGRESSIONS for x in controls[tag]["single_row_trials"] if x["same_suffix"]]
    assert all(x["gain_bits"] == 0 for x in tied)
    all_won = all(x["gain_bits"] > 0 for x in distinct)
    checkpoint("STAGE0", status="PASS" if all_won else "CONTROL_MISS", known_controls=controls,
               distinct_corruptions=len(distinct), indistinguishable_corruptions=len(tied),
               strict_wins=sum(x["gain_bits"] > 0 for x in distinct),
               decoder=pin(library), ledger_verdict="NEW_COMPARISON",
               replay_messages=45, replay_letters=5135, frozen_code_files=119, reader_assets=18)
    assert all_won, "Known suffix failed the one-row score check"


def prepare_candidates(packet, specs):
    alternatives = [set() for _ in range(ALPHABET)]
    known_bans = bans(packet["crib"], packet["ciphertext"], ALPHABET)
    for spec in specs:
        start = read(checked(spec))
        for x, options in enumerate(start["rankings"]):
            selected = [start["T"][x], *options[:MENU_LIMIT]]
            for row in selected:
                if row_legal(row, x, packet["sites"], CARDS, known_bans[x]):
                    alternatives[x].add(tuple(row))
    return alternatives, known_bans


def score_case(tag, item, specs, library, table, end):
    # Only packet, root, proposal and pre-evaluator menus are read here.
    started = process_time()
    packet, root, base = [read(checked(item[k])) for k in ("packet", "root", "guess")]
    decoder = Decoder(packet, library)
    quality = Quality(decoder, table, tag)
    q, moves = vector(base["q"]), vector(base["T"])
    baseline = quality.evaluate(*decoder.decode(q, moves))
    alternatives, known_bans = prepare_candidates(packet, specs)
    evidence = {}
    for row in item["common"]:
        check_clock(end)
        best = {name: baseline for name in ("language", "shuffled", "decoded")}
        winners = dict.fromkeys(best)
        count = 0
        lo = row * CARDS
        for option in menu(tuple(base["T"][row]), alternatives[row],
                           root["root_domains"][lo:lo+CARDS],
                           [packet["sites"][x] for x in known_bans[row]],
                           (packet["sites"][row] - 1) % CARDS):
            if count % 128 == 0:
                check_clock(end)
            moves[row] = option
            trial = quality.evaluate(*decoder.decode(q, moves))
            count += 1
            for objective, prior in best.items():
                if trial[objective] > prior[objective]:
                    best[objective] = trial
                    winners[objective] = sha256(bytes(option)).hexdigest()
        moves[row] = base["T"][row]
        evidence[row] = dict(menu_candidates=count, winners=winners, maxima=best)
    for objective in ("language", "shuffled", "decoded"):
        scores = {row: cell["maxima"][objective][objective] - baseline[objective]
                  for row, cell in evidence.items()}
        for ordinal, row in enumerate(sorted(scores, key=lambda x: (-scores[x], x)), 1):
            score = scores[row]
            midrank = 1 + sum(v > score for v in scores.values()) + (
                sum(v == score for v in scores.values()) - 1) / 2
            evidence[row][objective] = dict(gain=score, rank=midrank, ordinal_rank=ordinal)
    return dict(baseline=baseline, rows=evidence, hidden=decoder.hidden,
                score_cpu_seconds=round(process_time() - started, 6))


def rank_panel(end):
    tables = models()
    library = checked(read(OUT / "STAGE0.json")["decoder"])
    inputs = read(PRIOR / "INPUTS.json")["cases"]
    proposals = read(OUT / "PINS.json")["archived_proposals"]
    provisional = {}
    for tag in TAGS:
        start = awake()
        path = OUT / f"RANK_{tag}.json"
        write(path, score_case(tag, inputs[tag], proposals[tag], library, tables[tag[:2]], end) |
              {"score_awake_seconds": round(awake() - start, 6)})
        provisional[tag] = pin(path)
    checkpoint("RANK_SEAL", status="SEALED_BEFORE_RANK_GRADING", scores=provisional)


def grade_panel():
    frozen = read(OUT / "RANK_SEAL.json")
    assert frozen["status"] == "SEALED_BEFORE_RANK_GRADING"
    previous = read(PRIOR / "STAGE2.json")["cases"]
    inputs = read(PRIOR / "INPUTS.json")["cases"]
    results = {}
    for tag in TAGS:
        result = read(checked(frozen["scores"][tag]))
        item = inputs[tag]
        guess, answer = [read(checked(item[k])) for k in ("guess", "answer")]
        wrong = [x for x in item["common"] if guess["T"][x] != answer["T"][x]]
        old_ranks = {r["row"]: r["rank"] for r in previous[tag]["wrong_row_ranks"]}
        assert set(wrong) == set(old_ranks)
        order = {}
        for row in wrong:
            rankings = result["rows"][str(row)]
            order[row] = {name: rankings[name]["rank"] for name in ("language", "shuffled", "decoded")}
            order[row]["conflict"] = old_ranks[row]
        medians = {name: median(cell[name] for cell in order.values()) if order else None
                   for name in ("language", "shuffled", "decoded", "conflict")}
        results[tag] = dict(wrong_rows=order, medians=medians, common_rows=len(item["common"]),
                            hidden=result["hidden"], baseline_decoded=result["baseline"]["decoded"],
                            candidates=sum(x["menu_candidates"] for x in result["rows"].values()),
                            score_cpu_seconds=result["score_cpu_seconds"],
                            score_awake_seconds=result["score_awake_seconds"])
    language = sum(results[tag]["medians"]["language"] <= 4 and
                   results[tag]["medians"]["language"] < results[tag]["medians"]["conflict"]
                   for tag in MISSES)
    shuffled = sum(results[tag]["medians"]["shuffled"] <= 4 and
                   results[tag]["medians"]["shuffled"] < results[tag]["medians"]["conflict"]
                   for tag in MISSES)
    passed = language >= 2 and shuffled < 2
    checkpoint("STAGE1", status="PASS" if passed else "FAIL", positive_english=language,
               shuffled_english=shuffled, cases=results)
    if not passed:
        checkpoint("STAGE2", status="GATED", reason="Stage 1 failed the archived rank power gate",
                   reader_runs=0, reader_cpu_seconds=0)
        checkpoint("STAGE3", status="GATED", reason="Stage 2 stayed closed", decks_drawn=0)


def stage1():
    end = begin(1)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("PILOT_RULE", status="FROZEN_BEFORE_RANKING",
               code=[pin(path) for path in sorted((ROOT / "scripts").glob("lr1821_*"))],
               score="Max over baseline and legal one-row refits of conditional order-4 log2 total, "
                     "minus 8 bits per missing hidden letter, minus the baseline objective.",
               prefix="Consume crib using baseline reset. Swap observed glyph onto supplied reader "
                      "for each conflicting prefix read. Freeze this projected state at the cut.",
               suffix="Advance exactly with the candidate rows until first off-reader glyph per message.",
               alternatives="Top 128 plus selected row per archived start and single-site support "
                            "relabelings and within-support permutations. Filter with W4 rules and root masks.",
               null="Shuffle the emitted suffix letters inside each message, preserving counts and length. "
                    "Preserve supplied left context. Maximize independently over the same menu.",
               shuffle_seed=SHUFFLE_SEED, gap_bits=GAP_BITS, max_archived_menu=MENU_LIMIT,
               ties="Midrank for equal scores.",
               gate="Median wrong-row rank at most 4 and better than 1819 in >=2/3 English cases. "
                    "The shuffled-letter control must do so in fewer than two.")
    rank_panel(end)
    check_clock(end)
    grade_panel()
