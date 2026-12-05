"""Certify four-cell joint warmups with an unrestricted initial bijection."""

import sys
import time
from collections import Counter, defaultdict

from protocol import CAP, FAMILIES, GENERATED, READERS, RESULTS, ROOT, now, read, script_pins, sha, write


def freeze():
    primary = read(RESULTS / "primary_seal.json")
    sweep = read(RESULTS / "sweep_seal.json")
    settings = {"utc": now(), "primary_sha256": primary["input_sha256"],
                "sweep_wire_sha256": read(RESULTS / "sweep_prepared.json")["input_sha256"],
                "sweep_result_sha256": [p["sha256"] for p in sweep["packets"]],
                "note_sha256_at_freeze": sha(ROOT / "notes/work/WORK_W329.md"),
                "cpu_cap_per_packet": CAP, "script_pins": script_pins("hall.py", "protocol.py")}
    assert not (RESULTS / "hall_protocol.json").exists()
    write(RESULTS / "hall_protocol.json", settings)


def allowed_sites(packet):
    observed = defaultdict(list)
    for body in packet:
        for t, glyph in enumerate(body[:4]):
            observed[glyph].append(t)
    bank = set(READERS)
    result = {}
    for glyph, clocks in observed.items():
        result[glyph] = {site for site in range(83) if all((site - t) % 83 in bank for t in clocks)}
    return result


def match(allowed):
    owner = {}

    def augment(glyph, seen):
        for site in sorted(allowed[glyph] - seen):
            if site in seen:
                continue
            seen.add(site)
            if site not in owner or augment(owner[site], seen):
                owner[site] = glyph
                return True
        return False

    missing = []
    for glyph in sorted(allowed, key=lambda g: (len(allowed[g]), g)):
        if not augment(glyph, set()):
            missing.append(glyph)
    if not missing:
        return {"feasible": True, "assigned_sites": sorted((glyph, site) for site, glyph in owner.items())}

    reached = set(missing)
    waiting = missing[:]
    sites = set()
    while waiting:
        glyph = waiting.pop()
        for site in allowed[glyph] - sites:
            assert site in owner
            sites.add(site)
            if owner[site] not in reached:
                reached.add(owner[site])
                waiting.append(owner[site])
    assert len(sites) < len(reached)
    forbidden = [g for g in sorted(allowed) if not allowed[g]]
    return {"feasible": False, "hall_labels": [forbidden[0]] if forbidden else sorted(reached),
            "hall_sites": [] if forbidden else sorted(sites), "empty_label_domains": forbidden}


def verify(packet, allowed, certificate):
    # Advance explicit site labels with the first-four deck motion, then derive
    # each label domain by intersecting the rendered reader-label sets.
    deck = list(range(83))
    translations = []
    for _ in range(4):
        translations.append({deck[r] for r in READERS})
        deck = deck[1:] + deck[:1]
    domains = {}
    for body in packet:
        for t, glyph in enumerate(body[:4]):
            if glyph in domains:
                domains[glyph] &= translations[t]
            else:
                domains[glyph] = translations[t].copy()
    assert domains == allowed
    if not certificate["feasible"]:
        labels = certificate["hall_labels"]
        sites = set().union(*(domains[c] for c in labels))
        assert sites == set(certificate["hall_sites"]) and len(sites) < len(labels)
        return

    assigned = dict(certificate["assigned_sites"])
    assert assigned.keys() == domains.keys() and len(set(assigned.values())) == len(assigned)
    assert all(site in domains[c] for c, site in assigned.items())
    deck = [-1] * 83
    for glyph, site in assigned.items():
        deck[site] = glyph
    unused = iter(sorted(set(range(83)) - assigned.keys()))
    for i, card in enumerate(deck):
        if card == -1:
            deck[i] = next(unused)
    assert sorted(deck) == list(range(83))
    for t in range(4):
        assert all(body[t] in {deck[r] for r in READERS} for body in packet)
        deck = deck[1:] + deck[:1]


def solve(packet):
    allowed = allowed_sites(packet)
    certificate = match(allowed)
    verify(packet, allowed, certificate)
    return certificate


def run():
    started = time.process_time()
    frozen = read(RESULTS / "hall_protocol.json")
    p = GENERATED / "primary_inputs.json"
    assert sha(p) == frozen["primary_sha256"]
    main = []
    for ticket in read(p):
        step = time.process_time()
        packet = ticket["ciphertext"]
        certificate = solve(packet)
        leaves = []
        if ticket["id"].startswith("split_"):
            for family in FAMILIES:
                leaves.append(solve([body for i, body in enumerate(packet) if i not in family]))
        main.append({"id": ticket["id"], "capped": time.process_time() - step >= CAP,
                     "common": certificate, "leave_family_out": leaves})
    totals = Counter()
    examples = {}
    for i, (input_hash, output_hash) in enumerate(zip(frozen["sweep_wire_sha256"],
                                                       frozen["sweep_result_sha256"])):
        w = GENERATED / "sweep_inputs" / f"packet_{i:02}.json"
        s = GENERATED / "sweep_native" / f"packet_{i:02}.json"
        assert sha(w) == input_hash and sha(s) == output_hash
        ticket, result = read(w), read(s)
        for trial in result["rows"]:
            if trial.get("capped"):
                totals["previous_cap"] += 1
                continue
            step = time.process_time()
            f, o = trial["family"], trial["origin"]
            packet = ticket["base"][:]
            packet[3 * f:3 * f + 3] = ticket["changed"][f][o - 1]
            free = solve(packet)
            if time.process_time() - step >= CAP:
                totals["new_cap"] += 1
                continue
            if trial["joint"]:
                assert free["feasible"]
                key = "both_feasible"
            elif free["feasible"]:
                key = "g5_specific_block"
            elif free["empty_label_domains"]:
                key = "one_label_block"
            else:
                key = "multi_label_block"
            totals[key] += 1
            examples.setdefault(key, {"packet": i, "family": f, "origin": o, "certificate": free})
    write(RESULTS / "hall_results.json", {"utc": now(), "cpu": time.process_time() - started,
                                         "primary": main, "sweep_totals": totals, "examples": examples})


if __name__ == "__main__":
    {"freeze": freeze, "run": run}[sys.argv[1]]()
