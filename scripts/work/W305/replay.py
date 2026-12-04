"""Independently replay every W305 mask, score, forecast, source draw and cipher."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import itertools
from functools import lru_cache
import math
import re
import unicodedata

from common import (
    ALPHABET, DOMAINS, LENGTHS, NAME_NONE, N, OUT, RESULTS, ROOT, TALES, TOL, VERSE,
    dump, file, load, phase, pin, stream, unpack,
)


def normalize(lines):
    letters = set(ALPHABET)
    text = unicodedata.normalize("NFC", "\n".join(lines)).upper()
    return " ".join("".join(c if c in letters else " " for c in text).split())


def epic():
    lines = (ROOT / VERSE).read_text(encoding="utf-8-sig").splitlines()
    end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG"))
    heads = [i for i, line in enumerate(lines[:end])
             if len(line.split()) == 2 and line[0].isspace() and line.strip().endswith(" runo")]
    assert len(heads) == 50
    return [normalize(lines[a + 1:b]) for a, b in zip(heads, heads[1:] + [end])]


def grimm():
    lines = (ROOT / TALES).read_text(encoding="utf-8-sig").splitlines()
    stop = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's "))
    heads = [i for i in range(stop) if re.fullmatch(r"[0-9]+\.", lines[i])]
    assert [int(lines[i][:-1]) for i in heads] == list(range(1, 51))
    texts = []
    for lo, hi in zip(heads, heads[1:] + [stop]):
        title = next(i for i in range(lo + 1, hi) if lines[i].strip())
        body = next(i for i in range(title + 1, hi) if not lines[i].strip())
        texts.append(normalize(lines[body:hi]))
    return texts


class Literal:
    def __init__(self, runes):
        self.joint = Counter()
        self.prefix = Counter()
        for row in runes:
            for a, b, c, d in zip(row, row[1:], row[2:], row[3:]):
                self.joint[a + b + c + d] += 1
                self.prefix[a + b + c] += 1

    @lru_cache(maxsize=131072)
    def weight(self, gram):
        return math.log(1 + self.joint[gram]) - math.log(len(ALPHABET) + self.prefix[gram[:3]])


def decode_rows(hex_string):
    raw = bytes.fromhex(hex_string)
    ends = list(itertools.accumulate(LENGTHS, initial=0))
    assert ends[-1] == len(raw)
    return [raw[a:b] for a, b in zip(ends, ends[1:])]


def naming_menu(packet):
    sites = packet["sites"]
    known = {site: packet["mapping"][site] for site in sites if packet["mapping"][site] >= 0}
    hidden = sorted(set(sites) - set(known))
    supply = sorted(set(range(len(ALPHABET))) - set(known.values()))
    assert supply == packet["hidden_names"]
    tables = [known | dict(zip(hidden, labels)) for labels in itertools.permutations(supply)]
    return hidden, tables


def enumerate_plans(donor, hidden, groups):
    """Enumerate actual disjoint interval sets, then index by their signatures."""
    exact = {}
    total = {}
    pending = [((), 0)]
    while pending:
        starts, first = pending.pop()
        seen = Counter(donor[p] for i in starts for p in range(i, i + 4))
        signature = tuple(seen[site] for site in hidden)
        for table, index in ((exact, signature), (total, sum(signature))):
            if index not in table or starts < table[index]:
                table[index] = starts
        for index in range(first, len(groups)):
            start = groups[index]
            following = bisect_left(groups, start + 4, lo=index + 1)
            pending.append(((*starts, start), following))
    return exact, total


def plans(donor, hidden, rng):
    n = len(donor) - 3
    one, many, clear = set(), set(), set()
    for i in range(n):
        positions = [pos for pos in range(i, i + 4) if donor[pos] in hidden]
        (clear if len(positions) == 0 else one if len(positions) == 1 else many).add(i)
    result = dict(partial=[sorted(clear | one)], full=[list(range(n))], single_all=[sorted(one)],
                  mixed=[], matched_single=[], matched_multi=[])
    count = min(len(one), len(many))
    for _ in range(16):
        order = list(range(n))
        rng.shuffle(order)
        rank = dict(zip(order, range(n)))
        result["mixed"].append(sorted(one | many, key=rank.get)[:len(one)])
        result["matched_single"].append(sorted(one, key=rank.get)[:count])
        result["matched_multi"].append(sorted(many, key=rank.get)[:count])
    singly, total_one = enumerate_plans(donor, hidden, sorted(one))
    multiply, total_many = enumerate_plans(donor, hidden, sorted(many))
    exact = sorted(singly.keys() & multiply.keys(), key=lambda key: (-sum(key), key))[0]
    total = sorted(total_one.keys() & total_many.keys())[-1]
    result.update(total_single=[list(total_one[total])], total_multi=[list(total_many[total])],
                  exact_single=[list(singly[exact])], exact_multi=[list(multiply[exact])],
                  reverse_single=[list(singly[exact])], reverse_multi=[list(multiply[exact])])
    for arm in ("partial", "full", "exact_single", "exact_multi"):
        result["wrong_" + arm] = result[arm]
    return exact, total, result


def chart(packet, hidden, tables, ticket, domain):
    # Enumerate with the literal table inventory and keep the original candidate order.
    swaps = [p for p in itertools.permutations(sorted(hidden))
             if not {i for i, s in enumerate(hidden) if p[i] == s}]
    chosen = swaps[stream("wrong-chart", ticket, domain).randrange(len(swaps))]
    swap = dict(zip(hidden, chosen))
    base_order = {tuple(table[s] for s in hidden): i for i, table in enumerate(tables)}
    shifted_order = [base_order[tuple(table[swap[s]] for s in hidden)] for table in tables]
    return chosen, swap, shifted_order


def verify_packet(packet, report, ticket, domain, model):
    hidden, tables = naming_menu(packet)
    chosen, wrong, shifted = chart(packet, hidden, tables, ticket, domain)
    assert list(chosen) == report["wrong_chart"]
    rows = decode_rows(packet["vector"])
    rng = stream("masks", ticket, domain)
    checks = Counter()
    error = 0.0
    assert len(report["folds"]) == len(rows) == 9
    for target, (row, recorded) in enumerate(zip(rows, report["folds"])):
        donor = rows[(target + 1) % 9][32:64]
        exact, total, expected = plans(donor, hidden, rng)
        assert list(exact) == recorded["counts"] and total == recorded["total"]
        site_positions = [i for i, site in enumerate(row) if site in hidden]
        weights = {"normal": [], "reverse": [], "wrong": []}
        held_out = []
        for table in tables:
            named = "".join(ALPHABET[table[s]] for s in donor)
            altered = "".join(ALPHABET[table[wrong.get(s, s)]] for s in donor)
            weights["normal"].append([model.weight(named[i:i + 4]) for i in range(29)])
            weights["reverse"].append([model.weight(named[i:i + 4][::-1]) for i in range(29)])
            weights["wrong"].append([model.weight(altered[i:i + 4]) for i in range(29)])
            held_out.append(bytes(table[s] for s in row))
        assert set(recorded["arms"]) == set(expected)
        by_arm = {}
        for arm, selections in recorded["arms"].items():
            category = arm.split("_", 1)[0]
            category = category if category in weights else "normal"
            assert len(selections) == len(expected[arm])
            by_arm[arm] = []
            for entry, offsets in zip(selections, expected[arm]):
                assert offsets == entry["starts"]
                scores = [sum(w[i] for i in offsets) / len(offsets) for w in weights[category]] if offsets else []
                maximum = max(scores, default=0.0)
                winners = [i for i, value in enumerate(scores) if maximum - value <= TOL]
                calls = []
                for p in site_positions:
                    options = set(held_out[i][p] for i in winners)
                    calls.append(min(options) if len(options) == 1 else NAME_NONE)
                assert len(scores) == len(entry["scores"])
                if scores:
                    error = max(error, max(abs(a - b) for a, b in zip(scores, entry["scores"])))
                assert winners == entry["winners"] and bytes(calls).hex() == entry["calls"]
                checks.update(scores=len(scores), forecasts=len(calls), masks=1)
                by_arm[arm].append(scores)
        for arm in ("partial", "full", "exact_single", "exact_multi"):
            base, altered = by_arm[arm][0], by_arm["wrong_" + arm][0]
            if base:
                assert all(altered[i] == base[j] for i, j in enumerate(shifted))
                checks.update(chart_scores=len(shifted))
        checks.update(folds=1)
    assert error < TOL
    return dict(checks), error


def seal_audit(seal_digest):
    seal_path = OUT / "seal.json"
    assert pin(seal_path)["sha256"] == seal_digest
    committed = {row["ticket"]: row for row in load(seal_path)["tickets"]}
    model = Literal(epic()[:16])

    def check(ticket):
        src, forecasts = file("input", ticket), file("forecasts", ticket, zipped=True)
        assert pin(src) == committed[ticket]["solver"] and pin(forecasts) == committed[ticket]["forecasts"]
        payload, report = load(src), unpack(forecasts)
        assert payload["ticket"] == report["ticket"] == ticket
        outputs = {d: verify_packet(payload["packets"][d], report[d], ticket, d, model) for d in DOMAINS}
        return dict(checks={d: checks for d, (checks, _) in outputs.items()},
                    maximum_error=max(error for _, error in outputs.values()))

    phase("audit", "seal", check)


class StartReplay:
    def __init__(self, domain, records):
        self.parts = records
        self.used = {i: bytearray(end - start) for i, start, end, _ in records}
        self.rng = stream("windows", domain)

    def draw(self, width):
        limits = list(itertools.accumulate(max(0, end - start + 1 - width)
                                          for _, start, end, _ in self.parts))
        for _ in range(4096):
            draw = self.rng.randrange(limits[-1])
            index = bisect_right(limits, draw)
            section, base, _, text = self.parts[index]
            local = draw - (limits[index - 1] if index else 0)
            if not any(self.used[section][local:local + width]):
                self.used[section][local:local + width] = bytes([1]) * width
                offset = base + local
                return [section, offset, width], text[offset:offset + width]
        return None


def source_replay():
    prose, verse = grimm(), epic()
    boundary = 2 * sum(map(len, prose)) // 3
    prose_parts = []
    for i, text in enumerate(prose, 1):
        start = max(0, boundary)
        if start < len(text):
            prose_parts.append((i, start, len(text), text))
        boundary -= len(text)
    verse_parts = [(i, 0, len(text), text) for i, text in enumerate(verse, 1) if i >= 26]
    return dict(prose=StartReplay("prose", prose_parts), verse=StartReplay("verse", verse_parts))


def replay_cipher(key, ring, packet, answer):
    advance = {source: dest for dest, source in enumerate(key["S"])}
    swaps = [dict(zip(pair, reversed(pair))) if pair[0] >= 0 else {}
             for pair in key["transpositions"]]
    reads = key["read"]
    assert sorted(advance) == sorted(advance.values()) == list(range(83))
    assert len(set(reads)) == 30 and not set(reads) & {advance[p] for p in reads}
    for r, swap in zip(reads, swaps):
        assert swap.get(advance[r], advance[r]) not in reads
    pos = 0
    phi = {}
    for site in range(83):
        assert pos not in phi
        phi[pos] = site
        pos = advance[pos]
    assert pos == 0 and [phi[c] for c in range(83)] == ring["phi"]
    assert sorted(phi[r] for r in reads) == packet["sites"] == [i for i, used in enumerate(ring["bank"]) if used]
    for name, read in enumerate(reads):
        site = phi[read]
        assert ring["lambda_"][site] == name
        expected = sorted(phi[p] for p in swaps[name]) if swaps[name] else [-1, -1]
        assert [ring["x"][site], ring["y"][site]] == expected
        assert packet["mapping"][site] == (-1 if name in packet["hidden_names"] else name)
    cells = 0
    for row, text, glyphs in zip(decode_rows(packet["vector"]), answer["text"], answer["ciphertext"]):
        assert len(row) == len(text) == len(glyphs)
        where = list(range(83))
        for token, char, observed in zip(row, text, glyphs):
            index = ALPHABET.index(char)
            read = reads[index]
            assert where.index(read) == observed
            assert where[observed] == read and phi[where[observed]] == token
            swap = swaps[index]
            where = [swap.get(advance[p], advance[p]) for p in where]
            cells += 1
        assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
    assert cells == sum(LENGTHS)
    return cells


def grade_packet(packet, report, ring, answer):
    hidden, _ = naming_menu(packet)
    arms = {}
    allocation = Counter()
    absent = {"crop": {}, "mask": {}}
    pairs = {
        "single_all": ("single_all", "mixed"),
        "mixed": ("single_all", "mixed"),
        "matched_single": ("matched_single", "matched_multi"),
        "matched_multi": ("matched_single", "matched_multi"),
    }
    for index, (row, stats) in enumerate(zip(decode_rows(packet["vector"]), report["folds"])):
        donor = decode_rows(packet["vector"])[(index + 1) % 9][32:64]
        allocation.update(folds=1, exact_folds=bool(sum(stats["counts"])), exact_tokens=sum(stats["counts"]),
                          total_folds=bool(stats["total"]), total_tokens=stats["total"])
        for arm in ("exact_single", "exact_multi"):
            allocation[arm + "_windows"] += len(stats["arms"][arm][0]["starts"])
        target_sites = [token for token in row if token in hidden]
        actual = [ALPHABET.index(letter) for token, letter in zip(row, answer["text"][index]) if token in hidden]
        assert actual == [ring["lambda_"][site] for site in target_sites]
        for arm, outcomes in stats["arms"].items():
            if arm in pairs and not all(stats["arms"][a][0]["starts"] for a in pairs[arm]):
                continue
            if arm.endswith(("_single", "_multi")) and not outcomes[0]["starts"]:
                continue
            for outcome in outcomes:
                found = bytes.fromhex(outcome["calls"])
                assert len(found) == len(actual)
                correct = [a == b for a, b in zip(found, actual)]
                counts = arms.setdefault(arm, Counter())
                counts.update(cells=len(actual), correct=sum(correct),
                              called=sum(c != NAME_NONE for c in found), slices=1)
                if arm in ("full", "partial", "exact_single", "exact_multi"):
                    in_mask = {donor[p] for i in outcome["starts"] for p in range(i, i + 4)}
                    for name, available in (("crop", set(donor)), ("mask", in_mask)):
                        group = absent[name].setdefault(arm, Counter())
                        keep = [i for i, site in enumerate(target_sites) if site not in available]
                        group.update(cells=len(keep), correct=sum(correct[i] for i in keep),
                                     called=sum(found[i] != NAME_NONE for i in keep))
    return dict(arms=arms, allocation=allocation, absent=absent)


def sign_test(differences):
    bins = Counter({0: 1})
    for delta in differences:
        moved = Counter()
        for outcome, count in bins.items():
            moved[outcome + delta] += count
            moved[outcome - delta] += count
        bins = moved
    observed = sum(differences)
    upper = sum(count for score, count in bins.items() if score >= observed)
    denominator = 1 << len(differences)

    # Count the same tail by independent meet-in-the-middle binary searches.
    def signed_sums(values):
        return [sum(a * b for a, b in zip(values, signs))
                for signs in itertools.product((-1, 1), repeat=len(values))]

    middle = len(differences) // 2
    left = signed_sums(differences[:middle])
    right = sorted(signed_sums(differences[middle:]))
    replay = sum(len(right) - bisect_left(right, observed - n) for n in left)
    assert upper == replay and sum(bins.values()) == denominator
    return dict(observed=observed, numerator=upper, denominator=denominator, p=upper / denominator)


def summarize(tickets):
    paired = [r for r in tickets if r["status"] == "complete"
              and all(r["grades"][d]["allocation"]["exact_folds"] for d in DOMAINS)]
    summaries = {}
    for d in DOMAINS:
        totals = dict(arms={}, allocation=Counter(), absent={"crop": {}, "mask": {}})
        for r in tickets:
            if r["status"] != "complete":
                continue
            grade = r["grades"][d]
            totals["allocation"].update(grade["allocation"])
            for arm, summary in grade["arms"].items():
                totals["arms"].setdefault(arm, Counter()).update(summary)
            for kind, subgroup in grade["absent"].items():
                for arm, summary in subgroup.items():
                    totals["absent"][kind].setdefault(arm, Counter()).update(summary)
        matched_diffs = []
        cells = 0
        for r in paired:
            row = r["grades"][d]["arms"]
            assert row["exact_multi"]["cells"] == row["exact_single"]["cells"]
            cells += row["exact_multi"]["cells"]
            matched_diffs.append(row["exact_multi"]["correct"] - row["exact_single"]["correct"])
        summaries[d] = dict(totals, paired_exact=dict(cells=cells, differences=matched_diffs,
                                                      sign_test=sign_test(matched_diffs)))
    return summaries, len(paired)


def reveal(audit_digest):
    audit_path = OUT / "audit.json"
    assert pin(audit_path)["sha256"] == audit_digest
    prep = {row["ticket"]: row for row in load(OUT / "prepare.json")["tickets"]}
    sealed = {row["ticket"]: row for row in load(OUT / "seal.json")["tickets"]}
    sources = source_replay()
    expected = {}
    for ticket in range(1, N + 1):
        expected[ticket] = {}
        for domain in DOMAINS:
            drawn = []
            for width in LENGTHS:
                draw = sources[domain].draw(width)
                if draw is None:
                    break
                drawn.append(draw)
            expected[ticket][domain] = drawn
    training = epic()[:16]
    frequency = Counter(itertools.chain.from_iterable(training))
    hidden = sorted(sorted(ALPHABET, key=lambda a: (-frequency[a], a))[:5], key=ALPHABET.index)

    def verify_and_grade(ticket):
        answer_path, source, forecasts = file("answer", ticket), file("input", ticket), file("forecasts", ticket, True)
        assert pin(answer_path) == prep[ticket]["evaluator"]
        assert pin(source) == prep[ticket]["solver"] == sealed[ticket]["solver"]
        assert pin(forecasts) == sealed[ticket]["forecasts"]
        answer, payload, predictions = load(answer_path), load(source), unpack(forecasts)
        assert answer["ticket"] == payload["ticket"] == predictions["ticket"] == ticket
        grades, checked, positions = {}, 0, {}
        for domain in DOMAINS:
            packet = payload["packets"][domain]
            assert hidden == [ALPHABET[i] for i in packet["hidden_names"]]
            assert expected[ticket][domain] == list(zip(answer[domain]["positions"], answer[domain]["text"]))
            checked += replay_cipher(answer["key"], answer["ring"], packet, answer[domain])
            grades[domain] = grade_packet(packet, predictions[domain], answer["ring"], answer[domain])
            positions[domain] = answer[domain]["positions"]
        return dict(grades=grades, physical_cells=checked, positions=positions)

    tickets = phase("reveal", "audit", verify_and_grade)
    totals, paired = summarize(tickets)
    exact = totals["prose"]["paired_exact"]
    enough = paired >= 18 and all(row["status"] == "complete" for row in tickets)
    gain = sum(exact["differences"]) / exact["cells"] if exact["cells"] else None
    status = "UNCLEAR" if not enough else "TOOL" if gain >= .10 and exact["sign_test"]["p"] <= .05 else "NOTHING"
    files = ("freeze", "prepare", "seal", "audit", "reveal")
    dump(RESULTS / "primary.json", dict(
        verdict=status, gain=gain, completed_matched_pairs=paired, hidden=hidden,
        training_tetragrams=sum(len(r) - 3 for r in training), totals=totals, tickets=tickets,
        records=[pin(OUT / (kind + ".json")) for kind in files],
        freeze=load(OUT / "freeze.json"), audit_tickets=load(audit_path)["tickets"],
    ))
    print(status, "prose strict", gain, exact["sign_test"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "reveal"))
    parser.add_argument("digest")
    args = parser.parse_args()
    {"audit": seal_audit, "reveal": reveal}[args.stage](args.digest)
