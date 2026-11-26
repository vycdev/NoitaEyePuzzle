"""Leave-one-message-out stability and position witnesses for a flagged class."""
from collections import Counter

import numpy as np

from cf1856_score import ORDERS, span
from cf1856_setup import NAMES, PAIRS
from cf1859_setup import tick


def retained_line(values, ranks):
    """Same integer minimax fit as the frozen A rule, with original index gaps."""
    ranks = np.asarray(ranks, dtype=np.int32)
    high = span(values)
    low = -high
    while np.any(low < high):
        middle = (low + high) // 2
        left = span(values - middle[:, None] * ranks)
        right = span(values - (middle[:, None] + 1) * ranks)
        move = (low < high) & (left > right)
        low = np.where(move, middle + 1, low)
        high = np.where(move, high, middle)
    return (span(values - low[:, None] * ranks) + 1) // 2


def reduced_rules(kind, rules, lengths, frames, tree, drop):
    if kind == "C":
        pair_indices = [k for k, p in enumerate(PAIRS) if drop not in p]
        out = {}
        for rule in rules:
            shifts = Counter(tree[k] - rule["pair_lcp"][k] for k in pair_indices
                             if tree[k] >= rule["pair_lcp"][k])
            out[rule["id"]] = max(shifts.values(), default=0)
        return out
    leaves = [i for i in range(9) if i != drop]
    depths = np.zeros(9, dtype=np.int32)
    if kind == "B":
        for (i, j), depth in zip(PAIRS, tree, strict=True):
            if drop not in (i, j):
                depths[i], depths[j] = max(depths[i], depth), max(depths[j], depth)
    out = {}
    for rule in rules:
        if kind == "A":
            residuals = []
            for group in ORDERS[rule["order"]]:
                ranks, indices = zip(*((rank, i) for rank, i in enumerate(group) if i != drop))
                residuals.append(retained_line(lengths[:, indices], ranks))
            out[rule["id"]] = 36 // np.maximum(1, np.maximum.reduce(residuals))
        elif kind == "B":
            count = depths if rule["predictor"] == "fork" else frames
            out[rule["id"]] = 36 // (1 + (span((lengths - count)[:, leaves]) + 1) // 2)
        else:
            m = rule["modulus"]
            count = np.asarray(rule["residues"]) if "residues" in rule else frames % m
            out[rule["id"]] = 4 * ((lengths % m == count)[:, leaves]).sum(axis=1)
    return out


def maximum(kind, rules, lengths, frames, tree, drop):
    if kind == "C":
        return max(reduced_rules(kind, rules, None, None, tree, drop).values())
    # Use one running maximum so the 99,999-shuffle path never retains the whole D table.
    high = np.zeros(len(lengths), dtype=np.int32)
    for rule in rules:
        values = reduced_rules(kind, [rule], lengths, frames, tree, drop)[rule["id"]]
        np.maximum(high, values, out=high)
    return high


def stability(kind, rules, packet, selected, draws, book):
    from cf1859_run import DRAWS, tail

    def arrays(packet):
        return tuple(np.array(packet[key], dtype=np.int32)[None, :] for key in ("lengths", "frames"))

    length, frames = arrays(packet)
    rows = []
    for drop, name in enumerate(NAMES):
        tick()
        table = reduced_rules(kind, rules, length, frames, packet["pair_lcp"], drop)
        observed = int(np.asarray(table[selected]).item())
        new_max = max(int(np.asarray(value).item()) for value in table.values())
        count = 0
        for row in book:
            cells = maximum(kind, rules, *arrays(row), row["pair_lcp"], drop)
            count += int(np.asarray(cells).item() >= observed)
        tails = {"book": tail(count, len(book))}
        if kind != "C":
            # Each uniformly permuted nine-order induces a uniformly permuted
            # eight-order after removing the omitted source/target index.
            length_order, frame_order = tuple(
                arr[arr != drop].reshape(DRAWS, 8) for arr in draws
            )
            leaves = [j for j in range(9) if j != drop]
            length_null = np.zeros((DRAWS, 9), dtype=np.int32)
            frame_null = np.zeros_like(length_null)
            length_null[:, leaves] = length[0, length_order]
            frame_null[:, leaves] = frames[0, frame_order]
            perm = maximum(kind, rules, length_null, frame_null, packet["pair_lcp"], drop)
            tails["permutation"] = tail(np.count_nonzero(perm >= observed), DRAWS)
        rows.append(dict(omitted=name, score=observed, remains_class_best=observed == new_max,
                         tails=tails, flag=all(cell["flag"] for cell in tails.values())))
    return rows


def constraints(kind, options, packet, result):
    out = []
    for fit in result["tied_rules"]:
        for key in (fit["id"], *fit["aliases"]):
            rule = options[key]
            witness = fit["witness"]
            rows = []
            if kind == "C":
                shifts = Counter(a - b for a, b in zip(packet["pair_lcp"], rule["pair_lcp"], strict=True)
                                 if a >= b)
                for offset in sorted(s for s, hits in shifts.items() if hits == fit["score"]):
                    cells = []
                    for name, token, length in zip(NAMES, rule["words"], packet["lengths"], strict=True):
                        if "base" in rule:
                            token = token.translate(str.maketrans("abcdefghij", "0123456789"))
                        cells.append(dict(message=name, literal=token, body_1based=[offset + 1, offset + len(token)],
                                          framed_1based=[offset + 2, offset + len(token) + 1],
                                          inside_body=offset + len(token) <= length))
                    mismatches = [[NAMES[i], NAMES[j]] for (i, j), actual, expected in
                                  zip(PAIRS, packet["pair_lcp"], rule["pair_lcp"], strict=True)
                                  if actual != offset + expected]
                    out.append(dict(rule=key, messages=cells, contradicted_opening_pairs=mismatches))
                continue
            if kind == "A":
                for group in witness["fits"]:
                    for rank, i in enumerate(group["group"]):
                        predicted = group["intercept"] + rank * group["step"]
                        rows.append(dict(message=NAMES[i], predicted_length=predicted,
                                         observed_length=packet["lengths"][i], residual=group["residual"]))
            elif kind == "B":
                for name, count, actual in zip(NAMES, witness["counts"], packet["lengths"], strict=True):
                    base = witness["intercept"]
                    rows.append(dict(message=name, padding_count=count, predicted_length=base + count,
                                     observed_length=actual, terminal_span_if_suffix_and_exact=
                                     [base + 1, actual] if count and base + count == actual else None))
            else:
                residues = rule.get("residues", packet["frames"])
                for name, value, length in zip(NAMES, residues, packet["lengths"], strict=True):
                    m = rule["modulus"]
                    rows.append(dict(message=name, modulus=m, target_residue=value % m,
                                     actual_residue=length % m))
            out.append(dict(rule=key, messages=rows))
    return dict(coordinate="Body position 1 is the first glyph after the separate frame.",
                limits="A/D predict counts or residues with no literal letters. B gives a prospective "
                       "suffix interval conditional on suffix padding and exact total, with no pad "
                       "glyphs specified. C gives literal candidates conditional on the named rules.",
                alternatives=out)


def flag_details(kind, rules, options, packet, result, draws, reference):
    return dict(leave_one_out=stability(kind, rules, packet, result["best"]["id"], draws, reference),
                proposed_cribs=constraints(kind, options, packet, result))
