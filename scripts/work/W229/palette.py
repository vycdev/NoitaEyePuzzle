"""Audit support feasibility, then rank explicitly support-matched alternatives."""
import argparse
from collections import Counter
import hashlib
import math
from statistics import median
import subprocess
from time import perf_counter

import experiment as e
from neighborhood import SCOPE
from replay import Replayer, direct_encode, parse_runes
from six import STAGE as SIX, assemble as six_assemble, reserved_windows as before_six


CONTROL = "palette_matched"
PALETTE = range(30)
DRAWS = 4096


def literal_bases(body, chart, drift):
    unshifted = [(chart[glyph] - drift * pos) % e.MOD for pos, glyph in enumerate(body)]
    return [shift for shift in range(e.MOD) if all((value + shift) % e.MOD in PALETTE for value in unshifted)]


def audit():
    began = perf_counter()
    six_seal = e.load(e.RESULTS / "six_seal.json")
    six_report = e.load(e.RESULTS / "six.json")
    rows = {}
    totals = {}
    verified = 0
    inputs = {}
    for language in e.BOOKS:
        input_path = e.BULK / f"six_{language}.in"
        assert e.digest(input_path) == six_seal["seal"][language]["input"]
        output_path = e.BULK / f"palette_{language}.out"
        with input_path.open("rb") as native_input, output_path.open("xb") as output:
            subprocess.run([str(e.BULK / "palette")], stdin=native_input, stdout=output, check=True, timeout=600)
        inputs[language] = dict(input=e.digest(input_path), results=e.digest(output_path))
        book, _ = e.book_runes(language)
        public, answers = six_assemble(language, book)
        results = {}
        by_kind = {}
        native_scores_path = e.BULK / f"six_{language}.scores"
        assert e.digest(native_scores_path) == six_seal["seal"][language]["scores"]
        with output_path.open() as flags, native_scores_path.open() as native_scores:
            for name in six_seal["seal"][language]["ids"]:
                case = public[name]
                expected = answers[name]
                kind, index = expected["kind"], expected["index"]
                body_set = [case["bodies"][body] for body in SCOPE]
                pattern = flags.readline().strip()
                assert len(pattern) == 3 * len(case["charts"]) and set(pattern) <= {"0", "1", "3"}
                truth = 3 * case["charts"].index(expected["chart"]) + e.DRIFTS.index(expected["drift"])
                assert pattern[truth] == "3"
                early_scores, long_scores = zip(*(tuple(map(float, native_scores.readline().split())) for _ in pattern))
                survivors = {pos for pos, mode in enumerate(pattern) if mode != "0"}
                sample = set(e.stream(name, "palette-replay").sample(range(len(pattern)), 16))
                sample |= survivors | {truth}
                for scores in (early_scores, long_scores):
                    highest = max(scores)
                    sample.update(pos for pos, value in enumerate(scores) if highest - value <= e.TOLERANCE)
                for pos in sample:
                    chart = case["charts"][pos // 3]
                    drift = e.DRIFTS[pos % 3]
                    allowed = [bool(literal_bases(body, chart, drift)) for body in body_set]
                    direct = "3" if all(allowed) else "1" if all(allowed[3:]) else "0"
                    assert pattern[pos] == direct
                    verified += 1
                three = Counter(expected["types"][pos // 3] for pos in survivors)
                six = Counter(expected["types"][pos // 3] for pos in survivors if pattern[pos] == "3")
                short_order = e.rank(early_scores)[0]
                long_order = e.rank(long_scores)[0]
                name_in_report = f"{kind}_{index:02}"
                assert case["charts"][truth // 3] == expected["chart"]
                assert name_in_report in six_report["cases"][language]
                results[name_in_report] = dict(
                    id=name, three=dict(three), six=dict(six),
                    top_passes=[pattern[short_order[0]] != "0", pattern[long_order[0]] == "3"],
                )
            assert flags.readline() == "" and native_scores.readline() == ""
        for kind in ("natural", "rebased", "euler2", "euler3"):
            subset = [record for label, record in results.items() if label.startswith(kind)]
            assert len(subset) == 24
            by_kind[kind] = {}
            for column, width in enumerate(("three", "six")):
                combined = Counter()
                for record in subset:
                    combined.update(record[width])
                by_kind[kind][width] = dict(
                    only_truth=sum(sum(record[width].values()) == 1 for record in subset),
                    survivors=dict(combined), score_winners_feasible=sum(record["top_passes"][column] for record in subset),
                )
        rows[language] = results
        totals[language] = by_kind
    e.save(e.RESULTS / "palette_audit.json", dict(
        utc=e.utc(), elapsed=perf_counter()-began, cases=rows, summary=totals, replayed=verified, inputs=inputs,
        binary_sha256=e.digest(e.BULK / "palette"), script_sha256=e.digest(e.CODE / "palette.py"),
    ))


def all_reserved(language, runes):
    old = list(before_six(language))
    yield from old
    earlier = e.WindowDraws(runes[25:], old)
    rng = e.stream(language, SIX, "source")
    for _ in range(24):
        for width in e.LENGTHS:
            _, offset = earlier.draw(width, rng)
            yield offset


def draw_compatible(runes, occupied, width, rng, low, high, base, drift, head):
    sizes = [len(text) - width + 1 for text in runes]
    total = sum(sizes)
    for proposal in range(1, DRAWS + 1):
        pool_index = rng.randrange(total)
        for rune, size in enumerate(sizes):
            if pool_index < size:
                break
            pool_index -= size
        start = pool_index
        end = start + width
        if any(start < prior_end and end > prior_start for prior_start, prior_end in occupied[rune]):
            continue
        source = runes[rune][start:end]
        alternate = list(source)
        alterations = 0
        for pos, plaintext in enumerate(source):
            q = (plaintext + base + drift * pos) % e.MOD
            if q != low and q != high:
                continue
            if head and pos < 8:
                break
            swap_to = high if q == low else low
            replacement = (plaintext + swap_to - q) % e.MOD
            if replacement not in PALETTE:
                break
            alternate[pos] = replacement
            alterations += 1
        else:
            if head or alterations > 0:
                occupied[rune].append((start, end))
                return (rune, start, width), source, tuple(alternate), proposal
    raise RuntimeError(f"No compatible source window in {DRAWS} proposals")


def construct():
    public, evaluator = {}, {}
    for language in e.BOOKS:
        book, _ = e.book_runes(language)
        heldout = [tuple(e.RANKS[character] for character in rune) for rune in book[25:]]
        occupied = [[] for _ in heldout]
        for rune, start, width in all_reserved(language, book):
            occupied[rune].append((start, start + width))
        rng = e.stream(language, CONTROL, "source")
        for index in range(24):
            keys = e.stream(language, CONTROL, index, "key")
            drift = keys.choice(e.DRIFTS)
            bases = [keys.randrange(e.MOD) for _ in e.LENGTHS]
            chart = e.canonical(keys.sample(range(e.MOD), e.MOD))
            delta = index % 2 + 1
            low = keys.randrange(1, e.MOD - delta)
            high = low + delta
            label_pair = tuple(sorted((chart.index(low), chart.index(high))))
            neighbor = e.swap_chart(chart, *label_pair)
            draws = [draw_compatible(heldout, occupied, width, rng, low, high, base, drift, body < 3)
                     for body, (width, base) in enumerate(zip(e.LENGTHS, bases))]
            offsets, original, alternate, proposals = zip(*draws)
            ciphertext = e.encode(original, chart, bases, drift)
            rows, eligible = e.menu(chart, ciphertext, e.stream(language, CONTROL, index, "menu"))
            if not any(candidate == neighbor for candidate, _, _ in rows):
                slot = max(i for i, (_, tag, _) in enumerate(rows) if tag == "swap")
                rows[slot] = (neighbor, "swap", label_pair)
            name = e.opaque_id(language, CONTROL, index, "natural")
            public[name] = dict(language=language, charts=[candidate for candidate, _, _ in rows], bodies=ciphertext)
            evaluator[name] = dict(
                index=index, language=language, chart=chart, other_chart=neighbor, label_pair=label_pair,
                eligible=eligible, source=original, alternate=alternate, bases=bases, drift=drift, delta=delta,
                offsets=offsets, proposals=proposals,
                types=[tag for _, tag, _ in rows], swaps=[swap for _, _, swap in rows],
            )
    return public, evaluator


def prepare():
    public, truth = construct()
    in_path, _, _ = e.filenames(CONTROL)
    e.save(e.RESULTS / f"{CONTROL}_release.json", dict(
        utc=e.utc(), input_sha256=e.save(in_path, public),
        answers_sha256=hashlib.sha256(e.json_bytes(truth)).hexdigest(),
        source_sha256=e.digest(e.CODE / "palette.py"), packets=len(public),
    ))


def score():
    in_path, score_path, seal_path = e.filenames(CONTROL)
    release = e.load(e.RESULTS / f"{CONTROL}_release.json")
    assert release["input_sha256"] == e.digest(in_path)
    public = e.load(in_path)
    all_scores, timings = e.run_scorer(CONTROL, public, SCOPE)
    e.save(seal_path, dict(
        utc=e.utc(), input_sha256=e.digest(in_path), scores_sha256=e.save(score_path, all_scores),
        selection=SCOPE, arms=e.ARMS, hypotheses=sum(len(case["scores"]) for case in all_scores.values()),
        timings_seconds=timings,
    ))


def grade():
    begin = perf_counter()
    from replay import verify_menu

    public, all_scores, _ = e.checked_scores(CONTROL)
    regenerated, answer = construct()
    assert e.json_bytes(regenerated) == e.json_bytes(public)
    release = e.load(e.RESULTS / f"{CONTROL}_release.json")
    assert hashlib.sha256(e.json_bytes(answer)).hexdigest() == release["answers_sha256"]
    summary = {}
    rows = {}
    maximum_error = 0
    cells = 0
    for language in e.BOOKS:
        runes = parse_runes(language)
        model = Replayer(runes[:25])
        book, _ = e.book_runes(language)
        occupied = [set() for _ in runes]
        for rune, start, width in all_reserved(language, book):
            prior = set(range(start, start + width))
            assert not (prior & occupied[25 + rune])
            occupied[25 + rune].update(prior)
        edition = []
        for name, packet in public.items():
            if packet["language"] != language:
                continue
            truth = answer[name]
            verify_menu(packet, dict(truth, chart=list(truth["chart"])))
            drift, chart, neighbor = truth["drift"], truth["chart"], truth["other_chart"]
            differences = []
            for ciphertext, (rune, offset, width), source, alternative, base in zip(
                packet["bodies"], truth["offsets"], truth["source"], truth["alternate"], truth["bases"]
            ):
                interval = set(range(offset, offset + width))
                assert not (interval & occupied[25 + rune])
                occupied[25 + rune].update(interval)
                assert source == runes[rune + 25][offset:offset + width]
                assert all(rank in PALETTE for rank in alternative)
                assert direct_encode(source, chart, drift, base) == ciphertext
                assert direct_encode(alternative, neighbor, drift, base) == ciphertext
                differences.append(sum(a != b for a, b in zip(source, alternative)))
            assert all(differences[i] > 0 for i in SCOPE)
            indices = [packet["charts"].index(list(candidate)) for candidate in (chart, neighbor)]
            generating, legal = (index * 3 + e.DRIFTS.index(drift) for index in indices)
            heldouts = [packet["bodies"][body] for body in SCOPE]
            values = all_scores[name]["scores"]
            arms = {}
            chosen = {generating, legal, *e.stream(name, "palette-match-replay").sample(range(len(values)), 32)}
            for method, samples in zip(e.ARMS, zip(*values)):
                order, _, tied = e.rank(samples)
                chosen.update(order[:tied+1])
                margin = samples[generating] - samples[legal]
                arms[method] = dict(
                    pair_correct=margin > e.TOLERANCE, pair_tied=abs(margin) <= e.TOLERANCE,
                    unique_full=order[0] == generating and tied == 1,
                    pair_margin=margin,
                    stronger_full=sum(value > samples[generating] + e.TOLERANCE for value in samples),
                )
            for position in chosen:
                candidate = packet["charts"][position // 3]
                step = e.DRIFTS[position % 3]
                recomputed = tuple(map(math.fsum, zip(*(model.body(body, candidate, step) for body in heldouts))))
                maximum_error = max(maximum_error, *(abs(a-b) for a, b in zip(recomputed, values[position])))
                cells += len(e.ARMS)
            result = dict(index=truth["index"], delta=truth["delta"], differences=differences,
                          maximum_proposals=max(truth["proposals"]), arms=arms)
            edition.append(result)
            rows[name] = dict(result, language=language)
        summary[language] = {}
        for arm in e.ARMS:
            compared = [row["arms"][arm] for row in edition]
            summary[language][arm] = dict(
                pair_correct=sum(result["pair_correct"] for result in compared),
                pair_tied=sum(result["pair_tied"] for result in compared),
                full_correct=sum(result["unique_full"] for result in compared),
                median_margin=median(result["pair_margin"] for result in compared),
                worst_margin=min(result["pair_margin"] for result in compared),
            )
    assert maximum_error <= e.TOLERANCE
    e.save(e.RESULTS / "palette_matched.json", dict(
        utc=e.utc(), duration=perf_counter()-begin, cases=rows, summary=summary,
        replayed=cells, maximum_error=maximum_error,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("audit", "prepare", "score", "grade"))
    globals()[parser.parse_args().command]()


if __name__ == "__main__":
    main()
