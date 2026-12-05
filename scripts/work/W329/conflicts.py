"""Find exact minimum inconsistent warmup subsets in the observed panels."""

import sys
import time
from collections import Counter

from audit import decks
from phases import ORIGINS, phases_for_site
from protocol import (CAP, FAMILIES, GENERATED, READERS, RESULTS, ROOT, WORD, digest,
                      initial_deck, naming_menu, now, read, script_pins, sha, write)


def freeze():
    primary = read(RESULTS / "primary_seal.json")
    settings = {"utc": now(), "input_sha256": primary["input_sha256"],
                "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
                "first_four_only": True, "origins": {"fixed": [0], "any": ORIGINS},
                "cpu_cap_each_route": CAP,
                "script_pins": script_pins("conflicts.py", "phases.py", "protocol.py", "audit.py")}
    assert not (RESULTS / "conflicts_protocol.json").exists()
    write(RESULTS / "conflicts_protocol.json", settings)


def distinct_checks(packet):
    choices = {}
    for b, body in enumerate(packet):
        for t, glyph in enumerate(body[:4]):
            choices.setdefault((glyph, t), []).append(b)
    return list(choices), list(choices.values())


def from_sites(checks, all_decks):
    any_phase = [0] * len(checks)
    zero = [0] * len(checks)
    for name, deck in enumerate(all_decks):
        loc = {label: site for site, label in enumerate(deck)}
        for c, (glyph, t) in enumerate(checks):
            phases = phases_for_site((loc[glyph] - t) % 83)
            any_phase[c] |= phases << (83 * name)
            zero[c] |= (phases & 1) << name
    return zero, any_phase


def from_reader_labels(checks, all_decks):
    any_rows = 83 * len(all_decks)
    any_phase = [bytearray((any_rows + 7) // 8) for _ in checks]
    zero = [bytearray((len(all_decks) + 7) // 8) for _ in checks]
    phases_by_turn = [[tuple((p + origin + t) % 83 for p in READERS) for t in range(4)]
                      for origin in ORIGINS]
    for name, deck in enumerate(all_decks):
        for origin, turns in enumerate(phases_by_turn):
            possible = [{deck[pos] for pos in turn} for turn in turns]
            row = name * 83 + origin
            for c, (glyph, t) in enumerate(checks):
                if glyph in possible[t]:
                    any_phase[c][row // 8] |= 1 << (row % 8)
                    if origin == 0:
                        zero[c][name // 8] |= 1 << (name % 8)
    return [int.from_bytes(column, "little") for column in zero], [int.from_bytes(column, "little")
                                                                    for column in any_phase]


def subsets(supports, occurrences, phase_count, count, started):
    universe = (1 << (phase_count * count)) - 1
    all_checks = (1 << len(supports)) - 1
    table = [universe] + [None] * all_checks
    empty_sizes = Counter()
    inclusion_minimal = []
    for group in range(1, all_checks + 1):
        if time.process_time() - started >= CAP:
            return {"capped": True, "subsets_examined": group}
        dropped = group & -group
        table[group] = supports[dropped.bit_length() - 1] & table[group ^ dropped]
        if table[group] == 0:
            used = [i for i in range(len(supports)) if group & (1 << i)]
            empty_sizes[len(used)] += 1
            if all(table[group ^ (1 << i)] for i in used):
                inclusion_minimal.append(used)

    def example(group):
        allowed = table[group]
        if not allowed:
            return None
        row = (allowed & -allowed).bit_length() - 1
        return list(divmod(row, phase_count))

    after_family_deletions = []
    for f in FAMILIES:
        left = sum(1 << i for i, seen in enumerate(occurrences) if any(b not in f for b in seen))
        after_family_deletions.append(example(left))

    minimum_size = min(empty_sizes, default=None)
    minima = sorted(m for m in inclusion_minimal if len(m) == minimum_size)
    if minima:
        first_minimum = minima[0]
        first_bits = sum(1 << i for i in first_minimum)
        perturbed = [example(first_bits ^ (1 << i)) for i in first_minimum]
        assert all(w is not None for w in perturbed)
    else:
        perturbed = []
    columns = b"".join(column.to_bytes((universe.bit_length() + 7) // 8, "little") for column in supports)
    return {"capped": False, "subsets_examined": len(table), "empty_sizes": empty_sizes,
            "minimum": minimum_size, "minimum_cores": minima, "minimal_total": len(inclusion_minimal),
            "single_deletion_witnesses": perturbed, "family_deletion_witnesses": after_family_deletions,
            "full_conjunction_witness": example(all_checks), "support_sha256": digest(columns)}


def recheck_examples(scopes, checks, occurrences, all_decks):
    def valid(row, use):
        if row is None:
            return False
        name, phase = row
        deck = all_decks[name]
        return all(any(deck[(r + phase + checks[c][1]) % 83] == checks[c][0] for r in READERS)
                   for c in use)

    for scope in scopes:
        if scope["capped"]:
            continue
        if scope["full_conjunction_witness"] is not None:
            assert valid(scope["full_conjunction_witness"], range(len(checks)))
        for witness, family in zip(scope["family_deletion_witnesses"], FAMILIES):
            if witness is not None:
                assert valid(witness, [c for c, bodies in enumerate(occurrences)
                                       if any(b not in family for b in bodies)])
        if scope["minimum_cores"]:
            keep = scope["minimum_cores"][0]
            for dropped, witness in zip(keep, scope["single_deletion_witnesses"]):
                assert valid(witness, [i for i in keep if i != dropped])
                assert not valid(witness, keep)


def run(audit=False):
    protocol = read(RESULTS / "conflicts_protocol.json")
    input_path = GENERATED / "primary_inputs.json"
    assert sha(input_path) == protocol["input_sha256"]
    maps, _, _ = naming_menu()
    all_decks = decks(maps) if audit else [initial_deck(WORD, h) for h in maps]
    output = []
    for ticket in read(input_path):
        if ticket["id"].startswith("null"):
            continue
        started = time.process_time()
        checks, occurrences = distinct_checks(ticket["ciphertext"])
        assert len(checks) <= 12
        masks = from_reader_labels(checks, all_decks) if audit else from_sites(checks, all_decks)
        scopes = [subsets(columns, occurrences, n, len(maps), started)
                  for n, columns in zip((1, 83), masks)]
        recheck_examples(scopes, checks, occurrences, all_decks)
        output.append({"id": ticket["id"], "cpu": time.process_time() - started,
                       "checks": checks, "occurrences": occurrences, "scopes": scopes})
    path = RESULTS / ("conflicts_audit.json" if audit else "conflicts_seal.json")
    write(path, {"utc": now(), "packets": output})


def grade():
    normal = read(RESULTS / "conflicts_seal.json")["packets"]
    audit = read(RESULTS / "conflicts_audit.json")["packets"]
    assert len(normal) == len(audit) == 32
    totals = [{"minimum": Counter(), "irreducible_family_counts": Counter(),
               "unions_of_families": Counter(), "family_deletion_success": Counter(),
               "minimum_clocks": Counter(), "no_contradiction": 0, "subsets_examined": 0}
              for _ in range(2)]
    unknown = []
    for expected, checked in zip(normal, audit):
        assert expected["id"] == checked["id"]
        assert expected["checks"] == checked["checks"] and expected["occurrences"] == checked["occurrences"]
        i = int(expected["id"].split("_")[1])
        for scope_index, (first, second) in enumerate(zip(expected["scopes"], checked["scopes"])):
            if first["capped"] or second["capped"]:
                unknown.append([expected["id"], scope_index])
                continue
            assert first == second
            scope = totals[scope_index]
            scope["subsets_examined"] += first["subsets_examined"]
            if first["minimum"] is None:
                scope["no_contradiction"] += 1
                continue
            scope["minimum"][first["minimum"]] += 1
            union = set()
            for core in first["minimum_cores"]:
                families = {expected["occurrences"][k][0] // 3 for k in core}
                union |= families
                scope["irreducible_family_counts"][len(families)] += 1
                scope["minimum_clocks"][str(sorted({expected["checks"][k][1] for k in core}))] += 1
            scope["unions_of_families"][len(union)] += 1
            for f, witness in enumerate(first["family_deletion_witnesses"]):
                if witness is not None:
                    scope["family_deletion_success"]["disturbed" if f == i % 3 else "undisturbed"] += 1
    write(RESULTS / "conflicts_results.json", {"utc": now(), "scopes": totals, "unknown": unknown})


if __name__ == "__main__":
    {"freeze": freeze, "scan": run, "audit": lambda: run(audit=True), "grade": grade}[sys.argv[1]]()
