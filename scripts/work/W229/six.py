"""Fresh six-body confirmation with exhaustive early-matched single swaps."""
from collections import Counter
import hashlib
from itertools import combinations
import math
import subprocess
from time import perf_counter

import experiment as e
from neighborhood import certificate, shape, ScoreAudit, SCOPE
from replay import direct_encode, joint_counts
from stress import draw_fresh, euler_three


STAGE = "six"
CUTOFF = 17.330370873864467
KINDS = ("natural", "rebased", "euler2", "euler3")


def reserved_windows(language):
    for older in ("development", "qualification"):
        for _, _, offsets in e.coordinates(language, older):
            yield from offsets
    for older in ("stress_development", "stress_test"):
        for _, _, offsets in draw_fresh(language, older):
            yield from offsets


def move_chart(chart, cycles):
    changed = list(chart)
    for cycle in cycles:
        for glyph, target in zip(cycle, cycle[1:] + cycle[:1]):
            changed[glyph] = chart[target]
    return e.canonical(changed)


def menu(chart, ciphertext, random_charts, rng):
    forbidden = {glyph for body in ciphertext[:3] for glyph in body[:8]}
    allowed = sorted(set(range(e.MOD)) - forbidden)
    ordered = [(chart, "true", ())]
    ordered.extend((candidate, "random", ()) for candidate in random_charts)
    for pair in combinations(allowed, 2):
        cycles = (pair,)
        ordered.append((move_chart(chart, cycles), "swap", cycles))
    distinct = {candidate for candidate, _, _ in ordered}
    assert len(distinct) == len(ordered)
    rng.shuffle(ordered)
    base_length = len(ordered)
    extra = []
    for kind, width in (("cycle3", 3), ("two_swaps", 4)):
        accepted = 0
        for _ in range(4096):
            labels = tuple(rng.sample(allowed, width))
            cycles = (labels,) if width == 3 else (labels[:2], labels[2:])
            candidate = move_chart(chart, cycles)
            if candidate not in distinct:
                distinct.add(candidate)
                extra.append((candidate, kind, cycles))
                accepted += 1
                if accepted == 32:
                    break
        assert accepted == 32
    rng.shuffle(extra)
    ordered.extend(extra)
    assert len(ordered) == base_length + 64
    return ordered, base_length


def assemble(language, runes):
    draw = e.WindowDraws(runes[25:], reserved_windows(language))
    source_rng = e.stream(language, STAGE, "source")
    cases, answers = {}, {}
    for index in range(24):
        drawn = [draw.draw(length, source_rng) for length in e.LENGTHS]
        original = [tuple(e.RANKS[character] for character in body) for body, _ in drawn]
        offsets = [offset for _, offset in drawn]
        keys = e.stream(language, STAGE, index, "key")
        drift = keys.choice(e.DRIFTS)
        bases = [keys.randrange(e.MOD) for _ in e.LENGTHS]
        chart = e.canonical(keys.sample(range(e.MOD), e.MOD))
        rng = e.stream(language, STAGE, index, "rebases")
        rebases = [rng.randrange(e.MOD) for _ in e.LENGTHS]
        sources = {
            "natural": original,
            "rebased": original,
            "euler2": e.draw_null(original, e.stream(language, STAGE, index, "euler2")),
            "euler3": euler_three(original, e.stream(language, STAGE, index, "euler3")),
        }
        original_encoded = e.encode(original, chart, bases, drift)
        template, _ = e.menu(chart, original_encoded, e.stream(language, STAGE, index, "natural-template"))
        shared_randoms = [candidate for candidate, tag, _ in template if tag == "random"]
        for kind in KINDS:
            current_bases = rebases if kind == "rebased" else bases
            ciphertext = e.encode(sources[kind], chart, current_bases, drift)
            if kind in ("natural", "rebased"):
                random_charts = shared_randoms
            else:
                initial, _ = e.menu(chart, ciphertext, e.stream(language, STAGE, index, kind, "template"))
                random_charts = [candidate for candidate, tag, _ in initial if tag == "random"]
            scored, base_length = menu(chart, ciphertext, random_charts, e.stream(language, STAGE, index, kind, "expanded"))
            name = e.opaque_id(language, STAGE, index, kind)
            cases[name] = dict(language=language, bodies=ciphertext, charts=[candidate for candidate, _, _ in scored])
            answers[name] = dict(
                index=index, kind=kind, original=original, source=sources[kind], chart=chart, drift=drift,
                bases=current_bases, offsets=offsets, menu=base_length,
                types=[tag for _, tag, _ in scored], cycles=[cycles for _, _, cycles in scored],
            )
    return cases, answers


def protocol_hash():
    section = e.NOTE.read_text().split("### Follow-up 4", 1)[1]
    return hashlib.sha256(section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip().encode()).hexdigest()


def score():
    start = perf_counter()
    evidence = e.load(e.RESULTS / "neighborhood.json")
    assert evidence["cutoffs"]["6"] == CUTOFF
    e.verify_freeze()
    seal = {}
    for language in e.BOOKS:
        runes, _ = e.book_runes(language)
        public, answers = assemble(language, runes)
        ids = sorted(public)
        in_path = e.BULK / f"six_{language}.in"
        out_path = e.BULK / f"six_{language}.scores"
        e.write_native_input(in_path, e.training_path(language), public, ids, SCOPE)
        input_hash = e.digest(in_path)
        answer_hash = hashlib.sha256(e.json_bytes(answers)).hexdigest()
        e.save(e.RESULTS / f"six_{language}_release.json", dict(
            utc=e.utc(), input_sha256=input_hash, answers_sha256=answer_hash,
            protocol_sha256=protocol_hash(), samples=len(ids), cutoff=CUTOFF,
            source_sha256=e.digest(e.CODE / "six.py"),
        ))
        began = perf_counter()
        with in_path.open("rb") as input_file, out_path.open("xb") as output_file:
            subprocess.run([str(e.BULK / "neighborhood")], stdin=input_file, stdout=output_file,
                           check=True, timeout=600)
        seal[language] = dict(
            input=input_hash, answers=answer_hash, scores=e.digest(out_path), ids=ids,
            cases=len(ids), hypotheses=sum(3 * len(case["charts"]) for case in public.values()),
            time_seconds=perf_counter() - began,
        )
    e.save(e.RESULTS / "six_seal.json", dict(utc=e.utc(), elapsed=perf_counter() - start, seal=seal,
                                            binary_sha256=e.digest(e.BULK / "neighborhood")))


def replay_offsets(occupied, offsets, words, expected):
    for (rune, start, width), original in zip(offsets, expected):
        places = set(range(start, start + width))
        assert not places & occupied[rune]
        occupied[rune].update(places)
        assert tuple(e.RANKS[c] for c in words[rune][start:start + width]) == original


def grades(values, truth_index):
    order, gap, tied = e.rank(values)
    exact = order[0] == truth_index and tied == 1
    call = tied == 1 and gap + e.TOLERANCE >= CUTOFF
    return order, dict(exact=exact, call=call, retained=call and exact, tied=tied, gap=gap,
                       truth_rank=1 + sum(value > values[truth_index] + e.TOLERANCE for value in values))


def grade():
    begin = perf_counter()
    seal = e.load(e.RESULTS / "six_seal.json")
    maximum_error = max_rebase_change = 0.0
    audited = 0
    summary = {}
    cases = {}
    for language in e.BOOKS:
        runes, _ = e.book_runes(language)
        public, answers = assemble(language, runes)
        p = seal["seal"][language]
        assert hashlib.sha256(e.json_bytes(answers)).hexdigest() == p["answers"]
        in_path = e.BULK / f"six_{language}.in"
        assert e.digest(in_path) == p["input"]
        score_path = e.BULK / f"six_{language}.scores"
        assert e.digest(score_path) == p["scores"]
        occupied = [set() for _ in runes[25:]]
        for rune, start, width in reserved_windows(language):
            old = set(range(start, start + width))
            assert not old & occupied[rune]
            occupied[rune].update(old)
        checked_offsets = {}
        model = ScoreAudit(language)
        pieces = {}
        with score_path.open() as results:
            for name in p["ids"]:
                packet = public[name]
                truth = answers[name]
                kind, index = truth["kind"], truth["index"]
                chart_count = len(packet["charts"])
                values = [float(results.readline().split()[1]) for _ in range(3 * chart_count)]
                assert all(map(math.isfinite, values))
                if index not in checked_offsets:
                    replay_offsets(occupied, truth["offsets"], runes[25:], truth["original"])
                    checked_offsets[index] = truth["offsets"]
                assert checked_offsets[index] == truth["offsets"]
                differences = []
                for i, body in enumerate(packet["bodies"]):
                    original, source = truth["original"][i], truth["source"][i]
                    assert e.LENGTHS[i] == len(body) == len(original) == len(source)
                    assert direct_encode(source, truth["chart"], truth["drift"], truth["bases"][i]) == body
                    if kind.startswith("euler"):
                        width = int(kind[-1])
                        assert joint_counts([original], width) == joint_counts([source], width)
                        assert source[:width-1] == original[:width-1] and source[1-width:] == original[1-width:]
                    else:
                        assert source == original
                    differences.append(sum(a != b for a, b in zip(original, source)))
                assert bool(sum(differences)) == kind.startswith("euler")
                heads = {glyph for body in packet["bodies"][:3] for glyph in body[:8]}
                widths = Counter(truth["types"])
                assert widths == {"true": 1, "random": 31, "cycle3": 32, "two_swaps": 32,
                                  "swap": math.comb(e.MOD - len(heads), 2)}
                gauge_preserving = set()
                for candidate, tag, moves in zip(packet["charts"], truth["types"], truth["cycles"]):
                    assert len(set(candidate)) == e.MOD and candidate[0] == 0
                    if tag not in ("true", "random"):
                        assert not (heads & {glyph for move in moves for glyph in move})
                        expected = list(truth["chart"])
                        for move in moves:
                            for i, glyph in enumerate(move):
                                expected[glyph] = truth["chart"][move[(i+1) % len(move)]]
                        assert len({(a - b) % e.MOD for a, b in zip(candidate, expected)}) == 1
                    gauge_preserving.add(candidate)
                assert len(gauge_preserving) == chart_count
                compact = values[:3 * truth["menu"]]
                correct_chart = packet["charts"].index(truth["chart"])
                true_index = 3 * correct_chart + e.DRIFTS.index(truth["drift"])
                both = {}
                sample = set(e.stream(name, "six-replay").sample(range(len(values)), 32))
                sample.update(range(3 * correct_chart, 3 * correct_chart + 3))
                for label, panel in (("swaps", compact), ("wider", values)):
                    order, part = grades(panel, true_index)
                    sample.update(order[:part["tied"]+1])
                    sample.add(next(i for i in order if i != true_index))
                    part["winning_type"] = truth["types"][order[0] // 3]
                    part["runner_up_type"] = truth["types"][order[1] // 3]
                    both[label] = part
                heldout = [packet["bodies"][body] for body in SCOPE]
                observed, connected, repeat = certificate(heldout)
                assert connected and repeat is not None
                on_gauge = min(observed)
                equivalent = []
                for i, ranking_chart in enumerate(packet["charts"]):
                    drift_free = (ranking_chart[on_gauge] - truth["chart"][on_gauge]) % e.MOD
                    if all((ranking_chart[glyph] - truth["chart"][glyph]) % e.MOD == drift_free for glyph in observed):
                        alias = 3 * i + e.DRIFTS.index(truth["drift"])
                        equivalent.append(alias)
                        sample.add(alias)
                        assert abs(values[alias] - values[true_index]) <= e.TOLERANCE
                for cell in sample:
                    chart = packet["charts"][cell // 3]
                    drift = e.DRIFTS[cell % 3]
                    reconstructed = model.packet(shape(heldout, chart, drift))
                    maximum_error = max(maximum_error, abs(reconstructed - values[cell]))
                    audited += 1
                pieces[kind, index] = dict(
                    id=name, hypotheses=len(values), eligible=widths["swap"], scores=both,
                    missing=e.MOD-len(observed), observable_aliases=len(equivalent)-1, changes=sum(differences),
                    true_scores=values[3*correct_chart:3*correct_chart+3], replayed=len(sample))
            assert results.readline() == ""
        for index in range(24):
            before = pieces["natural", index]["true_scores"]
            after = pieces["rebased", index]["true_scores"]
            max_rebase_change = max(max_rebase_change, *(abs(a-b) for a, b in zip(before, after)))
        cases[language] = {f"{kind}_{index:02}": row for (kind, index), row in pieces.items()}
        summary[language] = {}
        for menu_name in ("swaps", "wider"):
            result = {}
            for kind in KINDS:
                rows = [pieces[kind, index]["scores"][menu_name] for index in range(24)]
                result[kind] = dict(exact=sum(row["exact"] for row in rows), calls=sum(row["call"] for row in rows),
                                    retained=sum(row["retained"] for row in rows))
            result["paired"] = sum(all(pieces[kind, index]["scores"][menu_name]["retained"] for kind in ("natural", "rebased"))
                                   for index in range(24))
            summary[language][menu_name] = result
    assert max(maximum_error, max_rebase_change) <= e.TOLERANCE
    e.save(e.RESULTS / "six.json", dict(utc=e.utc(), elapsed=perf_counter()-begin, cases=cases, cutoff=CUTOFF,
                                        maximum_error=maximum_error, maximum_rebase_change=max_rebase_change,
                                        replayed=audited, summary=summary))
    print(summary)


if __name__ == "__main__":
    import sys

    {"score": score, "grade": grade}[sys.argv[1]]()
