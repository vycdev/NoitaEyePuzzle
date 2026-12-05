"""Opening-matched natural-source repeat calibration for the full literal menu."""

import random
import time

from scripts.work.W337.doubles import BOOKS, load_book, make_sources, opening_shape, source_shuffle
from scripts.work.W360 import model, oracle, trial

SEED = model.SEED * 100 + 5
N = 999
CUT = 27  # Canonical cell ordinal, with 66 at zero.
FIRST_PAYLOAD_EDGE = CUT - 1
RANK = {c: i for i, c in enumerate(model.ALPHABET)}


class Encoder:
    def __init__(self, row_ids, setting):
        self.layouts = [tuple(model.blocks(ids, setting)) for ids in row_ids]
        self.parallel = setting.law == "parallel"
        self.within = []
        for ids, layout in zip(row_ids, self.layouts):
            following = {i for indices, _ in layout for i in indices[:-1]}
            self.within.append(tuple(i in following for i in range(FIRST_PAYLOAD_EDGE, len(ids) - 1)))

    def encode(self, plain, layout):
        z = []
        if self.parallel:
            for indices, coeffs in layout:
                i = indices[0]
                if len(indices) == 1:
                    z.append(plain[i])
                else:
                    a, d, e = coeffs
                    if len(indices) == 3:
                        z.extend(((plain[i] + a) % 83, (plain[i + 1] + d) % 83,
                                  (plain[i + 2] + e) % 83))
                    else:
                        z.extend(((plain[i] + a) % 83, plain[i + 1]))
            return z

        for indices, coeffs in layout:
            i = indices[0]
            if len(indices) == 1:
                z.append(plain[i])
            else:
                a, d, e = coeffs
                x = (plain[i] + a * plain[i + 1]) % 83
                if len(indices) == 3:
                    p2 = plain[i + 2]
                    z.extend((x, (plain[i + 1] + d * p2) % 83, (p2 + e * x) % 83))
                else:
                    z.extend((x, plain[i + 1]))
        return z

    def scores(self, packet):
        within, seam = 0, 0
        for plain, layout, same_block in zip(packet, self.layouts, self.within):
            glyphs = self.encode(plain, layout)
            for x, y, joined in zip(glyphs[FIRST_PAYLOAD_EDGE:], glyphs[FIRST_PAYLOAD_EDGE + 1:], same_block):
                if x == y:
                    within += joined
                    seam += not joined
        return within, seam


def oracle_rows(native, setting):
    rows = []
    for indices, key, _ in oracle.layout(native, setting):
        matrix, offset = oracle.forward_matrix(len(indices), key, setting.law == "parallel")
        rows.extend((indices, row, bias, matrix, offset, slot)
                    for slot, (row, bias) in enumerate(zip(matrix, offset)))
    return rows


def signature(left, right):
    left_indices, left_row, left_bias, *_ = left
    right_indices, right_row, right_bias, *_ = right
    terms = [0] * (right_indices[-1] - left_indices[0] + 1)
    for indices, row, sign in ((left_indices, left_row, 1), (right_indices, right_row, -1)):
        for i, value in zip(indices, row):
            terms[i - left_indices[0]] += sign * value
    return tuple(value % 83 for value in terms), (left_bias - right_bias) % 83


def oracle_value(ref, rank_slice, origin):
    indices, _, _, matrix, offsets, slot = ref
    p = tuple(rank_slice[i - origin] for i in indices)
    return oracle.transform(p, matrix, offsets)[slot]


def forced_checks(atlas, rng):
    examples = {}
    for setting in model.MENU:
        for _, native in atlas:
            rows = oracle_rows(native, setting)
            for left, right in zip(rows[FIRST_PAYLOAD_EDGE:], rows[FIRST_PAYLOAD_EDGE + 1:]):
                sig = signature(left, right)
                examples.setdefault(sig, (left, right))
    for (terms, constant), (left, right) in examples.items():
        pivot = next(i for i, coef in enumerate(terms) if coef)
        ranks = [rng.randrange(83) for _ in terms]
        ranks[pivot] = 0
        d = sum(coef * rank for coef, rank in zip(terms, ranks)) + constant
        ranks[pivot] = -d * pow(terms[pivot], -1, 83) % 83
        origin = left[0][0]
        assert oracle_value(left, ranks, origin) == oracle_value(right, ranks, origin)
        ranks[pivot] = (ranks[pivot] + 1) % 83
        assert oracle_value(left, ranks, origin) != oracle_value(right, ranks, origin)
    return len(examples)


def compare_oracle(packet, scores, encoders, atlas, chart):
    tested = 0
    for setting, (expected_within, expected_seam), encoder in zip(model.MENU, scores, encoders):
        within, seam = 0, 0
        for i, (plain, panel) in enumerate(zip(packet, atlas)):
            rows = oracle_rows(panel[1], setting)
            raw = oracle.replay(plain, panel[1], setting, chart, 123)
            assert raw[2:] == tuple(chart[v] for v in encoder.encode(plain, encoder.layouts[i]))
            physical = oracle.physical_values(oracle.draw_rows(raw, panel))
            assert physical == raw
            for j in range(FIRST_PAYLOAD_EDGE, len(rows) - 1):
                left, right = rows[j:j + 2]
                terms, constant = signature(left, right)
                source = plain[left[0][0] - 2:right[0][-1] - 1]
                assert len(source) == len(terms)
                equation = (sum(a * b for a, b in zip(terms, source)) + constant) % 83 == 0
                equality = physical[j + 2] == physical[j + 3]
                assert equation == equality
                if left[0] == right[0]:
                    within += equality
                else:
                    seam += equality
                tested += 1
        assert (expected_within, expected_seam) == (within, seam)
    return tested


def provision(raw, atlas, row_ids, chart):
    ranked_eye = tuple(tuple(body[1:]) for body in raw)
    same_pairs = sum(len(row) - CUT - 1 for row in ranked_eye)
    assert same_pairs == 775
    assert all(trial.no_doubles(row[CUT:]) for row in ranked_eye)
    assert all(trial.no_doubles(oracle.physical_values(rows)[CUT + 1:]) for rows, _ in atlas)
    encoders = tuple(Encoder(row_ids, setting) for setting in model.MENU)
    for setting, encoder in zip(model.MENU, encoders):
        assert all(len(joins) == len(ids) - FIRST_PAYLOAD_EDGE - 1
                   for joins, ids in zip(encoder.within, row_ids))
        for _, geometry in atlas:
            for row in oracle_rows(geometry, setting)[FIRST_PAYLOAD_EDGE:]:
                # Raw ordinal 25 is canonical cell 24 and just after the fixed prefix.
                assert row[0][0] >= 25
    return opening_shape(ranked_eye), encoders, same_pairs


def report(scores):
    by_packet = [tuple(map(sum, row)) for row in scores]
    all_min = [min(menu) for menu in by_packet]
    primary_min = [min(menu[:6]) for menu in by_packet]
    decoy_min = [min(menu[6:]) for menu in by_packet]
    earliest = all_min.index(min(all_min))

    def band(values):
        return [min(values), sorted(values)[len(values) // 2], max(values)]

    return {
        "minima": band(all_min), "primary_minima": band(primary_min), "decoy_minima": band(decoy_min),
        "zero_minima": all_min.count(0), "first_minimum_draw": earliest + 1,
        "decoy_from_full_minimum": sum(min(menu) < min(menu[:6]) for menu in by_packet),
        "any_repeat": [sum(menu[i] > 0 for menu in by_packet) for i in range(len(model.MENU))],
        "total_within_by_setting": [sum(score[i][0] for score in scores) for i in range(len(model.MENU))],
        "total_seam_by_setting": [sum(score[i][1] for score in scores) for i in range(len(model.MENU))],
        "replay_draws": sorted({0, N - 1, earliest} | {i for i, value in enumerate(all_min) if value == 0}),
    }


def ranks(sources):
    return tuple(tuple(RANK[c] for c in source[1:]) for source in sources)


def main():
    before, cpu = time.monotonic(), time.process_time()
    raw, atlas, chart, row_ids, _ = trial.eye_input()
    shape, encoders, edges = provision(raw, atlas, row_ids, chart)
    forced = forced_checks(atlas, random.Random(SEED + 1))
    rng = random.Random(SEED)
    lengths = [len(body) - 1 for body in raw]
    reports, manifests = {}, []
    for name, path, first, last in BOOKS:
        text, metadata = load_book(path, first, last)
        starts = [i for i in range(len(text) - max(lengths)) if not i or text[i - 1] == " "]
        workbook = {"natural": [], "shuffled": []}
        scores = {"natural": [], "shuffled": []}
        entries = []
        for case in range(N):
            natural, intervals = make_sources(text, starts, shape, lengths, rng)
            shuffled = source_shuffle(natural, rng)
            assert opening_shape(natural) == opening_shape(shuffled) == shape
            for arm, sources in (("natural", natural), ("shuffled", shuffled)):
                numeric = ranks(sources)
                workbook[arm].append(numeric)
                scores[arm].append([encoder.scores(numeric) for encoder in encoders])
            entries.append({"case": case + 1, "intervals": intervals})
            if time.process_time() - cpu > 900:
                raise TimeoutError("Repeat calibration CPU cap")
        result = {arm: report(data) for arm, data in scores.items()}
        for arm, summary in result.items():
            summary["independent_adjacent_checks"] = sum(
                compare_oracle(workbook[arm][i], scores[arm][i], encoders, atlas, chart)
                for i in summary["replay_draws"]
            )
            summary["replay_draws"] = [i + 1 for i in summary["replay_draws"]]
        result["natural"]["corrected_tail"] = min(1.0, 4 * (1 + result["natural"]["zero_minima"]) / (N + 1))
        for i, e in enumerate(entries):
            e.update({arm: scores[arm][i] for arm in scores})
        manifests.append(trial.write_json(model.GENERATED / (name.lower().replace(" ", "_") + "_repeats.json"),
                                          entries))
        reports[name] = {"data": metadata, **result}
        print(name, [(arm, result[arm]["minima"]) for arm in scores], flush=True)

    receipt = {"seed": SEED, "force_witness_seed": SEED + 1, "setting_order": [s.label for s in model.MENU],
               "cohort_size": N, "source_canonical_prefix": 24, "pairs": edges, "eye_repeats": 0,
               "forced_signature_pairs": forced, "shape": shape, "strata": reports,
               "outputs": manifests, "seconds": time.monotonic() - before,
               "cpu_seconds": time.process_time() - cpu}
    trial.write_json(model.RESULTS / "repeats.json", receipt)


if __name__ == "__main__":
    main()
