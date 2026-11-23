"""Compare the prefix blocker and native one-row union with literal toy enumeration."""

from itertools import permutations, product
from random import Random

from ep1681_worker import backbone, collect, reopen, suffix_touches
from fm1577_common import awake
from ore1638_checks import literal_emit, literal_read, literal_set


def toy_checks(deadline):
    from ep1681_run import WORK

    rng, outcomes = Random(1681033), []
    n, a, sites = 4, 2, [0, 2]
    options = list(permutations(range(n)))
    for attempt in range(1, 1000):
        if len(outcomes) == 4:
            break
        rows = [list(rng.choice(options)) for _ in range(a)]
        key = dict(q=rng.sample(range(n), n), T=rows)
        text = [[rng.randrange(a) for _ in range(10)] for _ in range(3)]
        cuts = [rng.randrange(3, 7) for _ in text]
        prefix = [line[:cut] for line, cut in zip(text, cuts, strict=True)]
        glyphs = literal_emit(text, key, sites)
        base = dict(n=n, a=a, sites=sites, names=[], moves=[])
        crop = base | dict(crib=prefix, ciphertext=[line[:cut] for line, cut in zip(glyphs, cuts, strict=True)])
        packet = base | dict(crib=[line[:cut]+[None]*(len(line)-cut)
                                   for line, cut in zip(text, cuts, strict=True)], ciphertext=glyphs)
        wrong = rng.randrange(a)
        alternate = key | dict(T=rows.copy())
        alternate["T"][wrong] = list(rng.choice(options))
        if alternate["T"][wrong] == rows[wrong] or literal_emit(prefix, alternate, sites) != crop["ciphertext"]:
            continue
        assert wrong in {x for line in prefix for x in line}
        full = literal_read(packet, alternate, packet["crib"])
        if full == text:
            continue
        # Keep any readable bodies pinned in the ordinary stock treatment.
        baseline = [literal_read(packet | dict(ciphertext=[body]), alternate, [crib])
                    for body, crib in zip(glyphs, packet["crib"], strict=True)]
        weak = len(text) - 1
        fixed = [line[0] if line is not None and b != weak else crib
                 for b, (line, crib) in enumerate(zip(baseline, packet["crib"], strict=True))]
        used = sorted({x for line in prefix for x in line})
        literal_unforced = set()
        total_keys = 0
        for q, *moves in product(options, repeat=a+1):
            total_keys += 1
            candidate = dict(q=list(q), T=list(map(list, moves)))
            if literal_emit(prefix, candidate, sites) == crop["ciphertext"]:
                literal_unforced.update(x for x in used if candidate["T"][x] != alternate["T"][x])
        if len(literal_unforced) == len(used) and len(outcomes) % 2 == 0:
            continue
        path = WORK / "tmp" / f"toy-{len(outcomes)}.json"
        result = backbone(crop, alternate, path, deadline, 60)
        native_unforced = {x for x, proof in result["rows"].items() if proof["status"] == "ALTERNATIVE"}
        assert result["complete"] and all(row["status"] != "TIME_CAP" for row in result["rows"].values())
        assert native_unforced == literal_unforced and wrong in native_unforced
        first, hidden, _ = suffix_touches(packet, alternate)
        actual, want = set(), set()
        for row in native_unforced:
            opened = reopen(fixed, first, hidden, row)
            summary, readings = collect(packet, alternate, opened, weak, row, path, deadline)
            literal, _ = literal_set(packet, alternate, opened)
            expected = {tuple(map(bytes, reading)) for (changed, _), reading in literal.items()
                        if changed in {-1, row}}
            assert summary["status"] == "COMPLETE" and set(readings) == expected
            actual.update(readings)
            want.update(expected)
            if expected:
                cap = len(expected) - 1
                over, _ = collect(packet, alternate, opened, weak, row, path, deadline, cap)
                assert (over["status"], over["distinct_texts"]) == ("OVERFLOW", cap+1)
        assert actual == want and tuple(map(bytes, text)) in actual
        outcomes.append(dict(attempt=attempt, planted_wrong_row=wrong, used_rows=used,
                             literal_keys_checked=total_keys, forced_rows=sorted(set(used)-native_unforced),
                             unforced_rows=sorted(native_unforced), distinct_union_readings=len(actual)))
    assert len(outcomes) == 4
    return outcomes
