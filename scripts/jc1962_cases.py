"""Prepare solver-only packets, independently replay keys, and grade naming."""
from collections import Counter
from itertools import chain
import signal

from cd1917_intake import encode
from cm1959_run import make_case as make_labelled, PARENT_INPUTS
from fm1577_common import decrypt
from ft1578_runtime import ROOT, pin, read, write


def hide(case, pinned=False):
    sites = case.pop("sites")
    case.update(space_site=sites[-1], reader_count=len(sites))
    assert case.pop("move") == []
    if pinned:
        case["pinned_sites"] = sites
    return case


def packet(directory, tag, kind, k, pinned=False):
    old = make_labelled(directory, tag, kind, k)
    case = hide(read(old), pinned)
    write(old, case)
    return old


def absent_letters(case):
    return set(range(case["reader_count"] - 1)) - set(chain.from_iterable(case["prefixes"]))


def replay_class(plaintext, absent):
    """Name unnamed letters by first occurrence, regardless of their sites."""
    names = {}
    return tuple(tuple(~names.setdefault(a, len(names)) if a in absent else a for a in line)
                 for line in plaintext)


def replay(case, witness):
    sites, q, move, plain = (witness[k] for k in ("sites", "q", "separator_row", "plaintext"))
    assert len(sites) == len(set(sites)) == case["reader_count"]
    assert sites[-1] == case["space_site"] and all(0 <= p < case["n"] for p in sites)
    if "pinned_sites" in case:
        assert sites == case["pinned_sites"]
    else:
        unnamed = [sites[a] for a in sorted(absent_letters(case))]
        assert unnamed == sorted(unnamed)
    assert sorted(q) == sorted(move) == list(range(case["n"]))
    assert sum(d != s for d, s in enumerate(move)) == case["width"]
    rows = [list(range(case["n"]))] * (len(sites) - 1) + [move]
    assert all(p == line[:len(p)] for p, line in zip(case["prefixes"], plain, strict=True))
    assert encode(sites, q, rows, plain) == case["ciphertext"]
    assert decrypt(case["ciphertext"], q, rows, sites) == plain
    return len(plain)


def receipt(path, process, cap):
    case = read(path)
    stats = read(path.with_name("status.json")) or {}
    witness_path = path.with_name("witnesses.json")
    witnesses = read(witness_path) or []
    state = process.get("watchdog")
    if state is None:
        code = process["returncode"]
        if code == -signal.SIGPROF:
            state = "CAPPED"
        elif code != 0 or stats.get("status") not in {"KEY", "KEYLESS", "NO_SECOND", "SECOND_CLASS"}:
            state = "ERROR"
        else:
            state = stats["status"]
    blocked = read(path.with_name("blocked_replay.json"))
    absent = absent_letters(case)
    for witness in witnesses:
        replay(case, witness)
        if blocked is not None:
            assert replay_class(witness["plaintext"], absent) != replay_class(blocked, absent)
    return dict(status=state, process=process, progress=stats, budget_cpu_seconds=cap,
                input=pin(path), witness_count=len(witnesses),
                witnesses=pin(witness_path) if witnesses else None,
                reencrypted_messages=len(case["ciphertext"]) if witnesses else 0,
                unnamed_labels=sorted(absent), unnamed_letters=len(absent))


def score(row, tag, source=PARENT_INPUTS, *, threshold=100):
    from scipy.optimize import linear_sum_assignment

    truth = read(source / f"{tag}-answer.json")
    absent = row["unnamed_labels"]
    absent_set = set(absent)
    total = sum(map(len, truth["plaintext"]))
    row.update(total_characters=total, correct_characters=None, exact_key=None, read=False,
               certified_differences=None,
               unnamed_characters=sum(a in absent_set for a in chain.from_iterable(truth["plaintext"])),
               unnamed_letters_used=len(absent_set.intersection(chain.from_iterable(truth["plaintext"]))))
    if not row["witness_count"]:
        return
    found = read(ROOT / row["witnesses"]["path"])[0]
    pairs = Counter(zip(chain.from_iterable(found["plaintext"]),
                        chain.from_iterable(truth["plaintext"]), strict=True))
    correct = sum(pairs[a, a] for a in range(len(truth["sites"])) if a not in absent_set)
    renaming = {}
    if absent:
        weights = [[pairs[a, b] for b in absent] for a in absent]
        left, right = linear_sum_assignment(weights, maximize=True)
        renaming = {absent[i]: absent[j] for i, j in zip(left, right, strict=True)}
        correct += sum(pairs[a, b] for a, b in renaming.items())
    canon_sites = found["sites"].copy()
    for a, b in renaming.items():
        canon_sites[b] = found["sites"][a]
    mapped = [[renaming.get(a, a) for a in line] for line in found["plaintext"]]
    case = read(ROOT / row["input"]["path"])
    # Check the graded text itself with the correspondingly renamed legal key.
    rows = [list(range(case["n"]))] * (len(canon_sites) - 1) + [found["separator_row"]]
    assert encode(canon_sites, found["q"], rows, mapped) == case["ciphertext"]
    row.update(correct_characters=correct, exact_key=(
        canon_sites == truth["sites"] and found["q"] == truth["q"]
        and found["separator_row"] == truth["separator_row"]),
        raw_name_differences=total - sum(pairs[a, a] for a in range(len(canon_sites))),
        unnamed_mapping=renaming, read=100 * correct >= threshold * total,
        certified_differences=total - correct)
