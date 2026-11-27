"""Equality-only Separator packets and independently checked practice grades."""
from collections import Counter
from itertools import chain
from pathlib import Path

from cd1917_intake import encode
from ft1578_runtime import ROOT, read, write
from jc1962_cases import absent_letters, PARENT_INPUTS


def pattern(prefixes, space):
    """Assign one token per equality class, in message and position order."""
    names = {space: space}
    rows = [[names.setdefault(a, len(names) - 1) for a in row] for row in prefixes]
    return rows, names


def hide(case):
    """Remove supplied sites and substitute pattern tokens for letter labels."""
    crib, _ = pattern(case["prefixes"], case["reader_count"] - 1)
    return {k: case[k] for k in ("n", "width", "reader_count", "ciphertext")} | {"pattern": crib}


def at_zero(case):
    """Adapt an equality packet to the joint model in the space-zero gauge."""
    assert set(case) == {"n", "width", "reader_count", "ciphertext", "pattern"}
    prefixes = case["pattern"]
    assert pattern(prefixes, case["reader_count"] - 1)[0] == prefixes
    return dict(n=case["n"], width=case["width"], reader_count=case["reader_count"],
                ciphertext=case["ciphertext"], prefixes=prefixes, space_site=0)


def rotate(key, offset, *, name_order=()):
    n = len(key["q"])
    old_move = key["separator_row"]
    sites = [(p - offset) % n for p in key["sites"]]
    renaming = dict(zip(sorted(name_order, key=sites.__getitem__), name_order, strict=True))
    new_sites = sites[:]
    for a, b in renaming.items():
        new_sites[b] = sites[a]
    return dict(q=key["q"][offset:] + key["q"][:offset],
                separator_row=[(old_move[(p + offset) % n] - offset) % n for p in range(n)],
                sites=new_sites,
                plaintext=[[renaming.get(a, a) for a in row] for row in key["plaintext"]])


def make_pattern(path, named):
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, hide(named))
    return path


def score(row, tag, source=PARENT_INPUTS, threshold=100, *, pattern_crib=True,
          anchor=0):
    """Use one assignment of letter names across all messages, anchored by the crib."""
    from scipy.optimize import linear_sum_assignment

    truth = read(source / f"{tag}-answer.json")
    case = read(ROOT / row["input"]["path"])
    full = truth["plaintext"]
    prefixes = case["pattern" if "pattern" in case else "prefixes"]
    planted_crib = [line[:len(pre)] for line, pre in zip(full, prefixes, strict=True)]
    count = case["reader_count"]
    space = count - 1
    if pattern_crib:
        canonical, to_pattern = pattern(planted_crib, space)
        assert prefixes == canonical
    else:
        assert prefixes == planted_crib
        to_pattern = {a: a for a in chain.from_iterable(prefixes)}
        to_pattern[space] = space
    to_plain = {b: a for a, b in to_pattern.items()}
    unknown = sorted(set(range(count)) - set(to_pattern))
    unknown_tokens = sorted(set(range(count)) - set(to_plain))
    suffix = [a for row_plain, pre in zip(full, prefixes, strict=True)
              for a in row_plain[len(pre):]]
    row.update(total_characters=sum(map(len, full)), correct_characters=None,
               exact_key=None, read=False, certified_differences=None,
               beyond_crib_characters=len(suffix), beyond_crib_distinct_letters=len(set(suffix) - {space}),
               unnamed_letters=len(unknown), unnamed_characters=sum(a in unknown for a in suffix),
               unnamed_letters_used=len(set(suffix).intersection(unknown)))
    if not row["witness_count"]:
        return
    found = read(ROOT / row["witnesses"]["path"])[0]
    pairs = Counter(zip(chain.from_iterable(found["plaintext"]), chain.from_iterable(full),
                        strict=True))
    if unknown:
        weights = [[pairs[a, b] for b in unknown] for a in unknown_tokens]
        left, right = linear_sum_assignment(weights, maximize=True)
        to_plain.update({unknown_tokens[i]: unknown[j] for i, j in zip(left, right, strict=True)})
    mapped = [[to_plain[a] for a in line] for line in found["plaintext"]]
    sites = [0] * count
    for a, b in to_plain.items():
        sites[b] = found["sites"][a]
    n = case["n"]
    rows = [list(range(n))] * space + [found["separator_row"]]
    assert encode(sites, found["q"], rows, mapped) == case["ciphertext"]
    planted = rotate(truth, (truth["sites"][-1] - anchor) % n)
    exact = (sites == planted["sites"] and found["q"] == planted["q"]
             and found["separator_row"] == planted["separator_row"])
    correct = sum(pairs[a, b] for a, b in to_plain.items())
    tail_pairs = [(a, b) for x, y, pre in zip(mapped, full, prefixes, strict=True)
                  for a, b in zip(x[len(pre):], y[len(pre):], strict=True)]
    row.update(correct_characters=correct, exact_key=exact, naming_map=to_plain,
               beyond_crib_correct_characters=sum(a == b for a, b in tail_pairs),
               beyond_crib_correct_letters=len({b for a, b in tail_pairs if a == b and b != space}),
               read=100 * correct >= threshold * row["total_characters"],
               certified_differences=row["total_characters"] - correct)
