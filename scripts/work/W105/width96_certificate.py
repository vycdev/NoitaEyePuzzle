"""Verify width 96 using explicit disjoint domain packings for E3."""

import json

import cut_model as model
import independent
import run


WORDS = independent.words(5)


def pattern(domain):
    a, b, c = zip(*(WORDS[word] for word in sorted(domain)))
    return tuple(axis[0] if len(set(axis)) == 1 else None for axis in (a, b, c))


def allowed(constraint):
    return frozenset(i for i, word in enumerate(WORDS)
                     if all(wanted is None or value == wanted for wanted, value in zip(constraint, word)))


def pack(row):
    first_middle, middle_last = [[] for _ in range(5)], [[] for _ in range(5)]
    singleton = [{}, {}, {}]
    for domain in row.domains:
        if domain & row.forced:
            continue
        a, b, c = pattern(domain)
        if a is not None and b is not None:
            assert c is None
            first_middle[b].append(domain)
        elif b is not None and c is not None:
            assert a is None
            middle_last[b].append(domain)
        else:
            axis, digit = next((i, value) for i, value in enumerate((a, b, c)) if value is not None)
            singleton[axis][digit] = domain

    middle_pack = []
    for b in range(5):
        chosen = max(first_middle[b], middle_last[b], key=len)
        if chosen:
            middle_pack.extend(chosen)
        elif b in singleton[1]:
            middle_pack.append(singleton[1][b])

    end_packs = []
    for grouped, singles in ((first_middle, singleton[0]), (middle_last, singleton[2])):
        combined = [group for groups in grouped for group in groups]
        seen = frozenset().union(*combined)
        combined.extend(domain for domain in singles.values() if not domain & seen)
        end_packs.append(combined)
    chosen = max(middle_pack, *end_packs, key=len)
    return sorted((pattern(domain) for domain in chosen),
                  key=lambda p: tuple(-1 if digit is None else digit for digit in p))


def verify(row, certificate):
    used = row.forced
    for constraint in certificate:
        domain = allowed(constraint)
        assert domain in row.domains
        assert domain.isdisjoint(used)
        used = used | domain
    return len(row.forced) + len(certificate)


def main():
    previous = json.loads((run.RESULTS / "EXACT_BOUNDARY.json").read_text())
    primary = json.loads((run.RESULTS / "EYE.json").read_text())
    budget = model.Budget(1200 - previous["seconds_cpu_combined"])
    controls = 0
    for case, width in enumerate((2, 16, 30, 96)):
        bodies, truth, _ = run.make_plants(80 + case, width, 27 + 3 * (case % 2))
        planted = set(truth["catalogue"])
        for digits, phase in zip(bodies, truth["phases"]):
            budget.check()
            row = independent.project(digits, width, phase)
            certificate = pack(row)
            assert row.forced <= planted
            assert all(planted & allowed(constraint) for constraint in certificate)
            assert verify(row, certificate) <= len(planted)
            controls += 1
    bodies, hashes = run.load_eyes()
    assert hashes == primary["input_sha256"]
    digits = bodies[run.NAMES.index("east3")]
    rows = []
    for phase in range(288):
        budget.check()
        observed = independent.project(digits, 96, phase)
        domains = pack(observed)
        bound = verify(observed, domains)
        rows.append({"phase": phase, "forced_words": len(observed.forced),
                     "packing": domains, "verified_bound": bound})
    minimum = min(row["verified_bound"] for row in rows)
    run.save(run.RESULTS / "WIDTH96_CERTIFICATE.json", {
        "known_phase_controls": controls,
        "width": 96,
        "body": "E3",
        "rows": rows,
        "minimum_verified_bound": minimum,
        "width_excluded": minimum > 30,
        "seconds_cpu_followup": budget.elapsed(),
        "seconds_cpu_combined": previous["seconds_cpu_combined"] + budget.elapsed(),
    })
    print("Width 96 certificate, minimum bound:", minimum)


if __name__ == "__main__":
    main()
