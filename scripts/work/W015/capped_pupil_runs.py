"""Screen the 15 shared count-slot and count-five choices from I2146-1."""

import json
import random
import sys
from collections import Counter
from itertools import groupby, product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from fa2101_glyphs import JSON_PATH, ORDER, bodies, published_sheet, recount

ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
DIGITS = tuple(product(range(5), repeat=3))
PAYLOADS = tuple(
    tuple(tuple(digit for index, digit in enumerate(triple) if index != slot) for triple in DIGITS)
    for slot in range(3)
)
CHOICES = tuple(product(range(3), range(5)))
NULL_COUNT = 199
NULL_SEED = 20261203015
SHUFFLE_CAP = 10_000
RECEIPT = ROOT / "results/work/W015/capped_pupil_runs.json"


def expand(values, slot, cap):
    lengths = dict(zip([digit for digit in range(5) if digit != cap] + [cap], range(1, 6)))
    letters = []
    for value in values:
        high, low = PAYLOADS[slot][value]
        letters.append(ALPHABET[5 * high + low] * lengths[DIGITS[value][slot]])
    return "".join(letters)


def recode(text, slot, cap):
    """Rebuild each maximal plaintext run from complete fives and its residual."""
    values = []
    for letter, run in groupby(text):
        high, low = divmod(ALPHABET.index(letter), 5)
        full_chunks, tail = divmod(sum(1 for _ in run), 5)
        counts = [cap] * full_chunks
        if tail:
            digit = tail - 1
            counts.append(digit + (digit >= cap))
        for digit in counts:
            triple = [high, low]
            triple.insert(slot, digit)
            values.append(int("".join(map(str, triple)), 5))
    return tuple(values)


def screen(packet):
    contacts = []
    first_violations = {}
    for slot, payload in enumerate(PAYLOADS):
        by_body = {}
        ordered = []
        for name, values in packet.items():
            matches = [
                (index, left, right)
                for index, (left, right) in enumerate(zip(values, values[1:]))
                if payload[left] == payload[right]
            ]
            by_body[name] = matches
            ordered.extend((name, index, left, right) for index, left, right in matches)
        contacts.append(by_body)
        for cap in range(5):
            first_violations[slot, cap] = next(
                (hit for hit in ordered if DIGITS[hit[2]][slot] != cap), None
            )
    return contacts, first_violations


def check_controls():
    def tagged(payload, digit, slot):
        places = iter(payload)
        return sum(weight * (digit if index == slot else next(places))
                   for index, weight in enumerate((25, 5, 1)))

    pairs_checked = 0
    canonical_pairs = 0
    for slot, cap in CHOICES:
        one, two, _, four = [digit for digit in range(5) if digit != cap]
        a = (0, 0)
        z = (4, 4)
        five_plus_one = (tagged(a, cap, slot), tagged(a, one, slot))
        five_plus_five = (tagged(z, cap, slot), tagged(z, cap, slot))
        four_plus_two = (tagged(a, four, slot), tagged(a, two, slot))

        for planted, expected in ((five_plus_one, "A" * 6), (five_plus_five, "Z" * 10)):
            contacts, violations = screen({"plant": planted})
            assert len(contacts[slot]["plant"]) == 1
            assert violations[slot, cap] is None
            assert expand(planted, slot, cap) == expected
            assert recode(expected, slot, cap) == planted

        _, violations = screen({"illegal": four_plus_two})
        assert violations[slot, cap] == ("illegal", 0, *four_plus_two)
        assert expand(four_plus_two, slot, cap) == "A" * 6
        assert recode("A" * 6, slot, cap) == five_plus_one

        split = {"left": four_plus_two[:1], "right": four_plus_two[1:]}
        contacts, violations = screen(split)
        assert not any(contacts[slot].values())
        assert violations[slot, cap] is None

        for pair in product(range(125), repeat=2):
            left, right = pair
            legal = PAYLOADS[slot][left] != PAYLOADS[slot][right] or DIGITS[left][slot] == cap
            assert (recode(expand(pair, slot, cap), slot, cap) == pair) == legal, (slot, cap, pair)
            pairs_checked += 1
            canonical_pairs += legal

    return {
        "five_plus_one_accepted": len(CHOICES),
        "five_plus_five_accepted": len(CHOICES),
        "four_plus_two_rejected": len(CHOICES),
        "separated_four_and_two_accepted": len(CHOICES),
        "exhaustive_two_trigram_cases": pairs_checked,
        "exhaustive_canonical_cases": canonical_pairs,
    }


def eye_replay(sheet, contacts, witnesses):
    """Replay the projections and certificates from the JSON triples directly."""
    companion = json.loads(JSON_PATH.read_text(encoding="utf-8"))["messages"]
    assert set(companion) == set(sheet)
    triples_by_body = {}
    for name in ORDER:
        message = companion[name]
        assert message["values"] == sheet[name]
        triples = [tuple(row["digits"]) for row in message["trigrams"]]
        assert triples == [DIGITS[value] for value in sheet[name]]
        triples_by_body[name] = triples[1:]

    for slot in range(3):
        first = dict.fromkeys(range(5))
        for name, triples in triples_by_body.items():
            found = []
            for index in range(len(triples) - 1):
                left, right = triples[index:index + 2]
                if left[:slot] + left[slot + 1:] != right[:slot] + right[slot + 1:]:
                    continue
                left_value, right_value = sheet[name][index + 1:index + 3]
                found.append((index, left_value, right_value))
                for cap, prior in first.items():
                    if prior is None and left[slot] != cap:
                        first[cap] = (name, index, left_value, right_value)
            assert found == contacts[slot][name]
        assert all(witnesses[slot, cap] == first[cap] for cap in range(5))

    return {"raw_trigrams": sum(map(len, sheet.values())), "settings_replayed": len(witnesses)}


def describe_contact(name, index, left, right, slot):
    return {
        "body": name,
        "body_indices": [index, index + 1],
        "raw_indices": [index + 1, index + 2],
        "values": [left, right],
        "triples": [DIGITS[left], DIGITS[right]],
        "payload": PAYLOADS[slot][left],
        "count_digits": [DIGITS[left][slot], DIGITS[right][slot]],
    }


def summarize_eye(packet, contacts, witnesses):
    contact_rows = []
    trials = []
    for slot, by_body in enumerate(contacts):
        hits = [describe_contact(name, *match, slot) for name, pairs in by_body.items() for match in pairs]
        contact_rows.append({
            "slot": slot + 1,
            "applicable_neighbors": len(hits),
            "counts_by_body": {name: len(pairs) for name, pairs in by_body.items()},
            "contacts": hits,
        })
        for cap in range(5):
            first = witnesses[slot, cap]
            row = {"slot": slot + 1, "five_digit": cap, "survives": first is None}
            if first is not None:
                row["first_violation"] = describe_contact(*first, slot)
            else:
                expanded = {name: expand(values, slot, cap) for name, values in packet.items()}
                assert all(recode(expanded[name], slot, cap) == tuple(values) for name, values in packet.items())
                row.update(expanded=expanded, exact_recode=True)
            trials.append(row)
    return {"contacts_by_slot": contact_rows, "choices": trials}


def null_screen(packet):
    rng = random.Random(NULL_SEED)
    histograms = {name: Counter(values) for name, values in packet.items()}
    replicates = []
    survived = Counter()
    cap_hit = None
    for replicate in range(1, NULL_COUNT + 1):
        shuffled = {}
        attempts = {}
        for name, values in packet.items():
            for attempt in range(1, SHUFFLE_CAP + 1):
                proposal = values.copy()
                rng.shuffle(proposal)
                if all(left != right for left, right in zip(proposal, proposal[1:])):
                    assert Counter(proposal) == histograms[name]
                    shuffled[name] = proposal
                    attempts[name] = attempt
                    break
            else:
                cap_hit = {"replicate": replicate, "body": name}
                break
        if cap_hit is not None:
            break
        contacts, witnesses = screen(shuffled)
        survivors = [(slot + 1, cap) for (slot, cap), first in witnesses.items() if first is None]
        survived.update(survivors)
        replicates.append({
            "replicate": replicate,
            "attempts_by_body": attempts,
            "applicable_by_slot": [sum(map(len, by_body.values())) for by_body in contacts],
            "survivors": survivors,
        })

    any_survivors = sum(bool(row["survivors"]) for row in replicates)
    return {
        "requested_packets": NULL_COUNT,
        "complete_packets": len(replicates),
        "seed": NULL_SEED,
        "proposal_cap_per_body_and_packet": SHUFFLE_CAP,
        "cap_hit": cap_hit,
        "packets_with_any_survivor": any_survivors,
        "packet_survival_fraction": any_survivors / NULL_COUNT if cap_hit is None else None,
        "surviving_packets_by_choice": [
            {"slot": slot + 1, "five_digit": cap, "packets": survived[slot + 1, cap]}
            for slot, cap in CHOICES
        ],
        "replicates": replicates,
    }


def main():
    started = perf_counter()
    controls = check_controls()
    controls_finished = perf_counter()

    sheet = published_sheet()
    framing = recount(sheet)
    assert framing["body_cells"] == 1027 and framing["body_pair_count"] == 1018
    assert framing["body_repeat_count"] == 0
    packet = bodies(sheet)
    contacts, witnesses = screen(packet)
    replay = eye_replay(sheet, contacts, witnesses)
    eye = summarize_eye(packet, contacts, witnesses)
    eye_finished = perf_counter()

    nulls = null_screen(packet)
    finished = perf_counter()
    result = {
        "python": sys.version.split()[0],
        "menu_size": len(CHOICES),
        "framing": framing,
        "controls": controls,
        "independent_eye_replay": replay,
        "eye": eye,
        "nulls": nulls,
        "runtime_seconds": {
            "controls": controls_finished - started,
            "eye": eye_finished - controls_finished,
            "nulls": finished - eye_finished,
            "total": finished - started,
        },
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Eye survivors: {sum(row['survives'] for row in eye['choices'])}/{len(CHOICES)}")
    print(f"Null packets with any survivor: {nulls['packets_with_any_survivor']}/{nulls['complete_packets']}")
    print(f"Receipt: {RECEIPT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
