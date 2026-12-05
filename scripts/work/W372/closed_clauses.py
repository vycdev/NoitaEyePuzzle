"""Find closed ciphertext excursions in a fixed grammatical clause menu."""

from collections import defaultdict
from itertools import combinations, product
from time import process_time

import replay
import samples
import selector
from model import (
    BASE_KEYS, BULK, LENGTHS, OUT, PACKET_DRAWS, RADIX, encrypt, hamming,
    rng_for, utc, write,
)

OPENING = "THE MOON ROSE OVER THE WIDE SEA"
SUBJECTS = (
    "WE", "THEY", "THE BOYS", "THE GIRLS", "THE SAILORS", "THE FISHERS",
    "OUR FRIENDS", "OUR NEIGHBORS", "THE TWO FRIENDS", "THE TWO SISTERS", "THE TWO BROTHERS",
)
VERBS = (
    "WAITED", "CAMPED", "RESTED", "SANG", "DANCED", "RAN", "WALKED",
    "WANDERED", "STOOD", "PLAYED", "SETTLED", "SLEPT", "AWOKE", "STOPPED",
)
MODIFIERS = ("", "QUIETLY", "HAPPILY", "TOGETHER", "OVERNIGHT", "FOR HOURS", "AT DAWN", "UNTIL DUSK")
PLACES = ("BY THE SEA", "BESIDE THE SEA", "NEAR THE SEA", "ABOVE THE SEA", "BEYOND THE SEA")
TAILS = (
    "THE HILLS WERE DARK",
    "A COOL WIND CAME FROM THE EAST",
    "A SILVER PATH LAY ON THE WATER",
    "THE LANTERN BURNED ON THE ROCKS",
    "NOBODY WANTED TO LEAVE THE BEACH",
    "A LITTLE BOAT DRIFTED PAST THE POINT",
    "THE NIGHT WAS CLEAR AND COLD",
    "THE SEA GREW CALM AGAIN",
    "WE HEARD THE WATER IN THE CAVE",
    "OUR FRIENDS CAME BACK IN THE MORNING",
    "THE CLOUDS MOVED OVER THE BAY",
    "THE TIDE ROSE BEFORE SUNRISE",
    "A DOG BARKED FROM THE VILLAGE",
    "THE LAST STARS FADED ABOVE THE HILL",
    "WE WENT HOME WHEN THE LIGHT RETURNED",
)


def letters(text):
    return [ord(c) - ord("A") for c in text if "A" <= c <= "Z"]


def advance(pairs, older, last, key, chart, keep=False):
    k, a, b, _ = key
    wire = []
    for previous, current in pairs:
        rank = (current + k + a * previous + b * older + last * last) % RADIX
        older, last = last, chart[last][rank]
        if keep:
            wire.append(last)
    return (older, last), wire


def backwards(clause, left_plain, terminal, key, chart):
    # Enumerate both representatives of residue zero (0 and 82), and all
    # inverse representatives when b is not a unit mod 82.
    k, a, b, _ = key
    previous_values = defaultdict(list)
    for older in range(RADIX + 1):
        previous_values[(b * older) % RADIX].append(older)
    states = {terminal}
    level_sizes = []
    for previous, current in reversed(list(zip([left_plain, *clause[:-1]], clause))):
        parents = set()
        for last, now in states:
            r = chart[last].index(now)
            for older in previous_values[(r - current - k - a * previous - last * last) % RADIX]:
                if older != last:
                    parents.add((older, last))
        states = parents
        level_sizes.append(len(states))
    return states, level_sizes


def material():
    opening = letters(OPENING)
    assert len(opening) == 25
    clauses = [" ".join(part for part in words if part)
               for words in product(SUBJECTS, VERBS, MODIFIERS, PLACES)]
    ranks = list(map(letters, clauses))
    assert len({tuple(clause) for clause in ranks}) == len(ranks)
    assert all(clause[-1] == opening[-1] for clause in ranks)
    return opening, clauses, ranks


def scan(opening, ranks, charts):
    returns = 0
    eligible = 0
    qualifying = []
    keys_with_return = 0
    pairs = [list(zip([opening[-1], *clause[:-1]], clause)) for clause in ranks]
    for base in sorted(BASE_KEYS):
        key = (*base, opening[0])
        prefix_wire = encrypt(opening, key)
        anchor = tuple(prefix_wire[-2:])
        closed = []
        for ordinal, clause in enumerate(pairs):
            terminal, _ = advance(clause, *anchor, key, charts)
            if terminal == anchor:
                terminal, trail = advance(clause, *anchor, key, charts, keep=True)
                assert terminal == anchor
                assert replay.emit(opening + ranks[ordinal], key, charts=charts) == prefix_wire + trail
                closed.append((ordinal, trail))
        returns += len(closed)
        keys_with_return += int(bool(closed))
        for (i, left), (j, right) in combinations(closed, 2):
            if len(opening) + len(left) + len(right) <= min(LENGTHS) - 2:
                eligible += 1
                moved = hamming([left + right], [right + left])
                if moved >= 23:
                    qualifying.append((key, i, j, moved))
    return {"keys": len(BASE_KEYS), "clauses": len(ranks), "trials": len(BASE_KEYS) * len(ranks),
            "closed_clauses": returns, "keys_with_return": keys_with_return, "eligible_pairs": eligible,
            "qualifying_pairs": len(qualifying)}, qualifying


def fill_tails(common_length, random):
    result = []
    for length in LENGTHS:
        needed = length - common_length
        tail = []
        order = list(TAILS)
        random.shuffle(order)
        for sentence in order:
            tail.extend(letters(sentence))
            if len(tail) >= needed:
                break
        result.append(tail[:needed])
    return result


def choose(opening, clauses, ranks, qualifying, charts):
    attempts = 0
    for key, i, j, moved in qualifying:
        normal = opening + ranks[i] + ranks[j]
        swapped = opening + ranks[j] + ranks[i]
        random = rng_for("closed-clause-tails", key, i, j)
        for proposal in range(1, PACKET_DRAWS + 1):
            attempts += 1
            suffixes = fill_tails(len(normal), random)
            left = [normal + tail for tail in suffixes]
            right = [swapped + tail for tail in suffixes]
            parent = [encrypt(body, key) for body in left]
            control = [encrypt(body, key) for body in right]
            if not samples.full(parent) or not samples.full(control):
                continue
            assert parent == [replay.emit(body, key, charts=charts) for body in left]
            assert control == [replay.emit(body, key, charts=charts) for body in right]
            distance = samples.check_null(parent, control)
            assert distance == len(LENGTHS) * moved
            state = tuple(replay.emit(opening, key, charts=charts)[-2:])
            backward = []
            for word in (ranks[i], ranks[j]):
                predecessors, levels = backwards(word, opening[-1], state, key, charts)
                assert state in predecessors
                backward.append({"initial_states": len(predecessors), "peak_layer": max(levels)})
            counts = samples.counts_for(samples.load_books())
            tables, models = selector.tables_for(counts), replay.model_for(counts)
            output = selector.solve(control, tables)
            census = replay.check(control, output, models)
            assert census[key] == right
            offer = output["offer"]
            write(BULK / "closed_clause_control.json", {
                "plant": left, "control": right, "wire_plant": parent,
                "wire_control": control, "solved": output,
            })
            return {"status": "constructed", "attempts": attempts, "key": key,
                    "clause_ordinals": [i, j], "clauses": [clauses[i], clauses[j]],
                    "proposal": proposal, "prefix_letters": len(opening),
                    "state": [opening[-1], *state], "backward_replay": backward,
                    "distance_from_plant": distance, "legal_keys": len(census),
                    "legal_texts": output["classes"], "selector_decision": output["decision"],
                    "selector_exact": offer is not None and offer["text"] == right}
    return {"status": "none in fixed construction", "attempts": attempts}


def main():
    before = process_time()
    opening, clauses, ranks = material()
    charts = replay.charts_for(RADIX)
    receipt, qualifying = scan(opening, ranks, charts)
    case = choose(opening, clauses, ranks, qualifying, charts)
    write(OUT / "closed_clauses.json", {"utc": utc(), "cpu_seconds": process_time() - before,
                                       **receipt, "case": case})


if __name__ == "__main__":
    main()
